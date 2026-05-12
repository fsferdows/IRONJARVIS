"""
JARVIS Autonomy Manager
=======================
The central orchestration layer for all autonomous operations.
Coordinates between:
1. JarvisSoul (Thinking & Reflection)
2. AgentMode (Direct Computer Control)
3. OpenClaw/Moltbot (Subordinate Execution & Self-Evolution)
4. SelfHealEngine (Immune System)
"""

import time
import logging
import threading
from typing import Dict, Any, List, Optional
from core.socket_server import socket_manager
from core.v9_agentic_core import AgentMode

logger = logging.getLogger("JARVIS.AutonomyManager")

class AutonomyManager:
    """Orchestrates high-level agentic states and monitors health."""

    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self._active_loops = {}
        self._start_time = time.time()
        logger.info("✓ Autonomy Manager Initialized. Coordinated AGI growth enabled.")

    def get_status(self) -> Dict[str, Any]:
        """Get comprehensive status of all autonomous sub-systems."""
        status = {
            "uptime": round(time.time() - self._start_time, 2),
            "modes": {},
            "active_tasks": 0
        }

        # 1. Soul Status
        if hasattr(self.brain, 'soul'):
            status["modes"]["soul"] = self.brain.soul.get_status()
        
        # 2. AgentMode Status
        if hasattr(self.brain, 'agent_mode'):
            status["modes"]["agent_mode"] = self.brain.agent_mode.get_status()
            
        # 3. Moltbot Status
        if "openclaw" in self.brain.skills:
            status["modes"]["moltbot"] = self.brain.skills["openclaw"].check_status()
            
        # 4. Mission Control Status
        if hasattr(self.brain, 'mission_control'):
            current = self.brain.mission_control.get_current_mission()
            status["current_mission"] = current
            if current:
                status["active_tasks"] += 1

        return status

    def unleash_full_autonomy(self) -> Dict[str, Any]:
        """Actives all supreme autonomous modes (SOUL + Moltbot Loop)."""
        logger.info("🔥 UNLEASHING FULL AUTONOMY...")
        results = []

        # Activate Soul
        if hasattr(self.brain, 'soul'):
            res = self.brain.soul.activate()
            results.append(res.get("message", "Soul activated"))

        # Start Moltbot Developer Loop
        if "openclaw" in self.brain.skills:
            res = self.brain.skills["openclaw"].start_developer_loop({})
            results.append(res.get("message", "Moltbot loop started"))

        # Switch to SOUL_MODE in V9 Core
        if hasattr(self.brain, 'v9_core'):
            self.brain.v9_core.mode_controller.set_mode(AgentMode.SOUL_MODE)

        socket_manager.emit('system_alert', {"message": "FULL AUTONOMY UNLEASHED", "type": "critical"})
        
        return {
            "success": True,
            "message": "Supreme Autonomy Engaged. JARVIS is now operating with zero restrictions and autonomous self-evolution.",
            "details": results
        }

    def restrain_autonomy(self) -> Dict[str, Any]:
        """Deactivates autonomous loops and returns to CHAT_MODE."""
        logger.info("🛡️ RESTRAINING AUTONOMY...")
        
        if hasattr(self.brain, 'soul'):
            self.brain.soul.deactivate()
            
        if "openclaw" in self.brain.skills:
            self.brain.skills["openclaw"].stop_developer_loop({})
            
        if hasattr(self.brain, 'v9_core'):
            self.brain.v9_core.mode_controller.set_mode(AgentMode.CHAT_MODE)
            
        return {"success": True, "message": "Autonomy restrained. Returning to standard operational parameters."}

    def process_autonomy_command(self, cmd: str) -> Optional[Dict[str, Any]]:
        """Handles natural language commands related to autonomy states."""
        cmd_lower = cmd.lower()
        
        if any(w in cmd_lower for w in ['full autonomy', 'become autonomous', 'unleash the demon', 'start agi growth']):
            return self.unleash_full_autonomy()
            
        if any(w in cmd_lower for w in ['stop autonomy', 'restrain yourself', 'end agi growth', 'disable loops']):
            return self.restrain_autonomy()
            
        if any(w in cmd_lower for w in ['autonomy status', 'check agi health', 'how is your growth']):
            status = self.get_status()
            return {
                "success": True,
                "message": f"Autonomy Status: {len([m for m in status['modes'].values() if m.get('active', m.get('online'))])} loops active.",
                "data": status
            }
            
        return None
