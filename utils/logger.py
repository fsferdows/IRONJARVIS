"""
Logger Module
Logging configuration and utilities
"""

import logging
import sys
from pathlib import Path
from datetime import datetime
from config.settings import Settings

settings = Settings()


def setup_logger():
    """Setup main application logger with premium Rich output"""
    from rich.logging import RichHandler
    
    # MISSION log level
    logging.addLevelName(25, "MISSION")
    
    # Create logger
    logger = logging.getLogger('jarvis')
    logger.setLevel(getattr(logging, settings.LOG_LEVEL))
    
    # Prevent duplicate handlers
    if logger.handlers:
        return logger
    
    # Console handler with Rich
    console_handler = RichHandler(
        rich_tracebacks=True,
        markup=True,
        show_time=True,
        show_path=False,
        keywords=["Boss", "MISSION", "AGI", "JARVIS"]
    )
    console_handler.setLevel(logging.INFO)
    logger.addHandler(console_handler)
    
    # File handler
    log_file = settings.LOGS_DIR / f"jarvis_{datetime.now().strftime('%Y%m%d')}.log"
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
    logger.addHandler(file_handler)
    
    return logger


def get_logger(name: str):
    """Get or create a logger with the given name, inheriting from 'jarvis'"""
    if name == 'jarvis' or name.startswith('jarvis.'):
        return logging.getLogger(name)
    return logging.getLogger(f"jarvis.{name}")
