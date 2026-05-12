"""
JARVIS API — Memory Schemas
"""
from typing import Optional, Dict, Any, List
from pydantic import BaseModel
from jarvis_api.schemas.common import BaseResponse

class MemorySearchRequest(BaseModel):
    query: str
    top_k: int = 5
    session_id: Optional[str] = None

class MemoryStoreRequest(BaseModel):
    content: str
    metadata: Optional[Dict[str, Any]] = None

class MemorySearchResponse(BaseResponse):
    query: str
    results: List[Dict[str, Any]]
    
class MemoryStoreResponse(BaseResponse):
    memory_id: str
    message: str
