"""
AGENTIC ACTIVATION LAYER - JARVIS MASTER CONTROL
═══════════════════════════════════════════════════

🚀 Makes JARVIS operate as TRUE AGENTIC AI

This layer intercepts ALL commands and:
1. Routes them through agentic execution pathways
2. Uses autonomous agents for complex tasks
3. Leverages multi-agent coordination
4. Executes with self-supervision and learning
5. Returns structured action results instead of chat responses

Activates when:
- Agent mode is ON
- SOUL_MODE or AUTOPILOT_MODE is active
- Task complexity > threshold
- User doesn't require chat response format
"""

import asyncio
import json
import logging
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime
from enum import Enum
from dataclasses import dataclass, field

logger = logging.getLogger("JARVIS.AgenticActivation")


class TaskComplexity(Enum):
    """Task complexity levels"""
    TRIVIAL = 0      # Simple queries, status checks
    SIMPLE = 1       # Single action (open app, play music)
    MODERATE = 2     # 2-3 step tasks
    COMPLEX = 3      # Multi-agent coordination needed
    EXPERT = 4       # Requires specialized knowledge


class ExecutionStrategy(Enum):
    """How to execute a task"""
    DIRECT = "direct"                      # LLM response only
    AGENTIC = "agentic"                    # Use agent execution
    MULTI_AGENT = "multi_agent"            # Coordinate agents
    AUTONOMOUS = "autonomous"              # Self-supervised execution
    HYBRID = "hybrid"                      # Mix of LLM + agents


@dataclass
class AgenticTask:
    """A task for agentic execution"""
    task_id: str
    objective: str
    complexity: TaskComplexity
    strategy: ExecutionStrategy
    context: Dict[str, Any] = field(default_factory=dict)
    agents_required: List[str] = field(default_factory=list)
    timeout_seconds: int = 300
    auto_heal: bool = True
    learning_enabled: bool = True
    
    def __hash__(self):
        return hash(self.task_id)


class AgenticAnalyzer:
    """
    Analyzes commands to determine optimal agentic execution path.
    Estimates complexity, required agents, and strategy.
    """
    
    def __init__(self):
        self.complexity_patterns = {
            "trivial": r"(time|date|day|weather|status|help|who are you|what can you)",
            "simple_action": r"(open|close|play|stop|pause|volume|brightness|search|google|youtube)",
            "file_operation": r"(read|write|save|copy|move|delete|create|edit|upload|download)",
            "coding": r"(code|script|debug|fix|test|build|compile|deploy|refactor)",
            "analysis": r"(analyze|analyze|research|investigate|summarize|extract|parse)",
            "planning": r"(plan|schedule|organize|arrange|coordinate|manage)",
            "automation": r"(automate|repeat|configure|setup|install|integrate)",
            "multi_step": r"(and|then|after that|next|also|meanwhile|simultaneously)",
        }
        
        self.agent_mappings = {
            "file_operation": ["files", "system"],
            "coding": ["coding", "skill_developer"],
            "analysis": ["data_analysis", "legal_analysis", "academic_research"],
            "planning": ["executive", "project"],
            "automation": ["automation", "n8n"],
            "web": ["browser", "web_automator"],
            "social": ["social_auto", "social_monitor"],
            "media": ["media", "vision"],
            "system": ["system", "sysinfo"],
        }
    
    def analyze_command(self, command: str, context: Dict = None) -> AgenticTask:
        """Analyze command and return task specification"""
        import uuid
        import re
        
        cmd_lower = command.lower()
        task_id = str(uuid.uuid4())[:8]
        
        # Determine complexity
        complexity = self._estimate_complexity(cmd_lower)
        
        # Determine required agents
        agents = self._identify_required_agents(cmd_lower)
        
        # Determine strategy
        strategy = self._select_strategy(complexity, len(agents) > 1)
        
        # Create task
        task = AgenticTask(
            task_id=task_id,
            objective=command,
            complexity=complexity,
            strategy=strategy,
            agents_required=agents,
            context=context or {}
        )
        
        logger.info(f"📊 Task Analysis: {command[:50]}...")
        logger.info(f"   Complexity: {complexity.name}")
        logger.info(f"   Strategy: {strategy.value}")
        logger.info(f"   Agents: {agents}")
        
        return task
    
    def _estimate_complexity(self, cmd_lower: str) -> TaskComplexity:
        """Estimate task complexity"""
        import re
        
        # Check for multi-step indicators
        multi_step = any(w in cmd_lower for w in ["and", "then", "after that", "next", "also", "meanwhile"])
        
        # Count words (more = more complex)
        word_count = len(cmd_lower.split())
        
        # Check for specific patterns
        if any(re.search(pattern, cmd_lower) for pattern in [self.complexity_patterns["trivial"]]):
            return TaskComplexity.TRIVIAL
        elif any(re.search(pattern, cmd_lower) for pattern in [self.complexity_patterns["simple_action"]]):
            return TaskComplexity.SIMPLE if word_count <= 3 else TaskComplexity.MODERATE
        elif multi_step or word_count > 6:
            return TaskComplexity.COMPLEX
        elif any(re.search(pattern, cmd_lower) for pattern in [self.complexity_patterns["coding"], self.complexity_patterns["analysis"]]):
            return TaskComplexity.EXPERT
        else:
            return TaskComplexity.MODERATE
    
    def _identify_required_agents(self, cmd_lower: str) -> List[str]:
        """Identify which agents are needed"""
        agents = []
        
        for category, agent_list in self.agent_mappings.items():
            pattern = self.complexity_patterns.get(category, "")
            if pattern and any(w in cmd_lower for w in pattern.split("|")):
                agents.extend(agent_list)
        
        # Default to master agentic for unknown tasks
        if not agents:
            agents = ["master_agentic"]
        
        return list(set(agents))  # Remove duplicates
    
    def _select_strategy(self, complexity: TaskComplexity, multi_agent: bool) -> ExecutionStrategy:
        """Select execution strategy based on complexity"""
        if complexity == TaskComplexity.TRIVIAL:
            return ExecutionStrategy.DIRECT
        elif complexity == TaskComplexity.SIMPLE:
            return ExecutionStrategy.AGENTIC
        elif complexity in [TaskComplexity.MODERATE, TaskComplexity.COMPLEX]:
            return ExecutionStrategy.MULTI_AGENT if multi_agent else ExecutionStrategy.AGENTIC
        else:  # EXPERT
            return ExecutionStrategy.AUTONOMOUS


class AgenticExecutor:
    """
    Executes agentic tasks using appropriate agents and strategies.
    Handles execution, error recovery, and learning.
    """
    
    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self.analyzer = AgenticAnalyzer()
        self.task_history: List[AgenticTask] = []
        self.execution_cache: Dict[str, Dict] = {}
    
    async def execute_command(self, command: str, context: Dict = None) -> Dict[str, Any]:
        """
        Execute a command through agentic pathways.
        Returns action results, not chat responses.
        """
        try:
            # Analyze command
            task = self.analyzer.analyze_command(command, context)
            self.task_history.append(task)
            
            # Select execution path
            if task.strategy == ExecutionStrategy.DIRECT:
                return await self._execute_direct(task)
            elif task.strategy == ExecutionStrategy.AGENTIC:
                return await self._execute_agentic_single(task)
            elif task.strategy == ExecutionStrategy.MULTI_AGENT:
                return await self._execute_multi_agent(task)
            elif task.strategy == ExecutionStrategy.AUTONOMOUS:
                return await self._execute_autonomous(task)
            else:  # HYBRID
                return await self._execute_hybrid(task)
        
        except Exception as e:
            logger.error(f"❌ Agentic execution failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "fallback_to_llm": True
            }
    
    async def _execute_direct(self, task: AgenticTask) -> Dict[str, Any]:
        """Execute simple response directly"""
        logger.info(f"📝 DIRECT: {task.objective}")
        
        # For trivial tasks, still use an agent but bypass heavy processing
        if task.agents_required and self.brain:
            agent_name = task.agents_required[0]
            if agent_name in self.brain.skills and self.brain.skills[agent_name]:
                agent = self.brain.skills[agent_name]
                if hasattr(agent, 'execute'):
                    result = await self._safe_execute(agent.execute, task.objective)
                    if result.get("success"):
                        return result
        
        return {
            "success": False,
            "fallback_to_llm": True
        }
    
    async def _execute_agentic_single(self, task: AgenticTask) -> Dict[str, Any]:
        """Execute using a single agent"""
        logger.info(f"🤖 AGENTIC: {task.objective} ({task.agents_required})")
        
        for agent_name in task.agents_required:
            if not self.brain or agent_name not in self.brain.skills:
                continue
            
            agent = self.brain.skills[agent_name]
            
            # Try standard execution method
            if hasattr(agent, 'execute_task'):
                result = await self._safe_execute(agent.execute_task, task.objective, task.context)
                if result.get("success"):
                    return result
            
            elif hasattr(agent, 'execute'):
                result = await self._safe_execute(agent.execute, task.objective)
                if result.get("success"):
                    return result
            
            elif hasattr(agent, 'process'):
                result = await self._safe_execute(agent.process, task.objective)
                if result.get("success"):
                    return result
        
        return {
            "success": False,
            "message": f"No suitable agent found for: {task.objective}",
            "fallback_to_llm": True
        }
    
    async def _execute_multi_agent(self, task: AgenticTask) -> Dict[str, Any]:
        """Coordinate multiple agents"""
        logger.info(f"🤝 MULTI_AGENT: {task.objective} ({task.agents_required})")
        
        if not self.brain or not hasattr(self.brain, 'crew_leader'):
            return {"success": False, "fallback_to_llm": True}
        
        # Use crew leader for multi-agent coordination
        crew_leader = self.brain.crew_leader
        
        try:
            result = await self._safe_execute(
                crew_leader.execute_mission,
                task.objective,
                task.agents_required
            )
            if result and result.get("success"):
                return result
        except Exception as e:
            logger.warning(f"Crew leader failed: {e}")
        
        return {
            "success": False,
            "fallback_to_llm": True
        }
    
    async def _execute_autonomous(self, task: AgenticTask) -> Dict[str, Any]:
        """Execute with autonomous self-supervision"""
        logger.info(f"🚀 AUTONOMOUS: {task.objective}")
        
        if not self.brain:
            return {"success": False, "fallback_to_llm": True}
        
        # Use mission control for autonomous execution
        if hasattr(self.brain, 'mission_control'):
            try:
                # FIX: AgenticMissionControl uses 'execute_mission', not 'execute_autonomous_mission'
                method = getattr(self.brain.mission_control, 'execute_mission', 
                                getattr(self.brain.mission_control, 'execute_autonomous_mission', None))
                if method:
                    result = await self._safe_execute(method, task.objective)
                    if result and result.get("success"):
                        return result
            except Exception as e:
                logger.warning(f"Mission control failed: {e}")
        
        # Fallback to agent engine
        if hasattr(self.brain, 'agent_engine'):
            try:
                plan = self.brain.agent_engine.create_plan(task.objective)
                result = await self._safe_execute(
                    self.brain.agent_engine.execute_plan,
                    plan
                )
                if result and result.get("success"):
                    return result
            except Exception as e:
                logger.warning(f"Agent engine failed: {e}")
        
        return {
            "success": False,
            "fallback_to_llm": True
        }
    
    async def _execute_hybrid(self, task: AgenticTask) -> Dict[str, Any]:
        """Execute using hybrid approach (agent + LLM)"""
        logger.info(f"🔄 HYBRID: {task.objective}")
        
        # Try agentic first
        agentic_result = await self._execute_agentic_single(task)
        
        if agentic_result.get("success"):
            return agentic_result
        
        # Fall back to LLM
        return {
            "success": False,
            "fallback_to_llm": True
        }
    
    async def _safe_execute(self, func: Callable, *args, **kwargs) -> Dict[str, Any]:
        """Safely execute a function with timeout and error handling"""
        try:
            # Check if function is async
            if asyncio.iscoroutinefunction(func):
                result = await asyncio.wait_for(func(*args, **kwargs), timeout=30)
            else:
                result = func(*args, **kwargs)
            
            # Normalize result
            if isinstance(result, dict):
                return result
            elif result:
                return {"success": True, "result": result}
            else:
                return {"success": False}
        
        except asyncio.TimeoutError:
            logger.warning(f"Execution timeout: {func.__name__}")
            return {"success": False, "error": "timeout"}
        except Exception as e:
            logger.warning(f"Execution error in {func.__name__}: {e}")
            return {"success": False, "error": str(e)}


class AgenticActivationController:
    """
    Master controller for agentic activation.
    Decides when to use agentic pathways vs LLM responses.
    """
    
    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self.executor = AgenticExecutor(brain_ref)
        self.analyzer = AgenticAnalyzer()
        
        # Agentic mode settings
        self.agentic_enabled = True
        self.force_agentic = False
        self.min_complexity_for_agentic = TaskComplexity.SIMPLE
        
        logger.info("🎯 Agentic Activation Controller initialized")
    
    async def process_command(self, command: str, context: Dict = None) -> Dict[str, Any]:
        """
        Process command with agentic activation.
        
        Returns:
        - If successful: Agentic result with actions
        - If failed: {"fallback_to_llm": True} to use normal LLM path
        """
        
        if not self.agentic_enabled:
            return {"fallback_to_llm": True}
        
        # Analyze command complexity
        task = self.analyzer.analyze_command(command, context)
        
        # Check if should use agentic path
        should_use_agentic = (
            self.force_agentic or
            task.complexity.value >= self.min_complexity_for_agentic.value
        )
        
        if not should_use_agentic:
            return {"fallback_to_llm": True}
        
        # For COMPLEX or EXPERT tasks, prioritize the full Agentic Mission Control
        # which has self-correction and iterative execution.
        if task.complexity.value >= TaskComplexity.COMPLEX.value:
            logger.info(f"🚀 COMPLEX TASK DETECTED: Routing to full Agentic Mission Control")
            return await self.executor.execute_command(command, context)

        # Execute agentic path using the Phase 2 Commander for simpler tasks
        from core.service_registry import ServiceRegistry
        commander = ServiceRegistry.get().get_service("commander")
        
        if commander:
            result = await commander.process(command, context)
            # Emulate the expected keys from the old executor
            if not result.get("success", False):
                return {"fallback_to_llm": True}
            return result
        else:
            # If commander not found, fallback to old executor
            result = await self.executor.execute_command(command, context)
            
            # If agent execution failed, fallback to LLM
            if result.get("success") is False and result.get("fallback_to_llm"):
                return {"fallback_to_llm": True}
            
            return result
    
    def set_agentic_mode(self, enabled: bool) -> None:
        """Enable/disable agentic mode"""
        self.agentic_enabled = enabled
        mode_str = "ENABLED" if enabled else "DISABLED"
        logger.info(f"🎯 Agentic mode {mode_str}")
    
    def force_agentic_execution(self, force: bool = True) -> None:
        """Force all commands through agentic path"""
        self.force_agentic = force
        logger.info(f"🔥 Forced agentic execution: {force}")
    
    def set_minimum_complexity(self, complexity: TaskComplexity) -> None:
        """Set minimum complexity threshold for agentic execution"""
        self.min_complexity_for_agentic = complexity
        logger.info(f"📊 Agentic activation threshold: {complexity.name}")
