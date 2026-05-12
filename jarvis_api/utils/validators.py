import re
from typing import Any

def is_valid_email(email: str) -> bool:
    if not isinstance(email, str):
        return False
    # Very basic validation
    return bool(re.match(r"[^@]+@[^@]+\.[^@]+", email))

def is_valid_url(url: str) -> bool:
    if not isinstance(url, str):
        return False
    return url.startswith("http://") or url.startswith("https://")
