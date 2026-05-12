"""
Ollama Model Router — Local Inference Intelligence
==================================================
Dynamically selects the optimal local model for macOS tasks:
- Fast: System commands, rapid intent recognition (e.g. llama3:8b)
- Reasoning: Multi-step planning, UI troubleshooting (e.g. qwen2.5:32b)
- Code: Project scaffolding, debugging (e.g. codellama, deepseek-coder)
"""

import re
import logging
from typing import Dict, Any, Optional
from config.settings import Settings

logger = logging.getLogger(__name__)
settings = Settings()

class ModelRouter:
    """Intelligent router for local Ollama models"""

    def __init__(self):
        self.router_config = getattr(settings, 'OLLAMA_ROUTER', {
            "fast": "llama3:8b",
            "reasoning": "llama3:70b",
            "code": "codellama"
        })
        self.dynamic_switching = getattr(settings, 'DYNAMIC_MODEL_SWITCHING', True)
        self.manual_override: Optional[str] = None

    def route(self, command: str, intent: Optional[str] = None) -> str:
        """
        Route command to the best model based on content and intent.
        
        Algorithm:
        1. Check for manual override ('Use model X for this')
        2. Detect developer/coding patterns -> 'code'
        3. Detect complex/reasoning patterns -> 'reasoning'
        4. Default to 'fast'
        """
        if not self.dynamic_switching:
            return getattr(settings, 'OLLAMA_MODEL', 'llama3')

        # 1. Manual Override Detection
        override_match = re.search(r'(?:use|switch to|model)\s+([\w\.\-:]+)\s+(?:for|model)', command.lower())
        if override_match:
            model_name = override_match.group(1)
            logger.info(f"Manual model override detected: {model_name}")
            return model_name
            
        if self.manual_override:
            return self.manual_override

        # 2. Intent-Based Routing
        if intent:
            if any(i in intent.lower() for i in ['dev_', 'generate_app', 'coding']):
                return self.router_config.get("code", "codellama")
            if any(i in intent.lower() for i in ['mission', 'complex', 'reasoning', 'troubleshoot']):
                return self.router_config.get("reasoning", "llama3:70b")

        # 3. Content-Based Heuristics
        cmd_lower = command.lower()
        
        # Coding/Dev triggers
        if any(w in cmd_lower for w in ['code', 'build a', 'create an app', 'react', 'python', 'scaffold', 'vs code', 'vite']):
            return self.router_config.get("code", "codellama")
            
        # Reasoning triggers
        if any(w in cmd_lower for w in ['how to', 'explain', 'analyze', 'fix', 'error', 'debug', 'complicated', 'plan']):
            return self.router_config.get("reasoning", "llama3:70b")
            
        # Default fallback
        return self.router_config.get("fast", "llama3:8b")

    def set_override(self, model_name: Optional[str]):
        """Set a persistent override for the current session"""
        self.manual_override = model_name
        if model_name:
            logger.info(f"Model Router locked to: {model_name}")
        else:
            logger.info("Model Router unlocked (dynamic switching active)")

    def get_grammar(self) -> str:
        """Returns the voice grammar for model switching"""
        return "Model switch grammar: 'Use model [model_name] for this task' or 'Switch to [model_name]'"

# Global instance
router = ModelRouter()
