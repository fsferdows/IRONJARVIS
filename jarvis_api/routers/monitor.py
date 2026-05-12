"""
Monitor API Router
==================
Real-time health telemetry across OS and LLM components.
"""
from fastapi import APIRouter, Depends

from jarvis_api.schemas.system import HealthResponse
from jarvis_api.services.health_service import get_full_health
from jarvis_api.auth import require_auth
from jarvis_api.logging_config import get_logger

router = APIRouter(prefix="/monitor", tags=["Monitor"])


@router.get("/metrics", response_model=HealthResponse)
async def monitor_metrics_endpoint(role: str = Depends(require_auth)):
    """Gather complete JARVIS and server diagnostics."""
    health_data = get_full_health()
    return HealthResponse(
        success=True,
        healthy=health_data["healthy"],
        details=health_data["details"]
    )
