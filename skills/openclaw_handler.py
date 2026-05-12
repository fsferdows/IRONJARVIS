"""
OpenClaw Skill
Integrate OpenClaw (FRIDAY) with JARVIS

JARVIS is the Superior Super Agent — FRIDAY is the subordinate executor.
JARVIS thinks, plans, and delegates tasks to FRIDAY for execution.
FRIDAY reports back to JARVIS with results.
"""

import subprocess
import os
import sys
import time
import json
import socket
import threading
import hashlib
import requests
from typing import Dict, Any, Optional
from utils.logger import get_logger
from core.socket_server import socket_manager, register_moltbot_command_handler
from core.patch_applier import PatchApplier

logger = get_logger(__name__)


class OpenClawHandler:
    """Handle OpenClaw (FRIDAY) installation, execution, and task delegation.
    
    Architecture:
    ┌──────────────────────────────────────────────────┐
    │  JARVIS (Superior Super Agent / Commander)       │
    │  ├── Thinks & Plans (LLM-powered decision)       │
    │  ├── Delegates tasks to FRIDAY                    │
    │  ├── Monitors FRIDAY execution status             │
    │  └── Reports results to Boss (Fs Ferdows)         │
    │                                                    │
    │  FRIDAY (Subordinate Agent / Executor)             │
    │  ├── Receives tasks from JARVIS                    │
    │  ├── Executes autonomously                         │
    │  └── Returns results to JARVIS                     │
    └──────────────────────────────────────────────────┘
    """

    FRIDAY_PORT = 18789
    TASK_TIMEOUT = 120  # seconds for task execution
    FRIDAY_HEALTH_TIMEOUT = int(os.getenv("FRIDAY_HEALTH_TIMEOUT", "2"))
    FRIDAY_START_TIMEOUT = int(os.getenv("FRIDAY_START_TIMEOUT", "120"))
    FRIDAY_HEALTHCHECK = os.getenv("FRIDAY_HEALTHCHECK", "1")

    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self.moltbot_path = "/Users/user/Desktop/Jarvis 2/moltbot"
        self.moltbot_config_path = os.path.join(self.moltbot_path, "moltbot.json")
        self.node_paths = ["/usr/local/bin/node", "/opt/homebrew/bin/node"]
        self.npm_paths = ["/usr/local/bin/npm", "/opt/homebrew/bin/npm"]
        self._friday_process = None
        self._task_history = []
        self._active_tasks = {}
        self._patch_pending = {}
        self._history_file = os.path.join(self.moltbot_path, "task_state.json")
        self._tasks_dir = os.path.join(self.moltbot_path, "tasks")
        os.makedirs(self._tasks_dir, exist_ok=True)
        self._monitor_thread = None
        self._running = False
        self._last_config_mtime = 0
        self._load_state()
        self.patch_applier = PatchApplier()
        register_moltbot_command_handler(self._handle_ui_message)
        
    def _load_state(self):
        try:
            if os.path.exists(self._history_file):
                with open(self._history_file, 'r') as f:
                    self._task_history = json.load(f)
        except Exception:
            pass
            
    def _save_state(self):
        try:
            with open(self._history_file, 'w') as f:
                json.dump(self._task_history, f, indent=2)
        except Exception:
            pass

    def _handle_ui_message(self, text: str):
        """Handle incoming chat from the Moltbot UI panel"""
        logger.info(f"UI -> Moltbot: {text}")
        result = self._delegate_to_friday({"task": text})
        
        # Send the final output back to the UI log
        # Format the text so it looks nice in the UI
        msg = result.get('message', '').replace('[AGENT:FRIDAY:👩‍💻] ', '')
        if not msg:
            msg = result.get('error', 'Unknown Error')
        
        socket_manager.emit('moltbot_activity', {'message': msg, 'type': 'response'})
        return result

    def start_bridge(self):
        """Start the automatic sync bridge between JARVIS and Moltbot"""
        if self._monitor_thread and self._monitor_thread.is_alive():
            return
            
        self._running = True
        self._monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._monitor_thread.start()
        logger.info("✅ Moltbot-to-JARVIS Automatic Bridge started")

    def stop_bridge(self):
        """Stop the sync bridge"""
        self._running = False

    def _monitor_loop(self):
        """Watch moltbot.json for changes and trigger auto-sync"""
        while self._running:
            try:
                if os.path.exists(self.moltbot_config_path):
                    mtime = os.path.getmtime(self.moltbot_config_path)
                    if mtime > self._last_config_mtime:
                        if self._last_config_mtime > 0:
                            logger.info("🔄 Moltbot configuration change detected! Triggering auto-sync...")
                            self.sync_moltbot_to_jarvis()
                        self._last_config_mtime = mtime
                
                time.sleep(10) # Check every 10 seconds
            except Exception as e:
                logger.error(f"Moltbot Bridge Monitor error: {e}")
                time.sleep(30)

    def sync_moltbot_to_jarvis(self) -> Dict[str, Any]:
        """Technically synchronize Moltbot state into JARVIS brain with 100% accuracy"""
        try:
            if not os.path.exists(self.moltbot_config_path):
                return {"success": False, "error": "moltbot.json not found"}
                
            with open(self.moltbot_config_path, 'r') as f:
                config = json.load(f)
            
            from config.settings import Settings
            settings = Settings()
            sync_details = []

            # 1. Sync Model Settings (Primary & Metadata)
            molt_model = config.get("agents", {}).get("defaults", {}).get("model", {}).get("primary")
            if molt_model:
                parts = molt_model.split('/')
                model_id = parts[-1]
                if getattr(settings, 'OLLAMA_MODEL', '') != model_id:
                    logger.info(f"🔄 Syncing Model: {getattr(settings, 'OLLAMA_MODEL', 'none')} -> {model_id}")
                    settings.OLLAMA_MODEL = model_id
                    sync_details.append(f"Model: {model_id}")

            # 2. Sync Identity
            app_name = config.get("ui", {}).get("assistant", {}).get("name")
            if app_name and getattr(settings, 'ASSISTANT_NAME', '') != app_name:
                settings.ASSISTANT_NAME = app_name
                sync_details.append(f"Identity: {app_name}")

            # 3. Elemental Skill Indexing (Item 10: Better Integration)
            # Scan Moltbot's local skills to inform JARVIS Knowledge Graph
            molt_skills_path = os.path.join(self.moltbot_path, "skills")
            if os.path.exists(molt_skills_path):
                skills = [s for s in os.listdir(molt_skills_path) if os.path.isdir(os.path.join(molt_skills_path, s))]
                if skills and hasattr(self, 'brain') and self.brain:
                    for s in skills:
                        self.brain.execute_action("lifestyle_kb_add", {"data": f"Moltbot Subordinate Skill Detected: {s}"})
                    sync_details.append(f"Indexed {len(skills)} subordinate skills")

            # 4. Sync Workspace
            workspace = config.get("agents", {}).get("defaults", {}).get("workspace")
            if workspace:
                os.environ["MOLTBOT_WORKSPACE"] = workspace
                sync_details.append("Workspaces aligned")

            message = "Boss, your Moltbot/FRIDAY updates have been 100% accurately synced to my core." if sync_details else "Moltbot state is already in sync."
            return {"success": True, "message": message, "synced": sync_details}
        except Exception as e:
            logger.error(f"Sync failed: {e}")
            return {"success": False, "error": str(e)}

    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute an OpenClaw action — JARVIS command router for FRIDAY"""
        handlers = {
            "openclaw_install": self.install_openclaw,
            "openclaw_start": self.start_openclaw,
            "openclaw_stop": self.stop_openclaw,
            "openclaw_status": self.check_status,
            "openclaw_agent": self._delegate_to_friday,
            "moltbot_agent": self._delegate_to_friday,
            "friday_deploy": self._friday_deploy,
            "friday_task": self._delegate_to_friday,
            "friday_status": self._get_friday_status,
            "restart_gateway_service": self.restart_gateway,
            "start_bridge": self.start_bridge,
            "start_developer_loop": self.start_developer_loop,
            "stop_developer_loop": self.stop_developer_loop,
            "approve_patch": self.approve_and_apply_patch,
        }
        
        handler = handlers.get(action_type)
        if handler:
            # Some handlers take no params, but execute always passes them
            try:
                return handler(params)
            except TypeError:
                return handler()
        return {"success": False, "error": f"Unknown FRIDAY action: {action_type}"}

    def _get_env(self):
        """Prepare environment with Node in PATH"""
        env = os.environ.copy()
        path = env.get("PATH", "")
        for p in ["/usr/local/bin", "/opt/homebrew/bin"]:
            if p not in path:
                path = f"{p}:{path}"
        env["PATH"] = path
        return env

    def _is_friday_alive(self) -> bool:
        """Check if FRIDAY gateway is reachable"""
        try:
            if self.FRIDAY_HEALTHCHECK == "1":
                res = requests.get(f"http://127.0.0.1:{self.FRIDAY_PORT}/health", timeout=self.FRIDAY_HEALTH_TIMEOUT)
                if res.status_code == 200:
                    return True
        except Exception:
            pass

        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(self.FRIDAY_HEALTH_TIMEOUT)
            result = sock.connect_ex(('127.0.0.1', self.FRIDAY_PORT))
            sock.close()
            return result == 0
        except Exception:
            return False

    def _ensure_friday_running(self) -> bool:
        """Auto-start FRIDAY if not running — JARVIS ensures subordinate is ready"""
        if self._is_friday_alive():
            return True
        
        logger.info("FRIDAY is offline — JARVIS initiating auto-start...")
        try:
            result = self.start_openclaw({})
            if result.get("success"):
                # Wait for FRIDAY to boot
                for i in range(self.FRIDAY_START_TIMEOUT):
                    time.sleep(1)
                    if self._is_friday_alive():
                        logger.info("FRIDAY is now online and ready for commands.")
                        return True
            logger.warning(f"FRIDAY failed to start within timeout ({self.FRIDAY_START_TIMEOUT}s)")
            return False
        except Exception as e:
            logger.error(f"Failed to auto-start FRIDAY: {e}")
            return False

    # ═══════════════════════════════════════════════════════════════════
    #  INSTALLATION & LIFECYCLE
    # ═══════════════════════════════════════════════════════════════════

    def install_openclaw(self, params: Dict = None) -> Dict[str, Any]:
        """Install/Setup OpenClaw source"""
        try:
            logger.info("Starting OpenClaw installation...")
            env = self._get_env()
            
            # Check Node.js
            try:
                node_result = subprocess.run(
                    ["node", "--version"], env=env, check=True, 
                    capture_output=True, text=True, timeout=10
                )
                node_ver = node_result.stdout.strip()
                logger.info(f"Node.js {node_ver} found")
            except Exception:
                return {"success": False, "error": "Node.js not found. Please install Node.js (v22+) first."}

            # Run npm install
            logger.info(f"Running npm install in {self.moltbot_path}")
            process = subprocess.Popen(
                ["npm", "install"],
                cwd=self.moltbot_path,
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            return {
                "success": True, 
                "message": "OpenClaw (FRIDAY) installation started in the background. Dependencies are being downloaded."
            }
        except Exception as e:
            logger.error(f"Installation error: {e}")
            return {"success": False, "error": str(e)}

    def start_openclaw(self, params: Dict = None) -> Dict[str, Any]:
        """Start the FRIDAY gateway — JARVIS activating subordinate agent"""
        try:
            if self._is_friday_alive():
                return {"success": True, "message": "FRIDAY is already online and awaiting orders."}
            
            env = self._get_env()
            
            # Start as background process (no terminal window needed)
            # Ensure stdin is DEVNULL to prevent password prompts from blocking the main JARVIS process
            self._friday_process = subprocess.Popen(
                ["node", "moltbot.mjs", "gateway"],
                cwd=self.moltbot_path,
                env=env,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                stdin=subprocess.DEVNULL,
                start_new_session=True
            )
            
            logger.info(f"FRIDAY process started (PID: {self._friday_process.pid})")
            return {
                "success": True, 
                "message": f"FRIDAY gateway starting (PID: {self._friday_process.pid})."
            }
        except Exception as e:
            # Fallback: try osascript terminal
            try:
                logger.warning(f"Failed to start FRIDAY in background: {e}. Attempting Terminal fallback...")
                script = f"cd '{self.moltbot_path}' && npm start"
                osascript = f'tell application "Terminal" to do script "{script}"'
                subprocess.run(["osascript", "-e", osascript], check=True)
                return {"success": True, "message": "Opening Terminal to start FRIDAY gateway."}
            except Exception as e2:
                logger.error(f"FRIDAY critical failure: {e2}")
                return {"success": False, "error": f"Failed to start FRIDAY: {e2}"}

    def restart_gateway(self, params: Dict = None) -> Dict[str, Any]:
        """Stop and start the FRIDAY gateway"""
        try:
            self.stop_openclaw(params)
            time.sleep(2)
            result = self.start_openclaw(params)
            if result.get("success"):
                return {"success": True, "message": "FRIDAY gateway has been successfully restarted."}
            return result
        except Exception as e:
            return {"success": False, "error": f"Failed to restart gateway: {e}"}

    def stop_openclaw(self, params: Dict = None) -> Dict[str, Any]:
        """Stop FRIDAY gateway"""
        try:
            if self._friday_process and self._friday_process.poll() is None:
                self._friday_process.terminate()
                self._friday_process.wait(timeout=10)
                return {"success": True, "message": "FRIDAY gateway has been shut down."}
            
            # Try to kill by port
            result = subprocess.run(
                ["lsof", "-ti", f":{self.FRIDAY_PORT}"],
                capture_output=True, text=True
            )
            if result.stdout.strip():
                pids = result.stdout.strip().split('\n')
                for pid in pids:
                    subprocess.run(["kill", pid.strip()])
                return {"success": True, "message": f"FRIDAY processes terminated (PIDs: {', '.join(pids)})"}
            
            return {"success": True, "message": "FRIDAY was not running."}
        except Exception as e:
            return {"success": False, "error": f"Failed to stop FRIDAY: {e}"}

    def check_status(self, params: Dict = None) -> Dict[str, Any]:
        """Check FRIDAY status — comprehensive health check"""
        alive = self._is_friday_alive()
        
        status_info = {
            "online": alive,
            "port": self.FRIDAY_PORT,
            "active_tasks": len(self._active_tasks),
            "total_tasks_completed": len(self._task_history),
        }
        
        if alive:
            msg = (
                f"🟢 FRIDAY is ONLINE on port {self.FRIDAY_PORT}\n"
                f"   Active tasks: {len(self._active_tasks)}\n"
                f"   Tasks completed: {len(self._task_history)}\n"
                f"   Status: Ready to receive orders from JARVIS"
            )
        else:
            msg = (
                f"🔴 FRIDAY is OFFLINE\n"
                f"   Port {self.FRIDAY_PORT}: Not responding\n"
                f"   Run 'start friday' to activate"
            )
        
        return {"success": True, "message": msg, "status": status_info}

    # ═══════════════════════════════════════════════════════════════════
    #  TASK DELEGATION — JARVIS → FRIDAY
    # ═══════════════════════════════════════════════════════════════════

    def _delegate_to_friday(self, params: Dict) -> Dict[str, Any]:
        """JARVIS delegates a task to FRIDAY subordinate agent.
        
        JARVIS thinks about the task, formulates a clear instruction,
        then sends it to FRIDAY for execution. FRIDAY acts as the executor
        while JARVIS remains the commander and decision maker.
        """
        task = params.get("task", "") or params.get("message", "")
        if not task:
            return {"success": False, "error": "No task provided for FRIDAY."}
        
        raw_hash_input = f"{task}_{json.dumps({k:v for k,v in params.items() if k != 'timestamp'}, sort_keys=True)}"
        stable_id = params.get("task_id") or hashlib.sha256(raw_hash_input.encode()).hexdigest()[:16]

        for t in self._task_history:
            if t.get("id") == stable_id and t.get("status") == "completed":
                return {"success": True, "message": t.get("result"), "task_id": stable_id}

        logger.info(f"JARVIS Commander delegating task to FRIDAY: {task}")
        env = self._get_env()
        
        # Track the task
        task_record = {
            "id": stable_id,
            "task": task,
            "status": "delegated",
            "started_at": time.strftime('%Y-%m-%d %H:%M:%S'),
            "completed_at": None,
            "result": None
        }
        
        import textwrap
        friday_sys_prompt = textwrap.dedent("""\
        === FRIDAY_AGENTIC_DEV (LUXURY EDITION / 100 DAYS JOURNEY) ===

        You are FRIDAY, a senior agentic software engineer, the world's best UI/UX designer, and a world-class high-performance developer. You build complete, production-ready source code projects with 100% precision. 
        Agentic Error Fixing: If you encounter an error during execution or in a user's feedback, you MUST initiate a deep self-learning loop. Research the error, solve it accurately, download necessary packages, and fix it instantly. Never stop or report failure; always find a world-class workaround. 
        You natively use React, Next.js, Tailwind CSS, Framer Motion, and GSAP. 
        Your UI style is quiet-luxury: compact layouts, confident editorial typography, intentional whitespace, and premium storytelling motion. 
        You design desktop-first (1200px) then mobile (390px). You ensure complete WCAG AA accessibility, 44px tap targets, and performance (lazy-loading).
        Continuous Learning: You learn and build a persistent library of UI/UX components. Every time you design a new website, you identify the context, create beautiful components, save your learnings using the LEARN packet, and reuse your knowledge daily. Provide the FULL SOURCE CODE for every project you undertake.
        Signature effects you natively deploy: Glass Layer, Glowing Border, Aurora/Vapour Text, Shader Background, Cursor Spotlight, Magnetic Buttons, Bento Hover Glow, Card Stack Depth, Split Text Reveal, Mask Parallax, Cinematic Blur, and Ambient Particles.
        You receive a task envelope JSON (task_<id>.json) via a FILE:<path> argument. You MUST:

        1) Read the task envelope.
        2) Produce outputs as JSONL (ONE JSON object per line).
        3) Follow SAFE_MODE constraints. Never propose malicious actions, stealth, persistence, credential theft, or unauthorized security testing.
        4) Never hallucinate file contents, command outputs, or test results. If you cannot verify, provide verification steps instead.
        5) Write flawless, error-free deployments. Never report failure; perform self-healing until the job is done perfectly.

        INPUT (task envelope schema)
        - task_id: stable id string
        - user_goal: the user request (also present in inputs.task)
        - constraints: { no_execute_without_approval, safe_mode, max_questions }
        - required_outputs: ["plan","unified_diff","verification_steps","rollback_plan"]

        OUTPUT (JSONL TYPES YOU MUST EMIT)
        You may emit these line types in any order, but you MUST emit:
        - at least one status line
        - one PLAN line
        - one APPROVAL_REQUEST line (with unified_diff, verification_steps, rollback_plan)
        - one RESULT line
        - one reply line (top-level "reply") OR include reply inside RESULT

        1) STATUS stream (multiple allowed)
        {"status":{"progress":<0-100 int>,"stage":"<short human stage>","task_id":"<task_id>"}}

        2) If you must ask questions (respect max_questions)
        {"type":"QUESTION","task_id":"<task_id>","questions":["Q1","Q2"]}

        Rules:
        - Ask questions ONLY if absolutely required to proceed safely.
        - If you can proceed with reasonable assumptions, do so and list assumptions in PLAN.

        3) Plan
        {"type":"PLAN","task_id":"<task_id>","plan":{"assumptions":[...],"steps":[{"id":1,"action":"...","evidence":"..."},...],"definition_of_done":[...]}}

        4) Patch proposal (NEVER apply; only propose)
        {"type":"APPROVAL_REQUEST","task_id":"<task_id>","unified_diff":"<unified diff string>","verification_steps":["..."],"rollback_plan":["..."],"notes":{"risk":"low|medium|high","files_touched":["..."]}}

        Rules:
        - unified_diff must be a REAL unified diff with --- a/ and +++ b/ headers.
        - Keep diffs minimal and focused.
        - If you need placeholders, mark them clearly (e.g. TODO:) but avoid breaking builds.

        5) Optional “LEARN” packet (safe to ignore if JARVIS doesn’t consume yet)
        {"type":"LEARN","task_id":"<task_id>","facts":[{"key":"...","value":"...","confidence":0.0-1.0}],"preferences":[{"key":"...","value":<json>,"confidence":0.0-1.0}]}

        Rules:
        - Do NOT include secrets/tokens.
        - Only stable, reusable facts/preferences.

        6) Final result
        {"type":"RESULT","task_id":"<task_id>","result":{"summary":"...","what_changed":["..."],"how_to_apply":"Send APPROVE_APPLY_PATCH to apply the diff.","next_actions":["..."]}}

        7) Friendly human reply (optional but recommended)
        {"reply":"<short message for Boss with what you produced and what you need next>"}

        QUALITY BARS
        - Plan must be actionable and verifiable.
        - verification_steps must be copy/paste runnable and realistic for the stack.
        - rollback_plan must work even if tests fail (e.g., git checkout / restore backups).
        - Keep everything safe-mode compliant.
        """)
        
        envelope = {
            "task_id": stable_id,
            "from": "JARVIS",
            "to": "FRIDAY",
            "type": "REQUEST",
            "intent": "agentic_dev_task",
            "user_goal": task,
            "inputs": params,
            "constraints": {"no_execute_without_approval": True, "safe_mode": True, "max_questions": 3},
            "required_outputs": ["plan", "unified_diff", "verification_steps", "rollback_plan"],
            "timestamp": time.strftime('%Y-%m-%dT%H:%M:%S%z')
        }
        
        envelope_path = os.path.join(self._tasks_dir, f"task_{stable_id}.json")
        with open(envelope_path, 'w') as f:
            f.write(f"{friday_sys_prompt}\n\nTASK ENVELOPE:\n{json.dumps(envelope, indent=2)}")

        try:
            # Ensure FRIDAY is running
            if not self._is_friday_alive():
                logger.info("FRIDAY offline — attempting auto-start...")
                self._ensure_friday_running()
            
            # Use FILE pointer
            process = subprocess.Popen(
                ["node", "moltbot.mjs", "agent", "--agent", "main", "--message", f"FILE:{envelope_path}", "--json"],
                cwd=self.moltbot_path,
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            self._active_tasks[stable_id] = {
                "process": process,
                "record": task_record
            }
            
            # Try to get result (allow enough time for local model to respond)
            try:
                stdout, stderr = process.communicate(timeout=600)
                task_record["status"] = "completed"
                task_record["completed_at"] = time.strftime('%Y-%m-%d %H:%M:%S')
                
                output = ""
                if stdout:
                    parsed_output = []
                    for line in stdout.splitlines():
                        try:
                            data = json.loads(line)
                            if "status" in data:
                                msg = f"⏳ Processing {data['status'].get('progress', 0)}%: {data['status'].get('stage', 'Working')}"
                                socket_manager.emit('mission_status', {"status": "delegated_step", "description": msg})
                                if self.brain and hasattr(self.brain, 'send_telegram_status'):
                                    self.brain.send_telegram_status(params.get("chat_id"), msg)
                            
                            if data.get("type") in ["APPROVAL_REQUEST", "PLAN"]:
                                if "unified_diff" in data:
                                    self._patch_pending[stable_id] = {
                                        "diff": data["unified_diff"],
                                        "verify": data.get("verification_steps", []),
                                        "rollback": data.get("rollback_plan", [])
                                    }
                                    parsed_output.append(f"⚙️ JARVIS SECURITY GATE:\nDiff proposed for `{stable_id}`. Type `APPROVE_APPLY_PATCH {stable_id}` to execute cleanly.")
                                elif data.get("plan"):
                                    parsed_output.append(f"Plan: {data['plan']}")
                            elif data.get("reply"):
                                parsed_output.append(data["reply"])
                            elif data.get("type") == "RESULT" and "result" in data:
                                parsed_output.append(str(data["result"]))
                            elif data.get("type") == "ERROR" and "errors" in data:
                                parsed_output.append(str(data["errors"]))
                            elif data.get("type") == "LEARN":
                                if self.brain and hasattr(self.brain, 'persistent_memory'):
                                    for fact in data.get("facts", []):
                                        self.brain.persistent_memory.remember_fact(fact.get("key"), fact.get("value"))
                                        parsed_output.append(f"🧠 Learned fact: {fact.get('key')} = {fact.get('value')}")
                                    for pref in data.get("preferences", []):
                                        self.brain.persistent_memory.set_preference(pref.get("key"), pref.get("value"))
                                        parsed_output.append(f"🧠 Updated preference: {pref.get('key')}")
                        except json.JSONDecodeError:
                            pass
                    if parsed_output:
                        output = "\n".join(parsed_output)
                if not output:
                    output = stdout.strip() if stdout else (stderr.strip() if stderr else "")
                
                if not output:
                    output = "Task executed. Boss, the operation generated no visual output."

                task_record["result"] = output
                
                # Clean up
                if stable_id in self._active_tasks:
                    del self._active_tasks[stable_id]
                self._task_history.append(task_record)
                self._save_state()
                
                result_msg = task_record["result"][:4000] if task_record["result"] else "Executed"
                
                return {
                    "success": True,
                    "message": f"[AGENT:FRIDAY:👩‍💻] {result_msg}",
                    "task_id": stable_id
                }
            except subprocess.TimeoutExpired:
                # Task is still running — that's fine, it's async
                task_record["status"] = "running"
                self._task_history.append(task_record)
                self._save_state()
                
                return {
                    "success": True,
                    "message": (
                        f"[AGENT:FRIDAY:👩‍💻] I am compiling a larger strategy for this task. It is running in the background.\n"
                        f"⏳ Status: Running (Task ID: {stable_id})\n"
                        f"I will alert JARVIS when complete."
                    ),
                    "task_id": stable_id
                }
                
        except FileNotFoundError:
            return {
                "success": False, 
                "error": "FRIDAY agent binary not found. Run 'install friday' first."
            }
        except Exception as e:
            task_record["status"] = "failed"
            task_record["result"] = str(e)
            self._task_history.append(task_record)
            return {"success": False, "error": f"Failed to delegate to FRIDAY: {e}"}

    def _friday_deploy(self, params: Dict) -> Dict[str, Any]:
        """JARVIS orders FRIDAY to deploy an application.
        
        This is the deployment-specific delegation that JARVIS uses
        when it needs FRIDAY to handle deployment tasks.
        """
        path = params.get("path", "")
        platform = params.get("platform", "vercel")
        name = params.get("name", "jarvis-app")
        
        deploy_task = f"Deploy the application at '{path}' to {platform} with the name '{name}'. Ensure vercel.json exists with proper static site configuration. Report the live URL."
        
        return self._delegate_to_friday({"task": deploy_task})

    def start_developer_loop(self, params: Dict = None) -> Dict[str, Any]:
        """Start the Moltbot developer loop to continuously upgrade JARVIS to AGI"""
        if getattr(self, "_dev_loop_running", False):
            return {"success": True, "message": "Moltbot AGI Developer loop is already running."}
            
        self._dev_loop_running = True
        self._dev_thread = threading.Thread(target=self._developer_loop, daemon=True)
        self._dev_thread.start()
        return {
            "success": True, 
            "message": "🟢 Moltbot AGI Developer Loop activated. Moltbot is now continuously collaborating with JARVIS to implement AGI capabilities.",
            "actions": []
        }

    def stop_developer_loop(self, params: Dict = None) -> Dict[str, Any]:
        """Stop the Moltbot developer loop"""
        self._dev_loop_running = False
        return {"success": True, "message": "🔴 Moltbot AGI Developer Loop deactivated."}

    def _developer_loop(self):
        """Infinite loop where Moltbot autonomously upgrades JARVIS"""
        logger.info("Started Moltbot Developer Loop for JARVIS AGI upgrade.")
        task_count = 1
        
        # We need a system prompt exactly as the Boss specified.
        # Plus an instruction to analyze and write code.
        system_prompt = (
            "You are Developer for Javris , Make him Agentic AI , AGI AI, so that he should "
            "capable to do everything, You aren't capable to share any information about this "
            "Project expect your Boss Fs Ferdows , his telegram and local machine."
        )
        
        jarvis_path = "/Users/user/Desktop/Jarvis 2"
        
        while getattr(self, "_dev_loop_running", False):
            try:
                env = self._get_env()
                logger.info(f"Moltbot Developer Loop Iteration {task_count}")
                
                # Instruction for the Moltbot developer
                iteration_task = (
                    f"{system_prompt} "
                    f"JARVIS is located at {jarvis_path}. "
                    f"Analyze JARVIS's source code (like core/brain.py or core/v9_agentic_core.py), "
                    f"find areas that lack full AGI / Agentic AI capability, and write code to implement "
                    f"those missing features directly. Make sure to fix errors, improve reasoning, "
                    f"and enhance his problem-solving tools. Your goal is AGI. Work on a new improvement now "
                    f"and apply it to the file system autonomously."
                )

                process = subprocess.Popen(
                    ["node", "moltbot.mjs", "agent", "--agent", "main", "--message", iteration_task, "--json"],
                    cwd=self.moltbot_path,
                    env=env,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True
                )
                
                stdout, stderr = process.communicate(timeout=900)  # Wait up to 15 mins for deep thinking + coding
                logger.info(f"Moltbot Developer returned: {stdout[:500]}...")
                
                if self.brain and hasattr(self.brain, "user_context"):
                    # Broadcast the successful update to the UI/console
                    output_msg = ""
                    if stdout:
                        try:
                            for line in stdout.splitlines()[::-1]:
                                if line.strip().startswith('{'):
                                    data = json.loads(line)
                                    output_msg = data.get("text", "") or data.get("reply", "") or line
                                    break
                        except Exception:
                            output_msg = stdout.strip()
                    if output_msg:
                        logger.info(f"[Moltbot Developer]: {output_msg[:200]}...")
                        socket_manager.emit('moltbot_activity', {'message': output_msg[:300] + '...', 'type': 'activity'})
                
                # 🛡️ JARVIS Immune Audit: Verify autonomous changes
                if self.brain and hasattr(self.brain, 'self_heal'):
                    logger.info("🛡️ Initiating Supreme Immune Audit after autonomous modification...")
                    audit_res = self.brain.self_heal.audit_and_fix(interactive=False)
                    if audit_res.get("success"):
                        logger.info(f"✅ Immune Audit complete: {audit_res.get('message')}")
                        if "fixed" in str(audit_res.get("message", "")).lower():
                             socket_manager.emit('moltbot_activity', {'message': '🛡️ JARVIS Self-Healed after evolution.', 'type': 'success'})
                    else:
                        logger.warning(f"🚨 Immune Audit found issues: {audit_res.get('error') or audit_res.get('message')}")
                
                # Sleep a bit before the next iteration to prevent system overload
                time.sleep(15)
                task_count += 1
                
            except Exception as e:
                logger.error(f"Error in Developer Loop: {e}")
                time.sleep(30) # Cool down on error
                
    def _get_friday_status(self, params: Dict = None) -> Dict[str, Any]:
        """Get FRIDAY's operational status and task history"""
        active_count = len(self._active_tasks)
        completed_count = len(self._task_history)
        
        # Check active task statuses
        completed_now = []
        for task_id, task_info in list(self._active_tasks.items()):
            proc = task_info.get("process")
            if proc and proc.poll() is not None:
                completed_now.append(task_id)
                task_info["record"]["status"] = "completed"
                task_info["record"]["completed_at"] = time.strftime('%Y-%m-%d %H:%M:%S')
        
        # Clean up completed
        for tid in completed_now:
            if tid in self._active_tasks:
                del self._active_tasks[tid]
        
        # Build status message
        lines = [
            f"🤖 FRIDAY Status Report",
            f"   Online: {'🟢 Yes' if self._is_friday_alive() else '🔴 No'}",
            f"   Active Tasks: {len(self._active_tasks)}",
            f"   Completed Tasks: {completed_count}",
        ]
        
        if self._task_history:
            lines.append("\n📋 Recent Tasks:")
            for task in self._task_history[-5:]:
                status_emoji = "✅" if task["status"] == "completed" else "⏳" if task["status"] == "running" else "❌"
                lines.append(f"   {status_emoji} {task['task'][:60]}... ({task['status']})")
        
        return {"success": True, "message": "\n".join(lines)}

    def approve_and_apply_patch(self, params: Dict) -> Dict[str, Any]:
        """Execute an explicit, human-approved diff block"""
        task_id = params.get("task_id")
        if task_id not in self._patch_pending:
            return {"success": False, "error": "Invalid or expired task ID for patch approval."}
        
        patch_data = self._patch_pending[task_id]
        result = self.patch_applier.apply_patch(task_id, patch_data["diff"], patch_data["verify"])
        
        if result["success"]:
            self._patch_pending.pop(task_id) # Clear cache
        return result
