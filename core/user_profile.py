"""
User Profile & Personal Knowledge Base
Stores and learns comprehensive information about the user
Enables JARVIS to provide personalized assistance
"""

import json
import os
from typing import Dict, List, Any, Optional
from datetime import datetime
from collections import defaultdict
from utils.logger import get_logger

logger = get_logger("FS Ferdows")


class UserProfile:
    """Manages comprehensive user profile and personal knowledge"""
    
    def __init__(self, profile_file: Optional[str] = None):
        """Initialize user profile
        
        Args:
            profile_file: Path to profile JSON (default: data/user_profile.json)
        """
        if profile_file is None:
            profile_file = os.path.join(
                os.path.dirname(os.path.dirname(__file__)),
                'data',
                'user_profile.json'
            )
        
        self.profile_file = profile_file
        self.profile = self._load_profile()
    
    def _load_profile(self) -> Dict[str, Any]:
        """Load user profile from file"""
        try:
            if os.path.exists(self.profile_file):
                with open(self.profile_file, 'r') as f:
                    return json.load(f)
        except Exception as e:
            logger.warning(f"Could not load profile: {e}")
        
        # Create default profile structure
        return {
            "basic_info": {
                "name": "Friend",
                "timezone": "UTC",
                "preferred_language": "English,Bangla"
            },
            "preferences": {
                "apps": {},          # Favorite apps
                "music": {},         # Music preferences
                "news": {},          # News interests
                "communication": {}, # Preferred contact methods
                "times": {}          # Activity times
            },
            "behavior": {
                "morning_routine": [],
                "evening_routine": [],
                "work_hours": {},
                "break_times": []
            },
            "contacts": {},          # Important people
            "interests": [],         # Topics of interest
            "skills": [],           # Skills JARVIS has learned
            "commands": {},         # Command frequencies
            "patterns": {},         # Usage patterns
            "shortcuts": {},        # Custom shortcuts
            "automations": {},      # Automated tasks
            "notifications": {      # Notification preferences
                "enabled": True,
                "quiet_hours": {}
            },
            "privacy": {
                "data_retention": 90,  # Days
                "auto_delete": True,
                "share_data": False
            },
            "created_at": datetime.now().isoformat(),
            "last_updated": datetime.now().isoformat()
        }
    
    def _save_profile(self) -> bool:
        """Save profile to file"""
        try:
            os.makedirs(os.path.dirname(self.profile_file), exist_ok=True)
            self.profile["last_updated"] = datetime.now().isoformat()
            with open(self.profile_file, 'w') as f:
                json.dump(self.profile, f, indent=2)
            return True
        except Exception as e:
            logger.error(f"Could not save profile: {e}")
            return False
    
    # ==================== BASIC INFO ====================
    
    def set_name(self, name: str) -> bool:
        """Set user's name"""
        try:
            self.profile["basic_info"]["name"] = name.strip()
            return self._save_profile()
        except Exception as e:
            logger.error(f"Error setting name: {e}")
            return False
    
    def get_name(self) -> str:
        """Get user's name"""
        return self.profile.get("basic_info", {}).get("name", "Friend")
    
    def set_timezone(self, timezone: str) -> bool:
        """Set user's timezone"""
        try:
            self.profile["basic_info"]["timezone"] = timezone
            return self._save_profile()
        except Exception as e:
            logger.error(f"Error setting timezone: {e}")
            return False
    
    # ==================== PREFERENCES ====================
    
    def record_app_usage(self, app_name: str, frequency: int = 1) -> bool:
        """Record app usage to learn favorites"""
        try:
            apps = self.profile["preferences"]["apps"]
            if app_name not in apps:
                apps[app_name] = {"count": 0, "last_used": None}
            
            apps[app_name]["count"] += frequency
            apps[app_name]["last_used"] = datetime.now().isoformat()
            return self._save_profile()
        except Exception as e:
            logger.error(f"Error recording app usage: {e}")
            return False
    
    def get_favorite_apps(self, limit: int = 5) -> List[str]:
        """Get most frequently used apps"""
        try:
            apps = self.profile["preferences"]["apps"]
            sorted_apps = sorted(
                apps.items(),
                key=lambda x: x[1]["count"],
                reverse=True
            )
            return [app[0] for app in sorted_apps[:limit]]
        except Exception as e:
            logger.warning(f"Error getting favorite apps: {e}")
            return []
    
    def record_music_preference(self, genre: str, artist: Optional[str] = None, 
                               service: str = "spotify") -> bool:
        """Record music preferences"""
        try:
            music = self.profile["preferences"]["music"]
            
            if service not in music:
                music[service] = {"genres": {}, "artists": {}, "songs": {}}
            
            if genre:
                music[service]["genres"][genre] = music[service]["genres"].get(genre, 0) + 1
            
            if artist:
                music[service]["artists"][artist] = music[service]["artists"].get(artist, 0) + 1
            
            return self._save_profile()
        except Exception as e:
            logger.error(f"Error recording music preference: {e}")
            return False
    
    def set_communication_preference(self, contact_name: str, method: str) -> bool:
        """Set preferred way to contact someone
        
        Args:
            contact_name: Person's name
            method: 'whatsapp', 'email', 'sms', 'telegram', 'imessage'
        """
        try:
            comm = self.profile["preferences"]["communication"]
            if contact_name not in comm:
                comm[contact_name] = {}
            comm[contact_name]["preferred_method"] = method
            return self._save_profile()
        except Exception as e:
            logger.error(f"Error setting communication preference: {e}")
            return False
    
    def get_communication_preference(self, contact_name: str) -> Optional[str]:
        """Get preferred communication method for a contact"""
        try:
            return self.profile["preferences"]["communication"].get(
                contact_name, {}
            ).get("preferred_method")
        except Exception as e:
            logger.warning(f"Error getting communication preference: {e}")
            return None
    
    # ==================== BEHAVIOR PATTERNS ====================
    
    def set_morning_routine(self, tasks: List[str]) -> bool:
        """Set morning routine (apps to open, tasks to do)"""
        try:
            self.profile["behavior"]["morning_routine"] = tasks
            return self._save_profile()
        except Exception as e:
            logger.error(f"Error setting morning routine: {e}")
            return False
    
    def set_evening_routine(self, tasks: List[str]) -> bool:
        """Set evening routine"""
        try:
            self.profile["behavior"]["evening_routine"] = tasks
            return self._save_profile()
        except Exception as e:
            logger.error(f"Error setting evening routine: {e}")
            return False
    
    def get_morning_routine(self) -> List[str]:
        """Get morning routine tasks"""
        return self.profile.get("behavior", {}).get("morning_routine", [])
    
    def get_evening_routine(self) -> List[str]:
        """Get evening routine tasks"""
        return self.profile.get("behavior", {}).get("evening_routine", [])
    
    def set_work_hours(self, start: str, end: str, days: Optional[List[str]] = None) -> bool:
        """Set work hours
        
        Args:
            start: Start time (e.g., "09:00")
            end: End time (e.g., "17:00")
            days: Days of work (e.g., ["Monday", "Tuesday", ...])
        """
        try:
            if days is None:
                days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
            
            self.profile["behavior"]["work_hours"] = {
                "start": start,
                "end": end,
                "days": days
            }
            return self._save_profile()
        except Exception as e:
            logger.error(f"Error setting work hours: {e}")
            return False
    
    def is_working_hours(self) -> bool:
        """Check if current time is within work hours"""
        try:
            from datetime import datetime as dt
            now = dt.now()
            work_hours = self.profile["behavior"]["work_hours"]
            
            if not work_hours:
                return True  # If not set, assume always working
            
            # Check if today is a work day
            day_name = now.strftime("%A")
            if day_name not in work_hours.get("days", []):
                return False
            
            # Check if time is within work hours
            start_time = dt.strptime(work_hours["start"], "%H:%M").time()
            end_time = dt.strptime(work_hours["end"], "%H:%M").time()
            
            return start_time <= now.time() <= end_time
        except Exception as e:
            logger.warning(f"Error checking work hours: {e}")
            return True
    
    # ==================== INTERESTS & SKILLS ====================
    
    def add_interest(self, topic: str) -> bool:
        """Add a topic of interest"""
        try:
            interests = self.profile["interests"]
            if topic not in interests:
                interests.append(topic)
            return self._save_profile()
        except Exception as e:
            logger.error(f"Error adding interest: {e}")
            return False
    
    def get_interests(self) -> List[str]:
        """Get all interests"""
        return self.profile.get("interests", [])
    
    def record_skill_usage(self, skill_name: str) -> bool:
        """Record when JARVIS uses a skill"""
        try:
            skills = self.profile["skills"]
            if skill_name not in skills:
                skills.append(skill_name)
            return self._save_profile()
        except Exception as e:
            logger.error(f"Error recording skill: {e}")
            return False
    
    # ==================== COMMAND PATTERNS ====================
    
    def record_command(self, command: str) -> bool:
        """Record command and learn from patterns"""
        try:
            command = command.lower().strip()
            commands = self.profile["commands"]
            if command not in commands:
                commands[command] = {"count": 0, "last_used": None}
            
            commands[command]["count"] += 1
            commands[command]["last_used"] = datetime.now().isoformat()
            
            # Autonomous Pattern Learning
            self._learn_behavior_patterns(command)
            
            # Save periodically
            if sum(c["count"] for c in commands.values()) % 10 == 0:
                self._save_profile()
            
            return True
        except Exception as e:
            logger.error(f"Error recording command: {e}")
            return False

    def _learn_behavior_patterns(self, command: str):
        """Analyze command to identify routines and interests automatically"""
        now = datetime.now()
        hour = now.hour
        
        # 1. Identify routine apps (if used at certain times)
        if "open" in command or "launch" in command:
            app = command.replace("open ", "").replace("launch ", "").strip()
            if app:
                self.record_app_usage(app)
                
                # Morning Routine (6am - 11am)
                if 6 <= hour <= 11:
                    routine = self.profile["behavior"]["morning_routine"]
                    if app not in routine:
                        routine.append(app)
                        logger.info(f"[LEARNED] Added {app} to morning routine.")
                
                # Evening Routine (6pm - 12pm)
                elif 18 <= hour <= 23:
                    routine = self.profile["behavior"]["evening_routine"]
                    if app not in routine:
                        routine.append(app)
                        logger.info(f"[LEARNED] Added {app} to evening routine.")

        # 2. Identify Interests (if searched or asked about)
        if "search" in command or "what is" in command or "who is" in command:
            topic = command.replace("search ", "").replace("what is ", "").replace("who is ", "").strip()
            if len(topic) > 3 and topic not in self.profile["interests"]:
                self.profile["interests"].append(topic)
                logger.info(f"[LEARNED] New interest identified: {topic}")

        # 3. Frequency patterns
        patterns = self.profile.setdefault("patterns", {})
        time_slot = f"hour_{hour}"
        patterns.setdefault(time_slot, {})
        patterns[time_slot][command] = patterns[time_slot].get(command, 0) + 1
    
    def get_frequent_commands(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get most frequently used commands"""
        try:
            commands = self.profile["commands"]
            sorted_commands = sorted(
                commands.items(),
                key=lambda x: x[1]["count"],
                reverse=True
            )
            return [
                {"command": cmd[0], "count": cmd[1]["count"]}
                for cmd in sorted_commands[:limit]
            ]
        except Exception as e:
            logger.warning(f"Error getting frequent commands: {e}")
            return []
    
    # ==================== CUSTOM SHORTCUTS ====================
    
    def create_shortcut(self, name: str, action: str) -> bool:
        """Create a custom shortcut
        
        Args:
            name: Shortcut name (e.g., "morning")
            action: What to do (e.g., "open safari and spotify")
        """
        try:
            self.profile["shortcuts"][name] = {
                "action": action,
                "created": datetime.now().isoformat(),
                "usage_count": 0
            }
            return self._save_profile()
        except Exception as e:
            logger.error(f"Error creating shortcut: {e}")
            return False
    
    def get_shortcut(self, name: str) -> Optional[str]:
        """Get shortcut action"""
        try:
            shortcut = self.profile["shortcuts"].get(name)
            if shortcut:
                # Increment usage count
                shortcut["usage_count"] = shortcut.get("usage_count", 0) + 1
                self._save_profile()
                return shortcut["action"]
            return None
        except Exception as e:
            logger.warning(f"Error getting shortcut: {e}")
            return None
    
    def list_shortcuts(self) -> Dict[str, str]:
        """List all shortcuts"""
        try:
            return {
                name: shortcut["action"]
                for name, shortcut in self.profile.get("shortcuts", {}).items()
            }
        except Exception as e:
            logger.warning(f"Error listing shortcuts: {e}")
            return {}
    
    # ==================== AUTOMATIONS ====================
    
    def create_automation(self, trigger: str, action: str) -> bool:
        """Create an automation rule
        
        Args:
            trigger: When to trigger (e.g., "at 9am", "when I arrive home")
            action: What to do (e.g., "open calendar and email")
        """
        try:
            automation_id = f"auto_{len(self.profile['automations']) + 1}"
            self.profile["automations"][automation_id] = {
                "trigger": trigger,
                "action": action,
                "enabled": True,
                "created": datetime.now().isoformat()
            }
            return self._save_profile()
        except Exception as e:
            logger.error(f"Error creating automation: {e}")
            return False
    
    def get_automations(self, enabled_only: bool = True) -> Dict[str, Dict[str, Any]]:
        """Get all automations"""
        try:
            automations = self.profile.get("automations", {})
            if enabled_only:
                return {
                    k: v for k, v in automations.items()
                    if v.get("enabled", True)
                }
            return automations
        except Exception as e:
            logger.warning(f"Error getting automations: {e}")
            return {}
    
    # ==================== NOTIFICATIONS ====================
    
    def set_quiet_hours(self, start: str, end: str) -> bool:
        """Set quiet hours (no notifications)
        
        Args:
            start: Start time (e.g., "22:00")
            end: End time (e.g., "07:00")
        """
        try:
            self.profile["notifications"]["quiet_hours"] = {
                "start": start,
                "end": end
            }
            return self._save_profile()
        except Exception as e:
            logger.error(f"Error setting quiet hours: {e}")
            return False
    
    def is_quiet_hours(self) -> bool:
        """Check if currently in quiet hours"""
        try:
            from datetime import datetime as dt
            now = dt.now()
            quiet_hours = self.profile["notifications"].get("quiet_hours", {})
            
            if not quiet_hours:
                return False
            
            start = dt.strptime(quiet_hours["start"], "%H:%M").time()
            end = dt.strptime(quiet_hours["end"], "%H:%M").time()
            
            if start < end:
                return start <= now.time() <= end
            else:  # Quiet hours cross midnight
                return now.time() >= start or now.time() <= end
        except Exception as e:
            logger.warning(f"Error checking quiet hours: {e}")
            return False
    
    # ==================== PROFILE SUMMARY ====================
    
    def get_profile_summary(self) -> Dict[str, Any]:
        """Get a summary of the user profile"""
        return {
            "name": self.get_name(),
            "favorite_apps": self.get_favorite_apps(),
            "interests": self.get_interests(),
            "shortcuts": list(self.list_shortcuts().keys()),
            "automations": len(self.get_automations()),
            "total_commands": sum(
                c["count"] for c in self.profile.get("commands", {}).values()
            )
        }
    
    def export_profile(self) -> Dict[str, Any]:
        """Export full profile"""
        return self.profile
    
    def reset_profile(self) -> bool:
        """Reset profile to defaults"""
        try:
            self.profile = self._load_profile()
            return self._save_profile()
        except Exception as e:
            logger.error(f"Error resetting profile: {e}")
            return False


# Global instance
_user_profile = None


def get_user_profile() -> UserProfile:
    """Get or create the global user profile instance"""
    global _user_profile
    if _user_profile is None:
        _user_profile = UserProfile()
        # Set Fs Ferdows as the boss
        _user_profile.set_name("Fs Ferdows")
        _user_profile.profile["basic_info"]["title"] = "Boss"
        _user_profile.profile["basic_info"]["authority"] = "Maximum"
    return _user_profile
