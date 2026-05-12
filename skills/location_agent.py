"""
Location Agent Skill
=====================
Handles location discovery, nearest landmark search (airports, etc.),
and location-based utility for JARVIS.
"""

import os
import requests
from typing import Dict, Any, List, Optional
from utils.logger import get_logger
from config.settings import Settings

logger = get_logger(__name__)
settings = Settings()

class LocationAgent:
    """AGI Location Agent — Knows where the Boss is and what's nearby."""

    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self.user_name = getattr(settings, 'USER_NAME', 'Boss')
        logger.info("✓ Location Agent initialized")

    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Route location actions"""
        handlers = {
            'location_get_current': self.get_current_location,
            'location_find_nearest': self.find_nearest_landmark,
            'location_get_airport': self.get_nearest_airport,
        }
        
        handler = handlers.get(action_type)
        if handler:
            return handler(params)
        return {"success": False, "error": f"Unknown location action: {action_type}"}

    def get_current_location(self, params: Dict = None) -> Dict[str, Any]:
        """Discover current location via IP (High accuracy fallback)"""
        try:
            # Try to get from preferences first (if static)
            if self.brain and hasattr(self.brain, 'boss_prefs'):
                saved = self.brain.boss_prefs.get('locations.last_known')
                if saved: return {"success": True, "location": saved, "source": "preferences"}
            
            # Dynamic discovery via IP-API (Free, no key required for low volume)
            res = requests.get("http://ip-api.com/json/", timeout=5)
            if res.status_code == 200:
                data = res.json()
                loc = f"{data.get('city')}, {data.get('country')}"
                lat_lon = f"{data.get('lat')},{data.get('lon')}"
                
                # Update preferences
                if self.brain and hasattr(self.brain, 'boss_prefs'):
                    self.brain.boss_prefs.set('locations.last_known', loc)
                
                return {"success": True, "location": loc, "lat_lon": lat_lon, "source": "ip-discovery"}
            
            return {"success": False, "error": "Could not determine location automatically."}
        except Exception as e:
            logger.error(f"Location discovery failed: {e}")
            return {"success": False, "error": str(e)}

    def get_nearest_airport(self, params: Dict) -> Dict[str, Any]:
        """Specialized handler for the 'Nearest Airport' request"""
        loc_res = self.get_current_location()
        location = loc_res.get('location', 'Your current location')
        
        # We'll use a search-based approach to find the nearest airport 
        # as it provides the most up-to-date and accurate info without complex GIS libs
        query = f"nearest airport to {location}"
        logger.info(f"Searching for: {query}")
        
        if self.brain:
            res = self.brain.execute_action("browser_search", {"query": query})
            # Also try to get a more structured answer via reasoning if possible
            return {
                "success": True, 
                "message": f"I'm searching for the nearest airport to {location}, {self.user_name}. I'll find the best options for you right now.",
                "data": res
            }
        
        return {"success": False, "error": "Brain context missing for search."}

    def find_nearest_landmark(self, params: Dict) -> Dict[str, Any]:
        """Find nearest X (restaurant, hospital, etc.)"""
        landmark = params.get('landmark', 'landmark')
        loc_res = self.get_current_location()
        location = loc_res.get('location', 'Your current location')
        
        query = f"nearest {landmark} to {location}"
        if self.brain:
            self.brain.execute_action("browser_search", {"query": query})
            return {"success": True, "message": f"Locating the nearest {landmark} for you, {self.user_name}."}
        
        return {"success": False, "error": "Brain context missing."}

