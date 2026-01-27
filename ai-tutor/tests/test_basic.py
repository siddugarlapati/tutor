"""Basic tests for AI Tutor system"""

import pytest
from app.config import get_settings
from app.services.rag_service import rag_service

def test_config_loads():
    """Test that configuration loads correctly"""
    settings = get_settings()
    assert settings.APP_NAME == "AI Tutor"
    assert settings.LLM_MODEL is not None
    assert settings.DATABASE_URL is not None

def test_rag_embedding():
    """Test that RAG service can generate embeddings"""
    text = "Python is a programming language"
    embedding = rag_service.embed_text(text)
    
    assert len(embedding) == 384  # all-MiniLM-L6-v2 dimension
    assert all(isinstance(x, float) for x in embedding)

def test_rag_add_and_retrieve():
    """Test adding content and retrieving it"""
    # Add test content
    test_text = "Machine learning is a subset of artificial intelligence"
    rag_service.add_syllabus_content(
        text=test_text,
        course_code="TEST101",
        topic="ML Basics"
    )
    
    # Retrieve
    results = rag_service.retrieve_context(
        query="What is machine learning?",
        course_code="TEST101"
    )
    
    assert len(results) > 0
    assert any("machine learning" in r["text"].lower() for r in results)

def test_prompt_building():
    """Test prompt template building"""
    from app.prompts.tutor_prompt import build_system_prompt
    
    prompt = build_system_prompt(
        course_name="Computer Science 101",
        current_topic="Python Basics",
        mastery_level=0.5,
        confusion_signals=0
    )
    
    assert "Computer Science 101" in prompt
    assert "Python Basics" in prompt
    assert "tutor" in prompt.lower()

def test_topic_extraction():
    """Test topic extraction from messages"""
    from app.prompts.tutor_prompt import extract_topic_from_message
    
    message = "Can you explain how linked lists work?"
    topic = extract_topic_from_message(message)
    
    assert topic == "data structures"

@pytest.mark.asyncio
async def test_llm_service_mock():
    """Test LLM service with mock (doesn't require actual LLM)"""
    from app.services.llm_service import LLMService
    
    # This will fail if LLM is not running, which is expected in CI
    # In real tests, you'd mock the HTTP client
    service = LLMService()
    assert service.model is not None
    assert service.base_url is not None

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
