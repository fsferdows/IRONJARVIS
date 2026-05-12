"""
Helper Utilities
General utility functions
"""

import re
from datetime import datetime
from typing import Optional


def clean_text(text: str) -> str:
    """Clean and normalize text"""
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def format_time(dt: Optional[datetime] = None) -> str:
    """Format datetime for display"""
    if dt is None:
        dt = datetime.now()
    return dt.strftime('%I:%M %p')


def format_date(dt: Optional[datetime] = None) -> str:
    """Format date for display"""
    if dt is None:
        dt = datetime.now()
    return dt.strftime('%B %d, %Y')


def get_greeting() -> str:
    """Get time-appropriate greeting"""
    hour = datetime.now().hour
    if hour < 12:
        return "Good morning"
    elif hour < 18:
        return "Good afternoon"
    else:
        return "Good evening"


def parse_duration(text: str) -> Optional[int]:
    """
    Parse duration from text
    Returns duration in minutes
    
    Examples:
    - "in 5 minutes" -> 5
    - "in 2 hours" -> 120
    - "in 1 hour 30 minutes" -> 90
    """
    total_minutes = 0
    
    # Extract hours
    hours_match = re.search(r'(\d+)\s*(?:hour|hr)s?', text, re.IGNORECASE)
    if hours_match:
        total_minutes += int(hours_match.group(1)) * 60
    
    # Extract minutes
    minutes_match = re.search(r'(\d+)\s*(?:minute|min)s?', text, re.IGNORECASE)
    if minutes_match:
        total_minutes += int(minutes_match.group(1))
    
    return total_minutes if total_minutes > 0 else None


def validate_email(email: str) -> bool:
    """Validate email address"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def truncate_text(text: str, max_length: int = 100) -> str:
    """Truncate text to max length"""
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."
