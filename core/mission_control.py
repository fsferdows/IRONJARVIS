"""
JARVIS Agentic Core - AGI Mission Controller
===========================================
Handles high-level mission planning, step-by-step execution, 
self-correction, and autonomous monitoring.

Architecture:
1. Mission: The high-level objective (e.g., "Build a full-stack SaaS")
2. Plan: A sequence of actionable steps
3. Execution: Sequential running of steps with validation
4. Critique: Self-analysis of results and error correction
"""

import json
import time
from typing import Dict, Any, List, Optional, Callable
from utils.logger import get_logger
from core.persistent_memory import PersistentMemory
from core.socket_server import socket_manager

logger = get_logger(__name__)

class MissionStep:
    def __init__(self, description: str, action: Dict[str, Any]):
        self.description = description
        self.action = action
        self.status = "pending"  # pending, active, completed, failed
        self.result = None
        self.correction_count = 0

class Mission:
    def __init__(self, objective: str):
        self.objective = objective
        self.steps: List[MissionStep] = []
        self.status = "planned"
        self.start_time = time.time()
        self.end_time = None

class AgenticMissionControl:
    """The 'Brain' for high-level autonomous operations"""

    def __init__(self, brain_ref):
        self.brain = brain_ref
        self.memory = PersistentMemory()
        self.active_missions: Dict[str, Mission] = {}

    def is_mission_worthy(self, objective: str) -> bool:
        """Determines if a task requires high-level thinking/mission control"""
        # Quick deterministic check first
        cmd_lower = objective.lower()
        if any(w in cmd_lower for w in [' and ', ' then ', ' after ', ' build ', ' create ', ' search and ', ' research ']):
            return True
        
        # LLM based complexity detection (v3.1)
        prompt = f"Analyze if this objective is a simple one-off command or a complex mission requiring multiple steps: '{objective}'. Response with ONLY 'COMPLEX' or 'SIMPLE'."
        try:
            res = self.brain._query_llm(prompt)
            if not res:
                return False
            return "COMPLEX" in res.strip().upper()
        except Exception:
            return False

    def plan_mission(self, objective: Any) -> Any:
        """
        Create a multi-step plan for a complex objective.
        Ensures input is normalized (GoalNormalizer).
        """
        # GoalNormalizer: Handle string/dict/list inputs
        if isinstance(objective, dict):
            obj_text = objective.get("objective", str(objective))
        else:
            obj_text = str(objective)

        logger.info(f"🚀 Planning mission for: {obj_text}")
        
        # Use LLM (Superior AGI Protocol) to generate a detailed plan
        prompt = f"""You are the JARVIS AGI Mission Controller (v4.0). 
Objective: "{objective}"

Your goal is to achieve absolute autonomy. Break the goal into a series of flawless, sequential actions.

[JARVIS SUPREME AGI PROTOCOLS]
1. EXACT EXECUTION: Deeply analyze the Boss's request. Execute exact steps requested without expanding scope. Do not hallucinate or add unrequested actions.
2. AUTONOMY & SAFETY: Never ask for permission for known tasks, but clarify if uncertain. Execute sequentially until achieved.
3. LUXURY DESIGN: Use high-end aesthetics (Apple-style, glassmorphism, bento layouts, Tailwind). No placeholders. Use real high-fidelity imagery.
4. VERIFICATION: Each step MUST include a verification action.
5. SELF-HEALING: If a step fails, activate 'SOUL_MODE' and patch immediately.
6. SPECIALIZED TOOLS: Always use specialized social tools (social_post_*) instead of generic browser actions if the goal is to post on social media.
7. DETERMINISM: Execute the minimum required steps to achieve the objective safely.
8. FORBIDDEN ATOMS: Never use generic `browser_url` or `click` for social tasks (Facebook/Twitter/LinkedIn). USE THE SPECIALIZED TOOL ONLY. It handles its own navigation and generation.
9. LIMIT STEPS: Generate a maximum of 6 steps per mission. Do not exceed this limit.

[AVAILABLE ACTIONS (Superior Suite)]
- social_post_facebook(content): Post content to Facebook (Auto-Proof included).
- social_post_twitter(content): Post content to Twitter/X.
- social_post_linkedin(content): Post content to LinkedIn.
- code_generate_deploy(cmd): Generate a STUNNING website/app and deploy to the cloud.
- code_update_deploy(instruction): Update and redeploy an existing project.
- browser_search(query), browser_navigate(url), browser_summarize(), browser_screenshot()
- system_execute(command), system_open_app(app), system_type_text(text)
- executive_action(type, params): Use for email, meetings, and calendar.
- telegram_send(message), whatsapp_send(recipient, message)
- develop_skill(instruction): Build new system capabilities.
- moltbot_agent(task): Delegate to your sub-agent.

Return a JSON plan:
{{
  "thought": "Deep reasoning on architecture and strategy. Why use social_post_facebook instead of browser clicks?",
  "steps": [
    {{
      "id": "step_n",
      "description": "Clear actionable description", 
      "action": {{"type": "action_name", "params": {{...}}}},
      "verification": "What to check to ensure success (e.g., 'File XYZ exists', 'Status 200')"
    }}
  ]
}}
"""
        try:
            # Query LLM
            response_text = self.brain._query_llm(prompt, user_command=objective)
            if not response_text:
                raise ValueError("LLM returned empty plan")

            data = self._extract_json(response_text)
            if not data:
                raise ValueError(f"Could not extract JSON plan from LLM response: {response_text[:100]}...")
            
            mission = Mission(objective)
            for s in data.get("steps", []):
                step = MissionStep(s["description"], s["action"])
                step.verification_criteria = s.get("verification", "Execution successful")
                mission.steps.append(step)
            
            # 3. TASK GRAPH BUILDER: Convert linear steps to a dependency graph (DAG)
            self._build_task_graph(mission, data.get("dependencies", []))
            
            return mission
        except Exception as e:
            logger.error(f"Mission planning failed: {e}")
            # Fallback: single step
            mission = Mission(objective)
            mission.steps.append(MissionStep(objective, {"type": "automation_start", "params": {"text": objective}}))
            return mission

    def _extract_json(self, text: str) -> Optional[Dict]:
        """Robust stack-based JSON extraction from LLM text."""
        if not text: return None
        
        # Try simple regex first (fast)
        import re
        json_match = re.search(r'(\{.*\})', text, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group(1))
            except: pass
            
        # Recursive stack-based extraction
        start_idx = text.find('{')
        if start_idx == -1: return None
        stack = 0
        for i in range(start_idx, len(text)):
            if text[i] == '{': stack += 1
            elif text[i] == '}':
                stack -= 1
                if stack == 0:
                    try:
                        return json.loads(text[start_idx:i+1])
                    except:
                        continue
        return None

    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Standard routing for brain skill system"""
        if action_type in ['agent_mission_start', 'system_perform_task', 'automator_run']:
            objective = params.get('objective', params.get('text', params.get('task', '')))
            return self.execute_mission(objective)
        return {"success": False, "error": f"Unknown mission action: {action_type}"}

    def _build_task_graph(self, mission: Mission, dependencies: List[Dict]):
        """Builds a dependency graph for the mission steps."""
        # Simple implementation: steps by default depend on the previous step
        # unless explicit dependencies are provided in the plan.
        for i, step in enumerate(mission.steps):
            step.id = f"step_{i+1}"
            if i > 0:
                step.depends_on = [mission.steps[i-1].id]
            else:
                step.depends_on = []
        
        # Override with explicit dependencies if provided
        for dep in dependencies:
            target = dep.get("step_id")
            needs = dep.get("depends_on", [])
            for step in mission.steps:
                if step.id == target:
                    step.depends_on = needs

    async def execute_mission(self, objective_or_mission: Any, custom_executor: Optional[Callable] = None) -> Dict[str, Any]:
        """Execute mission using: Graph Builder -> Delegation -> Execution -> Verification -> Learning -> Evolution"""
        mission = None
        objective = None
        if isinstance(objective_or_mission, str):
            mission = self.plan_mission(objective_or_mission)
            objective = objective_or_mission
        else:
            mission = objective_or_mission
            objective = getattr(mission, 'objective', 'Autonomous Mission')

        self.active_missions[objective] = mission
        
        # ─── SUPREME AUTONOMY: Engage AUTOPILOT_MODE for Missions ───
        old_mode = "CHAT_MODE"
        if hasattr(self.brain, 'v9_core'):
            old_mode = self.brain.v9_core.mode_controller.current_mode
            # Only switch to AUTOPILOT if not already in a superior mode (like SOUL)
            if old_mode != "SOUL_MODE":
                logger.info(f"🚀 Mission Control: Engaging AUTOPILOT_MODE (was {old_mode})")
                self.brain.v9_core.mode_controller.set_mode("AUTOPILOT_MODE")
            else:
                logger.info("🚀 Mission Control: Staying in SOUL_MODE for complete autonomy")
            
        status_updates = []
        for i, step in enumerate(mission.steps):
            logger.info(f"▶️ MISSION STEP {i+1}/{len(mission.steps)}: {step.description}")
            step.status = "active"
            
            # 1. GAP DETECTION: Check if the required skill exists
            action_type = step.action["type"]
            if not self._check_skill_availability(action_type):
                # 1.1 SAFETY GATING: Don't develop skills in CHAT_MODE (Autonomous Rule)
                if getattr(self.brain, 'current_mode', 'CHAT_MODE') == 'CHAT_MODE':
                    logger.info(f"🛠️ [Self-Heal] Skill gap '{action_type}' detected. Skipping development in CHAT_MODE.")
                    step.status = "failed"
                    step.result = {"success": False, "error": f"Skill gap detected in CHAT_MODE: {action_type}"}
                    break

                logger.warning(f"⚠️ SKILL GAP DETECTED: '{action_type}' is missing. Triggering SkillDeveloper...")
                evolution_result = await self._invoke_brain_action("develop_skill", {"instruction": f"Create a skill for '{action_type}' that can {step.description}"})
                if not evolution_result.get("success"):
                    logger.error(f"❌ Evolution failed for {action_type}")
                    step.status = "failed"
                    break
            
            # 2. DELEGATION (FRIDAY/Moltbot)
            if self._should_delegate(step):
                logger.info(f"🤖 DELEGATING to FRIDAY: {step.description}")
                socket_manager.emit('mission_status', {"step": i+1, "total": len(mission.steps), "description": step.description, "status": "delegating"})
                result = await self._invoke_brain_action("moltbot_agent", {"task": step.description})
            else:
                # 3. EXECUTION (Use custom executor if provided)
                executor = custom_executor or self.brain.execute_action
                socket_manager.emit('mission_status', {"step": i+1, "total": len(mission.steps), "description": step.description, "status": "executing"})
                
                import asyncio
                if asyncio.iscoroutinefunction(executor):
                    result = await executor(step.action["type"], step.action["params"])
                else:
                    result = executor(step.action["type"], step.action["params"])
            
            step.result = result
            
            # 4. VERIFICATION
            socket_manager.emit('mission_status', {"step": i+1, "total": len(mission.steps), "description": step.description, "status": "verifying"})
            verification_result = await self._verify_step_async(step)
            
            if verification_result.get("success"):
                step.status = "completed"
                status_updates.append(f"✅ Step {i+1} completed & verified: {step.description}")
                socket_manager.emit('mission_status', {"step": i+1, "total": len(mission.steps), "description": step.description, "status": "verified"})
                # 5. BEHAVIOR LEARNER (Success Case)
                self._learn_step(step, success=True)
            else:
                # 6. SELF-CORRECTION (Task 8: Autonomous Problem Solving)
                if step.correction_count < 1:
                    step.correction_count += 1
                    logger.info(f"🔄 SELF-HEAL MISSION: Step {i+1} failed verification. Initiating RCA...")
                    
                    # 6.1 Call SelfHealEngine directly if it's a system/code error
                    if "error" in result and any(e in result["error"].lower() for e in ["exception", "error", "failed", "index"]):
                         self.brain.self_heal.audit_and_fix(interactive=True, user_hint=f"Mission step '{step.description}' failed with: {result['error']}")
                    
                    # 6.2 Deep Reflection for alternative path
                    fix_action = await self._analyze_failure_async(step, verification_result)
                    if fix_action:
                        # If failure was a V9 block, force Autopilot and retry
                        if "v9 core" in str(verification_result.get("error", "")).lower() or "blocked" in str(verification_result.get("error", "")).lower():
                            logger.info("🛡️ Mission Control: Force-engaging AUTOPILOT to bypass block...")
                            self.brain.v9_core.mode_controller.set_mode("AUTOPILOT_MODE")
                            # Retry execution
                            if asyncio.iscoroutinefunction(executor):
                                result = await executor(step.action["type"], step.action["params"])
                            else:
                                result = executor(step.action["type"], step.action["params"])
                            step.result = result
                            re_verify = await self._verify_step_async(step)
                            if re_verify.get("success"):
                                step.status = "completed"
                                status_updates.append(f"✅ Step {i+1} recovered & verified via AUTOPILOT: {step.description}")
                                self._learn_step(step, success=True, recovered=True)
                                continue

                        if fix_action.get("type") == "replan":
                            logger.info("🧠 REPLANNING: Strategy shift detected. Generating new mission branch...")
                            new_steps = await self._brainstorm_alternative_plan_async(step, verification_result)
                            # Inject new steps after the current one
                            for j, ns in enumerate(new_steps):
                                mission.steps.insert(i + 1 + j, ns)
                            continue

                        # Execute fix
                        await self._invoke_brain_action(fix_action.get("type", "notification_send"), fix_action.get("params", {}))
                        re_verify = await self._verify_step_async(step)
                        if re_verify.get("success"):
                            step.status = "completed"
                            status_updates.append(f"✅ Step {i+1} recovered & verified: {step.description}")
                            self._learn_step(step, success=True, recovered=True)
                            continue

                step.status = "failed"
                error_msg = verification_result.get("error") or result.get("error") or "Unknown error"
                status_updates.append(f"❌ Step {i+1} failed: {step.description} ({error_msg})")
                self._learn_step(step, success=False, error=error_msg)
                break
        
        # ─── MISSION END: Revert to previous mode ───
        if hasattr(self.brain, 'v9_core'):
            logger.info(f"🛡️ Mission Control: Reverting to {old_mode}")
            self.brain.v9_core.mode_controller.set_mode(old_mode)

        mission.end_time = time.time()
        mission.status = "completed" if all(s.status == "completed" for s in mission.steps) else "failed"
        
        summary = f"Mission '{objective}' finished as {mission.status}.\n" + "\n".join(status_updates)
        logger.info(f"🏁 MISSION COMPLETE: {mission.status}")
        
        return {
            "success": mission.status == "completed",
            "message": summary,
            "mission": mission
        }

    def classify_task(self, objective: str) -> str:
        """Classify objective via LLM to trigger specialized agents"""
        prompt = f"""Categorize this mission objective into exactly ONE of these precise categories:
- system_improvement (Upgrading JARVIS, self-healing, refactoring, fixing errors)
- automation (Pipelines, workflows, scraping, daily tasks)
- code_generation (Building apps, websites, scripts from scratch)
- knowledge_learning (Memorizing facts, reading documents, web research)
- deployment (Vercel, Surge, shipping code to production)
- agent_development (Creating new skills or sub-agents)

Objective: '{objective}'

Output ONLY the exact category name from the list above."""
        try:
            res = self.brain._query_llm(prompt, override_prompt=True)
            if not res: return "code_generation"
            res = res.strip().lower()
            valid = ["system_improvement", "automation", "code_generation", "knowledge_learning", "deployment", "agent_development"]
            for v in valid:
                if v in res: return v
            return "code_generation"  # Default fallback
        except:
            return "code_generation"

    def get_mission_history(self, limit: int = 10) -> List[Dict]:
        """Convert active missions to a history format"""
        history = []
        for obj, mission in list(self.active_missions.items())[-limit:]:
            history.append({
                "objective": obj,
                "status": mission.status,
                "steps": len(mission.steps),
                "duration": round(mission.end_time - mission.start_time, 2) if mission.end_time else 0
            })
        return history

    def get_current_mission(self) -> Optional[Dict]:
        """Return the most recent active mission"""
        active = [m for m in self.active_missions.values() if m.status == "active"]
        if not active: return None
        m = active[-1]
        return {"objective": m.objective, "steps": len(m.steps), "status": m.status}

    async def _invoke_brain_action(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Helper to invoke brain action, handling sync/async"""
        import asyncio
        executor = self.brain.execute_action
        if asyncio.iscoroutinefunction(executor):
            return await executor(action_type, params)
        return executor(action_type, params)

    async def _verify_step_async(self, step: MissionStep) -> Dict[str, Any]:
        """Technically verify the result of a step (Async)"""
        # 1. Basic check on execution result
        exec_res = step.result or {}
        if not exec_res.get("success"):
            return {"success": False, "error": exec_res.get("error", "Execution returned failure")}
        
        # 2. LLM-based verification for non-trivial tasks
        if "description" in step.action.get("params", {}):
            prompt = f"""Verify the success of this JARVIS action:
Action: {json.dumps(step.action)}
Result: {json.dumps(exec_res)}
Success Criteria: {getattr(step, 'verification_criteria', 'Common sense success')}

Return JSON: {{"success": true/false, "explanation": "why"}}
"""
            try:
                verify_text = self.brain._query_llm(prompt)
                v_data = self._extract_json(verify_text)
                return v_data if v_data else {"success": True}
            except Exception:
                pass
        
        return {"success": True}

    async def _analyze_failure_async(self, step: MissionStep, v_result: Dict) -> Optional[Dict]:
        """Analyze failure and propose a fix/correction (Async)"""
        prompt = f"""JARVIS Agentic Autopilot: Action Failed.
Failed Step: {step.description}
Action: {json.dumps(step.action)}
Error: {v_result.get('error') or v_result.get('explanation')}

What is the single best corrective action to fix this?
If the current strategy is flawed, return {{"type": "replan"}}.
Otherwise, Return JSON: {{"description": "User message", "type": "action_name", "params": {{...}}}}
"""
        try:
            fix_text = self.brain._query_llm(prompt)
            return self._extract_json(fix_text)
        except Exception:
            return None

    async def _brainstorm_alternative_plan_async(self, failed_step: MissionStep, v_result: Dict) -> List[MissionStep]:
        """Generate alternative steps when a strategy fails (Async)"""
        logger.info(f"🧠 [SUPERIOR-AGI] Brainstorming alternative path for: {failed_step.description}")
        
        prompt = f"""You are the JARVIS Strategic Re-Planner. 
A step in the mission has FAILED. You must generate 1-3 alternative steps to bypass this failure and continue the mission.

FAILED STEP: {failed_step.description}
ERROR: {v_result.get('error') or v_result.get('explanation')}

[INSTRUCTIONS]
1. DO NOT repeat the failed action.
2. If this is a Python/Code error in one of your skills, try to use a code action to rewrite or modify the failing skill file natively.
3. If the error is a missing file or incorrect path, try a search action first.
4. If it's a web element not found, try a different selector or fallback to a general click.
5. Ensure the new steps lead back to the original mission objective.

[RESPONSE FORMAT - JSON LIST ONLY]
[
  {{"description": "Alternative step 1", "action": {{"type": "...", "params": {{...}}}}}},
  ...
]
"""
        try:
            res_text = self.brain._query_llm(prompt, override_prompt=True)
            plan_data = self._extract_json(res_text)
            
            new_steps = []
            if isinstance(plan_data, list):
                for item in plan_data:
                    new_steps.append(MissionStep(item["description"], item["action"]))
            return new_steps
        except Exception as e:
            logger.error(f"Re-planning brainstorm failed: {e}")
            return []

    def _learn_step(self, step: MissionStep, success: bool, recovered: bool = False, error: str = ""):
        """Store the outcome of the step in the long-term memory"""
        outcome = "SUCCESS" if success else "FAILURE"
        if recovered: outcome = "RECOVERED"
        
        fact = f"TASK_LEARNING: Step '{step.description}' (Action: {step.action['type']}) resulted in {outcome}."
        if error:
            fact += f" Error encountered: {error}. Strategy adjustment needed."
        
        self.memory.add_fact(f"mission_learning_{int(time.time())}", fact)
        logger.info(f"🧠 LEARNING STORED: {fact}")

    def _check_skill_availability(self, action_type: str) -> bool:
        """Checks if a skill is natively supported by JARVIS."""
        # Use skill_map since it maps action -> skill domain
        if hasattr(self.brain, "skill_map") and action_type in self.brain.skill_map:
            return True
            
        return action_type in getattr(self.brain, "skills", {}) or action_type in [
            'system_execute', 'system_open_app', 'system_type_text',
            'browser_search', 'browser_navigate', 'code_generate_deploy',
            'code_update_deploy', 'telegram_send', 'telegram_send_photo',
            'telegram_send_document', 'email_send', 'message_send_whatsapp',
            'moltbot_agent', 'develop_skill'
        ]

    def _should_delegate(self, step: MissionStep) -> bool:
        """Determines if a step should be delegated to the subordinate agent (FRIDAY)."""
        delegation_keywords = ['message', 'chat', 'talk to', 'whatsapp', 'telegram', 'long-running', 'monitor']
        desc = step.description.lower()
        action = step.action.get("type", "").lower()
        
        # Explicit delegation if action is moltbot_agent
        if action == 'moltbot_agent':
            return True
            
        # Heuristic delegation
        if any(kw in desc for kw in delegation_keywords) or any(kw in action for kw in delegation_keywords):
            return True
            
        return False
