"""
JARVIS Auto-Debug Engine — Intelligent Error Analysis & Resolution
===================================================================
Captures runtime exceptions, analyzes logs, identifies root causes,
proposes fixes, and sends patches to the self_patch_engine.

Pipeline:
  Exception → analyze_traceback() → find_bug_location()
  → generate_fix() → validate_patch() → apply via SelfPatchEngine
"""

import os
import sys
import re
import ast
import json
import traceback
import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from collections import defaultdict

WORKSPACE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

logger = logging.getLogger("DebugEngine")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  ERROR ANALYSIS RECORD
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class BugReport:
    """Structured representation of a detected bug."""
    def __init__(self):
        self.error_type: str = ""
        self.error_message: str = ""
        self.file_path: str = ""
        self.line_number: int = 0
        self.function_name: str = ""
        self.code_context: str = ""
        self.root_cause: str = ""
        self.category: str = ""  # syntax, import, attribute, type, logic, runtime
        self.severity: str = "medium"  # low, medium, high, critical
        self.suggested_fix: str = ""
        self.confidence: float = 0.0
        self.timestamp = datetime.now()

    def to_dict(self) -> Dict:
        return {
            "error_type": self.error_type,
            "error_message": self.error_message,
            "file": self.file_path,
            "line": self.line_number,
            "function": self.function_name,
            "code_context": self.code_context[:500],
            "root_cause": self.root_cause,
            "category": self.category,
            "severity": self.severity,
            "suggested_fix": self.suggested_fix,
            "confidence": self.confidence,
            "timestamp": self.timestamp.isoformat(),
        }


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  DEBUG ENGINE
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class DebugEngine:
    """
    Intelligent auto-debugging system for JARVIS.
    Analyzes tracebacks, identifies root causes, generates fixes,
    and applies them through the self-patch engine.
    """

    # Known error patterns and their categories
    ERROR_PATTERNS = {
        r"SyntaxError": "syntax",
        r"IndentationError": "syntax",
        r"ImportError|ModuleNotFoundError": "import",
        r"AttributeError": "attribute",
        r"TypeError": "type",
        r"NameError": "name",
        r"KeyError": "key",
        r"IndexError": "index",
        r"ValueError": "value",
        r"FileNotFoundError": "file",
        r"ConnectionError|ConnectionRefusedError": "network",
        r"TimeoutError": "timeout",
        r"PermissionError": "permission",
        r"JSONDecodeError": "parsing",
        r"RuntimeError": "runtime",
        r"RecursionError": "recursion",
    }

    # Common fix templates for known issues
    FIX_TEMPLATES = {
        "import": {
            "ModuleNotFoundError": "Ensure the module is installed: pip install {module}",
            "ImportError": "Check import path and ensure module exists in sys.path",
        },
        "attribute": {
            "pattern": "Check if the object has the attribute using hasattr() or ensure proper initialization",
        },
        "key": {
            "pattern": "Use .get() method with a default value instead of direct key access",
        },
        "type": {
            "pattern": "Add type checking or conversion before the operation",
        },
        "file": {
            "pattern": "Ensure directory exists with os.makedirs(path, exist_ok=True) before file operations",
        },
    }

    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self.analysis_history: List[BugReport] = []
        self.known_fixes: Dict[str, str] = {}
        self.max_history = 100
        self._load_known_fixes()

    # ── Core Analysis Functions ──────────────────────────────────────

    def analyze_traceback(self, tb_string: str = None, exception: Exception = None) -> BugReport:
        """
        Analyze a traceback string or live exception and produce a BugReport.
        Extracts file, line, function, error type, and root cause.
        """
        report = BugReport()

        if exception:
            tb_string = "".join(traceback.format_exception(type(exception), exception, exception.__traceback__))
            report.error_type = type(exception).__name__
            report.error_message = str(exception)

        if not tb_string:
            tb_string = traceback.format_exc()

        # Parse traceback components
        self._extract_location(report, tb_string)
        self._categorize_error(report)
        self._assess_severity(report)

        # Extract code context
        if report.file_path and report.line_number:
            report.code_context = self._get_code_context(report.file_path, report.line_number)

        # Determine root cause
        report.root_cause = self._determine_root_cause(report, tb_string)

        self.analysis_history.append(report)
        return report

    def find_bug_location(self, tb_string: str) -> Dict[str, Any]:
        """
        Identify the exact file, line, and function where the bug originates.
        Filters to only JARVIS workspace files (not library code).
        """
        locations = []

        # Parse "File ... line ... in ..." patterns
        frame_pattern = r'File "([^"]+)", line (\d+), in (\S+)'
        matches = re.findall(frame_pattern, tb_string)

        for filepath, line, func in matches:
            # Only include files within JARVIS workspace
            if WORKSPACE in filepath:
                locations.append({
                    "file": filepath,
                    "line": int(line),
                    "function": func,
                    "relative_path": os.path.relpath(filepath, WORKSPACE),
                    "is_core": "/core/" in filepath,
                    "is_skill": "/skills/" in filepath,
                })

        # The last workspace-local frame is usually the bug origin
        bug_origin = locations[-1] if locations else None

        # Extract the error line
        error_line = ""
        lines = tb_string.strip().splitlines()
        if lines:
            error_line = lines[-1].strip()

        return {
            "origin": bug_origin,
            "call_chain": locations,
            "error_line": error_line,
            "depth": len(locations),
        }

    def generate_fix(self, report: BugReport) -> Dict[str, Any]:
        """
        Generate a fix for the identified bug.
        Uses pattern matching first, then LLM for complex cases.
        """
        fix_result = {
            "success": False,
            "fix_type": "none",
            "original": "",
            "replacement": "",
            "explanation": "",
        }

        # 1. Check known fixes cache
        fix_key = f"{report.error_type}:{report.file_path}:{report.line_number}"
        if fix_key in self.known_fixes:
            fix_result["success"] = True
            fix_result["fix_type"] = "cached"
            fix_result["explanation"] = self.known_fixes[fix_key]
            return fix_result

        # 2. Try pattern-based fix
        pattern_fix = self._pattern_based_fix(report)
        if pattern_fix:
            fix_result.update(pattern_fix)
            fix_result["fix_type"] = "pattern"
            return fix_result

        # 3. Use LLM for complex fixes
        llm_fix = self._llm_based_fix(report)
        if llm_fix:
            fix_result.update(llm_fix)
            fix_result["fix_type"] = "llm"
            return fix_result

        fix_result["explanation"] = f"Could not auto-generate fix for {report.error_type}"
        return fix_result

    def validate_patch(self, file_path: str, original: str, replacement: str) -> Dict[str, Any]:
        """
        Validate a proposed fix before applying it.
        Checks syntax, logic consistency, and potential side effects.
        """
        abs_path = file_path if os.path.isabs(file_path) else os.path.join(WORKSPACE, file_path)

        if not os.path.exists(abs_path):
            return {"valid": False, "error": f"File not found: {abs_path}"}

        try:
            with open(abs_path, "r", encoding="utf-8", errors="replace") as f:
                content = f.read()
        except Exception as e:
            return {"valid": False, "error": f"Cannot read file: {e}"}

        if original not in content:
            return {"valid": False, "error": "Original text not found in file"}

        # Generate patched content
        patched = content.replace(original, replacement, 1)

        # Syntax validation
        try:
            ast.parse(patched)
        except SyntaxError as e:
            return {
                "valid": False,
                "error": f"Patched code has syntax error at line {e.lineno}: {e.msg}",
            }

        # Check for obvious issues
        warnings = []
        if len(replacement) == 0:
            warnings.append("Replacement is empty — this deletes code")
        if "pass" in replacement and "pass" not in original:
            warnings.append("Added 'pass' statement — may suppress intended behavior")

        return {
            "valid": True,
            "warnings": warnings,
            "original_lines": original.count("\n") + 1,
            "replacement_lines": replacement.count("\n") + 1,
        }

    # ── Full Auto-Fix Pipeline ───────────────────────────────────────

    def analyze_and_fix(self, error_type: str = "", error_message: str = "",
                        traceback_str: str = "", module_name: str = "") -> Dict[str, Any]:
        """
        Complete pipeline: analyze → locate → generate fix → validate → apply.
        """
        # Build traceback if not provided
        if not traceback_str and error_type and error_message:
            traceback_str = f"{error_type}: {error_message}"

        # Step 1: Analyze
        report = self.analyze_traceback(traceback_str)
        if error_type:
            report.error_type = error_type
        if error_message:
            report.error_message = error_message

        # Step 2: Locate
        location = self.find_bug_location(traceback_str)
        if location.get("origin"):
            report.file_path = location["origin"]["file"]
            report.line_number = location["origin"]["line"]
            report.function_name = location["origin"]["function"]

        if not report.file_path:
            return {
                "success": False,
                "error": "Could not locate bug in JARVIS codebase",
                "report": report.to_dict(),
            }

        # Step 3: Generate fix
        fix = self.generate_fix(report)
        if not fix.get("success"):
            return {
                "success": False,
                "error": "Could not generate fix",
                "report": report.to_dict(),
                "fix_attempt": fix,
            }

        # Step 4: Validate
        if fix.get("original") and fix.get("replacement"):
            validation = self.validate_patch(report.file_path, fix["original"], fix["replacement"])
            if not validation.get("valid"):
                return {
                    "success": False,
                    "error": f"Fix validation failed: {validation.get('error')}",
                    "report": report.to_dict(),
                    "fix": fix,
                }

            # Step 5: Apply via self-patch engine
            try:
                from core.self_patch_engine import get_patch_engine
                patcher = get_patch_engine(brain_ref=self.brain)
                result = patcher.apply_patch(
                    report.file_path,
                    fix["original"],
                    fix["replacement"],
                    description=f"Debug fix: {report.error_type} in {os.path.basename(report.file_path)}",
                )
                return {
                    "success": result.get("success", False),
                    "report": report.to_dict(),
                    "fix": fix,
                    "patch_result": result,
                }
            except Exception as e:
                return {
                    "success": False,
                    "error": f"Patch application error: {e}",
                    "report": report.to_dict(),
                    "fix": fix,
                }

        return {
            "success": False,
            "error": "Fix generated without code changes",
            "report": report.to_dict(),
            "fix": fix,
        }

    def analyze_log_file(self, log_path: str = None) -> List[BugReport]:
        """Scan a log file for errors and analyze each one."""
        if not log_path:
            log_path = os.path.join(WORKSPACE, "logs", "jarvis.log")

        if not os.path.exists(log_path):
            return []

        reports = []
        try:
            with open(log_path, "r", encoding="utf-8", errors="replace") as f:
                content = f.read()

            # Find traceback blocks
            tb_pattern = r'Traceback \(most recent call last\):.*?(?=\n\n|\nTraceback|\Z)'
            tracebacks = re.findall(tb_pattern, content, re.DOTALL)

            for tb in tracebacks[-10:]:  # Last 10 tracebacks
                report = self.analyze_traceback(tb)
                reports.append(report)

        except Exception as e:
            logger.error(f"[DebugEngine] Error analyzing log: {e}")

        return reports

    # ── Internal Methods ─────────────────────────────────────────────

    def _extract_location(self, report: BugReport, tb_string: str):
        """Extract file, line, function from traceback."""
        # Find all frames
        frame_pattern = r'File "([^"]+)", line (\d+), in (\S+)'
        matches = re.findall(frame_pattern, tb_string)

        # Prefer JARVIS workspace files
        for filepath, line, func in reversed(matches):
            if WORKSPACE in filepath:
                report.file_path = filepath
                report.line_number = int(line)
                report.function_name = func
                break

        # If no workspace file found, use the last frame
        if not report.file_path and matches:
            filepath, line, func = matches[-1]
            report.file_path = filepath
            report.line_number = int(line)
            report.function_name = func

        # Extract error type and message from last line
        lines = tb_string.strip().splitlines()
        if lines:
            last_line = lines[-1].strip()
            if ":" in last_line:
                parts = last_line.split(":", 1)
                if not report.error_type:
                    report.error_type = parts[0].strip()
                if not report.error_message:
                    report.error_message = parts[1].strip() if len(parts) > 1 else ""

    def _categorize_error(self, report: BugReport):
        """Categorize the error type."""
        for pattern, category in self.ERROR_PATTERNS.items():
            if re.match(pattern, report.error_type):
                report.category = category
                return
        report.category = "runtime"

    def _assess_severity(self, report: BugReport):
        """Assess error severity based on type and location."""
        critical_files = ["brain.py", "jarvis.py", "nervous_system.py", "cns.py"]
        high_categories = ["syntax", "import", "recursion"]
        medium_categories = ["attribute", "type", "name", "key"]

        filename = os.path.basename(report.file_path) if report.file_path else ""

        if filename in critical_files:
            report.severity = "critical"
        elif report.category in high_categories:
            report.severity = "high"
        elif report.category in medium_categories:
            report.severity = "medium"
        else:
            report.severity = "low"

    def _get_code_context(self, file_path: str, line_number: int, window: int = 5) -> str:
        """Get code context around the error line."""
        try:
            with open(file_path, "r", encoding="utf-8", errors="replace") as f:
                lines = f.readlines()

            start = max(0, line_number - window - 1)
            end = min(len(lines), line_number + window)

            context_lines = []
            for i in range(start, end):
                marker = ">>>" if i == line_number - 1 else "   "
                context_lines.append(f"{marker} {i+1:4d} | {lines[i].rstrip()}")

            return "\n".join(context_lines)
        except Exception:
            return ""

    def _determine_root_cause(self, report: BugReport, tb_string: str) -> str:
        """Determine the likely root cause based on error patterns."""
        causes = {
            "syntax": "Code has a syntax error — likely a typo, missing colon/bracket, or indentation issue",
            "import": f"Missing or misconfigured import — module '{report.error_message.split(' ')[-1] if report.error_message else 'unknown'}' not available",
            "attribute": f"Object doesn't have the expected attribute — check object initialization or type",
            "type": "Type mismatch in operation — check argument types match expected signature",
            "name": f"Variable or function '{report.error_message.split(' ')[1].strip(chr(39)) if report.error_message and len(report.error_message.split(' ')) > 1 else 'unknown'}' not defined in this scope",
            "key": "Dictionary key doesn't exist — use .get() with default or check key existence first",
            "index": "List/tuple index out of range — check data length before accessing",
            "file": "File or directory doesn't exist — ensure path is correct and parent directories exist",
            "network": "Network connection failed — check if service is running and reachable",
            "timeout": "Operation timed out — service may be overloaded or unreachable",
            "permission": "Insufficient permissions — check file/directory permissions",
            "parsing": "Data parsing error — input data format doesn't match expected format",
            "recursion": "Infinite recursion detected — check for circular calls",
        }
        return causes.get(report.category, f"Runtime error: {report.error_type}")

    def _pattern_based_fix(self, report: BugReport) -> Optional[Dict]:
        """Generate a fix using known patterns (no LLM needed)."""
        if not report.file_path or not report.line_number:
            return None

        try:
            with open(report.file_path, "r", encoding="utf-8", errors="replace") as f:
                lines = f.readlines()
        except Exception:
            return None

        if report.line_number > len(lines):
            return None

        error_line = lines[report.line_number - 1]

        # Fix: KeyError → use .get()
        if report.category == "key":
            key_match = re.search(r'\[(["\'])(.*?)\1\]', error_line)
            if key_match:
                key = key_match.group(2)
                original = error_line.rstrip()
                # Transform dict["key"] → dict.get("key", None)
                obj = error_line[:key_match.start()].rstrip()
                replacement = f'{obj}.get("{key}", None)'
                if "=" in error_line:
                    prefix = error_line[:error_line.index("=") + 1]
                    replacement = f'{prefix} {obj.strip()}.get("{key}", None)'
                return {
                    "success": True,
                    "original": original,
                    "replacement": replacement.rstrip(),
                    "explanation": f"Changed direct key access to .get() with default for safety",
                }

        # Fix: FileNotFoundError → add os.makedirs
        if report.category == "file" and "No such file or directory" in report.error_message:
            # Add makedirs before the file operation
            indent = len(error_line) - len(error_line.lstrip())
            indent_str = " " * indent
            original = error_line.rstrip()
            # Extract path from error or line
            path_match = re.search(r'["\']([^"\']+)["\']', error_line)
            if path_match:
                path_expr = path_match.group(0)
                replacement = f"{indent_str}os.makedirs(os.path.dirname({path_expr}), exist_ok=True)\n{original}"
                return {
                    "success": True,
                    "original": original,
                    "replacement": replacement,
                    "explanation": "Added os.makedirs to ensure parent directory exists",
                }

        # Fix: ImportError → try/except
        if report.category == "import":
            original = error_line.rstrip()
            indent = len(error_line) - len(error_line.lstrip())
            indent_str = " " * indent
            module_name = report.error_message.split("'")[1] if "'" in report.error_message else "module"
            replacement = f"{indent_str}try:\n{indent_str}    {original.strip()}\n{indent_str}except ImportError:\n{indent_str}    {module_name} = None\n{indent_str}    logger.warning('Optional module {module_name} not available')"
            return {
                "success": True,
                "original": original,
                "replacement": replacement,
                "explanation": f"Wrapped '{module_name}' import in try/except for graceful fallback",
            }

        return None

    def _llm_based_fix(self, report: BugReport) -> Optional[Dict]:
        """Use LLM to generate a fix for complex issues."""
        if not report.file_path or not report.code_context:
            return None

        prompt = f"""You are an expert Python debugger. Analyze this error and generate a minimal fix.

ERROR TYPE: {report.error_type}
ERROR MESSAGE: {report.error_message}
FILE: {os.path.basename(report.file_path)}
LINE: {report.line_number}
CATEGORY: {report.category}
ROOT CAUSE: {report.root_cause}

CODE CONTEXT:
{report.code_context}

Generate a fix as JSON:
{{
  "original": "exact broken line(s) from the code",
  "replacement": "fixed line(s)",
  "explanation": "what the fix does"
}}

Rules: The "original" must be an EXACT copy from the code context. Make minimal changes."""

        response = self._call_llm(prompt)
        if not response:
            return None

        try:
            json_match = re.search(r'\{[^{}]*"original"[^{}]*\}', response, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
                if data.get("original") and data.get("replacement"):
                    data["success"] = True
                    return data
        except (json.JSONDecodeError, AttributeError):
            pass

        return None

    def _call_llm(self, prompt: str) -> Optional[str]:
        """Call LLM via brain or directly."""
        if self.brain and hasattr(self.brain, "ask_ollama"):
            try:
                return self.brain.ask_ollama(prompt)
            except Exception:
                pass

        try:
            import requests
            ollama_host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
            model = os.getenv("JARVIS_MODEL", "llama3")
            resp = requests.post(
                f"{ollama_host}/api/generate",
                json={"model": model, "prompt": prompt, "stream": False},
                timeout=120,
            )
            if resp.status_code == 200:
                return resp.json().get("response", "")
        except Exception:
            pass

        return None

    def _load_known_fixes(self):
        """Load cached known fixes."""
        fix_path = os.path.join(WORKSPACE, "data", "known_fixes.json")
        try:
            if os.path.exists(fix_path):
                with open(fix_path, "r") as f:
                    self.known_fixes = json.load(f)
        except Exception:
            self.known_fixes = {}

    def get_stats(self) -> Dict[str, Any]:
        """Get debug engine statistics."""
        categories = defaultdict(int)
        severities = defaultdict(int)
        for r in self.analysis_history:
            categories[r.category] += 1
            severities[r.severity] += 1

        return {
            "total_analyses": len(self.analysis_history),
            "by_category": dict(categories),
            "by_severity": dict(severities),
            "known_fixes": len(self.known_fixes),
        }


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  SINGLETON
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

_debug_engine: Optional[DebugEngine] = None

def get_debug_engine(brain_ref=None) -> DebugEngine:
    global _debug_engine
    if _debug_engine is None:
        _debug_engine = DebugEngine(brain_ref=brain_ref)
    elif brain_ref and not _debug_engine.brain:
        _debug_engine.brain = brain_ref
    return _debug_engine
