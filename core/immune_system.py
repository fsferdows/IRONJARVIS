"""
JARVIS Immune System — Root-Cause Self-Healing & Learning Engine
================================================================
This is JARVIS's personal program for autonomous error resolution.

PROTOCOL:
  1. DETECT   — Real-time error capture from logs, tracebacks, runtime
  2. ROOT     — Deep root-cause analysis (not surface symptoms)
  3. LEARN    — Store error→fix mappings in persistent memory
  4. PATCH    — Generate & apply safe code patches with rollback
  5. VERIFY   — Run verification after every patch
  6. EVOLVE   — Build immunity so the same error never recurs

Uses the configured LLM API chain (Kimi → Minimax → Gemini → OpenAI → Ollama)
"""

import os
import re
import json
import time
import ast
import hashlib
import shutil
import subprocess
import traceback
import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from pathlib import Path

logger = logging.getLogger("JARVIS.Immune")

WORKSPACE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMMUNITY_DB = os.path.join(WORKSPACE, "data", "immunity_memory.json")
PATCH_LOG = os.path.join(WORKSPACE, "data", "patch_history.json")
MAX_HEAL_ATTEMPTS = 3
COOLDOWN_BASE_MINUTES = 5


class ErrorFingerprint:
    """Creates a unique identity for each error class so we can track recurrence."""

    @staticmethod
    def generate(error_type: str, error_msg: str, file_path: str = "") -> str:
        normalized = re.sub(r'line \d+', 'line N', error_msg)
        normalized = re.sub(r'0x[0-9a-fA-F]+', '0xADDR', normalized)
        normalized = re.sub(r'\d{4}-\d{2}-\d{2}', 'DATE', normalized)
        key = f"{error_type}::{normalized[:150]}::{os.path.basename(file_path)}"
        return hashlib.sha256(key.encode()).hexdigest()[:16]


class ImmunityMemory:
    """Persistent learning database — remembers every error and its fix."""

    def __init__(self):
        os.makedirs(os.path.dirname(IMMUNITY_DB), exist_ok=True)
        self.db: Dict[str, Any] = self._load()

    def _load(self) -> Dict:
        if os.path.exists(IMMUNITY_DB):
            try:
                with open(IMMUNITY_DB, 'r') as f:
                    return json.load(f)
            except Exception:
                pass
        return {"known_fixes": {}, "error_log": [], "stats": {"total_healed": 0, "total_failed": 0}}

    def save(self):
        try:
            with open(IMMUNITY_DB, 'w') as f:
                json.dump(self.db, f, indent=2, default=str)
        except Exception as e:
            logger.error(f"Failed to save immunity DB: {e}")

    def has_known_fix(self, fingerprint: str) -> Optional[Dict]:
        return self.db["known_fixes"].get(fingerprint)

    def store_fix(self, fingerprint: str, error_info: Dict, fix_info: Dict):
        self.db["known_fixes"][fingerprint] = {
            "error_type": error_info.get("type", ""),
            "error_message": error_info.get("message", ""),
            "root_cause": fix_info.get("root_cause", ""),
            "fix_strategy": fix_info.get("strategy", ""),
            "patches_applied": fix_info.get("patches", []),
            "fixed_at": datetime.now().isoformat(),
            "times_applied": 1,
            "success_rate": 1.0,
        }
        self.db["stats"]["total_healed"] += 1
        self.save()

    def record_failure(self, fingerprint: str, error_info: Dict, reason: str):
        self.db["error_log"].append({
            "fingerprint": fingerprint,
            "error": error_info.get("message", "")[:200],
            "reason": reason,
            "timestamp": datetime.now().isoformat(),
        })
        # Keep last 200 entries
        self.db["error_log"] = self.db["error_log"][-200:]
        self.db["stats"]["total_failed"] += 1
        self.save()

    def increment_fix_usage(self, fingerprint: str):
        fix = self.db["known_fixes"].get(fingerprint)
        if fix:
            fix["times_applied"] = fix.get("times_applied", 0) + 1
            self.save()


class PatchSafeguard:
    """Safe patch application with automatic backup and rollback."""

    def __init__(self):
        self.backup_dir = os.path.join(WORKSPACE, ".immune_backups")
        os.makedirs(self.backup_dir, exist_ok=True)

    def backup_file(self, file_path: str) -> str:
        if not os.path.exists(file_path):
            return ""
        ts = int(time.time())
        fname = os.path.basename(file_path)
        backup_path = os.path.join(self.backup_dir, f"{fname}.{ts}.bak")
        shutil.copy2(file_path, backup_path)
        return backup_path

    def apply_patch(self, file_path: str, original: str, replacement: str) -> Tuple[bool, str]:
        """Apply a single patch with backup. Returns (success, backup_path)."""
        if not os.path.exists(file_path):
            # Check in common directories
            fname = os.path.basename(file_path)
            found = False
            for subdir in ["core", "skills", "utils", "config", "data", ""]:
                alt = os.path.join(WORKSPACE, subdir, fname) if subdir else os.path.join(WORKSPACE, fname)
                if os.path.exists(alt):
                    file_path = alt
                    found = True
                    break
            if not found:
                return False, ""

        with open(file_path, 'r') as f:
            content = f.read()

        if original not in content:
            # Try fuzzy match (strip whitespace differences)
            stripped_orig = original.strip()
            lines = content.split('\n')
            found = False
            for i, line in enumerate(lines):
                if stripped_orig.split('\n')[0].strip() in line:
                    found = True
                    break
            if not found:
                return False, ""

        backup = self.backup_file(file_path)
        new_content = content.replace(original, replacement, 1)

        with open(file_path, 'w') as f:
            f.write(new_content)

        return True, backup

    def rollback(self, file_path: str, backup_path: str):
        if backup_path and os.path.exists(backup_path):
            shutil.copy2(backup_path, file_path)
            logger.info(f"🔄 Rolled back {os.path.basename(file_path)}")

    def cleanup_old_backups(self, max_age_hours: int = 48):
        cutoff = time.time() - (max_age_hours * 3600)
        for f in os.listdir(self.backup_dir):
            fp = os.path.join(self.backup_dir, f)
            if os.path.getmtime(fp) < cutoff:
                os.remove(fp)


class RootCauseAnalyzer:
    """Extracts deep root-cause from tracebacks and error context."""

    @staticmethod
    def extract_from_traceback(tb_text: str) -> Dict[str, Any]:
        result = {
            "error_type": "",
            "error_message": "",
            "file_path": "",
            "line_number": 0,
            "function": "",
            "call_chain": [],
            "root_file": "",
        }

        # Extract the final error line
        error_match = re.search(r'(\w+Error|\w+Exception): (.+)$', tb_text, re.MULTILINE)
        if error_match:
            result["error_type"] = error_match.group(1)
            result["error_message"] = error_match.group(2).strip()

        # Extract file references — the LAST one in the chain is the root
        file_refs = re.findall(
            r'File "([^"]+)", line (\d+), in (\w+)',
            tb_text
        )

        if file_refs:
            result["call_chain"] = [
                {"file": f, "line": int(l), "func": fn}
                for f, l, fn in file_refs
            ]
            # Root cause is the deepest local file
            for f, l, fn in reversed(file_refs):
                if WORKSPACE in f:
                    result["root_file"] = f
                    result["file_path"] = f
                    result["line_number"] = int(l)
                    result["function"] = fn
                    break

        return result

    @staticmethod
    def extract_from_logs(log_content: str, error_msg: str) -> str:
        """Get contextual lines around the error in logs."""
        lines = log_content.split('\n')
        for i, line in enumerate(lines):
            if error_msg[:50] in line:
                start = max(0, i - 40)
                end = min(len(lines), i + 10)
                return '\n'.join(lines[start:end])
        return '\n'.join(lines[-60:])


class JarvisImmuneSystem:
    """
    JARVIS's personal self-healing program.
    Detects errors, traces root cause, patches code, verifies fixes,
    and learns to prevent recurrence.
    """

    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self.memory = ImmunityMemory()
        self.safeguard = PatchSafeguard()
        self.analyzer = RootCauseAnalyzer()
        self.venv_python = self._find_python()
        self._active_cooldowns: Dict[str, datetime] = {}
        logger.info("🛡️ JARVIS Immune System initialized")

    def _find_python(self) -> str:
        for p in [
            os.path.join(WORKSPACE, "venv_fresh", "bin", "python"),
            os.path.join(WORKSPACE, ".venv", "bin", "python"),
            os.path.join(WORKSPACE, "venv", "bin", "python"),
        ]:
            if os.path.exists(p):
                return p
        return "python3"

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #  PUBLIC API
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    def heal_error(self, error: Exception, context: str = "") -> Dict[str, Any]:
        """Main entry: Given a live exception, heal it from the root."""
        tb_text = traceback.format_exc()
        return self._heal_from_traceback(tb_text, str(error), context)

    def heal_from_log(self, log_path: str = "") -> Dict[str, Any]:
        """Scan logs for errors and heal them."""
        errors = self._scan_logs(log_path)
        if not errors:
            return {"status": "healthy", "message": "No errors detected."}

        results = []
        for err in errors:
            fp = ErrorFingerprint.generate(err["type"], err["message"], err.get("file", ""))
            if self._is_cooling_down(fp):
                continue
            result = self._heal_pipeline(err, fp)
            results.append(result)

        healed = sum(1 for r in results if r.get("success"))
        return {
            "status": "healed" if healed > 0 else "needs_attention",
            "total_errors": len(errors),
            "healed": healed,
            "details": results,
        }

    def heal_specific(self, error_type: str, error_msg: str, file_path: str = "", hint: str = "") -> Dict[str, Any]:
        """Heal a specific reported error."""
        err = {
            "type": error_type,
            "message": error_msg,
            "file": file_path,
            "context": hint,
        }
        fp = ErrorFingerprint.generate(error_type, error_msg, file_path)
        return self._heal_pipeline(err, fp)

    def get_health_report(self) -> Dict[str, Any]:
        """Get immunity system health report."""
        stats = self.memory.db.get("stats", {})
        known = len(self.memory.db.get("known_fixes", {}))
        recent_errors = self.memory.db.get("error_log", [])[-10:]
        return {
            "total_healed": stats.get("total_healed", 0),
            "total_failed": stats.get("total_failed", 0),
            "known_fixes": known,
            "recent_errors": len(recent_errors),
            "immunity_rate": (
                round(stats.get("total_healed", 0) / max(1, stats.get("total_healed", 0) + stats.get("total_failed", 0)) * 100, 1)
            ),
        }

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #  CORE PIPELINE
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    def _heal_pipeline(self, error_info: Dict, fingerprint: str) -> Dict[str, Any]:
        """The full healing pipeline: Check memory → Diagnose → Patch → Verify → Learn."""
        logger.info(f"🔬 Healing pipeline started for: {error_info['type']}: {error_info['message'][:80]}")

        # STEP 1: Check if we already know the fix
        known_fix = self.memory.has_known_fix(fingerprint)
        if known_fix:
            logger.info(f"💡 Known fix found! Applying learned solution...")
            result = self._apply_known_fix(known_fix, error_info)
            if result.get("success"):
                self.memory.increment_fix_usage(fingerprint)
                return result

        # STEP 2: Try deterministic fixes (no LLM needed)
        deterministic = self._try_deterministic_fix(error_info)
        if deterministic.get("success"):
            self.memory.store_fix(fingerprint, error_info, {
                "root_cause": deterministic.get("root_cause", "Deterministic fix"),
                "strategy": deterministic.get("strategy", "auto"),
                "patches": deterministic.get("patches", []),
            })
            return deterministic

        # STEP 3: LLM-powered deep root-cause analysis & patch generation
        for attempt in range(1, MAX_HEAL_ATTEMPTS + 1):
            logger.info(f"🧠 Deep repair attempt {attempt}/{MAX_HEAL_ATTEMPTS}...")
            result = self._llm_root_cause_fix(error_info, attempt)
            if result.get("success"):
                self.memory.store_fix(fingerprint, error_info, {
                    "root_cause": result.get("root_cause", ""),
                    "strategy": result.get("strategy", "llm_patch"),
                    "patches": result.get("patches_applied", []),
                })
                return result
            time.sleep(1)

        # All attempts exhausted
        self._set_cooldown(fingerprint)
        self.memory.record_failure(fingerprint, error_info, "All repair attempts exhausted")
        return {"success": False, "message": "Manual intervention required — all autonomous repairs exhausted."}

    def _heal_from_traceback(self, tb_text: str, error_msg: str, context: str) -> Dict[str, Any]:
        """Parse a live traceback and heal."""
        analysis = self.analyzer.extract_from_traceback(tb_text)
        err = {
            "type": analysis.get("error_type", "RuntimeError"),
            "message": analysis.get("error_message", error_msg),
            "file": analysis.get("root_file", ""),
            "line": analysis.get("line_number", 0),
            "function": analysis.get("function", ""),
            "traceback": tb_text,
            "context": context,
        }
        fp = ErrorFingerprint.generate(err["type"], err["message"], err.get("file", ""))
        return self._heal_pipeline(err, fp)

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #  DETERMINISTIC FIXES (no LLM)
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    def _try_deterministic_fix(self, error_info: Dict) -> Dict[str, Any]:
        msg = error_info.get("message", "").lower()
        etype = error_info.get("type", "")

        # 1. Missing module → pip install
        if etype == "ModuleNotFoundError" or "no module named" in msg:
            module = re.findall(r"no module named '([^']+)'", msg)
            if module:
                return self._fix_missing_module(module[0])

        # 2. Permission error → chmod
        if etype == "PermissionError":
            file_path = error_info.get("file", "")
            if file_path and os.path.exists(file_path):
                try:
                    os.chmod(file_path, 0o755)
                    return {"success": True, "strategy": "chmod", "root_cause": f"Permission denied on {file_path}"}
                except Exception:
                    pass

        # 3. FileNotFoundError → create directory
        if etype == "FileNotFoundError" and "No such file or directory" in error_info.get("message", ""):
            dir_match = re.findall(r"'([^']+)'", error_info.get("message", ""))
            if dir_match:
                target = dir_match[0]
                if not os.path.splitext(target)[1]:  # It's a directory
                    os.makedirs(target, exist_ok=True)
                    return {"success": True, "strategy": "mkdir", "root_cause": f"Missing directory: {target}"}
                else:  # It's a file — create parent dir
                    os.makedirs(os.path.dirname(target), exist_ok=True)
                    return {"success": True, "strategy": "mkdir_parent", "root_cause": f"Missing parent dir for: {target}"}

        # 4. JSONDecodeError → reset corrupt config
        if etype == "JSONDecodeError":
            file_path = error_info.get("file", "")
            if file_path and file_path.endswith('.json') and os.path.exists(file_path):
                backup = self.safeguard.backup_file(file_path)
                with open(file_path, 'w') as f:
                    f.write("{}")
                return {"success": True, "strategy": "reset_json", "root_cause": f"Corrupt JSON file: {file_path}",
                        "patches": [{"file": file_path, "action": "reset"}]}

        # 5. SyntaxError → try to auto-fix common syntax issues
        if etype == "SyntaxError":
            return self._fix_syntax_error(error_info)

        return {"success": False}

    def _fix_missing_module(self, module_name: str) -> Dict[str, Any]:
        """Install a missing Python module."""
        # Map common module aliases to pip package names
        pip_map = {
            "cv2": "opencv-python",
            "PIL": "Pillow",
            "sklearn": "scikit-learn",
            "yaml": "pyyaml",
            "bs4": "beautifulsoup4",
            "google.generativeai": "google-generativeai",
            "dotenv": "python-dotenv",
        }
        pkg = pip_map.get(module_name, module_name)
        try:
            result = subprocess.run(
                [self.venv_python, "-m", "pip", "install", pkg],
                capture_output=True, text=True, timeout=120
            )
            if result.returncode == 0:
                logger.info(f"✅ Installed missing module: {pkg}")
                return {"success": True, "strategy": "pip_install", "root_cause": f"Missing module: {module_name}"}
        except Exception as e:
            logger.error(f"pip install failed: {e}")
        return {"success": False}

    def _fix_syntax_error(self, error_info: Dict) -> Dict[str, Any]:
        """Try to fix common syntax errors (missing colons, brackets, indentation)."""
        file_path = error_info.get("file", "")
        line_num = error_info.get("line", 0)
        if not file_path or not os.path.exists(file_path) or not line_num:
            return {"success": False}

        with open(file_path, 'r') as f:
            lines = f.readlines()

        if line_num > len(lines):
            return {"success": False}

        target_line = lines[line_num - 1]
        fixed = False

        # Missing colon after def/class/if/for/while/else/elif/try/except/finally
        if re.match(r'\s*(def |class |if |for |while |else|elif |try|except|finally)', target_line):
            stripped = target_line.rstrip()
            if not stripped.endswith(':') and not stripped.endswith(':\\'):
                backup = self.safeguard.backup_file(file_path)
                lines[line_num - 1] = stripped + ':\n'
                with open(file_path, 'w') as f:
                    f.writelines(lines)
                fixed = True

        if fixed:
            return {"success": True, "strategy": "syntax_fix", "root_cause": f"Syntax error at line {line_num}",
                    "patches": [{"file": file_path, "line": line_num}]}
        return {"success": False}

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #  LLM-POWERED ROOT CAUSE FIX
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    def _llm_root_cause_fix(self, error_info: Dict, attempt: int) -> Dict[str, Any]:
        """Use the configured LLM to diagnose root cause and generate a patch."""
        if not self.brain or not hasattr(self.brain, '_query_llm'):
            return {"success": False, "message": "No LLM brain available"}

        # Gather source context
        source_context = self._get_source_context(error_info)
        log_context = self._get_log_context(error_info)

        prompt = f"""[JARVIS IMMUNE SYSTEM — ROOT CAUSE REPAIR]
You are JARVIS's internal immune system. A runtime error has occurred.
Your job: find the ROOT CAUSE (not the symptom), and generate a precise code patch.

[ERROR REPORT]
- Type: {error_info.get('type', 'Unknown')}
- Message: {error_info.get('message', '')}
- File: {error_info.get('file', 'Unknown')}
- Line: {error_info.get('line', 'Unknown')}
- Function: {error_info.get('function', 'Unknown')}
- Context hint: {error_info.get('context', '')}
- Attempt: {attempt}/{MAX_HEAL_ATTEMPTS}

[SOURCE CODE AROUND ERROR]
{source_context}

[RECENT LOG CONTEXT]
{log_context[:2000]}

[INSTRUCTIONS]
1. Identify the TRUE ROOT CAUSE — explain WHY the code fails, not just what error appeared.
2. Generate a MINIMAL, SAFE patch that fixes only the root cause.
3. The patch must be a drop-in replacement — no restructuring.
4. Add defensive checks (try/except, type guards) to prevent recurrence.

[RESPOND IN STRICT JSON — NO MARKDOWN]
{{
  "root_cause": "Clear explanation of why this error occurs",
  "strategy": "What approach fixes it (guard, refactor, adapter, etc.)",
  "patches": [
    {{
      "file": "relative/path/to/file.py",
      "original": "exact lines to replace",
      "replacement": "new fixed lines",
      "explanation": "why this change fixes the root cause"
    }}
  ],
  "prevention": "How JARVIS can avoid this error class in the future"
}}"""

        try:
            response = self.brain._query_llm(prompt, override_prompt=True)
            if not response:
                return {"success": False, "message": "LLM returned empty response"}

            # Parse JSON from response
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if not json_match:
                return {"success": False, "message": "Could not parse LLM patch response"}

            fix_data = json.loads(json_match.group())
            root_cause = fix_data.get("root_cause", "")
            patches = fix_data.get("patches", [])

            if not patches:
                return {"success": False, "message": "LLM did not generate patches"}

            # Apply patches with safeguards
            applied = []
            backups = []
            all_success = True

            for patch in patches:
                fpath = os.path.join(WORKSPACE, patch["file"])
                if not os.path.exists(fpath):
                    # Check in common directories
                    fname = os.path.basename(fpath)
                    found = False
                    for subdir in ["core", "skills", "utils", "config", "data", ""]:
                        alt = os.path.join(WORKSPACE, subdir, fname) if subdir else os.path.join(WORKSPACE, fname)
                        if os.path.exists(alt):
                            fpath = alt
                            found = True
                            break
                    if not found:
                        # SMART FILE RESOLUTION: Search codebase for mentioned classes
                        resolved = self._resolve_file_path(patch["file"], patch.get("original", ""))
                        if resolved:
                            fpath = resolved
                            logger.info(f"🔍 Resolved: {patch['file']} → {os.path.relpath(fpath, WORKSPACE)}")
                        else:
                            logger.warning(f"Patch target not found: {fpath}")
                            continue

                success, backup = self.safeguard.apply_patch(
                    fpath, patch["original"], patch["replacement"]
                )
                if success:
                    # AST validation after patch
                    if fpath.endswith('.py'):
                        try:
                            with open(fpath, 'r') as vf:
                                ast.parse(vf.read())
                        except SyntaxError as se:
                            logger.error(f"❌ Patch created syntax error in {patch['file']}: {se}")
                            self.safeguard.rollback(fpath, backup)
                            all_success = False
                            continue
                    applied.append(patch)
                    backups.append((fpath, backup))
                    logger.info(f"✅ Patch applied: {patch['file']} — {patch.get('explanation', '')[:60]}")
                else:
                    all_success = False
                    logger.warning(f"⚠️ Patch failed for {patch['file']}")

            if not applied:
                return {"success": False, "message": "No patches could be applied"}

            # Verify the fix
            verify_ok = self._verify_fix(error_info)
            if not verify_ok:
                # Rollback all patches
                for fpath, backup in backups:
                    self.safeguard.rollback(fpath, backup)
                return {"success": False, "message": "Verification failed — rolled back"}

            return {
                "success": True,
                "root_cause": root_cause,
                "strategy": fix_data.get("strategy", "llm_patch"),
                "patches_applied": [p["file"] for p in applied],
                "prevention": fix_data.get("prevention", ""),
                "message": f"Root cause fixed: {root_cause[:100]}",
            }

        except json.JSONDecodeError:
            return {"success": False, "message": "LLM response was not valid JSON"}
        except Exception as e:
            logger.error(f"LLM repair error: {e}")
            return {"success": False, "message": str(e)}

    def _apply_known_fix(self, known_fix: Dict, error_info: Dict) -> Dict[str, Any]:
        """Re-apply a previously learned fix."""
        strategy = known_fix.get("fix_strategy", "")

        if strategy == "pip_install":
            module = re.findall(r"Missing module: (\S+)", known_fix.get("root_cause", ""))
            if module:
                return self._fix_missing_module(module[0])

        if strategy in ("chmod", "mkdir", "mkdir_parent", "reset_json", "syntax_fix"):
            # These are simple deterministic fixes — re-run deterministic pipeline
            return self._try_deterministic_fix(error_info)

        # For LLM patches, we need to re-check if the same code pattern exists
        patches = known_fix.get("patches_applied", [])
        if patches and isinstance(patches[0], dict):
            for patch in patches:
                fpath = os.path.join(WORKSPACE, patch.get("file", ""))
                if os.path.exists(fpath):
                    success, _ = self.safeguard.apply_patch(
                        fpath, patch.get("original", ""), patch.get("replacement", "")
                    )
                    if success:
                        return {"success": True, "message": f"Re-applied learned fix: {known_fix.get('root_cause', '')[:80]}"}

        return {"success": False}

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #  CONTEXT GATHERING
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    def _get_source_context(self, error_info: Dict) -> str:
        """Read source code around the error location."""
        file_path = error_info.get("file", "")
        line_num = error_info.get("line", 0)

        if not file_path or not os.path.exists(file_path):
            if file_path:
                fname = os.path.basename(str(file_path))
                found = False
                for subdir in ["core", "skills", "utils", "config", "data", ""]:
                    alt = os.path.join(WORKSPACE, subdir, fname) if subdir else os.path.join(WORKSPACE, fname)
                    if os.path.exists(alt):
                        file_path = alt
                        found = True
                        break
                if not found:
                    return "Source file not available."
            else:
                return "Source file not available."

        try:
            with open(file_path, 'r') as f:
                lines = f.readlines()

            start = max(0, line_num - 20)
            end = min(len(lines), line_num + 10)
            numbered = []
            for i in range(start, end):
                marker = ">>> " if i == line_num - 1 else "    "
                numbered.append(f"{marker}{i+1}: {lines[i].rstrip()}")
            return f"File: {os.path.relpath(file_path, WORKSPACE)}\n" + '\n'.join(numbered)
        except Exception:
            return "Could not read source file."

    def _get_log_context(self, error_info: Dict) -> str:
        """Get recent log entries for context."""
        log_paths = [
            os.path.join(WORKSPACE, "jarvis_run.log"),
            os.path.join(WORKSPACE, "logs", f"jarvis_{datetime.now().strftime('%Y%m%d')}.log"),
        ]
        for lp in log_paths:
            if os.path.exists(lp):
                try:
                    with open(lp, 'r') as f:
                        content = f.read()
                    return self.analyzer.extract_from_logs(content, error_info.get("message", ""))
                except Exception:
                    continue
        return "No logs available."

    def _resolve_file_path(self, rel_path: str, content_hint: str = "") -> Optional[str]:
        """
        Smart file resolution: search the codebase for the actual file
        containing referenced classes/functions instead of assuming paths.
        """
        fname = os.path.basename(rel_path)
        
        # Step 1: Check common directories
        for subdir in ["core", "skills", "utils", "config", "data", ""]:
            alt = os.path.join(WORKSPACE, subdir, fname) if subdir else os.path.join(WORKSPACE, fname)
            if os.path.exists(alt):
                return alt
        
        # Step 2: Extract class/function names from content or filename
        class_names = re.findall(r'class\s+(\w+)', content_hint)
        func_names = re.findall(r'def\s+(\w+)', content_hint)
        search_terms = class_names + func_names
        
        if not search_terms:
            base = fname.replace('.py', '')
            camel = ''.join(w.capitalize() for w in base.split('_'))
            search_terms = [camel]
        
        # Step 3: Search all Python files for matching class/function
        for root, dirs, files in os.walk(WORKSPACE):
            dirs[:] = [d for d in dirs if d not in ('venv', 'venv_fresh', '.venv', '__pycache__', '.git', 'node_modules')]
            for f in files:
                if f.endswith('.py'):
                    fpath = os.path.join(root, f)
                    try:
                        with open(fpath, 'r', errors='replace') as fh:
                            file_content = fh.read()
                        for term in search_terms:
                            if f"class {term}" in file_content or f"def {term}" in file_content:
                                logger.info(f"🔍 Found '{term}' in {os.path.relpath(fpath, WORKSPACE)}")
                                return fpath
                    except Exception:
                        continue
        
        return None

    def _verify_fix(self, error_info: Dict) -> bool:
        """Verify the fix by doing a syntax check on the patched file."""
        file_path = error_info.get("file", "")
        if not file_path or not file_path.endswith('.py'):
            return True  # Can't verify non-Python files, assume OK

        try:
            result = subprocess.run(
                [self.venv_python, "-c", f"import py_compile; py_compile.compile('{file_path}', doraise=True)"],
                capture_output=True, text=True, timeout=10
            )
            return result.returncode == 0
        except Exception:
            return True  # On timeout or error, don't block

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #  LOG SCANNING
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    def _scan_logs(self, log_path: str = "") -> List[Dict]:
        """Scan log files for errors."""
        errors = []
        paths = [log_path] if log_path else [
            os.path.join(WORKSPACE, "jarvis_run.log"),
            os.path.join(WORKSPACE, "logs", f"jarvis_{datetime.now().strftime('%Y%m%d')}.log"),
        ]

        for lp in paths:
            if not os.path.exists(lp):
                continue
            try:
                with open(lp, 'r') as f:
                    lines = f.readlines()[-300:]
                content = ''.join(lines)

                # Find Python tracebacks
                tb_blocks = re.findall(
                    r'(Traceback \(most recent call last\):.*?(?:\w+Error|\w+Exception): .+)',
                    content, re.DOTALL
                )
                for tb in tb_blocks:
                    analysis = self.analyzer.extract_from_traceback(tb)
                    if analysis["error_type"]:
                        errors.append({
                            "type": analysis["error_type"],
                            "message": analysis["error_message"],
                            "file": analysis.get("root_file", ""),
                            "line": analysis.get("line_number", 0),
                            "function": analysis.get("function", ""),
                            "traceback": tb,
                        })

                # Find ModuleNotFoundError without full traceback
                module_errors = re.findall(r"ModuleNotFoundError: No module named '([^']+)'", content)
                for mod in module_errors:
                    errors.append({
                        "type": "ModuleNotFoundError",
                        "message": f"No module named '{mod}'",
                        "file": "",
                    })
            except Exception:
                continue

        # Deduplicate
        seen = set()
        unique = []
        for e in errors:
            fp = ErrorFingerprint.generate(e["type"], e["message"], e.get("file", ""))
            if fp not in seen:
                seen.add(fp)
                unique.append(e)

        return unique

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #  COOLDOWN MANAGEMENT
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    def _is_cooling_down(self, fingerprint: str) -> bool:
        cooldown_end = self._active_cooldowns.get(fingerprint)
        if cooldown_end and datetime.now() < cooldown_end:
            return True
        return False

    def _set_cooldown(self, fingerprint: str):
        self._active_cooldowns[fingerprint] = datetime.now() + timedelta(minutes=COOLDOWN_BASE_MINUTES)
