"""
Unified Planner (Execution Pipeline - Stage 2)
===============================================
Takes an intent and an objective, pulling all available capabilities from the 
ToolRegistry, and asks the LLM to synthesize a step-by-step Execution Plan.

Replaces the ad-hoc LLM calling in `mission_control.py`.

Usage:
    planner = UnifiedPlanner()
    plan = planner.create_plan("build a personal website", intent="PROJECT_TASK")
"""

import json
import re
from typing import Dict, Any, Optional
from utils.logger import get_logger
from core.service_registry import ServiceRegistry

logger = get_logger(__name__)


class UnifiedPlanner:
    """
    Stage 2 of the Execution Pipeline.
    Analyzes the task and produces a sequence of actionable tool calls.
    """
    
    def __init__(self):
        self.registry = ServiceRegistry.get()
        logger.info("🗺️  Unified Planner online.")

    def _extract_json(self, text: str) -> Optional[Dict[str, Any]]:
        """Extract JSON safely from LLM text."""
        if not text:
            return None
        
        # Try simple regex block extraction
        json_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', text, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group(1))
            except Exception:
                pass
                
        # Try finding first { and last }
        start_idx = text.find('{')
        end_idx = text.rfind('}')
        if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
            try:
                return json.loads(text[start_idx:end_idx+1])
            except Exception:
                pass
                
        return None

    def create_plan(self, objective: str, intent: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Produce a step-by-step execution plan using the Brain's LLM and the ToolRegistry.
        """
        logger.info(f"🗺️  Unified Planner crafting plan for: '{objective}'")
        
        brain = self.registry.get_service("brain")
        tool_registry = self.registry.get_service("tools")
        
        if not brain or not tool_registry:
            return {
                "success": False,
                "error": "Missing brain or tool_registry service."
            }
            
        # 1. Fetch available capabilities
        tools_info = tool_registry.list_tools()
        capabilities_list = ""
        for t in tools_info:
            capabilities_list += f"- **{t['name']}** (Provides: {', '.join(t['capabilities'])}): {t.get('description', '')}\n"
        
        # 2. Build the System Prompt
        sys_prompt = f"""You are JARVIS, an advanced Agentic AI Planner.
Your job is to break down the user's objective into a step-by-step JSON plan.

AVAILABLE TOOLS & CAPABILITIES:
{capabilities_list}

RULES:
1. Map each step to the EXPLICIT capability keyword needed.
2. DO NOT blindly repeat the same search steps. If you search once, assume you have the information and proceed to act on it.
3. Keep the plan as short as possible (maximum 3-5 steps).
4. Identify exactly what 'params' each tool needs (like 'query' for search, or 'url' for navigation) and provide them.

Respond ONLY with a valid JSON object in this format:
{{
  "thought": "Briefly explain the strategy (max 1 sentence)",
  "steps": [
    {{
      "id": "step_1",
      "capability": "browser_search", 
      "description": "Executing search on topic",
      "params": {{"query": "exact search term here"}}
    }}
  ]
}}
"""
        
        try:
            # 3. Query the LLM
            response = brain.ask_llm(
                prompt=objective,
                system_prompt=sys_prompt
            )
            
            # 4. Parse the Plan
            plan_data = self._extract_json(response)
            
            if not plan_data or "steps" not in plan_data:
                logger.error(f"Planner failed to extract JSON from: {response}")
                return {
                    "success": False,
                    "error": "Failed to generate a valid JSON plan structure.",
                    "raw_response": response
                }
                
            logger.info(f"🗺️  Planner successfully generated {len(plan_data['steps'])} steps.")
            return {
                "success": True,
                "objective": objective,
                "intent": intent,
                "thought": plan_data.get("thought", ""),
                "steps": plan_data["steps"]
            }
            
        except Exception as e:
            logger.error(f"Planning failed: {e}")
            return {
                "success": False,
                "error": str(e)
            }
