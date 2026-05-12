"""
AGI Persistent Memory for JARVIS
=================================
World-class long-term memory system:
- Full conversation history with summarization
- User behavior profiling & intent prediction
- Command pattern learning & auto-suggestions
- Semantic search across all past interactions
- Project & app tracking
- Context-aware recall with relevance scoring
- Preference evolution over time
- Session analytics & productivity insights
"""

import json
import os
import time
import re
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from collections import Counter, defaultdict
from utils.logger import get_logger

logger = get_logger(__name__)


class PersistentMemory:
    """AGI-grade long-term memory for JARVIS — remembers EVERYTHING across sessions"""

    def __init__(self, memory_dir: str = None):
        self.memory_dir = Path(memory_dir) if memory_dir else Path.home() / '.jarvis' / 'memory'
        self.memory_dir.mkdir(parents=True, exist_ok=True)
        
        # Core memory files
        self.conversations_file = self.memory_dir / 'conversations.json'
        self.preferences_file = self.memory_dir / 'preferences.json'
        self.patterns_file = self.memory_dir / 'patterns.json'
        self.facts_file = self.memory_dir / 'facts.json'
        self.sessions_file = self.memory_dir / 'sessions.json'
        self.projects_file = self.memory_dir / 'projects.json'
        self.behavior_file = self.memory_dir / 'behavior_profile.json'
        self.tasks_file = self.memory_dir / 'tasks.json'
        
        # Load from disk
        self.conversations = self._load_json(self.conversations_file, [])
        self.preferences = self._load_json(self.preferences_file, {})
        self.patterns = self._load_json(self.patterns_file, {"commands": {}, "time_patterns": {}, "sequences": []})
        self.facts = self._load_json(self.facts_file, {})
        self.sessions = self._load_json(self.sessions_file, [])
        self.projects = self._load_json(self.projects_file, {})
        self.behavior = self._load_json(self.behavior_file, {
            "personality_traits": {},
            "work_hours": {},
            "common_topics": {},
            "language_preference": "english",
            "command_style": "natural",
            "mood_history": [],
            "productivity_score": 0,
            "total_interactions": 0,
        })
        self.tasks = self._load_json(self.tasks_file, {"active": [], "completed": [], "pending": []})
        
        # Current session
        self.current_session = {
            "start": datetime.now().isoformat(),
            "commands": [],
            "topics": [],
            "apps_used": [],
            "mood_trend": [],
        }
        
        # In-memory conversation context
        self.context_window = []
        self.max_context = 30  # Last N conversation turns
        self.max_stored_conversations = 2000  # Much larger storage
        
        # Behavior tracking
        self._interaction_count_session = 0
        self._last_command_time = None
        self._command_sequence = []  # Track command chains

        logger.info(f"✓ AGI Memory initialized — {len(self.conversations)} conversations, "
                    f"{len(self.facts)} facts, {len(self.projects)} projects loaded")

    def _load_json(self, path: Path, default: Any) -> Any:
        """Load JSON from file with fallback"""
        if path.exists():
            try:
                return json.loads(path.read_text())
            except Exception:
                pass
        return default

    def _save_json(self, path: Path, data: Any):
        """Save JSON to file"""
        try:
            path.write_text(json.dumps(data, indent=2, default=str))
        except Exception as e:
            logger.error(f"Memory save error: {e}")

    # ═══════════════════════════════════════════════════════════════════
    #  CORE: Add and Recall Interactions
    # ═══════════════════════════════════════════════════════════════════

    def add_user_message(self, message: str):
        """Buffer user message for the current turn"""
        self._current_user_msg = message

    def add_assistant_message(self, message: str, actions: List[Dict] = None):
        """Complete the turn by adding the assistant's response"""
        user_msg = getattr(self, '_current_user_msg', '')
        if user_msg:
            self.add_interaction(user_msg, message, actions=actions)
            self._current_user_msg = '' 

    def add_interaction(self, user_message: str, assistant_response: str, 
                       actions: List[Dict] = None, metadata: Dict = None):
        """Record a conversation interaction with full learning"""
        now = datetime.now()
        
        interaction = {
            "timestamp": now.isoformat(),
            "user": user_message,
            "assistant": assistant_response,
            "actions": [a.get("type", "") for a in (actions or [])],
            "metadata": metadata or {},
            "hour": now.hour,
            "day": now.strftime("%A"),
        }
        
        # Add to current context
        self.context_window.append(interaction)
        if len(self.context_window) > self.max_context:
            self.context_window.pop(0)
        
        # Add to persistent storage
        self.conversations.append(interaction)
        if len(self.conversations) > self.max_stored_conversations:
            self.conversations = self.conversations[-self.max_stored_conversations:]
        
        # Track in current session
        self.current_session["commands"].append(user_message)
        self._interaction_count_session += 1
        self.behavior["total_interactions"] = self.behavior.get("total_interactions", 0) + 1
        
        # ─── LEARNING ─────────────────────────────────────────────────
        self._learn_pattern(user_message)
        self._learn_behavior(user_message, assistant_response, actions)
        self._track_command_sequence(user_message)
        self._extract_facts_from_conversation(user_message, assistant_response)
        
        self._last_command_time = now
        self._save_all()

    def get_context(self, max_turns: int = 15) -> List[Dict]:
        """Get recent conversation context"""
        context = []
        for turn in self.context_window[-max_turns:]:
            context.append({"role": "user", "content": turn["user"]})
            context.append({"role": "assistant", "content": turn["assistant"]})
        return context

    def get_context_string(self, max_turns: int = 10) -> str:
        """Get context as a formatted string for LLM prompts"""
        recent = self.context_window[-max_turns:]
        if not recent:
            return ""
        
        lines = ["[CONVERSATION CONTEXT]"]
        for turn in recent:
            lines.append(f"User: {turn['user']}")
            lines.append(f"JARVIS: {turn['assistant']}")
        
        return "\n".join(lines)

    # ═══════════════════════════════════════════════════════════════════
    #  FACTS: Remember & Recall User Facts
    # ═══════════════════════════════════════════════════════════════════

    def remember_fact(self, key: str, value: str):
        """Store a fact about the user"""
        self.facts[key] = {
            "value": value,
            "learned_at": datetime.now().isoformat(),
            "source": "explicit",
        }
        self._save_json(self.facts_file, self.facts)
        logger.info(f"📝 Remembered: {key} = {value}")

    def add_fact(self, key: str, value: str):
        """Alias for remember_fact to support brain.py"""
        return self.remember_fact(key, value)

    def recall_fact(self, key: str) -> Optional[str]:
        """Recall a stored fact"""
        fact = self.facts.get(key)
        return fact["value"] if fact else None

    def get_all_facts(self) -> Dict[str, str]:
        """Get all stored facts"""
        return {k: v["value"] for k, v in self.facts.items()}

    def search_facts(self, query: str, limit: int = None) -> List[Tuple[str, str]]:
        """Search facts by key or value"""
        query_lower = query.lower()
        results = []
        for key, info in self.facts.items():
            if query_lower in key.lower() or query_lower in str(info.get("value", "")).lower():
                results.append((key, info["value"]))
        return results[:limit] if limit else results

    # ═══════════════════════════════════════════════════════════════════
    #  PREFERENCES: Track & Evolve User Preferences
    # ═══════════════════════════════════════════════════════════════════

    def set_preference(self, key: str, value: Any):
        """Set a user preference"""
        self.preferences[key] = {
            "value": value,
            "updated_at": datetime.now().isoformat()
        }
        self._save_json(self.preferences_file, self.preferences)

    def get_preference(self, key: str, default: Any = None) -> Any:
        """Get a user preference"""
        pref = self.preferences.get(key)
        return pref["value"] if pref else default

    # ═══════════════════════════════════════════════════════════════════
    #  SEARCH: Semantic Search Across All Memory
    # ═══════════════════════════════════════════════════════════════════

    def search_conversations(self, query: str, limit: int = 10) -> List[Dict]:
        """Search past conversations with relevance scoring"""
        query_lower = query.lower()
        query_words = set(query_lower.split())
        results = []
        
        for conv in reversed(self.conversations):
            user_msg = conv.get("user", "").lower()
            assistant_msg = conv.get("assistant", "").lower()
            
            # Score based on word overlap
            msg_words = set(user_msg.split()) | set(assistant_msg.split())
            overlap = len(query_words & msg_words)
            
            # Exact substring match gets higher score
            exact_match = 1 if (query_lower in user_msg or query_lower in assistant_msg) else 0
            
            score = overlap + exact_match * 3
            
            if score > 0:
                conv_copy = dict(conv)
                conv_copy["relevance_score"] = score
                results.append(conv_copy)
                if len(results) >= limit:
                    break
        
        # Sort by relevance
        results.sort(key=lambda x: x.get("relevance_score", 0), reverse=True)
        return results

    # ═══════════════════════════════════════════════════════════════════
    #  BEHAVIOR LEARNING: Understand the Boss's Patterns
    # ═══════════════════════════════════════════════════════════════════

    def _learn_behavior(self, command: str, response: str, actions: List[Dict] = None):
        """Learn behavioral patterns from each interaction"""
        cmd_lower = command.lower()
        now = datetime.now()
        
        # Track work hours
        hour = str(now.hour)
        self.behavior.setdefault("work_hours", {})
        self.behavior["work_hours"][hour] = self.behavior["work_hours"].get(hour, 0) + 1
        
        # Track common topics
        topics = self._extract_topics(cmd_lower)
        self.behavior.setdefault("common_topics", {})
        for topic in topics:
            self.behavior["common_topics"][topic] = self.behavior["common_topics"].get(topic, 0) + 1
        
        # Track apps used
        if actions:
            for action in actions:
                action_type = action.get("type", "")
                if "system_open_app" in action_type:
                    app = action.get("params", {}).get("app", "")
                    if app:
                        self.current_session.setdefault("apps_used", []).append(app)
        
        # Detect language preference
        if any(c in cmd_lower for c in ['আমি', 'তুমি', 'কি', 'করো', 'হয়']):
            self.behavior["language_preference"] = "bangla"
        elif any(c in cmd_lower for c in ['mein', 'karo', 'kya', 'hai']):
            self.behavior["language_preference"] = "hindi"

    def _extract_topics(self, text: str) -> List[str]:
        """Extract conversation topics from text"""
        topic_keywords = {
            "coding": ["code", "program", "python", "javascript", "app", "website", "debug", "function"],
            "music": ["music", "song", "play", "spotify", "youtube"],
            "browsing": ["search", "google", "browse", "website", "url"],
            "system": ["volume", "brightness", "screenshot", "battery", "memory", "cpu"],
            "communication": ["message", "whatsapp", "telegram", "email", "send"],
            "media": ["video", "movie", "watch", "stream"],
            "work": ["project", "task", "deadline", "meeting", "schedule"],
            "security": ["security", "scan", "hack", "bug", "vulnerability"],
        }
        
        found = []
        for topic, keywords in topic_keywords.items():
            if any(kw in text for kw in keywords):
                found.append(topic)
        return found

    def _learn_pattern(self, command: str):
        """Learn from command patterns"""
        cmd_lower = command.lower().strip()
        
        # Track command frequency
        commands = self.patterns.setdefault("commands", {})
        
        # Extract the first 3 words as a pattern
        words = cmd_lower.split()[:3]
        pattern = " ".join(words)
        commands[pattern] = commands.get(pattern, 0) + 1
        
        # Track time patterns
        hour = str(datetime.now().hour)
        time_patterns = self.patterns.setdefault("time_patterns", {})
        time_patterns[hour] = time_patterns.get(hour, 0) + 1

    def _track_command_sequence(self, command: str):
        """Track sequences of commands for prediction"""
        self._command_sequence.append(command.lower().strip())
        if len(self._command_sequence) > 10:
            self._command_sequence.pop(0)
        
        # Record 2-command sequences
        if len(self._command_sequence) >= 2:
            seq = f"{self._command_sequence[-2]} -> {self._command_sequence[-1]}"
            sequences = self.patterns.setdefault("sequences", {})
            if isinstance(sequences, list):
                sequences = {}
                self.patterns["sequences"] = sequences
            sequences[seq] = sequences.get(seq, 0) + 1

    def _extract_facts_from_conversation(self, user_msg: str, assistant_msg: str):
        """Auto-extract facts from conversation"""
        msg_lower = user_msg.lower()
        
        # Name mentions
        name_patterns = [
            r"(?:my name is|i am|call me)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)",
            r"(?:i'm|i am)\s+(\d+)\s+years?\s+old",
        ]
        
        for pattern in name_patterns:
            match = re.search(pattern, user_msg, re.IGNORECASE)
            if match:
                if "name" in pattern:
                    self.remember_fact("user_name", match.group(1))
                elif "years" in pattern:
                    self.remember_fact("user_age", match.group(1))
        
        # Location
        loc_match = re.search(r"(?:i live in|i am from|i'm from|i am in|i'm in)\s+(.+?)(?:\.|$)", msg_lower)
        if loc_match:
            self.remember_fact("location", loc_match.group(1).strip())
        
        # Interests
        interest_match = re.search(r"(?:i like|i love|i enjoy|i prefer)\s+(.+?)(?:\.|$)", msg_lower)
        if interest_match:
            interest = interest_match.group(1).strip()
            existing = self.recall_fact("interests") or ""
            if interest not in existing:
                combined = f"{existing}, {interest}" if existing else interest
                self.remember_fact("interests", combined)

    # ═══════════════════════════════════════════════════════════════════
    #  PREDICTION: Suggest What the Boss Might Want Next
    # ═══════════════════════════════════════════════════════════════════

    def predict_next_command(self) -> Optional[str]:
        """Predict what the user might want to do next based on patterns"""
        if not self._command_sequence:
            return None
        
        last_cmd = self._command_sequence[-1]
        sequences = self.patterns.get("sequences", {})
        
        if isinstance(sequences, list):
            return None
        
        # Find commands that commonly follow the last command
        predictions = {}
        for seq, count in sequences.items():
            parts = seq.split(" -> ")
            if len(parts) == 2 and parts[0] == last_cmd:
                predictions[parts[1]] = count
        
        if predictions:
            best = max(predictions, key=predictions.get)
            if predictions[best] >= 2:  # Only predict if seen at least twice
                return best
        
        return None

    def get_time_based_suggestions(self) -> List[str]:
        """Suggest actions based on time of day patterns"""
        hour = str(datetime.now().hour)
        suggestions = []
        
        # Find most common commands at this hour
        hour_commands = {}
        for conv in self.conversations[-200:]:
            if conv.get("hour") == int(hour):
                cmd = conv.get("user", "")
                words = " ".join(cmd.lower().split()[:3])
                hour_commands[words] = hour_commands.get(words, 0) + 1
        
        for cmd, count in sorted(hour_commands.items(), key=lambda x: x[1], reverse=True)[:3]:
            if count >= 2:
                suggestions.append(cmd)
        
        return suggestions

    # ═══════════════════════════════════════════════════════════════════
    #  PROJECTS: Track Apps/Projects Created
    # ═══════════════════════════════════════════════════════════════════

    def add_project(self, name: str, project_type: str, path: str, description: str = ""):
        """Record a new project/app"""
        self.projects[name] = {
            "type": project_type,
            "path": path,
            "description": description,
            "created": datetime.now().isoformat(),
            "modifications": [],
            "status": "active",
        }
        self._save_json(self.projects_file, self.projects)
        logger.info(f"📁 Project tracked: {name}")

    def update_project(self, name: str, modification: str):
        """Record a modification to a project"""
        if name in self.projects:
            self.projects[name]["modifications"].append({
                "change": modification,
                "timestamp": datetime.now().isoformat()
            })
            self._save_json(self.projects_file, self.projects)

    def get_project(self, name: str) -> Optional[Dict]:
        """Get project details"""
        return self.projects.get(name)

    def list_projects(self) -> List[Dict]:
        """List all projects"""
        return [{"name": k, **v} for k, v in self.projects.items()]

    # ═══════════════════════════════════════════════════════════════════
    #  TASKS: Track Pending Tasks
    # ═══════════════════════════════════════════════════════════════════

    def add_task(self, description: str, priority: str = "normal"):
        """Add a task"""
        task = {
            "id": len(self.tasks.get("active", [])) + 1,
            "description": description,
            "priority": priority,
            "created": datetime.now().isoformat(),
            "status": "pending",
        }
        self.tasks.setdefault("active", []).append(task)
        self._save_json(self.tasks_file, self.tasks)
        return task

    def complete_task(self, task_id: int):
        """Mark a task as completed"""
        for i, task in enumerate(self.tasks.get("active", [])):
            if task.get("id") == task_id:
                task["status"] = "completed"
                task["completed_at"] = datetime.now().isoformat()
                self.tasks.setdefault("completed", []).append(task)
                self.tasks["active"].pop(i)
                self._save_json(self.tasks_file, self.tasks)
                return True
        return False

    def get_active_tasks(self) -> List[Dict]:
        """Get all active tasks"""
        return self.tasks.get("active", [])

    # ═══════════════════════════════════════════════════════════════════
    #  ANALYTICS: Provide Insights
    # ═══════════════════════════════════════════════════════════════════

    def get_command_frequency(self, top_n: int = 10) -> List[tuple]:
        """Get most frequently used commands"""
        counter = Counter()
        for cmd, count in self.patterns.get("commands", {}).items():
            counter[cmd] = count
        return counter.most_common(top_n)

    def get_active_hours(self) -> Dict[str, int]:
        """Get usage patterns by hour"""
        return self.patterns.get("time_patterns", {})

    def get_behavior_profile(self) -> Dict[str, Any]:
        """Get the Boss's behavior profile"""
        profile = {
            "total_interactions": self.behavior.get("total_interactions", 0),
            "language_preference": self.behavior.get("language_preference", "english"),
            "top_topics": sorted(
                self.behavior.get("common_topics", {}).items(),
                key=lambda x: x[1], reverse=True
            )[:5],
            "most_active_hours": sorted(
                self.behavior.get("work_hours", {}).items(),
                key=lambda x: x[1], reverse=True
            )[:5],
            "facts_known": len(self.facts),
            "projects_tracked": len(self.projects),
        }
        return profile

    # ═══════════════════════════════════════════════════════════════════
    #  SESSION MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════

    def end_session(self):
        """End the current session and save"""
        self.current_session["end"] = datetime.now().isoformat()
        self.current_session["total_commands"] = len(self.current_session.get("commands", []))
        
        self.sessions.append(self.current_session)
        if len(self.sessions) > 100:
            self.sessions = self.sessions[-100:]
        
        self._save_all()
        logger.info(f"📝 Session ended — {self.current_session['total_commands']} commands processed")

    def _save_all(self):
        """Save all memory to disk"""
        self._save_json(self.conversations_file, self.conversations)
        self._save_json(self.preferences_file, self.preferences)
        self._save_json(self.patterns_file, self.patterns)
        self._save_json(self.sessions_file, self.sessions)
        self._save_json(self.behavior_file, self.behavior)
        self._save_json(self.tasks_file, self.tasks)

    def get_summary(self) -> Dict[str, Any]:
        """Get memory summary"""
        return {
            "total_conversations": len(self.conversations),
            "total_sessions": len(self.sessions),
            "facts_stored": len(self.facts),
            "preferences_stored": len(self.preferences),
            "projects_tracked": len(self.projects),
            "active_tasks": len(self.tasks.get("active", [])),
            "current_context_size": len(self.context_window),
            "top_commands": self.get_command_frequency(5),
            "behavior_profile": self.get_behavior_profile(),
        }

    def get_memory_report(self) -> str:
        """Generate a human-readable memory report"""
        summary = self.get_summary()
        profile = summary["behavior_profile"]
        
        lines = [
            f"Total Interactions: {summary['total_conversations']}",
            f"Facts Known About Boss: {summary['facts_stored']}",
            f"Projects Tracked: {summary['projects_tracked']}",
            f"Active Tasks: {summary['active_tasks']}",
            f"Language Preference: {profile['language_preference']}",
        ]
        
        # Top commands
        if summary["top_commands"]:
            lines.append("Most Used Commands:")
            for cmd, count in summary["top_commands"]:
                lines.append(f"  - '{cmd}' ({count}x)")
        
        # Facts
        if self.facts:
            lines.append("Known Facts:")
            for key, info in list(self.facts.items())[:5]:
                lines.append(f"  - {key}: {info['value']}")
        
        return "\n".join(lines)
