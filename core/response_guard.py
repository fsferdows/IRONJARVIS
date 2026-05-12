"""
JARVIS Response Guard — LLM Output Validation & Normalization Layer
====================================================================
Centralizes all LLM response validation across the JARVIS system.
Ensures that no malformed LLM output (strings instead of dicts,
missing keys, None values, etc.) can crash core modules.

Compatible with Python 3.9.
"""

import json
import re
import sys
import logging
from typing import Any, Dict, List, Optional, Union

logger = logging.getLogger("JARVIS.ResponseGuard")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  STEP NORMALIZATION
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def normalize_steps(steps: Any) -> List[Dict[str, Any]]:
    """
    Convert any malformed steps array into a safe list of step dictionaries.

    Handles:
      - None or non-list inputs → empty list
      - str elements → wrapped into {"step": N, "reasoning": str, ...}
      - dict elements → missing keys filled with defaults
      - int/float/bool → cast to str and wrapped
      - Nested lists → flattened

    Each normalized step always contains:
      {
        "step": int,
        "reasoning": str,
        "action": str,
        "params": dict,
        "result": {"success": bool}
      }
    """
    if steps is None:
        return []
    if isinstance(steps, str):
        # Single string wrapped as a one-step list
        return [_make_step(1, steps)]
    if not isinstance(steps, list):
        return [_make_step(1, str(steps))]

    normalized = []
    for idx, s in enumerate(steps):
        step_num = idx + 1
        if isinstance(s, dict):
            normalized.append(_normalize_dict_step(s, step_num))
        elif isinstance(s, str):
            normalized.append(_make_step(step_num, s))
        elif isinstance(s, list):
            # Flatten nested lists
            for sub_idx, sub in enumerate(s):
                flat_num = len(normalized) + 1
                if isinstance(sub, dict):
                    normalized.append(_normalize_dict_step(sub, flat_num))
                else:
                    normalized.append(_make_step(flat_num, str(sub)))
        else:
            normalized.append(_make_step(step_num, str(s)))

    return normalized


def _make_step(step_num: int, reasoning: str) -> Dict[str, Any]:
    """Create a minimal valid step dict from a string."""
    return {
        "step": step_num,
        "reasoning": reasoning,
        "action": "",
        "params": {},
        "result": {"success": True},
    }


def _normalize_dict_step(s: Dict, step_num: int) -> Dict[str, Any]:
    """Ensure a dict step has all required keys with correct types."""
    safe = {}
    safe["step"] = s.get("step", step_num)
    if not isinstance(safe["step"], int):
        try:
            safe["step"] = int(safe["step"])
        except (ValueError, TypeError):
            safe["step"] = step_num

    safe["reasoning"] = str(s.get("reasoning", s.get("action", "")))
    safe["action"] = str(s.get("action", ""))
    safe["params"] = s.get("params", {}) if isinstance(s.get("params"), dict) else {}

    # Normalize result sub-dict
    result = s.get("result", {})
    if isinstance(result, dict):
        safe["result"] = {"success": bool(result.get("success", True))}
        # Preserve error/output if present
        if "error" in result:
            safe["result"]["error"] = str(result["error"])
        if "output" in result:
            safe["result"]["output"] = str(result["output"])[:500]
    elif isinstance(result, bool):
        safe["result"] = {"success": result}
    elif isinstance(result, str):
        safe["result"] = {"success": "fail" not in result.lower() and "error" not in result.lower()}
    else:
        safe["result"] = {"success": True}

    return safe


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  AGENT RESPONSE VALIDATION
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def validate_agent_response(response: Any) -> Dict[str, Any]:
    """
    Validate and normalize a full agent response.

    Guarantees the returned dict always contains:
      {
        "success": bool,
        "message": str,
        "steps": List[Dict],  # normalized
      }
    """
    if response is None:
        return {
            "success": False,
            "message": "Agent returned no response.",
            "steps": [],
        }

    if isinstance(response, str):
        return {
            "success": True,
            "message": response,
            "steps": [],
        }

    if not isinstance(response, dict):
        return {
            "success": False,
            "message": str(response),
            "steps": [],
        }

    # It's a dict — normalize it
    safe = {}
    safe["success"] = bool(response.get("success", False))
    safe["message"] = str(response.get("message", response.get("error", "")))
    safe["steps"] = normalize_steps(response.get("steps", []))

    # Preserve additional keys that downstream consumers might need
    for key in ("action_required", "emotion", "confidence", "results"):
        if key in response:
            safe[key] = response[key]

    return safe


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  LLM JSON OUTPUT PARSER
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def parse_llm_json(raw: Any) -> Optional[Dict[str, Any]]:
    """
    Safely extract a JSON dict from raw LLM output.

    Handles:
      - Already a dict → return as-is
      - JSON string → parse
      - Markdown-wrapped JSON → strip backticks and parse
      - Malformed JSON → attempt recovery
      - Total failure → return None
    """
    if isinstance(raw, dict):
        return raw

    if raw is None:
        return None

    text = str(raw).strip()

    # Strip markdown code fences
    text = re.sub(r'^```(?:json)?\s*', '', text, flags=re.MULTILINE)
    text = re.sub(r'```\s*$', '', text, flags=re.MULTILINE)
    text = text.strip()

    # Try direct JSON parse
    try:
        obj = json.loads(text)
        if isinstance(obj, dict):
            return obj
    except json.JSONDecodeError:
        pass

    # Try extracting JSON object from surrounding text
    json_match = re.search(r'\{.*\}', text, re.DOTALL)
    if json_match:
        try:
            obj = json.loads(json_match.group())
            if isinstance(obj, dict):
                return obj
        except json.JSONDecodeError:
            pass

        # Fallback: clean control characters and retry
        try:
            cleaned = re.sub(r'[\x00-\x1F\x7F]', '', json_match.group())
            obj = json.loads(cleaned)
            if isinstance(obj, dict):
                return obj
        except json.JSONDecodeError:
            pass

    return None


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  SAFE PIP COMMAND BUILDER
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def safe_pip_command(package: str) -> List[str]:
    """
    Build a pip install command that ALWAYS uses the current
    virtual environment's Python, never the system Python.

    Returns a list suitable for subprocess.run().
    """
    return [sys.executable, "-m", "pip", "install", package]


def safe_pip_command_str(package: str) -> str:
    """
    Build a pip install command string that uses the venv Python.
    For use in shell execution strings.
    """
    return f"{sys.executable} -m pip install {package}"


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  STEP REPORT FORMATTER
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def format_step_report(steps: List[Dict[str, Any]]) -> str:
    """
    Generate a concise step report from normalized steps.
    Shows action + short result, NOT verbose LLM reasoning.
    """
    safe_steps = normalize_steps(steps)
    if not safe_steps:
        return ""

    lines = []
    for s in safe_steps:
        result = s.get("result", {}) if isinstance(s.get("result"), dict) else {}
        success = result.get("success", False)
        icon = "✅" if success else "❌"
        step_num = s.get("step", "?")
        action = s.get("action", "?")
        # Show short output or error, not the verbose reasoning
        detail = ""
        if success:
            out = result.get("output", "")
            if out:
                detail = f" — {out[:60]}"
        else:
            err = result.get("error", "")
            if err:
                detail = f" — {err[:60]}"
        lines.append(f"  {icon} {action}{detail}")
    return "\n".join(lines)
