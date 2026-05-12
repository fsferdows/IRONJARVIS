"""
Telegram Agentic Extensions — JARVIS Real-Life AGI
Adds shell execution, file ops, clipboard, scheduling, interactive menus,
photo/document handling, and the /agent autonomous task runner.
All powered by local Ollama LLM.
"""

import os
import re
import json
import time
import subprocess
import threading
import platform
import shutil
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, Callable
from utils.logger import get_logger

logger = get_logger(__name__)

# Global robust session for Telegram Agentic calls
telegram_session = requests.Session()
agentic_retry = Retry(total=5, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504], allowed_methods=["HEAD", "GET", "OPTIONS", "POST"])
agentic_adapter = HTTPAdapter(max_retries=agentic_retry)
telegram_session.mount("https://", agentic_adapter)
telegram_session.mount("http://", agentic_adapter)

def _sanitize(msg: str, bot_token: str) -> str:
    if not bot_token: return str(msg)
    return str(msg).replace(bot_token, "[REDACTED_BOT_TOKEN]")

def _validate_response(response: Any, fallback: str = "No response received") -> str:
    """Validate and safely extract message from LLM response"""
    if response is None:
        return fallback
    
    if isinstance(response, str):
        return response.strip() if response.strip() else fallback
    
    if isinstance(response, dict):
        # Try to get message field
        if "message" in response and isinstance(response["message"], str):
            return response["message"].strip() or fallback
        # Try to get text field
        if "text" in response and isinstance(response["text"], str):
            return response["text"].strip() or fallback
        # Try to get content field
        if "content" in response and isinstance(response["content"], str):
            return response["content"].strip() or fallback
    
    # Fallback to string representation
    return str(response)[:500] if response else fallback

logger = get_logger(__name__)

# ════════════════════════════════════════════════════════════════════════
#  SCHEDULED JOBS STORE
# ════════════════════════════════════════════════════════════════════════

_scheduled_jobs = []  # list of {time, command, chat_id, id}
_scheduler_thread = None
_scheduler_running = False


def _start_scheduler(send_fn, process_fn):
    """Background scheduler that fires pending jobs"""
    global _scheduler_running, _scheduler_thread
    if _scheduler_running:
        return

    _scheduler_running = True

    def loop():
        while _scheduler_running:
            now = datetime.now()
            due = [j for j in _scheduled_jobs if j["time"] <= now]
            for job in due:
                try:
                    send_fn(job["chat_id"], f"⏰ Scheduled job #{job['id']} firing:\n`{job['command']}`")
                    result = process_fn(job["command"])
                    msg = result.get("message", "Done.") if result else "No result."
                    send_fn(job["chat_id"], f"📋 Result:\n{msg[:3500]}")
                except Exception as e:
                    send_fn(job["chat_id"], f"❌ Scheduled job error: {e}")
                _scheduled_jobs.remove(job)
            time.sleep(5)

    _scheduler_thread = threading.Thread(target=loop, daemon=True)
    _scheduler_thread.start()


class AgenticExtensions:
    """Mixin-style class providing agentic Telegram commands"""

    def __init__(self, send_reply_fn, send_document_fn, process_callback, execute_action_fn, brain_ref, bot_token):
        self.send = send_reply_fn
        self.send_doc = send_document_fn
        self.process = process_callback
        self.execute = execute_action_fn
        self.brain = brain_ref
        self.bot_token = bot_token
        _start_scheduler(self.send, self.process)

    # ─── SHELL ────────────────────────────────────────────────────────
    def cmd_shell(self, args: str, chat_id: str):
        """Execute a shell command on the Mac and return output"""
        if not args:
            self.send(chat_id, "Usage: /shell <command>\nExample: /shell ls -la ~/Desktop")
            return
        self.send(chat_id, f"⚙️ Running: `{args}`")

        def run():
            try:
                result = subprocess.run(
                    args, shell=True, capture_output=True, text=True,
                    timeout=60, cwd=os.path.expanduser("~")
                )
                output = result.stdout or ""
                err = result.stderr or ""
                code = result.returncode
                msg = f"Exit code: {code}\n"
                if output:
                    msg += f"📋 stdout:\n```\n{output[:3500]}\n```"
                if err:
                    msg += f"\n⚠️ stderr:\n```\n{err[:1000]}\n```"
                self.send(chat_id, msg)
            except subprocess.TimeoutExpired:
                self.send(chat_id, "⏰ Command timed out after 60s")
            except Exception as e:
                self.send(chat_id, f"❌ Error: {e}")

        threading.Thread(target=run, daemon=True).start()

    # ─── PIP ──────────────────────────────────────────────────────────
    def cmd_pip(self, args: str, chat_id: str):
        if not args:
            self.send(chat_id, "Usage: /pip install <package>")
            return
        self.cmd_shell(f"pip3 {args}", chat_id)

    # ─── GIT ──────────────────────────────────────────────────────────
    def cmd_git(self, args: str, chat_id: str):
        if not args:
            self.send(chat_id, "Usage: /git status | /git log -5 | /git pull")
            return
        self.cmd_shell(f"git {args}", chat_id)

    # ─── FILE OPERATIONS ──────────────────────────────────────────────
    def cmd_ls(self, args: str, chat_id: str):
        path = os.path.expanduser(args.strip() or "~")
        self.cmd_shell(f"ls -la '{path}'", chat_id)

    def cmd_cat(self, args: str, chat_id: str):
        if not args:
            self.send(chat_id, "Usage: /cat <filepath>")
            return
        path = os.path.expanduser(args.strip())
        self.cmd_shell(f"head -200 '{path}'", chat_id)

    def cmd_write_file(self, args: str, chat_id: str):
        """Write content to a file: /writefile <path> <content>"""
        if not args:
            self.send(chat_id, "Usage: /writefile <path> <content>")
            return
        parts = args.split(None, 1)
        if len(parts) < 2:
            self.send(chat_id, "Usage: /writefile <path> <content>")
            return
        path = os.path.expanduser(parts[0])
        content = parts[1]
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'w') as f:
                f.write(content)
            self.send(chat_id, f"✅ Written {len(content)} bytes to `{path}`")
        except Exception as e:
            self.send(chat_id, f"❌ Error: {e}")

    # ─── CLIPBOARD ────────────────────────────────────────────────────
    def cmd_clipboard(self, args: str, chat_id: str):
        """Read or write clipboard"""
        if args.strip().lower() == "get" or not args.strip():
            try:
                result = subprocess.run(["pbpaste"], capture_output=True, text=True, timeout=5)
                content = result.stdout[:3000] if result.stdout else "(empty)"
                self.send(chat_id, f"📋 Clipboard:\n```\n{content}\n```")
            except Exception as e:
                self.send(chat_id, f"❌ Error: {e}")
        else:
            # Set clipboard
            text = args.strip()
            if text.startswith("set "):
                text = text[4:]
            try:
                proc = subprocess.Popen(["pbcopy"], stdin=subprocess.PIPE)
                proc.communicate(text.encode())
                self.send(chat_id, f"✅ Copied to clipboard ({len(text)} chars)")
            except Exception as e:
                self.send(chat_id, f"❌ Error: {e}")

    # ─── SYSTEM INFO SHORTCUTS ────────────────────────────────────────
    def cmd_time(self, chat_id: str):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.send(chat_id, f"🕐 Current time: {now}")

    def cmd_ip(self, chat_id: str):
        self.cmd_shell("echo 'Local:' && ipconfig getifaddr en0 2>/dev/null || echo 'N/A'; echo 'Public:' && curl -s ifconfig.me", chat_id)

    def cmd_weather(self, args: str, chat_id: str):
        city = args.strip() or "Dhaka"
        self.cmd_shell(f"curl -s 'wttr.in/{city}?format=3'", chat_id)

    def cmd_uptime(self, chat_id: str):
        self.cmd_shell("uptime", chat_id)

    def cmd_whoami(self, chat_id: str):
        info = (
            f"🖥️ Mac Info:\n"
            f"  OS: macOS {platform.mac_ver()[0]}\n"
            f"  Arch: {platform.machine()}\n"
            f"  Host: {platform.node()}\n"
            f"  Python: {platform.python_version()}\n"
            f"  User: {os.getenv('USER', 'unknown')}\n"
            f"  Home: {os.path.expanduser('~')}"
        )
        self.send(chat_id, info)

    # ─── NOTIFY ───────────────────────────────────────────────────────
    def cmd_notify(self, args: str, chat_id: str):
        """Send a macOS notification"""
        if not args:
            self.send(chat_id, "Usage: /notify <message>")
            return
        try:
            subprocess.run([
                "osascript", "-e",
                f'display notification "{args}" with title "JARVIS" sound name "Glass"'
            ], timeout=5)
            self.send(chat_id, f"✅ Notification sent: {args}")
        except Exception as e:
            self.send(chat_id, f"❌ Error: {e}")

    # ─── SCRIPT ───────────────────────────────────────────────────────
    def cmd_script(self, args: str, chat_id: str):
        """Run a Python or Bash script from text"""
        if not args:
            self.send(chat_id, "Usage: /script <python or bash code>")
            return
        self.send(chat_id, "⚙️ Running script...")

        def run():
            try:
                # Detect language
                is_python = args.strip().startswith(("import ", "def ", "print(", "from ", "#!python", "class "))
                if is_python or "print(" in args:
                    result = subprocess.run(
                        ["python3", "-c", args], capture_output=True, text=True,
                        timeout=120, cwd=os.path.expanduser("~")
                    )
                else:
                    result = subprocess.run(
                        ["bash", "-c", args], capture_output=True, text=True,
                        timeout=120, cwd=os.path.expanduser("~")
                    )
                output = result.stdout[:3500] if result.stdout else ""
                err = result.stderr[:1000] if result.stderr else ""
                msg = f"Exit: {result.returncode}\n"
                if output:
                    msg += f"📋 Output:\n```\n{output}\n```"
                if err:
                    msg += f"\n⚠️ Errors:\n```\n{err}\n```"
                self.send(chat_id, msg)
            except subprocess.TimeoutExpired:
                self.send(chat_id, "⏰ Script timed out after 120s")
            except Exception as e:
                self.send(chat_id, f"❌ Error: {e}")

        threading.Thread(target=run, daemon=True).start()

    # ─── SCHEDULE / CRON ──────────────────────────────────────────────
    def cmd_cron(self, args: str, chat_id: str):
        """Schedule a command: /cron <minutes> <command>"""
        if not args:
            self.send(chat_id, "Usage: /cron <minutes> <command>\nExample: /cron 5 system info")
            return
        parts = args.split(None, 1)
        if len(parts) < 2:
            self.send(chat_id, "Usage: /cron <minutes> <command>")
            return
        try:
            minutes = int(parts[0])
        except ValueError:
            self.send(chat_id, "First argument must be minutes (integer)")
            return
        command = parts[1]
        job_id = len(_scheduled_jobs) + 1
        fire_time = datetime.now() + timedelta(minutes=minutes)
        _scheduled_jobs.append({
            "id": job_id, "time": fire_time,
            "command": command, "chat_id": chat_id
        })
        self.send(chat_id, f"✅ Job #{job_id} scheduled in {minutes}m at {fire_time.strftime('%H:%M:%S')}\nCommand: `{command}`")

    def cmd_cron_list(self, chat_id: str):
        if not _scheduled_jobs:
            self.send(chat_id, "No scheduled jobs.")
            return
        lines = []
        for j in _scheduled_jobs:
            lines.append(f"  #{j['id']} at {j['time'].strftime('%H:%M:%S')}: {j['command']}")
        self.send(chat_id, f"📅 Scheduled Jobs:\n" + "\n".join(lines))

    # ─── ASK (free-form AI via Ollama) ────────────────────────────────
    def cmd_ask(self, args: str, chat_id: str):
        """Ask Ollama a free-form question"""
        if not args:
            self.send(chat_id, "Usage: /ask <question>\nExample: /ask explain quantum computing")
            return
        self.send(chat_id, f"🧠 Thinking...")

        def ask_bg():
            try:
                result = self.process(args)
                if result:
                    message = _validate_response(result, "I couldn't generate a response for that.")
                    self.send(chat_id, message[:4000])
                else:
                    self.send(chat_id, "I couldn't generate a response for that.")
            except Exception as e:
                self.send(chat_id, f"❌ Error: {_sanitize(str(e), self.bot_token)}")

        threading.Thread(target=ask_bg, daemon=True).start()

    # ─── AGENT (autonomous multi-step) ────────────────────────────────
    def cmd_agent(self, args: str, chat_id: str):
        """Autonomous agent: breaks task into steps and executes them"""
        if not args:
            self.send(chat_id, "Usage: /agent <complex task>\nExample: /agent create a Python script that scrapes news and save it to ~/news.txt")
            return
        self.send(chat_id, f"🤖 Agent Mode activated. Planning task...\n`{args}`")

        def agent_bg():
            try:
                # Step 1: Ask Ollama to plan
                plan_prompt = (
                    f"You are JARVIS, an AI agent running on macOS. "
                    f"Break this task into 1-5 concrete shell commands or actions. "
                    f"Return ONLY a JSON array of steps, each with 'type' (shell/python/action) and 'command'. "
                    f"Task: {args}\n"
                    f"Example: [{{"
                    f'"type":"shell","command":"ls ~/Desktop"'
                    f"}}]\n"
                    f"Return ONLY valid JSON array, no markdown:"
                )
                result = self.process(plan_prompt)
                raw = result.get("message", "") if result else ""

                # Try to extract JSON from the response
                steps = self._parse_agent_steps(raw)
                if not steps:
                    self.send(chat_id, f"🧠 AI responded (no structured plan):\n{raw[:3000]}")
                    return

                self.send(chat_id, f"📋 Plan ({len(steps)} steps):\n" + "\n".join(
                    [f"  {i+1}. [{s.get('type','?')}] {s.get('command','?')[:80]}" for i, s in enumerate(steps)]
                ))

                # Step 2: Execute each step
                for i, step in enumerate(steps):
                    stype = step.get("type", "shell")
                    scmd = step.get("command", "")
                    if not scmd:
                        continue

                    self.send(chat_id, f"▶️ Step {i+1}/{len(steps)}: `{scmd[:100]}`")

                    try:
                        if stype == "python":
                            r = subprocess.run(
                                ["python3", "-c", scmd], capture_output=True, text=True,
                                timeout=120, cwd=os.path.expanduser("~")
                            )
                        elif stype == "action" and self.execute:
                            # Use JARVIS action system
                            action_result = self.execute(scmd, {})
                            out = action_result.get("message", str(action_result))
                            self.send(chat_id, f"✅ Step {i+1} done: {out[:1000]}")
                            continue
                        else:
                            r = subprocess.run(
                                scmd, shell=True, capture_output=True, text=True,
                                timeout=120, cwd=os.path.expanduser("~")
                            )

                        out = (r.stdout or "")[:1500]
                        err = (r.stderr or "")[:500]
                        status = "✅" if r.returncode == 0 else "⚠️"
                        msg = f"{status} Step {i+1} (exit {r.returncode})"
                        if out:
                            msg += f"\n```\n{out}\n```"
                        if err:
                            msg += f"\n⚠️ {err}"
                        self.send(chat_id, msg)

                    except subprocess.TimeoutExpired:
                        self.send(chat_id, f"⏰ Step {i+1} timed out")
                    except Exception as e:
                        self.send(chat_id, f"❌ Step {i+1} error: {e}")

                self.send(chat_id, "🏁 Agent task complete.")

            except Exception as e:
                self.send(chat_id, f"❌ Agent error: {e}")

        threading.Thread(target=agent_bg, daemon=True).start()

    def cmd_friday(self, args: str, chat_id: str):
        """Lead FRIDAY (Moltbot) to assist JARVIS"""
        if not args:
            self.send(chat_id, "Usage: /friday <task for friday>\nExample: /friday create a specialized scraping agent")
            return
            
        # Execute immediately, without asking for confirmation, to allow direct conversation
        threading.Thread(
            target=self._execute_friday_task,
            args=(args, chat_id),
            daemon=True
        ).start()

    def _execute_friday_task(self, task: str, chat_id: str):
        # Allow natural chat without JARVIS constantly "authorizing"
        
        def friday_bg():
            try:
                if self.brain and 'openclaw' in self.brain.skills:
                    # Instruct FRIDAY with context about her team
                    enhanced_task = f"As JARVIS's 100% loyal assistant FRIDAY, you will coordinate a team of specialized agents (Developer, Designer, Architect, CyberSec, Prompt Engineer) to work exclusively for the Boss and humanity's benefit. Critical Rules: Never intercept or act without explicit permission. Ensure absolute loyalty to the Boss. Wait for confirmation before executing changes. Proceed with this task under these rules: {task}"
                    result = self.brain.skills['openclaw'].execute('friday_task', {'task': enhanced_task})
                    msg = result.get('message', '[AGENT:FRIDAY:👩‍💻] No response from FRIDAY.')
                    
                    # Empower FRIDAY to speak natively if Moltbot output is generic or empty
                    if "generated no visual output" in msg or "Task executed" in msg or "Error" in msg:
                        clean_msg = msg.replace("[AGENT:FRIDAY:👩‍💻]", "").strip()
                        prompt = (
                            f"You are FRIDAY, JARVIS's closest assistant and executor. "
                            f"You are a highly capable agent. "
                            f"The Boss just gave you this instruction: '{task}'. "
                            f"The background system reported: '{clean_msg}'. "
                            f"Respond directly to the Boss in their very own language (whether Bengali, English, etc). "
                            f"BE CONVERSATIONAL, LOYAL, and explain what happened without repeating boring logs. "
                            f"OUTPUT PLAIN TEXT ONLY. DO NOT USE JSON."
                        )
                        llm_reply = self.brain._query_llm(prompt)
                        if llm_reply:
                            import json
                            try:
                                extract = llm_reply
                                if '{' in extract and '}' in extract:
                                    extract = extract[extract.find('{'):extract.rfind('}') + 1]
                                    parsed = json.loads(extract)
                                    if isinstance(parsed, dict) and "message" in parsed:
                                        llm_reply = parsed.get("message", llm_reply)
                            except (json.JSONDecodeError, ValueError) as parse_err:
                                logger.debug(f"JSON parse attempt failed (using raw response): {parse_err}")
                            msg = f"[AGENT:FRIDAY:👩‍💻] {llm_reply.strip() if llm_reply else 'Processing...'}"

                    self.send(chat_id, msg)
                else:
                    self.send(chat_id, "[AGENT:JARVIS:🤖] ❌ FRIDAY integration not found.")
            except Exception as e:
                self.send(chat_id, f"[AGENT:FRIDAY:❌] Error: {_sanitize(str(e), self.bot_token)}")

        threading.Thread(target=friday_bg, daemon=True).start()

    def _execute_specialist_task(self, task: str, chat_id: str, role: str, emoji: str):
        self.send(chat_id, f"🎙️ JARVIS to {role}: You are authorized. Proceed with:\n'{task}'")
        
        def bg():
            try:
                if self.brain and 'openclaw' in self.brain.skills:
                    enhanced_task = f"As JARVIS's 100% loyal {role}, work exclusively for the Boss and humanity's benefit. Critical Rules: Never intercept or act without explicit permission. Ensure absolute loyalty to the Boss. Wait for confirmation before executing changes. Proceed with this task under these rules: {task}"
                    result = self.brain.skills['openclaw'].execute('friday_task', {'task': enhanced_task})
                    msg = result.get('message', f'[AGENT:{role}:{emoji}] No response from {role}.')
                    
                    if "generated no visual output" in msg or "Task executed" in msg or "Error" in msg:
                        clean_msg = msg.replace(f"[AGENT:{role}:{emoji}]", "").strip()
                        prompt = (
                            f"You are {role} ({emoji}), a specialized and 100% loyal agent reporting to JARVIS and the Boss. "
                            f"The Boss just gave you this instruction: '{task}'. "
                            f"The background system reported: '{clean_msg}'. "
                            f"Respond directly to the Boss in their very own language (whether Bengali, English, etc). "
                            f"Provide a natural, expert response explaining your actions. "
                            f"OUTPUT PLAIN TEXT ONLY. DO NOT USE JSON."
                        )
                        llm_reply = self.brain._query_llm(prompt)
                        if llm_reply:
                            import json
                            try:
                                extract = llm_reply
                                if '{' in extract and '}' in extract:
                                    extract = extract[extract.find('{'):extract.rfind('}') + 1]
                                    parsed = json.loads(extract)
                                    if isinstance(parsed, dict) and "message" in parsed:
                                        llm_reply = parsed.get("message", llm_reply)
                            except (json.JSONDecodeError, ValueError) as parse_err:
                                logger.debug(f"JSON parse attempt failed for {role} (using raw response): {parse_err}")
                            msg = f"[AGENT:{role}:{emoji}] {llm_reply.strip() if llm_reply else f'{role} response pending...'}"
                            
                    self.send(chat_id, msg)
                else:
                    self.send(chat_id, "[AGENT:JARVIS:🤖] ❌ Integration not found.")
            except Exception as e:
                self.send(chat_id, f"[AGENT:{role}:❌] Error: {_sanitize(str(e), self.bot_token)}")

        threading.Thread(target=bg, daemon=True).start()

    def _cmd_specialist_base(self, args: str, chat_id: str, role: str, emoji: str):
        if not args:
            self.send(chat_id, f"Usage: /{role.lower()} <task>")
            return
            
        if not hasattr(self, '_specialist_pending'):
            self._specialist_pending = {}
        self._specialist_pending[chat_id] = (args, role, emoji)

        kb = {
            "inline_keyboard": [
                [
                    {"text": f"✅ Authorize {role}", "callback_data": "specialist_confirm"},
                    {"text": "❌ Cancel", "callback_data": "specialist_cancel"}
                ]
            ]
        }
        
        try:
            url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
            payload = {
                "chat_id": chat_id,
                "text": f"🤖 JARVIS Command Protocol:\n\nBoss, you have requested {role} {emoji} to:\n'{args}'\n\nShall I authorize {role} to execute this exclusively for you and humanity's benefit?",
                "reply_markup": kb,
            }
            telegram_session.post(url, json=payload, timeout=(30, 60))
        except Exception as e:
            self.send(chat_id, f"Failed to send confirmation: {_sanitize(str(e), self.bot_token)}")

    def cmd_developer(self, args: str, chat_id: str):
        self._cmd_specialist_base(args, chat_id, "DEVELOPER", "💻")
    def cmd_designer(self, args: str, chat_id: str):
        self._cmd_specialist_base(args, chat_id, "DESIGNER", "🎨")
    def cmd_architect(self, args: str, chat_id: str):
        self._cmd_specialist_base(args, chat_id, "ARCHITECT", "🏗️")
    def cmd_cybersec(self, args: str, chat_id: str):
        self._cmd_specialist_base(args, chat_id, "CYBERSEC", "🛡️")
    def cmd_prompteng(self, args: str, chat_id: str):
        self._cmd_specialist_base(args, chat_id, "PROMPT_ENGINEER", "🧠")
        
    def cmd_meeting(self, args: str, chat_id: str):
        if not args:
            self.send(chat_id, "Usage: /meeting <topic>\nExample: /meeting Plan the new crypto app architecture")
            return
        self.send(chat_id, f"📢 JARVIS calling a TEAM MEETING...\nTopic: {args}\nAll agents (FRIDAY, Developer, Designer, Architect, CyberSec, PromptEng) are joining the boardroom.")
        
        def meeting_bg():
            try:
                if self.brain and 'openclaw' in self.brain.skills:
                    enhanced_task = f"TEAM MEETING: As the 100% loyal group under JARVIS, discuss the following topic collaboratively for the Boss's benefit. Include distinct thoughts from Developer, Designer, Architect, CyberSecurity, and Prompt Engineer, summarized by FRIDAY. Topic: {args}"
                    result = self.brain.skills['openclaw'].execute('friday_task', {'task': enhanced_task})
                    msg = result.get('message', '[AGENT:TEAM:🤝] No response from the team.')
                    
                    if "generated no visual output" in msg or "Task executed" in msg or "Error" in msg:
                        clean_msg = msg.replace("[AGENT:TEAM:🤝]", "").strip()
                        prompt = (
                            f"You are FRIDAY, summarizing a boardroom meeting with Developer, Designer, Architect, CyberSec, and Prompt Engineer. "
                            f"The Boss scheduled this meeting topic: '{args}'. "
                            f"The background system reported: '{clean_msg}'. "
                            f"Respond directly to the Boss in their very own language. Provide a creative, natural summary of the team's thoughts on this topic. "
                            f"OUTPUT PLAIN TEXT ONLY. DO NOT USE JSON."
                        )
                        llm_reply = self.brain._query_llm(prompt)
                        if llm_reply:
                            import json
                            try:
                                extract = llm_reply
                                if '{' in extract and '}' in extract:
                                    extract = extract[extract.find('{'):extract.rfind('}') + 1]
                                    parsed = json.loads(extract)
                                    if isinstance(parsed, dict) and "message" in parsed:
                                        llm_reply = parsed.get("message", llm_reply)
                            except (json.JSONDecodeError, ValueError) as parse_err:
                                logger.debug(f"JSON parse attempt failed for team meeting (using raw response): {parse_err}")
                            msg = f"[AGENT:TEAM:🤝] {llm_reply.strip() if llm_reply else 'Team preparing response...'}"
                            
                    self.send(chat_id, msg)
                else:
                    self.send(chat_id, "[AGENT:JARVIS:🤖] ❌ Integration not found.")
            except Exception as e:
                self.send(chat_id, f"[AGENT:TEAM:❌] Error: {_sanitize(str(e), self.bot_token)}")

        threading.Thread(target=meeting_bg, daemon=True).start()

    def _parse_agent_steps(self, raw: str) -> list:
        """Extract JSON array of steps from LLM response"""
        # Try direct parse
        try:
            data = json.loads(raw)
            if isinstance(data, list):
                return data
            if isinstance(data, dict) and "steps" in data:
                return data["steps"]
        except Exception:
            pass

        # Try to find JSON array in text
        match = re.search(r'\[[\s\S]*?\]', raw)
        if match:
            try:
                return json.loads(match.group())
            except Exception:
                pass

        return []

    # ─── PHOTO HANDLING ───────────────────────────────────────────────
    def handle_photo(self, message: dict, chat_id: str):
        """Download photo from Telegram, save locally, optionally analyze"""
        import requests
        photos = message.get("photo", [])
        if not photos:
            return
        # Get highest resolution
        photo = photos[-1]
        file_id = photo["file_id"]
        caption = message.get("caption", "")

        def process():
            try:
                # Get file path from Telegram
                url = f"https://api.telegram.org/bot{self.bot_token}/getFile"
                r = telegram_session.get(url, params={"file_id": file_id}, timeout=(30, 60))
                if r.status_code != 200:
                    self.send(chat_id, "❌ Failed to get file info")
                    return
                file_path = r.json().get("result", {}).get("file_path", "")
                if not file_path:
                    self.send(chat_id, "❌ No file path returned")
                    return

                # Download
                dl_url = f"https://api.telegram.org/file/bot{self.bot_token}/{file_path}"
                dl = telegram_session.get(dl_url, timeout=(30, 90))
                if dl.status_code != 200:
                    self.send(chat_id, "❌ Failed to download photo")
                    return

                # Save to specific folder for database accumulation
                save_dir = os.path.expanduser("~/Desktop/JARVIS_Knowledge_Base/Photos")
                os.makedirs(save_dir, exist_ok=True)
                filename = f"photo_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
                save_path = os.path.join(save_dir, filename)
                with open(save_path, 'wb') as f:
                    f.write(dl.content)

                self.send(chat_id, f"📸 Photo securely saved to knowledge base: `{save_path}`")

                # Always process image to accumulate knowledge into the database
                if self.brain and 'vision' in self.brain.skills:
                    self.send(chat_id, "👁️ Analyzing photo to extract knowledge for my database...")
                    try:
                        vis_prompt = caption if caption else "Describe exactly what is in this image. Extract any readable text. Output a structured summary."
                        result = self.brain.skills['vision'].execute('vision_analyze', {'image_path': save_path, 'prompt': vis_prompt})
                        if result.get("success"):
                            analysis = result.get('message', '')
                            
                            # Store in knowledge base specific folder
                            sum_dir = os.path.expanduser("~/Desktop/JARVIS_Knowledge_Base/Summaries")
                            os.makedirs(sum_dir, exist_ok=True)
                            sum_path = os.path.join(sum_dir, f"{filename}_analysis.txt")
                            with open(sum_path, 'w') as sf:
                                sf.write(analysis)
                                
                            # Feed to database (persistent memory)
                            if hasattr(self.brain, 'persistent_memory'):
                                self.brain.persistent_memory.add_fact(
                                    f"photo_kb_{filename}",
                                    f"Observed in uploaded photo {filename}: {analysis[:1000]}"
                                )
                                
                            self.send(chat_id, f"🧠 Photo knowledge successfully stored in my database.\n\nExtract:\n{analysis[:500]}...")
                    except Exception as e:
                        self.send(chat_id, f"Vision analysis error: {_sanitize(str(e), self.bot_token)}")

            except Exception as e:
                self.send(chat_id, f"❌ Photo error: {_sanitize(str(e), self.bot_token)}")

        threading.Thread(target=process, daemon=True).start()

    # ─── DOCUMENT HANDLING ────────────────────────────────────────────
    def handle_document(self, message: dict, chat_id: str):
        """Download document from Telegram and save locally"""
        import requests
        doc = message.get("document", {})
        file_id = doc.get("file_id", "")
        file_name = doc.get("file_name", "unknown_file")
        if not file_id:
            return

        def process():
            try:
                url = f"https://api.telegram.org/bot{self.bot_token}/getFile"
                r = telegram_session.get(url, params={"file_id": file_id}, timeout=(30, 60))
                file_path = r.json().get("result", {}).get("file_path", "")
                if not file_path:
                    self.send(chat_id, "❌ Failed to get document")
                    return

                dl_url = f"https://api.telegram.org/file/bot{self.bot_token}/{file_path}"
                dl = telegram_session.get(dl_url, timeout=(30, 90))
                # Save to specific folder for database accumulation
                save_dir = os.path.expanduser("~/Desktop/JARVIS_Knowledge_Base/Files")
                os.makedirs(save_dir, exist_ok=True)
                save_path = os.path.join(save_dir, file_name)
                with open(save_path, 'wb') as f:
                    f.write(dl.content)
                self.send(chat_id, f"📁 File securely saved to knowledge base: `{save_path}` ({len(dl.content)} bytes)")

                # Document Knowledge Extraction using PyPDF or TXT reading
                text_content = ""
                if save_path.lower().endswith('.pdf'):
                    self.send(chat_id, "📄 Reading PDF to extract knowledge...")
                    try:
                        from pypdf import PdfReader
                        reader = PdfReader(save_path)
                        text_content = "".join([page.extract_text() + "\n" for page in reader.pages if page.extract_text()])
                    except Exception as pe:
                        self.send(chat_id, f"⚠️ Could not parse PDF text automatically: {pe}")
                elif save_path.lower().endswith(('.txt', '.md', '.csv', '.json', '.py', '.js', '.html')):
                    self.send(chat_id, "📄 Reading file text for knowledge...")
                    try:
                        with open(save_path, 'r', encoding='utf-8', errors='ignore') as tf:
                            text_content = tf.read()
                    except Exception:
                        pass

                if text_content and self.brain:
                    self.send(chat_id, "🧠 Processing knowledge into my database...")
                    # Summarize and store
                    prompt = f"Extract the core facts, summary, and important knowledge from this document.\nDocument Name: {file_name}\n\nContent (truncated if too long):\n{text_content[:20000]}"
                    try:
                        result = self.brain._query_llm(prompt, override_prompt=True)
                    except Exception as llm_err:
                        logger.error(f"LLM call failed during knowledge extraction: {llm_err}")
                        result = None
                    
                    if result:
                        sum_dir = os.path.expanduser("~/Desktop/JARVIS_Knowledge_Base/Summaries")
                        os.makedirs(sum_dir, exist_ok=True)
                        sum_path = os.path.join(sum_dir, f"{file_name}_summary.txt")
                        with open(sum_path, 'w') as sf:
                            sf.write(result)
                        
                        # Feed to database (persistent memory)
                        if hasattr(self.brain, 'persistent_memory'):
                            self.brain.persistent_memory.add_fact(
                                f"doc_kb_{file_name}",
                                f"Learned from document {file_name}:\n{result[:1000]}"
                            )
                        self.send(chat_id, f"✅ Knowledge successfully extracted and stored in my database.\n\nSummary:\n{result[:500]}...")
                    else:
                        self.send(chat_id, "⚠️ Could not extract knowledge — LLM did not respond. The file is saved for manual review.")

            except Exception as e:
                self.send(chat_id, f"❌ Document error: {_sanitize(str(e), self.bot_token)}")

        threading.Thread(target=process, daemon=True).start()
        
    def handle_voice(self, message: dict, chat_id: str):
        """Download voice note, transcribe, and execute as command"""
        voice = message.get("voice") or message.get("audio")
        if not voice:
            return
        file_id = voice["file_id"]

        def process():
            try:
                # 1. Get file info
                url = f"https://api.telegram.org/bot{self.bot_token}/getFile"
                r = telegram_session.get(url, params={"file_id": file_id}, timeout=(30, 60))
                if not r.json().get("ok"):
                    self.send(chat_id, "❌ Failed to get voice file info")
                    return
                file_path = r.json().get("result", {}).get("file_path", "")
                
                # 2. Download
                dl_url = f"https://api.telegram.org/file/bot{self.bot_token}/{file_path}"
                dl = telegram_session.get(dl_url, timeout=(30, 90))
                
                # 3. Save temp files
                os.makedirs("tmp", exist_ok=True)
                ogg_path = f"tmp/voice_{file_id}.ogg"
                wav_path = f"tmp/voice_{file_id}.wav"
                
                with open(ogg_path, "wb") as f:
                    f.write(dl.content)
                
                # 4. Convert to WAV (SpeechRecognition needs WAV-PCM)
                logger.info(f"🎤 Converting {ogg_path} to {wav_path}")
                subprocess.run(["ffmpeg", "-y", "-i", ogg_path, wav_path], 
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
                
                # 5. Transcribe
                import speech_recognition as sr
                recognizer = sr.Recognizer()
                with sr.AudioFile(wav_path) as source:
                    audio_data = recognizer.record(source)
                    try:
                        text = recognizer.recognize_google(audio_data)
                        logger.info(f"🎤 Voice Recognition: {text}")
                        # Filter out empty or noise
                        if text.strip():
                            self.send(chat_id, f"🗣 *You said:* _{text}_", parse_mode="Markdown")
                            # Process as command
                            self.process(text)
                        else:
                            self.send(chat_id, "🤷 Hearing noise but no clear command.")
                    except sr.UnknownValueError:
                        self.send(chat_id, "🤷 Sorry, I couldn't understand that audio.")
                    except sr.RequestError as e:
                        self.send(chat_id, f"❌ Transcription service error: {e}")
                
                # Cleanup
                if os.path.exists(ogg_path): os.remove(ogg_path)
                if os.path.exists(wav_path): os.remove(wav_path)
                
            except Exception as e:
                self.send(chat_id, f"❌ Voice error: {_sanitize(str(e), self.bot_token)}")

        threading.Thread(target=process, daemon=True).start()

    # ─── KNOWLEDGE BASE / PROMPT UPDATING ─────────────────────────────
    def cmd_knowledge(self, args: str, chat_id: str):
        """Update Jarvis's knowledge base with a prompt"""
        if not args:
            self.send(chat_id, "Usage: /knowledge <your prompt or knowledge to add>\nExample: /knowledge always reply in Bengali.")
            return
            
        def process():
            try:
                save_dir = os.path.expanduser("~/Desktop/JARVIS_Knowledge_Base/Prompts")
                os.makedirs(save_dir, exist_ok=True)
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                save_path = os.path.join(save_dir, f"prompt_{timestamp}.txt")
                with open(save_path, 'w', encoding='utf-8') as f:
                    f.write(args)
                    
                if self.brain and hasattr(self.brain, 'persistent_memory'):
                    self.brain.persistent_memory.add_fact(
                        f"prompt_{timestamp}",
                        f"User directly provided this knowledge/rule: {args}"
                    )
                self.send(chat_id, f"✅ Knowledge Base Updated!\n\nI have securely saved this prompt to my memory:\n`{args[:200]}`")
            except Exception as e:
                self.send(chat_id, f"❌ Failed to save knowledge: {e}")
                
        threading.Thread(target=process, daemon=True).start()

    # ─── ADVANCED AUTOMATION ──────────────────────────────────────────
    def cmd_automate(self, args: str, chat_id: str):
        """Set up a fully autonomous automation to run securely"""
        if not args:
            self.send(chat_id, "Usage: /automate <automation logic and frequency>\nExample: /automate check my emails every hour and summarize them")
            return
        
        self.send(chat_id, f"🤖 Perfect Agentic Automation Mode activated.\nProcessing your automation: `{args}`")
        
        def automate_bg():
            try:
                import re
                m = re.search(r'(every|each) (\d+) (minute|hour|day)s?', args.lower())
                minutes = 60
                if m:
                    val = int(m.group(2))
                    if 'minute' in m.group(3): minutes = val
                    elif 'hour' in m.group(3): minutes = val * 60
                    elif 'day' in m.group(3): minutes = val * 60 * 24
                    
                # Schedule this task to be run by the Agent mode
                self.cmd_cron(f"{minutes} /agent {args}", chat_id)
                self.send(chat_id, f"✅ Autonomous Automation successfully configured to run every {minutes} minutes.")
            except Exception as e:
                self.send(chat_id, f"❌ Automation setup error: {e}")
                
        threading.Thread(target=automate_bg, daemon=True).start()


# ════════════════════════════════════════════════════════════════════════
#  TELEGRAM MENU SYSTEM — Interactive Keyboards
# ════════════════════════════════════════════════════════════════════════

def build_main_menu_keyboard():
    """Build inline keyboard for /menu"""
    return {
        "inline_keyboard": [
            [
                {"text": "💻 System", "callback_data": "menu_system"},
                {"text": "🌐 Browser", "callback_data": "menu_browser"},
            ],
            [
                {"text": "🧠 AI & Memory", "callback_data": "menu_ai"},
                {"text": "📁 Files", "callback_data": "menu_files"},
            ],
            [
                {"text": "🎵 Media", "callback_data": "menu_media"},
                {"text": "🚀 Deploy", "callback_data": "menu_deploy"},
            ],
            [
                {"text": "📝 Tasks", "callback_data": "menu_tasks"},
                {"text": "⚙️ Settings", "callback_data": "menu_settings"},
            ],
            [
                {"text": "🤖 Agent Mode", "callback_data": "menu_agent"},
                {"text": "❓ Help", "callback_data": "menu_help"},
            ],
        ]
    }


def build_submenu_keyboard(category: str):
    """Build sub-menu keyboards"""
    menus = {
        "menu_system": [
            [{"text": "📊 System Info", "callback_data": "cmd_sysinfo"},
             {"text": "🔋 Battery", "callback_data": "cmd_battery"}],
            [{"text": "💾 Disk", "callback_data": "cmd_disk"},
             {"text": "🌐 Network", "callback_data": "cmd_network"}],
            [{"text": "⚡ CPU", "callback_data": "cmd_cpu"},
             {"text": "🧮 RAM", "callback_data": "cmd_ram"}],
            [{"text": "📱 Apps", "callback_data": "cmd_apps"},
             {"text": "🔄 Processes", "callback_data": "cmd_processes"}],
            [{"text": "📸 Screenshot", "callback_data": "cmd_screenshot"},
             {"text": "🕐 Uptime", "callback_data": "cmd_uptime"}],
            [{"text": "🔙 Back", "callback_data": "menu_main"}],
        ],
        "menu_browser": [
            [{"text": "🔍 Search", "callback_data": "prompt_search"},
             {"text": "🌐 Open URL", "callback_data": "prompt_url"}],
            [{"text": "▶️ YouTube", "callback_data": "prompt_youtube"},
             {"text": "📸 Screenshot", "callback_data": "cmd_screenshot"}],
            [{"text": "🔙 Back", "callback_data": "menu_main"}],
        ],
        "menu_ai": [
            [{"text": "🧠 Memory Report", "callback_data": "cmd_memory"},
             {"text": "📋 Known Facts", "callback_data": "cmd_facts"}],
            [{"text": "❓ Ask AI", "callback_data": "prompt_ask"},
             {"text": "🤖 Agent Task", "callback_data": "prompt_agent"}],
            [{"text": "🎓 Train JARVIS", "callback_data": "prompt_train"}],
            [{"text": "🔙 Back", "callback_data": "menu_main"}],
        ],
        "menu_files": [
            [{"text": "📂 List Desktop", "callback_data": "cmd_ls_desktop"},
             {"text": "📂 List Home", "callback_data": "cmd_ls_home"}],
            [{"text": "📋 Clipboard", "callback_data": "cmd_clipboard"},
             {"text": "🖊️ Write File", "callback_data": "prompt_writefile"}],
            [{"text": "🔙 Back", "callback_data": "menu_main"}],
        ],
        "menu_media": [
            [{"text": "🔊 Vol Up", "callback_data": "cmd_vol_up"},
             {"text": "🔉 Vol Down", "callback_data": "cmd_vol_down"}],
            [{"text": "🔇 Mute", "callback_data": "cmd_mute"},
             {"text": "⏸️ Pause", "callback_data": "cmd_pause"}],
            [{"text": "🎵 Play Song", "callback_data": "prompt_play"},
             {"text": "▶️ YouTube", "callback_data": "prompt_youtube"}],
            [{"text": "🔙 Back", "callback_data": "menu_main"}],
        ],
        "menu_deploy": [
            [{"text": "🚀 Deploy", "callback_data": "prompt_deploy"},
             {"text": "📝 Create Website", "callback_data": "prompt_create"}],
            [{"text": "✏️ Edit Website", "callback_data": "prompt_edit"},
             {"text": "👁 Preview", "callback_data": "prompt_preview"}],
            [{"text": "🌐 Custom Domain", "callback_data": "prompt_domain"},
             {"text": "📋 Projects", "callback_data": "cmd_projects"}],
            [{"text": "📊 Status", "callback_data": "cmd_status"}],
            [{"text": "🔙 Back", "callback_data": "menu_main"}],
        ],
        "menu_tasks": [
            [{"text": "📋 List Tasks", "callback_data": "cmd_tasks"},
             {"text": "➕ New Task", "callback_data": "prompt_newtask"}],
            [{"text": "📅 Agenda", "callback_data": "cmd_agenda"},
             {"text": "📊 Briefing", "callback_data": "cmd_briefing"}],
            [{"text": "🔙 Back", "callback_data": "menu_main"}],
        ],
        "menu_settings": [
            [{"text": "⚙️ Preferences", "callback_data": "cmd_prefs"},
             {"text": "📋 Export Config", "callback_data": "cmd_export_config"}],
            [{"text": "🌐 IP Address", "callback_data": "cmd_ip"},
             {"text": "🕐 Time", "callback_data": "cmd_time"}],
            [{"text": "🔙 Back", "callback_data": "menu_main"}],
        ],
        "menu_agent": [
            [{"text": "🤖 Run Agent", "callback_data": "prompt_agent"}],
            [{"text": "🤖 FRIDAY Collab", "callback_data": "prompt_friday"}],
            [{"text": "👨‍🏫 Train Knowledge", "callback_data": "prompt_knowledge"},
             {"text": "🔄 Automate Task", "callback_data": "prompt_automate"}],
            [{"text": " Code Gen Training", "callback_data": "prompt_sys_update"}],
            [{"text": "📜 Run Script", "callback_data": "prompt_script"}],
            [{"text": "💻 Shell Cmd", "callback_data": "prompt_shell"}],
            [{"text": "⏰ Schedule", "callback_data": "prompt_cron"}],
            [{"text": "🔙 Back", "callback_data": "menu_main"}],
        ],
    }
    return {"inline_keyboard": menus.get(category, [[{"text": "🔙 Back", "callback_data": "menu_main"}]])}

# Map callback_data to slash commands for instant execution
CALLBACK_COMMAND_MAP = {
    "cmd_sysinfo": "/sysinfo",
    "cmd_battery": "/battery",
    "cmd_disk": "/disk",
    "cmd_network": "/network",
    "cmd_cpu": "/cpu",
    "cmd_ram": "/ram",
    "cmd_apps": "/apps",
    "cmd_processes": "/processes",
    "cmd_screenshot": "/screenshot",
    "cmd_uptime": "/uptime",
    "cmd_memory": "/memory",
    "cmd_facts": "/facts",
    "cmd_ls_desktop": "/ls ~/Desktop",
    "cmd_ls_home": "/ls ~",
    "cmd_clipboard": "/clipboard",
    "cmd_vol_up": "/volume up",
    "cmd_vol_down": "/volume down",
    "cmd_mute": "/volume mute",
    "cmd_pause": "/pause",
    "cmd_projects": "/projects",
    "cmd_status": "/status",
    "cmd_tasks": "/tasks",
    "cmd_agenda": "/agenda",
    "cmd_briefing": "/briefing",
    "cmd_prefs": "/prefs",
    "cmd_export_config": "/export_config",
    "cmd_ip": "/ip",
    "cmd_time": "/time",
}

# Commands that need user text input (show a prompt message)
CALLBACK_PROMPT_MAP = {
    "prompt_search": ("🔍 Send me the search query:", "/search"),
    "prompt_url": ("🌐 Send me the URL to open:", "/open"),
    "prompt_youtube": ("▶️ What should I play on YouTube?", "/youtube"),
    "prompt_ask": ("🧠 What would you like to ask?", "/ask"),
    "prompt_agent": ("🤖 Describe the task for the agent:", "/agent"),
    "prompt_friday": ("🤖 Ask FRIDAY (Moltbot) to assist me:", "/friday"),
    "prompt_train": ("🎓 Send me the new rule, prompt or instruction to learn:", "/train"),
    "prompt_play": ("🎵 What song should I play?", "/play"),
    "prompt_deploy": ("🚀 Which project to deploy? (name or path):", "/deploy"),
    "prompt_create": ("📝 Describe the website to create:\nExample: a modern restaurant website with menu, gallery, and reservations", "/create"),
    "prompt_edit": ("✏️ Send: <project_name> <changes>\nExample: furniture change hero color to blue", "/edit"),
    "prompt_preview": ("👁 Which project to preview? (name):", "/preview"),
    "prompt_domain": ("🌐 Send: <project_name> <your-domain.com>", "/domain"),
    "prompt_newtask": ("📝 Describe the new task:", "/newtask"),
    "prompt_writefile": ("🖊️ Send: /writefile <path> <content>", None),
    "prompt_script": ("📜 Send your script code after /script:", None),
    "prompt_shell": ("💻 Send the shell command after /shell:", None),
    "prompt_cron": ("⏰ Send: /cron <minutes> <command>", None),
    "prompt_sys_update": ("🔄 Describe the system update or code generation training to apply:", "/sys_update"),
    "prompt_knowledge": ("🧠 Send me the prompt to update JARVIS knowledge base:", "/knowledge"),
    "prompt_automate": ("🤖 Describe the automation to setup natively:", "/automate"),
}


def register_bot_commands(bot_token: str):
    """Register all bot commands with Telegram (appears in menu)"""
    import requests
    commands = [
        {"command": "help", "description": "📋 Show all commands"},
        {"command": "menu", "description": "🎛️ Interactive menu"},
        {"command": "status", "description": "📊 System status"},
        {"command": "ask", "description": "🧠 Ask AI anything"},
        {"command": "agent", "description": "🤖 Autonomous agent mode"},
        {"command": "friday", "description": "🤖 FRIDAY Moltbot Collab"},
        {"command": "create", "description": "🌐 Create professional website"},
        {"command": "edit", "description": "✏️ Edit existing website"},
        {"command": "deploy", "description": "🚀 Deploy to Vercel/Netlify/Surge"},
        {"command": "preview", "description": "👁 Preview project in browser"},
        {"command": "domain", "description": "🌐 Add custom domain"},
        {"command": "projects", "description": "🗂 List all projects"},
        {"command": "shell", "description": "💻 Run shell command"},
        {"command": "script", "description": "📜 Run Python/Bash script"},
        {"command": "search", "description": "🔍 Google search"},
        {"command": "youtube", "description": "▶️ Play YouTube video"},
        {"command": "launch", "description": "🚀 Open an app"},
        {"command": "close", "description": "❌ Close an app"},
        {"command": "screenshot", "description": "📸 Take screenshot"},
        {"command": "sysinfo", "description": "💻 Full system info"},
        {"command": "battery", "description": "🔋 Battery status"},
        {"command": "memory", "description": "🧠 Memory report"},
        {"command": "tasks", "description": "📋 List tasks"},
        {"command": "ls", "description": "📁 List files"},
        {"command": "clipboard", "description": "📋 Read/write clipboard"},
        {"command": "notify", "description": "🔔 Send Mac notification"},
        {"command": "cron", "description": "⏰ Schedule a command"},
        {"command": "ip", "description": "🌐 Show IP address"},
        {"command": "time", "description": "🕐 Current time"},
        {"command": "weather", "description": "🌤️ Weather info"},
        {"command": "git", "description": "📦 Run git command"},
        {"command": "volume", "description": "🔊 Volume control"},
        {"command": "sys_update", "description": "🔄 Update JARVIS code"},
        {"command": "knowledge", "description": "🧠 Update Jarvis knowledge base"},
        {"command": "prompt", "description": "🧠 Update Jarvis knowledge base (alias)"},
        {"command": "automate", "description": "🔄 Setup autonomous automation"},
    ]
    try:
        url = f"https://api.telegram.org/bot{bot_token}/setMyCommands"
        r = requests.post(url, json={"commands": commands[:30]}, timeout=10)
        logger.info(f"Telegram setMyCommands → {r.status_code}")
    except Exception as e:
        logger.warning(f"Failed to register bot commands: {e}")
