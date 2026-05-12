"""
Chat API Router
===============
Handles standard text chat processing via the core brain.
"""
from fastapi import APIRouter, Depends
from typing import Dict, Any

from jarvis_api.schemas.chat import ChatRequest, ChatResponse
from jarvis_api.services.jarvis_bridge import process_chat
from jarvis_api.auth import require_auth
from jarvis_api.logging_config import get_logger

logger = get_logger("router.chat")
router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest, role: str = Depends(require_auth)):
    """
    Send a natural language prompt to JARVIS.
    """
    logger.info(f"Chat received from {request.user_id} (session_id={request.session_id})")
    
    # Send directly to JARVIS process_command bridging
    import time
    start = time.time()
    result = await process_chat(
        request.message, 
        session_id=request.session_id,
        user_id=request.user_id,
        metadata=request.metadata
    )
    timing = int((time.time() - start) * 1000)
    
    msg = result.get("message", "No response generated.")
    # Extract provider for telemetry, defaulting to core fallback "ollama" if unknown
    provider = result.get("provider", "ollama")
    actions = result.get("actions", [])
    
    return ChatResponse(
        success=True,
        response=msg,
        provider=provider,
        actions=actions,
        session_id=request.session_id,
        timing_ms=timing
    )
