from typing import Any, Dict, List
import json
from datetime import datetime

def serialize_safe(obj: Any) -> Any:
    """Safely serialize objects into dicts/lists for JSON responses."""
    if obj is None:
        return None
    if isinstance(obj, (str, int, float, bool)):
        return obj
    if isinstance(obj, datetime):
        return obj.isoformat()
    if isinstance(obj, dict):
        return {str(k): serialize_safe(v) for k, v in obj.items() if not str(k).startswith("_")}
    if isinstance(obj, (list, tuple, set)):
        return [serialize_safe(item) for item in obj]
    if hasattr(obj, "__dict__"):
        return {k: serialize_safe(v) for k, v in obj.__dict__.items() if not k.startswith("_")}
    return str(obj)
