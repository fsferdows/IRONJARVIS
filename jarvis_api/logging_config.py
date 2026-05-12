"""
JARVIS API — Structured Logging
================================
JSON-structured logging with request_id, session_id, timing, and provider metadata.
"""

import logging
import json
import sys
from datetime import datetime
from typing import Optional


class JSONFormatter(logging.Formatter):
    """Emit structured JSON log lines for production analysis."""

    def format(self, record: logging.LogRecord) -> str:
        log_data = {
            "ts": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "logger": record.name,
            "msg": record.getMessage(),
        }
        # Attach extras if present
        for key in ("request_id", "session_id", "provider", "endpoint",
                     "timing_ms", "task_id", "user_id", "error"):
            val = getattr(record, key, None)
            if val is not None:
                log_data[key] = val

        if record.exc_info and record.exc_info[1]:
            log_data["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_data, default=str)


def setup_logging(level: str = "INFO") -> None:
    """Configure root logger with JSON output to stderr and clean console."""
    root = logging.getLogger()
    root.setLevel(getattr(logging, level.upper(), logging.INFO))

    # Clear existing handlers
    root.handlers.clear()

    # JSON handler → stderr (for production log collectors)
    json_handler = logging.StreamHandler(sys.stderr)
    json_handler.setFormatter(JSONFormatter())
    root.addHandler(json_handler)

    # Suppress noisy third-party loggers
    for name in ("httpcore", "httpx", "uvicorn.access", "watchfiles"):
        logging.getLogger(name).setLevel(logging.WARNING)


def get_logger(name: str) -> logging.Logger:
    """Get a named logger."""
    return logging.getLogger(f"jarvis_api.{name}")
