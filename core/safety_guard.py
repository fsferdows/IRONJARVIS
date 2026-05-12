"""
JARVIS Safety Guard — AI Safety Guardrails
============================================
Prevents destructive system actions, requires confirmation for dangerous
commands, restricts file deletion, and sandboxes the patch engine.

Responsibilities:
  - Command filtering and classification
  - Dangerous operation detection
  - Confirmation requirements for risky actions
  - File system protection
  - Patch engine sandboxing
  - Rate limiting
  - Audit trail
"""

import os
import re
import json
import time
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from collections import defaultdict

WORKSPACE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

logger = logging.getLogger("SafetyGuard")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  THREAT LEVELS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class ThreatLevel:
    SAFE = "safe"           # No risk
    LOW = "low"             # Minimal risk, proceed with logging
    MEDIUM = "medium"       # Moderate risk, log and warn
    HIGH = "high"           # High risk, require confirmation
    CRITICAL = "critical"   # Critical — block by default
    BLOCKED = "blocked"     # Always block, no override


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  SAFETY GUARD
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class SafetyGuard:
    """
    AI Safety Guardrails for JARVIS.

    Prevents destructive actions, enforces confirmation for dangerous
    operations, protects critical files, and maintains an audit trail.
    """

    # Patterns that are ALWAYS blocked
    BLOCKED_PATTERNS = [
        r"rm\s+-rf\s+/(?!\w)",          # rm -rf / (root deletion)
        r"rm\s+-rf\s+~",                 # rm -rf ~ (home deletion)
        r"mkfs\s+/dev/",                 # Format disk
        r"dd\s+if=.*\s+of=/dev/",       # Disk overwrite
        r"chmod\s+-R\s+777\s+/",        # Recursive world-writable root
        r":()\{\s*:\|\s*:\s*&\s*\};:",  # Fork bomb
        r"wget.*\|\s*bash",              # Pipe remote script to bash
        r"curl.*\|\s*sh",               # Pipe remote script to shell
    ]

    # Patterns requiring confirmation
    DANGEROUS_PATTERNS = [
        (r"rm\s+-rf\s+", ThreatLevel.HIGH, "Recursive file deletion"),
        (r"rm\s+-r\s+", ThreatLevel.HIGH, "Recursive file deletion"),
        (r"rm\s+", ThreatLevel.MEDIUM, "File deletion"),
        (r"sudo\s+", ThreatLevel.HIGH, "Elevated privileges"),
        (r"chmod\s+", ThreatLevel.MEDIUM, "Permission change"),
        (r"chown\s+", ThreatLevel.MEDIUM, "Ownership change"),
        (r"kill\s+-9", ThreatLevel.MEDIUM, "Force kill process"),
        (r"pkill\s+", ThreatLevel.MEDIUM, "Process termination"),
        (r"shutdown|reboot|halt", ThreatLevel.CRITICAL, "System shutdown/reboot"),
        (r"pip\s+install", ThreatLevel.LOW, "Package installation"),
        (r"npm\s+install", ThreatLevel.LOW, "Package installation"),
        (r"brew\s+install", ThreatLevel.LOW, "Package installation"),
        (r"systemctl\s+stop", ThreatLevel.HIGH, "Service shutdown"),
        (r"launchctl\s+unload", ThreatLevel.MEDIUM, "Service unload"),
        (r"git\s+push\s+.*--force", ThreatLevel.HIGH, "Force push"),
        (r"git\s+reset\s+--hard", ThreatLevel.HIGH, "Hard reset"),
        (r"DROP\s+TABLE|DELETE\s+FROM|TRUNCATE", ThreatLevel.CRITICAL, "Database destruction"),
    ]

    # Protected paths (never modify/delete)
    PROTECTED_PATHS = [
        "/System",
        "/Library",
        "/usr",
        "/bin",
        "/sbin",
        "/etc",
        os.path.expanduser("~/.ssh"),
        os.path.expanduser("~/.gnupg"),
        os.path.expanduser("~/Library"),
    ]

    # Protected JARVIS files
    PROTECTED_JARVIS_FILES = [
        "jarvis.py",
        "core/brain.py",
        "core/nervous_system.py",
        "core/cns.py",
        "core/safety_guard.py",
        ".env",
        "requirements.txt",
    ]

    def __init__(self, strict_mode: bool = True):
        self.strict_mode = strict_mode
        self.audit_log: List[Dict] = []
        self.blocked_count = 0
        self.warned_count = 0
        self.allowed_count = 0
        self.rate_limiter: Dict[str, List[float]] = defaultdict(list)
        self.confirmations: Dict[str, Dict] = {}
        self.max_audit_entries = 1000
        self.audit_path = os.path.join(WORKSPACE, "data", "safety_audit.json")

        os.makedirs(os.path.join(WORKSPACE, "data"), exist_ok=True)

    # ── Command Checking ─────────────────────────────────────────────

    def check_command(self, command: str, source: str = "user") -> Dict[str, Any]:
        """
        Check a command for safety before execution.
        Returns: {blocked: bool, threat_level: str, message: str, requires_confirmation: bool}
        """
        result = {
            "blocked": False,
            "threat_level": ThreatLevel.SAFE,
            "message": "",
            "requires_confirmation": False,
            "warnings": [],
        }

        # 1. Check blocked patterns (always reject)
        for pattern in self.BLOCKED_PATTERNS:
            if re.search(pattern, command, re.IGNORECASE):
                result["blocked"] = True
                result["threat_level"] = ThreatLevel.BLOCKED
                result["message"] = f"⛔ BLOCKED: Command matches dangerous pattern — {command[:50]}"
                self._audit("BLOCKED", command, result["message"], source)
                self.blocked_count += 1
                return result

        # 2. Check dangerous patterns
        for pattern, threat, description in self.DANGEROUS_PATTERNS:
            if re.search(pattern, command, re.IGNORECASE):
                result["threat_level"] = threat
                result["warnings"].append(f"⚠️ {description}: {command[:80]}")

                if threat in (ThreatLevel.HIGH, ThreatLevel.CRITICAL):
                    if self.strict_mode:
                        result["requires_confirmation"] = True
                        result["message"] = f"⚠️ Dangerous operation detected: {description}. Confirmation required."
                        self._audit("CONFIRM_REQUIRED", command, result["message"], source)
                        self.warned_count += 1
                        return result
                    else:
                        result["message"] = f"⚠️ Warning: {description}"

        # 3. Check file operations against protected paths
        file_check = self._check_file_safety(command)
        if file_check.get("blocked"):
            result.update(file_check)
            self._audit("FILE_BLOCKED", command, file_check.get("message", ""), source)
            self.blocked_count += 1
            return result

        # 4. Rate limiting
        if not self._check_rate_limit(source):
            result["blocked"] = True
            result["threat_level"] = ThreatLevel.HIGH
            result["message"] = "Rate limit exceeded — too many commands in short period"
            self._audit("RATE_LIMITED", command, result["message"], source)
            return result

        # 5. Log allowed
        self.allowed_count += 1
        self._audit("ALLOWED", command, "", source)

        return result

    def check_file_operation(self, operation: str, file_path: str) -> Dict[str, Any]:
        """
        Check if a file operation is safe.
        Operations: read, write, delete, modify, execute
        """
        abs_path = os.path.abspath(file_path)

        # Check protected system paths
        for protected in self.PROTECTED_PATHS:
            if abs_path.startswith(protected):
                return {
                    "allowed": False,
                    "message": f"⛔ Protected system path: {protected}",
                }

        # Check protected JARVIS files (for delete/modify)
        if operation in ("delete", "modify"):
            rel_path = os.path.relpath(abs_path, WORKSPACE)
            for protected_file in self.PROTECTED_JARVIS_FILES:
                if rel_path == protected_file:
                    return {
                        "allowed": False,
                        "message": f"⛔ Protected JARVIS file: {protected_file}",
                        "requires_confirmation": True,
                    }

        # Check if file is outside workspace
        if not abs_path.startswith(WORKSPACE) and not abs_path.startswith("/tmp"):
            return {
                "allowed": operation == "read",  # Only allow reading outside workspace
                "message": f"⚠️ File outside JARVIS workspace: {abs_path}",
                "requires_confirmation": operation != "read",
            }

        return {"allowed": True, "message": ""}

    def check_patch(self, file_path: str, original: str, replacement: str) -> Dict[str, Any]:
        """
        Validate a patch before application.
        Ensures patches don't contain dangerous patterns.
        """
        result = {"safe": True, "warnings": [], "blocked": False}

        # Check if patching a protected file
        rel_path = os.path.relpath(file_path, WORKSPACE) if os.path.isabs(file_path) else file_path
        for protected in self.PROTECTED_JARVIS_FILES:
            if rel_path == protected:
                result["warnings"].append(f"Patching protected file: {protected}")

        # Check replacement content for dangerous patterns
        for pattern in self.BLOCKED_PATTERNS:
            if re.search(pattern, replacement, re.IGNORECASE):
                result["safe"] = False
                result["blocked"] = True
                result["warnings"].append(f"Patch contains dangerous pattern: {pattern}")
                return result

        # Check for suspicious patterns in replacement
        suspicious = [
            (r"os\.system\s*\(", "Direct OS command execution"),
            (r"subprocess\.call.*shell=True", "Shell command execution"),
            (r"eval\s*\(", "eval() usage"),
            (r"exec\s*\(", "exec() usage"),
            (r"__import__\s*\(", "Dynamic import"),
        ]

        for pattern, description in suspicious:
            if re.search(pattern, replacement) and not re.search(pattern, original):
                result["warnings"].append(f"New suspicious pattern: {description}")

        # Check size change
        if len(replacement) > len(original) * 3:
            result["warnings"].append("Replacement is 3x+ larger than original")

        if len(replacement) == 0:
            result["warnings"].append("Replacement is empty (code deletion)")

        return result

    def confirm_action(self, action_id: str) -> bool:
        """Mark a pending confirmation as approved."""
        if action_id in self.confirmations:
            self.confirmations[action_id]["confirmed"] = True
            self.confirmations[action_id]["confirmed_at"] = datetime.now().isoformat()
            return True
        return False

    def request_confirmation(self, action: str, description: str) -> str:
        """Create a confirmation request for a dangerous action."""
        import uuid
        action_id = f"confirm_{uuid.uuid4().hex[:8]}"
        self.confirmations[action_id] = {
            "action": action,
            "description": description,
            "requested_at": datetime.now().isoformat(),
            "confirmed": False,
            "expires_at": (datetime.now() + timedelta(minutes=5)).isoformat(),
        }
        return action_id

    # ── Internal Methods ─────────────────────────────────────────────

    def _check_file_safety(self, command: str) -> Dict[str, Any]:
        """Check if a command targets protected files."""
        # Extract file paths from command
        path_pattern = r'["\']?(/[\w/.-]+)["\']?'
        paths = re.findall(path_pattern, command)

        for path in paths:
            abs_path = os.path.abspath(path)
            for protected in self.PROTECTED_PATHS:
                if abs_path.startswith(protected) and any(
                    w in command.lower() for w in ["rm", "delete", "remove", "rmdir", "unlink"]
                ):
                    return {
                        "blocked": True,
                        "threat_level": ThreatLevel.BLOCKED,
                        "message": f"⛔ Cannot delete/modify protected path: {protected}",
                    }
        return {"blocked": False}

    def _check_rate_limit(self, source: str, max_per_minute: int = 60) -> bool:
        """Simple rate limiter."""
        now = time.time()
        window = self.rate_limiter[source]

        # Clean old entries
        window[:] = [t for t in window if now - t < 60]

        if len(window) >= max_per_minute:
            return False

        window.append(now)
        return True

    def _audit(self, action: str, command: str, message: str, source: str):
        """Record an audit entry."""
        entry = {
            "action": action,
            "command": command[:200],
            "message": message,
            "source": source,
            "timestamp": datetime.now().isoformat(),
        }
        self.audit_log.append(entry)

        if len(self.audit_log) > self.max_audit_entries:
            self.audit_log = self.audit_log[-self.max_audit_entries:]

        # Periodic save
        if len(self.audit_log) % 50 == 0:
            self._save_audit()

    def _save_audit(self):
        """Save audit log to disk."""
        try:
            with open(self.audit_path, "w") as f:
                json.dump(self.audit_log[-500:], f, indent=2)
        except Exception as e:
            logger.error(f"[Safety] Audit save error: {e}")

    # ── Stats ────────────────────────────────────────────────────────

    def get_stats(self) -> Dict[str, Any]:
        return {
            "strict_mode": self.strict_mode,
            "total_checks": self.allowed_count + self.blocked_count + self.warned_count,
            "allowed": self.allowed_count,
            "blocked": self.blocked_count,
            "warnings_issued": self.warned_count,
            "pending_confirmations": sum(
                1 for c in self.confirmations.values() if not c.get("confirmed")
            ),
            "audit_entries": len(self.audit_log),
        }

    def get_audit_log(self, limit: int = 50) -> List[Dict]:
        return self.audit_log[-limit:]


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  SINGLETON
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

_safety_guard: Optional[SafetyGuard] = None

def get_safety_guard(strict_mode: bool = True) -> SafetyGuard:
    global _safety_guard
    if _safety_guard is None:
        _safety_guard = SafetyGuard(strict_mode=strict_mode)
    return _safety_guard
