"""
Context Manager Module
Maintains awareness of user context, history, preferences, and emotional state
Works like Iron Man's JARVIS - learns everything about the user
"""

import json
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from utils.logger import get_logger

logger = get_logger(__name__)


class UserContext:
    """Tracks and manages user context, preferences, and emotional state"""

    def __init__(self):
        self.data_dir = Path(__file__).parent.parent / 'data'
        self.data_dir.mkdir(exist_ok=True)
        
        self.context_file = self.data_dir / 'user_context.json'
        self.preferences_file = self.data_dir / 'preferences.json'
        self.emotional_state_file = self.data_dir / 'emotional_state.json'
        self.interaction_history = self.data_dir / 'interactions.json'
        
        # Load existing data
        self.context = self._load_json(self.context_file, self._default_context())
        self.preferences = self._load_json(self.preferences_file, {})
        self.emotional_state = self._load_json(self.emotional_state_file, self._default_emotional_state())
        self.interactions = self._load_json(self.interaction_history, [])

    def _default_context(self) -> Dict:
        """Default user context structure"""
        return {
            'user_name': 'Fs Ferdows',
            'role': 'Boss',
            'relationship': 'Master',
            'greeting_preference': 'formal',
            'communication_style': 'direct',
            'work_mode': 'active',
            'location': 'unknown',
            'time_preference': 'realtime',
            'timezone': 'auto',
            'language': 'english',
            'skills_expertise': [],
            'recent_tasks': [],
            'favorite_apps': [],
            'favorite_commands': [],
            'work_hours_start': 9,
            'work_hours_end': 18,
            'response_style': 'witty'
        }

    def _default_emotional_state(self) -> Dict:
        """Default emotional state structure"""
        return {
            'current_mood': 'neutral',
            'stress_level': 0.5,
            'urgency': 0.0,
            'satisfaction': 0.8,
            'energy_level': 0.7,
            'focus_level': 0.7,
            'last_updated': datetime.now().isoformat(),
            'mood_history': [],
            'pending_action': None,  # {type: str, params: dict, timestamp: isoformat}
            'active_focus': {
                'app_name': None,
                'context_type': None, # 'app', 'browser_tab', 'system'
                'timestamp': None,
                'state': 'idle' # 'waiting_for_task', 'processing', 'idle'
            }
        }

    def _load_json(self, file_path: Path, default: Any) -> Any:
        """Load JSON file with fallback"""
        try:
            if file_path.exists():
                with open(file_path, 'r') as f:
                    return json.load(f)
        except Exception as e:
            logger.warning(f"Could not load {file_path.name}: {e}")
        return default

    def _save_json(self, file_path: Path, data: Any):
        """Save data to JSON file"""
        try:
            with open(file_path, 'w') as f:
                json.dump(data, f, indent=2, default=str)
        except Exception as e:
            logger.error(f"Could not save {file_path.name}: {e}")

    def update_context(self, updates: Dict[str, Any]):
        """Update user context with new information"""
        self.context.update(updates)
        self._save_json(self.context_file, self.context)
        logger.debug(f"Context updated: {updates}")

    def add_preference(self, key: str, value: Any):
        """Add or update user preference"""
        self.preferences[key] = value
        self._save_json(self.preferences_file, self.preferences)
        logger.debug(f"Preference set: {key} = {value}")

    def get_preference(self, key: str, default: Any = None) -> Any:
        """Get user preference"""
        return self.preferences.get(key, default)

    def add_to_favorites(self, category: str, item: str):
        """Add item to favorites (apps, commands, etc.)"""
        key = f'favorite_{category}' if not category.startswith('favorite_') else category
        if key not in self.context:
            self.context[key] = []
        
        if item not in self.context[key]:
            self.context[key].append(item)
            self.context[key] = self.context[key][-10:]  # Keep last 10
            self._save_json(self.context_file, self.context)

    def update_emotional_state(self, mood: Optional[str] = None, stress: Optional[float] = None,
                              urgency: Optional[float] = None, energy: Optional[float] = None):
        """Update emotional state based on detected patterns"""
        if mood:
            self.emotional_state['current_mood'] = mood
        if stress is not None:
            self.emotional_state['stress_level'] = max(0, min(1, stress))
        if urgency is not None:
            self.emotional_state['urgency'] = max(0, min(1, urgency))
        if energy is not None:
            self.emotional_state['energy_level'] = max(0, min(1, energy))
        
        self.emotional_state['last_updated'] = datetime.now().isoformat()
        
        # Keep mood history (last 50 entries)
        self.emotional_state['mood_history'].append({
            'mood': self.emotional_state['current_mood'],
            'timestamp': datetime.now().isoformat(),
            'stress': self.emotional_state['stress_level'],
            'urgency': self.emotional_state['urgency']
        })
        self.emotional_state['mood_history'] = self.emotional_state['mood_history'][-50:]
        
        self._save_json(self.emotional_state_file, self.emotional_state)

    def set_pending_action(self, action_type: str, params: Dict[str, Any]):
        """Set a pending action for conversational flow"""
        self.emotional_state['pending_action'] = {
            'type': action_type,
            'params': params,
            'timestamp': datetime.now().isoformat()
        }
        self._save_json(self.emotional_state_file, self.emotional_state)
        logger.info(f"Pending action set: {action_type}")

    def get_pending_action(self) -> Optional[Dict[str, Any]]:
        """Get the current pending action if it hasn't expired (5 min)"""
        pending = self.emotional_state.get('pending_action')
        if not pending:
            return None
        
        # Check for expiration (5 minutes)
        timestamp = datetime.fromisoformat(pending['timestamp'])
        if datetime.now() - timestamp > timedelta(minutes=5):
            self.clear_pending_action()
            return None
            
        return pending

    def clear_pending_action(self):
        """Clear the current pending action"""
        self.emotional_state['pending_action'] = None
        self._save_json(self.emotional_state_file, self.emotional_state)
        logger.debug("Pending action cleared")

    def record_interaction(self, command: str, response: str, execution_time: float, success: bool):
        """Record user interaction for learning"""
        interaction = {
            'timestamp': datetime.now().isoformat(),
            'command': command,
            'response': response[:100],  # First 100 chars
            'execution_time': execution_time,
            'success': success,
            'context': {
                'mood': self.emotional_state['current_mood'],
                'stress': self.emotional_state['stress_level'],
                'urgency': self.emotional_state['urgency']
            }
        }
        
        self.interactions.append(interaction)
        self.interactions = self.interactions[-100:]  # Keep last 100
        self._save_json(self.interaction_history, self.interactions)

    def get_context_summary(self) -> str:
        """Get human-readable context summary for AI"""
        return f"""User: {self.context.get('user_name')}
Role: {self.context.get('role')} ({self.context.get('relationship')})
Current Mood: {self.emotional_state['current_mood']}
Stress Level: {self.emotional_state['stress_level']:.1%}
Urgency: {self.emotional_state['urgency']:.1%}
Energy: {self.emotional_state['energy_level']:.1%}
Work Mode: {self.context.get('work_mode')}
Communication Style: {self.context.get('communication_style')}
Response Style: {self.context.get('response_style')}
Recent Activities: {', '.join(self.context.get('recent_tasks', [])[-3:]) or 'none'}
Favorite Commands: {', '.join(self.context.get('favorite_commands', [])[-3:]) or 'none'}"""

    def learn_from_command(self, command: str):
        """Learn from user's command patterns"""
        # Add to favorite commands if not already there
        if len(command) < 50:  # Short, distinct commands
            self.add_to_favorites('commands', command)
        
        # Update recent tasks
        if 'recent_tasks' not in self.context:
            self.context['recent_tasks'] = []
        
        self.context['recent_tasks'].append(command)
        self.context['recent_tasks'] = self.context['recent_tasks'][-20:]
        self._save_json(self.context_file, self.context)

    def is_urgent_context(self) -> bool:
        """Check if current context indicates urgency"""
        return self.emotional_state['urgency'] > 0.6 or self.emotional_state['stress_level'] > 0.7

    def is_working_hours(self) -> bool:
        """Check if within work hours"""
        hour = datetime.now().hour
        return self.context['work_hours_start'] <= hour < self.context['work_hours_end']

    def get_response_adjustment(self) -> Dict[str, Any]:
        """Get response adjustments based on emotional state"""
        adjustments = {
            'verbose': self.emotional_state['stress_level'] < 0.5,
            'urgent': self.is_urgent_context(),
            'formal': self.emotional_state['stress_level'] > 0.7,
            'concise': self.is_urgent_context()
        }
        return adjustments


class ContextAware:
    """Mixin for components that need context awareness"""

    def __init__(self):
        self.user_context = UserContext()

    def get_context_aware_prompt(self, base_prompt: str) -> str:
        """Wrap prompt with context information"""
        context_summary = self.user_context.get_context_summary()
        return f"""{context_summary}

Task: {base_prompt}

Remember: You are JARVIS, the personal AI assistant. Be professional but personable. 
Adapt your response based on the user's emotional state and current context."""

    def should_ask_confirmation(self, action_type: str) -> bool:
        """Determine if confirmation is needed based on context"""
        if self.user_context.is_urgent_context():
            return False  # Skip confirmation when urgent
        return True
