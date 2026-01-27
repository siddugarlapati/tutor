from sqlalchemy.orm import Session
from typing import Optional, Dict
from datetime import datetime
from app.models.database import Student, StudentState, StudentProgress, Course
import uuid

class StateService:
    def __init__(self, db: Session):
        self.db = db
    
    def get_or_create_student(
        self,
        student_id: str,
        name: str,
        email: str,
        department: Optional[str] = None,
        year: Optional[int] = None
    ) -> Student:
        """Get existing student or create new one"""
        student = self.db.query(Student).filter(Student.student_id == student_id).first()
        
        if not student:
            student = Student(
                student_id=student_id,
                name=name,
                email=email,
                department=department,
                year=year
            )
            self.db.add(student)
            self.db.commit()
            self.db.refresh(student)
        else:
            # Update last active
            student.last_active = datetime.utcnow()
            self.db.commit()
        
        return student
    
    def get_student_state(self, student_id: uuid.UUID) -> Optional[StudentState]:
        """Get current student state"""
        return self.db.query(StudentState).filter(StudentState.student_id == student_id).first()
    
    def update_student_state(
        self,
        student_id: uuid.UUID,
        current_course_id: Optional[uuid.UUID] = None,
        current_topic: Optional[str] = None,
        confusion_signals: Optional[int] = None,
        learning_style: Optional[Dict] = None,
        context_summary: Optional[str] = None
    ) -> StudentState:
        """Update student state"""
        state = self.get_student_state(student_id)
        
        if not state:
            state = StudentState(student_id=student_id)
            self.db.add(state)
        
        if current_course_id is not None:
            state.current_course_id = current_course_id
        if current_topic is not None:
            state.current_topic = current_topic
        if confusion_signals is not None:
            state.confusion_signals = confusion_signals
        if learning_style is not None:
            state.learning_style = learning_style
        if context_summary is not None:
            state.context_summary = context_summary
        
        state.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(state)
        
        return state
    
    def get_student_progress(
        self,
        student_id: uuid.UUID,
        course_id: uuid.UUID,
        topic: str
    ) -> Optional[StudentProgress]:
        """Get progress for specific topic"""
        return self.db.query(StudentProgress).filter(
            StudentProgress.student_id == student_id,
            StudentProgress.course_id == course_id,
            StudentProgress.topic == topic
        ).first()
    
    def update_progress(
        self,
        student_id: uuid.UUID,
        course_id: uuid.UUID,
        topic: str,
        mastery_delta: float = 0.0,
        question_asked: bool = False,
        correct_answer: bool = False
    ) -> StudentProgress:
        """Update student progress for a topic"""
        progress = self.get_student_progress(student_id, course_id, topic)
        
        if not progress:
            progress = StudentProgress(
                student_id=student_id,
                course_id=course_id,
                topic=topic,
                mastery_level=0.0,
                questions_asked=0,
                correct_answers=0
            )
            self.db.add(progress)
        
        # Update metrics
        if question_asked:
            progress.questions_asked += 1
        if correct_answer:
            progress.correct_answers += 1
        
        # Update mastery level (simple exponential moving average)
        if mastery_delta != 0:
            progress.mastery_level = min(1.0, max(0.0, progress.mastery_level + mastery_delta))
        
        progress.last_interaction = datetime.utcnow()
        self.db.commit()
        self.db.refresh(progress)
        
        return progress
    
    def detect_confusion(self, messages: list) -> int:
        """Detect confusion signals from conversation"""
        confusion_keywords = [
            "confused", "don't understand", "what do you mean",
            "can you explain", "i'm lost", "unclear", "confusing"
        ]
        
        confusion_count = 0
        recent_messages = messages[-4:]  # Last 4 messages
        
        for msg in recent_messages:
            if msg["role"] == "user":
                content_lower = msg["content"].lower()
                if any(keyword in content_lower for keyword in confusion_keywords):
                    confusion_count += 1
        
        return confusion_count
    
    def infer_learning_style(self, student_id: uuid.UUID) -> Dict:
        """Infer learning style from interaction patterns"""
        # Simple heuristics - can be improved with ML
        state = self.get_student_state(student_id)
        
        if not state or not state.learning_style:
            return {
                "prefers_examples": True,
                "pace": "medium",
                "detail_level": "moderate"
            }
        
        return state.learning_style
    
    def get_course_by_code(self, course_code: str) -> Optional[Course]:
        """Get course by code"""
        return self.db.query(Course).filter(Course.code == course_code).first()
    
    def create_course(
        self,
        code: str,
        name: str,
        department: Optional[str] = None,
        syllabus_version: Optional[str] = None
    ) -> Course:
        """Create new course"""
        course = Course(
            code=code,
            name=name,
            department=department,
            syllabus_version=syllabus_version
        )
        self.db.add(course)
        self.db.commit()
        self.db.refresh(course)
        return course
