import threading
import time
import logging
import os
from typing import Dict, Any, Optional
from core.agent_mode import AgentMode

logger = logging.getLogger("JARVIS.VisionMonitor")

class LiveScreenMonitor:
    """
    Background Monitor — JARVIS's proactive 'Eyes'.
    Detects visual errors, crashes, and frozen apps purely by seeing the screen.
    """
    
    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self.running = False
        self.thread = None
        self.interval = 30  # Proactive check every 30 seconds
        self.last_incident_report = ""
        self.vision = None
        
    def _initialize_vision(self):
        """Lazy load vision skill to avoid initialization circularity."""
        if self.vision:
            return True
        try:
            if self.brain and hasattr(self.brain, 'skills'):
                self.vision = self.brain.skills.get('vision')
            if not self.vision:
                from skills.vision import VisionSkill
                self.vision = VisionSkill()
            return True
        except Exception as e:
            logger.error(f"VisionMonitor: Failed to initialize VisionSkill: {e}")
            return False

    def start(self):
        """Start the background monitoring loop."""
        if self.running:
            return
        self.running = True
        self.thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.thread.start()
        logger.info("👁️ Vision Monitor: Background watch ACTIVE.")

    def stop(self):
        """Stop the monitoring loop."""
        self.running = False
        if self.thread:
            self.thread.join(timeout=2)
        logger.info("👁️ Vision Monitor: Background watch DEACTIVATED.")

    def _monitor_loop(self):
        """Continuous background analysis loop."""
        while self.running:
            try:
                if not self._initialize_vision():
                    time.sleep(60)
                    continue
                
                # 1. Capture and Analyze Screen
                logger.debug("Vision Monitor: Performing proactive screen check...")
                analysis = self.vision.analyze_screen()
                
                if analysis.get("success"):
                    description = analysis.get("description", "").lower()
                    
                    # 2. Heuristic Error Detection
                    incident = self._detect_visual_incident(description)
                    if incident:
                        logger.warning(f"👁️ Vision Monitor: Visual incident detected: {incident}")
                        self._handle_incident(incident)
                
                # 3. Wait for the next interval
                time.sleep(self.interval)
            except Exception as e:
                logger.error(f"Vision Monitor Loop Error: {e}")
                time.sleep(60) # Shorter backoff on crash

    def _detect_visual_incident(self, description: str) -> Optional[str]:
        """Detect errors/crashes in the vision description."""
        error_keywords = [
            "error message", "quit unexpectedly", "application not responding",
            "system error", "permission denied", "security warning",
            "critical warning", "dialog box showing an error"
        ]
        
        for kw in error_keywords:
            if kw in description:
                # Return the relevant snippet
                return f"Detected '{kw}' on screen."
        return None

    def _handle_incident(self, incident: str):
        """Report incident to Brain and trigger autonomous repair."""
        if not self.brain:
            return

        # 1. Update persistent memory
        try:
            self.brain.execute_action("remember_fact", {
                "key": "last_visual_incident",
                "value": f"{time.ctime()}: {incident}"
            })
        except: pass

        # 2. Trigger Self-Healing if safe
        # Only trigger if we aren't already in deep execution mode
        if hasattr(self.brain, 'v9_core'):
            if self.brain.v9_core.mode_controller.current_mode == "CHAT_MODE":
                logger.info("Vision Monitor: Proactively triggering self-heal for visual bug.")
                # Trigger a healing mission
                msg = f"Visual anomaly detected by live monitor: {incident}. Please investigate and resolve it automatically."
                
                # Dispatch as a task if in agent mode enabled
                try:
                    # Request the AGI to fix it autonomously
                    self.brain.process_command(f"Agentic Mode: Fix the visual issue on my screen: {incident}")
                except Exception as e:
                    logger.error(f"Failed to dispatch autonomous healing: {e}")

    def get_status(self) -> Dict[str, Any]:
        return {
            "active": self.running,
            "interval": self.interval,
            "last_incident": self.last_incident_report
        }

if __name__ == "__main__":
    monitor = LiveScreenMonitor()
    monitor.start()
    time.sleep(5)
    monitor.stop()
