"""
JARVIS Action Validator — Execution Safety Layer
=================================================
Validates and sanitizes actions BEFORE they execute.
Prevents hallucinated commands, invalid pip packages,
malformed URLs, and unauthorized system modifications.

Compatible with Python 3.9.
"""

import re
import sys
import logging
from typing import Dict, Any, Optional, List, Tuple
from urllib.parse import urlparse

logger = logging.getLogger("JARVIS.ActionValidator")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  ALLOWED ACTION REGISTRY
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ALLOWED_ACTIONS = {
    # Package management
    "pip_install", "install_package", "update_modules",

    # Browser / Search
    "browser_search", "browser_navigate", "browser_url", "open_browser_url",
    "browser_summarize", "browser_screenshot",

    # File operations
    "file_read", "file_write", "file_list",
    "file_delete", "file_create",
    "file_search", "file_prepare_send", "file_get_latest",

    # Code execution
    "run_python", "system_execute", "shell", "run_shell",
    "terminal_command", "autonomous_shell",

    # Communication
    "telegram_send", "whatsapp_send", "email_send", "social_post_messenger",
    "social_post_facebook", "social_post_twitter", "social_post_linkedin", 
    "social_post_instagram", "social_get_status", "social_post_all",

    # System control
    "system_open_app", "system_close_app", "system_type_text", "system_perform_task",
    "system_scroll", "system_scroll_up", "system_scroll_down", "sync_gateway_tokens",

    # Agent actions
    "open_app", "quit_app", "type_text", "key_press",
    "click", "applescript",

    # Code generation & deployment
    "code_generate", "code_generate_deploy", "code_update_deploy",

    # LLM
    "llm_query", "respond_text", "analyze",

    # Memory
    "store_memory", "kb_query", "knowledge_ask", "knowledge_add_fact",

    # Media
    "volume_up", "volume_down", "volume_set", "volume_mute",
    "media_play", "media_pause", "media_next",

    # Lifestyle
    "lifestyle_kb_add", "lifestyle_kb_save", "lifestyle_tell_joke",
    "lifestyle_play_game", "lifestyle_handle_game_input", "lifestyle_play_rps",

    # Skills
    "self_evolve", "core_train", "adaptive_learning",
    "develop_skill", "moltbot_agent",

    # Executive
    "executive_action",

    # OpenClaw
    "openclaw_agent",

    # Telegram site editor
    "telegram_site_edit",
    
    # Critical Auto-Ops
    "self_heal", "immune_system_scan", "system_repair", "set_mode", "soul_activate", "soul_deactivate",
}


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  PIP PACKAGE VALIDATION
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

# Valid pip package name: alphanumeric, -, _, .  (with optional version spec)
_VALID_PIP_RE = re.compile(
    r'^[a-zA-Z0-9]([a-zA-Z0-9._-]*[a-zA-Z0-9])?'
    r'(\[[\w,]+\])?'         # extras like pkg[extra]
    r'([><=!~]+[0-9.]+)?$'   # version spec
)

# Known dangerous/invalid pip "packages" (natural language fragments)
_PIP_BLOCKLIST_WORDS = {
    'on', 'so', 'that', 'he', 'she', 'it', 'can', 'the', 'and',
    'all', 'over', 'world', 'languages', 'understand', 'talk',
    'jarvis', 'install', 'please', 'for', 'me', 'my', 'this',
    'from', 'to', 'with', 'in', 'is', 'are', 'was', 'be',
    'not', 'but', 'or', 'an', 'a', 'of', 'at', 'by', 'as',
    'do', 'does', 'did', 'will', 'would', 'could', 'should',
    'have', 'has', 'had', 'been', 'being', 'very', 'really',
    'just', 'also', 'only', 'then', 'than', 'more', 'most',
    'into', 'their', 'your', 'our', 'them', 'they', 'we',
    'system', 'program', 'computer', 'thing', 'stuff',
}


def validate_pip_package(package_str: str) -> Tuple[bool, str]:
    """
    Validate that a string is a legitimate pip package name.
    
    Returns (is_valid, cleaned_package_or_error_message).
    
    Blocks:
      - Natural language phrases masquerading as packages
      - Strings with spaces (not valid package names)
      - Common English words
      - Empty/whitespace strings
    """
    pkg = package_str.strip()
    
    if not pkg:
        return False, "Empty package name"
    
    # Block anything with multiple words (natural language)
    words = pkg.split()
    if len(words) > 3:
        return False, f"'{pkg}' looks like a sentence, not a package name"
    
    # If multiple words, check if they're all real words (not package name)
    if len(words) > 1:
        natural_language_words = sum(1 for w in words if w.lower() in _PIP_BLOCKLIST_WORDS)
        if natural_language_words >= 2:
            return False, f"'{pkg}' contains natural language, not a valid package"
    
    # Single word: check against blocklist
    if len(words) == 1 and pkg.lower() in _PIP_BLOCKLIST_WORDS:
        return False, f"'{pkg}' is a common word, not a pip package"
    
    # Check regex pattern
    # For multi-word, join with - (common convention)
    candidate = "-".join(words) if len(words) > 1 else pkg
    if not _VALID_PIP_RE.match(candidate):
        return False, f"'{candidate}' is not a valid package name format"
    
    return True, candidate


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  URL VALIDATION
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def validate_url(url: str) -> Tuple[bool, str]:
    """
    Validate that a string is a properly-formed URL.
    Returns (is_valid, cleaned_url_or_error_message).
    """
    url = url.strip()
    if not url:
        return False, "Empty URL"
    
    # Auto-add scheme if missing
    if not url.startswith(('http://', 'https://', 'file://')):
        url = 'https://' + url
    
    try:
        parsed = urlparse(url)
        if not parsed.scheme or not parsed.netloc:
            return False, f"Invalid URL structure: '{url}'"
        # Must have a domain-like netloc
        if '.' not in parsed.netloc and 'localhost' not in parsed.netloc:
            return False, f"Invalid domain: '{parsed.netloc}'"
        return True, url
    except Exception:
        return False, f"Could not parse URL: '{url}'"


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  SHELL COMMAND VALIDATION
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

# Dangerous shell patterns
_DANGEROUS_SHELL_PATTERNS = [
    r'rm\s+-rf\s+/',         # rm -rf /
    r'sudo\s+rm',            # sudo rm
    r'mkfs\.',               # format disk
    r'dd\s+if=',             # disk destroy
    r':\(\)\{',              # fork bomb
    r'>\s*/dev/sd',          # overwrite disk
    r'chmod\s+-R\s+777\s+/', # open perms on root
]


def validate_shell_command(command: str) -> Tuple[bool, str]:
    """
    Validate a shell command is safe to execute.
    
    Returns (is_safe, sanitized_command_or_error).
    """
    cmd = command.strip()
    
    if not cmd:
        return False, "Empty command"
    
    # Check for dangerous patterns
    for pattern in _DANGEROUS_SHELL_PATTERNS:
        if re.search(pattern, cmd, re.IGNORECASE):
            return False, f"BLOCKED: Dangerous command pattern detected"
    
    # Fix pip commands to use venv Python
    if re.match(r'^pip\s+install\b', cmd):
        pkg_part = re.sub(r'^pip\s+install\s+', '', cmd).strip()
        is_valid, result = validate_pip_package(pkg_part)
        if is_valid:
            cmd = f"{sys.executable} -m pip install {result}"
        else:
            return False, f"Invalid pip install: {result}"
    
    return True, cmd


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  ACTION VALIDATOR (main entry point)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def validate_action(action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate an action before execution.
    
    Returns:
      {
        "allowed": True/False,
        "action": str,          # sanitized action type
        "params": dict,         # sanitized params
        "reason": str           # why blocked (if allowed=False)
      }
    """
    if not isinstance(params, dict):
        params = {}
    
    action = str(action_type).strip().lower()
    
    # Check if action is in allowed list
    if action not in ALLOWED_ACTIONS:
        logger.warning(f"🚫 Action BLOCKED: '{action}' not in allowed registry")
        return {
            "allowed": False,
            "action": action,
            "params": params,
            "reason": f"Unknown action '{action}' is not in the allowed actions list"
        }
    
    # Action-specific validation
    if action in ("pip_install", "install_package"):
        pkg = params.get("package", "")
        is_valid, result = validate_pip_package(pkg)
        if not is_valid:
            return {"allowed": False, "action": action, "params": params, "reason": result}
        params["package"] = result
    
    elif action in ("browser_url", "browser_navigate"):
        url = params.get("url", "")
        is_valid, result = validate_url(url)
        if not is_valid:
            return {"allowed": False, "action": action, "params": params, "reason": result}
        params["url"] = result
    
    elif action in ("system_execute", "shell", "autonomous_shell"):
        cmd = params.get("command", "")
        is_safe, result = validate_shell_command(cmd)
        if not is_safe:
            return {"allowed": False, "action": action, "params": params, "reason": result}
        params["command"] = result
    
    elif action == "telegram_send":
        # Validate message is not empty
        msg = params.get("message", "")
        if not msg or not str(msg).strip():
            return {"allowed": False, "action": action, "params": params, "reason": "Empty telegram message"}
    
    return {
        "allowed": True,
        "action": action,
        "params": params,
        "reason": "OK"
    }
