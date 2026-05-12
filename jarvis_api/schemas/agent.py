"""
JARVIS API — Agent Schemas
"""
from typing import Optional, Dict, Any, List
from pydantic import BaseModel
from jarvis_api.schemas.common import BaseResponse

class AgentRunRequest(BaseModel):
    goal: str
    context: Optional[Dict[str, Any]] = None
    user_id: str = "api_user"

class AgentPlanRequest(BaseModel):
    goal: str
    context: Optional[Dict[str, Any]] = None

class AgentTaskResponse(BaseResponse):
    task_id: str
    status: str
    goal: str
    message: Optional[str] = None
    steps: Optional[List[Dict[str, Any]]] = None

class AgentTaskListResponse(BaseResponse):
    tasks: List[Dict[str, Any]]
