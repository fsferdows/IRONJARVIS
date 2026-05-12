"""
Multi-Task Manager Module
Handles parallel and sequential execution of multiple tasks/actions
Enables JARVIS to do everything in one command
"""

import threading
import time
from typing import Dict, List, Any, Optional, Callable
from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime
from queue import Queue, PriorityQueue
import uuid
from utils.logger import get_logger

logger = get_logger(__name__)


class TaskExecutionMode(Enum):
    """Execution modes for tasks"""
    PARALLEL = "parallel"          # Execute all tasks simultaneously
    SEQUENTIAL = "sequential"      # Execute tasks one after another
    SEQUENTIAL_FAST = "sequential_fast"  # Sequential with minimal delays
    SMART = "smart"               # Intelligent routing (parallel where possible, sequential for deps)


class TaskPriority(Enum):
    """Task priority levels"""
    CRITICAL = 1   # Execute immediately
    HIGH = 2       # Execute soon
    NORMAL = 3     # Execute when ready
    LOW = 4        # Execute when idle


@dataclass
class Task:
    """Represents a single task/action"""
    task_id: str
    action_type: str
    params: Dict[str, Any]
    priority: TaskPriority = TaskPriority.NORMAL
    dependencies: List[str] = field(default_factory=list)  # Task IDs this depends on
    retry_count: int = 0
    max_retries: int = 2
    timeout: int = 30  # seconds
    callback: Optional[Callable] = None
    created_at: datetime = field(default_factory=datetime.now)
    status: str = "pending"  # pending, running, completed, failed, cancelled
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None

    def __lt__(self, other):
        """For priority queue comparison"""
        if self.priority.value != other.priority.value:
            return self.priority.value < other.priority.value
        return self.created_at < other.created_at


class MultiTaskManager:
    """Manages multi-task execution with various execution modes"""

    def __init__(self, max_workers: int = 4):
        self.max_workers = max_workers
        self.tasks: Dict[str, Task] = {}
        self.task_queue = PriorityQueue()
        self.results: Dict[str, Dict[str, Any]] = {}
        self.active_threads: List[threading.Thread] = []
        self.worker_threads: List[threading.Thread] = []
        self.lock = threading.Lock()
        self.is_running = False
        self.execution_mode = TaskExecutionMode.SMART
        
        # Statistics
        self.stats = {
            "total_tasks": 0,
            "completed_tasks": 0,
            "failed_tasks": 0,
            "average_execution_time": 0.0
        }

    def start(self):
        """Start the task manager"""
        if self.is_running:
            return
        
        self.is_running = True
        
        # Start worker threads
        for i in range(self.max_workers):
            worker = threading.Thread(
                target=self._worker_loop,
                name=f"TaskWorker-{i}",
                daemon=True
            )
            worker.start()
            self.worker_threads.append(worker)
        
        logger.info(f"MultiTaskManager started with {self.max_workers} workers")

    def stop(self):
        """Stop the task manager"""
        self.is_running = False
        
        # Wait for all threads to complete
        for thread in self.worker_threads:
            thread.join(timeout=5)
        
        logger.info("MultiTaskManager stopped")

    def add_task(self, action_type: str, params: Dict[str, Any],
                 priority: TaskPriority = TaskPriority.NORMAL,
                 dependencies: List[str] = None,
                 callback: Optional[Callable] = None) -> str:
        """
        Add a new task to the queue
        
        Returns: Task ID
        """
        task_id = str(uuid.uuid4())[:8]
        
        task = Task(
            task_id=task_id,
            action_type=action_type,
            params=params,
            priority=priority,
            dependencies=dependencies or [],
            callback=callback
        )
        
        with self.lock:
            self.tasks[task_id] = task
            self.task_queue.put(task)
            self.stats["total_tasks"] += 1
        
        logger.info(f"Task added: {task_id} ({action_type})")
        return task_id

    def add_multiple_tasks(self, actions: List[Dict[str, Any]],
                          execution_mode: TaskExecutionMode = TaskExecutionMode.SMART) -> List[str]:
        """
        Add multiple tasks at once
        
        Args:
            actions: List of action dicts with type, params, priority, etc.
            execution_mode: How to execute these tasks
        
        Returns: List of Task IDs
        """
        task_ids = []
        
        # Determine dependencies based on execution mode
        if execution_mode == TaskExecutionMode.SEQUENTIAL or execution_mode == TaskExecutionMode.SEQUENTIAL_FAST:
            # Make each task depend on the previous one
            prev_id = None
            for action in actions:
                task_id = self.add_task(
                    action.get("type") or action.get("action"),
                    action.get("params", action),
                    TaskPriority(action.get("priority", TaskPriority.NORMAL.value)),
                    dependencies=[prev_id] if prev_id else [],
                    callback=action.get("callback")
                )
                task_ids.append(task_id)
                prev_id = task_id
        else:
            # Parallel or smart mode - let scheduler decide
            for action in actions:
                task_id = self.add_task(
                    action.get("type") or action.get("action"),
                    action.get("params", action),
                    TaskPriority(action.get("priority", TaskPriority.NORMAL.value)),
                    dependencies=action.get("dependencies", []),
                    callback=action.get("callback")
                )
                task_ids.append(task_id)
        
        self.execution_mode = execution_mode
        return task_ids

    def execute_tasks(self, actions: List[Dict[str, Any]],
                     executor: Callable,
                     execution_mode: TaskExecutionMode = TaskExecutionMode.SMART,
                     timeout: int = 120) -> Dict[str, Dict[str, Any]]:
        """
        Execute multiple actions and wait for completion
        
        Args:
            actions: List of actions to execute
            executor: Function to call with (action_type, params)
            execution_mode: How to execute tasks
            timeout: Maximum time to wait for all tasks (seconds)
        
        Returns: Dict of task_id -> result
        """
        self.execution_mode = execution_mode
        
        # Add all tasks
        task_ids = []
        for i, action in enumerate(actions):
            task_id = self.add_task(
                action.get("type") or action.get("action"),
                action.get("params", action),
                priority=TaskPriority(action.get("priority", 3)),
                dependencies=action.get("dependencies", [])
            )
            task_ids.append(task_id)
        
        # Execute based on mode
        if execution_mode == TaskExecutionMode.PARALLEL:
            return self._execute_parallel(task_ids, executor, timeout)
        elif execution_mode == TaskExecutionMode.SEQUENTIAL:
            return self._execute_sequential(task_ids, executor, timeout)
        elif execution_mode == TaskExecutionMode.SEQUENTIAL_FAST:
            return self._execute_sequential_fast(task_ids, executor, timeout)
        else:  # SMART
            return self._execute_smart(task_ids, executor, timeout)

    def _execute_parallel(self, task_ids: List[str], executor: Callable,
                         timeout: int) -> Dict[str, Dict[str, Any]]:
        """Execute all tasks in parallel"""
        threads = []
        results = {}
        
        start_time = time.time()
        
        for task_id in task_ids:
            thread = threading.Thread(
                target=self._execute_task,
                args=(task_id, executor),
                name=f"Task-{task_id}"
            )
            thread.start()
            threads.append((task_id, thread))
        
        # Wait for all threads with timeout
        for task_id, thread in threads:
            remaining_time = timeout - (time.time() - start_time)
            if remaining_time > 0:
                thread.join(timeout=remaining_time)
        
        # Collect results
        with self.lock:
            for task_id in task_ids:
                if task_id in self.results:
                    results[task_id] = self.results[task_id]
        
        return results

    def _execute_sequential(self, task_ids: List[str], executor: Callable,
                           timeout: int) -> Dict[str, Dict[str, Any]]:
        """Execute tasks one after another with normal delays"""
        results = {}
        start_time = time.time()
        
        for task_id in task_ids:
            remaining_time = timeout - (time.time() - start_time)
            if remaining_time <= 0:
                break
            
            self._execute_task(task_id, executor)
            time.sleep(0.5)  # Brief delay between tasks
            
            if task_id in self.results:
                results[task_id] = self.results[task_id]
        
        return results

    def _execute_sequential_fast(self, task_ids: List[str], executor: Callable,
                                timeout: int) -> Dict[str, Dict[str, Any]]:
        """Execute tasks sequentially with minimal delays"""
        results = {}
        start_time = time.time()
        
        for task_id in task_ids:
            remaining_time = timeout - (time.time() - start_time)
            if remaining_time <= 0:
                break
            
            self._execute_task(task_id, executor)
            time.sleep(0.1)  # Minimal delay
            
            if task_id in self.results:
                results[task_id] = self.results[task_id]
        
        return results

    def _execute_smart(self, task_ids: List[str], executor: Callable,
                      timeout: int) -> Dict[str, Dict[str, Any]]:
        """
        Smart execution: parallel where safe, sequential for dependencies
        
        Groups independent tasks and executes them in parallel,
        then handles dependent tasks sequentially
        """
        results = {}
        start_time = time.time()
        completed_ids = set()
        
        while len(completed_ids) < len(task_ids):
            remaining_time = timeout - (time.time() - start_time)
            if remaining_time <= 0:
                break
            
            # Find tasks ready to execute (dependencies met)
            ready_tasks = []
            for task_id in task_ids:
                if task_id not in completed_ids:
                    task = self.tasks[task_id]
                    if all(dep in completed_ids for dep in task.dependencies):
                        ready_tasks.append(task_id)
            
            # Execute ready tasks in parallel
            if ready_tasks:
                batch_results = self._execute_parallel(ready_tasks, executor, remaining_time)
                results.update(batch_results)
                completed_ids.update(ready_tasks)
                time.sleep(0.2)
            else:
                break
        
        return results

    def _execute_task(self, task_id: str, executor: Callable):
        """Execute a single task"""
        with self.lock:
            if task_id not in self.tasks:
                logger.error(f"Task {task_id} not found")
                return
            
            task = self.tasks[task_id]
            task.status = "running"
        
        try:
            start_time = time.time()
            
            # Execute the task
            result = executor(task.action_type, task.params)
            
            execution_time = time.time() - start_time
            
            with self.lock:
                task.status = "completed"
                task.result = result
                self.results[task_id] = result
                self.stats["completed_tasks"] += 1
                
                # Update average execution time
                total = self.stats["completed_tasks"] + self.stats["failed_tasks"]
                self.stats["average_execution_time"] = (
                    (self.stats["average_execution_time"] * (total - 1) + execution_time) / total
                )
            
            # Call callback if provided
            if task.callback:
                try:
                    task.callback(result)
                except Exception as e:
                    logger.error(f"Task callback failed: {e}")
            
            logger.info(f"Task {task_id} completed in {execution_time:.2f}s")
            
        except Exception as e:
            with self.lock:
                task.status = "failed"
                task.error = str(e)
                self.results[task_id] = {"success": False, "error": str(e)}
                self.stats["failed_tasks"] += 1
            
            logger.error(f"Task {task_id} failed: {e}", exc_info=True)

    def _worker_loop(self):
        """Worker thread loop for background task execution"""
        while self.is_running:
            try:
                # Get next task (non-blocking with timeout)
                task = self.task_queue.get(timeout=1)
                
                if task is None:
                    continue
                
                # Check dependencies
                with self.lock:
                    if not all(self.tasks[dep].status == "completed"
                             for dep in task.dependencies):
                        # Re-queue if dependencies not met
                        self.task_queue.put(task)
                        time.sleep(0.5)
                        continue
            except:
                continue

    def get_task_status(self, task_id: str) -> Optional[str]:
        """Get status of a specific task"""
        with self.lock:
            return self.tasks.get(task_id).status if task_id in self.tasks else None

    def get_task_result(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Get result of a completed task"""
        with self.lock:
            return self.results.get(task_id)

    def wait_for_task(self, task_id: str, timeout: int = 30) -> Optional[Dict[str, Any]]:
        """Wait for a task to complete"""
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            with self.lock:
                if task_id in self.results:
                    return self.results[task_id]
            
            time.sleep(0.1)
        
        return None

    def get_statistics(self) -> Dict[str, Any]:
        """Get execution statistics"""
        with self.lock:
            return self.stats.copy()

    def clear_completed(self):
        """Clear completed tasks from memory"""
        with self.lock:
            completed = [tid for tid, task in self.tasks.items()
                        if task.status == "completed"]
            for tid in completed:
                del self.tasks[tid]
                if tid in self.results:
                    del self.results[tid]
            logger.info(f"Cleared {len(completed)} completed tasks")


class TaskGroupExecutor:
    """Helper class for grouping and executing related tasks"""
    
    def __init__(self, manager: MultiTaskManager):
        self.manager = manager
        self.task_groups = {}
    
    def create_group(self, group_name: str, actions: List[Dict[str, Any]],
                    mode: TaskExecutionMode = TaskExecutionMode.SMART) -> str:
        """Create a task group"""
        group_id = str(uuid.uuid4())[:8]
        self.task_groups[group_id] = {
            "name": group_name,
            "actions": actions,
            "mode": mode,
            "task_ids": [],
            "created_at": datetime.now()
        }
        return group_id
    
    def execute_group(self, group_id: str, executor: Callable,
                     timeout: int = 120) -> Dict[str, Dict[str, Any]]:
        """Execute all tasks in a group"""
        if group_id not in self.task_groups:
            return {}
        
        group = self.task_groups[group_id]
        return self.manager.execute_tasks(
            group["actions"],
            executor,
            group["mode"],
            timeout
        )
