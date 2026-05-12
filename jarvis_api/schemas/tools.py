"""
JARVIS API — Tools Schemas
"""
from typing import Optional, Dict, Any, List
from pydantic import BaseModel
from jarvis_api.schemas.common import BaseResponse

class ToolRunRequest(BaseModel):
    action: str
    params: Dict[str, Any]
    user_id: str = "api_user"

class ToolRunResponse(BaseResponse):
    action: str
    result: Any
    message: Optional[str] = None

class ToolListResponse(BaseResponse):
    tools: List[str]
    descriptions: Dict[str, str]
