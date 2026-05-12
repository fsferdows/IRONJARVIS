"""
Unified Memory Manager for JARVIS
===================================
Facade over all memory subsystems:
  - ConversationMemory (short-term, in-memory deque)
  - PersistentMemory (long-term, JSON-file backed)
  - Future: VectorMemory (semantic search via embeddings)

Provides a single interface for the rest of the system to:
  1. Record conversation turns
  2. Retrieve context for LLM prompts
  3. Store/recall facts
  4. Search across all memory
  5. Get user behavior insights

Usage:
    from core.memory_manager import MemoryManager
    
    mm = MemoryManager()
    mm.add_turn("What's the weather?", "It's 72°F and sunny.")
    context = mm.get_context(max_turns=10)
    mm.remember("user_city", "San Francisco")
"""

from typing import Any, Dict, List, Optional, Tuple
from utils.logger import get_logger

logger = get_logger(__name__)


class MemoryManager:
    """
    Unified memory interface for all JARVIS memory subsystems.
    
    Acts as a facade that delegates to the appropriate memory backend
    while keeping a consistent interface for consumers.
    """
    
    def __init__(self, conversation_memory=None, persistent_memory=None):
        """
        Initialize with concrete memory backends.
        
        Args:
            conversation_memory: ConversationMemory instance (short-term)
            persistent_memory: PersistentMemory instance (long-term)
        """
        self.conversation = conversation_memory
        self.persistent = persistent_memory
        logger.info("✓ Memory Manager initialized (unified memory interface)")
    
    # ═══════════════════════════════════════════════════════════════
    #  CORE: Record & Retrieve
    # ═══════════════════════════════════════════════════════════════
    
    def add_turn(self, user_msg: str, assistant_msg: str, 
                 actions: Optional[List[Dict]] = None,
                 metadata: Optional[Dict] = None):
        """
        Record a complete conversation turn across all memory subsystems.
        
        This is the PRIMARY method for recording interactions. Call this
        instead of calling individual memory backends directly.
        """
        # Short-term memory
        if self.conversation:
            self.conversation.add_user_message(user_msg)
            self.conversation.add_assistant_message(assistant_msg)
        
        # Long-term memory (with learning)
        if self.persistent:
            self.persistent.add_interaction(
                user_msg, assistant_msg, 
                actions=actions, metadata=metadata
            )
    
    def add_user_message(self, message: str):
        """Buffer a user message (for compatibility with existing code)."""
        if self.conversation:
            self.conversation.add_user_message(message)
        if self.persistent:
            self.persistent.add_user_message(message)
    
    def add_assistant_message(self, message: str):
        """Buffer an assistant message (for compatibility with existing code)."""
        if self.conversation:
            self.conversation.add_assistant_message(message)
        if self.persistent:
            self.persistent.add_assistant_message(message)
    
    def get_context(self, max_turns: int = 10) -> List[Dict]:
        """
        Get recent conversation context for LLM prompts.
        
        Prefers persistent memory (richer data) with conversation memory fallback.
        """
        if self.persistent:
            return self.persistent.get_context(max_turns)
        if self.conversation:
            return self.conversation.get_context(max_turns)
        return []
    
    def get_context_string(self, max_turns: int = 10) -> str:
        """Get context as a formatted string for LLM prompts."""
        if self.persistent and hasattr(self.persistent, 'get_context_string'):
            return self.persistent.get_context_string(max_turns)
        
        # Fallback: build from context list
        context = self.get_context(max_turns)
        if not context:
            return ""
        lines = ["[CONVERSATION CONTEXT]"]
        for entry in context:
            role = entry.get("role", "unknown")
            content = entry.get("content", "")
            lines.append(f"{role.capitalize()}: {content}")
        return "\n".join(lines)
    
    # ═══════════════════════════════════════════════════════════════
    #  FACTS: Remember & Recall
    # ═══════════════════════════════════════════════════════════════
    
    def remember(self, key: str, value: str):
        """Store a fact about the user."""
        if self.persistent:
            self.persistent.remember_fact(key, value)
        else:
            logger.warning(f"No persistent memory to store fact: {key}")
    
    def recall(self, key: str) -> Optional[str]:
        """Recall a stored fact."""
        if self.persistent:
            return self.persistent.recall_fact(key)
        return None
    
    def get_all_facts(self) -> Dict[str, str]:
        """Get all stored facts."""
        if self.persistent:
            return self.persistent.get_all_facts()
        return {}
    
    # Aliases for backward compatibility with brain.py
    def remember_fact(self, key: str, value: str):
        """Alias for remember()."""
        return self.remember(key, value)
    
    def recall_fact(self, key: str) -> Optional[str]:
        """Alias for recall()."""
        return self.recall(key)
    
    def add_fact(self, key: str, value: str):
        """Alias for remember()."""
        return self.remember(key, value)
    
    # ═══════════════════════════════════════════════════════════════
    #  SEARCH
    # ═══════════════════════════════════════════════════════════════
    
    def search(self, query: str, limit: int = 10) -> List[Dict]:
        """
        Search across all memory for relevant information.
        
        Currently searches persistent conversation history.
        Future: will also search vector memory for semantic matches.
        """
        results = []
        
        if self.persistent:
            results.extend(self.persistent.search_conversations(query, limit))
        
        return results[:limit]
    
    def search_facts(self, query: str, limit: int = None) -> List[Tuple[str, str]]:
        """Search facts by key or value."""
        if self.persistent:
            return self.persistent.search_facts(query, limit)
        return []
    
    # ═══════════════════════════════════════════════════════════════
    #  PREFERENCES
    # ═══════════════════════════════════════════════════════════════
    
    def set_preference(self, key: str, value: Any):
        """Set a user preference."""
        if self.persistent:
            self.persistent.set_preference(key, value)
    
    def get_preference(self, key: str, default: Any = None) -> Any:
        """Get a user preference."""
        if self.persistent:
            return self.persistent.get_preference(key, default)
        return default
    
    # ═══════════════════════════════════════════════════════════════
    #  PREDICTIONS & INSIGHTS
    # ═══════════════════════════════════════════════════════════════
    
    def predict_next_command(self) -> Optional[str]:
        """Predict what the user might want to do next."""
        if self.persistent:
            return self.persistent.predict_next_command()
        return None
    
    def get_behavior_profile(self) -> Dict[str, Any]:
        """Get the user's behavior profile."""
        if self.persistent:
            return self.persistent.get_behavior_profile()
        return {}
    
    # ═══════════════════════════════════════════════════════════════
    #  SESSION & HISTORY
    # ═══════════════════════════════════════════════════════════════
    
    def end_session(self):
        """End the current session and persist all data."""
        if self.persistent:
            self.persistent.end_session()
    
    def clear_conversation(self):
        """Clear short-term conversation history."""
        if self.conversation:
            self.conversation.clear()
    
    def get_summary(self) -> Dict[str, Any]:
        """Get a summary of all memory subsystems."""
        summary = {}
        
        if self.conversation:
            summary["conversation"] = {
                "message_count": len(self.conversation.messages),
                "session_duration_min": round(self.conversation.get_session_duration(), 1),
            }
        
        if self.persistent:
            summary["persistent"] = self.persistent.get_summary()
        
        return summary
    
    def get_memory_report(self) -> str:
        """Get a human-readable memory report."""
        if self.persistent:
            return self.persistent.get_memory_report()
        return "No persistent memory available."
    
    # ═══════════════════════════════════════════════════════════════
    #  PROJECTS & TASKS (delegated to persistent memory)
    # ═══════════════════════════════════════════════════════════════
    
    def add_project(self, name: str, project_type: str, path: str, description: str = ""):
        """Record a new project."""
        if self.persistent:
            self.persistent.add_project(name, project_type, path, description)
    
    def list_projects(self) -> List[Dict]:
        """List all tracked projects."""
        if self.persistent:
            return self.persistent.list_projects()
        return []
    
    def add_task(self, description: str, priority: str = "normal") -> Optional[Dict]:
        """Add a task."""
        if self.persistent:
            return self.persistent.add_task(description, priority)
        return None
    
    def get_active_tasks(self) -> List[Dict]:
        """Get active tasks."""
        if self.persistent:
            return self.persistent.get_active_tasks()
        return []
    
    def search_history(self, keyword: str) -> List[Dict]:
        """Search conversation history for a keyword."""
        results = []
        if self.conversation:
            results.extend(self.conversation.search_history(keyword))
        return results
    
    def __repr__(self) -> str:
        parts = []
        if self.conversation:
            parts.append(f"conversation({len(self.conversation.messages)} msgs)")
        if self.persistent:
            parts.append(f"persistent({len(self.persistent.conversations)} convs)")
        return f"MemoryManager({', '.join(parts)})"
