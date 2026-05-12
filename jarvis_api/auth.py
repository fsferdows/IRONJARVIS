"""
JARVIS API — Authentication
============================
Bearer-token authentication with role levels: user / operator / admin.
"""

from enum import Enum
from typing import Optional
from fastapi import Security, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from jarvis_api.config import config
from jarvis_api.logging_config import get_logger

logger = get_logger("auth")
security = HTTPBearer(auto_error=False)


class Role(str, Enum):
    USER = "user"
    OPERATOR = "operator"
    ADMIN = "admin"


def _resolve_role(token: str) -> Optional[Role]:
    """Map a bearer token to a role.  Admin key grants all privileges."""
    if token == config.ADMIN_API_KEY:
        return Role.ADMIN
    if token == config.API_KEY:
        return Role.USER
    return None


def require_auth(
    credentials: Optional[HTTPAuthorizationCredentials] = Security(security),
) -> Role:
    """Dependency: require a valid API key.  Returns the caller's role."""
    if credentials is None or not credentials.credentials:
        logger.warning("Auth failed: no credentials provided")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Missing API key")
    role = _resolve_role(credentials.credentials)
    if role is None:
        logger.warning("Auth failed: invalid API key")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Invalid API key")
    return role


def require_admin(
    credentials: Optional[HTTPAuthorizationCredentials] = Security(security),
) -> Role:
    """Dependency: require admin-level API key."""
    role = require_auth(credentials)
    if role != Role.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Admin API key required")
    return role


def require_operator_or_admin(
    credentials: Optional[HTTPAuthorizationCredentials] = Security(security),
) -> Role:
    """Dependency: require operator or admin."""
    role = require_auth(credentials)
    if role not in (Role.OPERATOR, Role.ADMIN):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Operator or admin API key required")
    return role
