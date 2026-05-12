"""
JARVIS API — Common Schemas
"""
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, ConfigDict


class BaseResponse(BaseModel):
    success: bool
    error: Optional[str] = None
    error_code: Optional[str] = None
    request_id: Optional[str] = None
    
    model_config = ConfigDict(extra="allow")

class StandardResponse(BaseResponse):
    message: Optional[str] = None
    data: Optional[Dict[str, Any]] = None

class ErrorResponse(BaseResponse):
    success: bool = False
    details: Optional[Dict[str, Any]] = None
