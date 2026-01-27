from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List
import uuid

from app.models.database import get_db, StudentProgress, Student, Course
from app.services.state_service import StateService

router = APIRouter(prefix="/api/progress", tags=["progress"])

class ProgressResponse(BaseModel):
    topic: str
    course_code: str
    mastery_level: float
    questions_asked: int
    correct_answers: int
    last_interaction: str

class StudentProgressSummary(BaseModel):
    student_id: str
    total_topics: int
    avg_mastery: float
    total_questions: int
    progress_by_course: List[dict]

@router.get("/student/{student_id}", response_model=StudentProgressSummary)
async def get_student_progress(student_id: str, db: Session = Depends(get_db)):
    """Get overall progress for a student"""
    
    state_service = StateService(db)
    student = db.query(Student).filter(Student.student_id == student_id).first()
    
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )
    
    progress_records = db.query(StudentProgress).filter(
        StudentProgress.student_id == student.id
    ).all()
    
    if not progress_records:
        return StudentProgressSummary(
            student_id=student_id,
            total_topics=0,
            avg_mastery=0.0,
            total_questions=0,
            progress_by_course=[]
        )
    
    # Calculate aggregates
    total_topics = len(progress_records)
    avg_mastery = sum(p.mastery_level for p in progress_records) / total_topics
    total_questions = sum(p.questions_asked for p in progress_records)
    
    # Group by course
    course_progress = {}
    for progress in progress_records:
        course = db.query(Course).filter(Course.id == progress.course_id).first()
        course_code = course.code if course else "Unknown"
        
        if course_code not in course_progress:
            course_progress[course_code] = {
                "course_code": course_code,
                "topics": [],
                "avg_mastery": 0.0
            }
        
        course_progress[course_code]["topics"].append({
            "topic": progress.topic,
            "mastery_level": progress.mastery_level,
            "questions_asked": progress.questions_asked
        })
    
    # Calculate average mastery per course
    for course_code in course_progress:
        topics = course_progress[course_code]["topics"]
        course_progress[course_code]["avg_mastery"] = sum(
            t["mastery_level"] for t in topics
        ) / len(topics)
    
    return StudentProgressSummary(
        student_id=student_id,
        total_topics=total_topics,
        avg_mastery=avg_mastery,
        total_questions=total_questions,
        progress_by_course=list(course_progress.values())
    )

@router.get("/student/{student_id}/course/{course_code}", response_model=List[ProgressResponse])
async def get_course_progress(student_id: str, course_code: str, db: Session = Depends(get_db)):
    """Get progress for a specific course"""
    
    student = db.query(Student).filter(Student.student_id == student_id).first()
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )
    
    course = db.query(Course).filter(Course.code == course_code).first()
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )
    
    progress_records = db.query(StudentProgress).filter(
        StudentProgress.student_id == student.id,
        StudentProgress.course_id == course.id
    ).all()
    
    return [
        ProgressResponse(
            topic=p.topic,
            course_code=course_code,
            mastery_level=p.mastery_level,
            questions_asked=p.questions_asked,
            correct_answers=p.correct_answers,
            last_interaction=p.last_interaction.isoformat()
        )
        for p in progress_records
    ]
