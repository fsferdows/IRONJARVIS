"""
Life Assistant Skill for JARVIS
==============================
Handles daily life tasks:
- Booking meetings and tickets
- Managing schedules and to-do lists
- Organizing travel and logistics
- Financial tracking assistance

Allows JARVIS to act as a true personal concierge.
"""

import os
import json
import re
from datetime import datetime
from typing import Dict, Any, List
from utils.logger import get_logger
from config.settings import Settings

logger = get_logger(__name__)
settings = Settings()

class LifeAssistant:
    """True Personal Concierge — manages the USER's daily life tasks"""

    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self.data_dir = os.path.join(os.path.expanduser("~"), "Desktop", "JARVIS_Apps", "Life_Data")
        os.makedirs(self.data_dir, exist_ok=True)
        
        self.todo_file = os.path.join(self.data_dir, "todo_list.json")
        self.schedule_file = os.path.join(self.data_dir, "schedule.json")
        
        self._load_data()
        logger.info(f"✓ Life Assistant initialized.")

    def _load_data(self):
        if not os.path.exists(self.todo_file):
            with open(self.todo_file, "w") as f: json.dump([], f)
        if not os.path.exists(self.schedule_file):
            with open(self.schedule_file, "w") as f: json.dump({}, f)

    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Route concierge actions"""
        handlers = {
            'book_meeting': self.book_meeting,
            'book_ticket': self.book_ticket,
            'add_task': self.add_to_do,
            'list_tasks': self.list_to_dos,
            'plan_travel': self.plan_travel,
            'daily_summary': self.get_daily_summary
        }
        
        handler = handlers.get(action_type)
        if handler:
            return handler(params)
        return {"success": False, "error": f"Unknown concierge action: {action_type}"}

    def book_meeting(self, params: Dict) -> Dict[str, Any]:
        """Research and prepare for booking a meeting"""
        topic = params.get("topic", "Meeting")
        with_whom = params.get("person", "Unspecified")
        
        prompt = f"Find the best way to book a meeting with {with_whom} regarding {topic}. Suggest appropriate platforms (Calendly, Google Calendar, etc.) and provide direct links if possible."
        
        # We use the brain to research and then the browser to open links
        res = self.brain.execute_action("search_google", {"query": f"how to book meeting with {with_whom}"})
        
        return {
            "success": True,
            "message": f"I've initiated the meeting research for {topic} with {with_whom}. I will assist you with the booking links.",
            "data": res
        }

    def book_ticket(self, params: Dict) -> Dict[str, Any]:
        """Assist in booking tickets (movies, flights, etc.)"""
        item = params.get("item", "ticket")
        dest = params.get("destination", "")
        
        query = f"book {item} to {dest}" if dest else f"book {item}"
        
        # Use browser to find options
        res = self.brain.execute_action("search_google", {"query": query})
        
        return {
            "success": True,
            "message": f"Searching for the best {item} booking options, Boss. I'll present the top results for you to confirm.",
            "data": res
        }

    def add_to_do(self, params: Dict) -> Dict[str, Any]:
        """Add a task to the personal to-do list"""
        task = params.get("task", "")
        if not task: return {"success": False, "error": "No task provided"}
        
        with open(self.todo_file, "r") as f: todos = json.load(f)
        todos.append({
            "task": task,
            "created": datetime.now().isoformat(),
            "status": "pending"
        })
        with open(self.todo_file, "w") as f: json.dump(todos, f, indent=2)
        
        return {"success": True, "message": f"Added to your list: {task}"}

    def list_to_dos(self, params: Dict) -> Dict[str, Any]:
        """List current to-do tasks"""
        with open(self.todo_file, "r") as f: todos = json.load(f)
        if not todos: return {"success": True, "message": "Your to-do list is empty, Boss."}
        
        lines = [f"{i+1}. {t['task']} ({t['status']})" for i, t in enumerate(todos)]
        return {"success": True, "message": "Here is your to-do list:\n" + "\n".join(lines)}

    def plan_travel(self, params: Dict) -> Dict[str, Any]:
        """Create a travel itinerary"""
        dest = params.get("destination", "Paris")
        days = params.get("days", 3)
        
        prompt = f"Create a detailed and premium {days}-day travel itinerary for {dest}. Include high-end dining, key landmarks, and efficient routes."
        
        response = self.brain._query_llm(prompt, user_command=f"Travel plan: {dest}")
        
        return {
            "success": True,
            "message": f"Boss, I've curated a bespoke {days}-day itinerary for your trip to {dest}.",
            "itinerary": response
        }

    def get_daily_summary(self, params: Dict) -> Dict[str, Any]:
        """Get a summary of the day's tasks and schedule"""
        # This will combine todo list, news, and weather
        todos = self.list_to_dos({})["message"]
        
        return {
            "success": True,
            "message": f"Good morning, Boss. {todos}\nToday's weather and top news are also being prepared."
        }
