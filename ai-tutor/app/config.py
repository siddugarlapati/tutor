from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    # Application
    APP_NAME: str = "AI Tutor"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Database
    DATABASE_URL: str = "postgresql://tutor_admin:change_me@localhost:5432/ai_tutor"
    DB_POOL_SIZE: int = 20
    DB_MAX_OVERFLOW: int = 40
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_SESSION_TTL: int = 3600  # 1 hour
    
    # Qdrant
    QDRANT_URL: str = "http://localhost:6333"
    QDRANT_COLLECTION_SYLLABUS: str = "syllabus_static"
    QDRANT_COLLECTION_WEB: str = "web_dynamic"
    VECTOR_DIM: int = 384  # all-MiniLM-L6-v2
    
    # LLM
    LLM_URL: str = "http://localhost:11434"
    LLM_MODEL: str = "llama3.1:8b"
    LLM_TEMPERATURE: float = 0.7
    LLM_MAX_TOKENS: int = 1800
    LLM_TIMEOUT: int = 60
    
    # RAG
    RAG_TOP_K_SYLLABUS: int = 4
    RAG_TOP_K_WEB: int = 2
    RAG_CHUNK_SIZE: int = 512
    RAG_CHUNK_OVERLAP: int = 50
    
    # Rate Limiting
    RATE_LIMIT_MESSAGES_PER_MINUTE: int = 10
    RATE_LIMIT_SESSIONS_PER_DAY: int = 50
    
    # Conversation
    MAX_CONVERSATION_HISTORY: int = 6  # Last N turns
    MAX_CONTEXT_TOKENS: int = 8000
    
    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"
    
    # Crawler
    CRAWLER_USER_AGENT: str = "AI-Tutor-Bot/1.0 (Educational; +http://college.edu/bot)"
    CRAWLER_RATE_LIMIT: float = 1.0  # requests per second
    CRAWLER_MAX_DEPTH: int = 2
    
    # Security
    SECRET_KEY: str = "change-this-to-random-secret-key-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours
    
    # Monitoring
    ENABLE_METRICS: bool = True
    METRICS_PORT: int = 9090
    
    class Config:
        env_file = ".env"
        case_sensitive = True

@lru_cache()
def get_settings() -> Settings:
    return Settings()
