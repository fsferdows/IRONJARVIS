import time
from datetime import datetime

def current_timestamp_ms() -> int:
    """Return the current time in milliseconds."""
    return int(time.time() * 1000)

def format_iso(dt: datetime = None) -> str:
    """Format a datetime to an ISO string. Uses current UTC if None."""
    if dt is None:
        dt = datetime.utcnow()
    return dt.isoformat() + "Z"
