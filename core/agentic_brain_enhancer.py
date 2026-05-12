"""
JARVIS Agentic Brain Enhancement

This module extends the existing JarvisBrain to use the unified agentic AI system
while maintaining backward compatibility with existing code.

It transforms JARVIS from reactive command-processing to proactive autonomous agent.
"""

import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime
import json
import threading

from utils.logger import get_logger
from core.unified_agentic_ai import UnifiedAgenticAI, get_unified_agentic_ai
from core.agent_pool_manager import AgentCapability

logger = get_logger(__name__)


class AgenticBrainEnhancer:
    """
    Enhances existing JarvisBrain with agentic capabilities
    """

    def __init__(self, jarvis_brain_instance):
        """
        Initialize the enhancer with existing brain instance
        
        Args:
            jarvis_brain_instance: The existing JarvisBrain object
        """
        self.brain = jarvis_brain_instance
        self.unified_ai = get_unified_agentic_ai()
        self.agent_mappings = {}
        self.is_enhanced = False
        self.lock = threading.RLock()

    def enhance_brain(self):
        """Enhance the brain with agentic capabilities"""
        try:
            logger.info("=== ENHANCING JARVIS BRAIN WITH AGENTIC AI ===")
            
            # Step 1: Register all existing skills as agents
            self._register_existing_skills_as_agents()
            
            # Step 2: Override key methods to use agentic system
            self._override_key_methods()
            
            # Step 3: Start async executor
            self.unified_ai.async_executor.start()
            
            # Step 4: Start health monitoring
            self.unified_ai.agent_pool.start_health_monitoring()
            
            self.is_enhanced = True
            logger.info("✅ JARVIS BRAIN SUCCESSFULLY ENHANCED WITH AGENTIC AI")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to enhance brain: {e}", exc_info=True)
            return False

    def _register_existing_skills_as_agents(self):
        """Convert existing JARVIS skills to agentic agents"""
        
        # Get all skill instances from brain
        skill_attributes = [
            attr for attr in dir(self.brain)
            if not attr.startswith('_') and hasattr(getattr(self.brain, attr), 'handle')
        ]
        
        for skill_name in skill_attributes:
            try:
                skill_instance = getattr(self.brain, skill_name)
                
                # Extract capabilities from skill
                capabilities = self._extract_capabilities_from_skill(skill_instance)
                
                if capabilities:
                    # Register with unified AI
                    agent_id = self.unified_ai.agent_pool.register_agent(
                        agent_instance=skill_instance,
                        agent_name=skill_name,
                        agent_type=skill_name.replace('_', '').title(),
                        capabilities=capabilities,
                        metadata={'source': 'jarvis_skill', 'skill_name': skill_name}
                    )
                    
                    self.agent_mappings[skill_name] = agent_id
                    logger.info(f"Registered skill as agent: {skill_name} -> {agent_id}")
                    
            except Exception as e:
                logger.warning(f"Could not register skill {skill_name}: {e}")

    def _extract_capabilities_from_skill(self, skill_instance: Any) -> Dict[str, AgentCapability]:
        """Extract capabilities from a skill instance"""
        capabilities = {}
        
        # Get all public methods
        methods = [m for m in dir(skill_instance) if not m.startswith('_') and callable(getattr(skill_instance, m))]
        
        # Map common methods to capabilities
        capability_methods = {
            'handle': 'main_operation',
            'execute': 'execute_task',
            'process': 'process_data',
            'run': 'run_task',
            'check': 'status_check'
        }
        
        for method, cap_name in capability_methods.items():
            if method in methods:
                capabilities[cap_name] = AgentCapability(
                    name=cap_name,
                    description=f"{skill_instance.__class__.__name__} {cap_name}",
                    timeout=30.0,
                    async_support=True
                )
        
        return capabilities

    def _override_key_methods(self):
        """Override key brain methods to use agentic system"""
        
        # Store original methods
        original_handle_command = self.brain.handle_command
        original_process_message = self.brain.process_message if hasattr(self.brain, 'process_message') else None
        
        async def agentic_handle_command(command: str, context: Dict[str, Any] = None):
            """Enhanced command handler using agentic AI"""
            logger.info(f"🤖 AGENTIC PROCESSING: {command}")
            
            try:
                # Use unified AI to process
                result = await self.unified_ai.process_user_input(
                    user_input=command,
                    user_context=context or {}
                )
                
                # If agentic processing succeeds, return its result
                if result.get('success'):
                    return {
                        'agentic': True,
                        'execution_id': result.get('execution_id'),
                        'status': 'processing',
                        'message': f"Agentic AI processing {result.get('goals_count', 0)} goals"
                    }
                else:
                    # Fall back to original brain
                    return await asyncio.to_thread(original_handle_command, command, context)
                    
            except Exception as e:
                logger.error(f"Agentic processing failed: {e}")
                # Fall back to original
                return await asyncio.to_thread(original_handle_command, command, context)
        
        # Monkey patch the method
        self.brain.handle_command_agentic = agentic_handle_command

    def activate_autonomous_mode(self):
        """Activate autonomous operation mode"""
        logger.info("🚀 ACTIVATING AUTONOMOUS MODE")
        
        # Start autonomous operation in background
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        task = loop.create_task(
            self.unified_ai.autonomous_operation_loop()
        )
        
        thread = threading.Thread(
            target=lambda: loop.run_until_complete(task),
            daemon=True
        )
        thread.start()
        
        logger.info("✅ AUTONOMOUS MODE ACTIVATED")

    def deactivate_autonomous_mode(self):
        """Deactivate autonomous operation"""
        logger.info("⛔ DEACTIVATING AUTONOMOUS MODE")
        self.unified_ai.stop_autonomous_operation()

    def get_agentic_status(self) -> Dict[str, Any]:
        """Get comprehensive agentic status"""
        return self.unified_ai.get_unified_status()

    def get_agentic_insights(self) -> Dict[str, Any]:
        """Get learning insights from agentic system"""
        return self.unified_ai.get_learning_insights()


class AgenticBrainWrapper:
    """
    Wraps the enhanced JARVIS brain to provide agentic interface
    """

    def __init__(self, jarvis_brain_instance):
        self.brain = jarvis_brain_instance
        self.enhancer = AgenticBrainEnhancer(jarvis_brain_instance)
        self.event_loop = None
        self._init_event_loop()

    def _init_event_loop(self):
        """Initialize async event loop"""
        try:
            self.event_loop = asyncio.get_event_loop()
        except RuntimeError:
            self.event_loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self.event_loop)

    def enable_agentic_ai(self) -> bool:
        """Enable agentic AI capabilities"""
        return self.enhancer.enhance_brain()

    async def handle_command_agentic(self, command: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Handle command using agentic AI"""
        return await self.enhancer.unified_ai.process_user_input(
            user_input=command,
            user_context=context or {}
        )

    def start_autonomous_operation(self):
        """Start autonomous operation"""
        self.enhancer.activate_autonomous_mode()

    def stop_autonomous_operation(self):
        """Stop autonomous operation"""
        self.enhancer.deactivate_autonomous_mode()

    def get_status(self) -> Dict[str, Any]:
        """Get agentic system status"""
        return {
            'enhanced': self.enhancer.is_enhanced,
            'agentic_status': self.enhancer.get_agentic_status() if self.enhancer.is_enhanced else None,
            'insights': self.enhancer.get_agentic_insights() if self.enhancer.is_enhanced else None
        }


def create_agentic_brain(jarvis_brain_instance) -> AgenticBrainWrapper:
    """
    Factory function to create an agentic-enhanced brain
    
    Args:
        jarvis_brain_instance: Existing JarvisBrain instance
        
    Returns:
        Wrapped brain with agentic capabilities
    """
    wrapper = AgenticBrainWrapper(jarvis_brain_instance)
    wrapper.enable_agentic_ai()
    return wrapper


def integrate_agentic_with_existing_brain():
    """
    Simple integration function for existing JARVIS deployments
    """
    logger.info("Integrating agentic AI with existing JARVIS brain...")
    
    try:
        # This will be called from jarvis.py after brain initialization
        logger.info("✅ Agentic AI integration ready")
        return True
    except Exception as e:
        logger.error(f"Agentic integration failed: {e}")
        return False
