"""
Tests for ServiceRegistry
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from core.service_registry import ServiceRegistry


@pytest.fixture(autouse=True)
def reset_registry():
    """Reset the singleton before each test."""
    ServiceRegistry.reset()
    yield
    ServiceRegistry.reset()


class TestServiceRegistry:
    def test_singleton(self):
        """Registry should be a singleton."""
        a = ServiceRegistry.get()
        b = ServiceRegistry.get()
        assert a is b

    def test_register_and_get(self):
        """Should store and retrieve services."""
        reg = ServiceRegistry.get()
        reg.register("llm", {"model": "test"})
        
        result = reg.get_service("llm")
        assert result == {"model": "test"}

    def test_get_missing_returns_none(self):
        """get_service should return None for unregistered names."""
        reg = ServiceRegistry.get()
        assert reg.get_service("nonexistent") is None

    def test_require_service_raises(self):
        """require_service should raise KeyError for unregistered names."""
        reg = ServiceRegistry.get()
        with pytest.raises(KeyError, match="not registered"):
            reg.require_service("nonexistent")

    def test_require_service_success(self):
        """require_service should return service if registered."""
        reg = ServiceRegistry.get()
        reg.register("memory", "mem_instance")
        assert reg.require_service("memory") == "mem_instance"

    def test_no_overwrite_by_default(self):
        """Should raise ValueError if registering duplicate name."""
        reg = ServiceRegistry.get()
        reg.register("llm", "first")
        with pytest.raises(ValueError, match="already registered"):
            reg.register("llm", "second")

    def test_overwrite_allowed(self):
        """Should allow overwrite when explicitly requested."""
        reg = ServiceRegistry.get()
        reg.register("llm", "first")
        reg.register("llm", "second", overwrite=True)
        assert reg.get_service("llm") == "second"

    def test_has_service(self):
        """has_service should report correctly."""
        reg = ServiceRegistry.get()
        assert not reg.has_service("llm")
        reg.register("llm", "instance")
        assert reg.has_service("llm")

    def test_contains(self):
        """Should support 'in' operator."""
        reg = ServiceRegistry.get()
        reg.register("tools", "tool_reg")
        assert "tools" in reg
        assert "missing" not in reg

    def test_list_services(self):
        """Should list all registered service names."""
        reg = ServiceRegistry.get()
        reg.register("a", 1)
        reg.register("b", 2)
        assert set(reg.list_services()) == {"a", "b"}

    def test_reset(self):
        """Reset should clear the singleton."""
        reg1 = ServiceRegistry.get()
        reg1.register("test", "value")
        ServiceRegistry.reset()
        reg2 = ServiceRegistry.get()
        assert reg2.get_service("test") is None
        assert reg1 is not reg2
