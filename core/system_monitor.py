"""
JARVIS System Monitor — Real-Time Dashboard & Monitoring API
==============================================================
Extends the Flask server to display running agents, CPU/RAM usage,
memory statistics, swarm tasks, errors detected, and patch history.

Provides both REST API endpoints and WebSocket real-time streaming.
"""

import os
import sys
import json
import time
import threading
import logging
import platform
from typing import Dict, List, Any, Optional
from datetime import datetime

WORKSPACE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

logger = logging.getLogger("SystemMonitor")

# Try to import psutil for system metrics
try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False


class SystemMonitor:
    """
    Real-time system monitoring for JARVIS.
    Collects metrics from all subsystems and exposes them via API.
    """

    def __init__(self):
        self.monitoring = False
        self.monitor_thread: Optional[threading.Thread] = None
        self.metrics_interval = 10  # seconds
        self.metrics_history: List[Dict] = []
        self.max_history = 500
        self.start_time = datetime.now()

    # ── System Metrics ───────────────────────────────────────────────

    def get_system_metrics(self) -> Dict[str, Any]:
        """Get CPU, RAM, disk, and process metrics."""
        metrics = {
            "timestamp": datetime.now().isoformat(),
            "platform": platform.platform(),
            "python_version": sys.version.split()[0],
        }

        if PSUTIL_AVAILABLE:
            # CPU
            metrics["cpu"] = {
                "percent": psutil.cpu_percent(interval=0.1),
                "count": psutil.cpu_count(),
                "freq_mhz": round(psutil.cpu_freq().current, 0) if psutil.cpu_freq() else 0,
            }

            # RAM
            mem = psutil.virtual_memory()
            metrics["memory"] = {
                "total_gb": round(mem.total / (1024**3), 2),
                "used_gb": round(mem.used / (1024**3), 2),
                "available_gb": round(mem.available / (1024**3), 2),
                "percent": mem.percent,
            }

            # Disk
            disk = psutil.disk_usage(WORKSPACE)
            metrics["disk"] = {
                "total_gb": round(disk.total / (1024**3), 2),
                "used_gb": round(disk.used / (1024**3), 2),
                "free_gb": round(disk.free / (1024**3), 2),
                "percent": round(disk.percent, 1),
            }

            # JARVIS Process
            process = psutil.Process()
            metrics["jarvis_process"] = {
                "pid": process.pid,
                "memory_mb": round(process.memory_info().rss / (1024**2), 1),
                "cpu_percent": process.cpu_percent(),
                "threads": process.num_threads(),
                "open_files": len(process.open_files()),
            }
        else:
            metrics["cpu"] = {"percent": 0, "note": "psutil not installed"}
            metrics["memory"] = {"percent": 0, "note": "psutil not installed"}
            metrics["disk"] = {"percent": 0, "note": "psutil not installed"}

        return metrics

    # ── Subsystem Status ─────────────────────────────────────────────

    def get_dashboard_data(self) -> Dict[str, Any]:
        """Get complete dashboard data combining all subsystems."""
        dashboard = {
            "timestamp": datetime.now().isoformat(),
            "uptime_minutes": round((datetime.now() - self.start_time).total_seconds() / 60, 1),
            "system": self.get_system_metrics(),
            "agents": self._get_agent_status(),
            "swarm": self._get_swarm_status(),
            "memory": self._get_memory_stats(),
            "errors": self._get_error_summary(),
            "patches": self._get_patch_history(),
            "learning": self._get_learning_stats(),
            "safety": self._get_safety_stats(),
            "cns": self._get_cns_status(),
        }
        return dashboard

    def _get_agent_status(self) -> Dict[str, Any]:
        """Get running agent information."""
        try:
            from core.swarm_controller import get_swarm_controller
            swarm = get_swarm_controller()
            agents = swarm.get_agent_roster()
            return {
                "total_spawned": len(agents),
                "active": sum(1 for a in agents if a.get("status") == "active"),
                "completed": sum(1 for a in agents if a.get("status") == "completed"),
                "recent": agents[-10:],
            }
        except Exception:
            return {"total_spawned": 0, "active": 0, "note": "Swarm not available"}

    def _get_swarm_status(self) -> Dict[str, Any]:
        """Get swarm task information."""
        try:
            from core.swarm_controller import get_swarm_controller
            swarm = get_swarm_controller()
            return swarm.get_swarm_status()
        except Exception:
            return {"active_missions": 0, "note": "Swarm not available"}

    def _get_memory_stats(self) -> Dict[str, Any]:
        """Get memory subsystem statistics."""
        stats = {}

        # Persistent memory
        try:
            from core.persistent_memory import PersistentMemory
            pm = PersistentMemory()
            stats["persistent"] = {
                "facts": len(pm.get_all_facts()),
                "conversations": len(pm.get_context(100)),
            }
        except Exception:
            stats["persistent"] = {"note": "Not available"}

        # Vector memory
        try:
            from core.vector_memory import get_vector_memory
            vm = get_vector_memory()
            stats["vector"] = vm.get_stats()
        except Exception:
            stats["vector"] = {"note": "Not available"}

        # Knowledge graph
        try:
            from core.knowledge_graph import KnowledgeGraph
            kg = KnowledgeGraph()
            stats["knowledge_graph"] = kg.get_stats()
        except Exception:
            stats["knowledge_graph"] = {"note": "Not available"}

        return stats

    def _get_error_summary(self) -> Dict[str, Any]:
        """Get error detection summary."""
        try:
            from core.self_heal_engine import get_heal_engine
            heal = get_heal_engine()
            report = heal.get_health_report()
            return {
                "total_modules_monitored": report.get("total_modules", 0),
                "healthy": report.get("healthy_modules", 0),
                "isolated": report.get("isolated_modules", 0),
                "total_failures": report.get("total_failures_recorded", 0),
                "monitoring_active": report.get("monitoring_active", False),
            }
        except Exception:
            return {"note": "Self-heal engine not available"}

    def _get_patch_history(self) -> Dict[str, Any]:
        """Get patch history summary."""
        try:
            from core.self_patch_engine import get_patch_engine
            patcher = get_patch_engine()
            stats = patcher.get_stats()
            recent = patcher.get_patch_history(limit=5)
            return {
                "stats": stats,
                "recent": recent,
            }
        except Exception:
            return {"note": "Patch engine not available"}

    def _get_learning_stats(self) -> Dict[str, Any]:
        """Get continuous learning statistics."""
        try:
            from core.continuous_learning import get_learning_engine
            learner = get_learning_engine()
            return learner.get_stats()
        except Exception:
            return {"note": "Learning engine not available"}

    def _get_safety_stats(self) -> Dict[str, Any]:
        """Get safety guard statistics."""
        try:
            from core.safety_guard import get_safety_guard
            guard = get_safety_guard()
            return guard.get_stats()
        except Exception:
            return {"note": "Safety guard not available"}

    def _get_cns_status(self) -> Dict[str, Any]:
        """Get CNS status."""
        try:
            from core.cns import get_cns
            cns = get_cns()
            return {
                "autonomy": cns.autonomy.value,
                "vitals": cns.vitals.to_dict(),
                "subsystems_connected": sum(
                    1 for v in cns.subsystems.values() if v is not None
                ),
            }
        except Exception:
            return {"note": "CNS not available"}

    # ── Real-time Monitoring ─────────────────────────────────────────

    def start_monitoring(self):
        """Start background metrics collection."""
        if self.monitoring:
            return
        self.monitoring = True
        self.monitor_thread = threading.Thread(
            target=self._monitor_loop, daemon=True, name="SystemMonitor"
        )
        self.monitor_thread.start()
        logger.info("[Monitor] Real-time monitoring started")

    def stop_monitoring(self):
        self.monitoring = False

    def _monitor_loop(self):
        """Background loop: collect and broadcast metrics."""
        while self.monitoring:
            try:
                metrics = self.get_system_metrics()
                self.metrics_history.append(metrics)

                if len(self.metrics_history) > self.max_history:
                    self.metrics_history = self.metrics_history[-self.max_history:]

                # Broadcast to UI
                try:
                    from core.socket_server import socket_manager
                    socket_manager.emit("system_metrics", metrics)
                except Exception:
                    pass

            except Exception as e:
                logger.error(f"[Monitor] Error: {e}")

            time.sleep(self.metrics_interval)

    def get_stats(self) -> Dict[str, Any]:
        return {
            "monitoring_active": self.monitoring,
            "metrics_collected": len(self.metrics_history),
            "uptime_minutes": round(
                (datetime.now() - self.start_time).total_seconds() / 60, 1
            ),
        }


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  FLASK ROUTES REGISTRATION
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def register_monitor_routes(app):
    """Register monitoring REST API routes with the Flask app."""

    monitor = get_system_monitor()

    @app.route("/api/monitor/dashboard", methods=["GET"])
    def api_dashboard():
        return json.dumps(monitor.get_dashboard_data(), default=str), 200, {"Content-Type": "application/json"}

    @app.route("/api/monitor/system", methods=["GET"])
    def api_system_metrics():
        return json.dumps(monitor.get_system_metrics(), default=str), 200, {"Content-Type": "application/json"}

    @app.route("/api/monitor/agents", methods=["GET"])
    def api_agents():
        return json.dumps(monitor._get_agent_status(), default=str), 200, {"Content-Type": "application/json"}

    @app.route("/api/monitor/swarm", methods=["GET"])
    def api_swarm():
        return json.dumps(monitor._get_swarm_status(), default=str), 200, {"Content-Type": "application/json"}

    @app.route("/api/monitor/memory", methods=["GET"])
    def api_memory():
        return json.dumps(monitor._get_memory_stats(), default=str), 200, {"Content-Type": "application/json"}

    @app.route("/api/monitor/errors", methods=["GET"])
    def api_errors():
        return json.dumps(monitor._get_error_summary(), default=str), 200, {"Content-Type": "application/json"}

    @app.route("/api/monitor/patches", methods=["GET"])
    def api_patches():
        return json.dumps(monitor._get_patch_history(), default=str), 200, {"Content-Type": "application/json"}

    @app.route("/api/monitor/health", methods=["GET"])
    def api_health():
        """Quick health check endpoint."""
        return json.dumps({
            "status": "online",
            "uptime_minutes": round((datetime.now() - monitor.start_time).total_seconds() / 60, 1),
            "timestamp": datetime.now().isoformat(),
        }), 200, {"Content-Type": "application/json"}

    logger.info("[Monitor] REST API routes registered")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  SINGLETON
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

_monitor: Optional[SystemMonitor] = None

def get_system_monitor() -> SystemMonitor:
    global _monitor
    if _monitor is None:
        _monitor = SystemMonitor()
    return _monitor
