import json
import logging
from typing import Dict, Any, Callable
from core.v9_agentic_core import v9_core

logger = logging.getLogger("ReplayHarness")

class ReplayHarness:
    """Reproduces failures from stored action metadata for test verification."""
    
    def __init__(self, executor: Callable):
        self.executor = executor

    def replay_last_failure(self, incident_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Re-executes the action that caused an incident.
        Requires incident_data with 'action' and 'params'.
        """
        action = incident_data.get("action", {})
        action_name = action.get("name")
        params = action.get("params", {})
        
        if not action_name:
            return {"success": False, "error": "No action metadata found in incident."}

        logger.info(f"🔄 REPLAYING: {action_name} with params {params}")
        
        # Bypass safety check for replay? 
        # No, use the real v9_core to ensure the patch actually works
        v9_check = v9_core.execute_action(action_name, params)
        if v9_check.get("status") == "blocked":
             logger.warning(f"Replay blocked by V9 Core: {v9_check.get('reason')}")
             # If the fix was 'allowing' a previously blocked action, this check passing is the goal.
        
        try:
            result = self.executor(action_name, params)
            logger.info(f"Replay result: {result.get('success')}")
            return result
        except Exception as e:
            logger.error(f"Replay crash: {e}")
            return {"success": False, "error": str(e)}

if __name__ == "__main__":
    # Example usage (Mock executor)
    def mock_executor(n, p): return {"success": True, "msg": f"Mock executed {n}"}
    harness = ReplayHarness(mock_executor)
    print(harness.replay_last_failure({"action": {"name": "test_action", "params": {"val": 1}}}))
