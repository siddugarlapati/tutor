from workers.celery_app import celery_app
from datetime import datetime, timedelta
from sqlalchemy import func
from typing import Dict

from app.models.database import SessionLocal, ChatSession, ChatMessage, Student, DailyAnalytics

@celery_app.task(name='workers.analytics.aggregate_daily_analytics')
def aggregate_daily_analytics() -> Dict:
    """Aggregate daily analytics from chat sessions"""
    
    db = SessionLocal()
    
    try:
        # Get yesterday's date
        yesterday = (datetime.utcnow() - timedelta(days=1)).date()
        start_time = datetime.combine(yesterday, datetime.min.time())
        end_time = datetime.combine(yesterday, datetime.max.time())
        
        # Count unique students
        total_students = db.query(func.count(func.distinct(ChatSession.student_id))).filter(
            ChatSession.started_at >= start_time,
            ChatSession.started_at <= end_time
        ).scalar()
        
        # Count total messages
        total_messages = db.query(func.count(ChatMessage.id)).join(ChatSession).filter(
            ChatSession.started_at >= start_time,
            ChatSession.started_at <= end_time
        ).scalar()
        
        # Calculate average session length
        sessions = db.query(ChatSession).filter(
            ChatSession.started_at >= start_time,
            ChatSession.started_at <= end_time,
            ChatSession.ended_at.isnot(None)
        ).all()
        
        if sessions:
            session_lengths = [
                (s.ended_at - s.started_at).total_seconds() / 60
                for s in sessions
            ]
            avg_session_length = sum(session_lengths) / len(session_lengths)
        else:
            avg_session_length = 0.0
        
        # Get top topics
        topic_counts = {}
        for session in db.query(ChatSession).filter(
            ChatSession.started_at >= start_time,
            ChatSession.started_at <= end_time
        ).all():
            if session.topics_covered:
                for topic in session.topics_covered:
                    topic_counts[topic] = topic_counts.get(topic, 0) + 1
        
        top_topics = [
            {"topic": topic, "count": count}
            for topic, count in sorted(topic_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        ]
        
        # Calculate average response time
        messages = db.query(ChatMessage).join(ChatSession).filter(
            ChatSession.started_at >= start_time,
            ChatSession.started_at <= end_time,
            ChatMessage.role == 'assistant',
            ChatMessage.latency_ms.isnot(None)
        ).all()
        
        if messages:
            avg_response_time = sum(m.latency_ms for m in messages) / len(messages)
        else:
            avg_response_time = 0.0
        
        # Store analytics
        analytics = DailyAnalytics(
            date=yesterday,
            total_students=total_students or 0,
            total_messages=total_messages or 0,
            avg_session_length_min=avg_session_length,
            top_topics=top_topics,
            avg_response_time_ms=avg_response_time
        )
        
        # Upsert (replace if exists)
        existing = db.query(DailyAnalytics).filter(DailyAnalytics.date == yesterday).first()
        if existing:
            db.delete(existing)
        
        db.add(analytics)
        db.commit()
        
        return {
            'status': 'completed',
            'date': yesterday.isoformat(),
            'total_students': total_students,
            'total_messages': total_messages
        }
    
    finally:
        db.close()
