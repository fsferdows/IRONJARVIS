import uuid
import secrets

def generate_id(prefix: str = "") -> str:
    """Generate a unique ID, optionally with a prefix."""
    uid = str(uuid.uuid4()).replace("-", "")[:16]
    return f"{prefix}_{uid}" if prefix else uid

def generate_secure_token(length: int = 32) -> str:
    """Generate a cryptographically secure token."""
    return secrets.token_hex(length)
