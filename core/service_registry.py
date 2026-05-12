"""
Service Registry for JARVIS
============================
Central dependency injection container that replaces the brain_ref pattern.

Instead of every module holding a back-pointer to brain, modules request
services by name from this singleton registry.

Usage:
    from core.service_registry import ServiceRegistry
    
    # Registration (done once during brain init):
    registry = ServiceRegistry.get()
    registry.register("llm", llm_backend_instance)
    registry.register("memory", memory_manager_instance)
    
    # Consumption (anywhere in the codebase):
    registry = ServiceRegistry.get()
    llm = registry.get_service("llm")
"""

from typing import Any, Dict, Optional, List
from utils.logger import get_logger

logger = get_logger(__name__)


class ServiceRegistry:
    """
    Singleton service registry for JARVIS subsystems.
    
    Eliminates circular brain_ref dependencies by providing a central
    lookup point for all shared services.
    """
    _instance: Optional["ServiceRegistry"] = None
    
    @classmethod
    def get(cls) -> "ServiceRegistry":
        """Get or create the singleton registry instance."""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance
    
    @classmethod
    def reset(cls):
        """Reset the singleton (for testing only)."""
        cls._instance = None
    
    def __init__(self):
        self._services: Dict[str, Any] = {}
        self._frozen = False
    
    def register(self, name: str, service: Any, overwrite: bool = False):
        """
        Register a service by name.
        
        Args:
            name: Service identifier (e.g. "llm", "memory", "tools")
            service: The service instance
            overwrite: If True, allow replacing an existing service
            
        Raises:
            ValueError: If name is already registered and overwrite is False
        """
        if name in self._services and not overwrite:
            raise ValueError(
                f"Service '{name}' is already registered. "
                f"Use overwrite=True to replace it."
            )
        self._services[name] = service
        logger.debug(f"Service registered: {name} -> {type(service).__name__}")
    
    def get_service(self, name: str) -> Optional[Any]:
        """
        Retrieve a registered service by name.
        
        Returns None if the service is not registered.
        """
        return self._services.get(name)
    
    def require_service(self, name: str) -> Any:
        """
        Retrieve a registered service, raising if not found.
        
        Raises:
            KeyError: If the service is not registered
        """
        if name not in self._services:
            raise KeyError(
                f"Required service '{name}' is not registered. "
                f"Available: {list(self._services.keys())}"
            )
        return self._services[name]
    
    def has_service(self, name: str) -> bool:
        """Check if a service is registered."""
        return name in self._services
    
    def list_services(self) -> List[str]:
        """List all registered service names."""
        return list(self._services.keys())
    
    def __contains__(self, name: str) -> bool:
        return name in self._services
    
    def __repr__(self) -> str:
        return f"ServiceRegistry({len(self._services)} services: {self.list_services()})"
