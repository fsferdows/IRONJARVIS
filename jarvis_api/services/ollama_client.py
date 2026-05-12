"""
Ollama Client Service
=====================
Direct interaction with local Ollama APIs.
"""

import httpx
import time
from typing import Dict, Any, List, Optional, AsyncGenerator

from jarvis_api.config import config
from jarvis_api.logging_config import get_logger

logger = get_logger("ollama")

class OllamaClient:
    def __init__(self):
        self.base_url = config.OLLAMA_BASE_URL.rstrip('/')
        self.timeout = httpx.Timeout(config.OLLAMA_TIMEOUT)
        
    async def is_healthy(self) -> bool:
        """Check if Ollama daemon is reachable."""
        try:
            async with httpx.AsyncClient(timeout=2.0) as client:
                res = await client.get(self.base_url)
                return res.status_code == 200
        except Exception:
            return False
            
    async def list_models(self) -> List[str]:
        """Get names of available models."""
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                res = await client.get(f"{self.base_url}/api/tags")
                res.raise_for_status()
                data = res.json()
                return [m.get("name") for m in data.get("models", [])]
        except Exception as e:
            logger.warning(f"Error listing Ollama models: {e}")
            return []
            
    async def generate_chat(self, prompt: str, system: Optional[str] = None, 
                            model: Optional[str] = None) -> str:
        """Generate a complete completion (no streaming)."""
        target_model = model or config.OLLAMA_DEFAULT_MODEL
        payload = {
            "model": target_model,
            "prompt": prompt,
            "stream": False
        }
        if system:
            payload["system"] = system
            
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            res = await client.post(f"{self.base_url}/api/generate", json=payload)
            res.raise_for_status()
            data = res.json()
            return data.get("response", "")
            
    async def generate_stream(self, prompt: str, system: Optional[str] = None, 
                              model: Optional[str] = None) -> AsyncGenerator[str, None]:
        """Generate response via async streaming."""
        target_model = model or config.OLLAMA_DEFAULT_MODEL
        payload = {
            "model": target_model,
            "prompt": prompt,
            "stream": True
        }
        if system:
            payload["system"] = system
            
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            async with client.stream("POST", f"{self.base_url}/api/generate", json=payload) as response:
                response.raise_for_status()
                import json
                async for line in response.aiter_lines():
                    if line:
                        try:
                            chunk = json.loads(line)
                            yield chunk.get("response", "")
                        except json.JSONDecodeError:
                            continue

ollama = OllamaClient()
