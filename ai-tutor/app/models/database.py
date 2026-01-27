from sqlalchemy import create_engine, Column, String, Integer, Float, Boolean, DateTime, Text, ARRAY, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import uuid

from app.config import get_settings

settings = get_settings()

engine = create_engine(
    settings.DATABASE_URL,
    pool_size=settings.DB_POOL_SIZE,
    max_overflow=settings.DB_MAX_OVERFLOW,
    pool_pre_ping=True
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Database Models

class Student(Base):
    __tablename__ = "students"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    student_id = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    department = Column(String(100))
    year = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_active = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    progress = relationship("StudentProgress", back_populates="student", cascade="all, delete-orphan")
    sessions = relationship("ChatSession", back_populates="student", cascade="all, delete-orphan")
    state = relationship("StudentState", back_populates="student", uselist=False, cascade="all, delete-orphan")

class Course(Base):
    __tablename__ = "courses"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    code = Column(String(20), unique=True, nullable=False)
    name = Column(String(255), nullable=False)
    department = Column(String(100))
    syllabus_version = Column(String(20))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    progress = relationship("StudentProgress", back_populates="course")
    sessions = relationship("ChatSession", back_populates="course")

class StudentProgress(Base):
    __tablename__ = "student_progress"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    student_id = Column(UUID(as_uuid=True), ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    course_id = Column(UUID(as_uuid=True), ForeignKey("courses.id", ondelete="CASCADE"), nullable=False)
    topic = Column(String(255), nullable=False)
    mastery_level = Column(Float, default=0.0)
    questions_asked = Column(Integer, default=0)
    correct_answers = Column(Integer, default=0)
    last_interaction = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    student = relationship("Student", back_populates="progress")
    course = relationship("Course", back_populates="progress")
    
    __table_args__ = (
        {'sqlite_autoincrement': True},
    )

class ChatSession(Base):
    __tablename__ = "chat_sessions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    student_id = Column(UUID(as_uuid=True), ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    course_id = Column(UUID(as_uuid=True), ForeignKey("courses.id"))
    started_at = Column(DateTime, default=datetime.utcnow)
    ended_at = Column(DateTime)
    message_count = Column(Integer, default=0)
    topics_covered = Column(ARRAY(Text))
    
    # Relationships
    student = relationship("Student", back_populates="sessions")
    course = relationship("Course", back_populates="sessions")
    messages = relationship("ChatMessage", back_populates="session", cascade="all, delete-orphan")

class ChatMessage(Base):
    __tablename__ = "chat_messages"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("chat_sessions.id", ondelete="CASCADE"), nullable=False)
    role = Column(String(20), nullable=False)  # 'user' or 'assistant'
    content = Column(Text, nullable=False)
    sources = Column(JSONB)
    tokens_used = Column(Integer)
    latency_ms = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    session = relationship("ChatSession", back_populates="messages")

class StudentState(Base):
    __tablename__ = "student_state"
    
    student_id = Column(UUID(as_uuid=True), ForeignKey("students.id", ondelete="CASCADE"), primary_key=True)
    current_course_id = Column(UUID(as_uuid=True), ForeignKey("courses.id"))
    current_topic = Column(String(255))
    confusion_signals = Column(Integer, default=0)
    learning_style = Column(JSONB)
    context_summary = Column(Text)
    updated_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    student = relationship("Student", back_populates="state")

class KnowledgeSource(Base):
    __tablename__ = "knowledge_sources"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    source_type = Column(String(20), nullable=False, index=True)  # 'syllabus', 'web', 'textbook'
    url = Column(Text)
    title = Column(String(500))
    content_hash = Column(String(64), unique=True, index=True)
    crawled_at = Column(DateTime)
    last_verified = Column(DateTime)
    is_active = Column(Boolean, default=True)
    metadata = Column(JSONB)

class DailyAnalytics(Base):
    __tablename__ = "daily_analytics"
    
    date = Column(DateTime, primary_key=True)
    total_students = Column(Integer)
    total_messages = Column(Integer)
    avg_session_length_min = Column(Float)
    top_topics = Column(JSONB)
    avg_response_time_ms = Column(Float)

# Database dependency for FastAPI
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Initialize database
def init_db():
    Base.metadata.create_all(bind=engine)
