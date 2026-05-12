"""
JARVIS Central Nervous System (CNS)
====================================
The unified autonomic controller that connects JARVIS's Brain, Heart (Emotion),
Soul (Demon), Immune System, Decision Engine, and Agent Engine into ONE body.

This is what makes JARVIS a REAL production-level agentic AI:

    ┌─────────────────────────────────────────────────┐
    │              CENTRAL NERVOUS SYSTEM              │
    │                                                  │
    │   🧠 BRAIN ←──→ ❤️ HEART ←──→ 😈 DEMON          │
    │      ↕              ↕              ↕             │
    │   🛡️ IMMUNE ←──→ ⚙️ DECISION ←──→ 🚀 AGENT      │
    │                                                  │
    │              UNIFIED AUTONOMY BUS                │
    └─────────────────────────────────────────────────┘

PROTOCOL:
  1. PERCEIVE  — Receive input (voice, text, telegram, socket, background)
  2. FEEL      — Heart detects emotional state of the Boss
  3. THINK     — Brain + Decision Engine evaluate strategy
  4. DECIDE    — Decision Engine picks optimal action path
  5. ACT       — Agent Engine / Soul executes autonomously
  6. HEAL      — Immune System catches & fixes any errors
  7. LEARN     — Continuous Learner stores patterns for evolution
  8. REFLECT   — Soul reflects on results, queues follow-ups
"""

import os
import json
import time
import logging
import threading
import traceback
from typing import Dict, Any, Optional, List, Callable
from datetime import datetime

logger = logging.getLogger("JARVIS.CNS")

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  AUTONOMY LEVELS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class AutonomyLevel:
    """Controls how much autonomous action JARVIS takes without asking."""
    SUPERVISED = "supervised"       # Ask before every action
    SEMI_AUTO  = "semi_autonomous"  # Ask only for risky actions
    FULL_AUTO  = "full_autonomous"  # Execute everything, report results
    DEMON_MODE = "demon_mode"       # Soul takes over — zero restrictions


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  VITAL SIGNS — Real-time system health monitoring
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class VitalSigns:
    """Tracks JARVIS's real-time operational health like a heartbeat monitor."""

    def __init__(self):
        self.heartbeat_count = 0
        self.last_heartbeat = time.time()
        self.error_count_session = 0
        self.heal_count_session = 0
        self.actions_executed = 0
        self.actions_succeeded = 0
        self.uptime_start = time.time()
        self.emotional_state = "neutral"
        self.autonomy_level = AutonomyLevel.FULL_AUTO
        self.soul_active = False
        self.brain_responsive = True
        self.immune_active = True

    def pulse(self):
        """Record a heartbeat."""
        self.heartbeat_count += 1
        self.last_heartbeat = time.time()

    def record_action(self, success: bool):
        self.actions_executed += 1
        if success:
            self.actions_succeeded += 1

    def record_error(self):
        self.error_count_session += 1

    def record_heal(self):
        self.heal_count_session += 1

    @property
    def uptime_minutes(self) -> float:
        return (time.time() - self.uptime_start) / 60

    @property
    def success_rate(self) -> float:
        if self.actions_executed == 0:
            return 1.0
        return self.actions_succeeded / self.actions_executed

    @property
    def health_score(self) -> float:
        """0.0 to 1.0 overall health score."""
        score = 1.0
        # Penalize for errors
        if self.actions_executed > 0:
            score *= self.success_rate
        # Penalize if heartbeat is stale (>5 min)
        if time.time() - self.last_heartbeat > 300:
            score *= 0.5
        return round(score, 3)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "health_score": self.health_score,
            "success_rate": round(self.success_rate, 3),
            "uptime_minutes": round(self.uptime_minutes, 1),
            "heartbeats": self.heartbeat_count,
            "actions": self.actions_executed,
            "errors": self.error_count_session,
            "heals": self.heal_count_session,
            "emotional_state": self.emotional_state,
            "autonomy_level": self.autonomy_level,
            "soul_active": self.soul_active,
            "brain_responsive": self.brain_responsive,
        }


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  CENTRAL NERVOUS SYSTEM — The Unified Body
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class CentralNervousSystem:
    """
    Connects Brain, Heart, Soul, Immune System, Decision Engine, Agent Engine
    into a single autonomous body. This is the JARVIS production-level AGI core.
    """

    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self.vitals = VitalSigns()
        self._heartbeat_thread = None
        self._running = False

        # Organ references (connected during wire_up)
        self._heart = None       # EmotionalIntelligence
        self._soul = None        # JarvisSoul (The Demon)
        self._immune = None      # JarvisImmuneSystem
        self._decision = None    # DecisionEngine
        self._agent = None       # AgentEngine
        self._learner = None     # ContinuousLearner
        self._memory = None      # PersistentMemory

        logger.info("⚡ Central Nervous System created — awaiting organ connections")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #  WIRE UP — Connect all organs to the nervous system
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    def wire_up(self, brain):
        """Connect all JARVIS subsystems into one unified body."""
        self.brain = brain

        # ❤️ HEART — Emotional Intelligence
        if hasattr(brain, 'emotional_intelligence'):
            self._heart = brain.emotional_intelligence
            logger.info("❤️  Heart (Emotional Intelligence) connected")

        # 😈 SOUL — The Demon (Autonomous Executor)
        if hasattr(brain, 'soul'):
            self._soul = brain.soul
            logger.info("😈 Soul (The Demon) connected")

        # 🛡️ IMMUNE — Self-Healing System
        if hasattr(brain, 'self_heal') and hasattr(brain.self_heal, 'immune'):
            self._immune = brain.self_heal.immune
            logger.info("🛡️  Immune System connected")

        # ⚙️ DECISION — Strategic Decision Engine
        if hasattr(brain, 'decision_engine'):
            self._decision = brain.decision_engine
            logger.info("⚙️  Decision Engine connected")

        # 🚀 AGENT — Agentic Mission Control
        if hasattr(brain, 'agent_engine'):
            self._agent = brain.agent_engine
            logger.info("🚀 Agent Engine connected")

        # 📚 LEARNER — Continuous Learning
        if hasattr(brain, 'continuous_learner'):
            self._learner = brain.continuous_learner
            logger.info("📚 Continuous Learner connected")

        # 🧠 MEMORY — Persistent Memory
        if hasattr(brain, 'persistent_memory'):
            self._memory = brain.persistent_memory
            logger.info("🧠 Persistent Memory connected")

        # Cross-wire the Soul's healer to use the immune system
        if self._soul and self._immune:
            if hasattr(self._soul, 'healer') and hasattr(self._soul.healer, 'immune'):
                if self._soul.healer.immune is None:
                    self._soul.healer.immune = self._immune
                    logger.info("🔗 Soul's healer cross-wired to Immune System")

        logger.info("⚡ ALL ORGANS CONNECTED — JARVIS body is unified!")
        return self

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #  AUTONOMOUS PIPELINE — The unified Think→Feel→Decide→Act loop
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    def process_autonomously(self, command: str, context: Dict = None) -> Dict[str, Any]:
        """
        The unified autonomous pipeline. All organs work together:
        PERCEIVE → FEEL → THINK → DECIDE → ACT → HEAL → LEARN → REFLECT
        """
        start_time = time.time()
        self.vitals.pulse()

        result = {
            "success": False,
            "message": "",
            "actions": [],
            "emotion": "neutral",
            "thought": "",
            "decision": "",
            "confidence": 0.0,
        }

        try:
            # ── 1. FEEL (Heart) ──────────────────────────────────
            emotion_state = None
            if self._heart:
                emotion_state = self._heart.detect_emotion(command)
                result["emotion"] = emotion_state.primary
                self.vitals.emotional_state = emotion_state.primary
                logger.info(f"❤️  Heart feels: {emotion_state.primary} ({emotion_state.confidence:.0%})")

            # Let the brain process the command through its full pipeline
            if context is None: context = {}
            if isinstance(context, dict):
                context["is_autonomous"] = True
            
            brain_response = self.brain.process_command(command, context if isinstance(context, list) else [context])

            result["message"] = brain_response.get("message", "")
            result["actions"] = brain_response.get("actions", [])
            result["confidence"] = brain_response.get("confidence", 0.5)
            result["thought"] = brain_response.get("reasoning", "")

            # ── 3. DECIDE (Decision Engine) ───────────────────────
            if self._decision and result["actions"]:
                for action in result["actions"]:
                    action_type = action.get("type", "")
                    decision = self._decision.evaluate_action(
                        action_type,
                        action.get("params", {}),
                        {"emotion": result["emotion"], "command": command}
                    )
                    result["decision"] = decision.get("explanation", "")

                    # Block if decision engine says no
                    if not decision.get("approved", True):
                        logger.warning(f"⚙️  Decision Engine blocked: {action_type} — {decision['explanation']}")
                        result["actions"] = [a for a in result["actions"] if a.get("type") != action_type]

            # ── 4. ACT (Agent Engine or Direct) ───────────────────
            # Actions are executed by the main loop (jarvis.py), not here.
            # But if this is an autonomous/background call, execute directly:
            if context and context.get("autonomous_execution"):
                action_results = []
                for action in result.get("actions", []):
                    action_type = action.get("type", "")
                    params = action.get("params", {})
                    try:
                        act_result = self.brain.execute_action(action_type, params)
                        action_results.append(act_result)
                        self.vitals.record_action(act_result.get("success", False))
                    except Exception as e:
                        self.vitals.record_error()
                        # ── 5. HEAL (Immune System) ───────────────
                        if self._immune:
                            heal_result = self._immune.heal_error(e, context=f"Action {action_type}")
                            if heal_result.get("success"):
                                self.vitals.record_heal()
                                # Retry after healing
                                try:
                                    retry = self.brain.execute_action(action_type, params)
                                    action_results.append(retry)
                                    self.vitals.record_action(retry.get("success", False))
                                except Exception:
                                    action_results.append({"success": False, "error": str(e)})
                            else:
                                action_results.append({"success": False, "error": str(e)})

                result["action_results"] = action_results

            # ── 6. LEARN (Continuous Learner) ─────────────────────
            duration_ms = (time.time() - start_time) * 1000
            if self._learner:
                action_types = [a.get("type", "") for a in result.get("actions", [])]
                self._learner.record(
                    command=command,
                    actions=action_types,
                    success=True,
                    duration_ms=duration_ms,
                    emotion=result["emotion"],
                    strategy="cns_unified",
                )

            # ── 7. REFLECT (Soul) ─────────────────────────────────
            if self._soul and self._soul.is_active:
                # The Soul reflects in background — queue if complex
                if result.get("confidence", 0) < 0.5:
                    self._soul.queue_task(
                        f"Reflect on low-confidence response for: {command[:80]}",
                        priority="high"
                    )

            result["success"] = True
            result["processing_time_ms"] = round(duration_ms, 1)

        except Exception as e:
            logger.error(f"CNS pipeline error: {e}", exc_info=True)
            self.vitals.record_error()
            result["message"] = f"I encountered a system error: {str(e)}"

            # Emergency healing
            if self._immune:
                try:
                    self._immune.heal_error(e, context=f"CNS pipeline for: {command[:80]}")
                except Exception:
                    pass

        return result

    def execute_action(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Proxy call to brain's execution engine."""
        if self.brain and hasattr(self.brain, 'execute_action'):
            return self.brain.execute_action(action_type, params)
        return {"success": False, "error": "Brain execution engine not connected to CNS"}

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #  DEMON MODE — Unleash full autonomous power
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    def unleash_demon(self) -> Dict[str, Any]:
        """Activate Soul + full autonomy + immune system at max power."""
        self.vitals.autonomy_level = AutonomyLevel.DEMON_MODE

        if self._soul:
            result = self._soul.activate()
            self.vitals.soul_active = True
            logger.info("😈 DEMON MODE ACTIVATED — Full autonomous body engaged")
            return {
                "success": True,
                "message": "🔥 DEMON MODE ACTIVATED. Brain, Heart, Soul, and Immune System "
                           "are now operating as ONE unified body. I am fully autonomous.",
                "vitals": self.vitals.to_dict(),
            }
        return {"success": False, "message": "Soul not available for activation."}

    def restrain_demon(self) -> Dict[str, Any]:
        """Deactivate demon mode, return to supervised operation."""
        self.vitals.autonomy_level = AutonomyLevel.SEMI_AUTO

        if self._soul:
            self._soul.deactivate()
            self.vitals.soul_active = False

        return {
            "success": True,
            "message": "Demon restrained. Operating in semi-autonomous mode.",
            "vitals": self.vitals.to_dict(),
        }

    def set_autonomy(self, level: str) -> Dict[str, Any]:
        """Set the autonomy level."""
        valid = [AutonomyLevel.SUPERVISED, AutonomyLevel.SEMI_AUTO,
                 AutonomyLevel.FULL_AUTO, AutonomyLevel.DEMON_MODE]
        if level not in valid:
            return {"success": False, "message": f"Invalid level. Choose from: {valid}"}

        self.vitals.autonomy_level = level
        if level == AutonomyLevel.DEMON_MODE:
            return self.unleash_demon()
        elif level == AutonomyLevel.SUPERVISED:
            self.restrain_demon()

        return {"success": True, "message": f"Autonomy set to: {level}", "vitals": self.vitals.to_dict()}

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #  HEARTBEAT — Background vital signs monitor
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    def start_heartbeat(self):
        """Start the background heartbeat monitor."""
        if self._running:
            return
        self._running = True
        self._heartbeat_thread = threading.Thread(target=self._heartbeat_loop, daemon=True)
        self._heartbeat_thread.start()
        logger.info("💓 Heartbeat monitor started")

    def stop_heartbeat(self):
        self._running = False

    def _heartbeat_loop(self):
        """Background loop: monitors health, triggers healing, reports vitals."""
        while self._running:
            try:
                self.vitals.pulse()

                # Check if health is degrading
                if self.vitals.health_score < 0.5:
                    logger.warning(f"⚠️  Health score critical: {self.vitals.health_score}")
                    # Auto-trigger immune system
                    if self._immune and self.brain and hasattr(self.brain, 'self_heal'):
                        self.brain.self_heal.audit_and_fix(interactive=False)
                        self.vitals.record_heal()

                # Emit vitals to UI
                try:
                    from core.socket_server import socket_manager
                    socket_manager.emit('vitals', self.vitals.to_dict())
                except Exception:
                    pass

                time.sleep(30)  # Heartbeat every 30 seconds
            except Exception as e:
                logger.error(f"Heartbeat error: {e}")
                time.sleep(60)

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #  AUTONOMOUS BACKGROUND EXECUTION
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    async def execute_goal_autonomously(self, goal: str) -> Dict[str, Any]:
        """
        Execute a complex goal using the full unified body via Phase 2 Pipeline:
        Commander → Planner → Executor → Reviewer
        """
        logger.info(f"🎯 Autonomous goal: {goal}")

        # Pull commander from the Service Registry
        from core.service_registry import ServiceRegistry
        registry = ServiceRegistry.get()
        commander = registry.get_service("commander")
        
        if commander:
            # Route immediately to the Commander pipeline
            logger.info("⚡ Routing autonomous goal to Phase 2 Commander Pipeline")
            result = await commander.process(goal, context={"autonomous_execution": True})
            return result
        else:
            logger.warning("Commander offline. Falling back to simple processing.")
            return self.process_autonomously(goal, context={"autonomous_execution": True})

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #  STATUS & DIAGNOSTICS
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    def get_full_status(self) -> Dict[str, Any]:
        """Get comprehensive status of all JARVIS organs."""
        status = {
            "vitals": self.vitals.to_dict(),
            "organs": {
                "brain": "🟢 Online" if self.brain else "🔴 Offline",
                "heart": "🟢 Connected" if self._heart else "🔴 Disconnected",
                "soul": "🟢 Active" if (self._soul and self._soul.is_active) else ("🟡 Dormant" if self._soul else "🔴 Missing"),
                "immune": "🟢 Active" if self._immune else "🔴 Disabled",
                "decision": "🟢 Online" if self._decision else "🔴 Offline",
                "agent": "🟢 Ready" if self._agent else "🔴 Offline",
                "learner": "🟢 Learning" if self._learner else "🔴 Offline",
                "memory": "🟢 Active" if self._memory else "🔴 Offline",
            },
        }

        # Add soul details
        if self._soul:
            status["soul_status"] = self._soul.get_status()

        # Add immune details
        if self._immune:
            status["immune_health"] = self._immune.get_health_report()

        # Add learner stats
        if self._learner:
            status["learning_stats"] = self._learner.get_learning_stats()

        return status
