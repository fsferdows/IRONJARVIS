"""
JARVIS API — Configuration
==========================
All settings loaded from environment variables with safe defaults.
Never hardcodes secrets — always reads from .env or OS environment.
"""

import os
from pathlib import Path
from typing import Optional

# Load .env if python-dotenv is available
try:
    import dotenv
    dotenv.load_dotenv(Path(__file__).parent.parent / ".env")
except ImportError:
    pass


class APIConfig:
    """Centralized configuration for the JARVIS API platform."""

    # ── Application ─────────────────────────────────────────────────
    APP_NAME: str = os.getenv("APP_NAME", "JARVIS API")
    API_HOST: str = os.getenv("API_HOST", "0.0.0.0")
    API_PORT: int = int(os.getenv("API_PORT", "8100"))
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO").upper()
    WORKSPACE: str = str(Path(__file__).parent.parent.resolve())

    # ── Authentication ──────────────────────────────────────────────
    API_KEY: str = os.getenv("JARVIS_API_KEY", "jarvis-dev-key-change-me")
    ADMIN_API_KEY: str = os.getenv("JARVIS_ADMIN_API_KEY", "jarvis-admin-key-change-me")

    # ── Ollama (Primary Local LLM) ──────────────────────────────────
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    OLLAMA_DEFAULT_MODEL: str = os.getenv("OLLAMA_MODEL", "llama3")
    OLLAMA_TIMEOUT: int = int(os.getenv("OLLAMA_TIMEOUT", "120"))

    # ── Cloud LLM Providers (all disabled by default) ───────────────
    ENABLE_OPENAI: bool = os.getenv("ENABLE_OPENAI", "false").lower() == "true"
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    OPENAI_API_BASE: str = os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1")

    ENABLE_GEMINI: bool = os.getenv("ENABLE_GEMINI", "false").lower() == "true"
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")

    ENABLE_GROQ: bool = os.getenv("ENABLE_GROQ", "false").lower() == "true"
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL: str = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

    ENABLE_OPENROUTER: bool = os.getenv("ENABLE_OPENROUTER", "false").lower() == "true"
    OPENROUTER_API_KEY: str = os.getenv("OPENROUTER_API_KEY", "")

    ENABLE_MINIMAX: bool = os.getenv("ENABLE_MINIMAX", "false").lower() == "true"
    MINIMAX_API_KEY: str = os.getenv("MINIMAX_API_KEY", "")

    ENABLE_NVIDIA: bool = os.getenv("ENABLE_NVIDIA", "false").lower() == "true"
    NVIDIA_API_KEY: str = os.getenv("NVIDIA_API_KEY", "")

    # ── Operational Limits ──────────────────────────────────────────
    REQUEST_TIMEOUT_SECONDS: int = int(os.getenv("REQUEST_TIMEOUT_SECONDS", "60"))
    MAX_AGENT_TASKS: int = int(os.getenv("MAX_AGENT_TASKS", "20"))
    MAX_MESSAGE_LENGTH: int = int(os.getenv("MAX_MESSAGE_LENGTH", "8000"))

    # ── Safety ──────────────────────────────────────────────────────
    ALLOW_SHELL_EXECUTION: bool = os.getenv("ALLOW_SHELL_EXECUTION", "false").lower() == "true"
    ALLOW_SELF_MODIFICATION: bool = os.getenv("ALLOW_SELF_MODIFICATION", "false").lower() == "true"

    @classmethod
    def get_safe_dict(cls) -> dict:
        """Return config dict safe for API exposure — no secrets."""
        return {
            "app_name": cls.APP_NAME,
            "debug": cls.DEBUG,
            "ollama_url": cls.OLLAMA_BASE_URL,
            "ollama_model": cls.OLLAMA_DEFAULT_MODEL,
            "providers": {
                "ollama": True,
                "openai": cls.ENABLE_OPENAI,
                "gemini": cls.ENABLE_GEMINI,
                "groq": cls.ENABLE_GROQ,
                "openrouter": cls.ENABLE_OPENROUTER,
                "minimax": cls.ENABLE_MINIMAX,
                "nvidia": cls.ENABLE_NVIDIA,
            },
            "limits": {
                "request_timeout": cls.REQUEST_TIMEOUT_SECONDS,
                "max_agent_tasks": cls.MAX_AGENT_TASKS,
                "max_message_length": cls.MAX_MESSAGE_LENGTH,
            },
            "safety": {
                "shell_execution": cls.ALLOW_SHELL_EXECUTION,
                "self_modification": cls.ALLOW_SELF_MODIFICATION,
            },
        }


config = APIConfig()
