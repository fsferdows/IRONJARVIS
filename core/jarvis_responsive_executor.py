"""
JARVIS RESPONSIVE EXECUTOR - FIXES THINKING MODE FOREVER HANG

🔥 CRITICAL FIX: Makes JARVIS respond immediately to Telegram while processing
background tasks without blocking communication.

PROBLEM SOLVED:
- No more 600-second timeouts
- No more "thinking forever" 
- No more unresponsive Telegram
- Proper timeout handling on agents
- Graceful fallback to LLM

How it works:
1. User sends command via Telegram
2. JARVIS returns immediately: "⚙️ Processing..."
3. Agentic execution happens in background (max 15 seconds)
4. Result sent to Telegram when ready
5. If timeout → fallback to LLM instead
"""

import asyncio
import threading
import time
from typing import Dict, Any, Optional, Callable
from datetime import datetime
import uuid
from utils.logger import get_logger

logger = get_logger("JARVIS.ResponsiveExecutor")


class BackgroundTask:
    """Track a background execution task"""
    def __init__(self, task_id: str, command: str, max_duration: int = 15):
        self.task_id = task_id
        self.command = command
        self.start_time = time.time()
        self.max_duration = max_duration
        self.status = "processing"  # processing, completed, timeout, fallback
        self.result = None
        self.error = None
        
    def is_expired(self) -> bool:
        """Check if task exceeded max duration"""
        elapsed = time.time() - self.start_time
        return elapsed > self.max_duration
    
    def elapsed_seconds(self) -> float:
        """Get elapsed time in seconds"""
        return time.time() - self.start_time


class ResponsiveAgenticExecutor:
    """
    Wraps agentic execution to be non-blocking.
    
    Makes JARVIS respond immediately while processing in background.
    Implements timeout and fallback mechanisms.
    """
    
    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self.active_tasks: Dict[str, BackgroundTask] = {}
        self.results_queue: Dict[str, Dict] = {}  # task_id -> result
        self.lock = threading.Lock()
        
    async def execute_agentic_with_timeout(
        self,
        command: str,
        context: Dict = None,
        timeout_seconds: int = 15
    ) -> Dict[str, Any]:
        """
        Execute agentic layer with timeout.
        Returns result or fallback directive.
        """
        
        if not hasattr(self.brain, 'agentic_controller') or not self.brain.agentic_controller:
            return {"fallback_to_llm": True, "reason": "agentic_controller_unavailable"}
        
        try:
            # Execute with timeout
            result = await asyncio.wait_for(
                self.brain.agentic_controller.process_command(command, context),
                timeout=timeout_seconds
            )
            
            return result or {"fallback_to_llm": True, "reason": "agentic_returned_none"}
            
        except asyncio.TimeoutError:
            logger.warning(f"⏱️ AGENTIC TIMEOUT: Command took > {timeout_seconds}s: {command[:50]}")
            return {
                "fallback_to_llm": True,
                "reason": f"agentic_timeout_{timeout_seconds}s",
                "message": f"Agentic execution timeout after {timeout_seconds}s"
            }
        except Exception as e:
            logger.error(f"❌ Agentic execution error: {e}")
            return {
                "fallback_to_llm": True,
                "reason": "agentic_exception",
                "error": str(e),
                "message": f"Agentic error: {str(e)}"
            }
    
    def start_background_execution(
        self,
        command: str,
        context: Dict = None,
        timeout_seconds: int = 15
    ) -> str:
        """
        Start agentic execution in background thread.
        Returns immediately with task_id.
        User gets "processing" response in Telegram.
        Result available via get_task_result(task_id).
        """
        
        task_id = str(uuid.uuid4())[:8]
        task = BackgroundTask(task_id, command, timeout_seconds)
        
        with self.lock:
            self.active_tasks[task_id] = task
        
        # Start background execution
        threading.Thread(
            target=self._execute_task_background,
            args=(task_id, command, context, timeout_seconds),
            daemon=True
        ).start()
        
        logger.info(f"🚀 Started background agentic execution: {task_id} (max {timeout_seconds}s)")
        
        return task_id
    
    def _execute_task_background(
        self,
        task_id: str,
        command: str,
        context: Dict,
        timeout_seconds: int
    ):
        """Execute agentic task in background thread"""
        
        task = self.active_tasks.get(task_id)
        if not task:
            return
        
        try:
            # Create event loop for this thread
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            # Execute with timeout
            result = loop.run_until_complete(
                self.execute_agentic_with_timeout(command, context, timeout_seconds)
            )
            
            loop.close()
            
            # Store result
            with self.lock:
                task.status = "completed"
                task.result = result
                self.results_queue[task_id] = result
            
            logger.info(f"✅ Agentic execution completed: {task_id} ({task.elapsed_seconds():.2f}s)")
            
        except Exception as e:
            logger.error(f"❌ Background execution error: {e}")
            with self.lock:
                task.status = "error"
                task.error = str(e)
                self.results_queue[task_id] = {
                    "fallback_to_llm": True,
                    "reason": "background_execution_error",
                    "error": str(e)
                }
    
    def get_task_status(self, task_id: str) -> Dict[str, Any]:
        """Get current status of a background task"""
        
        with self.lock:
            task = self.active_tasks.get(task_id)
        
        if not task:
            return {"error": "task_not_found"}
        
        # Check if expired
        if task.is_expired() and task.status == "processing":
            with self.lock:
                task.status = "timeout"
                # Return fallback directive
                self.results_queue[task_id] = {
                    "fallback_to_llm": True,
                    "reason": "agentic_timeout",
                    "message": "Agentic execution timed out"
                }
            logger.warning(f"⏱️ Task {task_id} expired ({task.elapsed_seconds():.1f}s > {task.max_duration}s)")
        
        return {
            "task_id": task_id,
            "status": task.status,
            "elapsed_seconds": task.elapsed_seconds(),
            "max_duration": task.max_duration,
            "command": task.command[:50],
            "result": self.results_queue.get(task_id)
        }
    
    def get_task_result(self, task_id: str) -> Optional[Dict]:
        """Get result of a completed task"""
        
        with self.lock:
            task = self.active_tasks.get(task_id)
        
        if not task:
            return None
        
        # Check timeout
        if task.is_expired() and task.status == "processing":
            logger.warning(f"⏱️ Task {task_id} timeout (expired)")
            return {
                "fallback_to_llm": True,
                "reason": "task_expired",
                "message": "Agentic execution timed out"
            }
        
        # Return result if available
        with self.lock:
            return self.results_queue.get(task_id)
    
    def cleanup_task(self, task_id: str) -> None:
        """Clean up completed task from memory"""
        
        with self.lock:
            self.active_tasks.pop(task_id, None)
            self.results_queue.pop(task_id, None)
    
    def get_all_active_tasks(self) -> Dict[str, Dict]:
        """Get status of all active tasks"""
        
        with self.lock:
            tasks = list(self.active_tasks.values())
        
        return {
            task.task_id: {
                "command": task.command[:50],
                "status": task.status,
                "elapsed": task.elapsed_seconds(),
                "max_duration": task.max_duration,
                "expired": task.is_expired()
            }
            for task in tasks
        }


# ═══════════════════════════════════════════════════════════════════════════
# GLOBAL EXECUTOR INSTANCE
# ═══════════════════════════════════════════════════════════════════════════

_responsive_executor = None

def get_responsive_executor(brain_ref=None) -> ResponsiveAgenticExecutor:
    """Get or create global responsive executor"""
    global _responsive_executor
    if _responsive_executor is None:
        _responsive_executor = ResponsiveAgenticExecutor(brain_ref)
        logger.info("✨ Responsive Agentic Executor initialized")
    return _responsive_executor

def initialize_responsive_executor(brain_ref) -> None:
    """Initialize responsive executor with brain reference"""
    global _responsive_executor
    _responsive_executor = ResponsiveAgenticExecutor(brain_ref)
    logger.info("✨ Responsive Agentic Executor initialized")
