"""
JARVIS API — Chat Schemas
"""
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, ConfigDict
from jarvis_api.schemas.common import BaseResponse

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    user_id: Optional[str] = "api_user"
    metadata: Optional[Dict[str, Any]] = None

class ChatResponse(BaseResponse):
    response: str
    provider: str
    actions: List[Dict[str, Any]] = []
    session_id: Optional[str] = None
    timing_ms: Optional[int] = None
    
class ChatSessionCreate(BaseModel):
    user_id: str
    title: Optional[str] = None
    
class ChatSessionResponse(BaseResponse):
    session_id: str
    title: Optional[str] = None
    history: List[Dict[str, Any]] = []
