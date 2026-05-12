import os
import subprocess
from typing import Dict, Any
from utils.logger import get_logger

logger = get_logger(__name__)

class AutomatorSkill:
    """
    Automator Skill - Integrates macOS Automator & System-level Workflow Control.
    Allows JARVIS to trigger .workflow files, record actions, and simulate desktop labor.
    """

    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        logger.info("Automator Skill (macOS Edition) Initialized")

    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        if action_type == "automator_run_workflow":
            return self.run_workflow(params.get("path", ""))
        elif action_type == "automator_list_workflows":
            return self.list_workflows()
        elif action_type == "automator_system_status":
            return self.get_system_vitals()
        return {"success": False, "error": f"Unknown automator action: {action_type}"}

    def run_workflow(self, workflow_path: str) -> Dict[str, Any]:
        """Executes a macOS .workflow file using the 'automator' command line utility."""
        if not workflow_path:
            return {"success": False, "error": "No workflow path provided"}
        
        if not workflow_path.endswith(".workflow"):
            return {"success": False, "error": "Invalid workflow file. Must end with .workflow"}

        try:
            logger.info(f"🚀 Automator: Running workflow: {workflow_path}")
            # automator [-v] [-i input] [-d name=value ...] workflow
            result = subprocess.run(["automator", workflow_path], capture_output=True, text=True)
            if result.returncode == 0:
                return {"success": True, "message": f"Workflow '{os.path.basename(workflow_path)}' executed successfully."}
            else:
                return {"success": False, "error": result.stderr}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def list_workflows(self) -> Dict[str, Any]:
        """Search common locations for macOS workflows."""
        paths = [
            os.path.expanduser("~/Library/Services"),
            "/Library/Services",
            os.path.expanduser("~/Library/Workflows")
        ]
        found = []
        for p in paths:
            if os.path.exists(p):
                for f in os.listdir(p):
                    if f.endswith(".workflow"):
                        found.append(os.path.join(p, f))
        
        return {"success": True, "workflows": found}

    def get_system_vitals(self) -> Dict[str, Any]:
        """Uses AppleScript to get high-level system info (Automator-style)."""
        script = 'tell application "System Events" to get properties of every process where visible is true'
        try:
            res = subprocess.run(["osascript", "-e", script], capture_output=True, text=True)
            return {"success": True, "active_processes": res.stdout}
        except:
            return {"success": False, "error": "Could not fetch system vitals"}
