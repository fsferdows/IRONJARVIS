"""
Unified Agentic Core for JARVIS - True Autonomous AI Agent

This module provides the core agentic decision-making system that transforms
JARVIS from a reactive command processor to a true autonomous agent that:

1. Generates goals independently
2. Plans complex action sequences
3. Executes with autonomy
4. Learns from outcomes
5. Coordinates 50+ specialized agents

ARCHITECTURE LAYERS:
  L1: Goal & Intent Recognition
  L2: Planning & Sequencing
  L3: Agent Delegation
  L4: Async Execution
  L5: Outcome Learning
  L6: State Management
"""

import asyncio
import json
import time
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field, asdict
from datetime import datetime
from enum import Enum
import threading
from collections import defaultdict
import uuid

from utils.logger import get_logger

logger = get_logger(__name__)


class AgentState(Enum):
    """Agent execution states"""
    IDLE = "idle"
    PLANNING = "planning"
    EXECUTING = "executing"
    WAITING = "waiting"
    LEARNING = "learning"
    RECOVERING = "recovering"


class ExecutionPriority(Enum):
    """Execution priority levels"""
    CRITICAL = 5
    HIGH = 4
    NORMAL = 3
    LOW = 2
    BACKGROUND = 1


class TaskStatus(Enum):
    """Task execution status"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"
    RETRYING = "retrying"


@dataclass
class Goal:
    """Autonomous goal representation"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    description: str = ""
    priority: ExecutionPriority = ExecutionPriority.NORMAL
    deadline: Optional[datetime] = None
    subtasks: List['Task'] = field(default_factory=list)
    parent_goal: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    success_criteria: Dict[str, Any] = field(default_factory=dict)
    status: str = "pending"
    confidence: float = 0.9


@dataclass
class Task:
    """Executable task representation"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    agent_type: str = ""  # e.g., 'SecurityAgent', 'SocialAgent'
    parameters: Dict[str, Any] = field(default_factory=dict)
    dependencies: List[str] = field(default_factory=list)
    priority: ExecutionPriority = ExecutionPriority.NORMAL
    status: TaskStatus = TaskStatus.PENDING
    retry_count: int = 0
    max_retries: int = 3
    created_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    result: Any = None
    error: Optional[str] = None
    agent_feedback: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self):
        """Convert to dictionary for serialization"""
        return {
            'id': self.id,
            'name': self.name,
            'agent_type': self.agent_type,
            'parameters': self.parameters,
            'dependencies': self.dependencies,
            'priority': self.priority.value,
            'status': self.status.value,
            'retry_count': self.retry_count,
            'result': self.result,
            'error': self.error
        }


@dataclass
class ExecutionPlan:
    """Multi-step execution plan"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    goal: Goal = None
    tasks: List[Task] = field(default_factory=list)
    estimated_duration: float = 0.0  # seconds
    created_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    success: bool = False
    learning_data: Dict[str, Any] = field(default_factory=dict)


class StateManager:
    """Centralized state management for agentic operations"""

    def __init__(self):
        self.state: Dict[str, Any] = {
            'current_goals': [],
            'active_tasks': {},
            'agent_statuses': {},
            'memory_contexts': {},
            'execution_history': [],
            'learning_outcomes': [],
        }
        self.lock = threading.RLock()
        self.state_observers = []

    def register_observer(self, callback):
        """Register callback for state changes"""
        self.state_observers.append(callback)

    def notify_observers(self, change: str, data: Any):
        """Notify all observers of state change"""
        for callback in self.state_observers:
            try:
                callback(change, data)
            except Exception as e:
                logger.error(f"Observer notification error: {e}")

    def update_goal(self, goal: Goal):
        """Update or add goal"""
        with self.lock:
            existing = next((g for g in self.state['current_goals'] if g.id == goal.id), None)
            if existing:
                self.state['current_goals'].remove(existing)
            self.state['current_goals'].append(goal)
            self.notify_observers('goal_updated', {'goal_id': goal.id, 'status': goal.status})

    def update_task(self, task: Task):
        """Update or add task"""
        with self.lock:
            self.state['active_tasks'][task.id] = task
            self.notify_observers('task_updated', {'task_id': task.id, 'status': task.status.value})

    def get_state(self) -> Dict[str, Any]:
        """Get current state (thread-safe)"""
        with self.lock:
            return json.loads(json.dumps(self.state, default=str))

    def set_agent_status(self, agent_id: str, status: AgentState, data: Dict = None):
        """Update agent status"""
        with self.lock:
            self.state['agent_statuses'][agent_id] = {
                'status': status.value,
                'timestamp': datetime.now().isoformat(),
                'data': data or {}
            }

    def get_agent_status(self, agent_id: str) -> Dict:
        """Get agent status"""
        with self.lock:
            return self.state['agent_statuses'].get(agent_id, {})


class GoalEngine:
    """Autonomous goal generation and management"""

    def __init__(self):
        self.goals: Dict[str, Goal] = {}
        self.state_manager = StateManager()
        self.lock = threading.RLock()

    def generate_goals_from_context(self, context: Dict[str, Any]) -> List[Goal]:
        """
        Generate goals from user context and system state
        
        Looks at:
        - User preferences
        - System state
        - Recent interactions
        - Learned patterns
        """
        goals = []

        # Analyze context for implicit goals
        if context.get('mood') == 'stressed':
            goals.append(Goal(
                name="Reduce Stress",
                description="Help user relax through meditation or music",
                priority=ExecutionPriority.HIGH,
                success_criteria={
                    'user_feedback': 'positive',
                    'stress_level': 'reduced'
                }
            ))

        if context.get('has_pending_emails'):
            goals.append(Goal(
                name="Process Email Queue",
                description="Organize and prioritize pending emails",
                priority=ExecutionPriority.NORMAL,
                success_criteria={'emails_processed': context.get('email_count', 0)}
            ))

        if context.get('calendar_upcoming_event'):
            goals.append(Goal(
                name="Prepare for Meeting",
                description="Gather relevant information for upcoming meeting",
                priority=ExecutionPriority.HIGH,
                success_criteria={'meeting_preparation': 'complete'}
            ))

        # User-specified goals (from natural language)
        if context.get('user_goal'):
            goals.append(Goal(
                name=context['user_goal'],
                description=context.get('goal_description', ''),
                priority=ExecutionPriority.HIGH,
                success_criteria=context.get('success_criteria', {})
            ))

        # Register goals
        for goal in goals:
            self.goals[goal.id] = goal
            self.state_manager.update_goal(goal)
            logger.info(f"Generated goal: {goal.name} (priority: {goal.priority.name})")

        return sorted(goals, key=lambda g: g.priority.value, reverse=True)

    def prioritize_goals(self, goals: List[Goal]) -> List[Goal]:
        """Prioritize goals based on importance and deadlines"""
        return sorted(goals, key=lambda g: (
            -g.priority.value,
            g.deadline or datetime.max,
            -len(g.subtasks)  # Simpler goals first
        ))

    def get_active_goals(self) -> List[Goal]:
        """Get currently active goals"""
        with self.lock:
            return [g for g in self.goals.values() if g.status == 'pending' or g.status == 'in_progress']


class PlanningEngine:
    """Plan complex action sequences"""

    def __init__(self, goal_engine: GoalEngine):
        self.goal_engine = goal_engine
        self.plans: Dict[str, ExecutionPlan] = {}
        self.lock = threading.RLock()

    def create_plan(self, goal: Goal, agent_registry: Dict[str, Any]) -> ExecutionPlan:
        """Create execution plan from goal"""
        plan = ExecutionPlan(goal=goal)

        # Decompose goal into tasks
        tasks = self._decompose_goal(goal, agent_registry)
        plan.tasks = tasks

        # Calculate dependencies
        self._calculate_dependencies(plan.tasks)

        # Estimate duration
        plan.estimated_duration = sum(t.parameters.get('estimated_duration', 1) for t in plan.tasks)

        self.plans[plan.id] = plan
        logger.info(f"Created execution plan for '{goal.name}' with {len(tasks)} tasks")

        return plan

    def _decompose_goal(self, goal: Goal, agent_registry: Dict[str, Any]) -> List[Task]:
        """Break goal into actionable tasks"""
        tasks = []

        # Map goals to agent types
        goal_agent_mapping = {
            'Reduce Stress': ['EntertainmentSkill', 'MusicPlayer'],
            'Process Email Queue': ['EmailHandler', 'NotificationHandler'],
            'Prepare for Meeting': ['BrowserController', 'ExecutiveAssistant'],
            'Send Message': ['MessageHandler'],
            'Analyze System': ['SystemIntelligence'],
            'Deploy Code': ['DeploymentAgent'],
        }

        agent_types = goal_agent_mapping.get(goal.name, ['SystemController'])

        for agent_type in agent_types:
            if agent_type in agent_registry:
                task = Task(
                    name=f"Execute {agent_type} for {goal.name}",
                    agent_type=agent_type,
                    parameters={'goal_id': goal.id},
                    priority=goal.priority
                )
                tasks.append(task)

        return tasks

    def _calculate_dependencies(self, tasks: List[Task]):
        """Calculate task dependencies based on agent compatibility"""
        # Sequential execution by default
        for i in range(len(tasks) - 1):
            tasks[i + 1].dependencies.append(tasks[i].id)


class DelegationEngine:
    """Delegate tasks to specialized agents"""

    def __init__(self):
        self.agent_registry: Dict[str, Any] = {}
        self.lock = threading.RLock()

    def register_agent(self, agent_id: str, agent_instance: Any, capabilities: List[str]):
        """Register an agent with its capabilities"""
        with self.lock:
            self.agent_registry[agent_id] = {
                'instance': agent_instance,
                'capabilities': capabilities,
                'status': AgentState.IDLE,
                'registered_at': datetime.now()
            }
            logger.info(f"Registered agent: {agent_id} with {len(capabilities)} capabilities")

    def get_suitable_agent(self, task: Task) -> Optional[Tuple[str, Any]]:
        """Find suitable agent for task"""
        with self.lock:
            for agent_id, info in self.agent_registry.items():
                if task.agent_type in agent_id or task.agent_type in info.get('capabilities', []):
                    if info['status'] == AgentState.IDLE:
                        return agent_id, info['instance']
        return None

    def delegate_task(self, task: Task) -> bool:
        """Delegate task to appropriate agent"""
        agent_id, agent_instance = self.get_suitable_agent(task) or (None, None)

        if not agent_instance:
            logger.warning(f"No suitable agent found for task: {task.name}")
            return False

        try:
            # Update agent status
            with self.lock:
                self.agent_registry[agent_id]['status'] = AgentState.EXECUTING

            task.started_at = datetime.now()
            task.status = TaskStatus.RUNNING

            # Execute task (synchronous for now, can be async)
            result = self._execute_task(agent_instance, task)
            task.result = result
            task.status = TaskStatus.COMPLETED
            task.completed_at = datetime.now()

            logger.info(f"Task completed: {task.name}")
            return True

        except Exception as e:
            logger.error(f"Task execution failed: {str(e)}")
            task.error = str(e)
            task.retry_count += 1

            if task.retry_count < task.max_retries:
                task.status = TaskStatus.RETRYING
                logger.info(f"Retrying task {task.name} ({task.retry_count}/{task.max_retries})")
                return self.delegate_task(task)
            else:
                task.status = TaskStatus.FAILED
                return False

        finally:
            with self.lock:
                if agent_id in self.agent_registry:
                    self.agent_registry[agent_id]['status'] = AgentState.IDLE

    def _execute_task(self, agent_instance: Any, task: Task) -> Any:
        """Execute task on agent instance"""
        # Check if agent has execute method
        if hasattr(agent_instance, 'execute'):
            return agent_instance.execute(task.parameters)
        elif hasattr(agent_instance, 'handle'):
            return agent_instance.handle(task.parameters)
        elif hasattr(agent_instance, 'process'):
            return agent_instance.process(task.parameters)
        else:
            raise ValueError(f"Agent {agent_instance.__class__.__name__} has no executable method")


class LearningFeedbackEngine:
    """Capture and learn from execution outcomes"""

    def __init__(self):
        self.execution_history: List[ExecutionPlan] = []
        self.learning_patterns: Dict[str, float] = defaultdict(float)
        self.lock = threading.RLock()

    def record_execution(self, plan: ExecutionPlan):
        """Record execution for learning"""
        with self.lock:
            self.execution_history.append(plan)

            # Calculate success metrics
            total_tasks = len(plan.tasks)
            successful_tasks = sum(1 for t in plan.tasks if t.status == TaskStatus.COMPLETED)
            success_rate = successful_tasks / total_tasks if total_tasks > 0 else 0

            plan.success = success_rate >= 0.8
            plan.completed_at = datetime.now()

            # Store learning data
            plan.learning_data = {
                'total_tasks': total_tasks,
                'successful_tasks': successful_tasks,
                'success_rate': success_rate,
                'duration': (plan.completed_at - plan.started_at).total_seconds(),
                'timestamp': plan.completed_at.isoformat()
            }

            logger.info(f"Recorded execution: {plan.goal.name} - Success Rate: {success_rate:.2%}")

    def extract_patterns(self) -> Dict[str, Any]:
        """Extract learnable patterns from execution history"""
        patterns = {
            'most_successful_agents': self._get_top_agents(),
            'common_failures': self._get_common_failures(),
            'optimal_sequencing': self._get_optimal_sequences(),
            'timing_patterns': self._get_timing_patterns(),
        }
        return patterns

    def _get_top_agents(self) -> List[Tuple[str, float]]:
        """Find most successful agents"""
        agent_success = defaultdict(lambda: {'success': 0, 'total': 0})
        
        for plan in self.execution_history:
            for task in plan.tasks:
                agent_success[task.agent_type]['total'] += 1
                if task.status == TaskStatus.COMPLETED:
                    agent_success[task.agent_type]['success'] += 1

        success_rates = [
            (agent, data['success'] / data['total'] if data['total'] > 0 else 0)
            for agent, data in agent_success.items()
        ]
        return sorted(success_rates, key=lambda x: x[1], reverse=True)

    def _get_common_failures(self) -> List[Dict[str, Any]]:
        """Identify common failure patterns"""
        failures = []
        for plan in self.execution_history:
            for task in plan.tasks:
                if task.status == TaskStatus.FAILED:
                    failures.append({
                        'task': task.name,
                        'agent': task.agent_type,
                        'error': task.error,
                        'timestamp': task.completed_at.isoformat() if task.completed_at else None
                    })
        return failures[:10]  # Top 10

    def _get_optimal_sequences(self) -> List[List[str]]:
        """Learn optimal task sequences"""
        sequences = []
        for plan in self.execution_history:
            if plan.success:
                sequence = [task.agent_type for task in plan.tasks if task.status == TaskStatus.COMPLETED]
                if sequence:
                    sequences.append(sequence)
        return sequences

    def _get_timing_patterns(self) -> Dict[str, float]:
        """Analyze timing patterns"""
        timing = {}
        for plan in self.execution_history:
            if plan.estimated_duration > 0:
                actual = (plan.completed_at - plan.started_at).total_seconds()
                key = f"{plan.goal.name}_duration"
                timing[key] = actual

        return {k: sum(v) / len([v for k2, v in timing.items() if k2 == k])
                for k, v in timing.items()}


class AgenticCore:
    """Main unified agentic AI core"""

    def __init__(self):
        self.state_manager = StateManager()
        self.goal_engine = GoalEngine()
        self.planning_engine = PlanningEngine(self.goal_engine)
        self.delegation_engine = DelegationEngine()
        self.learning_engine = LearningFeedbackEngine()
        self.is_running = False

    def initialize_agents(self, agent_registry: Dict[str, Tuple[Any, List[str]]]):
        """Initialize all agents with the unified core"""
        for agent_id, (instance, capabilities) in agent_registry.items():
            self.delegation_engine.register_agent(agent_id, instance, capabilities)

    async def run_autonomous_loop(self, context: Dict[str, Any], max_iterations: int = 100):
        """Run autonomous agent loop without user intervention"""
        self.is_running = True
        iteration = 0

        while self.is_running and iteration < max_iterations:
            iteration += 1
            logger.info(f"=== Autonomous Loop Iteration {iteration} ===")

            try:
                # Step 1: Generate goals from context
                goals = self.goal_engine.generate_goals_from_context(context)
                if not goals:
                    logger.info("No goals generated, waiting...")
                    await asyncio.sleep(5)
                    continue

                # Step 2: Prioritize goals
                prioritized_goals = self.goal_engine.prioritize_goals(goals)
                active_goal = prioritized_goals[0]
                logger.info(f"Processing goal: {active_goal.name} (Priority: {active_goal.priority.name})")

                # Step 3: Create execution plan
                plan = self.planning_engine.create_plan(active_goal, self.delegation_engine.agent_registry)

                # Step 4: Execute plan
                plan.started_at = datetime.now()
                for task in plan.tasks:
                    self.delegation_engine.delegate_task(task)
                    await asyncio.sleep(0.1)  # Brief delay between tasks

                # Step 5: Learn from execution
                self.learning_engine.record_execution(plan)
                
                # Step 6: Update context for next iteration
                context['last_execution'] = {
                    'goal': active_goal.name,
                    'success': plan.success,
                    'duration': (plan.completed_at - plan.started_at).total_seconds()
                }

                logger.info(f"Completed goal: {active_goal.name} - Success: {plan.success}")

            except Exception as e:
                logger.error(f"Autonomous loop error: {str(e)}", exc_info=True)

            await asyncio.sleep(2)  # Brief pause before next iteration

    def stop_autonomous_loop(self):
        """Stop the autonomous loop"""
        self.is_running = False
        logger.info("Autonomous loop stopped")

    def get_agentic_status(self) -> Dict[str, Any]:
        """Get comprehensive agentic status"""
        return {
            'running': self.is_running,
            'active_goals': len(self.goal_engine.get_active_goals()),
            'agent_statuses': self.state_manager.state.get('agent_statuses', {}),
            'learning_patterns': self.learning_engine.extract_patterns(),
            'execution_history_length': len(self.learning_engine.execution_history)
        }


# Singleton instance
_agentic_core = None


def get_agentic_core() -> AgenticCore:
    """Get or create singleton agentic core instance"""
    global _agentic_core
    if _agentic_core is None:
        _agentic_core = AgenticCore()
    return _agentic_core
