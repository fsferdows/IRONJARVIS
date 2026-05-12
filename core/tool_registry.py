"""
Tool Registry for JARVIS
=========================
Declarative registry for all skills/tools with capability-based lookup.

Instead of brain.py initializing 50+ skills in a flat dict, the ToolRegistry
maps capabilities to tool instances, enabling:
  1. Capability-based tool discovery ("find me a tool that can deploy")
  2. Tool metadata (name, description, capabilities, risk level)
  3. Lazy initialization (tools can be registered but not instantiated)
  4. Ordered lookup when multiple tools share a capability

Usage:
    from core.tool_registry import ToolRegistry
    
    registry = ToolRegistry()
    registry.register("deployer", deployer_instance, 
                      capabilities=["deploy", "host", "publish"],
                      description="Deploys apps to production hosting")
    
    tool = registry.find_by_capability("deploy")
    all_tools = registry.list_tools()
"""

from typing import Any, Callable, Dict, List, Optional, Set
from dataclasses import dataclass, field
from utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class ToolEntry:
    """Metadata for a registered tool."""
    name: str
    instance: Any
    capabilities: List[str]
    description: str = ""
    risk_level: str = "low"  # low, medium, high
    requires_brain: bool = False
    
    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "type": type(self.instance).__name__,
            "capabilities": self.capabilities,
            "description": self.description,
            "risk_level": self.risk_level,
        }


class ToolRegistry:
    """
    Registry of all JARVIS tools/skills with capability-based lookup.
    
    Replaces the flat `self.skills = {}` dict in brain.py with a structured
    registry that supports capability queries and metadata.
    """
    
    def __init__(self):
        self._tools: Dict[str, ToolEntry] = {}          # name -> ToolEntry
        self._capability_index: Dict[str, List[str]] = {}  # capability -> [tool_names]
    
    def register(self, name: str, instance: Any, 
                 capabilities: Optional[List[str]] = None,
                 description: str = "",
                 risk_level: str = "low",
                 requires_brain: bool = False):
        """
        Register a tool/skill with its capabilities.
        
        Args:
            name: Unique tool identifier (e.g. "deployer", "browser")
            instance: The tool/skill instance
            capabilities: List of capability strings this tool provides
            description: Human-readable description
            risk_level: "low", "medium", or "high"
            requires_brain: Whether this tool needs brain_ref (for migration tracking)
        """
        caps = capabilities or []
        
        entry = ToolEntry(
            name=name,
            instance=instance,
            capabilities=caps,
            description=description,
            risk_level=risk_level,
            requires_brain=requires_brain,
        )
        
        self._tools[name] = entry
        
        # Index capabilities for fast lookup
        for cap in caps:
            cap_lower = cap.lower()
            if cap_lower not in self._capability_index:
                self._capability_index[cap_lower] = []
            if name not in self._capability_index[cap_lower]:
                self._capability_index[cap_lower].append(name)
        
        logger.debug(f"Tool registered: {name} ({', '.join(caps)})")
    
    def get(self, name: str) -> Optional[Any]:
        """
        Get a tool instance by its registered name.
        
        This is the direct replacement for `brain.skills['name']`.
        Returns None if not found.
        """
        entry = self._tools.get(name)
        return entry.instance if entry else None
    
    def __getitem__(self, name: str) -> Any:
        """Dict-style access: registry['browser'] -> BrowserController instance."""
        entry = self._tools.get(name)
        if entry is None:
            raise KeyError(f"Tool '{name}' not registered. Available: {list(self._tools.keys())}")
        return entry.instance
    
    def __contains__(self, name: str) -> bool:
        """Support 'in' operator: 'browser' in registry."""
        return name in self._tools
    
    def find_by_capability(self, capability: str) -> Optional[Any]:
        """
        Find the first tool that provides a given capability.
        
        Args:
            capability: The capability to search for (case-insensitive)
            
        Returns:
            The tool instance, or None if no tool has this capability
        """
        names = self._capability_index.get(capability.lower(), [])
        if names:
            return self._tools[names[0]].instance
        return None
    
    def find_all_by_capability(self, capability: str) -> List[Any]:
        """Find all tools that provide a given capability."""
        names = self._capability_index.get(capability.lower(), [])
        return [self._tools[n].instance for n in names if n in self._tools]
    
    def get_entry(self, name: str) -> Optional[ToolEntry]:
        """Get the full ToolEntry metadata for a tool."""
        return self._tools.get(name)
    
    def list_tools(self) -> List[Dict]:
        """List all registered tools with metadata."""
        return [entry.to_dict() for entry in self._tools.values()]
    
    def list_capabilities(self) -> List[str]:
        """List all registered capabilities."""
        return list(self._capability_index.keys())
    
    def count(self) -> int:
        """Number of registered tools."""
        return len(self._tools)
    
    def get_tools_by_risk(self, risk_level: str) -> List[str]:
        """Get all tool names with a specific risk level."""
        return [
            name for name, entry in self._tools.items()
            if entry.risk_level == risk_level
        ]
    
    # ─── Backward Compatibility Bridge ────────────────────────────
    # These methods allow ToolRegistry to be used as a drop-in replacement
    # for the old self.skills dict during migration.
    
    def keys(self):
        """Dict-like keys() for backward compatibility with self.skills."""
        return self._tools.keys()
    
    def values(self):
        """Dict-like values() returning tool instances."""
        return [entry.instance for entry in self._tools.values()]
    
    def items(self):
        """Dict-like items() returning (name, instance) pairs."""
        return [(name, entry.instance) for name, entry in self._tools.items()]
    
    def __repr__(self) -> str:
        return f"ToolRegistry({self.count()} tools, {len(self._capability_index)} capabilities)"
