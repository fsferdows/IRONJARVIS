"""
Agentic AI Engine — The Core of JARVIS Intelligence
====================================================
Bridges the Mission Control system with the JARVIS brain.
Delegates complex task planning to MissionControl while maintaining
backward compatibility with existing code paths.

Capabilities:
- Task complexity detection
- Delegation to MissionControl for multi-step plans
- Simple task fast-path execution
- Error recovery and retry logic
"""

import json
import time
import re
import traceback
import asyncio
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime
from utils.logger import get_logger
from config.settings import Settings

logger = get_logger(__name__)
settings = Settings()


class AgentEngine:
    """
    The Agentic AI Engine — Makes JARVIS think and act like a human.
    
    Now powered by MissionControl for executive-grade autonomy.
    """

    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self.execution_history = []
        self.max_history = 50

        # Import and init MissionControl
        try:
            from core.mission_control import AgenticMissionControl
            self.mission_control = AgenticMissionControl(brain_ref=brain_ref)
            logger.info("✓ Agent Engine initialized — Mission Control active")
        except Exception as e:
            self.mission_control = None
            logger.warning(f"⚠ Agent Engine initialized without Mission Control: {e}")
            
        # Init V9 Agentic Core
        from core.v9_agentic_core import v9_core
        self.v9_core = v9_core
        logger.info("✓ V9 Agentic Core initialized and integrated")

    def set_brain(self, brain_ref):
        """Set brain reference (for late binding)"""
        self.brain = brain_ref
        if self.mission_control:
            self.mission_control.set_brain(brain_ref)

    def is_complex_task(self, command: str) -> bool:
        """Determine if a command requires multi-step planning"""
        cmd_lower = command.lower().strip()
        
        # Priority 1: User explicitly asking for a "mission" or "complex" task
        if any(w in cmd_lower for w in ['mission', 'complex task', 'multi-step', 'autonomous build']):
            return True

        if self.mission_control:
            # Let MissionControl decide (includes LLM-based check)
            return self.mission_control.is_mission_worthy(command)

        # Fallback detection
        # New Autonomy Heuristic: Short commands are NEVER complex
        words = cmd_lower.split()
        if len(words) <= 2 or len(cmd_lower) < 15:
            return False

        complex_indicators = [
            r'(?:create|build|make|generate|design) (?:an? )?(?:app|website|web app|application|project|dashboard|system|platform|saas)',
            r'(?:private banking|ecommerce|e-commerce|portfolio|blog|landing page) (?:app|site|website)',
            r'search .+ (?:and|then|to) (?:click|open|select|summarize)',
            r'go to .+ (?:and|then|to) (?:click|search|find|scroll)',
            r'open .+ (?:and|then|to) (?:search|type|click|navigate)',
            r'send .+ to .+ (?:and|then|to) .+',
            r'fix (?:the |all )?errors?',
            r'heal (?:the )?system',
            r'(?:research|investigate|analyze|study|triage) .+',
            r'(?:set up|setup|configure|install|patch) .+',
            r'(?:automate|schedule|repeat|monitor) .+',
        ]
        for pattern in complex_indicators:
            if re.search(pattern, cmd_lower, re.IGNORECASE):
                return True
        
        if any(w in cmd_lower for w in [' and then ', ' after that ', ' next ', ' followed by ', ' plus ', ' once ']):
            return True
        if cmd_lower.count(' and ') >= 2:
            return True
        return False

    def create_plan(self, command: str):
        """
        Create an execution plan from natural language.
        Returns a Mission object (from MissionControl) or a simple plan dict.
        """
        if self.mission_control:
            return self.mission_control.plan_mission(command)
        
        # Simple fallback plan
        return {
            "objective": command,
            "steps": [{"action": "llm_query", "params": {"query": command}, "description": "Process command"}],
            "status": "planned"
        }

    def _normalize_plan(self, plan: Any) -> Dict[str, Any]:
        """Ensures the plan is a dictionary or valid Mission object (GoalNormalizer)."""
        if isinstance(plan, dict):
            return plan
        if hasattr(plan, 'objective') and hasattr(plan, 'steps'):
            # It's already a Mission or Mission-like object
            return plan
        if isinstance(plan, str):
            # If it's just a string, wrap it as a single-step plan
            return {
                "objective": plan,
                "steps": [{"action": "process_command", "params": {"command": plan}, "description": "Execute: " + plan}],
                "status": "planned"
            }
        # Fallback for other objects
        return {
            "objective": str(plan),
            "steps": [],
            "status": "failed_normalization",
            "error": f"Invalid plan type: {type(plan)}"
        }

    async def execute_plan(self, plan: Any, executor: Callable = None) -> Dict[str, Any]:
        """
        Execute a plan. Delegates to MissionControl if available.
        """
        # Normalize plan first (GoalNormalizer fix)
        plan = self._normalize_plan(plan)
        
        # Safe objective extraction for both dicts and Mission objects
        if isinstance(plan, dict):
            objective = plan.get("objective", "")
        else:
            objective = getattr(plan, 'objective', str(plan))
            
        v9_result = self.v9_core.process_request(objective)
        
        if v9_result.get("status") == "requires_confirmation":
            return {"success": False, "message": v9_result["message"], "action_required": "user_confirmation"}
            
        if not executor and self.brain:
            executor = self.brain.execute_action
            
        # Wrap executor with V9 safety checks
        def safe_executor(action, params):
            check = self.v9_core.execute_action(action, params)
            if check.get("status") == "blocked":
                logger.warning(f"V9 Core blocked action {action}: {check.get('reason')}")
                return {"success": False, "message": f"Blocked by safety layer: {check.get('reason')}"}
            if executor:
                return executor(action, params)
            return {"success": False, "message": "No executor available"}

        # If it's a MissionControl Mission object
        if self.mission_control and hasattr(plan, 'steps'):
            result = await self.mission_control.execute_mission(plan, safe_executor)
            self._record_history(plan.objective if hasattr(plan, 'objective') else str(plan), result)
            return result

        # Fallback for simple plan dicts
        if isinstance(plan, dict):
            steps = plan.get("steps", [])
            if not steps:
                return {"success": False, "message": "No steps to execute"}
            
            results = []
            for step_data in steps:
                action = step_data.get("action", "")
                params = step_data.get("params", {})
                
                # Pronoun Resolution (Autonomous Rule)
                # If searching for 'it', 'this', 'that', use the last known search target
                search_params = params.get("query") or params.get("search_query")
                if search_params and str(search_params).lower().strip() in ["it", "this", "that"]:
                    # Try to retrieve from brain's memory
                    last_query = getattr(self.brain, 'last_search_query', None)
                    if last_query:
                        logger.info(f"🧠 Resolving pronoun '{search_params}' -> '{last_query}'")
                        if "query" in params: params["query"] = last_query
                        if "search_query" in params: params["search_query"] = last_query
                
                # V9 safety check for llm_query and other actions
                # This list defines actions that are considered "safe" or "internal" and don't require external confirmation
                # unless V9 Core explicitly blocks them.
                # Any action not in this list will be subject to V9 Core's confirmation flow if it deems necessary.
                allowed_actions_without_explicit_confirmation = [
                    "llm_query", "respond_text", "analyze", "store_memory", 
                    "system_open_app", "system_close_app", "system_send_message", 
                    "system_perform_task", "browser_search", "system_type_text",
                    "system_scroll", "system_scroll_up", "system_scroll_down",
                    "volume_up", "volume_down", "volume_set", "volume_mute",
                    "lifestyle_kb_add", "lifestyle_kb_save", "lifestyle_tell_joke",
                    "lifestyle_play_game", "lifestyle_handle_game_input", "lifestyle_play_rps",
                    "self_evolve", "core_train", "adaptive_learning"
                ]

                if action == "llm_query" and self.brain:
                    # Still run through safety since it's an action
                    check = self.v9_core.execute_action(action, params)
                    if check.get("status") == "blocked":
                        result = {"success": False, "message": f"Blocked by safety layer: {check.get('reason')}"}
                    else:
                        # Pass recursion guard to nested brain calls
                        result = await self.brain.process_command(params.get("query", ""), context=[{"is_autonomous": True}])
                    results.append(result)
                else:
                    # For other actions, check if they are in the allowed list or require confirmation
                    if action not in allowed_actions_without_explicit_confirmation:
                        v9_action_check = self.v9_core.process_request(f"Execute action: {action} with params: {params}")
                        if v9_action_check.get("status") == "requires_confirmation":
                            results.append({"success": False, "message": v9_action_check["message"], "action_required": "user_confirmation"})
                            continue # Skip execution of this step
                    
                    # Handle potential async executor
                    if asyncio.iscoroutinefunction(safe_executor):
                        result = await safe_executor(action, params)
                    else:
                        result = safe_executor(action, params)
                    results.append(result)
            
            if results:
                return {
                    "success": True,
                    "message": results[-1].get("message", "Plan executed") if isinstance(results[-1], dict) else "Plan executed",
                    "results": results
                }
        
        return {"success": False, "message": "Could not execute plan"}

    def classify_task(self, command: str) -> str:
        """Classify what kind of task this is"""
        if self.mission_control:
            return self.mission_control.classify_task(command)
        return "general"

    def get_mission_history(self, limit: int = 10) -> List[Dict]:
        """Get recent mission history"""
        if self.mission_control:
            return self.mission_control.get_mission_history(limit)
        return self.execution_history[-limit:]

    def get_current_mission(self) -> Optional[Dict]:
        """Get the currently executing mission"""
        if self.mission_control:
            return self.mission_control.get_current_mission()
        return None

    def _record_history(self, goal: str, result: Dict):
        """Record execution in history"""
        self.execution_history.append({
            "timestamp": datetime.now().isoformat(),
            "goal": goal,
            "success": result.get("success", False),
            "message": result.get("message", "")
        })
        if len(self.execution_history) > self.max_history:
            self.execution_history.pop(0)
