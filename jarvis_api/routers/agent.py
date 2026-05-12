"""
Agent API Router
================
Starts autonomous tasks matching JARVIS Google Antigravity/Mission Control mode.
"""
import uuid
import asyncio
from fastapi import APIRouter, Depends, HTTPException
from typing import Dict, Any

from jarvis_api.schemas.agent import AgentRunRequest, AgentTaskResponse, AgentTaskListResponse
from jarvis_api.services.task_service import store, background_task_runner
from jarvis_api.auth import require_operator_or_admin
from jarvis_api.config import config
from jarvis_api.logging_config import get_logger

logger = get_logger("router.agent")
router = APIRouter(prefix="/agent", tags=["Agent Operations"])


@router.post("/run", response_model=AgentTaskResponse)
async def run_agent_task_endpoint(
    request: AgentRunRequest, 
    role: str = Depends(require_operator_or_admin)
):
    """Start an autonomous agent task in the background."""
    task_id = f"task_{uuid.uuid4().hex[:12]}"
    
    task_record = {
        "task_id": task_id,
        "goal": request.goal,
        "status": "queued",
        "user_id": request.user_id,
        "context": request.context or {}
    }
    
    # Store the task
    try:
        store.add(task_record)
    except Exception as e:
        raise HTTPException(status_code=429, detail=str(e))
        
    # Kick off background runner asynchronously
    asyncio.create_task(background_task_runner(task_id, request.goal, request.context))
    
    logger.info(f"Spawned autonomous task {task_id}: {request.goal}")
    return AgentTaskResponse(
        success=True,
        task_id=task_id,
        status="queued",
        goal=request.goal,
        message="Task accepted and started in background."
    )

@router.get("/tasks", response_model=AgentTaskListResponse)
async def list_agent_tasks(role: str = Depends(require_operator_or_admin)):
    """Get all recent agent tasks."""
    return AgentTaskListResponse(
        success=True,
        tasks=store.list_all()
    )
    
@router.get("/task/{task_id}", response_model=AgentTaskResponse)
async def get_agent_task(task_id: str, role: str = Depends(require_operator_or_admin)):
    """Get status of a specific task."""
    t = store.get(task_id)
    if not t:
        raise HTTPException(status_code=404, detail="Task not found")
        
    return AgentTaskResponse(
        success=True,
        task_id=t["task_id"],
        status=t["status"],
        goal=t["goal"],
        message=t.get("message"),
        steps=t.get("steps")
    )
