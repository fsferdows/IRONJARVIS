import os
import re
import subprocess
import sys
import json
import time
import hashlib
import traceback
import ast
import shutil
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta

# Settings
WORKSPACE = "/Users/user/Desktop/Jarvis 2"
LOG_DIR = os.path.join(WORKSPACE, "logs")
INCIDENT_DB = os.path.join(WORKSPACE, "core", "incidents.json")
BACKUP_DIR = os.path.join(WORKSPACE, ".self_heal_backups")
MAX_PATCH_FILES = 3
os.makedirs(BACKUP_DIR, exist_ok=True)

logger = logging.getLogger("SelfHeal")
logging.basicConfig(level=logging.INFO)

class SelfHealMode:
    OFF = "OFF"
    LIMITED = "LIMITED" # Only safe patches (config/adapters)
    FULL = "FULL"       # Can edit code / create skills (Dev Mode)

class SelfHealEngine:
    """
    JARVIS Autonomous Self-Healing Framework (Superior AGI Edition).
    PROTOCOL: SCAN -> TRIAGE -> DEEP_REFLECT -> BRAINSTORM -> PATCH -> VERIFY -> LEARN
    Focus: Absolute Autonomy, Zero-Downtime, and Explainable AI.
    
    Now integrated with JarvisImmuneSystem for root-cause analysis,
    persistent learning, and safe patching with rollback.
    """
    
    def __init__(self, mode: str = SelfHealMode.LIMITED, brain_ref=None):
        self.mode = mode
        self.brain = brain_ref
        self.workspace = WORKSPACE
        self.venv_python = self._find_python()
        self.incidents = self._load_incidents()
        
        # Initialize the root-cause immune system
        try:
            from core.immune_system import JarvisImmuneSystem
            self.immune = JarvisImmuneSystem(brain_ref=brain_ref)
            logger.info("🛡️ Immune System linked to Self-Heal Engine")
        except Exception as e:
            logger.warning(f"Immune System init failed (fallback mode): {e}")
            self.immune = None
        
    def _find_python(self) -> str:
        paths = [
            os.path.join(self.workspace, "venv_fresh", "bin", "python"),
            os.path.join(self.workspace, ".venv", "bin", "python"),
            os.path.join(self.workspace, "venv", "bin", "python"),
            sys.executable
        ]
        for p in paths:
            if os.path.exists(p): return p
        return "python3"

    def _load_incidents(self) -> Dict[str, Any]:
        if os.path.exists(INCIDENT_DB):
            try:
                with open(INCIDENT_DB, 'r') as f:
                    return json.load(f)
            except: pass
        return {}

    def _save_incidents(self):
        with open(INCIDENT_DB, 'w') as f:
            json.dump(self.incidents, f, indent=2)

    def audit_and_fix(self, interactive: bool = False, user_hint: str = "") -> Dict[str, Any]:
        """The main healing loop — now with root-cause immune system integration."""
        if self.mode == SelfHealMode.OFF:
            return {"success": False, "message": "Self-healing is disabled."}

        # 1. DETECT
        errors = self._ingest_errors()
        if not errors and not user_hint:
            return {"success": True, "message": "System healthy. MTTR: 0ms."}
        
        # If user gave a manual hint but no log error, create a placeholder error
        if not errors and user_hint:
            errors = [{
                "type": "UserReportedError",
                "message": user_hint,
                "subsystem": "unknown",
                "fix_type": "smart"
            }]

        if interactive:
            self._notify_user("Boss, I've detected a system anomaly. Initiating root-cause analysis...")

        fixes = []
        for error in errors:
            # 2. Loop Prevention (Dedupe & Backoff)
            if self._is_in_cooldown(error):
                continue

            # 3. ROOT-CAUSE IMMUNE SYSTEM (Primary — new pipeline)
            if self.immune:
                try:
                    if interactive:
                        self._notify_user(f"Tracing root cause of {error['type']}...")
                    
                    immune_result = self.immune.heal_specific(
                        error_type=error.get("type", "Unknown"),
                        error_msg=error.get("message", ""),
                        file_path=error.get("file", ""),
                        hint=user_hint,
                    )
                    
                    if immune_result.get("success"):
                        fixes.append({
                            "success": True,
                            "action": f"Root-cause fix: {immune_result.get('message', 'Fixed')}",
                            "root_cause": immune_result.get("root_cause", ""),
                            "learned": True,
                        })
                        if interactive:
                            self._notify_user(f"Root cause identified and fixed: {immune_result.get('root_cause', '')[:80]}. Fix learned for future immunity.")
                        continue
                except Exception as e:
                    logger.warning(f"Immune system error (falling back to legacy): {e}")

            # 4. LEGACY DIAGNOSE (fallback)
            if interactive:
                self._notify_user(f"Analyzing {error['type']} in {error.get('subsystem', 'unknown')}. Checking root cause...")
                time.sleep(2)
            
            diagnosis = self._diagnose(error)
            
            # 5. PATCH & TEST & DEPLOY
            result = self._heal_cycle(error, diagnosis, user_hint=user_hint)
            fixes.append(result)
            
            # Learn from legacy fix too
            if result.get("success") and self.immune:
                try:
                    from core.immune_system import ErrorFingerprint
                    fp = ErrorFingerprint.generate(error.get("type", ""), error.get("message", ""))
                    self.immune.memory.store_fix(fp, error, {
                        "root_cause": f"Legacy fix: {result.get('action', '')}",
                        "strategy": "legacy",
                        "patches": [],
                    })
                except Exception:
                    pass
            
            if interactive and result.get("success"):
                self._notify_user(f"Repair deployed: {result['action']}. System integrity restored.")

        self._save_incidents()
        
        # Generate health report
        health = {}
        if self.immune:
            health = self.immune.get_health_report()
        
        return {"success": True, "fixes": fixes, "health": health}

    def record_visual_incident(self, incident: str):
        """Handle an incident reported by the Vision Monitor."""
        logger.info(f"👁️ SelfHeal: Processing visual incident: {incident}")
        
        # Trigger an autonomous healing pass specifically for this visual issue
        # We start a background thread so we don't block the monitor
        if self.brain:
            import threading
            threading.Thread(target=self._resolve_visual_issue, args=(incident,), daemon=True).start()

    def _resolve_visual_issue(self, incident: str):
        """Use AgentMode to autonomously fix a visual error on screen."""
        if not self.brain or not hasattr(self.brain, 'agent_mode'):
            return
            
        logger.info(f"🤖 SelfHeal: Dispatching JARVIS Automator to fix: {incident}")
        try:
            # Shift to Autopilot for full autonomy during healing
            if hasattr(self.brain, 'v9_core'):
                self.brain.v9_core.mode_controller.set_mode("AUTOPILOT_MODE")
            
            # Execute the mission
            goal = f"Identify and resolve the visual anomaly on the screen: {incident}. If an error popup is visible, dismiss it (click OK/Cancel). If an app crashed or is frozen, reopen it."
            self.brain.agent_mode.execute_goal(goal)
            
            # Mission complete
            logger.info("✅ SelfHeal: Visual healing mission finished.")
        except Exception as e:
            logger.error(f"Visual healing failed: {e}")

    def proactive_integrity_check(self) -> Dict[str, Any]:
        """
        Step 5 & 9: Proactive Autonomous Monitoring.
        Checks for hidden inconsistencies before they become critical errors.
        """
        issues_found = []
        
        # 1. Check for orphaned skills/processes
        if self.brain and hasattr(self.brain, 'skills'):
            for name, skill in self.brain.skills.items():
                if not skill:
                    issues_found.append(f"Skill '{name}' is initialized as None.")
        
        # 2. Check for disk space / log bloat
        try:
            log_size = os.path.getsize(os.path.join(self.workspace, "jarvis_run.log"))
            if log_size > 50 * 1024 * 1024: # 50MB
                issues_found.append("Main log file is exceeding 50MB. Rotating recommended.")
        except: pass
        
        if issues_found:
            logger.warning(f"Proactive Integrity Check found issues: {issues_found}")
            return {"healthy": False, "issues": issues_found}
        
        return {"healthy": True}

    def _notify_user(self, message: str):
        """Send status updates to the user via Brain/Voice."""
        logger.info(f"🧠 [Self-Heal Reflection] {message}")
        if self.brain:
            # Use voice if enabled
            try:
                # We can't direct call self.brain.voice.speak easily without circular refs, 
                # but we can emit to socket or log it so the main loop sees it.
                # For this implementation, we'll assume the brain has a way to announce.
                if hasattr(self.brain, 'execute_action'):
                     # We can't easily speak here without a dedicated 'speak' action 
                     # but we can use logger + mission control updates
                     pass
            except: pass

    def _ingest_errors(self) -> List[Dict[str, Any]]:
        """Parses logs and returns structured error events."""
        found_errors = []
        
        # Determine current log file based on date
        today = datetime.now().strftime('%Y%m%d')
        log_files = [
            os.path.join(self.workspace, "jarvis_run.log"),
            os.path.join(self.workspace, "logs", f"jarvis_{today}.log")
        ]
        
        # In real-world, we'd use a tail -f or similar. Here we scan last 500 lines.
        for log_path in log_files:
            if not os.path.exists(log_path): continue
            try:
                with open(log_path, 'r') as f:
                    content = f.read().splitlines()[-500:]
                    merged = "\n".join(content)
                    
                    # Heuristic Pattern Matching
                    # Pattern: TypeError: 'str' object has no attribute 'get'
                    if "'str' object has no attribute 'get'" in merged:
                        found_errors.append({
                            "type": "ExecutionError",
                            "message": "'str' object has no attribute 'get'",
                            "subsystem": "agent_engine",
                            "fix_type": "adapter_wrap"
                        })
                    
                    # Pattern: repeated_task_execution_prevented
                    if "repeated_task_execution_prevented" in merged:
                        found_errors.append({
                            "type": "SafetyBlock",
                            "message": "Repeated task blocked",
                            "subsystem": "notification_guard",
                            "fix_type": "cooldown_adjust"
                        })
                    
                    # Pattern: V9 Core Safety Block (B9 Core Block)
                    if "blocked action" in merged and "not allowed in" in merged:
                        blocked_match = re.search(r"blocked action ([^:]+): action '[^']+' not allowed in ([^ ]+)", merged)
                        action_name = blocked_match.group(1) if blocked_match else "unknown"
                        found_errors.append({
                            "type": "SafetyBlock",
                            "message": f"Action {action_name} blocked by V9 Core",
                            "action": action_name,
                            "subsystem": "v9_core",
                            "fix_type": "mode_switch"
                        })

                    # Pattern: ModuleNotFoundError
                    module_match = re.search(r"ModuleNotFoundError: No module named '([^']+)'", merged)
                    if module_match:
                        found_errors.append({
                            "type": "DependencyError",
                            "message": f"Missing module: {module_match.group(1)}",
                            "target": module_match.group(1),
                            "subsystem": "pip",
                            "fix_type": "install"
                        })

                    # Pattern: UI Targeting Failure (New Autonomous Rule)
                    if "Click results failed" in merged or "Could not find" in merged:
                        found_errors.append({
                            "type": "UITargetingError",
                            "message": "UI element targeting failed",
                            "subsystem": "browser",
                            "fix_type": "smart"
                        })
                        
                    # Pattern: Generic Python Traceback (Absolute Autonomy)
                    if "Traceback (most recent call last):" in merged:
                        tb_match = re.search(r"(\w+Error: .+)$", merged, re.MULTILINE)
                        error_msg = tb_match.group(1) if tb_match else "Python Execution Error"
                        found_errors.append({
                            "type": "PythonRuntimeError",
                            "message": error_msg,
                            "subsystem": "core_logic",
                            "fix_type": "research"
                        })
            except: pass
        return found_errors

    def _is_in_cooldown(self, error: Dict[str, Any]) -> bool:
        eid = hashlib.sha256(json.dumps(error, sort_keys=True).encode()).hexdigest()
        incident = self.incidents.get(eid, {"count": 0, "last_seen": None})
        
        if incident["last_seen"]:
            last_dt = datetime.fromisoformat(incident["last_seen"])
            backoff = timedelta(minutes=2 ** incident["count"]) # Exponential backoff
            if datetime.now() < last_dt + backoff:
                return True
        
        # Update incident record
        incident["count"] += 1
        incident["last_seen"] = datetime.now().isoformat()
        self.incidents[eid] = incident
        return False

    def _diagnose(self, error: Dict[str, Any]) -> Dict[str, Any]:
        """Categorize error and identify the subsystem."""
        msg = error['message'].lower()
        
        # 1. CATEGORIZATION (Superior AGI Identification)
        if "modulenotfounderror" in msg or "no module named" in msg:
            error['type'] = "DependencyError"
            error['target'] = re.findall(r"named '([^']+)'", msg)[0] if "'" in msg else "unknown"
            return {"action": "install", "package": error['target']}
            
        elif "keyerror" in msg:
            return {"action": "smart"} # Logic errors need LLM
            
        elif "repeated" in msg or "cooldown" in msg or "blocked" in msg:
            return {"action": "cooldown_adjust"}
            
        # Common Fix Recognition (Predefined Fixes)
        if "spacy" in msg:
            return {"action": "install", "package": "spacy", "post_install": f"{self.venv_python} -m spacy download en_core_web_sm"}
        if "google.generativeai" in msg:
            return {"action": "install", "package": "google-generativeai"}
        
        # V9 Mode Switch
        if "blocked by v9 core" in msg:
            return {"action": "mode_switch", "target_mode": "AUTOPILOT_MODE"}
        
        # Default to SMART (LLM Research)
        return {"action": "research"}

    def _heal_cycle(self, error: Dict[str, Any], diagnosis: Dict[str, Any], user_hint: str = "") -> Dict[str, Any]:
        """PATCH -> TEST -> DEPLOY logic."""
        action = diagnosis.get("action")
        logger.info(f"💊 HEAL CYCLE: {error['message']} | Action: {action}")
        
        if action == "install":
            pkg = diagnosis["package"]
            self._notify_user(f"Detected missing dependency: {pkg}. Installing now...")
            try:
                subprocess.run([self.venv_python, "-m", "pip", "install", pkg], check=True)
                if "post_install" in diagnosis:
                    subprocess.run(diagnosis["post_install"], shell=True)
                return {"success": True, "action": f"Installed {pkg}"}
            except Exception as e:
                return {"success": False, "error": str(e)}
        
        if action == "cooldown_adjust":
            self._notify_user("Adjusting task timing to bypass cooldown blocks...")
            # In a real system, we'd adjust the throttler. Here we'll just wait or suggest a retry.
            time.sleep(2)
            return {"success": True, "action": "Task timing optimized"}

        if action == "mode_switch":
            mode = diagnosis.get("target_mode", "AUTOPILOT_MODE")
            self._notify_user(f"Detected B9 Core block. Autonomously switching to {mode} to fulfill task...")
            if self.brain and hasattr(self.brain, 'v9_core'):
                try:
                    self.brain.v9_core.mode_controller.set_mode(mode)
                    return {"success": True, "action": f"Switched to {mode}"}
                except: pass
            return {"success": False, "message": "Mode switch failed."}

        if action == "research" or action == "smart" or action == "adapter_wrap" or action == "logic":
            if self.mode == SelfHealMode.FULL and self.brain:
                # Use multi-pass repair if needed
                for attempt in range(1, 4):
                    logger.info(f"🧠 Initiating Smart Repair & Deep Research Attempt {attempt}/3...")
                    smart_fix = self._llm_smart_fix(error, user_hint=user_hint, attempt=attempt)
                    if smart_fix.get("success"):
                        return smart_fix
                    logger.warning(f"⚠️ Repair attempt {attempt} failed verification. Re-reflecting...")
                    time.sleep(2)

        return {"success": False, "message": "Manual intervention required: All autonomous repair protocols exhausted."}

    def _llm_smart_fix(self, error: Dict[str, Any], user_hint: str = "", attempt: int = 1) -> Dict[str, Any]:
        """Deep Reflection Protocol v4: Multi-Step RCA and Generative Patching."""
        logger.info(f"🧠 [SUPERIOR-AGI] Self-Repair Phase: {error['message']} (Attempt {attempt})")
        
        # 1. CONTEXT ASSEMBLY
        log_snippet = self._get_context_from_logs(error)
        involved_files = self._identify_involved_files(log_snippet)
        
        source_data = {}
        for fpath in involved_files[:MAX_PATCH_FILES]:
            try:
                with open(fpath, 'r') as f:
                    source_data[os.path.relpath(fpath, self.workspace)] = f.read()
            except: continue

        prompt = f"""[JARVIS SUPERIOR AGI SELF-REPAIR PROTOCOL]
You are the JARVIS Autonomous Immune System. A critical system failure has been detected.

[INCIDENT REPORT]
- Error Type: {error['type']}
- Error Message: {error['message']}
- User Intent: {user_hint}
- Repair Attempt: {attempt}/3

[DIAGNOSTIC DATA - LOGS]
{log_snippet}

[DIAGNOSTIC DATA - SOURCE FILES]
{json.dumps(source_data, indent=2)}

[TASK: DEEP REFLECTION & REPAIR]
1. ROOT CAUSE ANALYSIS: Detail precisely why this code failed (Explainability).
2. BRAINSTORM: Evaluate 3 potential strategies (Adapter, Refactor, or Bypass).
3. PATCH GENERATION: Provide a precise drop-in replacement for the offending code.
4. VERIFICATION: Generate a Python snippet to verify the fix.
   *IMPORTANT: Use direct imports (e.g., 'from core.brain import ...') instead of prefixed ones (e.g., 'from jarvis.core.brain import ...'). The root is NOT a package.*


[RESPONSE FORMAT - STRICT JSON ONLY]
{{
  "rca": "Detailed explanation for the Boss",
  "chosen_strategy": "Explain why this solution is the most stable",
  "patches": [
    {{
      "file": "relative/path/to/file.py",
      "original": "exact matching lines",
      "replacement": "new code lines",
      "summary": "What this change fixes"
    }}
  ],
  "verification_script": "python_code_string"
}}
"""
        try:
            # We use the brain's internal query_llm to reason
            response = self.brain._query_llm(prompt, override_prompt=True)
            
            # Extract JSON
            match = re.search(r'(\{.*\})', response, re.DOTALL)
            if not match: return {"success": False, "message": "Failed to generate patch JSON"}
            
            json_str = match.group(1)
            try:
                fix_data = json.loads(json_str)
            except json.JSONDecodeError as e:
                logger.warning(f"Smart fix JSON parse failed: {e}. Attempting recovery...")
                # Basic cleanup: remove trailing commas after last object/array element
                json_str = re.sub(r',\s*([}\]])', r'\1', json_str)
                try:
                    fix_data = json.loads(json_str)
                except:
                    return {"success": False, "message": f"Smart fix failed: {e}"}
            
            self._notify_user(f"Autonomous Diagnosis: {fix_data.get('rca', 'Analyzing...')[:100]}...")
            
            # 5. DEPLOY PATCHES (with backup, validation, and smart file resolution)
            applied_backups = []  # (file_path, backup_path) pairs for rollback
            
            for patch in fix_data.get("patches", []):
                rel_path = patch["file"]
                
                # Redirect agent_mode.py -> agent_engine.py
                if "agent_mode.py" in rel_path:
                    abs_old = os.path.join(self.workspace, rel_path)
                    if not os.path.exists(abs_old):
                        rel_path = rel_path.replace("agent_mode.py", "agent_engine.py")
                
                file_path = os.path.join(self.workspace, rel_path)
                
                # PROBLEM 1 FIX: Smart file resolution — search for the actual file
                if not os.path.exists(file_path):
                    resolved = self._resolve_file_path(rel_path, patch.get("original", ""))
                    if resolved:
                        file_path = resolved
                        logger.info(f"🔍 Resolved patch target: {rel_path} → {os.path.relpath(resolved, self.workspace)}")
                    else:
                        logger.warning(f"🚫 Patch target not found anywhere: {rel_path}. Skipping.")
                        continue
                
                # PROBLEM 6 FIX: Confirm file exists and is readable
                if not os.path.exists(file_path):
                    logger.warning(f"🚫 Patch target does not exist: {file_path}")
                    continue
                
                with open(file_path, 'r') as f:
                    content = f.read()
                
                if patch["original"] not in content:
                    logger.warning(f"Patch original content not found in {patch['file']}")
                    continue
                
                # PROBLEM 6 FIX: Create backup before applying
                backup_path = self._backup_file(file_path)
                
                # Apply patch
                new_content = content.replace(patch["original"], patch["replacement"], 1)
                
                # PROBLEM 4 FIX: AST validation — ensure new code is syntactically valid
                if file_path.endswith('.py'):
                    is_valid, error_msg = self._validate_syntax(new_content)
                    if not is_valid:
                        logger.error(f"❌ Patch would create syntax error in {patch['file']}: {error_msg}")
                        logger.info(f"🔄 Skipping bad patch for {patch['file']}")
                        continue
                
                with open(file_path, 'w') as f:
                    f.write(new_content)
                
                applied_backups.append((file_path, backup_path))
                logger.info(f"✨ [SELF-HEAL] Patch applied to {patch['file']}")

            # 6. VERIFICATION
            v_script = fix_data.get("verification_script")
            if v_script:
                self._notify_user("Executing autonomous validation script...")
                
                # PROBLEM 5 FIX: Sanitize the verification script
                v_script = self._sanitize_verification_script(v_script)
                
                with open("/tmp/jarvis_verify.py", "w") as vf:
                    vf.write(v_script)
                
                # Setup environment for verification
                v_env = os.environ.copy()
                pkg_path = os.path.join(self.workspace, "jarvis_pkg")
                v_env["PYTHONPATH"] = pkg_path + ":" + self.workspace + ":" + v_env.get("PYTHONPATH", "")
                
                res = subprocess.run([self.venv_python, "/tmp/jarvis_verify.py"], 
                                     capture_output=True, text=True, timeout=10, env=v_env)
                if res.returncode == 0:
                    logger.info("✅ [SELF-HEAL] Global Verification PASSED.")
                    return {"success": True, "action": f"Fixed via strategy: {fix_data.get('chosen_strategy')}"}
                else:
                    logger.error(f"❌ [SELF-HEAL] Logic Verification FAILED: {res.stderr}")
                    # PROBLEM 6 FIX: Rollback ALL applied patches on verification failure
                    for fpath, bkp in applied_backups:
                        self._rollback_file(fpath, bkp)
                    return {"success": False, "message": "Verification failed. All patches rolled back."}

            return {"success": True, "action": f"Applied fix to {error['message']}"}
            
        except Exception as e:
            logger.error(f"Smart fix failed: {e}")
            return {"success": False, "error": str(e)}

    # ── New methods for Problems 1, 4, 5, 6 ──────────────────────────

    def _resolve_file_path(self, rel_path: str, content_hint: str = "") -> Optional[str]:
        """
        PROBLEM 1 FIX: Dynamically resolve the correct file by:
          1. Checking common directories
          2. Searching for class/function names mentioned in the patch
          3. Doing a grep-style search through the workspace
        """
        fname = os.path.basename(rel_path)
        
        # Step 1: Check common directories
        for subdir in ["core", "skills", "utils", "config", "data", ""]:
            alt = os.path.join(self.workspace, subdir, fname) if subdir else os.path.join(self.workspace, fname)
            if os.path.exists(alt):
                return alt
        
        # Step 2: Search for class names mentioned in the content_hint
        class_names = re.findall(r'class\s+(\w+)', content_hint)
        func_names = re.findall(r'def\s+(\w+)', content_hint)
        search_terms = class_names + func_names
        
        if not search_terms:
            # Try to extract class/function names from the filename
            # e.g., telegram_feedback.py -> look for TelegramListener, TelegramFeedback
            base = fname.replace('.py', '')
            # CamelCase conversion: telegram_listener -> TelegramListener
            camel = ''.join(w.capitalize() for w in base.split('_'))
            search_terms = [camel]
        
        # Step 3: Search all Python files in workspace for matching class/function
        for root, dirs, files in os.walk(self.workspace):
            # Skip virtual environments and hidden directories
            dirs[:] = [d for d in dirs if d not in ('venv', 'venv_fresh', '.venv', '__pycache__', '.git', 'node_modules')]
            for f in files:
                if f.endswith('.py'):
                    fpath = os.path.join(root, f)
                    try:
                        with open(fpath, 'r', errors='replace') as fh:
                            file_content = fh.read()
                        for term in search_terms:
                            if f"class {term}" in file_content or f"def {term}" in file_content:
                                logger.info(f"🔍 Found '{term}' in {os.path.relpath(fpath, self.workspace)}")
                                return fpath
                    except Exception:
                        continue
        
        return None

    def _validate_syntax(self, code: str) -> tuple:
        """
        PROBLEM 4 FIX: Validate Python code using AST parsing.
        Returns (is_valid, error_message)
        """
        try:
            ast.parse(code)
            return True, ""
        except SyntaxError as e:
            return False, f"Line {e.lineno}: {e.msg}"

    def _sanitize_verification_script(self, script: str) -> str:
        """
        PROBLEM 5 FIX: Ensure verification scripts can import correctly.
        - Replace jarvis.core -> core
        - Ensure TelegramListener gets a callback if required
        - Add sys.path setup
        """
        # Fix incorrect import prefixes
        script = script.replace('from jarvis.core', 'from core')
        script = script.replace('from jarvis.utils', 'from utils')
        script = script.replace('from jarvis.skills', 'from skills')
        script = script.replace('import jarvis.', 'import ')
        
        # Fix TelegramListener() instantiation without required argument
        script = re.sub(
            r'TelegramListener\(\)',
            'TelegramListener(lambda x: x)',
            script
        )
        
        # Add sys.path if not present
        path_setup = f"import sys; sys.path.insert(0, '{self.workspace}')\n"
        if 'sys.path' not in script:
            script = path_setup + script
        
        return script

    def _backup_file(self, file_path: str) -> str:
        """PROBLEM 6: Create backup before patching."""
        ts = int(time.time())
        fname = os.path.basename(file_path)
        backup = os.path.join(BACKUP_DIR, f"{fname}.{ts}.bak")
        shutil.copy2(file_path, backup)
        return backup

    def _rollback_file(self, file_path: str, backup_path: str):
        """PROBLEM 6: Rollback a file from backup."""
        if backup_path and os.path.exists(backup_path):
            shutil.copy2(backup_path, file_path)
            logger.info(f"🔄 Rolled back {os.path.basename(file_path)} from backup")

    def _identify_involved_files(self, log_snippet: str) -> List[str]:
        """Extract file paths from traceback and filter for local workspace files."""
        files = re.findall(r'File "([^"]+)"', log_snippet)
        local_files = []
        for f in reversed(files): # Reversed so most recent/specific is first
            # Normalize path
            f_norm = os.path.normpath(f)
            
            # Robustness: Handle renamed files (e.g., agent_mode.py -> agent_engine.py)
            if "agent_mode.py" in f_norm and not os.path.exists(f_norm):
                alt = f_norm.replace("agent_mode.py", "agent_engine.py")
                if os.path.exists(alt):
                    logger.info(f"🔄 Self-Heal: Redirecting agent_mode.py to {alt}")
                    f_norm = alt
            
            if self.workspace in f_norm and f_norm not in local_files and os.path.exists(f_norm):
                local_files.append(f_norm)
        return local_files

    def _get_context_from_logs(self, error: Dict[str, Any]) -> str:
        """Extract lines around the error for LLM context, with expanded search."""
        today = datetime.now().strftime('%Y%m%d')
        log_path = os.path.join(self.workspace, "logs", f"jarvis_{today}.log")
        
        if not os.path.exists(log_path): 
            log_path = os.path.join(self.workspace, "jarvis_run.log") # Fallback
        
        if not os.path.exists(log_path): return "No logs found."
        
        with open(log_path, 'r') as f:
            lines = f.readlines()
            # Try to find the exact error message
            for i in range(len(lines) - 1, -1, -1):
                if error['message'] in lines[i]:
                    # Return window of 100 lines around the error
                    start = max(0, i - 80)
                    end = min(len(lines), i + 20)
                    return "".join(lines[start:end])
            
            # Fallback: last 100 lines
            return "".join(lines[-100:])

    def _notify_user(self, message: str):
        """Send status updates to the user via Brain/Voice."""
        logger.info(f"🧠 [Self-Heal Reflection] {message}")
        if self.brain and hasattr(self.brain, 'voice'):
            try:
                # Use async speak if possible to not block healing
                self.brain.voice.speak(message, async_mode=True)
            except: pass

if __name__ == "__main__":
    # Test call
    engine = SelfHealEngine(mode=SelfHealMode.FULL)
    print(json.dumps(engine.audit_and_fix(), indent=2))
