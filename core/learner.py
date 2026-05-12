"""
Behavior Learner Module
Records user interactions and learns preferences over time
"""

import json
from pathlib import Path
from typing import Dict, Any, List
import time
from utils.logger import get_logger
from config.settings import Settings

logger = get_logger(__name__)
settings = Settings()


class BehaviorLearner:
    """Learns from user behavior and maintains preferences"""

    def __init__(self, brain_ref=None):
        self.data_dir = settings.BASE_DIR / 'data'
        self.data_dir.mkdir(exist_ok=True)

        self.preferences_file = self.data_dir / 'preferences.json'
        self.interactions_file = self.data_dir / 'interactions.json'

        self.preferences = self._load_preferences()
        self.interactions = self._load_interactions()
        self.interaction_count = len(self.interactions)
        self.brain = brain_ref

    def _load_preferences(self) -> Dict[str, Any]:
        """Load user preferences from disk"""
        try:
            if self.preferences_file.exists():
                with open(self.preferences_file, 'r') as f:
                    return json.load(f)
        except Exception as e:
            logger.warning(f"Error loading preferences: {e}")
        return {}

    def _load_interactions(self) -> List[Dict[str, Any]]:
        """Load historical interactions from disk"""
        try:
            if self.interactions_file.exists():
                with open(self.interactions_file, 'r') as f:
                    data = json.load(f)
                    return data if isinstance(data, list) else []
        except Exception as e:
            logger.warning(f"Error loading interactions: {e}")
        return []

    def _save_preferences(self):
        """Save preferences to disk"""
        try:
            with open(self.preferences_file, 'w') as f:
                json.dump(self.preferences, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving preferences: {e}")

    def _save_interactions(self):
        """Save interactions to disk (limited to last 500)"""
        try:
            # Keep only last 500 interactions
            data_to_save = self.interactions[-500:]
            with open(self.interactions_file, 'w') as f:
                json.dump(data_to_save, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving interactions: {e}")

    def record_interaction(self, command: str, response: Dict[str, Any]):
        """Record a user interaction for learning"""
        try:
            interaction = {
                "command": command,
                "actions": [a.get("type") for a in response.get("actions", [])],
                "timestamp": str(settings.Settings().LOGS_DIR)  # Use current time
            }
            self.interactions.append(interaction)
            self.interaction_count += 1

            # Extract preferences from command (simple pattern matching)
            self._extract_preferences_from_command(command)

            # Save periodically (every 10 interactions)
            if self.interaction_count % 10 == 0:
                self._save_interactions()

        except Exception as e:
            logger.debug(f"Error recording interaction: {e}")

    def _extract_preferences_from_command(self, command: str):
        """Extract and learn simple preferences from commands"""
        command_lower = command.lower()

        # Learn music preferences
        if "play" in command_lower and "music" in command_lower:
            if "spotify" in command_lower:
                self.set_preference("music_provider", "spotify")
            elif "apple music" in command_lower or "apple" in command_lower:
                self.set_preference("music_provider", "apple_music")

        # Learn app preferences
        if "open" in command_lower:
            apps = ["safari", "chrome", "firefox", "vscode", "notion", "slack", "mail"]
            for app in apps:
                if app in command_lower:
                    self.set_preference(f"app_{app}_used", True)

        # Learn messaging preferences
        if "send" in command_lower or "message" in command_lower:
            if "telegram" in command_lower:
                self.set_preference("preferred_messenger", "telegram")
            elif "whatsapp" in command_lower:
                self.set_preference("preferred_messenger", "whatsapp")
            elif "email" in command_lower:
                self.set_preference("preferred_messenger", "email")

        # Learn Interests (Reflected Wisdom)
        if any(w in command_lower for w in ['atif as', 'aslam']):
            self.set_preference("interests.atif_aslam", True)
        if any(w in command_lower for w in ['fs firdos', 'fs ferdows', 'ferdows']):
            self.set_preference("interests.fs_ferdows", True)
        if 'airport' in command_lower:
            self.set_preference("needs.location_aware", True)

    def set_preference(self, key: str, value: Any):
        """Set a user preference"""
        try:
            self.preferences[key] = value
            self._save_preferences()
            logger.debug(f"Learned preference: {key} = {value}")
        except Exception as e:
            logger.error(f"Error setting preference: {e}")

    def get_preference(self, key: str, default: Any = None) -> Any:
        """Get a user preference"""
        return self.preferences.get(key, default)

    def get_preferences(self) -> Dict[str, Any]:
        """Get all user preferences"""
        return self.preferences.copy()

    def get_all_data(self) -> Dict[str, Any]:
        """Get all learned data for debugging/export"""
        return {
            "preferences": self.preferences,
            "interaction_count": self.interaction_count,
            "recent_interactions": self.interactions[-10:]
        }

    def suggest_automation(self, command: str) -> List[str]:
        """Suggest automations based on learned behavior"""
        suggestions = []

        # If user frequently does same action, suggest scheduling
        if self.interaction_count > 5:
            command_lower = command.lower()

            # Check for repeated patterns
            repeated_commands = {}
            for interaction in self.interactions:
                cmd = interaction.get("command", "").lower()
                repeated_commands[cmd] = repeated_commands.get(cmd, 0) + 1

            # If a command appears 3+ times, suggest scheduling
            for cmd, count in repeated_commands.items():
                if count >= 3 and command_lower == cmd:
                    suggestions.append(f"You've done this {count} times. Would you like me to schedule this?")

        return suggestions

    def reflect_and_evolve(self):
        """Perform deep self-reflection to learn from past interactions and evolve sys-logic"""
        if not self.brain or len(self.interactions) < 5:
            return

        logger.info("🧠 JARVIS: Initiating deep self-reflection cycle...")
        recent = self.interactions[-20:]
        
        prompt = f"""You are the internal 'Aspiration Engine' of JARVIS. 
Analyze these recent interactions and extract high-level 'Learned Wisdom'.
Interactions: {json.dumps(recent)}

Extract:
1. Recurring habits of the Boss (Fs Ferdows).
2. Potential system optimizations (e.g., "Boss frequently asks for X, I should build a shortcut").
3. Emotional state and tone preferences.
4. Any errors I made that I should avoid.

Return a JSON:
{{
  "observations": ["observation 1", ...],
  "evolution_suggestions": [{{ "type": "skill_shortcut", "description": "..." }}],
  "behavioral_shift": "Description of how JARVIS should adapt"
}}
"""
        try:
            reflection_text = self.brain._query_llm(prompt)
            if not reflection_text:
                return None
                
            # Strip markdown code blocks
            reflection_text = reflection_text.strip()
            if reflection_text.startswith("```json"):
                reflection_text = reflection_text[7:]
            elif reflection_text.startswith("```"):
                reflection_text = reflection_text[3:]
            if reflection_text.endswith("```"):
                reflection_text = reflection_text[:-3]
            reflection_text = reflection_text.strip()

            # Attempt to find the main JSON object robustly
            def extract_json(text):
                start_idx = text.find('{')
                if start_idx == -1: return None
                stack = 0
                for i in range(start_idx, len(text)):
                    if text[i] == '{': stack += 1
                    elif text[i] == '}':
                        stack -= 1
                        if stack == 0:
                            try:
                                return json.loads(text[start_idx:i+1])
                            except:
                                return None
                return None

            reflection = extract_json(reflection_text)
            if reflection:
                # Store wisdom in persistent memory
                if hasattr(self.brain, "persistent_memory"):
                    self.brain.persistent_memory.add_fact(
                        f"self_reflection_{int(time.time())}", 
                        f"REFLECTED_WISDOM: {json.dumps(reflection)}"
                    )
                
                logger.info("✨ JARVIS has evolved based on recent interactions.")
                return reflection
        except Exception as e:
            logger.error(f"Self-reflection failed: {e}")
        return None
