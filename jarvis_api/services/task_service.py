"""
Agent Task Management
=====================
Asynchronous task runner that connects to JARVIS Agent Engine or Mission Control.
"""
import uuid
import time
import asyncio
from typing import Dict, Any, List

from jarvis_api.exceptions import TaskLimitError
from jarvis_api.config import config
from jarvis_api.services.jarvis_bridge import run_agent_task
from jarvis_api.logging_config import get_logger

logger = get_logger("executor")

class TaskStore:
    def __init__(self):
        self.tasks: Dict[str, Dict[str, Any]] = {}
        
    def add(self, task: Dict[str, Any]):
        if len(self.tasks) >= config.MAX_AGENT_TASKS:
            # Cleanup old completed tasks
            to_del = [tid for tid, t in self.tasks.items() if t["status"] in ["completed", "failed", "cancelled"]]
            if not to_del:
                raise TaskLimitError(config.MAX_AGENT_TASKS)
            del self.tasks[to_del[0]]
        self.tasks[task["task_id"]] = task
        
    def get(self, task_id: str) -> Dict[str, Any]:
        return self.tasks.get(task_id)
        
    def list_all(self) -> List[Dict[str, Any]]:
        return list(self.tasks.values())
        
    def update(self, task_id: str, updates: Dict[str, Any]):
        if task_id in self.tasks:
            self.tasks[task_id].update(updates)

store = TaskStore()

async def background_task_runner(task_id: str, goal: str, context: Dict[str, Any]):
    """Run an agent goal in the background via the JARVIS bridge."""
    try:
        store.update(task_id, {"status": "running", "started_at": time.time()})
        logger.info(f"Agent executing task {task_id}: '{goal}'")
        
        result = await run_agent_task(goal, context)
        
        updates = {
            "status": "completed" if result.get("success", True) else "failed",
            "message": result.get("message", "Task finished"),
            "steps": result.get("steps", []),
            "completed_at": time.time()
        }
        
    except Exception as e:
        logger.error(f"Task {task_id} failed abruptly: {e}", exc_info=True)
        updates = {
            "status": "failed",
            "error": str(e),
            "completed_at": time.time()
        }
        
    store.update(task_id, updates)
