"""
JARVIS API — System Schemas
"""
from typing import Optional, Dict, Any, List
from pydantic import BaseModel
from jarvis_api.schemas.common import BaseResponse

class SystemStatusResponse(BaseResponse):
    status: str
    version: str
    uptime_minutes: float
    degraded_mode: bool
    components: Dict[str, str]

class HealthResponse(BaseResponse):
    healthy: bool
    details: Dict[str, Any]

class ProviderStatus(BaseModel):
    name: str
    enabled: bool
    status: str
    error_count: int

class ProvidersResponse(BaseResponse):
    primary_provider: str
    providers: List[ProviderStatus]

class AgentsStatusResponse(BaseResponse):
    active_count: int
    agents: List[Dict[str, Any]]
