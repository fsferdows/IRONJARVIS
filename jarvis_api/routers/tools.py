"""
Tools API Router
================
Execute raw internal core tools like search/system queries directly.
"""
from fastapi import APIRouter, Depends, HTTPException
from typing import Any

from jarvis_api.schemas.tools import ToolRunRequest, ToolRunResponse, ToolListResponse
from jarvis_api.services.tool_service import run_tool_safe, get_allowed_tools
from jarvis_api.auth import require_auth, Role
from jarvis_api.exceptions import ToolNotAllowedError

router = APIRouter(prefix="/tools", tags=["Tools"])


@router.get("/list", response_model=ToolListResponse)
async def list_available_tools(role: Role = Depends(require_auth)):
    """List available and whitelisted primitive tool commands."""
    tools = get_allowed_tools()
    return ToolListResponse(
        success=True,
        tools=list(tools.keys()),
        descriptions=tools
    )

@router.post("/run", response_model=ToolRunResponse)
async def execute_tool(req: ToolRunRequest, role: Role = Depends(require_auth)):
    """Execute a single internal tool securely."""
    is_admin = (role == Role.ADMIN)
    
    try:
        res = run_tool_safe(req.action, req.params, is_admin=is_admin)
        msg = f"Tool '{req.action}' executed."
        
        # If response is a dict from JARVIS action
        if isinstance(res, dict):
             msg = res.get("message") or res.get("output") or msg
             
        return ToolRunResponse(
            success=True,
            action=req.action,
            result=res,
            message=msg
        )
    except ToolNotAllowedError as e:
        raise HTTPException(status_code=403, detail=e.message)
    except Exception as e:
        return ToolRunResponse(
            success=False,
            action=req.action,
            result=str(e),
            error=str(e)
        )
