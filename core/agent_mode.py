"""
JARVIS Agent Mode — Production-Level Autonomous Computer Control
================================================================
OBSERVE → THINK → ACT → VERIFY → HEAL → REPEAT

Rules:
  - Max 15 steps per goal (hard cap)
  - 3 consecutive failures = abort with diagnosis
  - Shell timeout = 120s for installs, 30s for others
  - No hallucination — strict JSON, 1-sentence reasoning
  - Self-healing on every failure via immune system
"""

import os
import re
import json
import time
import subprocess
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime

logger = logging.getLogger("JARVIS.AgentMode")

WORKSPACE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  APPLESCRIPT BRIDGE — JARVIS's hands on the Mac
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class AppleScriptBridge:
    """Direct macOS control via AppleScript."""

    @staticmethod
    def run(script: str, timeout: int = 15) -> Dict[str, Any]:
        try:
            result = subprocess.run(
                ["osascript", "-e", script],
                capture_output=True, text=True, timeout=timeout
            )
            return {
                "success": result.returncode == 0,
                "output": result.stdout.strip(),
                "error": result.stderr.strip() if result.returncode != 0 else "",
            }
        except subprocess.TimeoutExpired:
            return {"success": False, "error": "AppleScript timed out"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    @staticmethod
    def get_frontmost_app() -> str:
        r = AppleScriptBridge.run(
            'tell application "System Events" to get name of first application process whose frontmost is true'
        )
        return r.get("output", "Unknown")

    @staticmethod
    def get_frontmost_window_title() -> str:
        r = AppleScriptBridge.run(
            'tell application "System Events" to get title of front window of (first application process whose frontmost is true)'
        )
        return r.get("output", "")

    @staticmethod
    def click_at(x: int, y: int):
        """Perform a highly accurate click on macOS."""
        try:
            # First attempt: PyAutoGUI (fast, but requires permissions)
            try:
                import pyautogui
                pyautogui.FAILSAFE = False
                pyautogui.moveTo(x, y, duration=0.1)
                pyautogui.click()
                return {"success": True, "output": f"Clicked at {x},{y} via PyAutoGUI"}
            except Exception:
                # Second attempt: cliclick (more robust for system events)
                import subprocess
                res = subprocess.run(f"cliclick c:{x},{y}", shell=True, capture_output=True, text=True)
                if res.returncode == 0:
                    return {"success": True, "output": f"Clicked at {x},{y} via cliclick"}
                
                # Third attempt: Pure AppleScript (fails on many UI elements but works for some)
                script = f'tell application "System Events" to click at {{{x}, {y}}}'
                return AppleScriptBridge.run(script)
        except Exception as e:
            return {"success": False, "error": str(e)}

    @staticmethod
    def type_text(text: str):
        escaped = text.replace('"', '\\"')
        return AppleScriptBridge.run(
            f'tell application "System Events" to keystroke "{escaped}"'
        )

    @staticmethod
    def key_press(key: str, modifiers: List[str] = None):
        mod_str = ""
        if modifiers:
            mod_str = " using {" + ", ".join(f"{m} down" for m in modifiers) + "}"
        key_codes = {
            "return": 36, "enter": 76, "tab": 48, "escape": 53,
            "space": 49, "delete": 51, "up": 126, "down": 125,
            "left": 123, "right": 124,
        }
        k = key.lower()
        if k in key_codes:
            return AppleScriptBridge.run(
                f'tell application "System Events" to key code {key_codes[k]}{mod_str}'
            )
        return AppleScriptBridge.run(
            f'tell application "System Events" to keystroke "{k}"{mod_str}'
        )

    @staticmethod
    def open_app(app_name: str):
        return AppleScriptBridge.run(f'tell application "{app_name}" to activate')

    @staticmethod
    def quit_app(app_name: str):
        return AppleScriptBridge.run(f'tell application "{app_name}" to quit')

    @staticmethod
    def run_shell(command: str, timeout: int = 60) -> Dict[str, Any]:
        """Run a shell command. 60s default, pip/install gets 120s."""
        if any(w in command.lower() for w in ['pip install', 'npm install', 'brew install', 'apt install']):
            timeout = 180  # 3 minutes for package installs
        try:
            result = subprocess.run(
                command, shell=True, capture_output=True, text=True, timeout=timeout
            )
            output = result.stdout.strip()
            error = result.stderr.strip() if result.returncode != 0 else ""
            # Truncate huge outputs
            if len(output) > 2000:
                output = output[:1000] + "\n...(truncated)...\n" + output[-500:]
            return {"success": result.returncode == 0, "output": output, "error": error}
        except subprocess.TimeoutExpired:
            return {"success": False, "error": f"Command timed out after {timeout}s"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    @staticmethod
    def get_running_apps() -> List[str]:
        r = AppleScriptBridge.run(
            'tell application "System Events" to get name of every application process whose visible is true'
        )
        if r.get("success") and r.get("output"):
            return [a.strip() for a in r["output"].split(",")]
        return []

    @staticmethod
    def get_clipboard() -> str:
        r = AppleScriptBridge.run('the clipboard')
        return r.get("output", "")

    @staticmethod
    def set_clipboard(text: str):
        escaped = text.replace('"', '\\"')
        return AppleScriptBridge.run(f'set the clipboard to "{escaped}"')

    @staticmethod
    def browser_search(query: str):
        import urllib.parse
        encoded = urllib.parse.quote(query)
        if "youtube" in query.lower():
            url = f"https://www.youtube.com/results?search_query={encoded}"
        else:
            url = f"https://www.google.com/search?q={encoded}"
        return AppleScriptBridge.run_shell(f'open "{url}"')


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  SCREEN AWARENESS — JARVIS's eyes
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class ScreenAwareness:
    """Gives JARVIS the ability to SEE the screen."""

    def __init__(self):
        self.screenshot_dir = os.path.join(WORKSPACE, "data", "screenshots")
        os.makedirs(self.screenshot_dir, exist_ok=True)
        self.last_screenshot = ""
        self.last_capture_time = 0
        self.has_permission = None  # None = untested

    def capture(self) -> str:
        ts = int(time.time())
        if ts - self.last_capture_time < 5 and self.last_screenshot and os.path.exists(self.last_screenshot):
            return self.last_screenshot

        self.last_capture_time = ts
        path = os.path.join(self.screenshot_dir, f"screen_{ts}.png")
        try:
            result = subprocess.run(
                ["screencapture", "-x", path],
                capture_output=True, text=True, timeout=5
            )
            if result.returncode != 0:
                self.has_permission = False
                return "PERMISSION_DENIED"
            self.has_permission = True
            self.last_screenshot = path
            self._cleanup()
            return path
        except Exception as e:
            logger.error(f"Screen capture failed: {e}")
            return "ERROR"

    def get_screen_context(self) -> Dict[str, Any]:
        app = AppleScriptBridge.get_frontmost_app()
        title = AppleScriptBridge.get_frontmost_window_title()
        screenshot = self.capture()
        return {
            "app": app,
            "window_title": title,
            "screenshot_path": screenshot,
            "has_vision": self.has_permission is True,
        }

    def _cleanup(self, keep: int = 10):
        try:
            files = sorted(
                [f for f in os.listdir(self.screenshot_dir) if f.endswith('.png')],
                key=lambda x: os.path.getmtime(os.path.join(self.screenshot_dir, x))
            )
            for f in files[:-keep]:
                os.remove(os.path.join(self.screenshot_dir, f))
        except Exception:
            pass


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  AGENT MODE — The OBSERVE→THINK→ACT→VERIFY→HEAL loop
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class AgentMode:
    """Production-level agentic AI — JARVIS controls the computer autonomously."""

    MAX_STEPS = 6             # Hard cap — enforced by AGI_CONTROL_CORE_v1
    MAX_CONSECUTIVE_FAIL = 2  # Abort after 2 consecutive failures

    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self.applescript = AppleScriptBridge()
        self.screen = ScreenAwareness()
        self.is_active = False
        self.current_goal = ""
        self.step_history: List[Dict] = []
        self._consecutive_failures = 0

    def activate(self) -> Dict[str, Any]:
        self.is_active = True
        ctx = self.screen.get_screen_context()
        
        mode_prefix = "🔥 DEMON MODE" if self.brain and self.brain.v9_core.mode_controller.current_mode == "SOUL_MODE" else "🤖 Agent Mode"

        if ctx.get("screenshot_path") == "PERMISSION_DENIED":
            AppleScriptBridge.run_shell(
                "open 'x-apple.systempreferences:com.apple.preference.security?Privacy_ScreenCapture'"
            )
            return {
                "success": True,
                "message": f"{mode_prefix} active (Blind Mode).\n"
                           "I opened Privacy Settings — please enable Screen Recording for your terminal/IDE.\n"
                           "Note: I can still 'see' the web via DOM-Vision, but full screen control is restricted.",
            }

        return {
            "success": True,
            "message": f"{mode_prefix} active. Seeing: **{ctx['app']}** — {ctx['window_title']}\n"
                       f"I am in full control, Boss. Give me any task.",
        }

    def deactivate(self) -> Dict[str, Any]:
        self.is_active = False
        self.current_goal = ""
        self.step_history = []
        self._consecutive_failures = 0
        return {"success": True, "message": "Agent Mode off."}

    def execute_goal(self, goal: str) -> Dict[str, Any]:
        """Execute a goal with OBSERVE→THINK→ACT→VERIFY→HEAL loop."""
        if not self.brain:
            return {"success": False, "message": "No brain connected."}

        self.current_goal = goal
        self.step_history = []
        self._consecutive_failures = 0
        logger.info(f"🎯 Agent goal: {goal}")

        for step_num in range(1, self.MAX_STEPS + 1):
            if not self.is_active:
                break

            # ── CIRCUIT BREAKER ──
            if self._consecutive_failures >= self.MAX_CONSECUTIVE_FAIL:
                logger.error(f"Circuit breaker: {self.MAX_CONSECUTIVE_FAIL} consecutive failures. Aborting.")
                return {
                    "success": False,
                    "message": f"Stopped after {self._consecutive_failures} consecutive failures. "
                               f"Last error: {self._get_last_error()}",
                    "steps": self.step_history,
                }

            # ── 1. OBSERVE ──
            screen_ctx = self.screen.get_screen_context()
            running_apps = self.applescript.get_running_apps()

            # ── 2. THINK ──
            plan = self._think_next_step(goal, screen_ctx, running_apps, step_num)

            if not plan:
                self._consecutive_failures += 1
                self.step_history.append({
                    "step": step_num, "action": "THINK_FAILED",
                    "reasoning": "LLM returned no actionable plan",
                    "result": {"success": False, "error": "Could not plan next step"}
                })
                continue

            if plan.get("done"):
                summary = plan.get("summary", "Goal completed.")
                self.step_history.append({
                    "step": step_num, "action": "COMPLETE",
                    "reasoning": summary,
                    "result": {"success": True, "output": summary}
                })
                return {
                    "success": True,
                    "message": summary,
                    "steps": self.step_history,
                }

            action = plan.get("action", "")
            params = plan.get("params", {})
            reasoning = plan.get("reasoning", "")

            if not action:
                self._consecutive_failures += 1
                continue

            # ── LOOP DETECTION ──
            if self._is_stuck(action, params):
                return {
                    "success": False,
                    "message": f"Stuck in loop on '{action}'. Aborting.",
                    "steps": self.step_history,
                }

            # ── 3. ACT ──
            logger.info(f"Step {step_num}: {action} — {reasoning}")
            act_result = self._execute_action(action, params)

            self.step_history.append({
                "step": step_num,
                "action": action,
                "params": params,
                "reasoning": reasoning,
                "result": act_result,
            })

            # ── 4. VERIFY + HEAL ──
            if act_result.get("success"):
                self._consecutive_failures = 0
            else:
                self._consecutive_failures += 1
                # Try self-healing via immune system
                self._try_heal(action, params, act_result)

            time.sleep(0.5)

        # Reached max steps
        successes = sum(1 for s in self.step_history
                       if isinstance(s.get("result"), dict) and s["result"].get("success"))
        return {
            "success": successes > 0,
            "message": f"Ran {len(self.step_history)} steps ({successes} succeeded) for: {goal}",
            "steps": self.step_history,
        }

    def _think_next_step(self, goal: str, screen_ctx: Dict, running_apps: List[str], step_num: int) -> Optional[Dict]:
        """Ask LLM what to do next. Returns parsed JSON or None."""
        if not self.brain or not hasattr(self.brain, '_query_llm'):
            return None

        # Build concise history
        history_lines = []
        for h in self.step_history[-5:]:
            res = h.get("result", {}) if isinstance(h.get("result"), dict) else {}
            ok = "✅" if res.get("success") else "❌"
            out = res.get("output", "")[:100] or res.get("error", "")[:100]
            history_lines.append(f"  {ok} Step {h.get('step','?')}: {h.get('action','?')} → {out}")

        history_str = "\n".join(history_lines) if history_lines else "  (none yet)"

        actions_str = """
- CLICK: {"action": "click", "x": 100, "y": 200, "reasoning": "clicking the button"}
- TYPE: {"action": "type_text", "text": "value", "reasoning": "typing text"}
- SHELL: {"action": "shell", "command": "ls", "reasoning": "running command"}
- BROWSER_URL: {"action": "browser_url", "url": "https://...", "reasoning": "going to url"}
- BROWSER_SEARCH: {"action": "browser_search", "query": "...", "reasoning": "searching"}
- OPEN_APP: {"action": "open_app", "app": "Safari", "reasoning": "opening safari"}
- SOCIAL_POST_FACEBOOK: {"action": "social_post_facebook", "content": "text", "reasoning": "posting to fb"}
- SOCIAL_POST_TWITTER: {"action": "social_post_twitter", "content": "text", "reasoning": "posting to twitter"}
- DONE: {"done": true, "summary": "mission complete"}
"""

        prompt = f"""You are JARVIS executing a task on macOS. Step {step_num}/{self.MAX_STEPS}.

TASK: {goal}

CURRENT STATE:
- Front app: {screen_ctx.get('app','Unknown')}
- Window: {screen_ctx.get('window_title','')}
- Running: {', '.join(running_apps[:6])}

PREVIOUS STEPS:
{history_str}

AVAILABLE ACTIONS (pick exactly ONE):
{actions_str}

CRITICAL RULES:
1. Do EXACTLY what the task says. Nothing more, nothing less.
2. SPECIALIZED TOOLS: Always use specialized social tools (social_post_*) instead of generic browser actions or manual clicks if the goal is to post on social media.
3. FORBIDDEN ATOMS: For social media, NEVER use 'browser_url' or 'type_text'. You MUST use the all-in-one 'social_post_*' actions. They handle navigation, content generation, and vision-guided posting for you.
4. CONTENT GENERATION: If the task provides a TOPIC (e.g., "AI revolutions"), use the social_post tool's internal intelligence. Do not try to type it manually.
5. Most tasks need 1-3 steps. Complete quickly and set "done":true.
6. Do NOT invent, guess, or hallucinate. If unsure, set "done":true and explain.
7. IF THE GOAL IS TO UPGRADE JARVIS, EVOLVE, or ADD FEATURES TO ME: Use 'system_upgrade'. 
   Examples: 'be more autonomous', 'update yourself', 'fix your brain'.
   DO NOT use 'shell' with 'softwareupdate' for JARVIS-related updates.
8. If all steps failed, set "done":true and report the error.

RESPOND WITH PURE JSON ONLY:
{{"done": false, "reasoning": "one sentence", "action": "action_name", "params": {{}}, "summary": "one sentence"}}"""

        # ── INTENT GUARD ──
        if any(kw in goal.lower() for kw in ["autonomous", "update your system", "evolve", "self-improve", "openclaw", "moltbot"]):
             prompt += "\n\n🚨 MISSION-SPECIFIC INSTRUCTION: This task involves JARVIS EVOLUTION. You MUST prioritize using 'system_upgrade' over 'shell' for this mission."
        
        try:
            response = self.brain._query_llm(prompt, override_prompt=True)
            if not response:
                return None

            # Extract JSON
            json_match = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', response, re.DOTALL)
            if json_match:
                raw = json_match.group()
                try:
                    return json.loads(raw)
                except json.JSONDecodeError:
                    # Try fixing common LLM JSON issues
                    fixed = raw.replace("'", '"').replace("True", "true").replace("False", "false").replace("None", "null")
                    return json.loads(fixed)
        except Exception as e:
            logger.error(f"Think error: {e}")

        return None

    def _execute_action(self, action: str, params: Dict) -> Dict[str, Any]:
        """Execute a single action."""
        if action:
            action = action.lower()
        if not isinstance(params, dict):
            params = {}
        try:
            if action == "open_app":
                return self.applescript.open_app(params.get("app", ""))
            elif action == "quit_app":
                return self.applescript.quit_app(params.get("app", ""))
            elif action == "type_text":
                return self.applescript.type_text(params.get("text", ""))
            elif action == "key_press":
                return self.applescript.key_press(
                    params.get("key", ""), params.get("modifiers", [])
                )
            elif action == "shell":
                return self.applescript.run_shell(params.get("command", ""))
            elif action == "click":
                return self.applescript.click_at(
                    int(params.get("x", 0)), int(params.get("y", 0))
                )
            elif action == "browser_url":
                return self.applescript.run_shell(f'open "{params.get("url", "")}"')
            elif action == "browser_search":
                return self.applescript.browser_search(params.get("query", ""))
            elif action.startswith("social_post_"):
                if self.brain:
                    return self.brain.execute_action(action, params)
                return {"success": False, "error": "Brain required for social actions"}
            elif action == "applescript":
                return self.applescript.run(params.get("script", ""))
            else:
                # Route through brain's action system
                if self.brain:
                    return self.brain.execute_action(action, params)
                return {"success": False, "error": f"Unknown action: {action}"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _is_stuck(self, action: str, params: Dict) -> bool:
        """Detect if the agent is repeating the same failed action."""
        if len(self.step_history) < 2:
            return False
        last_2 = self.step_history[-2:]
        same_action = all(h.get("action") == action for h in last_2)
        same_params = all(str(h.get("params", {})) == str(params) for h in last_2)
        both_failed = all(
            isinstance(h.get("result"), dict) and not h["result"].get("success")
            for h in last_2
        )
        return same_action and same_params and both_failed

    def _try_heal(self, action: str, params: Dict, result: Dict):
        """Try to self-heal after a failure using the immune system."""
        try:
            if self.brain and hasattr(self.brain, 'self_heal') and hasattr(self.brain.self_heal, 'immune'):
                immune = self.brain.self_heal.immune
                error_msg = result.get("error", "Unknown error")
                
                # 🧠 Neural outage detected. 
                # If thinking failed, the immune system will also fail because it needs an LLM.
                if "THINK_FAILED" in str(action):
                    logger.warning("Neural outage detected. Skipping self-heal recursion.")
                    return
                
                immune.heal_error(
                    error=RuntimeError(f"Agent action '{action}' failed: {error_msg}"),
                    context=f"Agent Mode step failed: {action}({params})"
                )
        except Exception:
            pass

    def _get_last_error(self) -> str:
        for h in reversed(self.step_history):
            res = h.get("result", {})
            if isinstance(res, dict) and res.get("error"):
                return res["error"][:200]
        return "Unknown"

    def get_status(self) -> Dict[str, Any]:
        return {
            "active": self.is_active,
            "current_goal": self.current_goal,
            "steps_completed": len(self.step_history),
            "consecutive_failures": self._consecutive_failures,
        }
