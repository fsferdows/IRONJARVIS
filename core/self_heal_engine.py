"""
JARVIS Self-Healing Engine v2 — Runtime Fault Tolerance Layer
==============================================================
A production-grade runtime monitoring and recovery system that:
  - Detects exceptions in ANY module via watchdog threads
  - Logs full stack traces with context
  - Attempts automated restart / recovery per module
  - Isolates faulty agents without crashing the system
  - Integrates with the Debug + Patch engines for deep fixes

Architecture:
  ┌─────────────────────────────────────────────────────┐
  │              Self-Heal Engine v2                     │
  │  monitor_modules()  →  detect_failure()             │
  │  restart_module()   →  isolate_faulty_agent()       │
  │  auto_recover()     →  escalate_to_patch_engine()   │
  └─────────────────────────────────────────────────────┘
"""

import os
import sys
import time
import json
import asyncio
import threading
import traceback
import importlib
import logging
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime, timedelta
from collections import defaultdict
from enum import Enum

WORKSPACE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

logger = logging.getLogger("SelfHealEngine")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  MODULE HEALTH STATUS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class ModuleStatus(Enum):
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    FAILING = "failing"
    ISOLATED = "isolated"
    RESTARTING = "restarting"
    UNKNOWN = "unknown"


class FailureRecord:
    """Tracks a single failure event with full context."""
    def __init__(self, module_name: str, error: Exception, tb: str, context: str = ""):
        self.module_name = module_name
        self.error_type = type(error).__name__
        self.error_message = str(error)
        self.traceback = tb
        self.context = context
        self.timestamp = datetime.now()
        self.resolved = False
        self.resolution = ""
        self.attempts = 0

    def to_dict(self) -> Dict:
        return {
            "module": self.module_name,
            "error_type": self.error_type,
            "error_message": self.error_message,
            "traceback": self.traceback[:2000],
            "context": self.context,
            "timestamp": self.timestamp.isoformat(),
            "resolved": self.resolved,
            "resolution": self.resolution,
            "attempts": self.attempts,
        }


class ModuleHealth:
    """Tracks the health state of a single module."""
    def __init__(self, module_name: str):
        self.module_name = module_name
        self.status = ModuleStatus.HEALTHY
        self.failures: List[FailureRecord] = []
        self.restart_count = 0
        self.last_healthy = datetime.now()
        self.last_failure: Optional[datetime] = None
        self.is_isolated = False
        self.max_failures_before_isolate = 5
        self.cooldown_until: Optional[datetime] = None

    @property
    def failure_rate(self) -> float:
        """Failures in last 10 minutes."""
        cutoff = datetime.now() - timedelta(minutes=10)
        recent = [f for f in self.failures if f.timestamp > cutoff]
        return len(recent)

    def record_failure(self, record: FailureRecord):
        self.failures.append(record)
        self.last_failure = datetime.now()
        self.status = ModuleStatus.DEGRADED
        if self.failure_rate >= self.max_failures_before_isolate:
            self.status = ModuleStatus.ISOLATED
            self.is_isolated = True

    def record_recovery(self, resolution: str = "auto_restart"):
        self.status = ModuleStatus.HEALTHY
        self.last_healthy = datetime.now()
        self.restart_count += 1
        if self.failures:
            self.failures[-1].resolved = True
            self.failures[-1].resolution = resolution

    def to_dict(self) -> Dict:
        return {
            "module": self.module_name,
            "status": self.status.value,
            "failure_count": len(self.failures),
            "restart_count": self.restart_count,
            "failure_rate_10m": self.failure_rate,
            "is_isolated": self.is_isolated,
            "last_healthy": self.last_healthy.isoformat(),
            "last_failure": self.last_failure.isoformat() if self.last_failure else None,
            "recent_errors": [f.to_dict() for f in self.failures[-3:]],
        }


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  SELF-HEAL ENGINE v2
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class SelfHealEngineV2:
    """
    Runtime monitoring and automatic recovery engine.
    Watches all JARVIS subsystems, detects failures, and performs:
      1. Automatic module restart
      2. Agent isolation (circuit breaker pattern)
      3. Escalation to debug/patch engine for deep fixes
      4. Continuous health reporting
    """

    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self.module_health: Dict[str, ModuleHealth] = {}
        self.monitored_modules: Dict[str, Any] = {}
        self.monitoring = False
        self.monitor_thread: Optional[threading.Thread] = None
        self.monitor_interval = 30  # seconds
        self.failure_log_path = os.path.join(WORKSPACE, "data", "heal_engine_log.json")
        self.failure_callbacks: List[Callable] = []
        self.recovery_callbacks: List[Callable] = []
        self._lock = threading.Lock()
        self._async_loop: Optional[asyncio.AbstractEventLoop] = None

        os.makedirs(os.path.join(WORKSPACE, "data"), exist_ok=True)
        os.makedirs(os.path.join(WORKSPACE, "logs"), exist_ok=True)

    # ── Registration ─────────────────────────────────────────────────

    def register_module(self, name: str, module_ref: Any, health_check: Callable = None):
        """Register a module for monitoring."""
        self.monitored_modules[name] = {
            "ref": module_ref,
            "health_check": health_check,
            "module_path": getattr(module_ref, "__module__", name) if hasattr(module_ref, "__module__") else name,
        }
        self.module_health[name] = ModuleHealth(name)
        logger.info(f"[SelfHeal] Registered module for monitoring: {name}")

    def on_failure(self, callback: Callable):
        """Register a callback for failure events."""
        self.failure_callbacks.append(callback)

    def on_recovery(self, callback: Callable):
        """Register a callback for recovery events."""
        self.recovery_callbacks.append(callback)

    # ── Core Functions ───────────────────────────────────────────────

    def monitor_modules(self):
        """Start the background module monitoring loop."""
        if self.monitoring:
            return
        self.monitoring = True
        self.monitor_thread = threading.Thread(
            target=self._monitor_loop, daemon=True, name="SelfHealMonitor"
        )
        self.monitor_thread.start()
        logger.info("[SelfHeal] Module monitoring started")

    def stop_monitoring(self):
        """Stop the monitoring loop."""
        self.monitoring = False
        logger.info("[SelfHeal] Module monitoring stopped")

    def detect_failure(self, module_name: str = None) -> List[Dict]:
        """
        Detect failures across all registered modules (or a specific one).
        Runs health checks and analyzes recent error patterns.
        """
        failures = []
        targets = {module_name: self.monitored_modules[module_name]} if module_name else self.monitored_modules

        for name, info in targets.items():
            health = self.module_health.get(name)
            if not health:
                continue

            # Skip isolated modules
            if health.is_isolated:
                failures.append({"module": name, "status": "isolated", "message": "Module is circuit-broken"})
                continue

            # Run custom health check if available
            check_fn = info.get("health_check")
            if check_fn:
                try:
                    result = check_fn()
                    if result is False or (isinstance(result, dict) and not result.get("healthy", True)):
                        msg = result.get("message", "Health check failed") if isinstance(result, dict) else "Health check returned False"
                        failures.append({"module": name, "status": "failing", "message": msg})
                except Exception as e:
                    tb = traceback.format_exc()
                    record = FailureRecord(name, e, tb, "health_check")
                    health.record_failure(record)
                    failures.append({
                        "module": name,
                        "status": "error_in_health_check",
                        "error": str(e),
                        "traceback": tb[:500],
                    })

            # Check failure rate
            if health.failure_rate >= 3:
                failures.append({
                    "module": name,
                    "status": "high_failure_rate",
                    "rate": health.failure_rate,
                    "message": f"{health.failure_rate} failures in last 10 minutes",
                })

        return failures

    def restart_module(self, module_name: str) -> Dict[str, Any]:
        """
        Attempt to restart a failing module by reimporting it.
        Uses hot-reload for Python modules.
        """
        if module_name not in self.monitored_modules:
            return {"success": False, "error": f"Module '{module_name}' not registered"}

        health = self.module_health[module_name]
        health.status = ModuleStatus.RESTARTING
        info = self.monitored_modules[module_name]

        try:
            module_path = info.get("module_path", "")
            if module_path and module_path in sys.modules:
                logger.info(f"[SelfHeal] Reloading module: {module_path}")
                mod = sys.modules[module_path]
                importlib.reload(mod)

                health.record_recovery("hot_reload")
                self._notify_recovery(module_name, "hot_reload")
                return {"success": True, "method": "hot_reload", "module": module_name}

            # Fallback: try reinitializing the module object
            ref = info.get("ref")
            if hasattr(ref, "reinitialize"):
                ref.reinitialize()
                health.record_recovery("reinitialize")
                self._notify_recovery(module_name, "reinitialize")
                return {"success": True, "method": "reinitialize", "module": module_name}

            if hasattr(ref, "__init__"):
                ref.__init__()
                health.record_recovery("re_init")
                self._notify_recovery(module_name, "re_init")
                return {"success": True, "method": "re_init", "module": module_name}

            return {"success": False, "error": "No restart mechanism available"}

        except Exception as e:
            tb = traceback.format_exc()
            logger.error(f"[SelfHeal] Restart failed for {module_name}: {e}")
            record = FailureRecord(module_name, e, tb, "restart_attempt")
            health.record_failure(record)
            return {"success": False, "error": str(e), "traceback": tb[:500]}

    def isolate_faulty_agent(self, module_name: str, reason: str = "") -> Dict[str, Any]:
        """
        Circuit-breaker: isolate a module that keeps failing.
        Prevents cascading failures across the system.
        """
        health = self.module_health.get(module_name)
        if not health:
            return {"success": False, "error": f"Module '{module_name}' not tracked"}

        health.is_isolated = True
        health.status = ModuleStatus.ISOLATED
        health.cooldown_until = datetime.now() + timedelta(minutes=5)

        logger.warning(f"[SelfHeal] ⚡ ISOLATED module: {module_name} — Reason: {reason or 'too many failures'}")
        self._broadcast("MODULE_ISOLATED", f"{module_name}: {reason or 'Circuit breaker tripped'}")

        return {
            "success": True,
            "module": module_name,
            "status": "isolated",
            "cooldown_until": health.cooldown_until.isoformat(),
            "reason": reason or "Circuit breaker: too many failures in window",
        }

    def unisolate_module(self, module_name: str) -> Dict[str, Any]:
        """Restore an isolated module to active status."""
        health = self.module_health.get(module_name)
        if not health:
            return {"success": False, "error": f"Module '{module_name}' not tracked"}

        health.is_isolated = False
        health.status = ModuleStatus.HEALTHY
        health.cooldown_until = None
        logger.info(f"[SelfHeal] ✅ Module restored: {module_name}")
        return {"success": True, "module": module_name, "status": "restored"}

    # ── Exception Handler (to be called from any module) ─────────

    def handle_exception(self, module_name: str, error: Exception, context: str = ""):
        """
        Universal exception handler. Called by modules when they catch errors.
        Logs, analyzes, and triggers recovery automatically.
        """
        tb = traceback.format_exc()
        record = FailureRecord(module_name, error, tb, context)

        with self._lock:
            health = self.module_health.get(module_name)
            if not health:
                health = ModuleHealth(module_name)
                self.module_health[module_name] = health
            health.record_failure(record)

        # Log to file
        self._log_failure(record)

        # Notify callbacks
        for cb in self.failure_callbacks:
            try:
                cb(record)
            except Exception:
                pass

        # Auto-recovery logic
        if health.failure_rate < health.max_failures_before_isolate:
            # Try restart
            result = self.restart_module(module_name)
            if result.get("success"):
                logger.info(f"[SelfHeal] Auto-recovered {module_name} via {result.get('method')}")
            else:
                # Escalate to debug engine
                self._escalate_to_debug(module_name, record)
        else:
            # Too many failures, isolate
            self.isolate_faulty_agent(module_name, f"Failure rate: {health.failure_rate}/10min")

    # ── Auto Recovery ────────────────────────────────────────────────

    def auto_recover(self) -> Dict[str, Any]:
        """
        Run a full recovery pass: detect   all failures and attempt fixes.
        Returns a summary of actions taken.
        """
        results = {
            "timestamp": datetime.now().isoformat(),
            "modules_checked": 0,
            "failures_detected": 0,
            "recoveries_attempted": 0,
            "recoveries_succeeded": 0,
            "modules_isolated": 0,
            "details": [],
        }

        failures = self.detect_failure()
        results["failures_detected"] = len(failures)

        for failure in failures:
            module_name = failure.get("module", "")
            results["modules_checked"] += 1

            if failure.get("status") == "isolated":
                # Check if cooldown has expired
                health = self.module_health.get(module_name)
                if health and health.cooldown_until and datetime.now() > health.cooldown_until:
                    self.unisolate_module(module_name)
                    restart_result = self.restart_module(module_name)
                    results["details"].append({
                        "module": module_name,
                        "action": "unisolate_and_restart",
                        "result": restart_result,
                    })
                continue

            # Attempt restart
            results["recoveries_attempted"] += 1
            restart_result = self.restart_module(module_name)

            if restart_result.get("success"):
                results["recoveries_succeeded"] += 1
            else:
                results["modules_isolated"] += 1
                self.isolate_faulty_agent(module_name, "Recovery failed")

            results["details"].append({
                "module": module_name,
                "action": "restart",
                "result": restart_result,
            })

        return results

    # ── Health Report ────────────────────────────────────────────────

    def get_health_report(self) -> Dict[str, Any]:
        """Get comprehensive health report of all monitored modules."""
        module_reports = {}
        total_failures = 0
        isolated_count = 0
        healthy_count = 0

        for name, health in self.module_health.items():
            module_reports[name] = health.to_dict()
            total_failures += len(health.failures)
            if health.is_isolated:
                isolated_count += 1
            elif health.status == ModuleStatus.HEALTHY:
                healthy_count += 1

        return {
            "timestamp": datetime.now().isoformat(),
            "monitoring_active": self.monitoring,
            "total_modules": len(self.module_health),
            "healthy_modules": healthy_count,
            "isolated_modules": isolated_count,
            "total_failures_recorded": total_failures,
            "modules": module_reports,
        }

    # ── Internal Methods ─────────────────────────────────────────────

    def _monitor_loop(self):
        """Background thread: periodically checks module health."""
        while self.monitoring:
            try:
                failures = self.detect_failure()
                if failures:
                    logger.warning(f"[SelfHeal] Detected {len(failures)} module issue(s)")
                    for failure in failures:
                        module_name = failure.get("module", "")
                        status = failure.get("status", "")
                        if status in ("failing", "high_failure_rate", "error_in_health_check"):
                            self.restart_module(module_name)

                # Check for modules that should be un-isolated
                for name, health in self.module_health.items():
                    if health.is_isolated and health.cooldown_until:
                        if datetime.now() > health.cooldown_until:
                            self.unisolate_module(name)
                            logger.info(f"[SelfHeal] Auto-restored {name} after cooldown")

            except Exception as e:
                logger.error(f"[SelfHeal] Monitor loop error: {e}")

            time.sleep(self.monitor_interval)

    def _log_failure(self, record: FailureRecord):
        """Persist failure to log file."""
        try:
            log_data = []
            if os.path.exists(self.failure_log_path):
                with open(self.failure_log_path, "r") as f:
                    log_data = json.load(f)

            log_data.append(record.to_dict())
            # Keep last 500 entries
            log_data = log_data[-500:]

            with open(self.failure_log_path, "w") as f:
                json.dump(log_data, f, indent=2)
        except Exception as e:
            logger.error(f"[SelfHeal] Failed to log failure: {e}")

    def _escalate_to_debug(self, module_name: str, record: FailureRecord):
        """Escalate a persistent failure to the debug engine."""
        try:
            from core.debug_engine import DebugEngine
            debugger = DebugEngine(brain_ref=self.brain)
            fix = debugger.analyze_and_fix(
                error_type=record.error_type,
                error_message=record.error_message,
                traceback_str=record.traceback,
                module_name=module_name,
            )
            if fix.get("success"):
                health = self.module_health.get(module_name)
                if health:
                    health.record_recovery("debug_engine_fix")
                logger.info(f"[SelfHeal] Debug engine fixed {module_name}")
        except ImportError:
            logger.warning("[SelfHeal] Debug engine not available for escalation")
        except Exception as e:
            logger.error(f"[SelfHeal] Debug escalation failed: {e}")

    def _notify_recovery(self, module_name: str, method: str):
        """Notify about successful recovery."""
        for cb in self.recovery_callbacks:
            try:
                cb(module_name, method)
            except Exception:
                pass
        self._broadcast("MODULE_RECOVERED", f"{module_name} recovered via {method}")

    def _broadcast(self, status: str, details: str = ""):
        """Emit status to the JARVIS UI via socket."""
        try:
            from core.socket_server import socket_manager
            socket_manager.emit("self_heal_status", {
                "status": status,
                "details": details,
                "timestamp": datetime.now().isoformat(),
            })
        except Exception:
            pass


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  SAFE EXECUTION WRAPPER
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def safe_execute(module_name: str, func: Callable, *args, **kwargs):
    """
    Wrap any function call with automatic failure detection and reporting.
    Usage: result = safe_execute("brain", brain.process, user_input)
    """
    try:
        return func(*args, **kwargs)
    except Exception as e:
        _engine = get_heal_engine()
        _engine.handle_exception(module_name, e, f"safe_execute({func.__name__})")
        return None


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  SINGLETON ACCESS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

_heal_engine: Optional[SelfHealEngineV2] = None

def get_heal_engine(brain_ref=None) -> SelfHealEngineV2:
    global _heal_engine
    if _heal_engine is None:
        _heal_engine = SelfHealEngineV2(brain_ref=brain_ref)
    elif brain_ref and not _heal_engine.brain:
        _heal_engine.brain = brain_ref
    return _heal_engine
