"""
JARVIS API Health Route
=======================
Root-level unauthenticated health ping.
"""
from fastapi import APIRouter
from jarvis_api.schemas.system import HealthResponse
from jarvis_api.services.health_service import get_full_health

router = APIRouter(tags=["Health"])

@router.get("/health", response_model=HealthResponse)
async def health_ping():
    """Unauthenticated fast path to check container/API health."""
    health_data = get_full_health()
    return HealthResponse(
        success=True,
        healthy=health_data["healthy"],
        details=health_data["details"]
    )
