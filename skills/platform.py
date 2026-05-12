"""
Platform Service Skill
Manages JARVIS as an AI platform (API generation, service status, usage metrics)
"""

import uuid
import json
import os
from datetime import datetime
from typing import Dict, Any, List
from utils.logger import get_logger

logger = get_logger(__name__)

class PlatformSkill:
    """Handles JARVIS platform operations for the Master's future service expansion"""
    
    def __init__(self):
        self.data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
        self.api_file = os.path.join(self.data_dir, 'platform_api.json')
        os.makedirs(self.data_dir, exist_ok=True)
        
        if not os.path.exists(self.api_file):
            with open(self.api_file, 'w') as f:
                json.dump({"api_keys": [], "total_requests": 0}, f)

    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute platform actions"""
        if action_type == "platform_generate_api":
            return self.generate_api_key(params.get("user_label", "default_user"))
        elif action_type == "platform_status":
            return self.get_platform_status()
        return {"success": False, "error": f"Unknown platform action: {action_type}"}

    def generate_api_key(self, user_label: str) -> Dict[str, Any]:
        """Generates a unique API key for the JARVIS platform"""
        try:
            new_key = f"jv-{uuid.uuid4().hex[:16]}"
            timestamp = datetime.now().isoformat()
            
            with open(self.api_file, 'r') as f:
                data = json.load(f)
            
            data["api_keys"].append({
                "label": user_label,
                "key": new_key,
                "created_at": timestamp,
                "status": "active"
            })
            
            with open(self.api_file, 'w') as f:
                json.dump(data, f, indent=2)
            
            logger.info(f"✓ Generated new platform API key for: {user_label}")
            return {
                "success": True,
                "api_key": new_key,
                "message": f"Immediately, Master. I have generated a new platform API key for {user_label}."
            }
        except Exception as e:
            logger.error(f"Failed to generate API key: {e}")
            return {"success": False, "error": str(e)}

    def get_platform_status(self) -> Dict[str, Any]:
        """Returns the current status of the JARVIS AI platform"""
        try:
            with open(self.api_file, 'r') as f:
                data = json.load(f)
            
            return {
                "success": True,
                "api_count": len(data["api_keys"]),
                "requests": data["total_requests"],
                "status": "online",
                "message": "The JARVIS platform is currently online and fully operational, Master."
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
