"""
JARVIS Brain Integration for Autonomous Task Execution
═════════════════════════════════════════════════════════════════════════════

Integrates autonomous task execution with JARVIS brain.
Handles commands like:
- "Post hello on Facebook"
- "Click the button"
- "Execute this JavaScript"
- "Run this AppleScript"
- "Enable demon mode"
- "Analyze the screen"
"""

import re
import json
from typing import Dict, Any, Optional
from datetime import datetime

from core.autonomous_task_execution import (
    AutonomousTaskExecutor,
    TaskType,
    PermissionLevel,
    TaskStatus
)
from utils.logger import get_logger

logger = get_logger("JARVIS.AutonomousIntegration")


class AutonomousBrainIntegration:
    """
    Integrates autonomous task execution with JARVIS brain.
    Routes commands to appropriate executors.
    Manages permissions and demon mode.
    """
    
    def __init__(self, brain_ref, vision_system=None):
        self.brain = brain_ref
        self.vision_system = vision_system
        self.executor = AutonomousTaskExecutor(brain_ref, vision_system)
        
        # Command patterns
        self.patterns = {
            "javascript": r"(?:execute|run|js)\s+(?:javascript|js)\s*:?\s*(.+)",
            "applescript": r"(?:execute|run)\s+applescript\s*:?\s*(.+)",
            "facebook_post": r"post\s+(?:on\s+)?facebook\s*:?\s*(.+)",
            "twitter_post": r"(?:tweet|post\s+(?:on\s+)?twitter)\s*:?\s*(.+)",
            "instagram_post": r"post\s+(?:on\s+)?instagram\s*:?\s*(.+)",
            "linkedin_post": r"post\s+(?:on\s+)?linkedin\s*:?\s*(.+)",
            "click": r"click\s+(?:on\s+)?(?:the\s+)?(.+)",
            "type": r"type\s+(?:the\s+)?(?:word|text|message)?\s*:?\s*(.+)",
            "scroll": r"scroll\s+(up|down|left|right)",
            "interface": r"(?:analyze|describe|show|what is|get)\s+(?:the\s+)?interface",
            "demon_mode": r"(?:enable|activate|turn on)\s+demon\s+mode",
            "disable_demon": r"(?:disable|deactivate|turn off)\s+demon\s+mode",
            "permission": r"(?:grant|give|allow)\s+(?:permission|access)\s+(?:for|to)\s+(.+)"
        }
        
        logger.info("✅ Autonomous Brain Integration initialized")
    
    def is_autonomous_command(self, user_input: str) -> bool:
        """Check if input is an autonomous task command"""
        input_lower = user_input.lower()
        
        for pattern in self.patterns.values():
            if re.search(pattern, input_lower):
                return True
        
        return False
    
    async def process_autonomous_command(self, user_input: str) -> str:
        """
        Process autonomous task command
        
        Args:
            user_input: User command
        
        Returns:
            Response message
        """
        input_lower = user_input.lower()
        
        # Check for demon mode commands first
        if re.search(self.patterns["demon_mode"], input_lower):
            return await self._handle_demon_mode_activation()
        
        if re.search(self.patterns["disable_demon"], input_lower):
            return await self._handle_demon_mode_deactivation()
        
        # Check for permission commands
        perm_match = re.search(self.patterns["permission"], input_lower)
        if perm_match:
            task_type_str = perm_match.group(1)
            return await self._handle_permission_grant(task_type_str)
        
        # Check for specific task types
        
        # JavaScript execution
        js_match = re.search(self.patterns["javascript"], input_lower)
        if js_match:
            code = js_match.group(1)
            return await self._execute_javascript(code)
        
        # AppleScript execution
        apple_match = re.search(self.patterns["applescript"], input_lower)
        if apple_match:
            script = apple_match.group(1)
            return await self._execute_applescript(script)
        
        # Social media posts
        fb_match = re.search(self.patterns["facebook_post"], input_lower)
        if fb_match:
            message = fb_match.group(1)
            return await self._post_social_media("facebook", message)
        
        twitter_match = re.search(self.patterns["twitter_post"], input_lower)
        if twitter_match:
            message = twitter_match.group(1)
            return await self._post_social_media("twitter", message)
        
        instagram_match = re.search(self.patterns["instagram_post"], input_lower)
        if instagram_match:
            message = instagram_match.group(1)
            return await self._post_social_media("instagram", message)
        
        linkedin_match = re.search(self.patterns["linkedin_post"], input_lower)
        if linkedin_match:
            message = linkedin_match.group(1)
            return await self._post_social_media("linkedin", message)
        
        # Screen interactions
        click_match = re.search(self.patterns["click"], input_lower)
        if click_match:
            target = click_match.group(1)
            return await self._execute_screen_click(target)
        
        type_match = re.search(self.patterns["type"], input_lower)
        if type_match:
            text = type_match.group(1)
            return await self._execute_screen_type(text)
        
        scroll_match = re.search(self.patterns["scroll"], input_lower)
        if scroll_match:
            direction = scroll_match.group(1)
            return await self._execute_screen_scroll(direction)
        
        # Interface analysis
        if re.search(self.patterns["interface"], input_lower):
            return await self._analyze_interface(user_input)
        
        return "Command not recognized"
    
    async def _execute_javascript(self, code: str) -> str:
        """Execute JavaScript"""
        logger.info(f"Executing JavaScript: {code[:50]}...")
        
        result = await self.executor.execute_task(
            TaskType.JAVASCRIPT,
            code
        )
        
        if result.status == TaskStatus.SUCCESS:
            return (
                f"✅ **JavaScript executed successfully**\n"
                f"Result: {result.output}"
            )
        else:
            return (
                f"❌ **JavaScript execution failed**\n"
                f"Error: {result.error}"
            )
    
    async def _execute_applescript(self, script: str) -> str:
        """Execute AppleScript"""
        logger.info(f"Executing AppleScript: {script[:50]}...")
        
        result = await self.executor.execute_task(
            TaskType.APPLESCRIPT,
            script
        )
        
        if result.status == TaskStatus.SUCCESS:
            return (
                f"✅ **AppleScript executed successfully**\n"
                f"Result: {result.output}"
            )
        else:
            return (
                f"❌ **AppleScript execution failed**\n"
                f"Error: {result.error}"
            )
    
    async def _post_social_media(self, platform: str, message: str) -> str:
        """Post to social media"""
        logger.info(f"Posting to {platform}: {message[:50]}...")
        
        # Check if demon mode or permission granted
        can_execute, reason = self.executor.permission_manager.check_permission(
            TaskType.SOCIAL_POST
        )
        
        if not can_execute:
            return (
                f"⚠️ **Permission required to post on {platform}**\n"
                f"Reason: {reason}\n\n"
                f"Say 'Enable demon mode' to allow autonomous social media posting"
            )
        
        result = await self.executor.execute_task(
            TaskType.SOCIAL_POST,
            message,
            context={"platform": platform}
        )
        
        if result.status == TaskStatus.SUCCESS:
            return (
                f"✅ **Posted to {platform.upper()} successfully**\n"
                f"Message: {message}\n"
                f"Platform: {platform}"
            )
        else:
            return (
                f"❌ **Failed to post to {platform}**\n"
                f"Error: {result.error}"
            )
    
    async def _execute_screen_click(self, target: str) -> str:
        """Click on screen"""
        logger.info(f"Clicking: {target}")
        
        if not self.vision_system or not self.vision_system.is_monitoring:
            return (
                f"❌ **Vision system not active**\n"
                f"Please activate vision mode first: 'Go vision'"
            )
        
        result = await self.executor.execute_task(
            TaskType.SCREEN_CLICK,
            target,
            context={"target": target}
        )
        
        if result.status == TaskStatus.SUCCESS:
            return f"✅ **Clicked: {target}**"
        else:
            return (
                f"❌ **Failed to click**\n"
                f"Error: {result.error}"
            )
    
    async def _execute_screen_type(self, text: str) -> str:
        """Type text on screen"""
        logger.info(f"Typing: {text[:50]}...")
        
        if not self.vision_system or not self.vision_system.is_monitoring:
            return (
                f"❌ **Vision system not active**\n"
                f"Please activate vision mode first: 'Go vision'"
            )
        
        result = await self.executor.execute_task(
            TaskType.SCREEN_TYPE,
            text
        )
        
        if result.status == TaskStatus.SUCCESS:
            return f"✅ **Typed: {text}**"
        else:
            return (
                f"❌ **Failed to type**\n"
                f"Error: {result.error}"
            )
    
    async def _execute_screen_scroll(self, direction: str) -> str:
        """Scroll screen"""
        logger.info(f"Scrolling: {direction}")
        
        if not self.vision_system or not self.vision_system.is_monitoring:
            return (
                f"❌ **Vision system not active**\n"
                f"Please activate vision mode first: 'Go vision'"
            )
        
        result = await self.executor.execute_task(
            TaskType.SCREEN_SCROLL,
            direction,
            context={"direction": direction}
        )
        
        if result.status == TaskStatus.SUCCESS:
            return f"✅ **Scrolled {direction}**"
        else:
            return (
                f"❌ **Failed to scroll**\n"
                f"Error: {result.error}"
            )
    
    async def _analyze_interface(self, user_input: str) -> str:
        """Analyze interface"""
        logger.info("Analyzing interface...")
        
        if not self.vision_system or not self.vision_system.is_monitoring:
            return (
                f"❌ **Vision system not active**\n"
                f"Please activate vision mode first: 'Go vision'"
            )
        
        # Check if user wants detailed analysis
        is_detailed = any(word in user_input.lower() for word in ["detailed", "expanded", "full", "complete"])
        detail_level = "detailed" if is_detailed else "summary"
        
        result = await self.executor.execute_task(
            TaskType.INTERFACE_ANALYZE,
            "analyze",
            context={"detail_level": detail_level}
        )
        
        if result.status == TaskStatus.SUCCESS:
            interface_info = result.interface_details or result.result
            
            if isinstance(interface_info, dict):
                if detail_level == "detailed":
                    return (
                        f"📊 **Interface Analysis (Detailed)**\n\n"
                        f"Mode: {interface_info.get('mode', 'Unknown')}\n"
                        f"Monitoring: {'✅ Active' if interface_info.get('is_monitoring') else '❌ Inactive'}\n"
                        f"Memory Entries: {interface_info.get('memory_entries', 0)}\n\n"
                        f"**Detailed Context:**\n"
                        f"{interface_info.get('detailed_context', 'No context available')}"
                    )
                else:
                    return (
                        f"📊 **Current Interface**\n\n"
                        f"{interface_info.get('recent_observations', 'No observations yet')}\n\n"
                        f"Pending Tasks: {interface_info.get('pending_tasks', 0)}\n"
                        f"Memory Entries: {interface_info.get('memory_entries', 0)}"
                    )
            
            return str(interface_info)
        else:
            return (
                f"❌ **Interface analysis failed**\n"
                f"Error: {result.error}"
            )
    
    async def _handle_demon_mode_activation(self) -> str:
        """Activate demon mode (full autonomy)"""
        result = self.executor.permission_manager.activate_demon_mode()
        self.executor.demon_mode_active = True
        
        return (
            f"🔴 **DEMON MODE ACTIVATED** 🔴\n\n"
            f"✅ Full autonomous execution enabled\n"
            f"✅ All task types approved\n"
            f"✅ No permission requests needed\n"
            f"✅ All operations logged for audit\n\n"
            f"JARVIS will now execute all commands autonomously:"
            f"- JavaScript & AppleScript execution\n"
            f"- Screen interactions (click, type, scroll)\n"
            f"- Social media posting\n"
            f"- System commands\n"
            f"- Any task you request\n\n"
            f"Say 'Disable demon mode' to return to normal operation"
        )
    
    async def _handle_demon_mode_deactivation(self) -> str:
        """Deactivate demon mode"""
        result = self.executor.permission_manager.deactivate_demon_mode()
        self.executor.demon_mode_active = False
        
        return (
            f"🟢 **DEMON MODE DEACTIVATED** 🟢\n\n"
            f"✅ Returned to normal operation\n"
            f"✅ Permission requests enabled\n"
            f"✅ User approval required for tasks\n\n"
            f"Back to standard security mode"
        )
    
    async def _handle_permission_grant(self, task_type_str: str) -> str:
        """Grant permission for task type"""
        task_type_str = task_type_str.lower().strip()
        
        # Map string to TaskType
        task_mapping = {
            "javascript": TaskType.JAVASCRIPT,
            "applescript": TaskType.APPLESCRIPT,
            "screen": TaskType.SCREEN_CLICK,
            "social": TaskType.SOCIAL_POST,
            "facebook": TaskType.SOCIAL_POST,
            "twitter": TaskType.SOCIAL_POST,
            "all": "all"
        }
        
        for key, task_type in task_mapping.items():
            if key in task_type_str:
                if task_type == "all":
                    result = self.executor.permission_manager.activate_demon_mode()
                    return f"✅ **Permission granted for all tasks**"
                else:
                    result = self.executor.permission_manager.grant_permission(
                        task_type,
                        PermissionLevel.PERSISTENT
                    )
                    return f"✅ **Permission granted for {task_type.value}**"
        
        return f"❌ **Unknown task type**: {task_type_str}"


def integrate_autonomous_execution(brain_instance, vision_system=None):
    """
    Integrate autonomous task execution with JARVIS brain
    
    Args:
        brain_instance: JARVIS brain instance
        vision_system: Vision system instance (optional)
    
    Returns:
        Integration controller
    """
    integration = AutonomousBrainIntegration(brain_instance, vision_system)
    brain_instance.autonomous_executor = integration.executor
    brain_instance.autonomous_integration = integration
    
    logger.info("✅ Autonomous task execution integrated with JARVIS brain")
    
    return integration


async def handle_autonomous_command(brain_instance, user_input: str) -> Optional[str]:
    """
    Handle autonomous command in brain.process()
    
    Args:
        brain_instance: JARVIS brain instance
        user_input: User input
    
    Returns:
        Response if autonomous command, None otherwise
    """
    if not hasattr(brain_instance, 'autonomous_integration'):
        return None
    
    integration = brain_instance.autonomous_integration
    
    if integration.is_autonomous_command(user_input):
        return await integration.process_autonomous_command(user_input)
    
    return None
