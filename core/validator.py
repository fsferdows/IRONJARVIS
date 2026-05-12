"""
JARVIS System Validator & Performance Monitor (Step 7 & 9)
=========================================================
Ensures all core modules are operational, verifies component connectivity,
and monitors real-time performance metrics (Latency, Error Rate, AGI Evolution).
"""

import os
import time
import logging
from typing import Dict, List, Any
from datetime import datetime

logger = logging.getLogger(__name__)

class SystemValidator:
    """Guardian of System Integrity. Validates JARVIS modules and connections."""

    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self.start_time = datetime.now()
        self.metrics_history = []
        logger.info("🛡️ System Validator Active. Monitoring operational integrity.")

    def run_full_diagnosis(self) -> Dict[str, Any]:
        """Perform a comprehensive health check of all JARVIS modules."""
        results = {
            "timestamp": datetime.now().isoformat(),
            "uptime": str(datetime.now() - self.start_time),
            "modules": self._check_modules(),
            "connectivity": self._check_connectivity(),
            "performance": self._get_performance_summary(),
            "status": "HEALTHY"
        }
        
        # Verify if any critical module is down
        if any(not m["active"] for m in results["modules"].values()):
            results["status"] = "DEGRADED"
            
        logger.info(f"Diagnosis Complete: System Status is {results['status']}")
        return results

    def _check_modules(self) -> Dict[str, Dict]:
        """Verify presence and version of core modules."""
        modules = {
            "brain": {"active": hasattr(self.brain, 'process_command')},
            "memory": {"active": hasattr(self.brain, 'persistent_memory')},
            "decision_engine": {"active": hasattr(self.brain, 'decision_engine')},
            "self_heal": {"active": hasattr(self.brain, 'self_heal')},
            "knowledge_graph": {"active": hasattr(self.brain, 'knowledge_graph')},
            "learner": {"active": hasattr(self.brain, 'learner')}
        }
        return modules

    def _check_connectivity(self) -> Dict[str, Any]:
        """Check external API and socket connectivity."""
        checks = {
            "socket_server": "Connected" if self.brain and getattr(self.brain, 'socket_manager', None) else "Down",
            "ollama": self._ping_ollama(),
            "internet": self._ping_internet()
        }
        return checks

    def _ping_ollama(self) -> str:
        import requests
        try:
            res = requests.get("http://localhost:11434/api/tags", timeout=2)
            return "Online" if res.status_code == 200 else "Unavailable"
        except:
            return "Unavailable"

    def _ping_internet(self) -> str:
        import requests
        try:
            requests.get("https://google.com", timeout=2)
            return "Online"
        except:
            return "Offline"

    def _get_performance_summary(self) -> Dict[str, Any]:
        """Calculate average latency and error rates from interactions."""
        if not self.brain or not hasattr(self.brain, 'learner'):
            return {"avg_latency": 0, "error_rate": 0}
            
        interactions = getattr(self.brain.learner, 'interactions', [])
        if not interactions:
            return {"avg_latency": 0, "error_rate": 0, "message": "Insufficient data"}
            
        recent = interactions[-50:]
        latencies = [i.get('duration_ms', 0) for i in recent]
        successes = [i.get('success', True) for i in recent]
        
        return {
            "avg_latency": f"{int(sum(latencies)/len(latencies))}ms" if latencies else "0ms",
            "error_rate": f"{int((1.0 - sum(successes)/len(successes))*100)}%",
            "throughput": f"{len(interactions)} cycles"
        }

    def get_health_report(self) -> str:
        """Human-readable health summary."""
        diagnosis = self.run_full_diagnosis()
        perf = diagnosis["performance"]
        
        report = (
            f"🛡️ **System Health Report**\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"Status: {diagnosis['status']}\n"
            f"Uptime: {diagnosis['uptime']}\n"
            f"Latency: {perf.get('avg_latency')}\n"
            f"Error Rate: {perf.get('error_rate')}\n"
            f"Memory state: {len(self.brain.persistent_memory.facts)} facts indexed.\n"
            f"━━━━━━━━━━━━━━━━━━━━"
        )
        return report

# Integration check
if __name__ == "__main__":
    validator = SystemValidator()
    print(validator.get_health_report())
