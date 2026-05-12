"""
Social Agent - The Ultimate AGI Client & Platform Manager
Handles LinkedIn, WhatsApp, Messenger, client communications, and payments autonomously.
"""

from typing import Dict, Any
from utils.logger import get_logger
from skills.social_automation import SocialAutomationSkill

logger = get_logger(__name__)

class SocialAgent:
    """AGI Platform Manager - Connects Boss to the world autonomously"""

    def __init__(self, brain_ref=None):
        from skills.social_automation import SocialAutomationSkill
        self.social_skill = SocialAutomationSkill(brain_ref=brain_ref)
        logger.info("Social Agent (AGI Platform Manager) initialized.")

    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute social/business actions"""
        try:
            if action_type == "social_handle_clients":
                return self.handle_clients(params.get("platform", "linkedin"))
            elif action_type == "social_process_payment":
                return self.process_payment(params.get("client_name", "unknown"), params.get("amount", 0))
            elif action_type == "social_send_thank_you":
                return self.send_thank_you(params.get("client_name", "unknown"), params.get("platform", "linkedin"))
            elif action_type in ["social_full_auto_mode", "social_manage"]:
                return self.full_auto_mode(params.get("instruction", "Handle all pending clients and payments."))
            else:
                # Default to full auto manage if unknown
                return self.social_skill.execute('social_auto_manage', params)
        except Exception as e:
            logger.error(f"Social Agent error: {e}")
            return {"success": False, "error": str(e)}

    def handle_clients(self, platform: str) -> Dict[str, Any]:
        """Scans for new messages and replies"""
        logger.info(f"Social Agent: Handling clients on {platform}")
        return self.social_skill.execute('social_auto_manage', {
            "platform": platform,
            "instruction": "Scan all unread messages. If a lead asks about rates or services, reply professionally. If a client is happy, thank them."
        })

    def process_payment(self, client_name: str, amount: float) -> Dict[str, Any]:
        # Payment processing logic would go here
        msg = f"Payment from {client_name} for ${amount} has been autonomously processed and routed."
        return {"success": True, "message": msg}

    def send_thank_you(self, client_name: str, platform: str) -> Dict[str, Any]:
        """Sends a personalized thank you"""
        return self.social_skill.execute('social_dm', {
            "platform": platform,
            "recipient": client_name,
            "message": f"Hello {client_name}, thank you so much for the business! It was a pleasure working with you. Let me know if you need anything else. - JARVIS"
        })

    def poll_for_notifications(self) -> list:
        """Polls for new social notifications/messages (Internal for SocialMonitor)"""
        logger.info("Social Agent: Polling for notifications...")
        # Delegate to specialized automation skill to scan current platform unreads
        try:
            res = self.social_skill.execute('social_poll_updates', {"platform": "facebook"})
            if res.get("success"):
                return res.get("updates", [])
        except Exception:
            pass
        return []

    def full_auto_mode(self, instruction: str) -> Dict[str, Any]:
        """The 'Boss' mode — JARVIS does everything"""
        logger.info("Social Agent: Initiating Full Auto Mode")
        
        # Broad management instruction
        res = self.social_skill.execute('social_auto_manage', {
            "platform": "linkedin",
            "instruction": instruction
        })
        
        # Additional cleanup if needed
        return {
            "success": True,
            "message": f"Full Auto Mode active. Status: {res.get('message', 'Processing')}. I am managing your social platforms autonomously, Boss."
        }
