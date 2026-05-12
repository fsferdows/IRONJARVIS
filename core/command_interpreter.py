"""
Advanced Command Parser & Interpreter
Understands natural language commands in any language
Learns from user patterns and provides intelligent assistance
"""

import re
from typing import Dict, List, Any, Optional, Tuple
from utils.logger import get_logger

logger = get_logger(__name__)


class CommandInterpreter:
    """Intelligent command interpreter that understands user intent"""
    
    # Command categories and patterns
    COMMAND_PATTERNS = {
        # System Control
        "open_app": [
            r"open\s+(\w+)",
            r"launch\s+(\w+)",
            r"start\s+(\w+)",
            r"run\s+(\w+)",
        ],
        "close_app": [
            r"close\s+(\w+)",
            r"quit\s+(\w+)",
            r"exit\s+(\w+)",
            r"shut\s+(\w+)\s+down",
        ],
        "system_control": [
            r"lock\s+(?:screen|my\s+mac)",
            r"sleep\s+(?:mac|computer)",
            r"restart\s+(?:mac|computer)",
            r"shutdown\s+(?:mac|computer)",
            r"volume\s+(up|down|mute)",
            r"brightness\s+(up|down)",
        ],
        
        # File Operations
        "file_open": [
            r"open\s+(?:file\s+)?(.+)(?:\.pdf|\.doc|\.txt|\.xlsx)?",
            r"show\s+(?:file\s+)?(.+)",
            r"find\s+file\s+(.+)",
        ],
        "file_create": [
            r"create\s+(?:file|document)\s+(?:named\s+)?(.+)",
            r"new\s+(?:file|document)\s+(.+)",
            r"make\s+(?:file|folder)\s+(.+)",
        ],
        "file_delete": [
            r"delete\s+(?:file|folder)\s+(.+)",
            r"remove\s+(?:file|folder)\s+(.+)",
            r"trash\s+(?:file|folder)\s+(.+)",
        ],
        
        # Web & Search
        "search": [
            r"search\s+(?:for\s+)?(.+)",
            r"google\s+(.+)",
            r"look\s+(?:up|for)\s+(.+)",
            r"find\s+(.+)(?:\s+online)?",
        ],
        "navigate": [
            r"(?:go\s+)?to\s+(.+\.com|.+\.org|.+\.net|website)",
            r"open\s+(?:website|url)\s+(.+)",
            r"visit\s+(.+)",
        ],
        "youtube": [
            r"(?:play|search|find|watch).*youtube\s+(.+)",
            r"youtube\s+(.+)",
            r"watch\s+(.+)\s+on\s+youtube",
        ],
        
        # Music & Media
        "play_music": [
            r"play\s+(?:music|song|track)(?:\s+(.+))?",
            r"play\s+(?:song|artist|album)\s+(.+)",
            r"play\s+on\s+spotify\s+(.+)",
        ],
        "music_control": [
            r"(?:pause|stop)\s+(?:music|song)",
            r"(?:resume|continue)\s+(?:music|song)",
            r"next\s+(?:song|track)",
            r"previous\s+(?:song|track)",
            r"skip\s+(?:song|track)",
        ],
        "video": [
            r"play\s+(?:video|movie)\s+(.+)",
            r"watch\s+(?:video|movie)\s+(.+)",
        ],
        
        # Communication
        "send_message": [
            r"send\s+(?:message|msg)\s+(?:to\s+)?(.+?)(?:\s+saying\s+)?(?:message:\s+)?(.+)?",
            r"message\s+(.+?)(?:\s+)?:\s+(.+)",
            r"text\s+(.+?)\s+(.+)",
        ],
        "send_whatsapp": [
            r"send\s+(?:whatsapp|whats\s+app)(?:\s+message)?\s+(?:to\s+)?(.+?)(?:\s+saying\s+)?(?:message:\s+)?(.+)?",
            r"whatsapp\s+(.+?)(?:\s+)?:\s+(.+)",
        ],
        "send_email": [
            r"send\s+email\s+(?:to\s+)?(.+?)(?:\s+saying\s+)?(?:message:\s+)?(.+)?",
            r"email\s+(.+?)(?:\s+)?:\s+(.+)",
            r"send\s+(?:email|mail)\s+(?:to\s+)?(.+)\s+(?:saying|subject:)\s+(.+)",
        ],
        "send_telegram": [
            r"send\s+telegram\s+(?:to\s+)?(.+?)(?:\s+message:\s+)?(.+)?",
            r"telegram\s+(.+?)(?:\s+)?:\s+(.+)",
        ],
        
        # Information & Time
        "time": [
            r"what\s+time\s+is\s+it",
            r"current\s+time",
            r"tell\s+me\s+the\s+time",
        ],
        "date": [
            r"what\s+(?:is\s+the\s+)?date",
            r"what\s+day\s+is\s+it",
            r"current\s+date",
        ],
        "weather": [
            r"what\s+(?:is\s+the\s+)?weather",
            r"weather\s+(?:today|tomorrow)",
            r"is\s+it\s+(?:raining|sunny|snowing)",
        ],
        
        # Personalization
        "set_name": [
            r"(?:my\s+)?name\s+is\s+(.+)",
            r"call\s+me\s+(.+)",
            r"i\s+(?:am|'m)\s+(.+)",
        ],
        "set_reminder": [
            r"remind\s+me\s+(?:to\s+)?(.+?)(?:\s+(?:at|in|after)\s+(.+))?",
            r"set\s+reminder\s+(?:to\s+)?(.+?)\s+(?:at|in)\s+(.+)",
        ],
        "routine": [
            r"(?:morning|evening)\s+routine",
            r"start\s+(?:morning|evening)\s+routine",
            r"do\s+(?:my\s+)?(?:morning|evening)\s+routine",
        ],
    }
    
    # Command aliases (synonyms)
    ALIASES = {
        "open_app": ["launch", "start", "run"],
        "close_app": ["quit", "exit", "shut down"],
        "search": ["google", "find", "look up"],
        "play_music": ["play", "start music"],
        "pause_music": ["pause", "stop"],
        "send_message": ["message", "text"],
        "send_whatsapp": ["whatsapp", "whats app"],
        "send_email": ["email", "mail"],
        "time": ["current time", "what time"],
    }
    
    def __init__(self):
        self.compiled_patterns = self._compile_patterns()
    
    def _compile_patterns(self) -> Dict[str, List[Tuple[str, re.Pattern]]]:
        """Compile regex patterns"""
        compiled = {}
        for command_type, patterns in self.COMMAND_PATTERNS.items():
            compiled[command_type] = [
                (pattern, re.compile(pattern, re.IGNORECASE))
                for pattern in patterns
            ]
        return compiled
    
    def parse_command(self, user_input: str) -> Dict[str, Any]:
        """Parse user command and extract intent and entities
        
        Args:
            user_input: Raw user input
        
        Returns:
            Dict with command_type, intent, entities, confidence
        """
        user_input = user_input.strip().lower()
        
        best_match = None
        best_confidence = 0
        
        # Try to match against patterns
        for command_type, patterns in self.compiled_patterns.items():
            for pattern_str, regex in patterns:
                match = regex.search(user_input)
                if match:
                    confidence = self._calculate_confidence(user_input, pattern_str)
                    
                    if confidence > best_confidence:
                        best_confidence = confidence
                        best_match = {
                            "command_type": command_type,
                            "pattern": pattern_str,
                            "groups": match.groups(),
                            "confidence": confidence
                        }
        
        if best_match:
            return {
                "success": True,
                "command_type": best_match["command_type"],
                "pattern": best_match["pattern"],
                "entities": best_match["groups"],
                "confidence": best_match["confidence"],
                "raw_input": user_input
            }
        
        return {
            "success": False,
            "command_type": "unknown",
            "entities": [],
            "confidence": 0,
            "raw_input": user_input,
            "error": "Could not parse command"
        }
    
    def _calculate_confidence(self, user_input: str, pattern: str) -> float:
        """Calculate confidence score for pattern match
        
        Args:
            user_input: User's input
            pattern: Regex pattern
        
        Returns:
            Confidence score 0-1
        """
        # Base confidence from pattern complexity
        pattern_words = len(pattern.split())
        input_words = len(user_input.split())
        
        # More complex patterns = higher confidence
        confidence = min(1.0, pattern_words / max(input_words, 1))
        
        return confidence
    
    def understand_intent(self, command_type: str, entities: Tuple[str, ...]) -> str:
        """Convert parsed command to human-readable intent
        
        Args:
            command_type: Type of command
            entities: Captured entities from regex
        
        Returns:
            Human-readable intent description
        """
        intents = {
            "open_app": f"Open {entities[0] if entities else 'app'}",
            "close_app": f"Close {entities[0] if entities else 'app'}",
            "search": f"Search for {entities[0] if entities else 'something'}",
            "navigate": f"Navigate to {entities[0] if entities else 'website'}",
            "play_music": f"Play music" + (f" - {entities[0]}" if entities else ""),
            "send_message": f"Send message" + (f" to {entities[0]}" if entities else ""),
            "send_whatsapp": f"Send WhatsApp to {entities[0] if entities else 'contact'}",
            "send_email": f"Send email to {entities[0] if entities else 'contact'}",
            "time": "Check current time",
            "date": "Check current date",
            "youtube": f"Play {entities[0] if entities else 'video'} on YouTube",
        }
        
        return intents.get(command_type, f"Execute {command_type}")
    
    def suggest_next_command(self, current_command: str, user_profile: Any = None) -> List[str]:
        """Suggest next commands based on current command and user profile
        
        Args:
            current_command: Just executed command
            user_profile: User profile for personalization
        
        Returns:
            List of suggested next commands
        """
        suggestions = []
        
        # Get favorite apps from profile if available
        if user_profile:
            favorites = getattr(user_profile, 'get_favorite_apps', lambda: [])()
            for app in favorites[:3]:
                suggestions.append(f"Open {app}")
        
        # Add common follow-ups
        if "open" in current_command.lower():
            suggestions.extend([
                "Search for something",
                "Play music",
                "Check email"
            ])
        elif "search" in current_command.lower():
            suggestions.append("Play this on YouTube")
        
        return suggestions[:5]  # Return top 5


# Global instance
_interpreter = None


def get_command_interpreter() -> CommandInterpreter:
    """Get or create global command interpreter instance"""
    global _interpreter
    if _interpreter is None:
        _interpreter = CommandInterpreter()
    return _interpreter
