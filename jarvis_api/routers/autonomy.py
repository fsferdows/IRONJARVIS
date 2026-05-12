from fastapi import APIRouter, HTTPException
from typing import Dict, Any
from jarvis_api.services.jarvis_bridge import get_brain

router = APIRouter(prefix="/system/autonomy", tags=["autonomy"])

@router.get("/status")
async def get_autonomy_status() -> Dict[str, Any]:
    """Get status of all autonomous loops."""
    brain = get_brain()
    if not hasattr(brain, 'autonomy'):
        raise HTTPException(status_code=500, detail="Autonomy Manager not initialized in Brain.")
    
    return brain.autonomy.get_status()

@router.post("/unleash")
async def unleash_autonomy() -> Dict[str, Any]:
    """Activate all autonomous agentic loops."""
    brain = get_brain()
    if not hasattr(brain, 'autonomy'):
        raise HTTPException(status_code=500, detail="Autonomy Manager not initialized in Brain.")
    
    return brain.autonomy.unleash_full_autonomy()

@router.post("/restrain")
async def restrain_autonomy() -> Dict[str, Any]:
    """Deactivate all autonomous agentic loops."""
    brain = get_brain()
    if not hasattr(brain, 'autonomy'):
        raise HTTPException(status_code=500, detail="Autonomy Manager not initialized in Brain.")
    
    return brain.autonomy.restrain_autonomy()
