"""
System API Router
=================
Core configuration queries, API health checks, and admin controls.
"""
from fastapi import APIRouter, Depends

from jarvis_api.schemas.system import SystemStatusResponse, ProvidersResponse
from jarvis_api.services.jarvis_bridge import get_system_status
from jarvis_api.services.llm_router import router as llm_router
from jarvis_api.config import config
from jarvis_api.auth import require_auth, require_admin

router = APIRouter(prefix="/system", tags=["System"])


@router.get("/status", response_model=SystemStatusResponse)
async def system_status_endpoint(role: str = Depends(require_auth)):
    """Get core JARVIS running status."""
    core_status = get_system_status()
    
    return SystemStatusResponse(
        success=True,
        status=core_status.get("status", "unknown"),
        version="API v1.0.0",
        uptime_minutes=core_status.get("uptime", 0),
        degraded_mode=core_status.get("status") != "online",
        components={
            "emotional_state": str(core_status.get("emotional_state", "neutral")),
            "immune_system": str(core_status.get("immune_system", "offline")),
            "cns": str(core_status.get("cns", "offline"))
        }
    )

@router.get("/config-safe")
async def get_safe_config(role: str = Depends(require_auth)):
    """Export safe client-side config metadata (no secrets)."""
    return {"success": True, "config": config.get_safe_dict()}

@router.get("/providers", response_model=ProvidersResponse)
async def list_providers(role: str = Depends(require_auth)):
    """List loaded LLM fallback providers."""
    reports = llm_router.get_status_report()
    
    # Try getting the first active fallback
    try:
        primary = llm_router.get_next_available_provider()
    except:
        primary = "none (DEGRADED MODE)"
        
    return ProvidersResponse(
        success=True,
        primary_provider=primary,
        providers=reports
    )

@router.post("/reload")
async def force_reload_brain(role: str = Depends(require_admin)):
    """ADMIN ONLY: Force a hot-reload of the core JARVIS bridge."""
    import jarvis_api.services.jarvis_bridge as bridge
    
    # Reset singleton state
    with bridge._jarvis_lock:
        bridge._jarvis_initialized = False
        bridge._jarvis_brain = None
        ok = bridge.initialize_brain()
        
    if ok:
        return {"success": True, "message": "JARVIS Brain hot-reloaded successfully"}
    return {"success": False, "message": "JARVIS Brain reload failed — system degraded"}

