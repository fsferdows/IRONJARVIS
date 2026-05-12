"""
Unified Agent Pool Manager

Manages all 50+ specialized agents with:
- Dynamic agent discovery
- Capability matching
- Load balancing
- Health monitoring
- Async task delegation
"""

import asyncio
import threading
from typing import Dict, List, Any, Optional, Callable, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from enum import Enum
import json
import uuid

from utils.logger import get_logger

logger = get_logger(__name__)


class AgentHealth(Enum):
    """Agent health status"""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNAVAILABLE = "unavailable"
    ERROR = "error"


class LoadBalanceStrategy(Enum):
    """Load balancing strategies"""
    ROUND_ROBIN = "round_robin"
    LEAST_BUSY = "least_busy"
    CAPABILITY_MATCH = "capability_match"
    RANDOM = "random"
    PRIORITY = "priority"


@dataclass
class AgentCapability:
    """Represents an agent capability"""
    name: str
    description: str
    cost: float = 1.0  # Relative computational cost
    timeout: float = 30.0  # Timeout in seconds
    required_resources: List[str] = field(default_factory=list)
    async_support: bool = True


@dataclass
class AgentHealthMetrics:
    """Health metrics for an agent"""
    agent_id: str
    status: AgentHealth = AgentHealth.HEALTHY
    last_check: datetime = field(default_factory=datetime.now)
    request_count: int = 0
    success_count: int = 0
    failure_count: int = 0
    avg_response_time: float = 0.0
    error_rate: float = 0.0
    uptime_percentage: float = 100.0
    last_error: Optional[str] = None
    last_error_time: Optional[datetime] = None

    def get_reliability_score(self) -> float:
        """Calculate reliability score 0-1"""
        if self.request_count == 0:
            return 0.5
        success_rate = self.success_count / self.request_count
        response_penalty = min(self.avg_response_time / 30.0, 0.3)  # Up to 30% penalty
        return max(0.0, (success_rate * 0.7) + (self.uptime_percentage / 100.0 * 0.3) - response_penalty)


@dataclass
class AgentRegistry:
    """Agent registration information"""
    agent_id: str
    agent_name: str
    agent_type: str
    instance: Any
    capabilities: Dict[str, AgentCapability] = field(default_factory=dict)
    health_metrics: AgentHealthMetrics = field(default_factory=lambda: AgentHealthMetrics(""))
    is_active: bool = True
    registered_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        self.health_metrics.agent_id = self.agent_id


class AgentPoolManager:
    """Centralized management of all agents"""

    def __init__(self, load_balance_strategy: LoadBalanceStrategy = LoadBalanceStrategy.CAPABILITY_MATCH):
        self.agents: Dict[str, AgentRegistry] = {}
        self.load_balance_strategy = load_balance_strategy
        self.lock = threading.RLock()
        self.agent_queue = asyncio.Queue()
        self.health_check_interval = 30  # seconds
        self.health_monitor_task = None
        self.request_timeout = 60  # seconds

    def register_agent(self,
                      agent_instance: Any,
                      agent_name: str,
                      agent_type: str,
                      capabilities: Dict[str, AgentCapability],
                      metadata: Optional[Dict[str, Any]] = None) -> str:
        """
        Register an agent with the pool

        Returns:
            agent_id: Unique identifier for the agent
        """
        agent_id = str(uuid.uuid4())
        
        registry = AgentRegistry(
            agent_id=agent_id,
            agent_name=agent_name,
            agent_type=agent_type,
            instance=agent_instance,
            capabilities=capabilities,
            health_metrics=AgentHealthMetrics(agent_id=agent_id),
            metadata=metadata or {}
        )

        with self.lock:
            self.agents[agent_id] = registry

        logger.info(
            f"Registered agent: {agent_name} (ID: {agent_id}) "
            f"with {len(capabilities)} capabilities"
        )

        return agent_id

    def unregister_agent(self, agent_id: str) -> bool:
        """Unregister an agent from the pool"""
        with self.lock:
            if agent_id in self.agents:
                del self.agents[agent_id]
                logger.info(f"Unregistered agent: {agent_id}")
                return True
        return False

    def find_agents_by_capability(self, capability_name: str) -> List[str]:
        """Find all agents that have a specific capability"""
        with self.lock:
            matching = [
                agent_id for agent_id, registry in self.agents.items()
                if capability_name in registry.capabilities and registry.is_active
            ]
        return matching

    def find_agent_by_type(self, agent_type: str) -> Optional[str]:
        """Find first active agent of given type"""
        with self.lock:
            for agent_id, registry in self.agents.items():
                if registry.agent_type == agent_type and registry.is_active:
                    return agent_id
        return None

    def select_agent(self, 
                    capability_name: Optional[str] = None,
                    agent_type: Optional[str] = None) -> Optional[str]:
        """
        Select an agent based on current strategy

        Args:
            capability_name: Required capability
            agent_type: Preferred agent type

        Returns:
            agent_id of selected agent or None
        """
        candidates = self._get_candidates(capability_name, agent_type)

        if not candidates:
            return None

        if self.load_balance_strategy == LoadBalanceStrategy.ROUND_ROBIN:
            return self._select_round_robin(candidates)
        elif self.load_balance_strategy == LoadBalanceStrategy.LEAST_BUSY:
            return self._select_least_busy(candidates)
        elif self.load_balance_strategy == LoadBalanceStrategy.CAPABILITY_MATCH:
            return self._select_capability_match(candidates, capability_name)
        elif self.load_balance_strategy == LoadBalanceStrategy.PRIORITY:
            return self._select_by_reliability(candidates)
        else:
            import random
            return random.choice(candidates)

    def _get_candidates(self, 
                       capability_name: Optional[str] = None,
                       agent_type: Optional[str] = None) -> List[str]:
        """Get candidate agents"""
        with self.lock:
            candidates = [
                agent_id for agent_id, registry in self.agents.items()
                if registry.is_active
            ]

            if capability_name:
                candidates = [a for a in candidates 
                            if capability_name in self.agents[a].capabilities]

            if agent_type:
                candidates = [a for a in candidates 
                            if self.agents[a].agent_type == agent_type]

        return candidates

    def _select_round_robin(self, candidates: List[str]) -> str:
        """Select agent in round-robin fashion"""
        return candidates[0]  # Simple implementation

    def _select_least_busy(self, candidates: List[str]) -> str:
        """Select agent with lowest request count"""
        with self.lock:
            return min(candidates,
                      key=lambda aid: self.agents[aid].health_metrics.request_count)

    def _select_capability_match(self, candidates: List[str], 
                                capability_name: Optional[str]) -> str:
        """Select agent with best capability match and reliability"""
        with self.lock:
            if not capability_name:
                return candidates[0]

            scored = [
                (aid, self.agents[aid].health_metrics.get_reliability_score())
                for aid in candidates
            ]
            return max(scored, key=lambda x: x[1])[0]

    def _select_by_reliability(self, candidates: List[str]) -> str:
        """Select agent with highest reliability score"""
        with self.lock:
            scored = [
                (aid, self.agents[aid].health_metrics.get_reliability_score())
                for aid in candidates
            ]
            if scored:
                return max(scored, key=lambda x: x[1])[0]
            return candidates[0]

    async def execute_on_agent(self, 
                              agent_id: str,
                              capability_name: str,
                              parameters: Dict[str, Any],
                              timeout: Optional[float] = None) -> Tuple[bool, Any]:
        """
        Execute a capability on a specific agent

        Returns:
            (success: bool, result: Any)
        """
        if agent_id not in self.agents:
            logger.error(f"Agent not found: {agent_id}")
            return False, None

        registry = self.agents[agent_id]

        if capability_name not in registry.capabilities:
            logger.error(f"Capability not found: {capability_name}")
            return False, None

        metrics = registry.health_metrics
        metrics.request_count += 1

        try:
            start_time = datetime.now()

            # Get agent instance
            agent = registry.instance

            # Find and call the capability method
            method_name = capability_name
            if hasattr(agent, method_name):
                method = getattr(agent, method_name)
            else:
                # Try execute method with capability name
                if hasattr(agent, 'execute'):
                    method = lambda params: agent.execute(capability_name, params)
                else:
                    logger.error(f"No method found for capability: {capability_name}")
                    return False, None

            # Execute with timeout
            timeout = timeout or registry.capabilities[capability_name].timeout
            result = await asyncio.wait_for(
                asyncio.to_thread(method, parameters),
                timeout=timeout
            )

            # Update metrics
            elapsed = (datetime.now() - start_time).total_seconds()
            metrics.success_count += 1
            metrics.avg_response_time = (
                (metrics.avg_response_time * (metrics.request_count - 1) + elapsed) /
                metrics.request_count
            )
            metrics.error_rate = metrics.failure_count / metrics.request_count
            metrics.status = AgentHealth.HEALTHY
            metrics.last_check = datetime.now()

            logger.info(f"Executed {capability_name} on {registry.agent_name} in {elapsed:.2f}s")
            return True, result

        except asyncio.TimeoutError:
            logger.error(f"Timeout executing {capability_name} on {agent_id}")
            metrics.failure_count += 1
            metrics.error_rate = metrics.failure_count / metrics.request_count
            metrics.status = AgentHealth.DEGRADED
            return False, None

        except Exception as e:
            logger.error(f"Error executing {capability_name}: {str(e)}", exc_info=True)
            metrics.failure_count += 1
            metrics.error_rate = metrics.failure_count / metrics.request_count
            metrics.last_error = str(e)
            metrics.last_error_time = datetime.now()
            metrics.status = AgentHealth.ERROR
            return False, None

    async def execute_on_agent_type(self,
                                   agent_type: str,
                                   capability_name: str,
                                   parameters: Dict[str, Any]) -> Tuple[bool, Any]:
        """
        Execute capability on best available agent of given type
        """
        agent_id = self.select_agent(capability_name=capability_name, 
                                     agent_type=agent_type)

        if not agent_id:
            logger.warning(f"No suitable agent found for type: {agent_type}")
            return False, None

        return await self.execute_on_agent(agent_id, capability_name, parameters)

    def get_agent_status(self, agent_id: str) -> Optional[Dict[str, Any]]:
        """Get detailed status of an agent"""
        with self.lock:
            if agent_id not in self.agents:
                return None

            registry = self.agents[agent_id]
            metrics = registry.health_metrics

            return {
                'agent_id': agent_id,
                'agent_name': registry.agent_name,
                'agent_type': registry.agent_type,
                'is_active': registry.is_active,
                'registered_at': registry.registered_at.isoformat(),
                'health': metrics.status.value,
                'reliability_score': metrics.get_reliability_score(),
                'request_count': metrics.request_count,
                'success_count': metrics.success_count,
                'failure_count': metrics.failure_count,
                'avg_response_time': metrics.avg_response_time,
                'error_rate': metrics.error_rate,
                'uptime_percentage': metrics.uptime_percentage,
                'last_error': metrics.last_error,
                'capabilities': list(registry.capabilities.keys())
            }

    def get_pool_status(self) -> Dict[str, Any]:
        """Get overall pool status"""
        with self.lock:
            agent_statuses = [self.get_agent_status(aid) for aid in self.agents.keys()]
            total_agents = len(self.agents)
            healthy = sum(1 for s in agent_statuses if s and s['health'] == 'healthy')
            degraded = sum(1 for s in agent_statuses if s and s['health'] == 'degraded')
            unavailable = sum(1 for s in agent_statuses if s and s['health'] == 'unavailable')

            return {
                'total_agents': total_agents,
                'healthy_agents': healthy,
                'degraded_agents': degraded,
                'unavailable_agents': unavailable,
                'load_balance_strategy': self.load_balance_strategy.value,
                'agents': agent_statuses
            }

    async def health_check_loop(self):
        """Periodic health check of all agents"""
        while True:
            try:
                with self.lock:
                    agents_to_check = list(self.agents.values())

                for registry in agents_to_check:
                    try:
                        # Try to get agent status
                        if hasattr(registry.instance, 'get_status'):
                            await asyncio.to_thread(registry.instance.get_status)

                        # Update health metrics
                        registry.health_metrics.status = AgentHealth.HEALTHY
                        registry.is_active = True

                    except Exception as e:
                        registry.health_metrics.status = AgentHealth.ERROR
                        registry.health_metrics.last_error = str(e)
                        registry.is_active = False
                        logger.warning(f"Health check failed for {registry.agent_name}: {e}")

                await asyncio.sleep(self.health_check_interval)

            except Exception as e:
                logger.error(f"Health check loop error: {e}")
                await asyncio.sleep(10)

    def start_health_monitoring(self):
        """Start background health monitoring"""
        if self.health_monitor_task is None:
            self.health_monitor_task = asyncio.create_task(self.health_check_loop())
            logger.info("Health monitoring started")

    def stop_health_monitoring(self):
        """Stop background health monitoring"""
        if self.health_monitor_task:
            self.health_monitor_task.cancel()
            self.health_monitor_task = None
            logger.info("Health monitoring stopped")


# Singleton instance
_pool_manager = None


def get_agent_pool() -> AgentPoolManager:
    """Get or create singleton agent pool manager"""
    global _pool_manager
    if _pool_manager is None:
        _pool_manager = AgentPoolManager()
    return _pool_manager
