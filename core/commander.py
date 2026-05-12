"""
Commander Module (Execution Pipeline - Stage 1)
================================================
The entry point for all commands in the true Agentic Pipeline.

Responsibilities:
1. Receive raw user input.
2. Determine intent (Chat vs Task) using IntentRouter + LLM heuristics.
3. Route to the appropriate downstream handler (LLM for Chat, Planner for Tasks).
4. Return immediate response if chat, or initiate the autonomous pipeline if task.

Usage:
    commander = Commander()
    result = commander.execute(user_input)
"""

from typing import Dict, Any, Optional
from utils.logger import get_logger
from core.service_registry import ServiceRegistry
from core.intent_router import classify_intent, CHAT_TASK, SEARCH_TASK

logger = get_logger(__name__)


class Commander:
    """
    Stage 1 of the Execution Pipeline.
    Determines WHAT the user wants and routes to the right subsystem.
    """
    
    def __init__(self):
        self.registry = ServiceRegistry.get()
        logger.info("🛡️ Commander online.")
        
    def _is_agentic_task(self, intent: str, command: str) -> bool:
        """
        Determine if the command requires the full Planner -> Executor pipeline.
        Simple chats and basic searches generally bypass the heavy pipeline.
        """
        # All intents except explicit CHAT or SEARCH are treated as tasks requiring tools
        if intent in [CHAT_TASK]:
            # Further heuristic: if command starts with action verbs (create, make, build, post, tweet, book)
            # but regex missed it, we can force agentic here. For now, rely on intent_router.
            return False
            
        return True

    async def process(self, command: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Process the raw command string.
        
        Args:
            command: The raw text string from the user.
            context: Optional context from earlier in the nervous system.
            
        Returns:
            Dict containing the 'success' flag, a 'message', and the 'actions' taken.
        """
        logger.info(f"🛡️ Commander received command: '{command}'")
        
        # 1. Classify Intent
        intent = classify_intent(command)
        logger.info(f"🛡️ Commander classified intent: {intent}")
        
        is_task = self._is_agentic_task(intent, command)
        
        # 2. Route Command
        if not is_task:
            return self._handle_chat(command, intent, context)
        else:
            return await self._handle_task(command, intent, context)

    def _handle_chat(self, command: str, intent: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Route to standard conversational LLM."""
        logger.info("🛡️ Commander routing to CHAT subsystem.")
        
        brain = self.registry.get_service("brain")
        if not brain:
            return {
                "success": False,
                "message": "Brain service unavailable for chat.",
                "actions": [],
                "intent": intent
            }
            
        # Get context from memory
        memory = self.registry.get_service("memory")
        chat_context = memory.get_context(max_turns=5) if memory else []
        
        # Fallback to brain's ask_llm
        try:
            # simple conversational response
            sys_prompt = "You are JARVIS. Respond conversationally to the user. Keep it concise."
            response = brain.ask_llm(
                prompt=command,
                system_prompt=sys_prompt,
                context_messages=chat_context
            )
            return {
                "success": True,
                "message": response,
                "actions": [],
                "intent": intent,
                "pipeline": "chat"
            }
        except Exception as e:
            logger.error(f"Chat execution failed: {e}")
            return {
                "success": False,
                "message": f"I experienced a conversational error: {str(e)}",
                "actions": [],
                "intent": intent
            }

    async def _handle_task(self, command: str, intent: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Route to Planner for full autonomous execution."""
        logger.info(f"🛡️ Commander routing to PLANNER subsystem (intent: {intent}).")
        
        planner = self.registry.get_service("planner")
        if not planner:
            return {
                "success": False,
                "message": "Planner service offline. I cannot execute complex tasks right now.",
                "actions": [],
                "intent": intent,
                "pipeline": "task"
            }
            
        try:
            plan = planner.create_plan(command, intent=intent, context=context)
            
            # If the planner fails to make a plan
            if not plan.get("success"):
                return {
                    "success": False,
                    "message": f"I couldn't formulate a plan for that: {plan.get('error')}",
                    "actions": [],
                    "intent": intent,
                    "pipeline": "task"
                }
                
            executor = self.registry.get_service("executor")
            if not executor:
                return {
                    "success": False,
                    "message": "Executor service offline. I have a plan but cannot execute it.",
                    "actions": [],
                    "plan": plan,
                    "intent": intent,
                    "pipeline": "task"
                }

            # 3. Hand off to Executor (ASYNCHRONOUS)
            logger.info("🛡️ Commander handing off plan to Executor.")
            execution_result = await executor.execute_plan(plan)
            
            # Incorporate intent and thought into output
            execution_result["intent"] = intent
            execution_result["pipeline"] = "task"
            execution_result["thought"] = plan.get("thought", "")
            
            return execution_result
            
        except Exception as e:
            logger.error(f"Task routing failed: {e}")
            return {
                "success": False,
                "message": f"I encountered a failure while routing the task: {str(e)}",
                "actions": [],
                "intent": intent,
                "pipeline": "task"
            }
