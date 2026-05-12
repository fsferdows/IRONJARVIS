"""
Tests for ToolRegistry
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from core.tool_registry import ToolRegistry


class DummyTool:
    """Minimal tool for testing."""
    def __init__(self, name="dummy"):
        self.name = name


class TestToolRegistry:
    def test_register_and_get(self):
        """Should register a tool and retrieve by name."""
        reg = ToolRegistry()
        tool = DummyTool("browser")
        reg.register("browser", tool, capabilities=["browse", "search"])
        
        assert reg.get("browser") is tool

    def test_get_missing_returns_none(self):
        """get() should return None for unregistered tools."""
        reg = ToolRegistry()
        assert reg.get("nonexistent") is None

    def test_dict_access(self):
        """Should support dict-style [] access."""
        reg = ToolRegistry()
        tool = DummyTool()
        reg.register("deployer", tool)
        
        assert reg["deployer"] is tool

    def test_dict_access_missing_raises(self):
        """Dict-style access should raise KeyError for missing tools."""
        reg = ToolRegistry()
        with pytest.raises(KeyError, match="not registered"):
            _ = reg["nonexistent"]

    def test_contains(self):
        """Should support 'in' operator."""
        reg = ToolRegistry()
        reg.register("music", DummyTool())
        
        assert "music" in reg
        assert "missing" not in reg

    def test_find_by_capability(self):
        """Should find tools by capability."""
        reg = ToolRegistry()
        browser = DummyTool("browser")
        music = DummyTool("music")
        
        reg.register("browser", browser, capabilities=["browse", "search", "navigate"])
        reg.register("music", music, capabilities=["play_music", "search"])
        
        # Should find browser first for "browse"
        assert reg.find_by_capability("browse") is browser
        
        # "search" should find browser (registered first)
        assert reg.find_by_capability("search") is browser

    def test_find_by_capability_case_insensitive(self):
        """Capability search should be case-insensitive."""
        reg = ToolRegistry()
        tool = DummyTool()
        reg.register("browser", tool, capabilities=["Browse"])
        
        assert reg.find_by_capability("BROWSE") is tool
        assert reg.find_by_capability("browse") is tool

    def test_find_by_capability_missing(self):
        """Should return None for unknown capabilities."""
        reg = ToolRegistry()
        assert reg.find_by_capability("fly") is None

    def test_find_all_by_capability(self):
        """Should return all tools with a given capability."""
        reg = ToolRegistry()
        t1 = DummyTool("a")
        t2 = DummyTool("b")
        
        reg.register("a", t1, capabilities=["search"])
        reg.register("b", t2, capabilities=["search", "deploy"])
        
        results = reg.find_all_by_capability("search")
        assert len(results) == 2
        assert t1 in results
        assert t2 in results

    def test_list_tools(self):
        """Should list all tools with metadata."""
        reg = ToolRegistry()
        reg.register("browser", DummyTool(), capabilities=["browse"], description="Web browser")
        reg.register("music", DummyTool(), capabilities=["play"])
        
        tools = reg.list_tools()
        assert len(tools) == 2
        names = {t["name"] for t in tools}
        assert names == {"browser", "music"}

    def test_list_capabilities(self):
        """Should list all registered capabilities."""
        reg = ToolRegistry()
        reg.register("a", DummyTool(), capabilities=["cap1", "cap2"])
        reg.register("b", DummyTool(), capabilities=["cap2", "cap3"])
        
        caps = reg.list_capabilities()
        assert set(caps) == {"cap1", "cap2", "cap3"}

    def test_count(self):
        """Should return correct tool count."""
        reg = ToolRegistry()
        assert reg.count() == 0
        reg.register("a", DummyTool())
        assert reg.count() == 1
        reg.register("b", DummyTool())
        assert reg.count() == 2

    def test_backward_compat_keys_values_items(self):
        """Should support dict-like keys/values/items for migration."""
        reg = ToolRegistry()
        t1 = DummyTool("x")
        t2 = DummyTool("y")
        reg.register("x", t1)
        reg.register("y", t2)
        
        assert "x" in reg.keys()
        assert t1 in reg.values()
        items = dict(reg.items())
        assert items["x"] is t1
        assert items["y"] is t2

    def test_risk_filtering(self):
        """Should filter tools by risk level."""
        reg = ToolRegistry()
        reg.register("browser", DummyTool(), risk_level="low")
        reg.register("deployer", DummyTool(), risk_level="high")
        reg.register("email", DummyTool(), risk_level="medium")
        
        assert reg.get_tools_by_risk("high") == ["deployer"]
        assert reg.get_tools_by_risk("low") == ["browser"]

    def test_tool_entry_metadata(self):
        """Should store and retrieve full tool metadata."""
        reg = ToolRegistry()
        reg.register("deployer", DummyTool(), 
                     capabilities=["deploy", "host"],
                     description="Deploys apps",
                     risk_level="high",
                     requires_brain=True)
        
        entry = reg.get_entry("deployer")
        assert entry is not None
        assert entry.name == "deployer"
        assert entry.capabilities == ["deploy", "host"]
        assert entry.description == "Deploys apps"
        assert entry.risk_level == "high"
        assert entry.requires_brain is True
