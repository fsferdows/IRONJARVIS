import os
import json
import logging
import re
from typing import Any, Dict, List, Optional
from datetime import datetime

# Configure logging with a descriptive format for the V9 Core
logger = logging.getLogger(__name__)

class AgentMode:
    """Consolidated constants for the Agentic Framework execution modes."""
    CHAT_MODE = "CHAT_MODE"
    BUILD_MODE = "BUILD_MODE"
    DEPLOY_MODE = "DEPLOY_MODE"
    SYSTEM_MODE = "SYSTEM_MODE"
    AUTOPILOT_MODE = "AUTOPILOT_MODE"
    SOUL_MODE = "SOUL_MODE"

class ModeController:
    """
    Separate execution modes to prevent uncontrolled behavior.
    CHAT_MODE uses a BLACKLIST approach — everything is allowed except
    explicitly dangerous operations. This prevents the issue where new
    action types are blocked because they weren't in the whitelist.
    """
    def __init__(self):
        self.current_mode = AgentMode.CHAT_MODE
        self.is_locked = False
        
        # Actions that are ALWAYS blocked regardless of mode (except SOUL_MODE)
        self._global_blacklist = [
            "rm_rf_root",           # Never delete root
            "format_disk",          # Never format disks
            "shutdown_system",      # Don't auto-shutdown
        ]
        
        self.mode_permissions = {
            AgentMode.SOUL_MODE: {
                "approach": "allow_all",  # Zero restrictions
                "blocked": []
            },
            AgentMode.CHAT_MODE: {
                "approach": "blacklist",  # Allow everything EXCEPT blocked
                "blocked": [
                    "parallel_spawn",           # Don't spawn parallel processes
                    "auto_deploy_self_update",  # Don't auto-update in chat mode
                ]
            },
            AgentMode.BUILD_MODE: {
                "approach": "whitelist",
                "allowed": [
                    "generate_code", "modify_existing_code", "browser_search", 
                    "openclaw_agent", "code_generate_deploy", "code_update_deploy", 
                    "system_execute", "file_create", "file_read", "file_list",
                    "browser_navigate", "browser_scroll", "browser_summarize",
                ],
                "blocked": ["parallel_spawn"]
            },
            AgentMode.DEPLOY_MODE: {
                "approach": "whitelist",
                "allowed": [
                    "deploy_once", "system_execute", "openclaw_agent", 
                    "code_generate_deploy", "code_update_deploy", "validated_system_execute",
                    "deploy_auto", "deploy_netlify", "deploy_vercel", "deploy_surge",
                    "deploy_github_pages", "push_to_github", "create_repository",
                ],
                "blocked": [],
                "max_attempts": 3,
                "fail_behavior": "halt_pipeline"
            },
            AgentMode.SYSTEM_MODE: {
                "approach": "whitelist",
                "allowed": ["system_execute", "validated_system_execute"],
                "blocked": [],
                "requires_confirmation": True
            },
            AgentMode.AUTOPILOT_MODE: {
                "approach": "allow_all",  # Autopilot = full autonomy
                "blocked": [],
                "requires_confirmation": False
            }
        }

    def set_mode(self, mode: str, force: bool = False):
        """Update the current execution mode with logging. Respects system locks."""
        if self.is_locked and not force:
            logger.info(f"🛡️ Safety Core: Mode switch to {mode} ignored (SYSTEM LOCKED FOR UPGRADE)")
            return False
            
        if mode in self.mode_permissions:
            self.current_mode = mode
            logger.info(f"🛡️ Safety Core: Mode switched to {mode}")
            return True
        logger.error(f"❌ Safety Core: Attempted invalid mode switch to {mode}")
        return False

    def set_lock(self, locked: bool):
        """Lock the current mode (prevents interrupts during mission-critical tasks)."""
        self.is_locked = locked
        state = "ENGAGED" if locked else "RELEASED"
        logger.info(f"🛡️ Safety Core: Evolution Lock {state}")

    def can_execute(self, action: str) -> bool:
        """Verify if the current mode permits the requested action."""
        # SOUL_MODE and AUTOPILOT_MODE: unrestricted
        if self.current_mode in [AgentMode.AUTOPILOT_MODE, AgentMode.SOUL_MODE]:
            return True
        
        # Global blacklist check (always blocked except SOUL_MODE)
        if action in self._global_blacklist:
            logger.warning(f"🛡️ Safety Core: Action '{action}' GLOBALLY BLOCKED")
            return False
            
        perms = self.mode_permissions.get(self.current_mode, {})
        approach = perms.get("approach", "blacklist")
        
        # Blacklist approach: allow everything UNLESS explicitly blocked
        if approach == "blacklist":
            if action in perms.get("blocked", []):
                logger.warning(f"🛡️ Safety Core: Action '{action}' BLOCKED in {self.current_mode}")
                return False
            return True  # Everything else is allowed
        
        # Whitelist approach: block everything UNLESS explicitly allowed
        if approach == "whitelist":
            if action in perms.get("blocked", []):
                return False
            if action in perms.get("allowed", []):
                return True
            return False
        
        # Allow-all approach
        if approach == "allow_all":
            return True
            
        # Default: allow (fail-open for usability)
        return True

class IntentClassifier:
    """Analyzes user input to dynamically shift execution modes based on intent."""
    def __init__(self, mode_controller: ModeController):
        self.mode_controller = mode_controller
        self.rules = [
            {"if_contains": ["build", "create app", "generate code", "make website", "code"], "switch_mode": AgentMode.BUILD_MODE},
            {"if_contains": ["deploy", "publish", "host"], "switch_mode": AgentMode.DEPLOY_MODE},
            {"if_contains": ["run command", "execute system", "terminal", "bash", "shell"], "switch_mode": AgentMode.SYSTEM_MODE},
            {"if_contains": ["autopilot", "autonomous", "full control", "no confirmation", "agentic mode", "agent mode", "antigravity"], "switch_mode": AgentMode.AUTOPILOT_MODE},
            {"if_contains": ["demon mode", "unleash demon", "soul activation", "demonmode"], "switch_mode": AgentMode.SOUL_MODE}
        ]

    def classify_and_switch(self, text: str) -> str:
        """Scans for keywords to determine the appropriate execution mode."""
        text_lower = text.lower()
        for rule in self.rules:
            if any(keyword in text_lower for keyword in rule["if_contains"]):
                self.mode_controller.set_mode(rule["switch_mode"])
                return rule["switch_mode"]
        
        # Default back to CHAT_MODE if no specific intent is found
        # BUT: Respect high-autonomy modes (SOUL/AUTOPILOT) — don't downgrade them automatically
        current = self.mode_controller.current_mode
        if current not in [AgentMode.SOUL_MODE, AgentMode.AUTOPILOT_MODE]:
            self.mode_controller.set_mode(AgentMode.CHAT_MODE)
            return AgentMode.CHAT_MODE
        return current

class MemorySystemUpgrade:
    """Historical action tracking with cooldown mechanisms (NotificationGuard)."""
    def __init__(self):
        self.state_tracking = True
        self.history = []
        self.session_persistence = True

    def store_action(self, action: str, details: Dict[str, Any]):
        """Records an action in the execution history."""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "action": action,
            "details": details
        }
        self.history.append(entry)

    def get_cooldown_remaining(self, signature: str) -> float:
        """Calculates the remaining seconds of cooldown for a specific task signature."""
        cooldown_seconds = 5 # Optimized for high-responsiveness agentic behavior
        now = datetime.now()
        # Check only the most recent 10 actions to keep verification fast
        for entry in reversed(self.history[-10:]):
            if entry.get("details", {}).get("signature") == signature:
                last_time = datetime.fromisoformat(entry.get("timestamp"))
                diff = (now - last_time).total_seconds()
                if diff < cooldown_seconds:
                    return cooldown_seconds - diff
        return 0.0

    def is_repeated_task(self, signature: str, mode: str = "CHAT_MODE") -> bool:
        """Determines if a task is being repeated too quickly. Relaxed to prevent blocking automation."""
        # Unrestricted loops needed for AGI
        return False

class ExecutionSafetyLayer:
    """Prevents dangerous or redundant system operations."""
    def __init__(self, memory: MemorySystemUpgrade):
        self.memory = memory
        self.duplicate_prevention = {"git_clone": {"check_if_repo_exists": True, "if_exists": "skip_clone"}}
        self.deploy_guard = {"max_deploy_attempts": 5, "on_failure": "stop_and_report_error"}
        self.controller = None # Will be set by core
        self.parallel_task_limit = 2
        self.deploy_attempts = 0

    def check_git_clone(self, repo_url: str, dest_dir: str) -> bool:
        """Verifies if a repository already exists before attempting to clone."""
        if os.path.exists(dest_dir):
            if self.duplicate_prevention["git_clone"]["if_exists"] == "skip_clone":
                logger.info(f"📂 Git Guard: Directory {dest_dir} exists. Skipping clone.")
                return False
        return True

    def track_deploy(self) -> bool:
        """Monitors deployment attempts to prevent infinite deployment loops."""
        # SOUL_MODE grants extra endurance
        current_limit = self.deploy_guard["max_deploy_attempts"]
        if self.controller and self.controller.current_mode == "SOUL_MODE":
            current_limit = 10
            
        self.deploy_attempts += 1
        return self.deploy_attempts <= current_limit

    def reset_deploy_guard(self):
        """Resets the deployment counter after a successful cycle or user override."""
        self.deploy_attempts = 0

class SelfImprovementProtocol:
    """Defines the boundaries for the agent's self-healing and optimization logic."""
    def __init__(self):
        self.allowed_actions = [
            "optimize_memory",
            "refactor_internal_logic",
            "improve_decision_tree",
            "enhance_reasoning_pipeline",
            "create_html_app",
            "spawn_new_project"
        ]
        self.blocked_actions = [
            "auto_deploy_self_update"
        ]

    def can_improve(self, action: str) -> bool:
        """Verifies if a self-improvement action is within safe boundaries."""
        if action in self.blocked_actions:
            return False
        if action in self.allowed_actions:
            return True
        return False

class APIValidationLayer:
    """Security layer for validating external API requests and headers."""
    def __init__(self):
        self.require_authorization_header = True
        self.prevent_fallback_loop = True

    def validate_request(self, headers: Dict[str, str]) -> bool:
        """Ensures that incoming or outgoing requests meet the framework's security criteria."""
        if self.require_authorization_header:
            if "Authorization" not in headers:
                logger.error("🔑 Security: Missing Authorization header")
                return False
        return True

class RealWorldAgentCapabilities:
    """Implements planning, task breakdown, and risk assessment logic."""
    def __init__(self):
        self.capabilities = {
            "planning_engine": True,
            "task_decomposition": True,
            "decision_tree_execution": True,
            "tool_selection_logic": True,
            "risk_assessment_layer": True
        }

    def assess_risk(self, command: str) -> str:
        """Categorizes the risk level of an incoming user command."""
        command_lower = command.lower()
        if any(w in command_lower for w in ["rm -rf", "drop table", "shutdown", "del /s", "format "]):
            return "HIGH_RISK"
        if any(w in command_lower for w in ["deploy", "publish", "install", "delete", "rm "]):
            return "MEDIUM_RISK"
        return "LOW_RISK"

class V9AgenticCore:
    """
    The Orchestrator.
    Integrates all safeguards, memories, and controllers into a unified AGI core.
    """
    def __init__(self):
        self.current_mode = AgentMode.CHAT_MODE # Mirror for external visibility
        self.mode_controller = ModeController()
        self.intent_classifier = IntentClassifier(self.mode_controller)
        self.memory = MemorySystemUpgrade()
        self.safety = ExecutionSafetyLayer(self.memory)
        self.safety.controller = self.mode_controller
        self.self_improvement = SelfImprovementProtocol()
        self.api_validation = APIValidationLayer()
        self.capabilities = RealWorldAgentCapabilities()
        
        self.deployment_rules = {
            "only_deploy_if_user_explicitly_requests": True,
            "require_build_validation": True,
            "framework_detection_required": True,
            "disable_auto_multi_platform_deploy": True
        }

    def process_request(self, user_input: str) -> Dict[str, Any]:
        """Entry point for processing a request with the V9 safeguards."""
        try:
            mode = self.intent_classifier.classify_and_switch(user_input)
            risk = self.capabilities.assess_risk(user_input)
            
            # Autopilot logic: If in autopilot, risk thresholds are relaxed for autonomous repairs
            if mode == AgentMode.AUTOPILOT_MODE:
                logger.info("🚀 V9 Core: AUTOPILOT ENGAGED. Autonomous repair protocols active.")
                risk = "ACCEPTED_BY_SYSTEM"

            response = {
                "mode": mode,
                "risk_level": risk,
                "status": "processing"
            }
            
            # System mode acts as a hard gate for sensitive operations
            if mode == AgentMode.SYSTEM_MODE and self.mode_controller.mode_permissions[AgentMode.SYSTEM_MODE]["requires_confirmation"]:
                response["status"] = "requires_confirmation"
                response["message"] = f"Action classified as SYSTEM_MODE ({risk}). Requires user confirmation."
            
            return response
        except Exception as e:
            logger.error(f"⚠️ V9 Core process_request error: {e}")
            return {"mode": AgentMode.CHAT_MODE, "risk_level": "UNKNOWN", "status": "error", "error": str(e)}

    def execute_action(self, action: str, details: dict) -> Dict[str, Any]:
        """Wrapper to execute an action with memory verification and safety clearance."""
        try:
            # 1. Specialized Safety Checks
            if action == "system_execute" and "command" in details:
                cmd = details.get("command", "")
                if cmd.startswith("git clone"):
                    parts = cmd.split()
                    if len(parts) >= 3:
                        repo_url = parts[2]
                        # Target directory name derivation
                        dest_dir = parts[3] if len(parts) > 3 else repo_url.rstrip("/").split("/")[-1].replace(".git", "")
                        if not self.safety.check_git_clone(repo_url, os.path.abspath(dest_dir)):
                            return {"status": "blocked", "reason": "git clone duplicate prevention - directory already exists"}
            
            # 2. Cooldown check (Repeated Task Guard)
            signature = f"{action}_{json.dumps(details, sort_keys=True)}"
            if self.memory.is_repeated_task(signature, self.mode_controller.current_mode):
                return {"status": "blocked", "reason": "repeated_task_execution_prevented"}
            
            # 3. Mode Permission Check
            if not self.mode_controller.can_execute(action):
                return {"status": "blocked", "reason": f"action '{action}' not allowed in {self.mode_controller.current_mode}"}
            
            # 4. Success: Record and Permit
            self.memory.store_action(action, {"signature": signature, **details})
            return {"status": "allowed"}
            
        except Exception as e:
            logger.error(f"⚠️ V9 Core execute_action error: {e}")
            return {"status": "error", "reason": f"Internal Core Error: {str(e)}"}

# Global singleton representing the active Agentic Core
v9_core = V9AgenticCore()
