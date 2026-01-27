#!/usr/bin/env python3
"""Test the AI Tutor system end-to-end"""

import sys
sys.path.append('.')

import asyncio
import httpx
from app.config import get_settings

settings = get_settings()

async def test_health():
    """Test health endpoint"""
    print("Testing health endpoint...")
    async with httpx.AsyncClient() as client:
        response = await client.get("http://localhost:8000/health")
        if response.status_code == 200:
            print("✓ Health check passed")
            return True
        else:
            print(f"✗ Health check failed: {response.status_code}")
            return False

async def test_llm_service():
    """Test LLM service"""
    print("\nTesting LLM service...")
    from app.services.llm_service import llm_service
    
    result = await llm_service.generate(
        prompt="What is 2+2?",
        system_prompt="You are a helpful tutor. Answer briefly."
    )
    
    if "error" not in result:
        print(f"✓ LLM service working")
        print(f"  Response: {result['content'][:100]}...")
        print(f"  Latency: {result['latency_ms']}ms")
        return True
    else:
        print(f"✗ LLM service failed: {result.get('error')}")
        return False

async def test_rag_service():
    """Test RAG service"""
    print("\nTesting RAG service...")
    from app.services.rag_service import rag_service
    
    # Add test content
    rag_service.add_syllabus_content(
        text="Python is a high-level programming language known for its simplicity and readability.",
        course_code="CS101",
        topic="Python Basics"
    )
    
    # Retrieve
    results = rag_service.retrieve_context(
        query="What is Python?",
        course_code="CS101"
    )
    
    if results:
        print(f"✓ RAG service working")
        print(f"  Retrieved {len(results)} results")
        return True
    else:
        print("✗ RAG service failed: No results")
        return False

async def test_chat_endpoint():
    """Test chat endpoint"""
    print("\nTesting chat endpoint...")
    
    payload = {
        "student_id": "TEST001",
        "course_code": "CS101",
        "message": "What is Python?"
    }
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(
            "http://localhost:8000/api/chat/message",
            json=payload
        )
        
        if response.status_code == 200:
            data = response.json()
            print("✓ Chat endpoint working")
            print(f"  Session ID: {data['session_id']}")
            print(f"  Response: {data['message'][:100]}...")
            print(f"  Latency: {data['latency_ms']}ms")
            print(f"  Tokens: {data['tokens_used']}")
            return True
        else:
            print(f"✗ Chat endpoint failed: {response.status_code}")
            print(f"  Error: {response.text}")
            return False

async def test_progress_endpoint():
    """Test progress endpoint"""
    print("\nTesting progress endpoint...")
    
    async with httpx.AsyncClient() as client:
        response = await client.get(
            "http://localhost:8000/api/progress/student/TEST001"
        )
        
        if response.status_code == 200:
            data = response.json()
            print("✓ Progress endpoint working")
            print(f"  Total topics: {data['total_topics']}")
            print(f"  Avg mastery: {data['avg_mastery']:.2%}")
            return True
        else:
            print(f"✗ Progress endpoint failed: {response.status_code}")
            return False

async def main():
    print("=== AI Tutor System Test ===\n")
    
    tests = [
        ("Health Check", test_health),
        ("LLM Service", test_llm_service),
        ("RAG Service", test_rag_service),
        ("Chat Endpoint", test_chat_endpoint),
        ("Progress Endpoint", test_progress_endpoint),
    ]
    
    results = []
    
    for name, test_func in tests:
        try:
            result = await test_func()
            results.append((name, result))
        except Exception as e:
            print(f"✗ {name} failed with exception: {e}")
            results.append((name, False))
    
    print("\n=== Test Summary ===")
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed!")
        sys.exit(0)
    else:
        print("\n⚠ Some tests failed")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
