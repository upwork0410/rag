"""LLM client for content generation"""

import httpx
from typing import Dict, Any, Optional
from app.core.config import settings
from app.core.exceptions import LLMServiceError
from app.core.logging import get_logger

logger = get_logger(__name__)


class LLMClient:
    """Client for LLM service communication"""
    
    def __init__(self):
        self.base_url = settings.INTERNAL_LLM_URL
        self.token = settings.INTERNAL_LLM_TOKEN
        self.timeout = settings.LLM_TIMEOUT
        self.max_retries = settings.LLM_MAX_RETRIES
    
    async def generate(self, prompt: str, context: Dict[str, Any]) -> str:
        """Generate content using LLM service"""
        
        payload = {
            "prompt": prompt,
            "max_tokens": context.get("max_tokens", 1000),
            "temperature": context.get("temperature", 0.7),
            "model": settings.LLM_MODEL_NAME
        }
        
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    self.base_url,
                    json=payload,
                    headers=headers
                )
                
                if response.status_code == 200:
                    result = response.json()
                    return result.get("content", "")
                else:
                    raise LLMServiceError(
                        f"LLM service returned status {response.status_code}",
                        response.text
                    )
                    
        except httpx.RequestError as e:
            logger.error(f"LLM service request failed: {e}")
            raise LLMServiceError("Failed to connect to LLM service", str(e))
        except Exception as e:
            logger.error(f"Unexpected error in LLM client: {e}")
            raise LLMServiceError("Unexpected error in LLM service", str(e))
    
    async def health_check(self) -> bool:
        """Check if LLM service is healthy"""
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                # Try to reach the health endpoint or base URL
                health_url = self.base_url.replace("/generate", "/health")
                response = await client.get(health_url)
                return response.status_code == 200
        except:
            return False