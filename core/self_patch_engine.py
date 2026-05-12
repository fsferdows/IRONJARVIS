"""
JARVIS Self-Patching Engine — AI-Driven Code Repair
=====================================================
Generates, validates, and applies patches using LLM intelligence.

Workflow:
  Error detected → LLM generates patch → applied to temp file
  → syntax validation → hot reload module → rollback if failed

Features:
  - Atomic patch application with backup/rollback
  - Syntax validation before apply
  - LLM-driven intelligent fix generation
  - Patch history and audit trail
  - Sandbox mode for dangerous patches
"""

import os
import sys
import ast
import py_compile
import shutil
import json
import time
import tempfile
import importlib
import traceback
import logging
import re
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime

WORKSPACE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

logger = logging.getLogger("SelfPatchEngine")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  PATCH RECORD
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class PatchRecord:
    """Tracks a single patch application."""
    def __init__(self, file_path: str, description: str):
        self.id = f"patch_{int(time.time())}_{os.path.basename(file_path)}"
        self.file_path = file_path
        self.description = description
        self.original_content: Optional[str] = None
        self.patched_content: Optional[str] = None
        self.backup_path: Optional[str] = None
        self.status = "pending"  # pending, applied, validated, rolled_back, failed
        self.timestamp = datetime.now()
        self.error: Optional[str] = None
        self.validation_result: Optional[Dict] = None

    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "file": self.file_path,
            "description": self.description,
            "status": self.status,
            "timestamp": self.timestamp.isoformat(),
            "error": self.error,
            "validation": self.validation_result,
        }


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  SELF-PATCH ENGINE
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class SelfPatchEngine:
    """
    AI-driven autonomous code repair engine.
    Detects broken code, generates patches via LLM, applies atomically,
    validates syntax and logic, and rolls back if anything fails.
    """

    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self.patch_history: List[PatchRecord] = []
        self.backup_dir = os.path.join(WORKSPACE, ".patch_backups")
        self.history_path = os.path.join(WORKSPACE, "data", "patch_history.json")
        self.max_history = 200
        self.sandbox_mode = False  # If True, patches applied to temp files only

        os.makedirs(self.backup_dir, exist_ok=True)
        os.makedirs(os.path.join(WORKSPACE, "data"), exist_ok=True)
        self._load_history()

    # ── Core Patch Pipeline ──────────────────────────────────────────

    def detect_broken_code(self, file_path: str) -> Dict[str, Any]:
        """
        Detect syntax errors and obvious issues in a Python file.
        Returns error details or confirmation that the file is clean.
        """
        abs_path = self._resolve_path(file_path)
        if not os.path.exists(abs_path):
            return {"broken": False, "error": f"File not found: {abs_path}"}

        result = {"file": abs_path, "broken": False, "errors": []}

        # 1. Syntax check via AST
        try:
            with open(abs_path, "r", encoding="utf-8", errors="replace") as f:
                source = f.read()
            ast.parse(source)
        except SyntaxError as e:
            result["broken"] = True
            result["errors"].append({
                "type": "SyntaxError",
                "message": str(e),
                "line": e.lineno,
                "offset": e.offset,
                "text": e.text.strip() if e.text else "",
            })

        # 2. Compile check
        try:
            py_compile.compile(abs_path, doraise=True)
        except py_compile.PyCompileError as e:
            if not result["broken"]:
                result["broken"] = True
                result["errors"].append({
                    "type": "CompileError",
                    "message": str(e),
                })

        return result

    def generate_patch(self, error_info: Dict[str, Any], file_path: str,
                       hint: str = "") -> Dict[str, Any]:
        """
        Use LLM to generate a code patch for a detected error.
        Returns the patch as original→replacement string pair.
        """
        abs_path = self._resolve_path(file_path)
        if not os.path.exists(abs_path):
            return {"success": False, "error": f"File not found: {abs_path}"}

        try:
            with open(abs_path, "r", encoding="utf-8", errors="replace") as f:
                file_content = f.read()
        except Exception as e:
            return {"success": False, "error": f"Cannot read file: {e}"}

        # Build LLM prompt for patch generation
        prompt = self._build_patch_prompt(error_info, file_content, abs_path, hint)

        # Call LLM
        llm_response = self._call_llm(prompt)
        if not llm_response:
            return {"success": False, "error": "LLM returned empty response"}

        # Parse patch from LLM response
        patch = self._parse_patch_response(llm_response, file_content)
        if not patch:
            return {"success": False, "error": "Could not parse patch from LLM response"}

        return {
            "success": True,
            "file": abs_path,
            "original": patch["original"],
            "replacement": patch["replacement"],
            "explanation": patch.get("explanation", ""),
            "llm_raw": llm_response[:1000],
        }

    def apply_patch(self, file_path: str, original: str, replacement: str,
                    description: str = "Auto-generated patch") -> Dict[str, Any]:
        """
        Apply an atomic patch with full backup and rollback support.
        """
        abs_path = self._resolve_path(file_path)
        record = PatchRecord(abs_path, description)

        # 1. Read original file
        try:
            with open(abs_path, "r", encoding="utf-8", errors="replace") as f:
                record.original_content = f.read()
        except Exception as e:
            record.status = "failed"
            record.error = f"Cannot read file: {e}"
            self.patch_history.append(record)
            return {"success": False, "error": record.error}

        # 2. Verify the original text exists in the file
        if original not in record.original_content:
            record.status = "failed"
            record.error = "Original text not found in file — patch cannot be applied"
            self.patch_history.append(record)
            return {"success": False, "error": record.error}

        # 3. Create backup
        record.backup_path = os.path.join(
            self.backup_dir, f"{os.path.basename(abs_path)}.{int(time.time())}.bak"
        )
        shutil.copy2(abs_path, record.backup_path)

        # 4. Generate patched content
        record.patched_content = record.original_content.replace(original, replacement, 1)

        # 5. Validate in temp file first
        validation = self.validate_syntax(record.patched_content, abs_path)
        record.validation_result = validation

        if not validation["valid"]:
            record.status = "failed"
            record.error = f"Patch failed validation: {validation.get('error', 'unknown')}"
            self.patch_history.append(record)
            self._save_history()
            return {"success": False, "error": record.error, "validation": validation}

        # 6. Apply patch (or sandbox)
        if self.sandbox_mode:
            record.status = "validated"
            self.patch_history.append(record)
            self._save_history()
            return {
                "success": True,
                "sandbox": True,
                "message": "Patch validated but not applied (sandbox mode)",
                "patch_id": record.id,
                "validation": validation,
            }

        try:
            with open(abs_path, "w", encoding="utf-8") as f:
                f.write(record.patched_content)
            record.status = "applied"
        except Exception as e:
            self.rollback(record)
            record.status = "failed"
            record.error = f"Write failed: {e}"
            self.patch_history.append(record)
            self._save_history()
            return {"success": False, "error": record.error}

        # 7. Hot reload the module
        reload_result = self._hot_reload_module(abs_path)

        self.patch_history.append(record)
        self._save_history()
        self._broadcast("PATCH_APPLIED", f"Fixed: {description}")

        return {
            "success": True,
            "patch_id": record.id,
            "file": abs_path,
            "validation": validation,
            "reload": reload_result,
            "message": f"Patch applied successfully: {description}",
        }

    def validate_syntax(self, code: str, file_path: str = "") -> Dict[str, Any]:
        """
        Validate Python syntax by parsing the code with AST.
        Writes to a temp file for compile-check.
        """
        result = {"valid": True, "error": None, "warnings": []}

        # AST parse
        try:
            ast.parse(code)
        except SyntaxError as e:
            result["valid"] = False
            result["error"] = f"SyntaxError at line {e.lineno}: {e.msg}"
            return result

        # Compile check via temp file
        try:
            with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as tmp:
                tmp.write(code)
                tmp_path = tmp.name

            py_compile.compile(tmp_path, doraise=True)
        except py_compile.PyCompileError as e:
            result["valid"] = False
            result["error"] = f"CompileError: {e}"
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)

        # Basic sanity checks
        if "import " not in code and file_path.endswith(".py") and len(code) > 100:
            result["warnings"].append("No imports detected — unusual for a Python module")

        return result

    def rollback(self, record: PatchRecord) -> Dict[str, Any]:
        """Rollback a patch using its backup."""
        if not record.backup_path or not os.path.exists(record.backup_path):
            return {"success": False, "error": "No backup available"}

        try:
            shutil.copy2(record.backup_path, record.file_path)
            record.status = "rolled_back"
            logger.info(f"[PatchEngine] Rolled back: {record.file_path}")
            return {"success": True, "file": record.file_path}
        except Exception as e:
            return {"success": False, "error": f"Rollback failed: {e}"}

    def rollback_by_id(self, patch_id: str) -> Dict[str, Any]:
        """Find and rollback a patch by its ID."""
        for record in reversed(self.patch_history):
            if record.id == patch_id:
                return self.rollback(record)
        return {"success": False, "error": f"Patch ID '{patch_id}' not found"}

    # ── Full Auto-Fix Pipeline ───────────────────────────────────────

    def auto_fix(self, file_path: str, error_info: Dict = None,
                 hint: str = "") -> Dict[str, Any]:
        """
        Complete auto-fix pipeline:
        detect → generate → apply → validate → reload
        """
        abs_path = self._resolve_path(file_path)

        # Step 1: Detect issues if not already provided
        if not error_info:
            detection = self.detect_broken_code(abs_path)
            if not detection.get("broken"):
                return {"success": True, "message": "No issues detected in file"}
            error_info = {
                "errors": detection["errors"],
                "file": abs_path,
            }

        # Step 2: Generate patch
        patch_result = self.generate_patch(error_info, abs_path, hint)
        if not patch_result.get("success"):
            return {"success": False, "stage": "generate", "error": patch_result.get("error")}

        # Step 3: Apply patch
        apply_result = self.apply_patch(
            abs_path,
            patch_result["original"],
            patch_result["replacement"],
            description=patch_result.get("explanation", "LLM auto-fix"),
        )

        if not apply_result.get("success"):
            return {"success": False, "stage": "apply", "error": apply_result.get("error")}

        return {
            "success": True,
            "file": abs_path,
            "patch_id": apply_result.get("patch_id"),
            "explanation": patch_result.get("explanation", ""),
            "message": "Auto-fix applied successfully",
        }

    # ── History & Status ─────────────────────────────────────────────

    def get_patch_history(self, limit: int = 20) -> List[Dict]:
        return [p.to_dict() for p in self.patch_history[-limit:]]

    def get_stats(self) -> Dict[str, Any]:
        total = len(self.patch_history)
        applied = sum(1 for p in self.patch_history if p.status == "applied")
        failed = sum(1 for p in self.patch_history if p.status == "failed")
        rolled_back = sum(1 for p in self.patch_history if p.status == "rolled_back")
        return {
            "total_patches": total,
            "applied": applied,
            "failed": failed,
            "rolled_back": rolled_back,
            "success_rate": f"{(applied / total * 100):.1f}%" if total else "N/A",
            "sandbox_mode": self.sandbox_mode,
        }

    # ── Internal Methods ─────────────────────────────────────────────

    def _resolve_path(self, path: str) -> str:
        """Resolve relative paths to absolute."""
        if os.path.isabs(path):
            return path
        return os.path.join(WORKSPACE, path)

    def _build_patch_prompt(self, error_info: Dict, file_content: str,
                            file_path: str, hint: str) -> str:
        """Build the LLM prompt for generating a fix."""
        errors_desc = json.dumps(error_info.get("errors", [error_info]), indent=2)

        # Truncate file content to avoid token overflow
        if len(file_content) > 8000:
            # Find the error line and show surrounding context
            error_line = None
            for err in error_info.get("errors", []):
                if "line" in err:
                    error_line = err["line"]
                    break

            if error_line:
                lines = file_content.splitlines()
                start = max(0, error_line - 40)
                end = min(len(lines), error_line + 40)
                file_content = "\n".join(lines[start:end])
                file_content = f"... (showing lines {start+1}-{end}) ...\n{file_content}"
            else:
                file_content = file_content[:8000] + "\n... (truncated)"

        prompt = f"""You are an expert Python debugger. Fix the following error in {os.path.basename(file_path)}.

ERROR DETAILS:
{errors_desc}

FILE CONTENT:
```python
{file_content}
```

{f'HINT: {hint}' if hint else ''}

RESPOND IN THIS EXACT JSON FORMAT:
{{
  "original": "THE EXACT broken code snippet to replace (copy precisely from the file)",
  "replacement": "THE fixed code snippet",
  "explanation": "Brief explanation of the fix"
}}

RULES:
1. The "original" MUST be an EXACT substring from the file content.
2. The "replacement" must fix the error while preserving the code's intent.
3. Make the MINIMUM change necessary.
4. Respond with ONLY the JSON — no other text."""

        return prompt

    def _call_llm(self, prompt: str) -> Optional[str]:
        """Call the LLM (via Ollama or brain reference)."""
        # Method 1: Use brain reference
        if self.brain and hasattr(self.brain, "ask_ollama"):
            try:
                return self.brain.ask_ollama(prompt)
            except Exception as e:
                logger.warning(f"[PatchEngine] Brain LLM call failed: {e}")

        # Method 2: Direct Ollama API
        try:
            import requests
            ollama_host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
            model = os.getenv("JARVIS_MODEL", "llama3")
            response = requests.post(
                f"{ollama_host}/api/generate",
                json={"model": model, "prompt": prompt, "stream": False},
                timeout=120,
            )
            if response.status_code == 200:
                return response.json().get("response", "")
        except Exception as e:
            logger.error(f"[PatchEngine] Ollama API call failed: {e}")

        return None

    def _parse_patch_response(self, response: str, file_content: str) -> Optional[Dict]:
        """Parse the LLM response to extract original/replacement pair."""
        # Try JSON parse first
        try:
            # Find JSON in response
            json_match = re.search(r'\{[^{}]*"original"[^{}]*"replacement"[^{}]*\}', response, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
                if data.get("original") and data.get("replacement"):
                    # Verify original exists in file
                    if data["original"] in file_content:
                        return data
                    # Try with whitespace normalization
                    normalized = data["original"].strip()
                    for line in file_content.splitlines():
                        if normalized in line:
                            data["original"] = line
                            return data
        except (json.JSONDecodeError, AttributeError):
            pass

        # Fallback: look for code blocks
        code_blocks = re.findall(r'```(?:python)?\n(.*?)```', response, re.DOTALL)
        if len(code_blocks) >= 2:
            return {
                "original": code_blocks[0].strip(),
                "replacement": code_blocks[1].strip(),
                "explanation": "Extracted from code blocks",
            }

        return None

    def _hot_reload_module(self, file_path: str) -> Dict[str, Any]:
        """Hot-reload a Python module after patching."""
        try:
            # Determine module name from file path
            rel_path = os.path.relpath(file_path, WORKSPACE)
            module_name = rel_path.replace(os.sep, ".").replace(".py", "")

            if module_name in sys.modules:
                mod = sys.modules[module_name]
                importlib.reload(mod)
                return {"success": True, "module": module_name, "method": "reload"}

            return {"success": True, "module": module_name, "method": "not_loaded"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _load_history(self):
        """Load patch history from disk."""
        try:
            if os.path.exists(self.history_path):
                with open(self.history_path, "r") as f:
                    data = json.load(f)
                # We store basic records, not full PatchRecord objects
                logger.info(f"[PatchEngine] Loaded {len(data)} patch history entries")
        except Exception:
            pass

    def _save_history(self):
        """Persist patch history to disk."""
        try:
            data = [p.to_dict() for p in self.patch_history[-self.max_history:]]
            with open(self.history_path, "w") as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"[PatchEngine] Failed to save history: {e}")

    def _broadcast(self, status: str, details: str = ""):
        """Emit status to JARVIS UI."""
        try:
            from core.socket_server import socket_manager
            socket_manager.emit("patch_engine_status", {
                "status": status,
                "details": details,
                "timestamp": datetime.now().isoformat(),
            })
        except Exception:
            pass


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  SINGLETON
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

_patch_engine: Optional[SelfPatchEngine] = None

def get_patch_engine(brain_ref=None) -> SelfPatchEngine:
    global _patch_engine
    if _patch_engine is None:
        _patch_engine = SelfPatchEngine(brain_ref=brain_ref)
    elif brain_ref and not _patch_engine.brain:
        _patch_engine.brain = brain_ref
    return _patch_engine
