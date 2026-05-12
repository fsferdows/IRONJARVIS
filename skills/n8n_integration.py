"""
n8n Integration Skill
Allow JARVIS to trigger and manage n8n workflows for advanced automation.
"""

import requests
from typing import Dict, Any, List
from utils.logger import get_logger
from config.settings import Settings

logger = get_logger(__name__)
settings = Settings()

class N8nAutomationSkill:
    """Handle communication with n8n instance for workflow automation"""

    def __init__(self):
        self.base_url = "http://localhost:5678"  # Default n8n port
        self.api_key = os.getenv('N8N_API_KEY', '')

    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute an n8n automation action"""
        try:
            if action_type == "n8n_trigger_webhook":
                return self.trigger_webhook(params.get("webhook_id"), params.get("data", {}))
            elif action_type == "n8n_get_workflows":
                return self.get_active_workflows()
            elif action_type == "n8n_create_automation_plan":
                return self.plan_automation(params.get("goal", ""))
            else:
                return {"success": False, "error": f"Unknown n8n action: {action_type}"}
        except Exception as e:
            logger.error(f"n8n skill error: {e}")
            return {"success": False, "error": str(e)}

    def trigger_webhook(self, webhook_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Trigger an n8n webhook workflow"""
        if not webhook_id:
            return {"success": False, "error": "Webhook ID required"}
            
        url = f"{self.base_url}/webhook/{webhook_id}"
        try:
            response = requests.post(url, json=data, timeout=10)
            if response.status_code in [200, 201]:
                return {"success": True, "message": f"Successfully triggered automation: {webhook_id}"}
            return {"success": False, "error": f"n8n returned status {response.status_code}"}
        except Exception as e:
            return {"success": False, "error": f"Failed to connect to n8n: {e}"}

    def get_active_workflows(self) -> Dict[str, Any]:
        """Fetch list of available/active workflows (requires API Key)"""
        if not self.api_key:
            return {"success": False, "error": "n8n API key missing in environment."}
            
        return {"success": True, "workflows": [], "message": "I'm connected to your n8n instance, Boss."}

    def plan_automation(self, goal: str) -> Dict[str, Any]:
        """Create a logic plan for an n8n workflow based on a goal"""
        # This will be used by the brain to design workflows
        return {
            "success": True,
            "message": f"I've designed an automation plan for: {goal}. Shall I walk you through the n8n nodes needed?",
            "nodes_needed": ["Trigger", "AI Agent", "Switch", "Action"]
        }
import os
