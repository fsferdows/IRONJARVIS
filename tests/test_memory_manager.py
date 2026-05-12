"""
Tests for MemoryManager
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from core.memory_manager import MemoryManager


class MockConversationMemory:
    """Minimal mock of ConversationMemory."""
    def __init__(self):
        self.messages = []
        self._session_minutes = 5.0
    
    def add_user_message(self, msg):
        self.messages.append({"role": "user", "content": msg})
    
    def add_assistant_message(self, msg):
        self.messages.append({"role": "assistant", "content": msg})
    
    def get_context(self, num_messages=10):
        return self.messages[-num_messages:]
    
    def clear(self):
        self.messages.clear()
    
    def get_session_duration(self):
        return self._session_minutes
    
    def search_history(self, keyword):
        return [m for m in self.messages if keyword.lower() in m["content"].lower()]


class MockPersistentMemory:
    """Minimal mock of PersistentMemory."""
    def __init__(self):
        self.interactions = []
        self.facts = {}
        self.preferences = {}
        self.conversations = []
        self._user_msg_buffer = ""
    
    def add_user_message(self, msg):
        self._user_msg_buffer = msg
    
    def add_assistant_message(self, msg):
        if self._user_msg_buffer:
            self.add_interaction(self._user_msg_buffer, msg)
            self._user_msg_buffer = ""
    
    def add_interaction(self, user_msg, assistant_msg, actions=None, metadata=None):
        entry = {"user": user_msg, "assistant": assistant_msg}
        self.interactions.append(entry)
        self.conversations.append(entry)
    
    def get_context(self, max_turns=10):
        ctx = []
        for turn in self.interactions[-max_turns:]:
            ctx.append({"role": "user", "content": turn["user"]})
            ctx.append({"role": "assistant", "content": turn["assistant"]})
        return ctx
    
    def get_context_string(self, max_turns=10):
        lines = ["[CONVERSATION CONTEXT]"]
        for turn in self.interactions[-max_turns:]:
            lines.append(f"User: {turn['user']}")
            lines.append(f"JARVIS: {turn['assistant']}")
        return "\n".join(lines)
    
    def remember_fact(self, key, value):
        self.facts[key] = {"value": value}
    
    def recall_fact(self, key):
        fact = self.facts.get(key)
        return fact["value"] if fact else None
    
    def get_all_facts(self):
        return {k: v["value"] for k, v in self.facts.items()}
    
    def search_conversations(self, query, limit=10):
        q = query.lower()
        return [c for c in self.conversations if q in c["user"].lower() or q in c["assistant"].lower()][:limit]
    
    def search_facts(self, query, limit=None):
        q = query.lower()
        results = [(k, v["value"]) for k, v in self.facts.items() if q in k.lower()]
        return results[:limit] if limit else results
    
    def set_preference(self, key, value):
        self.preferences[key] = value
    
    def get_preference(self, key, default=None):
        return self.preferences.get(key, default)
    
    def predict_next_command(self):
        return "predicted_command"
    
    def get_behavior_profile(self):
        return {"total_interactions": len(self.interactions)}
    
    def end_session(self):
        pass
    
    def get_summary(self):
        return {"total": len(self.interactions)}
    
    def get_memory_report(self):
        return f"Total: {len(self.interactions)} interactions"
    
    def add_project(self, name, ptype, path, desc=""):
        pass
    
    def list_projects(self):
        return []
    
    def add_task(self, desc, priority="normal"):
        return {"description": desc}
    
    def get_active_tasks(self):
        return []


class TestMemoryManager:
    def test_add_turn_both_backends(self):
        """add_turn should write to both conversation and persistent memory."""
        conv = MockConversationMemory()
        pers = MockPersistentMemory()
        mm = MemoryManager(conversation_memory=conv, persistent_memory=pers)
        
        mm.add_turn("hello", "hi there")
        
        assert len(conv.messages) == 2
        assert conv.messages[0]["content"] == "hello"
        assert conv.messages[1]["content"] == "hi there"
        assert len(pers.interactions) == 1
        assert pers.interactions[0]["user"] == "hello"

    def test_get_context_prefers_persistent(self):
        """get_context should prefer persistent memory."""
        conv = MockConversationMemory()
        pers = MockPersistentMemory()
        mm = MemoryManager(conversation_memory=conv, persistent_memory=pers)
        
        mm.add_turn("first", "response1")
        mm.add_turn("second", "response2")
        
        ctx = mm.get_context(max_turns=10)
        assert len(ctx) == 4  # 2 turns * 2 messages each

    def test_get_context_fallback_to_conversation(self):
        """get_context should fall back to conversation memory."""
        conv = MockConversationMemory()
        mm = MemoryManager(conversation_memory=conv, persistent_memory=None)
        
        conv.add_user_message("test")
        ctx = mm.get_context()
        assert len(ctx) == 1

    def test_remember_and_recall(self):
        """Should store and retrieve facts."""
        pers = MockPersistentMemory()
        mm = MemoryManager(persistent_memory=pers)
        
        mm.remember("name", "Tony")
        assert mm.recall("name") == "Tony"

    def test_recall_missing_returns_none(self):
        """Should return None for unknown facts."""
        pers = MockPersistentMemory()
        mm = MemoryManager(persistent_memory=pers)
        
        assert mm.recall("nonexistent") is None

    def test_search(self):
        """Should search across persistent memory."""
        pers = MockPersistentMemory()
        mm = MemoryManager(persistent_memory=pers)
        
        mm.add_turn("weather today", "It's sunny")
        mm.add_turn("play music", "Playing now")
        
        results = mm.search("weather")
        assert len(results) == 1
        assert "weather" in results[0]["user"]

    def test_preferences(self):
        """Should store and retrieve preferences."""
        pers = MockPersistentMemory()
        mm = MemoryManager(persistent_memory=pers)
        
        mm.set_preference("theme", "dark")
        assert mm.get_preference("theme") == "dark"
        assert mm.get_preference("missing", "default") == "default"

    def test_backward_compat_aliases(self):
        """Backward-compatible aliases should work."""
        pers = MockPersistentMemory()
        mm = MemoryManager(persistent_memory=pers)
        
        mm.remember_fact("key", "val")
        assert mm.recall_fact("key") == "val"
        
        mm.add_fact("key2", "val2")
        assert mm.recall("key2") == "val2"

    def test_no_backends_graceful(self):
        """Should handle missing backends gracefully."""
        mm = MemoryManager()  # No backends
        
        # These should not raise
        mm.add_turn("hello", "hi")
        assert mm.get_context() == []
        assert mm.recall("anything") is None
        assert mm.search("query") == []
        assert mm.get_preference("x", "default") == "default"

    def test_get_context_string(self):
        """Should return formatted context string."""
        pers = MockPersistentMemory()
        mm = MemoryManager(persistent_memory=pers)
        
        mm.add_turn("Hello", "Hi there!")
        result = mm.get_context_string()
        assert "[CONVERSATION CONTEXT]" in result
        assert "Hello" in result
        assert "Hi there!" in result

    def test_summary(self):
        """Should return combined summary."""
        conv = MockConversationMemory()
        pers = MockPersistentMemory()
        mm = MemoryManager(conversation_memory=conv, persistent_memory=pers)
        
        summary = mm.get_summary()
        assert "conversation" in summary
        assert "persistent" in summary
