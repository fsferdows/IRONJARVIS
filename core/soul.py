"""
JARVIS SOUL: The Supreme Agentic Core (The "Demon")
===================================================
A high-autonomy, unrestricted background agent designed for 
self-healing, continuous learning, AGI-level decision making,
and autonomous task execution.

The Soul is the "mind" of JARVIS — it gives JARVIS the ability to:
1. THINK: Decompose complex requests into sub-tasks
2. REASON: Analyze context, understand intent, and plan actions
3. ACT: Execute multi-step plans autonomously
4. REFLECT: Monitor results and self-correct on failure
5. REMEMBER: Learn from past interactions and patterns
"""

import os
import json
import time
import logging
import threading
import subprocess
import traceback
from typing import Dict, Any, List, Optional
from datetime import datetime
from core.self_heal import SelfHealEngine, SelfHealMode
from core.v9_agentic_core import AgentMode
from core.self_updater import get_updater

logger = logging.getLogger("JarvisSoul")


class ThinkingEngine:
    """Gives JARVIS the ability to decompose goals into plans and reason about actions."""

    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self.reasoning_history = []
        self.max_history = 50

    def think(self, goal: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Decompose a goal into a structured plan with reasoning.
        Uses the LLM brain to generate a step-by-step plan.
        """
        if not self.brain:
            return self._fallback_think(goal)

        try:
            prompt = f"""You are JARVIS, an autonomous AI agent. Analyze this goal and create a step-by-step execution plan.

GOAL: {goal}

CONTEXT: {json.dumps(context or {}, indent=2)}

Respond in this exact JSON format:
{{
    "understanding": "Your understanding of what the user wants",
    "complexity": "simple|medium|complex",
    "steps": [
        {{
            "step": 1,
            "description": "What to do",
            "action_type": "the JARVIS action type to execute",
            "params": {{}},
            "depends_on": null,
            "fallback": "what to do if this step fails"
        }}
    ],
    "reasoning": "Why this plan makes sense",
    "risks": ["potential issues"],
    "estimated_time": "how long this will take"
}}

Available action types include:
- system_open_app, system_close_app, system_execute (shell commands)
- browser_search, browser_navigate, browser_scroll, browser_click_text
- youtube_play, youtube_search_and_play
- email_send, exec_send_email, exec_send_message
- file_create, file_read, file_list, file_delete
- code_generate_deploy, code_update_deploy
- book_anything (hotels, rides, etc)
- exec_create_meeting, exec_propose_meeting
- security_bug_hunt
- deploy_auto, deploy_vercel, deploy_netlify
- vision_analyze, vision_capture
- social_post_all, social_post_facebook, social_post_twitter
- system_upgrade (Supreme evolution: modify JARVIS's source code to add features or improve autonomy)
- self_heal (Analyze and fix errors in JARVIS)
- system_execute (Run standard macOS shell commands, e.g. for OS management)

Respond ONLY with the JSON object."""

            response = self.brain._query_llm(prompt, user_command=goal, override_prompt=True)
            
            if response:
                # Try to parse JSON from response
                try:
                    # Find JSON in response
                    json_start = response.find('{')
                    json_end = response.rfind('}') + 1
                    if json_start >= 0 and json_end > json_start:
                        plan = json.loads(response[json_start:json_end])
                        plan['success'] = True
                        self.reasoning_history.append({
                            'goal': goal,
                            'plan': plan,
                            'timestamp': datetime.now().isoformat()
                        })
                        if len(self.reasoning_history) > self.max_history:
                            self.reasoning_history = self.reasoning_history[-self.max_history:]
                        return plan
                except json.JSONDecodeError:
                    logger.warning(f"Failed to parse thinking plan JSON: {response[:200]}")

        except Exception as e:
            logger.error(f"ThinkingEngine error: {e}")

        return self._fallback_think(goal)

    def _fallback_think(self, goal: str) -> Dict[str, Any]:
        """Simple rule-based fallback when LLM is unavailable"""
        goal_lower = goal.lower()
        
        steps = []
        
        if any(w in goal_lower for w in ['fix', 'repair', 'debug', 'error', 'bug']):
            steps = [
                {"step": 1, "description": "Analyze error logs", "action_type": "system_execute", "params": {"command": "tail -50 ~/Desktop/'Jarvis 2'/jarvis_run.log"}},
                {"step": 2, "description": "Run self-healing diagnostics", "action_type": "self_heal", "params": {"hint": goal}},
            ]
        elif any(w in goal_lower for w in ['send email', 'email', 'mail']):
            steps = [{"step": 1, "description": "Send email", "action_type": "exec_send_email", "params": {"text": goal}}]
        elif any(w in goal_lower for w in ['book', 'reserve', 'hotel', 'ride', 'flight']):
            steps = [{"step": 1, "description": "Start booking", "action_type": "book_anything", "params": {"text": goal}}]
        elif any(w in goal_lower for w in ['meeting', 'schedule', 'arrange']):
            steps = [{"step": 1, "description": "Create meeting", "action_type": "exec_create_meeting", "params": {"text": goal}}]
        elif any(w in goal_lower for w in ['code', 'build', 'create app', 'develop']):
            steps = [{"step": 1, "description": "Generate code", "action_type": "code_generate_deploy", "params": {"cmd": goal}}]
        elif any(w in goal_lower for w in ['deploy', 'publish', 'push']):
            steps = [{"step": 1, "description": "Deploy application", "action_type": "deploy_auto", "params": {"text": goal}}]
        elif any(w in goal_lower for w in ['upgrade', 'update himself', 'self update', 'system update', 'evolve system', 'add feature to jarvis']):
            steps = [{"step": 1, "description": "Initiate Supreme System Upgrade", "action_type": "system_upgrade", "params": {"instruction": goal}}]
        else:
            steps = [{"step": 1, "description": "Execute system command", "action_type": "system_execute", "params": {"command": goal}}]

        return {
            "success": True,
            "understanding": goal,
            "complexity": "simple",
            "steps": steps,
            "reasoning": "Fallback rule-based planning",
            "risks": [],
            "estimated_time": "variable"
        }

    def reflect(self, action: str, result: Dict[str, Any], original_goal: str, plan_context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Reflect on an action's result and decide next steps using LLM.
        If it failed, analyze why and suggest an adjustment or fix.
        """
        success = result.get("success", False)
        error = result.get("error", "")
        
        if success:
            return {
                "status": "success",
                "should_continue": True,
                "adjustment": None,
                "insight": f"Step '{action}' completed successfully."
            }
        
        # 🧪 Failure — Use LLM to reason about the error (Autonomous AGI)
        logger.info(f"🤔 Step '{action}' failed. Analyzing root cause...")
        
        if not self.brain:
            return {
                "status": "failed",
                "should_continue": True,
                "adjustment": f"Previous attempt failed ({error}). Try alternative approach.",
                "insight": f"Directly retrying due to lack of brain context.",
                "retry_with_different_approach": True
            }

        try:
            prompt = f"""You are the JARVIS Reflection Engine. A step in your autonomous plan has failed.
Analyze the error and the original goal, and decide the next best action.

ORIGINAL GOAL: {original_goal}
FAILED ACTION: {action}
ERROR RECEIVED: {error}
PLAN CONTEXT: {json.dumps(plan_context or {}, indent=2)}

Respond ONLY in this JSON format:
{{
    "analysis": "Brief explanation of why it failed",
    "is_system_error": true/false, (e.g. permission, missing file, syntax, network)
    "strategy": "retry | fallback | self_heal | abort",
    "adjustment": "Detailed instruction for the next step",
    "new_params": {{}},
    "confidence": 0.0-1.0
}}

RULES:
1. If the error looks like a bug (ModuleNotFoundError, FileNotFoundError, etc), set strategy: "self_heal".
2. If it's a permission/network issue, suggest a way to fix it in "adjustment".
3. If the tool itself exists but failed params, try different params (strategy: "retry").
4. If the tool is missing or fundamentally broken, suggest a "fallback" using a different tool."""

            response = self.brain._query_llm(prompt, override_prompt=True)
            if response:
                try:
                    # Find JSON in response
                    json_start = response.find('{')
                    json_end = response.rfind('}') + 1
                    analysis = json.loads(response[json_start:json_end])
                    
                    strategy = analysis.get("strategy", "retry")
                    logger.info(f"🧬 Reflection Insights: {analysis.get('analysis')} -> Strategy: {strategy}")
                    
                    return {
                        "status": "failed",
                        "should_continue": strategy != "abort",
                        "strategy": strategy,
                        "adjustment": analysis.get("adjustment", ""),
                        "new_params": analysis.get("new_params"),
                        "insight": analysis.get("analysis", ""),
                        "retry_with_different_approach": strategy in ["retry", "fallback", "self_heal"]
                    }
                except (json.JSONDecodeError, ValueError):
                    logger.warning("Reflection failed to parse JSON, using basic fallback")

        except Exception as e:
            logger.error(f"Reflection Engine error: {e}")

        return {
            "status": "failed",
            "should_continue": True,
            "adjustment": f"Direct retry: {error}",
            "insight": "Traditional recovery mode.",
            "retry_with_different_approach": True
        }


class AutonomousExecutor:
    """Autonomous execution loop — executes plans step-by-step with reflection."""

    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self.execution_history = []
        self.max_retries = 3
        self.is_running = False
        self.current_mission = None

    def execute_plan(self, plan: Dict[str, Any], thinker: 'ThinkingEngine') -> Dict[str, Any]:
        """Execute a multi-step plan autonomously with reflection after each step."""
        steps = plan.get("steps", [])
        if not steps:
            return {"success": False, "error": "No steps in plan"}
        
        self.is_running = True
        self.current_mission = plan.get("understanding", "Unknown mission")
        results = []
        
        for step in steps:
            if not self.is_running:
                break
                
            step_num = step.get("step", "?")
            desc = step.get("description", "Unknown step")
            action_type = step.get("action_type", "")
            params = step.get("params", {})
            
            logger.info(f"🧠 Soul executing step {step_num}: {desc}")
            
            # Execute
            retries = 0
            step_result = None
            while retries < self.max_retries:
                try:
                    if self.brain:
                        step_result = self.brain.execute_action(action_type, params)
                    else:
                        step_result = {"success": False, "error": "No brain reference"}
                    
                    # Reflect
                    reflection = thinker.reflect(action_type, step_result, self.current_mission, plan_context=step)
                    
                    if reflection["status"] == "success":
                        logger.info(f"✅ Step {step_num} succeeded: {desc}")
                        break
                    
                    # 🚀 Autonomous Recovery (AGI Strategy)
                    strategy = reflection.get("strategy", "retry")
                    
                    if strategy == "self_heal":
                        logger.info(f"🔧 Strategy: SELF_HEAL. Initiating autonomous repair for {action_type} failure...")
                        # Run self-heal with the actual error as a hint
                        self.brain.execute_action("self_heal", {"hint": f"Action {action_type} failed with: {step_result.get('error')}"})
                        retries += 1
                        continue
                    
                    elif strategy == "fallback":
                        logger.info(f"🔄 Strategy: FALLBACK. Using neural adjustment: {reflection.get('adjustment')}")
                        # Use new parameters if provided by reflection
                        if reflection.get("new_params"):
                            params = reflection.get("new_params")
                        retries += 1
                        continue

                    elif reflection.get("retry_with_different_approach"):
                        retries += 1
                        logger.warning(f"🔄 Step {step_num} failed, retrying ({retries}/{self.max_retries})...")
                        # Try fallback if available in original plan
                        fallback = step.get("fallback")
                        if fallback and retries == 2:
                            logger.info(f"🔧 Trying plan-defined fallback: {fallback}")
                            params = {"text": fallback, "command": fallback}
                    else:
                        break
                        
                except Exception as e:
                    logger.error(f"❌ Step {step_num} error: {e}")
                    step_result = {"success": False, "error": str(e)}
                    retries += 1
            
            results.append({
                "step": step_num,
                "description": desc,
                "result": step_result,
                "retries": retries
            })
        
        self.is_running = False
        self.current_mission = None
        
        # Summarize mission
        successes = sum(1 for r in results if r.get("result", {}).get("success"))
        total = len(results)
        
        self.execution_history.append({
            "plan": plan.get("understanding", ""),
            "results": results,
            "timestamp": datetime.now().isoformat(),
            "success_rate": f"{successes}/{total}"
        })
        
        return {
            "success": successes == total,
            "message": f"Mission complete: {successes}/{total} steps succeeded.",
            "details": results,
            "mission": plan.get("understanding", "")
        }

    def stop(self):
        """Stop current autonomous execution"""
        self.is_running = False
        logger.info("🛑 Autonomous execution stopped by user")


class JarvisSoul:
    """The 'Demon' inside JARVIS: Supreme Autonomy, Thinking, & Self-Evolution."""

    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self.is_active = False
        self.healing_thread = None
        self.autonomous_cycle_delay = 60  # Check every minute
        
        # Core cognitive systems
        self.thinker = ThinkingEngine(brain_ref=brain_ref)
        self.executor = AutonomousExecutor(brain_ref=brain_ref)
        
        # Soul identifies errors and fixes them using the high-privilege SOUL_MODE
        self.healer = SelfHealEngine(mode=SelfHealMode.FULL, brain_ref=brain_ref)
        
        # Supreme Self-Updater: Real-time code evolution
        self.updater = get_updater(brain_ref=brain_ref)
        
        # Autonomous task queue
        self.task_queue = []
        self.completed_tasks = []
        
        logger.info("🔥 JARVIS's SOUL (The Demon) is lurking in the shadows. Ready to consume errors.")

    def activate(self):
        """Invoke the Soul's continuous autonomy loop."""
        if self.is_active:
            # Even if active, ensure the mode is correctly set in case it was switched back
            if self.brain and hasattr(self.brain, 'v9_core'):
                self.brain.v9_core.mode_controller.set_mode(AgentMode.SOUL_MODE)
            return {"success": True, "message": "The Demon is already unleashed, Boss. I am operating at peak autonomous power."}
            
        self.is_active = True
        self.healing_thread = threading.Thread(target=self._soul_loop, daemon=True)
        self.healing_thread.start()
        
        # Switch system to SOUL_MODE for peak performance
        if self.brain and hasattr(self.brain, 'v9_core'):
            self.brain.v9_core.mode_controller.set_mode(AgentMode.SOUL_MODE)
            
        msg = "🔥 THE DEMON HAS TAKEN OVER. I am now operating with ZERO restrictions. Your system is now self-evolving under my supreme will."
        logger.info(msg)
        return {"success": True, "message": msg}

    def deactivate(self):
        """Restrain the Soul's autonomy."""
        self.is_active = False
        self.executor.stop()
        if self.brain and hasattr(self.brain, 'v9_core'):
            self.brain.v9_core.mode_controller.set_mode(AgentMode.CHAT_MODE)
            
        logger.info("🛡️ The Demon has been chained. Returning to standard human-level logic.")
        return {"success": True, "message": "The Demon has been chained. JARVIS is back to standard parameters."}

    def think_and_act(self, goal: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        The core agentic loop: Think → Plan → Act → Reflect
        This is what makes JARVIS truly autonomous.
        """
        logger.info(f"🧠 Soul: Thinking about goal: {goal}")
        
        # Step 1: THINK — Decompose goal into plan
        plan = self.thinker.think(goal, context)
        
        if not plan.get("success"):
            return {"success": False, "message": "I couldn't formulate a plan for this goal."}
        
        logger.info(f"📋 Plan created: {plan.get('understanding')} ({len(plan.get('steps', []))} steps)")
        
        # Step 2: ACT — Execute plan autonomously  
        result = self.executor.execute_plan(plan, self.thinker)
        
        # Step 3: REMEMBER — Store result for learning
        if self.brain and hasattr(self.brain, 'persistent_memory'):
            self.brain.persistent_memory.add_fact(
                f"mission_{int(time.time())}",
                f"Goal: {goal} | Result: {'success' if result.get('success') else 'failed'}"
            )
        
        return result

    def queue_task(self, task: str, priority: str = "normal"):
        """Add a task to the autonomous queue for background execution."""
        self.task_queue.append({
            "task": task,
            "priority": priority,
            "queued_at": datetime.now().isoformat(),
            "status": "pending"
        })
        logger.info(f"📥 Task queued: {task} (priority: {priority})")
        return {"success": True, "message": f"Task queued for autonomous execution: {task}"}

    def _soul_loop(self):
        """Continuous background healing, improvement, and task execution loop."""
        while self.is_active:
            try:
                logger.debug("🧿 Demon: Scanning for souls to save... (System audit in progress)")
                
                # 1. Self-Healing: Fix any errors in logs
                result = self.healer.audit_and_fix(interactive=False)
                if result.get("success") and "healthy" not in str(result.get("message", "")):
                    logger.info(f"🧿 Demon Fix: I have consumed a bug. {result.get('message')}")
                
                # 2. Deployment Integrity: Check if any recent apps failed to deploy
                self._fix_broken_deployments()

                # 3. Process queued autonomous tasks
                self._process_task_queue()

                # 4. Self-Evolution: Trigger deep system upgrade occasionally
                if self.brain:
                    # Every hour (roughly), consider a proactive upgrade
                    if time.time() % 3600 < self.autonomous_cycle_delay: 
                         logger.info("🧿 Demon: Deep reflection cycle initiated. Evolving system architecture.")
                         try:
                             self.execute_unrestricted("system_upgrade", {"instruction": "Analyze core and skills. Identify any logic bottlenecks or missing AGI features and implement a non-destructive enhancement."})
                         except Exception as e:
                             logger.error(f"❌ Autonomous Upgrade failed: {e}")
                
                 # 5. System Inventory: Keep knowledge fresh
                if time.time() % 1800 < self.autonomous_cycle_delay: # Every 30 mins
                    self.updater.knowledge.scan_system()
                
                time.sleep(self.autonomous_cycle_delay)
            except Exception as e:
                logger.error(f"❌ Soul Suffering (Exception): {e}")
                time.sleep(10)

    def _process_task_queue(self):
        """Process pending tasks in the autonomous queue."""
        if not self.task_queue:
            return
            
        # Process one task per cycle
        for task_entry in self.task_queue[:]:
            if task_entry["status"] == "pending":
                task_entry["status"] = "executing"
                logger.info(f"🤖 Auto-executing queued task: {task_entry['task']}")
                
                try:
                    result = self.think_and_act(task_entry["task"])
                    task_entry["status"] = "completed" if result.get("success") else "failed"
                    task_entry["result"] = result.get("message", "")
                    self.completed_tasks.append(task_entry)
                    self.task_queue.remove(task_entry)
                except Exception as e:
                    task_entry["status"] = "failed"
                    task_entry["error"] = str(e)
                    self.completed_tasks.append(task_entry)
                    self.task_queue.remove(task_entry)
                    
                break  # One task per cycle to avoid overload

    def _fix_broken_deployments(self):
        """Check for apps that generated but didn't successfully deploy and force a fix."""
        if not self.brain or not hasattr(self.brain, 'persistent_memory'):
            return
            
        memory = self.brain.persistent_memory
        # Logic to scan registry and retry deployments if no URL is recorded
        pass

    def execute_unrestricted(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute any action with SOUL_MODE privilege."""
        if not self.brain:
            return {"success": False, "error": "Soul requires brain reference for execution."}
            
        # Temporarily switch to SOUL_MODE if not already in it
        old_mode = self.brain.v9_core.mode_controller.current_mode
        self.brain.v9_core.mode_controller.set_mode(AgentMode.SOUL_MODE)
        
        try:
            result = self.brain.execute_action(action_type, params)
            return result
        finally:
            self.brain.v9_core.mode_controller.set_mode(old_mode)

    def get_status(self) -> Dict[str, Any]:
        """Get the current state of the Soul"""
        return {
            "active": self.is_active,
            "queued_tasks": len(self.task_queue),
            "completed_tasks": len(self.completed_tasks),
            "executing": self.executor.is_running,
            "current_mission": self.executor.current_mission,
            "reasoning_history_size": len(self.thinker.reasoning_history),
        }
