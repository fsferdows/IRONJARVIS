import os
from pathlib import Path
from jarvis_api.exceptions import PathTraversalError

def ensure_safe_path(base_dir: str, target_path: str) -> Path:
    """
    Ensure a path resolves within a base directory, preventing traversal attacks.
    Raises PathTraversalError if the path attempts to break out.
    """
    base = Path(base_dir).resolve()
    target = Path(target_path)
    
    if target.is_absolute():
        resolved = target.resolve()
    else:
        resolved = (base / target).resolve()
        
    try:
        resolved.relative_to(base)
    except ValueError:
        raise PathTraversalError(target_path)
        
    return resolved
