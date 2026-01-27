import httpx
import time
from typing import List, Dict, Optional
from app.config import get_settings

settings = get_settings()

class LLMService:
    def __init__(self):
        self.base_url = settings.LLM_URL
        self.model = settings.LLM_MODEL
        self.temperature = settings.LLM_TEMPERATURE
        self.max_tokens = settings.LLM_MAX_TOKENS
        self.timeout = settings.LLM_TIMEOUT
    
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> Dict:
        """Generate response from LLM"""
        start_time = time.time()
        
        # Build messages
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        # Prepare request
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature or self.temperature,
            "max_tokens": max_tokens or self.max_tokens,
            "stream": False
        }
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/api/chat",
                    json=payload
                )
                response.raise_for_status()
                result = response.json()
            
            latency_ms = int((time.time() - start_time) * 1000)
            
            return {
                "content": result["message"]["content"],
                "tokens_used": result.get("eval_count", 0) + result.get("prompt_eval_count", 0),
                "latency_ms": latency_ms,
                "model": self.model
            }
        
        except httpx.TimeoutException:
            return {
                "content": "I'm sorry, the system is taking too long to respond. Please try again.",
                "tokens_used": 0,
                "latency_ms": self.timeout * 1000,
                "error": "timeout"
            }
        except Exception as e:
            return {
                "content": f"I'm sorry, I encountered an error: {str(e)}",
                "tokens_used": 0,
                "latency_ms": int((time.time() - start_time) * 1000),
                "error": str(e)
            }
    
    async def generate_with_history(
        self,
        current_message: str,
        history: List[Dict[str, str]],
        system_prompt: str
    ) -> Dict:
        """Generate response with conversation history"""
        start_time = time.time()
        
        # Build messages with history
        messages = [{"role": "system", "content": system_prompt}]
        
        # Add history (last N messages)
        for msg in history[-settings.MAX_CONVERSATION_HISTORY:]:
            messages.append({
                "role": msg["role"],
                "content": msg["content"]
            })
        
        # Add current message
        messages.append({"role": "user", "content": current_message})
        
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "stream": False
        }
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/api/chat",
                    json=payload
                )
                response.raise_for_status()
                result = response.json()
            
            latency_ms = int((time.time() - start_time) * 1000)
            
            return {
                "content": result["message"]["content"],
                "tokens_used": result.get("eval_count", 0) + result.get("prompt_eval_count", 0),
                "latency_ms": latency_ms,
                "model": self.model
            }
        
        except Exception as e:
            return {
                "content": f"I'm sorry, I encountered an error: {str(e)}",
                "tokens_used": 0,
                "latency_ms": int((time.time() - start_time) * 1000),
                "error": str(e)
            }
    
    async def health_check(self) -> bool:
        """Check if LLM service is available"""
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                response = await client.get(f"{self.base_url}/api/tags")
                return response.status_code == 200
        except:
            return False

# Singleton instance
llm_service = LLMService()
