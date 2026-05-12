"""
Advanced Telegram Bot Controller for JARVIS
============================================
Full bidirectional Telegram integration with:
- Rich message formatting (Markdown, HTML)
- Inline keyboard support
- Command routing (/start, /help, /status, /run, etc.)
- File/photo/document sending
- Action result forwarding
- Status monitoring
- Authorized user management
"""

import time
import json
import requests
import threading
import traceback
import os
import subprocess
import speech_recognition as sr
from typing import Dict, Any, Optional, List, Callable
from datetime import datetime
from utils.logger import get_logger
from config.settings import Settings

logger = get_logger(__name__)
settings = Settings()


class TelegramBot:
    """Advanced Telegram Bot for JARVIS — Full bidirectional control"""
    
    HELP_TEXT = """🤖 *JARVIS AGI Agent Commands*

*System Control:*
• `/run <command>` — Execute any JARVIS command
• `/status` — Show system status
• `/help` — Show this help message
• `/history` — Recent command history

*Browser Control:*
• `/search <query>` — Google search
• `/youtube <query>` — YouTube search/play
• `/open <url>` — Open a URL
• `/scroll <up/down>` — Scroll page
• `/click <text>` — Click element by text

*App Control:*
• `/launch <app>` — Open an application
• `/close <app>` — Close an application

*AGI Memory:*
• `/memory` — Show memory report
• `/remember <fact>` — Remember a fact
• `/recall <topic>` — Recall memories
• `/facts` — Show all known facts

*Tasks:*
• `/task <description>` — Add a new task
• `/tasks` — Show active tasks
• `/done <id>` — Complete a task

*System Intelligence:*
• `/sysinfo` — Full Mac system report
• `/cpu` — CPU info
• `/ram` — Memory usage
• `/disk` — Storage info
• `/battery` — Battery status
• `/network` — Network info
• `/wifi` — WiFi details
• `/processes` — Top processes

*App/Website Creation:*
• `/create <description>` — Create an app/website
• `/projects` — List created projects

*Media & Communication:*
• `/play <song>` — Play on YouTube
• `/whatsapp <contact> <message>` — Send WhatsApp
• `/screenshot` — Take a screenshot

*Advanced:*
• `/plan <complex task>` — Execute multi-step task
• `/stop` — Stop current operation

*Power Control:*
• `/on` / `/wake` — Turn JARVIS active
• `/off` / `/standby` — Put JARVIS in standby

Just send any text to execute it as a command!"""

    def __init__(self, process_callback: Callable, agent_engine=None, jarvis_ref=None):
        self.bot_token = settings.TELEGRAM_BOT_TOKEN
        self.chat_id = settings.TELEGRAM_CHAT_ID
        self.process_callback = process_callback
        self.agent_engine = agent_engine
        self.jarvis = jarvis_ref
        self.last_update_id = 0
        self.running = False
        self.thread = None
        self.command_history = []
        self.max_history = 50
        self.authorized_ids = set()
        
        if self.chat_id:
            self.authorized_ids.add(str(self.chat_id))
        
        # Stats
        self.commands_processed = 0
        self.start_time = datetime.now()
        
        if self.bot_token and self.chat_id:
            logger.info("✓ Advanced Telegram Bot initialized")
        else:
            logger.warning("⚠ Telegram Bot: Missing token or chat ID")

    def start(self):
        """Start the Telegram bot listener"""
        if not self.bot_token or not self.chat_id:
            logger.warning("Telegram Bot: Missing credentials, skipping start")
            return

        if self.running:
            return

        # Purge stale sessions to prevent 409 Conflict
        self._purge_stale_session()

        self.running = True
        self.thread = threading.Thread(target=self._polling_loop, daemon=True)
        self.thread.start()
        logger.info("✓ Telegram Bot started — listening for commands")
        
        # Send startup notification
        self._send_message(
            self.chat_id,
            "🟢 *JARVIS is Online*\n\n"
            "I'm ready to receive your commands, Boss.\n"
            "Send /help for available commands.",
            parse_mode="Markdown"
        )

    def stop(self):
        """Stop the bot"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=3)
        
        # Send shutdown notification
        try:
            self._send_message(
                self.chat_id,
                "🔴 *JARVIS going offline*\nGoodbye, Boss.",
                parse_mode="Markdown"
            )
        except Exception:
            pass

    def _purge_stale_session(self):
        """Purge any stale Telegram polling session to avoid 409 Conflict errors.
        
        This deletes any webhook and flushes pending updates before starting
        a new long-polling session. Without this, a previous JARVIS instance
        may still be holding the polling lock.
        """
        try:
            # Step 1: Remove any webhook (forces long-polling mode)
            url = f"https://api.telegram.org/bot{self.bot_token}/deleteWebhook"
            requests.post(url, json={"drop_pending_updates": True}, timeout=5)
            logger.info("🧹 Telegram: Webhook cleared + pending updates dropped")
            
            # Step 2: Flush remaining updates by reading with offset=-1
            url = f"https://api.telegram.org/bot{self.bot_token}/getUpdates"
            resp = requests.get(url, params={"offset": -1, "timeout": 1}, timeout=5)
            if resp.status_code == 200:
                data = resp.json()
                results = data.get("result", [])
                if results:
                    # Set our offset to the latest update + 1
                    self.last_update_id = results[-1]["update_id"]
                    logger.info(f"🧹 Telegram: Flushed stale updates, offset set to {self.last_update_id}")
        except Exception as e:
            logger.warning(f"Telegram purge warning (non-fatal): {e}")

    def _polling_loop(self):
        """Long-polling loop for Telegram updates"""
        consecutive_errors = 0
        while self.running:
            try:
                url = f"https://api.telegram.org/bot{self.bot_token}/getUpdates"
                params = {
                    "offset": self.last_update_id + 1,
                    "timeout": 30,
                    "allowed_updates": ["message", "callback_query"]
                }
                
                response = requests.get(url, params=params, timeout=35)
                if response.status_code == 200:
                    consecutive_errors = 0
                    data = response.json()
                    if data.get("ok"):
                        for update in data.get("result", []):
                            self.last_update_id = update["update_id"]
                            self._process_update(update)
                elif response.status_code == 409:
                    # 409 Conflict: Another instance is polling. Purge and retry quickly.
                    logger.warning("⚠️ Telegram 409 Conflict — another instance detected. Purging session...")
                    self._purge_stale_session()
                    consecutive_errors += 1
                    time.sleep(min(2 ** consecutive_errors, 30))
                    continue
                else:
                    logger.error(f"Telegram API Error: {response.status_code}")
                    consecutive_errors += 1

                time.sleep(max(1, int(getattr(settings, 'TELEGRAM_POLLING_INTERVAL', 2))))
                
            except requests.exceptions.Timeout:
                continue  # Normal for long-polling
            except Exception as e:
                logger.error(f"Telegram polling error: {e}")
                consecutive_errors += 1
                time.sleep(min(5 * consecutive_errors, 30))

    def _process_update(self, update: Dict):
        """Process a single Telegram update"""
        try:
            # Handle callback queries (inline keyboard)
            if "callback_query" in update:
                self._handle_callback(update["callback_query"])
                return

            message = update.get("message", {})
            chat_id = str(message.get("chat", {}).get("id", ""))
            from_info = message.get("from", {})
            from_id = str(from_info.get("id", ""))
            username = from_info.get("username", "Unknown")

            # Handle Voice/Audio
            if "voice" in message or "audio" in message:
                self._handle_voice(message, chat_id, from_id, username)
                return

            text = message.get("text", "")
            if not text:
                return

            # Registration protocol
            if text.startswith("/register"):
                self._handle_register(text, chat_id, from_id, username)
                return

            # Authorization check
            if from_id not in self.authorized_ids:
                logger.warning(f"⚠️ Unauthorized: {username} ({from_id})")
                self._send_message(
                    chat_id,
                    "⛔ *Unauthorized*\n\nYou are not authorized to control JARVIS.\n"
                    "Use `/register <key>` to authenticate.",
                    parse_mode="Markdown"
                )
                return

            logger.info(f"📱 Telegram from @{username}: {text}")
            
            # Route command
            if text.startswith("/"):
                self._handle_slash_command(text, chat_id, username)
            else:
                self._handle_natural_command(text, chat_id, username)

        except Exception as e:
            logger.error(f"Update processing error: {e}")

    def _handle_voice(self, message: Dict, chat_id: str, from_id: str, username: str):
        """Handle incoming voice messages"""
        # Authorization check
        if from_id not in self.authorized_ids:
            self._send_message(chat_id, "⛔ Unauthorized.")
            return

        self._send_message(chat_id, "🎤 _Transcribing voice..._", parse_mode="Markdown")
        
        try:
            voice = message.get("voice") or message.get("audio")
            file_id = voice.get("file_id")
            
            # Get file info
            url = f"https://api.telegram.org/bot{self.bot_token}/getFile?file_id={file_id}"
            res = requests.get(url).json()
            if not res.get("ok"):
                self._send_message(chat_id, "❌ Could not retrieve voice file info.")
                return
                
            file_path = res.get("result", {}).get("file_path")
            download_url = f"https://api.telegram.org/file/bot{self.bot_token}/{file_path}"
            
            # Download file
            os.makedirs("tmp", exist_ok=True)
            local_ogg = f"tmp/voice_{file_id}.ogg"
            local_wav = f"tmp/voice_{file_id}.wav"
            
            voice_data = requests.get(download_url).content
            with open(local_ogg, "wb") as f:
                f.write(voice_data)
                
            # Convert to WAV using ffmpeg (speech_recognition requires wav/aiff/flac)
            subprocess.run(["ffmpeg", "-y", "-i", local_ogg, local_wav], 
                           check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            
            # Transcribe
            recognizer = sr.Recognizer()
            with sr.AudioFile(local_wav) as source:
                audio_data = recognizer.record(source)
                try:
                    text = recognizer.recognize_google(audio_data)
                    logger.info(f"🎤 Voice transcribed: {text}")
                    self._send_message(chat_id, f"🗣 *You said:* _{text}_", parse_mode="Markdown")
                    self._execute_command(text, chat_id, username)
                except sr.UnknownValueError:
                    self._send_message(chat_id, "🤷 Sorry, I couldn't understand that audio.")
                except sr.RequestError as e:
                    self._send_message(chat_id, f"❌ Transcription service error: {e}")
            
            # Cleanup
            if os.path.exists(local_ogg): os.remove(local_ogg)
            if os.path.exists(local_wav): os.remove(local_wav)
            
        except Exception as e:
            logger.error(f"Voice processing error: {e}")
            self._send_message(chat_id, f"❌ Voice error: {str(e)}")

    def _handle_register(self, text: str, chat_id: str, from_id: str, username: str):
        """Handle user registration"""
        parts = text.split()
        if len(parts) > 1 and parts[1].lower() == "fsferdows":
            self.authorized_ids.add(from_id)
            logger.info(f"✅ Authorized: @{username} ({from_id})")
            self._send_message(
                chat_id,
                f"✅ *Welcome, Boss!*\n\n"
                f"@{username} has been authorized to control JARVIS.\n"
                f"Send /help to see available commands.",
                parse_mode="Markdown"
            )
        else:
            self._send_message(chat_id, "❌ Invalid registration key.")

    def _handle_slash_command(self, text: str, chat_id: str, username: str):
        """Handle slash commands"""
        parts = text.strip().split(maxsplit=1)
        cmd = parts[0].lower()
        args = parts[1] if len(parts) > 1 else ""

        handlers = {
            "/start": lambda: self._cmd_start(chat_id, username),
            "/help": lambda: self._send_message(chat_id, self.HELP_TEXT, parse_mode="Markdown"),
            "/status": lambda: self._cmd_status(chat_id),
            "/history": lambda: self._cmd_history(chat_id),
            "/run": lambda: self._execute_command(args, chat_id, username) if args else self._send_message(chat_id, "Usage: /run <command>"),
            "/search": lambda: self._execute_command(f"search {args}", chat_id, username) if args else self._send_message(chat_id, "Usage: /search <query>"),
            "/youtube": lambda: self._execute_command(f"play {args} on youtube", chat_id, username) if args else self._send_message(chat_id, "Usage: /youtube <query>"),
            "/open": lambda: self._execute_command(f"go to {args}", chat_id, username) if args else self._send_message(chat_id, "Usage: /open <url>"),
            "/launch": lambda: self._execute_command(f"open {args}", chat_id, username) if args else self._send_message(chat_id, "Usage: /launch <app>"),
            "/close": lambda: self._execute_command(f"close {args}", chat_id, username) if args else self._send_message(chat_id, "Usage: /close <app>"),
            "/scroll": lambda: self._execute_command(f"scroll {args or 'down'}", chat_id, username),
            "/click": lambda: self._execute_command(f"click {args}", chat_id, username) if args else self._send_message(chat_id, "Usage: /click <text>"),
            "/play": lambda: self._execute_command(f"play {args}", chat_id, username) if args else self._send_message(chat_id, "Usage: /play <song>"),
            "/screenshot": lambda: self._execute_command("take a screenshot", chat_id, username),
            "/stop": lambda: self._execute_command("stop", chat_id, username),
            "/plan": lambda: self._cmd_plan(args, chat_id, username) if args else self._send_message(chat_id, "Usage: /plan <complex task>"),
            "/on": lambda: self._cmd_power(True, chat_id),
            "/off": lambda: self._cmd_power(False, chat_id),
            "/wake": lambda: self._cmd_power(True, chat_id),
            "/standby": lambda: self._cmd_power(False, chat_id),
            # AGI Memory Commands
            "/memory": lambda: self._cmd_memory(chat_id),
            "/remember": lambda: self._cmd_remember(args, chat_id) if args else self._send_message(chat_id, "Usage: /remember <fact>"),
            "/recall": lambda: self._cmd_recall(args, chat_id) if args else self._send_message(chat_id, "Usage: /recall <topic>"),
            "/facts": lambda: self._cmd_facts(chat_id),
            # Task Management
            "/task": lambda: self._cmd_add_task(args, chat_id) if args else self._send_message(chat_id, "Usage: /task <description>"),
            "/tasks": lambda: self._cmd_list_tasks(chat_id),
            "/done": lambda: self._cmd_complete_task(args, chat_id) if args else self._send_message(chat_id, "Usage: /done <task_id>"),
            # System Intelligence
            "/sysinfo": lambda: self._execute_command("system info", chat_id, username),
            "/cpu": lambda: self._execute_command("cpu info", chat_id, username),
            "/ram": lambda: self._execute_command("ram info", chat_id, username),
            "/disk": lambda: self._execute_command("disk info", chat_id, username),
            "/battery": lambda: self._execute_command("battery info", chat_id, username),
            "/network": lambda: self._execute_command("network info", chat_id, username),
            "/wifi": lambda: self._execute_command("wifi info", chat_id, username),
            "/processes": lambda: self._execute_command("running processes", chat_id, username),
            # App/Website Creation
            "/create": lambda: self._cmd_create_app(args, chat_id, username) if args else self._send_message(chat_id, "Usage: /create <app description>"),
            "/projects": lambda: self._cmd_list_projects(chat_id),
        }

        handler = handlers.get(cmd)
        if handler:
            handler()
        else:
            # Unknown command — treat as regular text
            self._handle_natural_command(text, chat_id, username)

    def _handle_natural_command(self, text: str, chat_id: str, username: str):
        """Handle natural language commands"""
        self._send_message(chat_id, f"⚙️ Processing: _{text}_", parse_mode="Markdown")
        self._execute_command(text, chat_id, username)

    def _execute_command(self, command: str, chat_id: str, username: str):
        """Execute a command and send the result back"""
        try:
            self.commands_processed += 1
            start = time.time()
            
            # Process through JARVIS brain
            response = self.process_callback(command)
            
            elapsed = time.time() - start
            
            # Format response
            message = response.get("message", "Command processed.")
            actions = response.get("actions", [])
            reasoning = response.get("reasoning") or response.get("thought")
            
            reply = f"🤖 *JARVIS Response:*\n\n{message}"
            
            if reasoning:
                reply += f"\n\n🧠 *Thought Process:*\n_{reasoning}_"
                
            if actions:
                action_summary = "\n".join(
                    f"  • `{a.get('type', 'unknown')}`" 
                    for a in actions[:5]
                )
                reply += f"\n\n📋 *Actions Executed:*\n{action_summary}"
            
            reply += f"\n\n⏱ _{elapsed:.2f}s_"

            # Execute actions in the host system if jarvis reference is available
            if actions and self.jarvis:
                logger.info(f"Executing {len(actions)} actions on host machine from Telegram command")
                # Run execution in a separate thread to avoid blocking the bot or causing delays
                execution_thread = threading.Thread(
                    target=self.jarvis._execute_actions, 
                    args=(actions,), 
                    daemon=True
                )
                execution_thread.start()
            
            self._send_message(chat_id, reply, parse_mode="Markdown")
            
            # Record in history
            self.command_history.append({
                "command": command,
                "response": message,
                "user": username,
                "time": datetime.now().isoformat(),
                "elapsed": elapsed
            })
            if len(self.command_history) > self.max_history:
                self.command_history.pop(0)
                
        except Exception as e:
            logger.error(f"Command execution error: {e}")
            self._send_message(
                chat_id,
                f"❌ *Error:*\n`{str(e)}`",
                parse_mode="Markdown"
            )

    def _cmd_start(self, chat_id: str, username: str):
        """Handle /start command"""
        keyboard = {
            "inline_keyboard": [
                [
                    {"text": "📊 Status", "callback_data": "cmd_status"},
                    {"text": "❓ Help", "callback_data": "cmd_help"}
                ],
                [
                    {"text": "🔍 Search", "callback_data": "cmd_search"},
                    {"text": "🎬 YouTube", "callback_data": "cmd_youtube"}
                ],
                [
                    {"text": "📱 Screenshot", "callback_data": "cmd_screenshot"},
                    {"text": "📜 History", "callback_data": "cmd_history"}
                ]
            ]
        }
        
        self._send_message(
            chat_id,
            f"🤖 *Welcome to JARVIS, @{username}!*\n\n"
            f"I am your Agentic AI Assistant.\n"
            f"Send any command or use the buttons below:",
            parse_mode="Markdown",
            reply_markup=keyboard
        )

    def _cmd_status(self, chat_id: str):
        """Handle /status command"""
        uptime = datetime.now() - self.start_time
        hours, remainder = divmod(int(uptime.total_seconds()), 3600)
        minutes, seconds = divmod(remainder, 60)
        
        is_active = getattr(self.jarvis, 'is_active', True)
        power_status = "⚡ *Active*" if is_active else "💤 *Standby*"
        
        status = (
            f"📊 *JARVIS System Status*\n\n"
            f"🌀 *Power State:* {power_status}\n"
            f"🟢 *Bot status:* Online\n"
            f"⏱ *Uptime:* {hours}h {minutes}m {seconds}s\n"
            f"📝 *Commands Processed:* {self.commands_processed}\n"
            f"🧠 *LLM Backend:* `{getattr(settings, 'LLM_BACKEND', 'ollama')}`\n"
            f"🎤 *Voice Mode:* {'Text' if getattr(settings, 'TEXT_ONLY_MODE', False) else 'Voice'}\n"
            f"🔊 *Speech Output:* {'Enabled' if getattr(settings, 'SPEECH_OUTPUT_ENABLED', True) else 'Disabled'}\n"
        )
        
        self._send_message(chat_id, status, parse_mode="Markdown")

    def _cmd_power(self, state: bool, chat_id: str):
        """Handle power toggle commands (/on, /off)"""
        if not self.jarvis:
            self._send_message(chat_id, "❌ Error: JARVIS reference not found.")
            return
            
        self.jarvis.toggle_power(state)
        status = "ONLINE" if state else "STANDBY"
        icon = "⚡" if state else "💤"
        self._send_message(chat_id, f"{icon} *System State:* JARVIS is now in {status} mode.")

    def _cmd_history(self, chat_id: str):
        """Handle /history command"""
        if not self.command_history:
            self._send_message(chat_id, "📜 No command history yet.")
            return
        
        history_text = "📜 *Recent Commands:*\n\n"
        for i, entry in enumerate(reversed(self.command_history[-10:]), 1):
            cmd = entry["command"][:40]
            resp = entry["response"][:50]
            elapsed = entry.get("elapsed", 0)
            history_text += f"{i}. `{cmd}` → {resp} _{elapsed:.1f}s_\n"
        
        self._send_message(chat_id, history_text, parse_mode="Markdown")

    def _cmd_plan(self, task: str, chat_id: str, username: str):
        """Handle /plan command for complex multi-step tasks"""
        if not self.agent_engine:
            self._send_message(
                chat_id,
                "⚠️ Agent Engine not available. Using standard execution.",
                parse_mode="Markdown"
            )
            self._execute_command(task, chat_id, username)
            return

        self._send_message(
            chat_id,
            f"🧠 *Planning:* _{task}_\n\nBreaking into steps...",
            parse_mode="Markdown"
        )

        # Create and execute plan
        plan = self.agent_engine.create_plan(task)
        
        if not plan.steps:
            self._send_message(chat_id, "❌ Could not create a plan for this task.")
            return

        # Show the plan
        steps_text = "\n".join(
            f"  {s.step_id}. {s.description}" for s in plan.steps
        )
        self._send_message(
            chat_id,
            f"📋 *Execution Plan:*\n\n{steps_text}\n\n⚙️ Executing...",
            parse_mode="Markdown"
        )

        # Execute
        result = self.agent_engine.execute_plan(plan)
        
        # Report results
        status_emoji = "✅" if result["success"] else "❌"
        plan_data = result.get("plan", {})
        summary = plan_data.get("summary", "Unknown")
        
        reply = f"{status_emoji} *Plan Result:*\n\n{result.get('message', 'Done')}\n\n📊 {summary}"
        self._send_message(chat_id, reply, parse_mode="Markdown")

    def _handle_callback(self, callback: Dict):
        """Handle inline keyboard callbacks"""
        chat_id = str(callback.get("message", {}).get("chat", {}).get("id", ""))
        data = callback.get("data", "")
        callback_id = callback.get("id", "")
        from_info = callback.get("from", {})
        username = from_info.get("username", "Unknown")

        # Answer the callback query
        self._answer_callback(callback_id)

        # Route callback
        callback_map = {
            "cmd_status": lambda: self._cmd_status(chat_id),
            "cmd_help": lambda: self._send_message(chat_id, self.HELP_TEXT, parse_mode="Markdown"),
            "cmd_search": lambda: self._send_message(chat_id, "🔍 Send: `/search <query>`", parse_mode="Markdown"),
            "cmd_youtube": lambda: self._send_message(chat_id, "🎬 Send: `/youtube <query>`", parse_mode="Markdown"),
            "cmd_screenshot": lambda: self._execute_command("take a screenshot", chat_id, username),
            "cmd_history": lambda: self._cmd_history(chat_id),
        }

        handler = callback_map.get(data)
        if handler:
            handler()

    def _send_message(self, chat_id: str, text: str, parse_mode: str = None,
                     reply_markup: Dict = None):
        """Send a message to Telegram"""
        try:
            url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
            payload = {
                "chat_id": chat_id,
                "text": text
            }
            if parse_mode:
                payload["parse_mode"] = parse_mode
            if reply_markup:
                payload["reply_markup"] = json.dumps(reply_markup)

            response = requests.post(url, json=payload, timeout=10)
            
            if response.status_code != 200:
                # If Markdown fails, retry without parse mode
                if parse_mode:
                    payload.pop("parse_mode", None)
                    requests.post(url, json=payload, timeout=10)
                    
        except Exception as e:
            logger.error(f"Telegram send error: {e}")

    def _answer_callback(self, callback_id: str):
        """Answer a callback query"""
        try:
            url = f"https://api.telegram.org/bot{self.bot_token}/answerCallbackQuery"
            requests.post(url, json={"callback_query_id": callback_id}, timeout=5)
        except Exception:
            pass

    def send_notification(self, text: str, parse_mode: str = "Markdown"):
        """Send a notification to the boss (can be called from anywhere in JARVIS)"""
        if self.chat_id:
            self._send_message(str(self.chat_id), text, parse_mode)

    def send_photo(self, photo_path: str, caption: str = ""):
        """Send a photo to Telegram"""
        try:
            url = f"https://api.telegram.org/bot{self.bot_token}/sendPhoto"
            with open(photo_path, 'rb') as photo:
                files = {"photo": photo}
                data = {"chat_id": self.chat_id, "caption": caption}
                requests.post(url, data=data, files=files, timeout=30)
        except Exception as e:
            logger.error(f"Telegram photo send error: {e}")

    def send_document(self, doc_path: str, caption: str = ""):
        """Send a document to Telegram"""
        try:
            url = f"https://api.telegram.org/bot{self.bot_token}/sendDocument"
            with open(doc_path, 'rb') as doc:
                files = {"document": doc}
                data = {"chat_id": self.chat_id, "caption": caption}
                requests.post(url, data=data, files=files, timeout=30)
        except Exception as e:
            logger.error(f"Telegram document send error: {e}")

    # ═══════════════════════════════════════════════════════════════════════
    #  AGI MEMORY COMMANDS (New)
    # ═══════════════════════════════════════════════════════════════════════

    def _get_brain(self):
        """Get reference to JARVIS brain for memory access"""
        if self.jarvis and hasattr(self.jarvis, 'brain'):
            return self.jarvis.brain
        return None

    def _cmd_memory(self, chat_id: str):
        """Show memory report"""
        brain = self._get_brain()
        if not brain or not hasattr(brain, 'persistent_memory'):
            self._send_message(chat_id, "Memory system not available.")
            return
        
        report = brain.persistent_memory.get_memory_report()
        self._send_message(
            chat_id,
            f"🧠 *JARVIS Memory Report*\n\n```\n{report}\n```",
            parse_mode="Markdown"
        )

    def _cmd_remember(self, fact: str, chat_id: str):
        """Remember a fact"""
        brain = self._get_brain()
        if not brain or not hasattr(brain, 'persistent_memory'):
            self._send_message(chat_id, "Memory system not available.")
            return
        
        import re
        # Parse "X is Y" format
        is_match = re.match(r'(.+?)\s+is\s+(.+)', fact)
        if is_match:
            key = is_match.group(1).strip()
            value = is_match.group(2).strip()
            brain.persistent_memory.remember_fact(key, value)
            msg = f"Remembered: *{key}* = _{value}_"
        else:
            brain.persistent_memory.remember_fact(
                f"fact_{len(brain.persistent_memory.facts)+1}", fact
            )
            msg = f"Remembered: _{fact}_"
        
        self._send_message(chat_id, f"📝 {msg}", parse_mode="Markdown")

    def _cmd_recall(self, query: str, chat_id: str):
        """Recall memories about a topic"""
        brain = self._get_brain()
        if not brain or not hasattr(brain, 'persistent_memory'):
            self._send_message(chat_id, "Memory system not available.")
            return
        
        facts = brain.persistent_memory.search_facts(query)
        convos = brain.persistent_memory.search_conversations(query, limit=3)
        
        parts = []
        if facts:
            parts.append("*Known Facts:*")
            for key, val in facts[:5]:
                parts.append(f"  • {key}: {val}")
        
        if convos:
            parts.append("\n*Related Conversations:*")
            for c in convos:
                parts.append(f"  💬 You: {c['user'][:50]}")
                parts.append(f"     JARVIS: {c['assistant'][:50]}")
        
        if parts:
            self._send_message(
                chat_id,
                f"🔍 *Recall: {query}*\n\n" + "\n".join(parts),
                parse_mode="Markdown"
            )
        else:
            self._send_message(chat_id, f"No memories found for '{query}'.")

    def _cmd_facts(self, chat_id: str):
        """Show all known facts"""
        brain = self._get_brain()
        if not brain or not hasattr(brain, 'persistent_memory'):
            self._send_message(chat_id, "Memory system not available.")
            return
        
        facts = brain.persistent_memory.get_all_facts()
        if facts:
            lines = [f"  • *{k}*: {v}" for k, v in list(facts.items())[:20]]
            self._send_message(
                chat_id,
                f"📋 *Known Facts ({len(facts)} total):*\n\n" + "\n".join(lines),
                parse_mode="Markdown"
            )
        else:
            self._send_message(chat_id, "No facts stored yet. Use /remember to teach me!")

    # ═══════════════════════════════════════════════════════════════════════
    #  TASK MANAGEMENT COMMANDS (New)
    # ═══════════════════════════════════════════════════════════════════════

    def _cmd_add_task(self, description: str, chat_id: str):
        """Add a new task"""
        brain = self._get_brain()
        if not brain or not hasattr(brain, 'persistent_memory'):
            self._send_message(chat_id, "Memory system not available.")
            return
        
        task = brain.persistent_memory.add_task(description)
        self._send_message(
            chat_id,
            f"✅ Task added:\n  *#{task['id']}* — {description}",
            parse_mode="Markdown"
        )

    def _cmd_list_tasks(self, chat_id: str):
        """List active tasks"""
        brain = self._get_brain()
        if not brain or not hasattr(brain, 'persistent_memory'):
            self._send_message(chat_id, "Memory system not available.")
            return
        
        tasks = brain.persistent_memory.get_active_tasks()
        if tasks:
            lines = [f"  {t['id']}. {t['description']} ({t['priority']})" for t in tasks]
            self._send_message(
                chat_id,
                f"📋 *Active Tasks ({len(tasks)}):*\n\n" + "\n".join(lines),
                parse_mode="Markdown"
            )
        else:
            self._send_message(chat_id, "No active tasks. You're all clear, Boss! 🎯")

    def _cmd_complete_task(self, task_id_str: str, chat_id: str):
        """Complete a task"""
        brain = self._get_brain()
        if not brain or not hasattr(brain, 'persistent_memory'):
            self._send_message(chat_id, "Memory system not available.")
            return
        
        try:
            task_id = int(task_id_str.strip())
            if brain.persistent_memory.complete_task(task_id):
                self._send_message(chat_id, f"✅ Task #{task_id} marked as complete!")
            else:
                self._send_message(chat_id, f"Task #{task_id} not found.")
        except ValueError:
            self._send_message(chat_id, "Please provide a valid task ID number.")

    # ═══════════════════════════════════════════════════════════════════════
    #  APP CREATION & PROJECT MANAGEMENT (New)
    # ═══════════════════════════════════════════════════════════════════════

    def _cmd_create_app(self, description: str, chat_id: str, username: str):
        """Create an app/website from Telegram"""
        self._send_message(
            chat_id,
            f"🔨 *Creating:* _{description}_\n\nGenerating code...",
            parse_mode="Markdown"
        )
        
        brain = self._get_brain()
        if not brain or not hasattr(brain, 'code_generator'):
            # Fall back to executing as command
            self._execute_command(f"create {description} app", chat_id, username)
            return
        
        try:
            result = brain.code_generator.generate(description=description, app_type="auto")
            
            if result.get("success"):
                # Track project in memory
                brain.persistent_memory.add_project(
                    name=result.get("name", "unnamed"),
                    project_type=result.get("type", "html"),
                    path=result.get("path", ""),
                    description=description
                )
                
                reply = (
                    f"✅ *App Created Successfully!*\n\n"
                    f"📁 *Name:* `{result.get('name', 'app')}`\n"
                    f"📂 *Path:* `{result.get('path', '')}`\n"
                    f"🔧 *Type:* {result.get('type', 'html')}\n\n"
                    f"{result.get('message', '')}\n\n"
                    f"Project tracked in memory."
                )
                self._send_message(chat_id, reply, parse_mode="Markdown")
                
                # Send the main file to Telegram
                import os
                app_path = result.get('path', '')
                main_files = ['index.html', 'app.py', 'api.py']
                for mf in main_files:
                    fpath = os.path.join(app_path, mf)
                    if os.path.exists(fpath):
                        self.send_document(fpath, caption=f"📄 {mf} — {description}")
                        break
            else:
                self._send_message(
                    chat_id,
                    f"❌ Creation error: {result.get('error', 'Unknown')}"
                )
        except Exception as e:
            self._send_message(chat_id, f"❌ Error: {str(e)}")

    def _cmd_list_projects(self, chat_id: str):
        """List all created projects"""
        brain = self._get_brain()
        if not brain or not hasattr(brain, 'persistent_memory'):
            self._send_message(chat_id, "Memory system not available.")
            return
        
        projects = brain.persistent_memory.list_projects()
        if projects:
            lines = []
            for p in projects[:15]:
                lines.append(f"  📁 *{p['name']}* ({p['type']})\n      📂 `{p['path']}`")
            
            self._send_message(
                chat_id,
                f"📋 *Your Projects ({len(projects)}):*\n\n" + "\n".join(lines),
                parse_mode="Markdown"
            )
        else:
            self._send_message(chat_id, "No projects created yet. Use /create to build something!")
