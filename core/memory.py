"""
Conversation Memory Module
Manages conversation context and history
"""

from typing import List, Dict, Any
from datetime import datetime
from collections import deque
from utils.logger import get_logger

logger = get_logger(__name__)


class ConversationMemory:
    """Manages conversation history and context"""
    
    def __init__(self, max_history: int = 50):
        self.max_history = max_history
        self.messages = deque(maxlen=max_history)
        self.session_start = datetime.now()
    
    def add_user_message(self, message: str):
        """Add user message to history"""
        self.messages.append({
            'role': 'user',
            'content': message,
            'timestamp': datetime.now().isoformat()
        })
        logger.debug(f"Added user message to memory: {message[:50]}...")
    
    def add_assistant_message(self, message: str):
        """Add assistant message to history"""
        self.messages.append({
            'role': 'assistant',
            'content': message,
            'timestamp': datetime.now().isoformat()
        })
        logger.debug(f"Added assistant message to memory: {message[:50]}...")
    
    def get_context(self, num_messages: int = 10) -> List[Dict[str, Any]]:
        """Get recent conversation context"""
        return list(self.messages)[-num_messages:]
    
    def get_all_messages(self) -> List[Dict[str, Any]]:
        """Get all messages"""
        return list(self.messages)
    
    def clear(self):
        """Clear conversation history"""
        self.messages.clear()
        logger.info("Conversation memory cleared")
    
    def get_session_duration(self) -> float:
        """Get session duration in minutes"""
        delta = datetime.now() - self.session_start
        return delta.total_seconds() / 60
    
    def search_history(self, keyword: str) -> List[Dict[str, Any]]:
        """Search conversation history for keyword"""
        results = []
        for msg in self.messages:
            if keyword.lower() in msg['content'].lower():
                results.append(msg)
        return results
