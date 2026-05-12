"""
macOS Notification Skill
Handles sending notifications and interacting with the Notification Center.
"""

import subprocess
import time
from typing import Dict, Any, List
from utils.logger import get_logger

logger = get_logger(__name__)

class NotificationHandler:
    """Handle macOS notifications and interactions"""

    def __init__(self):
        self.last_notification_count = 0
        self._check_permissions()

    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute notification action"""
        if action_type == "notification_send":
            return self.send_notification(
                params.get("title", "JARVIS"),
                params.get("message", ""),
                params.get("subtitle", "")
            )
        elif action_type == "notification_list":
            return self.list_notifications()
        elif action_type == "notification_reply":
            return self.reply_to_last(params.get("text", ""))
        else:
            return {"success": False, "error": f"Unknown notification action: {action_type}"}

    def _check_permissions(self):
        """Check if we have accessibility permissions for advanced features"""
        # We try to access Notification center via System Events
        script = 'tell application "System Events" to get name of every process'
        try:
            subprocess.run(['osascript', '-e', script], capture_output=True, check=True)
            self.has_accessibility = True
        except:
            self.has_accessibility = False
            logger.warning("Accessibility permissions may be missing for Notification interaction.")

    def send_notification(self, title: str, message: str, subtitle: str = "") -> Dict[str, Any]:
        """Send a standard macOS notification"""
        try:
            script = f'display notification "{message}" with title "{title}"'
            if subtitle:
                script += f' subtitle "{subtitle}"'
            
            subprocess.run(['osascript', '-e', script], check=True)
            return {"success": True, "message": "Notification sent"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def list_notifications(self) -> Dict[str, Any]:
        """Attempt to read active notifications from the Notification Center"""
        # This is strictly dependent on macOS NotificationCenter UI structure
        script = '''
        tell application "System Events"
            tell process "NotificationCenter"
                try
                    set all_windows to windows
                    set result_list to {}
                    repeat with w in all_windows
                        set end of result_list to name of w
                        -- Try to get content
                        try
                            set end of result_list to value of static text of scroll area 1 of w
                        end try
                    end repeat
                    return result_list
                on error
                    return "No notifications or access denied"
                end try
            end tell
        end tell
        '''
        try:
            result = subprocess.run(['osascript', '-e', script], capture_output=True, text=True)
            notifications = result.stdout.strip()
            return {"success": True, "notifications": notifications}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def check_new_notifications(self) -> List[str]:
        """Background-friendly check for new notifications (summary only)"""
        # We can also check via 'lsappinfo' or similar but NotificationCenter is standard.
        res = self.list_notifications()
        if res.get("success"):
            # This is a placeholder for actual comparison logic
            return []
        return []

    def reply_to_last(self, text: str) -> Dict[str, Any]:
        """Try to find the last notification with a 'Reply' field and type into it"""
        # This requires finding the 'Reply' button and clicking it first
        script = f'''
        tell application "System Events"
            tell process "NotificationCenter"
                -- Search for windows with a reply button
                repeat with w in windows
                    try
                        set reply_btn to button "Reply" of w
                        click reply_btn
                        delay 0.5
                        keystroke "{text}"
                        key code 36 -- Enter
                        return "Replied"
                    end try
                end repeat
            end tell
        end tell
        '''
        try:
            result = subprocess.run(['osascript', '-e', script], capture_output=True, text=True)
            if "Replied" in result.stdout:
                return {"success": True, "message": "Successfully replied to notification"}
            return {"success": False, "error": "Could not find an active notification with a Reply button"}
        except Exception as e:
            return {"success": False, "error": str(e)}
