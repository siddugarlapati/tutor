from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel
from typing import List
from datetime import datetime, timedelta

from app.models.database import (
    get_db, Student, Course, ChatSession, ChatMessage,
    DailyAnalytics, KnowledgeSource
)

router = APIRouter(prefix="/api/admin", tags=["admin"])

class SystemStats(BaseModel):
    total_students: int
    total_courses: int
    total_sessions: int
    total_messages: int
    active_students_today: int
    avg_response_time_ms: float

class CourseStats(BaseModel):
    code: str
    name: str
    total_students: int
    total_sessions: int
    avg_mastery: float

@router.get("/stats", response_model=SystemStats)
async def get_system_stats(db: Session = Depends(get_db)):
    """Get overall system statistics"""
    
    total_students = db.query(func.count(Student.id)).scalar()
    total_courses = db.query(func.count(Course.id)).scalar()
    total_sessions = db.query(func.count(ChatSession.id)).scalar()
    total_messages = db.query(func.count(ChatMessage.id)).scalar()
    
    # Active students today
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    active_today = db.query(func.count(func.distinct(Student.id))).filter(
        Student.last_active >= today_start
    ).scalar()
    
    # Average response time (last 1000 messages)
    recent_messages = db.query(ChatMessage).filter(
        ChatMessage.role == 'assistant',
        ChatMessage.latency_ms.isnot(None)
    ).order_by(ChatMessage.created_at.desc()).limit(1000).all()
    
    if recent_messages:
        avg_latency = sum(m.latency_ms for m in recent_messages) / len(recent_messages)
    else:
        avg_latency = 0.0
    
    return SystemStats(
        total_students=total_students or 0,
        total_courses=total_courses or 0,
        total_sessions=total_sessions or 0,
        total_messages=total_messages or 0,
        active_students_today=active_today or 0,
        avg_response_time_ms=avg_latency
    )

@router.get("/courses", response_model=List[CourseStats])
async def get_course_stats(db: Session = Depends(get_db)):
    """Get statistics per course"""
    
    courses = db.query(Course).all()
    stats = []
    
    for course in courses:
        # Count unique students
        student_count = db.query(func.count(func.distinct(ChatSession.student_id))).filter(
            ChatSession.course_id == course.id
        ).scalar()
        
        # Count sessions
        session_count = db.query(func.count(ChatSession.id)).filter(
            ChatSession.course_id == course.id
        ).scalar()
        
        stats.append(CourseStats(
            code=course.code,
            name=course.name,
            total_students=student_count or 0,
            total_sessions=session_count or 0,
            avg_mastery=0.5  # TODO: Calculate from progress
        ))
    
    return stats

@router.get("/analytics/daily")
async def get_daily_analytics(days: int = 7, db: Session = Depends(get_db)):
    """Get daily analytics for last N days"""
    
    cutoff_date = datetime.utcnow() - timedelta(days=days)
    
    analytics = db.query(DailyAnalytics).filter(
        DailyAnalytics.date >= cutoff_date
    ).order_by(DailyAnalytics.date.desc()).all()
    
    return [
        {
            "date": a.date.isoformat(),
            "total_students": a.total_students,
            "total_messages": a.total_messages,
            "avg_session_length_min": a.avg_session_length_min,
            "top_topics": a.top_topics,
            "avg_response_time_ms": a.avg_response_time_ms
        }
        for a in analytics
    ]

@router.get("/knowledge-sources")
async def get_knowledge_sources(
    source_type: str = None,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get knowledge sources"""
    
    query = db.query(KnowledgeSource)
    
    if source_type:
        query = query.filter(KnowledgeSource.source_type == source_type)
    
    sources = query.filter(KnowledgeSource.is_active == True).limit(limit).all()
    
    return [
        {
            "id": str(s.id),
            "type": s.source_type,
            "title": s.title,
            "url": s.url,
            "crawled_at": s.crawled_at.isoformat() if s.crawled_at else None,
            "metadata": s.metadata
        }
        for s in sources
    ]

@router.post("/crawler/trigger")
async def trigger_crawler():
    """Manually trigger web crawler"""
    from workers.crawler import crawl_web_sources
    
    task = crawl_web_sources.delay()
    
    return {
        "message": "Crawler task started",
        "task_id": task.id
    }

@router.get("/health/services")
async def check_services_health():
    """Check health of all services"""
    from app.services.llm_service import llm_service
    from app.services.rag_service import rag_service
    
    llm_healthy = await llm_service.health_check()
    
    # Check Qdrant
    try:
        rag_service.client.get_collections()
        qdrant_healthy = True
    except:
        qdrant_healthy = False
    
    return {
        "llm": "healthy" if llm_healthy else "unhealthy",
        "qdrant": "healthy" if qdrant_healthy else "unhealthy",
        "database": "healthy",  # If we got here, DB is working
        "overall": "healthy" if (llm_healthy and qdrant_healthy) else "degraded"
    }
