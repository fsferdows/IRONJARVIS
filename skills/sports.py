"""
Sports Intelligence Skill
Fetches cricket scores, news, and schedules.
"""

import requests
from typing import Dict, Any, List
from utils.logger import get_logger
from skills.browser import BrowserController

logger = get_logger(__name__)

class SportsSkill:
    """Handles sports-related queries with a focus on Cricket"""

    def __init__(self):
        self.browser = BrowserController()
        logger.info("Sports skill initialized")

    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute sports action"""
        if action_type == 'fetch_cricket_scores':
            return self.fetch_scores(params.get("match", "live cricket scores"))
        elif action_type == 'fetch_cricket_news':
            return self.fetch_news(params.get("topic", "latest cricket news"))
        elif action_type == 'fetch_cricket_schedule':
            return self.fetch_schedule(params.get("team", "upcoming cricket matches"))
        elif action_type == 'fetch_player_stats':
            return self.fetch_player_stats(params.get("player", ""))
        
        return {"success": False, "error": f"Unknown sports action: {action_type}"}

    def fetch_scores(self, query: str) -> Dict[str, Any]:
        """Fetch live scores via browser search"""
        logger.info(f"Fetching cricket scores for: {query}")
        # We'll use the browser search to find the scores
        return self.browser.search(f"{query}")

    def fetch_news(self, query: str) -> Dict[str, Any]:
        """Fetch cricket news"""
        logger.info(f"Fetching cricket news: {query}")
        return self.browser.search(f"{query}")

    def fetch_schedule(self, query: str) -> Dict[str, Any]:
        """Fetch cricket schedule"""
        logger.info(f"Fetching cricket schedule: {query}")
        return self.browser.search(f"{query}")

    def fetch_player_stats(self, player_name: str) -> Dict[str, Any]:
        """Fetch specific player statistics"""
        if not player_name:
            return {"success": False, "error": "No player name provided"}
        logger.info(f"Fetching stats for player: {player_name}")
        return self.browser.search(f"{player_name} career stats")
