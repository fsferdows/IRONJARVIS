"""
JARVIS Hot Module Reload — Live Code Updates Without Restart
==============================================================
Reload any JARVIS module, skill, or agent without shutting down.

Features:
  - Hot-reload any Python module
  - Skill hot-swap
  - Agent reconfiguration
  - Dependency-aware reload ordering
  - Pre/post reload validation
"""

import os
import sys
import importlib
import importlib.util
import time
import logging
import traceback
from typing import Dict, List, Any, Optional
from datetime import datetime

WORKSPACE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

logger = logging.getLogger("HotReload")


class HotReloader:
    """
    Hot module reload engine for JARVIS.
    Allows live-updating any module without restarting the system.
    """

    def __init__(self):
        self.reload_history: List[Dict] = []
        self.max_history = 200
        self.reload_count = 0
        self.failed_reloads = 0

    # ── Core Reload Functions ────────────────────────────────────────

    def reload_module(self, module_name: str) -> Dict[str, Any]:
        """
        Hot-reload a Python module by its dotted name (e.g., 'core.brain').
        """
        result = {
            "module": module_name,
            "success": False,
            "timestamp": datetime.now().isoformat(),
            "method": "unknown",
        }

        try:
            if module_name in sys.modules:
                mod = sys.modules[module_name]

                # Pre-reload: check syntax of the source file
                source_file = getattr(mod, "__file__", None)
                if source_file and os.path.exists(source_file):
                    validation = self._validate_module(source_file)
                    if not validation["valid"]:
                        result["error"] = f"Syntax error: {validation['error']}"
                        self._record(result)
                        return result

                # Reload
                importlib.reload(mod)
                result["success"] = True
                result["method"] = "importlib.reload"
                self.reload_count += 1
                logger.info(f"[HotReload] ✅ Reloaded: {module_name}")

            else:
                # Module not loaded yet — import it
                mod = importlib.import_module(module_name)
                result["success"] = True
                result["method"] = "importlib.import_module"
                logger.info(f"[HotReload] ✅ Loaded: {module_name}")

        except Exception as e:
            result["error"] = str(e)
            result["traceback"] = traceback.format_exc()[:500]
            self.failed_reloads += 1
            logger.error(f"[HotReload] ❌ Failed: {module_name} — {e}")

        self._record(result)
        return result

    def reload_skill(self, skill_name: str) -> Dict[str, Any]:
        """
        Hot-reload a JARVIS skill module.
        Skills are in the skills/ directory.
        """
        # Map skill name to module path
        skill_module = f"skills.{skill_name}"
        skill_file = os.path.join(WORKSPACE, "skills", f"{skill_name}.py")

        if not os.path.exists(skill_file):
            # Try finding the skill
            for f in os.listdir(os.path.join(WORKSPACE, "skills")):
                if f.endswith(".py") and skill_name.lower() in f.lower():
                    skill_name = f.replace(".py", "")
                    skill_module = f"skills.{skill_name}"
                    skill_file = os.path.join(WORKSPACE, "skills", f)
                    break

        if not os.path.exists(skill_file):
            return {"success": False, "error": f"Skill not found: {skill_name}"}

        result = self.reload_module(skill_module)
        result["type"] = "skill"
        result["skill_name"] = skill_name

        # Re-register the skill with the brain if possible
        if result["success"]:
            try:
                mod = sys.modules.get(skill_module)
                if mod:
                    # Notify brain about the reloaded skill
                    self._broadcast("SKILL_RELOADED", skill_name)
            except Exception:
                pass

        return result

    def reload_agent(self, agent_name: str) -> Dict[str, Any]:
        """
        Hot-reload an agent module.
        """
        # Map agent name to module path
        agent_modules = {
            "brain": "core.brain",
            "soul": "core.soul",
            "agent_engine": "core.agent_engine",
            "decision_engine": "core.decision_engine",
            "immune_system": "core.immune_system",
            "knowledge_graph": "core.knowledge_graph",
            "persistent_memory": "core.persistent_memory",
            "emotional_intelligence": "core.emotional_intelligence",
            "nervous_system": "core.nervous_system",
            "self_heal": "core.self_heal",
            "self_heal_engine": "core.self_heal_engine",
            "self_patch_engine": "core.self_patch_engine",
            "debug_engine": "core.debug_engine",
            "swarm_controller": "core.swarm_controller",
            "cns": "core.cns",
            "continuous_learning": "core.continuous_learning",
            "vector_memory": "core.vector_memory",
            "safety_guard": "core.safety_guard",
            "hot_reload": "core.hot_reload",
            "crew_system": "core.crew_system",
        }

        module_name = agent_modules.get(agent_name.lower())
        if not module_name:
            # Try direct module name
            module_name = f"core.{agent_name}"

        result = self.reload_module(module_name)
        result["type"] = "agent"
        result["agent_name"] = agent_name
        return result

    def reload_all_skills(self) -> Dict[str, Any]:
        """Reload all skills."""
        results = {"total": 0, "success": 0, "failed": 0, "details": []}
        skills_dir = os.path.join(WORKSPACE, "skills")

        if not os.path.isdir(skills_dir):
            return {"error": "Skills directory not found"}

        for f in sorted(os.listdir(skills_dir)):
            if f.endswith(".py") and not f.startswith("_"):
                skill_name = f.replace(".py", "")
                result = self.reload_skill(skill_name)
                results["total"] += 1
                if result.get("success"):
                    results["success"] += 1
                else:
                    results["failed"] += 1
                results["details"].append(result)

        return results

    def reload_core(self) -> Dict[str, Any]:
        """
        Reload all core modules in dependency order.
        ⚠️ This is a heavy operation — use with caution.
        """
        # Reload order matters — dependencies first
        core_order = [
            "core.memory",
            "core.persistent_memory",
            "core.knowledge_graph",
            "core.emotional_intelligence",
            "core.decision_engine",
            "core.safety_guard",
            "core.vector_memory",
            "core.continuous_learning",
            "core.debug_engine",
            "core.self_patch_engine",
            "core.self_heal_engine",
            "core.hot_reload",
            "core.agent_engine",
            "core.swarm_controller",
            "core.soul",
            "core.cns",
        ]

        results = {"total": 0, "success": 0, "failed": 0, "details": []}

        for module_name in core_order:
            if module_name in sys.modules:
                result = self.reload_module(module_name)
                results["total"] += 1
                if result.get("success"):
                    results["success"] += 1
                else:
                    results["failed"] += 1
                    # Stop on failure to prevent cascade
                    results["details"].append(result)
                    logger.error(f"[HotReload] Stopping core reload: {module_name} failed")
                    break
                results["details"].append(result)

        return results

    # ── File Watching ────────────────────────────────────────────────

    def reload_changed_file(self, file_path: str) -> Dict[str, Any]:
        """Reload a module based on its file path."""
        # Convert file path to module name
        if not file_path.endswith(".py"):
            return {"success": False, "error": "Not a Python file"}

        try:
            rel_path = os.path.relpath(file_path, WORKSPACE)
            module_name = rel_path.replace(os.sep, ".").replace(".py", "")
            return self.reload_module(module_name)
        except ValueError:
            return {"success": False, "error": f"File not in workspace: {file_path}"}

    # ── Validation ───────────────────────────────────────────────────

    def _validate_module(self, file_path: str) -> Dict[str, Any]:
        """Validate a Python file before reloading."""
        import ast
        try:
            with open(file_path, "r", encoding="utf-8", errors="replace") as f:
                source = f.read()
            ast.parse(source)
            return {"valid": True}
        except SyntaxError as e:
            return {"valid": False, "error": f"Line {e.lineno}: {e.msg}"}
        except Exception as e:
            return {"valid": False, "error": str(e)}

    # ── Stats & History ──────────────────────────────────────────────

    def get_stats(self) -> Dict[str, Any]:
        return {
            "total_reloads": self.reload_count,
            "failed_reloads": self.failed_reloads,
            "success_rate": f"{(self.reload_count / max(1, self.reload_count + self.failed_reloads) * 100):.0f}%",
            "recent": self.reload_history[-10:],
        }

    def _record(self, result: Dict):
        self.reload_history.append(result)
        if len(self.reload_history) > self.max_history:
            self.reload_history = self.reload_history[-self.max_history:]

    def _broadcast(self, status: str, details: str = ""):
        """Emit status to JARVIS UI."""
        try:
            from core.socket_server import socket_manager
            socket_manager.emit("hot_reload_status", {
                "status": status,
                "details": details,
                "timestamp": datetime.now().isoformat(),
            })
        except Exception:
            pass


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  SINGLETON
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

_reloader: Optional[HotReloader] = None

def get_hot_reloader() -> HotReloader:
    global _reloader
    if _reloader is None:
        _reloader = HotReloader()
    return _reloader
