"""
Async Execution Framework

Handles non-blocking execution of tasks with:
- Priority queues
- Async/await support
- Parallel task execution
- Resource pooling
- Progress tracking
"""

import asyncio
from typing import Dict, List, Any, Optional, Callable, Coroutine, Set
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import uuid
import threading
from collections import defaultdict

from utils.logger import get_logger

logger = get_logger(__name__)


class ExecutionMode(Enum):
    """Task execution modes"""
    SEQUENTIAL = "sequential"
    PARALLEL = "parallel"
    PRIORITY_QUEUE = "priority_queue"
    PIPELINE = "pipeline"


class TaskState(Enum):
    """Task lifecycle states"""
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    PAUSED = "paused"


@dataclass
class ExecutionMetrics:
    """Metrics for task execution"""
    task_id: str
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    duration: float = 0.0
    memory_used: float = 0.0
    cpu_used: float = 0.0
    
    def get_duration(self) -> float:
        """Get execution duration in seconds"""
        if self.start_time and self.end_time:
            return (self.end_time - self.start_time).total_seconds()
        return 0.0


@dataclass
class AsyncTask:
    """Async task representation"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    coroutine: Optional[Coroutine] = None
    callback: Optional[Callable] = None
    error_handler: Optional[Callable] = None
    priority: int = 0
    state: TaskState = TaskState.QUEUED
    result: Any = None
    error: Optional[str] = None
    metrics: ExecutionMetrics = field(default_factory=lambda: ExecutionMetrics(""))
    retry_count: int = 0
    max_retries: int = 3
    timeout: float = 30.0
    dependencies: List[str] = field(default_factory=list)
    tags: Set[str] = field(default_factory=set)
    created_at: datetime = field(default_factory=datetime.now)
    
    def __lt__(self, other):
        """Enable priority queue ordering (higher priority first)"""
        if self.priority != other.priority:
            return self.priority > other.priority  # Reverse for max-heap
        return self.created_at < other.created_at


class AsyncExecutor:
    """Execute async tasks with queue management"""

    def __init__(self, max_concurrent: int = 10, execution_mode: ExecutionMode = ExecutionMode.PRIORITY_QUEUE):
        self.max_concurrent = max_concurrent
        self.execution_mode = execution_mode
        self.task_queue = asyncio.PriorityQueue()
        self.running_tasks: Dict[str, asyncio.Task] = {}
        self.completed_tasks: List[AsyncTask] = []
        self.task_registry: Dict[str, AsyncTask] = {}
        self.semaphore = asyncio.Semaphore(max_concurrent)
        self.lock = threading.RLock()
        self.executor_loop_task = None
        self.is_running = False
        self.task_callbacks = defaultdict(list)

    def register_callback(self, task_id: str, callback: Callable):
        """Register callback for task completion"""
        self.task_callbacks[task_id].append(callback)

    async def submit_task(self, task: AsyncTask) -> str:
        """
        Submit a task for execution

        Returns:
            task_id
        """
        self.task_registry[task.id] = task
        await self.task_queue.put(task)
        logger.info(f"Task submitted: {task.name} (ID: {task.id})")
        return task.id

    async def submit_coroutine(self,
                              name: str,
                              coro: Coroutine,
                              priority: int = 0,
                              timeout: float = 30.0,
                              callback: Optional[Callable] = None) -> str:
        """Submit a coroutine for execution"""
        task = AsyncTask(
            name=name,
            coroutine=coro,
            priority=priority,
            timeout=timeout,
            callback=callback
        )
        return await self.submit_task(task)

    async def wait_task(self, task_id: str, timeout: Optional[float] = None) -> Any:
        """
        Wait for task completion and get result

        Args:
            task_id: Task ID
            timeout: Timeout in seconds

        Returns:
            Task result
        """
        start_time = datetime.now()

        while True:
            task = self.task_registry.get(task_id)
            if not task:
                raise ValueError(f"Task not found: {task_id}")

            if task.state == TaskState.COMPLETED:
                return task.result
            elif task.state == TaskState.FAILED:
                raise RuntimeError(f"Task failed: {task.error}")
            elif task.state == TaskState.CANCELLED:
                raise RuntimeError("Task was cancelled")

            if timeout:
                elapsed = (datetime.now() - start_time).total_seconds()
                if elapsed > timeout:
                    raise asyncio.TimeoutError(f"Task execution timeout: {task_id}")

            await asyncio.sleep(0.1)

    async def cancel_task(self, task_id: str) -> bool:
        """Cancel a task"""
        if task_id in self.running_tasks:
            self.running_tasks[task_id].cancel()
            task = self.task_registry.get(task_id)
            if task:
                task.state = TaskState.CANCELLED
            return True
        return False

    async def pause_task(self, task_id: str) -> bool:
        """Pause a running task"""
        task = self.task_registry.get(task_id)
        if task and task.state == TaskState.RUNNING:
            task.state = TaskState.PAUSED
            return True
        return False

    async def resume_task(self, task_id: str) -> bool:
        """Resume a paused task"""
        task = self.task_registry.get(task_id)
        if task and task.state == TaskState.PAUSED:
            await self.submit_task(task)
            task.state = TaskState.QUEUED
            return True
        return False

    async def executor_loop(self):
        """Main executor loop - processes queued tasks"""
        self.is_running = True
        active_tasks: Dict[str, asyncio.Task] = {}

        while self.is_running:
            try:
                # Get next task from queue
                try:
                    task = self.task_queue.get_nowait()
                except asyncio.QueueEmpty:
                    await asyncio.sleep(0.1)
                    continue

                # Check dependencies
                if not await self._check_dependencies(task):
                    # Re-queue task
                    await asyncio.sleep(0.5)
                    await self.task_queue.put(task)
                    continue

                # Wait for semaphore slot
                async with self.semaphore:
                    task.state = TaskState.RUNNING
                    task.metrics.start_time = datetime.now()

                    # Create execution task
                    exec_task = asyncio.create_task(self._execute_task_safe(task))
                    active_tasks[task.id] = exec_task

                # Clean up completed tasks
                completed = [tid for tid, t in active_tasks.items() if t.done()]
                for tid in completed:
                    del active_tasks[tid]

                await asyncio.sleep(0.01)  # Brief yield

            except Exception as e:
                logger.error(f"Executor loop error: {e}", exc_info=True)
                await asyncio.sleep(1)

        self.is_running = False
        logger.info("Executor loop stopped")

    async def _check_dependencies(self, task: AsyncTask) -> bool:
        """Check if all task dependencies are satisfied"""
        for dep_id in task.dependencies:
            dep_task = self.task_registry.get(dep_id)
            if not dep_task or dep_task.state != TaskState.COMPLETED:
                return False
        return True

    async def _execute_task_safe(self, task: AsyncTask):
        """Execute task with error handling and retries"""
        try:
            result = await asyncio.wait_for(
                task.coroutine,
                timeout=task.timeout
            )
            task.result = result
            task.state = TaskState.COMPLETED
            task.metrics.end_time = datetime.now()

            logger.info(f"Task completed: {task.name} ({task.id})")

            # Execute callbacks
            await self._execute_callbacks(task)

        except asyncio.TimeoutError:
            logger.warning(f"Task timeout: {task.name} ({task.id})")
            await self._handle_task_error(task, "Timeout")

        except asyncio.CancelledError:
            task.state = TaskState.CANCELLED
            logger.info(f"Task cancelled: {task.name} ({task.id})")

        except Exception as e:
            logger.error(f"Task error: {task.name} ({task.id}) - {str(e)}")
            await self._handle_task_error(task, str(e))

    async def _handle_task_error(self, task: AsyncTask, error_msg: str):
        """Handle task errors with retry logic"""
        task.error = error_msg
        task.retry_count += 1

        if task.retry_count < task.max_retries:
            logger.info(f"Retrying task {task.name} ({task.retry_count}/{task.max_retries})")
            task.state = TaskState.QUEUED
            await self.task_queue.put(task)
        else:
            task.state = TaskState.FAILED
            task.metrics.end_time = datetime.now()
            logger.error(f"Task failed permanently: {task.name} ({task.id})")

            # Execute error handler
            if task.error_handler:
                try:
                    await asyncio.to_thread(task.error_handler, task)
                except Exception as e:
                    logger.error(f"Error handler failed: {e}")

            # Execute callbacks even on failure
            await self._execute_callbacks(task)

    async def _execute_callbacks(self, task: AsyncTask):
        """Execute registered callbacks"""
        callbacks = self.task_callbacks.get(task.id, [])
        if task.callback:
            callbacks.append(task.callback)

        for callback in callbacks:
            try:
                if asyncio.iscoroutinefunction(callback):
                    await callback(task)
                else:
                    await asyncio.to_thread(callback, task)
            except Exception as e:
                logger.error(f"Callback error: {e}")

    def start(self):
        """Start the executor"""
        if not self.executor_loop_task:
            self.executor_loop_task = asyncio.create_task(self.executor_loop())
            logger.info("Async executor started")

    def stop(self):
        """Stop the executor"""
        self.is_running = False
        if self.executor_loop_task:
            self.executor_loop_task.cancel()
            self.executor_loop_task = None
        logger.info("Async executor stopped")

    def get_status(self) -> Dict[str, Any]:
        """Get executor status"""
        with self.lock:
            return {
                'is_running': self.is_running,
                'max_concurrent': self.max_concurrent,
                'execution_mode': self.execution_mode.value,
                'queued_tasks': self.task_queue.qsize(),
                'running_tasks': len(self.running_tasks),
                'completed_tasks': len(self.completed_tasks),
                'total_tasks': len(self.task_registry)
            }

    def get_task_status(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Get detailed task status"""
        task = self.task_registry.get(task_id)
        if not task:
            return None

        return {
            'task_id': task.id,
            'name': task.name,
            'state': task.state.value,
            'priority': task.priority,
            'result': task.result,
            'error': task.error,
            'retry_count': task.retry_count,
            'max_retries': task.max_retries,
            'duration': task.metrics.get_duration(),
            'created_at': task.created_at.isoformat(),
            'started_at': task.metrics.start_time.isoformat() if task.metrics.start_time else None,
            'completed_at': task.metrics.end_time.isoformat() if task.metrics.end_time else None
        }


# Singleton instance
_async_executor = None


def get_async_executor(max_concurrent: int = 10) -> AsyncExecutor:
    """Get or create singleton async executor"""
    global _async_executor
    if _async_executor is None:
        _async_executor = AsyncExecutor(max_concurrent=max_concurrent)
    return _async_executor
