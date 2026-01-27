from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import uuid

from app.models.database import get_db, ChatSession, ChatMessage, Student
from app.services.llm_service import llm_service
from app.services.rag_service import rag_service
from app.services.state_service import StateService
from app.prompts.tutor_prompt import (
    build_system_prompt,
    build_rag_context_section,
    extract_topic_from_message,
    format_sources_for_response
)

router = APIRouter(prefix="/api/chat", tags=["chat"])

# Request/Response Models
class ChatRequest(BaseModel):
    student_id: str
    course_code: str
    message: str
    session_id: Optional[str] = None

class ChatResponse(BaseModel):
    session_id: str
    message: str
    sources: List[dict]
    latency_ms: int
    tokens_used: int

class SessionHistoryResponse(BaseModel):
    session_id: str
    messages: List[dict]
    started_at: datetime
    message_count: int

@router.post("/message", response_model=ChatResponse)
async def send_message(request: ChatRequest, db: Session = Depends(get_db)):
    """Send a message to the AI tutor"""
    
    # Get or create student
    state_service = StateService(db)
    student = state_service.get_or_create_student(
        student_id=request.student_id,
        name=request.student_id,  # In production, get from auth
        email=f"{request.student_id}@college.edu"
    )
    
    # Get course
    course = state_service.get_course_by_code(request.course_code)
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Course {request.course_code} not found"
        )
    
    # Get or create session
    if request.session_id:
        session = db.query(ChatSession).filter(
            ChatSession.id == uuid.UUID(request.session_id)
        ).first()
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
    else:
        session = ChatSession(
            student_id=student.id,
            course_id=course.id,
            topics_covered=[]
        )
        db.add(session)
        db.commit()
        db.refresh(session)
    
    # Get student state
    student_state = state_service.get_student_state(student.id)
    if not student_state:
        student_state = state_service.update_student_state(
            student_id=student.id,
            current_course_id=course.id
        )
    
    # Extract topic from message
    topic = extract_topic_from_message(request.message)
    if topic and topic != student_state.current_topic:
        state_service.update_student_state(
            student_id=student.id,
            current_topic=topic
        )
        student_state.current_topic = topic
    
    # Retrieve relevant context using RAG
    rag_results = rag_service.retrieve_context(
        query=request.message,
        course_code=request.course_code,
        current_topic=student_state.current_topic
    )
    
    context_text, sources = rag_service.format_context_for_prompt(rag_results)
    
    # Build system prompt
    learning_style = state_service.infer_learning_style(student.id)
    system_prompt = build_system_prompt(
        course_name=course.name,
        current_topic=student_state.current_topic,
        mastery_level=0.5,  # TODO: Calculate from progress
        confusion_signals=student_state.confusion_signals,
        learning_style=learning_style
    )
    
    # Add RAG context to system prompt
    full_system_prompt = system_prompt + build_rag_context_section(context_text)
    
    # Get conversation history
    history_messages = db.query(ChatMessage).filter(
        ChatMessage.session_id == session.id
    ).order_by(ChatMessage.created_at.desc()).limit(6).all()
    
    history = [
        {"role": msg.role, "content": msg.content}
        for msg in reversed(history_messages)
    ]
    
    # Generate response
    llm_response = await llm_service.generate_with_history(
        current_message=request.message,
        history=history,
        system_prompt=full_system_prompt
    )
    
    # Format response with sources
    response_text = llm_response["content"]
    sources_text = format_sources_for_response(sources)
    full_response = response_text + sources_text
    
    # Save user message
    user_message = ChatMessage(
        session_id=session.id,
        role="user",
        content=request.message,
        sources=None,
        tokens_used=0,
        latency_ms=0
    )
    db.add(user_message)
    
    # Save assistant message
    assistant_message = ChatMessage(
        session_id=session.id,
        role="assistant",
        content=full_response,
        sources=sources,
        tokens_used=llm_response["tokens_used"],
        latency_ms=llm_response["latency_ms"]
    )
    db.add(assistant_message)
    
    # Update session
    session.message_count += 2
    if topic and topic not in (session.topics_covered or []):
        session.topics_covered = (session.topics_covered or []) + [topic]
    
    # Detect confusion
    all_messages = history + [
        {"role": "user", "content": request.message},
        {"role": "assistant", "content": response_text}
    ]
    confusion_count = state_service.detect_confusion(all_messages)
    if confusion_count > 0:
        state_service.update_student_state(
            student_id=student.id,
            confusion_signals=confusion_count
        )
    
    # Update progress if topic identified
    if topic:
        state_service.update_progress(
            student_id=student.id,
            course_id=course.id,
            topic=topic,
            question_asked=True
        )
    
    db.commit()
    
    return ChatResponse(
        session_id=str(session.id),
        message=full_response,
        sources=sources,
        latency_ms=llm_response["latency_ms"],
        tokens_used=llm_response["tokens_used"]
    )

@router.get("/session/{session_id}", response_model=SessionHistoryResponse)
async def get_session_history(session_id: str, db: Session = Depends(get_db)):
    """Get chat session history"""
    
    session = db.query(ChatSession).filter(
        ChatSession.id == uuid.UUID(session_id)
    ).first()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    messages = db.query(ChatMessage).filter(
        ChatMessage.session_id == session.id
    ).order_by(ChatMessage.created_at).all()
    
    return SessionHistoryResponse(
        session_id=str(session.id),
        messages=[
            {
                "role": msg.role,
                "content": msg.content,
                "created_at": msg.created_at,
                "sources": msg.sources
            }
            for msg in messages
        ],
        started_at=session.started_at,
        message_count=session.message_count
    )

@router.post("/session/end/{session_id}")
async def end_session(session_id: str, db: Session = Depends(get_db)):
    """End a chat session"""
    
    session = db.query(ChatSession).filter(
        ChatSession.id == uuid.UUID(session_id)
    ).first()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    session.ended_at = datetime.utcnow()
    db.commit()
    
    return {"message": "Session ended", "session_id": str(session.id)}
