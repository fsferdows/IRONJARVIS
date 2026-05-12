"""
JARVIS API — Custom Exceptions
================================
Structured exception hierarchy for clean error handling.
"""

from typing import Optional, Dict, Any


class JarvisAPIError(Exception):
    """Base exception for all JARVIS API errors."""
    status_code: int = 500
    error_code: str = "INTERNAL_ERROR"

    def __init__(self, message: str = "An internal error occurred",
                 details: Optional[Dict[str, Any]] = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)

    def to_dict(self) -> dict:
        return {
            "success": False,
            "error": self.message,
            "error_code": self.error_code,
            "details": self.details,
        }


class AuthenticationError(JarvisAPIError):
    status_code = 401
    error_code = "AUTH_FAILED"

    def __init__(self, message: str = "Authentication failed"):
        super().__init__(message)


class AuthorizationError(JarvisAPIError):
    status_code = 403
    error_code = "FORBIDDEN"

    def __init__(self, message: str = "Insufficient permissions"):
        super().__init__(message)


class ValidationError(JarvisAPIError):
    status_code = 422
    error_code = "VALIDATION_ERROR"


class ProviderUnavailableError(JarvisAPIError):
    status_code = 503
    error_code = "PROVIDER_UNAVAILABLE"

    def __init__(self, provider: str = "all",
                 message: str = "LLM provider unavailable"):
        super().__init__(message, details={"provider": provider})


class DegradedModeError(JarvisAPIError):
    status_code = 503
    error_code = "DEGRADED_MODE"

    def __init__(self):
        super().__init__(
            message="All LLM providers unavailable",
            details={"mode": "degraded", "fallback_available": True},
        )


class TaskLimitError(JarvisAPIError):
    status_code = 429
    error_code = "TASK_LIMIT"

    def __init__(self, limit: int):
        super().__init__(
            f"Maximum concurrent agent tasks reached ({limit})",
            details={"limit": limit},
        )


class BridgeError(JarvisAPIError):
    status_code = 502
    error_code = "BRIDGE_ERROR"

    def __init__(self, message: str = "JARVIS brain unavailable"):
        super().__init__(message)


class ToolNotAllowedError(JarvisAPIError):
    status_code = 403
    error_code = "TOOL_NOT_ALLOWED"

    def __init__(self, tool: str):
        super().__init__(f"Tool '{tool}' is not in the allowlist",
                         details={"tool": tool})


class PathTraversalError(JarvisAPIError):
    status_code = 403
    error_code = "PATH_TRAVERSAL"

    def __init__(self, path: str = ""):
        super().__init__("Path traversal detected — access denied",
                         details={"attempted_path": path[:100]})
