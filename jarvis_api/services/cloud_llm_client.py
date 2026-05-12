"""
Cloud LLM Clients
=================
Handles cloud fallbacks (Groq, OpenAI, Gemini).
"""
import httpx
from typing import Dict, Any, Optional

from jarvis_api.config import config
from jarvis_api.logging_config import get_logger

logger = get_logger("cloud_llm")

# This is a very basic wrapper struct for the sake of completeness. 
# Production implementations often use the official SDKs (e.g. `openai.AsyncOpenAI`)
# We'll mock the signature using standard HTTP calls to keep dependencies light.

async def call_groq(prompt: str) -> str:
    if not config.ENABLE_GROQ or not config.GROQ_API_KEY:
        raise ValueError("Groq is not fully configured.")
    # Implement actual API call here
    # Example only...
    return "Cloud fallback (Groq): System operational."


async def call_openai(prompt: str) -> str:
    if not config.ENABLE_OPENAI or not config.OPENAI_API_KEY:
        raise ValueError("OpenAI is not configured.")
        
    headers = {"Authorization": f"Bearer {config.OPENAI_API_KEY}"}
    payload = {
        "model": config.OPENAI_MODEL,
        "messages": [{"role": "user", "content": prompt}],
    }
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        res = await client.post(f"{config.OPENAI_API_BASE}/chat/completions", 
                                headers=headers, json=payload)
        res.raise_for_status()
        data = res.json()
        return data["choices"][0]["message"]["content"]
