"""
Unified Agentic AI Integration Layer

Integrates all agentic components:
- Agentic Core
- Agent Pool Manager
- Async Executor
- Learning Engine

This is the glue that makes JARVIS a true autonomous agent.
"""

import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime
import threading

from utils.logger import get_logger
from core.agentic_core_unified import (
    AgenticCore, Goal, ExecutionPriority, StateManager,
    get_agentic_core
)
from core.agent_pool_manager import (
    AgentPoolManager, AgentCapability, get_agent_pool
)
from core.async_executor import (
    AsyncExecutor, AsyncTask, ExecutionMode, get_async_executor
)
from core.learning_engine import (
    LearningEngine, ExecutionOutcome, OutcomeType, get_learning_engine
)

logger = get_logger(__name__)


class UnifiedAgenticAI:
    """
    Central hub integrating all agentic components
    
    This class orchestrates:
    1. Goal generation and management
    2. Agent pool management
    3. Async task execution
    4. Continuous learning
    
    Creates a cohesive agentic AI system.
    """

    def __init__(self):
        # Get singleton instances
        self.agentic_core = get_agentic_core()
        self.agent_pool = get_agent_pool()
        self.async_executor = get_async_executor(max_concurrent=20)
        self.learning_engine = get_learning_engine()
        
        # State management
        self.is_operating = False
        self.operation_thread = None
        self.lock = threading.RLock()
        
        # Monitoring
        self.last_goal_sync = datetime.now()
        self.goal_sync_interval = 10  # seconds

    def register_all_agents(self, agent_registry: Dict[str, Dict[str, Any]]):
        """
        Register all agents with the unified system
        
        Expected format:
        {
            'AgentName': {
                'instance': agent_instance,
                'capabilities': {
                    'capability_name': AgentCapability(...)
                },
                'type': 'agent_type',
                'metadata': {...}
            }
        }
        """
        for agent_name, agent_info in agent_registry.items():
            try:
                # Register with agent pool
                agent_id = self.agent_pool.register_agent(
                    agent_instance=agent_info['instance'],
                    agent_name=agent_name,
                    agent_type=agent_info.get('type', 'generic'),
                    capabilities=agent_info.get('capabilities', {}),
                    metadata=agent_info.get('metadata', {})
                )

                # Register with delegation engine
                self.agentic_core.delegation_engine.register_agent(
                    agent_id=agent_id,
                    agent_instance=agent_info['instance'],
                    capabilities=list(agent_info.get('capabilities', {}).keys())
                )

                logger.info(f"Registered agent with unified system: {agent_name}")

            except Exception as e:
                logger.error(f"Failed to register agent {agent_name}: {e}", exc_info=True)

    async def process_user_input(self, 
                                 user_input: str,
                                 user_context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process user input and generate autonomous response
        
        Flow:
        1. Parse user input to extract goals
        2. Combine with system context
        3. Generate goals
        4. Plan execution
        5. Execute asynchronously
        6. Learn from outcomes
        """
        logger.info(f"Processing user input: {user_input}")
        
        # Extract goals from user input
        user_goal = Goal(
            name=user_input[:50],  # Use first 50 chars as name
            description=user_input,
            priority=ExecutionPriority.HIGH
        )
        
        # Merge with system context
        combined_context = {
            **user_context,
            'user_input': user_input,
            'user_goal': user_input
        }
        
        # Generate comprehensive goals
        goals = self.agentic_core.goal_engine.generate_goals_from_context(combined_context)
        
        if not goals:
            logger.warning("No goals generated from user input")
            return {
                'success': False,
                'message': 'Could not generate goals from input',
                'execution_id': None
            }
        
        # Execute goals
        execution_id = await self._execute_goals(goals)
        
        return {
            'success': True,
            'execution_id': execution_id,
            'goals_count': len(goals),
            'message': f'Processing {len(goals)} goal(s)'
        }

    async def _execute_goals(self, goals: List[Goal]) -> str:
        """Execute a set of goals asynchronously"""
        execution_id = f"exec_{datetime.now().timestamp()}"
        
        # Prioritize goals
        prioritized = self.agentic_core.goal_engine.prioritize_goals(goals)
        
        async_tasks = []
        
        for goal in prioritized:
            try:
                # Create execution plan
                plan = self.agentic_core.planning_engine.create_plan(
                    goal,
                    self.agent_pool.agents
                )
                
                # Submit each task to async executor
                for task in plan.tasks:
                    coro = self._execute_task(task, execution_id)
                    task_id = await self.async_executor.submit_coroutine(
                        name=task.name,
                        coro=coro,
                        priority=task.priority.value,
                        callback=self._task_completed
                    )
                    async_tasks.append(task_id)
                    
            except Exception as e:
                logger.error(f"Failed to plan goal {goal.name}: {e}", exc_info=True)
        
        logger.info(f"Submitted {len(async_tasks)} tasks for execution (ID: {execution_id})")
        return execution_id

    async def _execute_task(self, task, execution_id: str) -> Dict[str, Any]:
        """Execute a single task through the agent pool"""
        try:
            # Select suitable agent
            agent_id = self.agent_pool.select_agent(
                capability_name=task.name,
                agent_type=task.agent_type
            )
            
            if not agent_id:
                logger.warning(f"No suitable agent for task: {task.name}")
                return {
                    'success': False,
                    'error': 'No suitable agent available'
                }
            
            # Execute on agent
            success, result = await self.agent_pool.execute_on_agent(
                agent_id=agent_id,
                capability_name=task.name,
                parameters=task.parameters,
                timeout=task.parameters.get('timeout', 30)
            )
            
            # Record learning outcome
            outcome_type = OutcomeType.SUCCESS if success else OutcomeType.FAILURE
            outcome = ExecutionOutcome(
                execution_id=execution_id,
                agent_type=self.agent_pool.agents[agent_id].agent_type,
                task_name=task.name,
                outcome_type=outcome_type,
                duration=0.0,  # TODO: measure actual duration
                success_score=1.0 if success else 0.0,
                feedback={'result': result}
            )
            
            self.learning_engine.record_execution(outcome)
            
            return {
                'success': success,
                'result': result,
                'agent_id': agent_id
            }
            
        except Exception as e:
            logger.error(f"Task execution failed: {e}", exc_info=True)
            
            outcome = ExecutionOutcome(
                execution_id=execution_id,
                agent_type='unknown',
                task_name=task.name,
                outcome_type=OutcomeType.FAILURE,
                duration=0.0,
                success_score=0.0,
                error_message=str(e)
            )
            
            self.learning_engine.record_execution(outcome)
            
            return {
                'success': False,
                'error': str(e)
            }

    async def _task_completed(self, task: AsyncTask):
        """Callback when task completes"""
        logger.info(f"Task completed: {task.name} - State: {task.state.value}")

    async def autonomous_operation_loop(self, max_iterations: int = -1):
        """
        Main autonomous operation loop
        
        Runs continuously, generating and executing goals
        """
        self.is_operating = True
        iteration = 0
        
        while self.is_operating and (max_iterations == -1 or iteration < max_iterations):
            iteration += 1
            logger.info(f"=== Autonomous Operation Iteration {iteration} ===")
            
            try:
                # Get current system context
                context = self._gather_system_context()
                
                # Generate goals from system state
                goals = self.agentic_core.goal_engine.generate_goals_from_context(context)
                
                if goals:
                    # Execute goals
                    execution_id = await self._execute_goals(goals)
                    logger.info(f"Launched autonomous execution: {execution_id}")
                else:
                    logger.info("No goals generated from current context")
                
                # Brief pause before next iteration
                await asyncio.sleep(5)
                
            except Exception as e:
                logger.error(f"Autonomous loop error: {e}", exc_info=True)
                await asyncio.sleep(10)

    def stop_autonomous_operation(self):
        """Stop autonomous operation"""
        self.is_operating = False
        logger.info("Autonomous operation stopped")

    def _gather_system_context(self) -> Dict[str, Any]:
        """Gather current system context for goal generation"""
        return {
            'timestamp': datetime.now().isoformat(),
            'pool_status': self.agent_pool.get_pool_status(),
            'learning_summary': self.learning_engine.get_learning_summary(),
            'async_status': self.async_executor.get_status(),
            'agentic_status': self.agentic_core.get_agentic_status()
        }

    def get_unified_status(self) -> Dict[str, Any]:
        """Get comprehensive status of unified agentic AI system"""
        return {
            'is_operating': self.is_operating,
            'timestamp': datetime.now().isoformat(),
            'pool_status': self.agent_pool.get_pool_status(),
            'async_executor': self.async_executor.get_status(),
            'learning_summary': self.learning_engine.get_learning_summary(),
            'agentic_core': self.agentic_core.get_agentic_status()
        }

    def get_learning_insights(self) -> Dict[str, Any]:
        """Get detailed learning insights"""
        return {
            'execution_summary': self.learning_engine.get_learning_summary(),
            'bottlenecks': self.learning_engine.identify_bottlenecks(),
            'recommendations': self.learning_engine.recommend_optimizations(),
            'agent_profiles': {
                agent_type: self.learning_engine.get_agent_insights(agent_type)
                for agent_type in self.learning_engine.agent_profiles.keys()
            }
        }


# Singleton instance
_unified_agentic_ai = None


def get_unified_agentic_ai() -> UnifiedAgenticAI:
    """Get or create singleton unified agentic AI instance"""
    global _unified_agentic_ai
    if _unified_agentic_ai is None:
        _unified_agentic_ai = UnifiedAgenticAI()
    return _unified_agentic_ai
