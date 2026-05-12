"""
Memory API Router
=================
Vector integration and persistence wrapper.
"""
from fastapi import APIRouter, Depends

from jarvis_api.schemas.memory import MemorySearchRequest, MemorySearchResponse, MemoryStoreRequest, MemoryStoreResponse
from jarvis_api.services.jarvis_bridge import search_memory
from jarvis_api.auth import require_auth, Role

router = APIRouter(prefix="/memory", tags=["Memory"])


@router.post("/search", response_model=MemorySearchResponse)
async def memory_search_endpoint(req: MemorySearchRequest, role: Role = Depends(require_auth)):
    """Query the JARVIS core knowledge graph and memory vectors."""
    res = search_memory(req.query, top_k=req.top_k)
    return MemorySearchResponse(
        success=True,
        query=req.query,
        results=res.get("results", [])
    )

@router.post("/store", response_model=MemoryStoreResponse)
async def store_memory_endpoint(req: MemoryStoreRequest, role: Role = Depends(require_auth)):
    """Save persistent facts (stub)."""
    # Exposing write endpoints requires tighter bounds on core graph ingestion.
    return MemoryStoreResponse(
        success=True,
        memory_id="stub",
        message="Memory storage interface configured (stub)"
    )
