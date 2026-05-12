import time
import threading
import logging
from typing import Dict, Any, List
from utils.logger import get_logger

logger = get_logger("JARVIS.SocialMonitor")

class SocialMonitor:
    """Background listener for social media events"""

    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self.running = False
        self.thread = None
        self.interval = 300  # Check every 5 minutes by default
        self.seen_notifications = set()

    def start(self):
        """Start the background monitoring loop"""
        if self.running:
            return
        self.running = True
        self.thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.thread.start()
        logger.info("Social Monitor background loop started.")

    def stop(self):
        """Stop the background monitoring loop"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        logger.info("Social Monitor stopped.")

    def _monitor_loop(self):
        """Infinite loop to check for social updates"""
        while self.running:
            try:
                if self.brain and hasattr(self.brain, 'skills') and 'social' in self.brain.skills:
                    social_skill = self.brain.skills['social']
                    logger.info("Polling social platforms for updates...")
                    
                    updates = social_skill.poll_for_notifications()
                    
                    for update in updates:
                        # Simple de-duplication
                        update_id = f"{update['platform']}:{update['content'][:50]}"
                        if update_id not in self.seen_notifications:
                            self.seen_notifications.add(update_id)
                            self._trigger_notification(update)
                            
            except Exception as e:
                logger.error(f"Error in Social Monitor loop: {e}")
            
            # Sleep until next check
            time.sleep(self.interval)

    def _trigger_notification(self, update: Dict[str, Any]):
        """Alert the user about a new social update"""
        platform = update.get("platform", "Social").title()
        content = update.get("content", "New update detected")
        
        logger.info(f"🔔 Social Update [{platform}]: {content[:100]}...")
        
        if self.brain and hasattr(self.brain, 'skills') and 'notifications' in self.brain.skills:
            notif_skill = self.brain.skills['notifications']
            notif_skill.send_notification(
                title=f"Social Alert: {platform}",
                message=content[:150],
                subtitle="New message or notification"
            )
        
        # Also broadcast to UI
        from core.socket_server import socket_manager
        socket_manager.emit('system_alert', {
            "message": f"Social Update ({platform}): {content[:100]}...",
            "type": "info"
        })
    
    def execute(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute social monitor action"""
        try:
            if action == "start":
                self.start()
                return {"success": True, "message": "Social monitor started"}
            elif action == "stop":
                self.stop()
                return {"success": True, "message": "Social monitor stopped"}
            elif action == "set_interval":
                self.interval = params.get("interval", 300)
                return {"success": True, "message": f"Monitor interval set to {self.interval}s"}
            else:
                return {"success": False, "error": f"Unknown action: {action}"}
        except Exception as e:
            logger.error(f"Social monitor error: {e}")
            return {"success": False, "error": str(e)}
