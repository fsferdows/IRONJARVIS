"""
JARVIS Autonomous Command Parser
═════════════════════════════════════════════════════════════════════════════

Parses and routes autonomous task commands.
Handles natural language variations for all task types.
"""

import re
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum

from utils.logger import get_logger

logger = get_logger("JARVIS.CommandParser")


class CommandCategory(Enum):
    """Command categories"""
    JAVASCRIPT = "javascript"
    APPLESCRIPT = "applescript"
    SCREEN_CLICK = "screen_click"
    SCREEN_TYPE = "screen_type"
    SCREEN_SCROLL = "screen_scroll"
    SOCIAL_FACEBOOK = "social_facebook"
    SOCIAL_TWITTER = "social_twitter"
    SOCIAL_INSTAGRAM = "social_instagram"
    SOCIAL_LINKEDIN = "social_linkedin"
    INTERFACE_ANALYZE = "interface_analyze"
    DEMON_MODE = "demon_mode"
    PERMISSION = "permission"
    UNKNOWN = "unknown"


@dataclass
class ParsedCommand:
    """Parsed autonomous command"""
    category: CommandCategory
    content: str
    confidence: float
    platform: Optional[str] = None
    target: Optional[str] = None
    direction: Optional[str] = None
    detail_level: Optional[str] = None
    raw_input: str = ""


class AutonomousCommandParser:
    """
    Parse autonomous task commands with natural language support
    """
    
    def __init__(self):
        # JavaScript patterns
        self.js_patterns = [
            r"(?:run|execute|eval)\s+(?:javascript|js)\s*:?\s*(.+?)(?:\s+(?:and|then|please))?$",
            r"(?:javascript|js)\s*:?\s*(.+?)(?:\s+(?:and|then|please))?$",
            r"(?:code|script)\s+:?\s*(.+?)(?:\s+(?:and|then|please))?$",
        ]
        
        # AppleScript patterns
        self.applescript_patterns = [
            r"(?:run|execute)\s+applescript\s*:?\s*(.+?)(?:\s+(?:and|then|please))?$",
            r"applescript\s*:?\s*(.+?)(?:\s+(?:and|then|please))?$",
            r"(?:mac|apple)\s+command\s*:?\s*(.+?)(?:\s+(?:and|then|please))?$",
        ]
        
        # Screen interaction patterns
        self.click_patterns = [
            r"click\s+(?:on\s+)?(?:the\s+)?(.+?)(?:\s+(?:for|to|please))?$",
            r"tap\s+(?:on\s+)?(?:the\s+)?(.+?)(?:\s+(?:for|to|please))?$",
            r"press\s+(?:the\s+)?(.+?)(?:\s+button)?(?:\s+(?:for|to|please))?$",
            r"click\s+(.+?)(?:\s+(?:for|to|please))?$",
        ]
        
        self.type_patterns = [
            r"type\s+(?:the\s+)?(?:word|text|message)?\s*:?\s*['\"]?(.+?)['\"]?(?:\s+(?:in|into|to))?$",
            r"enter\s+(?:the\s+)?(?:text|message)?\s*:?\s*['\"]?(.+?)['\"]?$",
            r"write\s+(?:this\s+)?['\"]?(.+?)['\"]?$",
            r"type\s+['\"]?(.+?)['\"]?$",
        ]
        
        self.scroll_patterns = [
            r"scroll\s+(up|down|left|right)(?:\s+\d+\s+(?:times|steps))?$",
            r"scroll\s+(up|down|left|right)\s+\d+\s+(?:times|steps)$",
        ]
        
        # Social media patterns
        self.facebook_patterns = [
            r"post\s+(?:on\s+)?facebook\s*:?\s*['\"]?(.+?)['\"]?$",
            r"(?:share|post)\s+(?:this\s+)?['\"]?(.+?)['\"]?\s+on\s+facebook$",
            r"facebook\s+post\s*:?\s*['\"]?(.+?)['\"]?$",
        ]
        
        self.twitter_patterns = [
            r"(?:tweet|post\s+(?:on\s+)?twitter)\s*:?\s*['\"]?(.+?)['\"]?$",
            r"(?:share|post)\s+(?:this\s+)?['\"]?(.+?)['\"]?\s+on\s+twitter$",
            r"twitter\s+:?\s*['\"]?(.+?)['\"]?$",
        ]
        
        self.instagram_patterns = [
            r"post\s+(?:on\s+)?instagram\s*:?\s*['\"]?(.+?)['\"]?$",
            r"(?:share|post)\s+(?:this\s+)?['\"]?(.+?)['\"]?\s+on\s+instagram$",
            r"instagram\s+post\s*:?\s*['\"]?(.+?)['\"]?$",
        ]
        
        self.linkedin_patterns = [
            r"post\s+(?:on\s+)?linkedin\s*:?\s*['\"]?(.+?)['\"]?$",
            r"(?:share|post)\s+(?:this\s+)?['\"]?(.+?)['\"]?\s+on\s+linkedin$",
            r"linkedin\s+post\s*:?\s*['\"]?(.+?)['\"]?$",
        ]
        
        # Interface analysis patterns
        self.interface_patterns = [
            r"(?:what\s+)?(?:do\s+)?(?:you\s+)?(?:see|observe)(?:\s+on\s+(?:the\s+)?screen)?",
            r"(?:analyze|describe|show)\s+(?:the\s+)?interface",
            r"(?:analyze|describe|show|what\s+is)\s+(?:the\s+)?(?:screen|interface|window)",
            r"interface\s+(?:analysis|details|info)",
            r"screen\s+(?:analysis|details|info|content)",
        ]
        
        # Demon mode patterns
        self.demon_enable_patterns = [
            r"(?:enable|activate|turn\s+on)\s+demon\s+mode",
            r"demon\s+mode\s+(?:enable|activate|on)",
            r"go\s+demon",
            r"become\s+demon",
        ]
        
        self.demon_disable_patterns = [
            r"(?:disable|deactivate|turn\s+off)\s+demon\s+mode",
            r"demon\s+mode\s+(?:disable|deactivate|off)",
            r"stop\s+demon(?:\s+mode)?",
            r"normal\s+mode",
        ]
        
        # Permission patterns
        self.permission_patterns = [
            r"(?:grant|give|allow)\s+(?:permission|access)\s+(?:for|to)\s+(.+)",
            r"(?:permission|access)\s+(?:for|to)\s+(.+)",
        ]
        
        logger.info("✅ Autonomous Command Parser initialized")
    
    def parse(self, user_input: str) -> ParsedCommand:
        """
        Parse user input into structured command
        
        Args:
            user_input: Raw user input
        
        Returns:
            ParsedCommand with category and content
        """
        input_lower = user_input.lower().strip()
        
        # Detailed analysis
        detailed = any(word in input_lower for word in ["detailed", "expanded", "full", "all"])
        
        # Try each pattern category
        
        # JavaScript
        result = self._match_patterns(input_lower, self.js_patterns)
        if result:
            return ParsedCommand(
                category=CommandCategory.JAVASCRIPT,
                content=result,
                confidence=0.95,
                raw_input=user_input
            )
        
        # AppleScript
        result = self._match_patterns(input_lower, self.applescript_patterns)
        if result:
            return ParsedCommand(
                category=CommandCategory.APPLESCRIPT,
                content=result,
                confidence=0.95,
                raw_input=user_input
            )
        
        # Screen interactions
        result = self._match_patterns(input_lower, self.click_patterns)
        if result:
            return ParsedCommand(
                category=CommandCategory.SCREEN_CLICK,
                content=result,
                confidence=0.95,
                target=result,
                raw_input=user_input
            )
        
        result = self._match_patterns(input_lower, self.type_patterns)
        if result:
            return ParsedCommand(
                category=CommandCategory.SCREEN_TYPE,
                content=result,
                confidence=0.95,
                raw_input=user_input
            )
        
        result = self._match_patterns(input_lower, self.scroll_patterns)
        if result:
            direction_match = re.search(r"(up|down|left|right)", input_lower)
            direction = direction_match.group(1) if direction_match else "down"
            return ParsedCommand(
                category=CommandCategory.SCREEN_SCROLL,
                content=direction,
                confidence=0.95,
                direction=direction,
                raw_input=user_input
            )
        
        # Social media
        result = self._match_patterns(input_lower, self.facebook_patterns)
        if result:
            return ParsedCommand(
                category=CommandCategory.SOCIAL_FACEBOOK,
                content=result,
                confidence=0.95,
                platform="facebook",
                raw_input=user_input
            )
        
        result = self._match_patterns(input_lower, self.twitter_patterns)
        if result:
            return ParsedCommand(
                category=CommandCategory.SOCIAL_TWITTER,
                content=result,
                confidence=0.95,
                platform="twitter",
                raw_input=user_input
            )
        
        result = self._match_patterns(input_lower, self.instagram_patterns)
        if result:
            return ParsedCommand(
                category=CommandCategory.SOCIAL_INSTAGRAM,
                content=result,
                confidence=0.95,
                platform="instagram",
                raw_input=user_input
            )
        
        result = self._match_patterns(input_lower, self.linkedin_patterns)
        if result:
            return ParsedCommand(
                category=CommandCategory.SOCIAL_LINKEDIN,
                content=result,
                confidence=0.95,
                platform="linkedin",
                raw_input=user_input
            )
        
        # Interface analysis
        if any(re.search(pattern, input_lower) for pattern in self.interface_patterns):
            return ParsedCommand(
                category=CommandCategory.INTERFACE_ANALYZE,
                content="analyze",
                confidence=0.95,
                detail_level="detailed" if detailed else "summary",
                raw_input=user_input
            )
        
        # Demon mode
        if any(re.search(pattern, input_lower) for pattern in self.demon_enable_patterns):
            return ParsedCommand(
                category=CommandCategory.DEMON_MODE,
                content="enable",
                confidence=0.95,
                raw_input=user_input
            )
        
        if any(re.search(pattern, input_lower) for pattern in self.demon_disable_patterns):
            return ParsedCommand(
                category=CommandCategory.DEMON_MODE,
                content="disable",
                confidence=0.95,
                raw_input=user_input
            )
        
        # Permission
        result = self._match_patterns(input_lower, self.permission_patterns)
        if result:
            return ParsedCommand(
                category=CommandCategory.PERMISSION,
                content=result,
                confidence=0.85,
                raw_input=user_input
            )
        
        # Unknown
        return ParsedCommand(
            category=CommandCategory.UNKNOWN,
            content=user_input,
            confidence=0.0,
            raw_input=user_input
        )
    
    def _match_patterns(self, text: str, patterns: List[str]) -> Optional[str]:
        """Try to match text against patterns"""
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                # Return the captured group if exists, otherwise the full match
                if match.groups():
                    return match.group(1).strip()
                else:
                    return text
        return None
    
    def format_for_display(self, command: ParsedCommand) -> str:
        """Format parsed command for display"""
        if command.category == CommandCategory.UNKNOWN:
            return "❓ Command not recognized"
        
        category_names = {
            CommandCategory.JAVASCRIPT: "JavaScript",
            CommandCategory.APPLESCRIPT: "AppleScript",
            CommandCategory.SCREEN_CLICK: "Screen Click",
            CommandCategory.SCREEN_TYPE: "Screen Type",
            CommandCategory.SCREEN_SCROLL: "Screen Scroll",
            CommandCategory.SOCIAL_FACEBOOK: "Facebook Post",
            CommandCategory.SOCIAL_TWITTER: "Twitter Post",
            CommandCategory.SOCIAL_INSTAGRAM: "Instagram Post",
            CommandCategory.SOCIAL_LINKEDIN: "LinkedIn Post",
            CommandCategory.INTERFACE_ANALYZE: "Interface Analysis",
            CommandCategory.DEMON_MODE: "Demon Mode",
            CommandCategory.PERMISSION: "Permission",
        }
        
        category_name = category_names.get(command.category, "Unknown")
        
        return f"📋 **Parsed Command**: {category_name}"


def create_command_parser() -> AutonomousCommandParser:
    """Create command parser instance"""
    return AutonomousCommandParser()
