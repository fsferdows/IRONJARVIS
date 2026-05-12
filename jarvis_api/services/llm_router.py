"""
JARVIS Provider Health Tracking
===============================
Tracks availability and errors for LLM providers.
"""

from typing import Dict, List, Any
import time

from jarvis_api.config import config
from jarvis_api.exceptions import DegradedModeError, ProviderUnavailableError
from jarvis_api.logging_config import get_logger

logger = get_logger("llm_router")

class ProviderState:
    def __init__(self, name: str, enabled: bool):
        self.name = name
        self.enabled = enabled
        self.consecutive_errors = 0
        self.last_error_time = 0
        self.successful_calls = 0
        self.total_latency = 0
        
    @property
    def is_available(self) -> bool:
        if not self.enabled:
            return False
            
        # Circuit breaker: if >= 3 errors in last 5 mins, mark unavailable
        if self.consecutive_errors >= 3:
            if time.time() - self.last_error_time > 300: # 5 min cool down
                self.consecutive_errors = 0 # reset
                return True
            return False
        return True
        
    def record_success(self, latency_ms: float):
        self.consecutive_errors = 0
        self.successful_calls += 1
        self.total_latency += latency_ms
        
    def record_error(self):
        self.consecutive_errors += 1
        self.last_error_time = time.time()

class LLMRouter:
    def __init__(self):
        self.providers: Dict[str, ProviderState] = {
            "ollama": ProviderState("ollama", True),
            "groq": ProviderState("groq", config.ENABLE_GROQ),
            "gemini": ProviderState("gemini", config.ENABLE_GEMINI),
            "openai": ProviderState("openai", config.ENABLE_OPENAI),
            "openrouter": ProviderState("openrouter", config.ENABLE_OPENROUTER),
            "minimax": ProviderState("minimax", config.ENABLE_MINIMAX),
            "nvidia": ProviderState("nvidia", config.ENABLE_NVIDIA),
        }
        
        # Priority order for fallback routing
        self.fallback_order = ["ollama", "groq", "gemini", "nvidia", "openai", "minimax", "openrouter"]

    def get_next_available_provider(self, start_idx: int = 0) -> str:
        """Get the next healthy provider starting from a certain index in the fallback list."""
        for i in range(start_idx, len(self.fallback_order)):
            p_name = self.fallback_order[i]
            if self.providers[p_name].is_available:
                return p_name
        raise DegradedModeError()

    def record_result(self, provider_name: str, success: bool, latency_ms: float = 0):
        if provider_name in self.providers:
            if success:
                self.providers[provider_name].record_success(latency_ms)
            else:
                self.providers[provider_name].record_error()

    def get_status_report(self) -> List[Dict[str, Any]]:
        return [
            {
                "name": p.name,
                "enabled": p.enabled,
                "status": "available" if p.is_available else "offline",
                "error_count": p.consecutive_errors,
                "success_count": p.successful_calls,
                "avg_latency_ms": (p.total_latency / p.successful_calls) if p.successful_calls > 0 else 0
            }
            for p in self.providers.values()
        ]

router = LLMRouter()
