"""
Vision Mode Integration with JARVIS Brain
═════════════════════════════════════════════════════════════════════════════

Integrates the continuous vision system with JARVIS's main brain.
Handles vision commands and incorporates visual context into AI responses.
"""

import json
import re
from typing import Dict, Any, Optional
from core.vision_memory_system import ContinuousVisionMode, VisionMode
from utils.logger import get_logger

logger = get_logger("JARVIS.VisionIntegration")


class VisionIntegrationController:
    """
    Manages vision mode integration with JARVIS brain.
    Handles commands, context integration, and task execution.
    """
    
    def __init__(self, brain_ref):
        """
        Initialize vision integration
        
        Args:
            brain_ref: Reference to JARVIS brain
        """
        self.brain = brain_ref
        self.vision_mode = ContinuousVisionMode(brain_ref=brain_ref)
        
        # Vision activation keywords
        self.activate_keywords = [
            "go vision", "activate vision", "screen vision on",
            "start watching", "enable vision", "vision mode on",
            "activate screen vision", "turn on vision"
        ]
        
        # Vision deactivation keywords
        self.deactivate_keywords = [
            "go blind", "blind mode", "stop watching", "disable vision",
            "vision off", "deactivate vision", "screen vision off",
            "stop vision"
        ]
        
        # Vision query keywords
        self.query_keywords = [
            "vision status", "what do you see", "describe the screen",
            "screen status", "current screen", "vision info"
        ]
        
        logger.info("🎥 Vision Integration Controller initialized")
    
    def is_vision_command(self, user_input: str) -> bool:
        """
        Check if input is a vision command
        
        Args:
            user_input: User input text
        
        Returns:
            True if vision command
        """
        input_lower = user_input.lower()
        
        # Check for vision activation
        for keyword in self.activate_keywords:
            if keyword in input_lower:
                return True
        
        # Check for vision deactivation
        for keyword in self.deactivate_keywords:
            if keyword in input_lower:
                return True
        
        # Check for vision query
        for keyword in self.query_keywords:
            if keyword in input_lower:
                return True
        
        # If vision is active, all commands might be screen tasks
        if self.vision_mode.is_monitoring:
            # But skip some non-task commands
            if any(word in input_lower for word in ["hello", "hi", "how are you", "goodbye"]):
                return False
            return True
        
        return False
    
    def process_vision_command(self, user_input: str) -> str:
        """
        Process a vision command
        
        Args:
            user_input: User input text
        
        Returns:
            Response string
        """
        input_lower = user_input.lower()
        
        # Check for activation
        for keyword in self.activate_keywords:
            if keyword in input_lower:
                return self._handle_activation()
        
        # Check for deactivation
        for keyword in self.deactivate_keywords:
            if keyword in input_lower:
                return self._handle_deactivation()
        
        # Check for query
        for keyword in self.query_keywords:
            if keyword in input_lower:
                return self._handle_query()
        
        # If vision is active, treat as screen task
        if self.vision_mode.is_monitoring:
            return self._handle_screen_task(user_input)
        
        return "Vision system not active"
    
    def _handle_activation(self) -> str:
        """Handle vision activation"""
        result = self.vision_mode.activate_vision(mode=VisionMode.CONTINUOUS)
        
        if result.get("success"):
            return (
                f"✅ {result['message']}\n\n"
                "I can now:\n"
                "• See and monitor your screen\n"
                "• Remember what I observe\n"
                "• Execute screen tasks (click, type, navigate)\n"
                "• Maintain context across changes\n\n"
                "Tell me what to do with the screen, or say 'blind mode' to stop watching."
            )
        else:
            return f"⚠️ {result.get('error', 'Failed to activate vision')}"
    
    def _handle_deactivation(self) -> str:
        """Handle vision deactivation"""
        result = self.vision_mode.deactivate_vision()
        
        if result.get("success"):
            return (
                f"✅ {result['message']}\n\n"
                "I'm no longer watching your screen. "
                "I can't perform screen tasks until you activate vision again."
            )
        else:
            return f"⚠️ {result.get('error', 'Vision not active')}"
    
    def _handle_query(self) -> str:
        """Handle vision status query"""
        status = self.vision_mode.get_status()
        
        if not status['is_monitoring']:
            return (
                "Vision mode is currently **INACTIVE**.\n\n"
                "To activate, say: 'Go vision' or 'Activate vision mode'"
            )
        
        # Format status response
        response_parts = [
            "### 👁️ Vision Status\n",
            f"**Mode:** {status['mode'].upper()}",
            f"**Monitoring:** {'Yes' if status['is_monitoring'] else 'No'}",
            f"**Memory Entries:** {status['memory_entries']}",
            f"**Pending Tasks:** {status['pending_tasks']}",
        ]
        
        # Add recent context
        recent_context = status['recent_context']
        if recent_context and "No recent" not in recent_context:
            response_parts.append(f"\n**Recent Observations:**\n{recent_context}")
        
        response_parts.append(
            "\n**What I can do:**\n"
            "• Click buttons and links\n"
            "• Type text in fields\n"
            "• Navigate the interface\n"
            "• Track changes on screen\n"
            "• Remember what I see\n"
        )
        
        return "\n".join(response_parts)
    
    def _handle_screen_task(self, task_description: str) -> str:
        """
        Handle screen task execution
        
        Args:
            task_description: What to do on screen
        
        Returns:
            Task result message
        """
        result = self.vision_mode.queue_task(task_description)
        
        if result.get("success"):
            return (
                f"✅ Task queued: **{task_description}**\n\n"
                f"I'll execute this on the screen. "
                f"You have {result['queue_size']} task(s) in queue."
            )
        else:
            return (
                f"⚠️ {result.get('error', 'Could not queue task')}\n\n"
                "Make sure vision mode is active: 'Go vision'"
            )
    
    def get_visual_context_for_llm(self) -> str:
        """
        Get visual context for LLM processing
        
        Returns:
            Visual context string for prompt
        """
        if not self.vision_mode.is_monitoring:
            return ""
        
        return self.vision_mode.remember_context()
    
    def incorporate_visual_context(self, system_prompt: str) -> str:
        """
        Incorporate visual context into system prompt
        
        Args:
            system_prompt: Base system prompt
        
        Returns:
            System prompt with visual context
        """
        visual_context = self.get_visual_context_for_llm()
        
        if not visual_context:
            return system_prompt
        
        return (
            f"{system_prompt}\n\n"
            f"═══════════════════════════════════════════════════════════\n"
            f"CURRENT VISUAL CONTEXT (Real-time Screen Observation):\n"
            f"═══════════════════════════════════════════════════════════\n"
            f"{visual_context}\n"
            f"═══════════════════════════════════════════════════════════"
        )
    
    def get_brain_integration_config(self) -> Dict[str, Any]:
        """
        Get configuration for brain integration
        
        Returns:
            Integration configuration
        """
        return {
            "vision_enabled": True,
            "vision_instance": self.vision_mode,
            "vision_controller": self,
            "capture_interval_seconds": 2.0,
            "memory_max_entries": 1000,
            "memory_retention_days": 7,
            "active_vision_adds_context": True,
            "vision_context_max_age_seconds": 300,
            "supported_modes": [mode.value for mode in VisionMode],
            "current_mode": self.vision_mode.mode.value,
            "is_monitoring": self.vision_mode.is_monitoring
        }


def integrate_vision_with_brain(brain_instance):
    """
    Integrate vision system with JARVIS brain
    
    Args:
        brain_instance: JARVIS brain instance
    
    Returns:
        Vision integration controller
    """
    vision_controller = VisionIntegrationController(brain_instance)
    brain_instance.vision_controller = vision_controller
    brain_instance.skills['vision_controller'] = vision_controller
    
    logger.info("✅ Vision system integrated with JARVIS brain")
    
    return vision_controller


def handle_vision_in_brain_process(brain_instance, user_input: str) -> Optional[str]:
    """
    Handle vision commands in brain.process()
    
    Args:
        brain_instance: JARVIS brain instance
        user_input: User input
    
    Returns:
        Response if vision command, None otherwise
    """
    if not hasattr(brain_instance, 'vision_controller'):
        return None
    
    vision_controller = brain_instance.vision_controller
    
    if vision_controller.is_vision_command(user_input):
        return vision_controller.process_vision_command(user_input)
    
    return None


def get_vision_aware_system_prompt(brain_instance, base_prompt: str) -> str:
    """
    Get system prompt with vision context
    
    Args:
        brain_instance: JARVIS brain instance
        base_prompt: Base system prompt
    
    Returns:
        System prompt with vision context
    """
    if not hasattr(brain_instance, 'vision_controller'):
        return base_prompt
    
    vision_controller = brain_instance.vision_controller
    return vision_controller.incorporate_visual_context(base_prompt)


# ═══════════════════════════════════════════════════════════════════════════
# USAGE IN BRAIN.PY
# ═══════════════════════════════════════════════════════════════════════════
"""
In core/brain.py __init__:

    # Initialize vision system integration
    from core.vision_integration import integrate_vision_with_brain
    self.vision_controller = integrate_vision_with_brain(self)

In core/brain.py process method (early, before other processing):

    # Handle vision commands
    from core.vision_integration import handle_vision_in_brain_process
    vision_response = handle_vision_in_brain_process(self, user_input)
    if vision_response is not None:
        return vision_response

In core/brain.py when building system prompt:

    # Add visual context if vision is active
    from core.vision_integration import get_vision_aware_system_prompt
    system_prompt = get_vision_aware_system_prompt(self, base_system_prompt)
"""
