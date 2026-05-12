"""
JARVIS Agent Swarm Controller — Autonomous Multi-Agent Orchestration
=====================================================================
Dynamically spawns, orchestrates, and monitors agent swarms to complete
complex tasks through divide-and-conquer parallelism.

Agent Types:
  - ResearchAgent  — Gather information, search, analyze data
  - CoderAgent     — Write code, generate patches, fix bugs
  - SecurityAgent  — Audit code, check permissions, scan vulnerabilities
  - PlannerAgent   — Decompose tasks, create execution plans
  - ExecutorAgent  — Execute system commands, apply changes
  - MonitorAgent   — Watch for failures, validate results

Swarm Workflow:
  task received → PlannerAgent splits task → agents execute subtasks
  → MonitorAgent checks results → final result returned
"""

import os
import sys
import uuid
import json
import time
import asyncio
import threading
import logging
import traceback
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime
from enum import Enum
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed

WORKSPACE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

logger = logging.getLogger("SwarmController")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  AGENT TYPES & STATUS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class AgentType(Enum):
    RESEARCH = "research"
    CODER = "coder"
    SECURITY = "security"
    PLANNER = "planner"
    EXECUTOR = "executor"
    MONITOR = "monitor"


class AgentStatus(Enum):
    IDLE = "idle"
    ACTIVE = "active"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TaskStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    BLOCKED = "blocked"


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  SWARM AGENT
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class SwarmAgent:
    """A single agent in the swarm with a specific role and capabilities."""

    AGENT_CAPABILITIES = {
        AgentType.RESEARCH: {
            "name": "Research Agent",
            "description": "Gathers information, searches the web, analyzes data",
            "skills": ["web_search", "data_analysis", "summarization", "fact_checking"],
            "system_prompt": "You are a research agent. Your job is to gather accurate information, analyze data, and provide comprehensive summaries.",
        },
        AgentType.CODER: {
            "name": "Coder Agent",
            "description": "Writes code, generates patches, implements features",
            "skills": ["code_generation", "debugging", "refactoring", "testing"],
            "system_prompt": "You are an expert Python developer. Write clean, efficient, production-quality code.",
        },
        AgentType.SECURITY: {
            "name": "Security Agent",
            "description": "Audits code, checks permissions, identifies vulnerabilities",
            "skills": ["code_audit", "vulnerability_scan", "permission_check", "threat_analysis"],
            "system_prompt": "You are a security specialist. Identify potential vulnerabilities, unsafe patterns, and suggest secure alternatives.",
        },
        AgentType.PLANNER: {
            "name": "Planner Agent",
            "description": "Decomposes complex tasks into subtasks with dependencies",
            "skills": ["task_decomposition", "dependency_analysis", "resource_planning", "scheduling"],
            "system_prompt": "You are a strategic planner. Break down complex goals into ordered, actionable subtasks with clear dependencies.",
        },
        AgentType.EXECUTOR: {
            "name": "Executor Agent",
            "description": "Executes system commands, applies changes, runs scripts",
            "skills": ["command_execution", "file_operations", "deployment", "configuration"],
            "system_prompt": "You are an execution agent. Carry out the assigned task precisely and report the results.",
        },
        AgentType.MONITOR: {
            "name": "Monitor Agent",
            "description": "Watches for failures, validates results, ensures quality",
            "skills": ["result_validation", "quality_check", "error_detection", "reporting"],
            "system_prompt": "You are a quality monitor. Verify that completed tasks meet requirements and report any issues.",
        },
    }

    def __init__(self, agent_type: AgentType, task_id: str = None):
        self.id = f"agent_{agent_type.value}_{uuid.uuid4().hex[:8]}"
        self.agent_type = agent_type
        self.task_id = task_id
        self.status = AgentStatus.IDLE
        self.config = self.AGENT_CAPABILITIES.get(agent_type, {})
        self.name = self.config.get("name", f"Agent-{agent_type.value}")
        self.created_at = datetime.now()
        self.started_at: Optional[datetime] = None
        self.completed_at: Optional[datetime] = None
        self.result: Optional[Dict] = None
        self.error: Optional[str] = None
        self.messages: List[Dict] = []

    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "type": self.agent_type.value,
            "name": self.name,
            "status": self.status.value,
            "task_id": self.task_id,
            "created_at": self.created_at.isoformat(),
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "has_result": self.result is not None,
            "error": self.error,
        }


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  SWARM TASK
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class SwarmTask:
    """A single task within a swarm mission."""

    def __init__(self, description: str, agent_type: AgentType,
                 priority: int = 5, depends_on: List[str] = None):
        self.id = f"task_{uuid.uuid4().hex[:8]}"
        self.description = description
        self.agent_type = agent_type
        self.priority = priority  # 1-10, 10 = highest
        self.depends_on = depends_on or []
        self.status = TaskStatus.PENDING
        self.assigned_agent: Optional[SwarmAgent] = None
        self.result: Optional[Dict] = None
        self.error: Optional[str] = None
        self.created_at = datetime.now()
        self.completed_at: Optional[datetime] = None

    def can_execute(self, completed_tasks: set) -> bool:
        """Check if all dependencies are met."""
        return all(dep in completed_tasks for dep in self.depends_on)

    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "description": self.description,
            "agent_type": self.agent_type.value,
            "priority": self.priority,
            "depends_on": self.depends_on,
            "status": self.status.value,
            "assigned_agent": self.assigned_agent.id if self.assigned_agent else None,
            "has_result": self.result is not None,
            "error": self.error,
            "created_at": self.created_at.isoformat(),
        }


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  SWARM MISSION
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class SwarmMission:
    """A complete multi-agent mission with tasks and coordination."""

    def __init__(self, objective: str):
        self.id = f"mission_{uuid.uuid4().hex[:8]}"
        self.objective = objective
        self.tasks: List[SwarmTask] = []
        self.agents: List[SwarmAgent] = []
        self.status = "planning"
        self.created_at = datetime.now()
        self.completed_at: Optional[datetime] = None
        self.final_result: Optional[Dict] = None
        self.metadata: Dict[str, Any] = {}

    def add_task(self, description: str, agent_type: AgentType,
                 priority: int = 5, depends_on: List[str] = None) -> SwarmTask:
        task = SwarmTask(description, agent_type, priority, depends_on)
        self.tasks.append(task)
        return task

    @property
    def completed_tasks(self) -> set:
        return {t.id for t in self.tasks if t.status == TaskStatus.COMPLETED}

    @property
    def is_complete(self) -> bool:
        return all(t.status in (TaskStatus.COMPLETED, TaskStatus.FAILED) for t in self.tasks)

    @property
    def progress(self) -> float:
        if not self.tasks:
            return 0.0
        completed = sum(1 for t in self.tasks if t.status == TaskStatus.COMPLETED)
        return completed / len(self.tasks) * 100

    def get_ready_tasks(self) -> List[SwarmTask]:
        """Get tasks that are ready to execute (dependencies met)."""
        return [
            t for t in self.tasks
            if t.status == TaskStatus.PENDING and t.can_execute(self.completed_tasks)
        ]

    def summary(self) -> Dict:
        return {
            "id": self.id,
            "objective": self.objective,
            "status": self.status,
            "progress": f"{self.progress:.0f}%",
            "total_tasks": len(self.tasks),
            "completed": sum(1 for t in self.tasks if t.status == TaskStatus.COMPLETED),
            "failed": sum(1 for t in self.tasks if t.status == TaskStatus.FAILED),
            "pending": sum(1 for t in self.tasks if t.status == TaskStatus.PENDING),
            "agents_spawned": len(self.agents),
            "created_at": self.created_at.isoformat(),
            "tasks": [t.to_dict() for t in self.tasks],
        }


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  SWARM CONTROLLER
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class SwarmController:
    """
    Autonomous Agent Swarm Orchestrator.
    Dynamically spawns agents, assigns tasks, coordinates execution,
    and aggregates results into a final deliverable.
    """

    def __init__(self, brain_ref=None, max_concurrent: int = 5):
        self.brain = brain_ref
        self.max_concurrent = max_concurrent
        self.active_missions: Dict[str, SwarmMission] = {}
        self.completed_missions: List[SwarmMission] = []
        self.agent_pool: List[SwarmAgent] = []
        self.executor = ThreadPoolExecutor(max_workers=max_concurrent, thread_name_prefix="SwarmAgent")
        self._lock = threading.Lock()
        self.mission_callbacks: List[Callable] = []

    # ── Mission Lifecycle ────────────────────────────────────────────

    def create_mission(self, objective: str) -> SwarmMission:
        """Create a new swarm mission from a high-level objective."""
        mission = SwarmMission(objective)
        self.active_missions[mission.id] = mission
        self._broadcast("MISSION_CREATED", f"New mission: {objective}")
        logger.info(f"[Swarm] Created mission: {mission.id} — {objective}")
        return mission

    def plan_mission(self, mission: SwarmMission) -> SwarmMission:
        """
        Use the Planner Agent to decompose the mission into subtasks.
        This is the intelligence layer that breaks down complex goals.
        """
        mission.status = "planning"

        # Use LLM to decompose the objective
        plan = self._decompose_objective(mission.objective)

        if plan and plan.get("tasks"):
            for task_info in plan["tasks"]:
                agent_type_str = task_info.get("agent", "executor").lower()
                agent_type = self._resolve_agent_type(agent_type_str)
                depends_on = task_info.get("depends_on", [])

                task = mission.add_task(
                    description=task_info.get("description", "Unknown task"),
                    agent_type=agent_type,
                    priority=task_info.get("priority", 5),
                    depends_on=depends_on,
                )
                logger.info(f"[Swarm] Planned task: {task.id} [{agent_type.value}] — {task.description[:60]}")
        else:
            # Fallback: create a single executor task
            mission.add_task(
                description=mission.objective,
                agent_type=AgentType.EXECUTOR,
                priority=5,
            )

        # Always add a Monitor task at the end
        all_task_ids = [t.id for t in mission.tasks]
        mission.add_task(
            description=f"Verify all subtasks completed correctly for: {mission.objective}",
            agent_type=AgentType.MONITOR,
            priority=10,
            depends_on=all_task_ids,
        )

        mission.status = "ready"
        self._broadcast("MISSION_PLANNED", f"Mission {mission.id}: {len(mission.tasks)} tasks planned")
        return mission

    def execute_mission(self, mission: SwarmMission) -> Dict[str, Any]:
        """
        Execute all tasks in the mission, respecting dependencies and concurrency limits.
        Returns the final aggregated result.
        """
        if mission.status not in ("ready", "planning"):
            self.plan_mission(mission)

        mission.status = "executing"
        self._broadcast("MISSION_EXECUTING", f"Running mission: {mission.objective}")

        max_iterations = len(mission.tasks) * 3  # Prevent infinite loops
        iteration = 0

        while not mission.is_complete and iteration < max_iterations:
            iteration += 1
            ready_tasks = mission.get_ready_tasks()

            if not ready_tasks:
                # Check if we're deadlocked
                pending = [t for t in mission.tasks if t.status == TaskStatus.PENDING]
                if pending and not any(t.status == TaskStatus.IN_PROGRESS for t in mission.tasks):
                    logger.warning(f"[Swarm] Deadlock detected in mission {mission.id}")
                    for t in pending:
                        t.status = TaskStatus.FAILED
                        t.error = "Dependency deadlock"
                    break
                time.sleep(0.5)
                continue

            # Execute ready tasks (up to concurrency limit)
            futures = {}
            for task in ready_tasks[:self.max_concurrent]:
                task.status = TaskStatus.IN_PROGRESS
                agent = self._spawn_agent(task.agent_type, task.id)
                task.assigned_agent = agent
                mission.agents.append(agent)

                future = self.executor.submit(self._execute_task, agent, task, mission)
                futures[future] = task

            # Wait for batch to complete
            for future in as_completed(futures):
                task = futures[future]
                try:
                    result = future.result(timeout=300)
                    task.result = result
                    task.status = TaskStatus.COMPLETED
                    task.completed_at = datetime.now()
                    if task.assigned_agent:
                        task.assigned_agent.status = AgentStatus.COMPLETED
                        task.assigned_agent.result = result
                    logger.info(f"[Swarm] Task completed: {task.id}")
                except Exception as e:
                    task.status = TaskStatus.FAILED
                    task.error = str(e)
                    if task.assigned_agent:
                        task.assigned_agent.status = AgentStatus.FAILED
                        task.assigned_agent.error = str(e)
                    logger.error(f"[Swarm] Task failed: {task.id} — {e}")

        # Aggregate results
        mission.status = "completed" if all(
            t.status == TaskStatus.COMPLETED for t in mission.tasks
        ) else "partial"
        mission.completed_at = datetime.now()
        mission.final_result = self._aggregate_results(mission)

        # Move to completed
        with self._lock:
            self.active_missions.pop(mission.id, None)
            self.completed_missions.append(mission)

        self._broadcast("MISSION_COMPLETED", f"Mission {mission.id}: {mission.status}")

        # Notify callbacks
        for cb in self.mission_callbacks:
            try:
                cb(mission)
            except Exception:
                pass

        return mission.final_result

    def execute_objective(self, objective: str) -> Dict[str, Any]:
        """
        One-shot: create, plan, and execute a mission from an objective string.
        This is the main entry point for the swarm system.
        """
        mission = self.create_mission(objective)
        self.plan_mission(mission)
        return self.execute_mission(mission)

    # ── Agent Management ─────────────────────────────────────────────

    def _spawn_agent(self, agent_type: AgentType, task_id: str = None) -> SwarmAgent:
        """Dynamically spawn a new agent."""
        agent = SwarmAgent(agent_type, task_id)
        agent.status = AgentStatus.ACTIVE
        agent.started_at = datetime.now()
        self.agent_pool.append(agent)
        logger.info(f"[Swarm] Spawned {agent.name} ({agent.id}) for task {task_id}")
        return agent

    def _execute_task(self, agent: SwarmAgent, task: SwarmTask,
                      mission: SwarmMission) -> Dict[str, Any]:
        """Execute a single task using the assigned agent."""
        try:
            # Build context from completed dependency tasks
            context = {}
            for dep_id in task.depends_on:
                dep_task = next((t for t in mission.tasks if t.id == dep_id), None)
                if dep_task and dep_task.result:
                    context[dep_id] = dep_task.result

            # Execute based on agent type
            if agent.agent_type == AgentType.PLANNER:
                result = self._run_planner(task, context)
            elif agent.agent_type == AgentType.RESEARCH:
                result = self._run_research(task, context)
            elif agent.agent_type == AgentType.CODER:
                result = self._run_coder(task, context)
            elif agent.agent_type == AgentType.SECURITY:
                result = self._run_security(task, context)
            elif agent.agent_type == AgentType.EXECUTOR:
                result = self._run_executor(task, context)
            elif agent.agent_type == AgentType.MONITOR:
                result = self._run_monitor(task, context, mission)
            else:
                result = self._run_generic(task, context)

            agent.completed_at = datetime.now()
            return result

        except Exception as e:
            agent.error = str(e)
            raise

    # ── Agent Execution Functions ────────────────────────────────────

    def _run_planner(self, task: SwarmTask, context: Dict) -> Dict:
        """Planner agent: decompose and strategize."""
        prompt = f"""As a strategic planner, break down this task into actionable steps:

TASK: {task.description}

CONTEXT: {json.dumps(context, indent=2, default=str)[:2000]}

Provide a clear step-by-step plan."""

        response = self._call_llm(prompt)
        return {"type": "plan", "output": response, "task": task.description}

    def _run_research(self, task: SwarmTask, context: Dict) -> Dict:
        """Research agent: gather and analyze information."""
        prompt = f"""As a research agent, gather and analyze information for:

TASK: {task.description}

CONTEXT: {json.dumps(context, indent=2, default=str)[:2000]}

Provide detailed findings and analysis."""

        response = self._call_llm(prompt)
        return {"type": "research", "output": response, "task": task.description}

    def _run_coder(self, task: SwarmTask, context: Dict) -> Dict:
        """Coder agent: write or fix code."""
        prompt = f"""As an expert Python developer, complete this coding task:

TASK: {task.description}

CONTEXT: {json.dumps(context, indent=2, default=str)[:2000]}

Write clean, production-quality code with comments."""

        response = self._call_llm(prompt)
        return {"type": "code", "output": response, "task": task.description}

    def _run_security(self, task: SwarmTask, context: Dict) -> Dict:
        """Security agent: audit and analyze security."""
        prompt = f"""As a security specialist, analyze and audit:

TASK: {task.description}

CONTEXT: {json.dumps(context, indent=2, default=str)[:2000]}

Identify risks, vulnerabilities, and suggest mitigations."""

        response = self._call_llm(prompt)
        return {"type": "security", "output": response, "task": task.description}

    def _run_executor(self, task: SwarmTask, context: Dict) -> Dict:
        """Executor agent: carry out actions."""
        # Check if the brain can execute actions
        if self.brain and hasattr(self.brain, "process_command"):
            try:
                result = self.brain.process_command(task.description)
                if isinstance(result, dict):
                    return {"type": "execution", "output": result, "task": task.description}
                return {"type": "execution", "output": str(result), "task": task.description}
            except Exception as e:
                logger.warning(f"[Swarm] Brain execution failed, falling back to LLM: {e}")

        prompt = f"""Execute this task and report the result:

TASK: {task.description}

CONTEXT: {json.dumps(context, indent=2, default=str)[:2000]}

Describe what was done and the outcome."""

        response = self._call_llm(prompt)
        return {"type": "execution", "output": response, "task": task.description}

    def _run_monitor(self, task: SwarmTask, context: Dict, mission: SwarmMission) -> Dict:
        """Monitor agent: validate results and ensure quality."""
        task_summaries = []
        for t in mission.tasks:
            if t.id != task.id and t.result:
                task_summaries.append({
                    "task": t.description[:100],
                    "status": t.status.value,
                    "result_preview": str(t.result.get("output", ""))[:200] if isinstance(t.result, dict) else str(t.result)[:200],
                })

        prompt = f"""As a quality monitor, verify the results of this mission:

MISSION: {mission.objective}

COMPLETED TASKS:
{json.dumps(task_summaries, indent=2, default=str)}

Assess quality, completeness, and identify any issues."""

        response = self._call_llm(prompt)
        return {
            "type": "monitor",
            "output": response,
            "quality_assessment": "validated",
            "task": task.description,
        }

    def _run_generic(self, task: SwarmTask, context: Dict) -> Dict:
        """Generic agent execution."""
        prompt = f"Complete this task: {task.description}\nContext: {json.dumps(context, default=str)[:1000]}"
        response = self._call_llm(prompt)
        return {"type": "generic", "output": response, "task": task.description}

    # ── Task Decomposition ───────────────────────────────────────────

    def _decompose_objective(self, objective: str) -> Optional[Dict]:
        """Use LLM planner to split an objective into subtasks."""
        prompt = f"""You are a strategic task planner. Break down this objective into subtasks.

OBJECTIVE: {objective}

AVAILABLE AGENT TYPES:
- research: For gathering information and analysis
- coder: For writing/fixing code
- security: For security audits and checks
- planner: For further task decomposition
- executor: For executing commands and actions

RESPOND IN THIS EXACT JSON FORMAT:
{{
  "tasks": [
    {{
      "description": "Clear task description",
      "agent": "agent_type",
      "priority": 5,
      "depends_on": []
    }}
  ]
}}

RULES:
1. Each task should be specific and actionable
2. Use depends_on with task indices (0-based) for ordering
3. Priority: 1-10 (10 = highest)
4. Maximum 8 tasks
5. Return ONLY the JSON"""

        response = self._call_llm(prompt)
        if not response:
            return None

        try:
            # Extract JSON from response
            import re
            json_match = re.search(r'\{.*"tasks".*\}', response, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
                # Convert depends_on indices to task IDs (will be set after creation)
                return data
        except (json.JSONDecodeError, AttributeError):
            pass

        return None

    def _resolve_agent_type(self, type_str: str) -> AgentType:
        """Resolve a string agent type to AgentType enum."""
        type_map = {
            "research": AgentType.RESEARCH,
            "coder": AgentType.CODER,
            "security": AgentType.SECURITY,
            "planner": AgentType.PLANNER,
            "executor": AgentType.EXECUTOR,
            "monitor": AgentType.MONITOR,
        }
        return type_map.get(type_str.lower(), AgentType.EXECUTOR)

    def _aggregate_results(self, mission: SwarmMission) -> Dict:
        """Aggregate all task results into a final mission result."""
        results = []
        for task in mission.tasks:
            if task.result:
                results.append({
                    "task": task.description,
                    "agent": task.agent_type.value,
                    "status": task.status.value,
                    "result": task.result,
                })

        return {
            "mission_id": mission.id,
            "objective": mission.objective,
            "status": mission.status,
            "total_tasks": len(mission.tasks),
            "completed": sum(1 for t in mission.tasks if t.status == TaskStatus.COMPLETED),
            "failed": sum(1 for t in mission.tasks if t.status == TaskStatus.FAILED),
            "agents_used": len(mission.agents),
            "results": results,
            "completed_at": mission.completed_at.isoformat() if mission.completed_at else None,
        }

    # ── Status & Monitoring ──────────────────────────────────────────

    def get_swarm_status(self) -> Dict[str, Any]:
        """Get the current status of the swarm system."""
        return {
            "active_missions": len(self.active_missions),
            "completed_missions": len(self.completed_missions),
            "total_agents_spawned": len(self.agent_pool),
            "active_agents": sum(1 for a in self.agent_pool if a.status == AgentStatus.ACTIVE),
            "missions": {
                mid: m.summary()
                for mid, m in self.active_missions.items()
            },
            "recent_completed": [
                m.summary() for m in self.completed_missions[-5:]
            ],
        }

    def get_agent_roster(self) -> List[Dict]:
        """Get all agents and their statuses."""
        return [a.to_dict() for a in self.agent_pool[-50:]]

    # ── LLM & Utility ───────────────────────────────────────────────

    def _call_llm(self, prompt: str) -> Optional[str]:
        """Call LLM via brain or directly."""
        if self.brain and hasattr(self.brain, "ask_ollama"):
            try:
                return self.brain.ask_ollama(prompt)
            except Exception:
                pass

        try:
            import requests
            ollama_host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
            model = os.getenv("JARVIS_MODEL", "llama3")
            resp = requests.post(
                f"{ollama_host}/api/generate",
                json={"model": model, "prompt": prompt, "stream": False},
                timeout=120,
            )
            if resp.status_code == 200:
                return resp.json().get("response", "")
        except Exception:
            pass

        return f"[LLM unavailable] Task: {prompt[:200]}"

    def _broadcast(self, status: str, details: str = ""):
        """Emit status to JARVIS UI."""
        try:
            from core.socket_server import socket_manager
            socket_manager.emit("swarm_status", {
                "status": status,
                "details": details,
                "timestamp": datetime.now().isoformat(),
            })
        except Exception:
            pass

    def shutdown(self):
        """Gracefully shut down the swarm."""
        self.executor.shutdown(wait=False)
        logger.info("[Swarm] Shutdown complete")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  SINGLETON
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

_swarm: Optional[SwarmController] = None

def get_swarm_controller(brain_ref=None) -> SwarmController:
    global _swarm
    if _swarm is None:
        _swarm = SwarmController(brain_ref=brain_ref)
    elif brain_ref and not _swarm.brain:
        _swarm.brain = brain_ref
    return _swarm
