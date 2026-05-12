"""
Task Scheduler Module
Handles reminders and scheduled tasks
"""

import schedule
import threading
import time
from datetime import datetime, timedelta
from typing import Callable, Dict, List
from utils.logger import get_logger

logger = get_logger(__name__)


class TaskScheduler:
    """Manages scheduled tasks and reminders"""
    
    def __init__(self):
        self.running = False
        self.thread = None
        self.scheduled_tasks: List[Dict] = []
        
    def start(self):
        """Start the scheduler"""
        if not self.running:
            self.running = True
            self.thread = threading.Thread(target=self._run, daemon=True)
            self.thread.start()
            logger.info("Task scheduler started")
    
    def stop(self):
        """Stop the scheduler"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=2)
        logger.info("Task scheduler stopped")
    
    def _run(self):
        """Run scheduler loop"""
        while self.running:
            schedule.run_pending()
            time.sleep(1)
    
    def add_reminder(self, message: str, delay_minutes: int, callback: Callable):
        """Add a reminder"""
        def reminder_task():
            logger.info(f"Reminder triggered: {message}")
            callback(message)
        
        schedule_time = (datetime.now() + timedelta(minutes=delay_minutes)).strftime("%H:%M")
        schedule.every().day.at(schedule_time).do(reminder_task).tag(message)
        
        task_info = {
            'type': 'reminder',
            'message': message,
            'time': schedule_time,
            'created': datetime.now().isoformat()
        }
        self.scheduled_tasks.append(task_info)
        
        logger.info(f"Reminder scheduled for {schedule_time}: {message}")
        return task_info
    
    def add_recurring_task(self, task_name: str, interval_minutes: int, callback: Callable):
        """Add a recurring task"""
        schedule.every(interval_minutes).minutes.do(callback).tag(task_name)
        
        task_info = {
            'type': 'recurring',
            'name': task_name,
            'interval': interval_minutes,
            'created': datetime.now().isoformat()
        }
        self.scheduled_tasks.append(task_info)
        
        logger.info(f"Recurring task added: {task_name} (every {interval_minutes} minutes)")
        return task_info
    
    def cancel_task(self, tag: str):
        """Cancel a task by tag"""
        schedule.clear(tag)
        self.scheduled_tasks = [t for t in self.scheduled_tasks 
                               if t.get('message') != tag and t.get('name') != tag]
        logger.info(f"Task cancelled: {tag}")
    
    def get_scheduled_tasks(self) -> List[Dict]:
        """Get all scheduled tasks"""
        return self.scheduled_tasks
    
    def clear_all(self):
        """Clear all scheduled tasks"""
        schedule.clear()
        self.scheduled_tasks.clear()
        logger.info("All tasks cleared")
