"""
Telegram Listener — AGI Enhanced (Real-Life Agentic AI)
Starts a background thread to listen for Telegram messages and process them as commands.
Supports AGI commands: memory, tasks, system intelligence, app creation,
shell execution, file ops, clipboard, scheduling, interactive menus,
photo/document handling, and autonomous agent mode.
All powered by local Ollama LLM.
"""

import time
import os
import re
import json
import requests
import hashlib
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import threading
from typing import Optional
from collections import deque
from utils.logger import get_logger
from config.settings import Settings
from utils.telegram_agentic import (
    AgenticExtensions,
    build_main_menu_keyboard,
    build_submenu_keyboard,
    CALLBACK_COMMAND_MAP,
    CALLBACK_PROMPT_MAP,
    register_bot_commands,
)

from utils.api_client import api

logger = get_logger(__name__)
settings = Settings()

# ═══════════════════════════════════════════════════════════════════════════
# COMMAND EXECUTION QUEUE - Prevents repetition and manages state
# ═══════════════════════════════════════════════════════════════════════════

class CommandExecutionQueue:
    """Prevents command repetition and manages execution state"""
    
    def __init__(self):
        self.executing = set()  # Commands currently executing
        self.completed = deque(maxlen=1000)  # Recently completed
        self.failed = deque(maxlen=1000)  # Recently failed
        self.timeout = deque(maxlen=1000)  # Commands that timed out
        self.lock = threading.Lock()
    
    def start_execution(self, command: str) -> bool:
        """Start executing command, return False if already executing"""
        cmd_hash = hashlib.md5(command.encode()).hexdigest()
        with self.lock:
            if cmd_hash in self.executing:
                return False  # Already executing
            self.executing.add(cmd_hash)
        return True
    
    def mark_completed(self, command: str) -> None:
        """Mark command as completed"""
        cmd_hash = hashlib.md5(command.encode()).hexdigest()
        with self.lock:
            self.executing.discard(cmd_hash)
            self.completed.append((time.time(), command))
    
    def mark_failed(self, command: str, error: str = "") -> None:
        """Mark command as failed"""
        cmd_hash = hashlib.md5(command.encode()).hexdigest()
        with self.lock:
            self.executing.discard(cmd_hash)
            self.failed.append((time.time(), command, error))
    
    def mark_timeout(self, command: str) -> None:
        """Mark command as timed out"""
        cmd_hash = hashlib.md5(command.encode()).hexdigest()
        with self.lock:
            self.executing.discard(cmd_hash)
            self.timeout.append((time.time(), command))
    
    def is_processing(self, command: str) -> bool:
        """Check if command is currently processing"""
        cmd_hash = hashlib.md5(command.encode()).hexdigest()
        with self.lock:
            return cmd_hash in self.executing
    
    def get_status(self, command: str) -> str:
        """Get status of a command"""
        cmd_hash = hashlib.md5(command.encode()).hexdigest()
        with self.lock:
            if cmd_hash in self.executing:
                return "executing"
            for _, cmd in self.completed:
                if hashlib.md5(cmd.encode()).hexdigest() == cmd_hash:
                    return "completed"
            for _, cmd, _ in self.failed:
                if hashlib.md5(cmd.encode()).hexdigest() == cmd_hash:
                    return "failed"
            for _, cmd in self.timeout:
                if hashlib.md5(cmd.encode()).hexdigest() == cmd_hash:
                    return "timeout"
        return "unknown"


# ═══════════════════════════════════════════════════════════════════════════
# TELEGRAM LISTENER CLASS
# ═══════════════════════════════════════════════════════════════════════════

# Lazy imports for update manager and offline queue
_update_manager = None
_offline_queue = None

def _get_update_manager(brain_ref=None):
    global _update_manager
    if _update_manager is None:
        try:
            from core.update_manager import UpdateManager
            prefs = None
            if brain_ref:
                executive = brain_ref.skills.get('executive')
                if executive:
                    prefs = executive.preferences
            _update_manager = UpdateManager(preferences=prefs)
        except Exception as e:
            logger.error(f"Failed to init UpdateManager: {e}")
    return _update_manager

def _get_offline_queue():
    global _offline_queue
    if _offline_queue is None:
        try:
            from core.offline_queue import OfflineQueue
            _offline_queue = OfflineQueue()
        except Exception as e:
            logger.error(f"Failed to init OfflineQueue: {e}")
    return _offline_queue

class TelegramListener:
    def __init__(self, brain_process_callback=None, execute_action_callback=None, brain_ref=None):
        self.bot_token = settings.TELEGRAM_BOT_TOKEN
        self.chat_id = settings.TELEGRAM_CHAT_ID
        self.process_callback = brain_process_callback
        self.execute_action = execute_action_callback
        self.brain = brain_ref  # Direct reference to brain for memory/sysinfo
        self.last_update_id = 0
        self.running = False
        
        self.session = requests.Session()
        # Increased retry count and added backoff for connection errors (handles DNS issues better)
        retry = Retry(
            total=10,
            backoff_factor=2,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "OPTIONS", "POST"],
            raise_on_status=False
        )
        adapter = HTTPAdapter(max_retries=retry)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)
        
        proxy = os.getenv("TELEGRAM_PROXY") or os.getenv("HTTPS_PROXY")
        if proxy:
            self.session.proxies = {"http": proxy, "https": proxy}

        self.thread = None
        self.authorized_ids = {str(self.chat_id)} if self.chat_id else set()
        
        # Command execution queue - prevents repetition loops
        self.command_queue = CommandExecutionQueue()
        self.command_states = {}  # {hash: {"status": "processing|completed|timeout", "timestamp": time}}
        
        # Agentic extensions (shell, files, agent, menus, photos, etc.)
        self.agentic = AgenticExtensions(
            send_reply_fn=self._send_reply,
            send_document_fn=self._send_document,
            process_callback=brain_process_callback,
            execute_action_fn=execute_action_callback,
            brain_ref=brain_ref,
            bot_token=self.bot_token,
        )
        self._pending_prompt = {}  # chat_id -> prompt_prefix for menu input

    def set_brain(self, brain_ref):
        """Set brain reference for AGI features"""
        self.brain = brain_ref

    def _sanitize(self, msg: str) -> str:
        if not self.bot_token: return str(msg)
        return str(msg).replace(self.bot_token, "[REDACTED_BOT_TOKEN]")

    def _purge_stale_sessions(self):
        """Force-release any stale Telegram polling sessions from previous runs.
        
        Calls deleteWebhook with drop_pending_updates to kick any dangling
        getUpdates long-poll, then does a single fast getUpdates(-1) to grab the
        latest update_id so we don't re-process old messages.
        """
        try:
            # 1. deleteWebhook forces Telegram to drop any active long-poll
            url = f"https://api.telegram.org/bot{self.bot_token}/deleteWebhook"
            r = self.session.post(url, json={"drop_pending_updates": True}, timeout=(30, 60))
            logger.info(f"Telegram purge: deleteWebhook → {r.status_code}")
            
            # 2. Grab latest update_id so we skip old queued messages
            url2 = f"https://api.telegram.org/bot{self.bot_token}/getUpdates"
            r2 = self.session.get(url2, params={"offset": -1, "timeout": 0}, timeout=(30, 60))
            if r2.status_code == 200:
                data = r2.json()
                results = data.get("result", [])
                if results:
                    self.last_update_id = results[-1]["update_id"]
                    logger.info(f"Telegram purge: fast-forwarded to update_id {self.last_update_id}")
        except Exception as e:
            logger.warning(f"Telegram purge failed (non-fatal): {self._sanitize(e)}")

    def start(self):
        """Start listening loop in a background thread"""
        if not self.bot_token or not self.chat_id:
            logger.warning("Telegram Listener: Bot token or Chat ID missing. Skipping.")
            return

        if self.running:
            return

        # Purge stale sessions BEFORE starting the poll thread
        self._purge_stale_sessions()

        self.running = True
        self.thread = threading.Thread(target=self._listen_loop, daemon=True)
        self.thread.start()
        logger.info("✓ Telegram Listener started in background (Agentic AI Mode)")
        # Register bot commands with Telegram (makes /menu appear)
        register_bot_commands(self.bot_token)
        self._send_reply(str(self.chat_id), "🤖 JARVIS Agentic AI is online.\nSend /menu for interactive control or /help for all commands.")

    def stop(self):
        """Stop the listening loop"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=2)

    def _listen_loop(self):
        """Long-polling for updates with conflict recovery"""
        consecutive_errors = 0
        while self.running:
            try:
                url = f"https://api.telegram.org/bot{self.bot_token}/getUpdates"
                params = {
                    "offset": self.last_update_id + 1,
                    "timeout": 30,
                    "allowed_updates": ["message", "callback_query"]
                }
                
                response = self.session.get(url, params=params, timeout=(30, 60))
                
                if response.status_code == 409:
                    # Conflict: another instance is using getUpdates on this bot
                    # Re-purge to forcibly kick the stale session, then retry quickly
                    logger.warning("⚠️ Telegram 409 Conflict — re-purging stale session...")
                    self._purge_stale_sessions()
                    consecutive_errors += 1
                    time.sleep(min(3 * consecutive_errors, 15))  # Fast retry (3s, 6s, 9s, max 15s)
                    continue
                
                if response.status_code == 200:
                    consecutive_errors = 0  # Reset on success
                    data = response.json()
                    if data.get("ok"):
                        updates = data.get("result", [])
                        for update in updates:
                            self.last_update_id = update["update_id"]

                            # ─── CALLBACK QUERY (inline keyboard buttons) ─────
                            callback = update.get("callback_query")
                            if callback:
                                cb_chat_id = str(callback.get("message", {}).get("chat", {}).get("id", ""))
                                cb_data = callback.get("data", "")
                                cb_from = str(callback.get("from", {}).get("id", ""))
                                cb_id = callback.get("id", "")
                                if cb_from in self.authorized_ids:
                                    # Answer the callback to remove loading spinner
                                    self._answer_callback(cb_id)
                                    threading.Thread(
                                        target=self._handle_callback,
                                        args=(cb_data, cb_chat_id, callback.get("from", {}).get("username", "Boss")),
                                        daemon=True
                                    ).start()
                                continue

                            message = update.get("message", {})
                            text = message.get("text")
                            chat_id = str(message.get("chat", {}).get("id"))
                            from_info = message.get("from", {})
                            from_id = str(from_info.get("id"))
                            username = from_info.get("username", "Unknown")

                            # ─── PHOTO MESSAGE ────────────────────────────────
                            if message.get("photo") and from_id in self.authorized_ids:
                                self.agentic.handle_photo(message, chat_id)
                                continue

                            # ─── DOCUMENT MESSAGE ─────────────────────────────
                            if message.get("document") and from_id in self.authorized_ids:
                                self.agentic.handle_document(message, chat_id)
                                continue

                            # ─── VOICE / AUDIO MESSAGE ────────────────────────
                            if (message.get("voice") or message.get("audio")) and from_id in self.authorized_ids:
                                self.agentic.handle_voice(message, chat_id)
                                continue
                            
                            # 1. Registration Protocol
                            if text and text.startswith("/register"):
                                parts = text.split()
                                if len(parts) > 1 and parts[1].lower() == "fsferdows":
                                    self.authorized_ids.add(from_id)
                                    logger.info(f"✅ NEW TELEGRAM BOSS AUTHORIZED: {username} ({from_id})")
                                    self._send_reply(chat_id, "Salutations! I have recognized your authority. You are now the Boss.")
                                    continue

                            # 2. BOT ANTI-LOOP & Authorization Check
                            if text and from_id in self.authorized_ids:
                                # Ignore bot's own status messages if they are accidentally echoed or forwarded
                                if text.startswith("🤖 JARVIS:") or text.startswith("⚙️ Processing:") or "Thinking..." in text:
                                    logger.debug(f"Ignoring bot-generated or echo message: {text[:50]}...")
                                    continue
                                    
                                logger.info(f"📱 Telegram command from Boss ({username}): {text}")
                                
                                # Check for pending menu prompt (user typing after a button press)
                                if chat_id in self._pending_prompt:
                                    prefix = self._pending_prompt.pop(chat_id)
                                    text = f"{prefix} {text}"
                                    logger.info(f"📱 Menu prompt resolved: {text}")
                                
                                # Wake phrase detection (instant response)
                                oq = _get_offline_queue()
                                if oq and oq.is_wake_phrase(text):
                                    text_lower = text.lower()
                                    oq.heartbeat()
                                    if "wake up daddy's home" in text_lower or "wake up daddy's house" in text_lower:
                                        self._send_reply(chat_id, "Welcome Boss")
                                        threading.Thread(target=self._handle_slash_command, args=(f"/youtube https://www.youtube.com/watch?v=rrim6_9VSeM&list=RDrrim6_9VSeM&start_radio=1", chat_id, username), daemon=True).start()
                                    else:
                                        self._send_reply(chat_id, oq.wake_response())
                                    continue
                                
                                # Heartbeat on any message processing
                                if oq:
                                    oq.heartbeat()
                                
                                # APPROVAL GATE INTERCEPT
                                if text.startswith("APPROVE_APPLY_PATCH"):
                                    tid = text.split(" ")[1] if len(text.split(" ")) > 1 else ""
                                    if self.execute_action:
                                        self.execute_action("approve_patch", {"task_id": tid})
                                    continue
                                
                                # Handle slash commands first
                                if text.startswith("/"):
                                    threading.Thread(target=self._handle_slash_command, args=(text, chat_id, username), daemon=True).start()
                                else:
                                    self._handle_telegram_command(text, chat_id)
                            elif text:
                                logger.warning(f"⚠️ Unauthorized message from {from_id} (@{username})")
                                self._send_reply(chat_id, "I am sorry, but you are not authorized. Use /register <key> to authenticate.")
                else:
                    consecutive_errors += 1
                    logger.error(f"Telegram API Error: {response.status_code}")

                time.sleep(settings.TELEGRAM_POLLING_INTERVAL)
            except requests.exceptions.Timeout:
                logger.debug("Telegram poll timeout (normal)")
                continue
            except requests.exceptions.ConnectionError:
                consecutive_errors += 1
                logger.warning(f"Telegram connection error. Retry in {min(10 * consecutive_errors, 60)}s...")
                time.sleep(min(10 * consecutive_errors, 60))
            except Exception as e:
                consecutive_errors += 1
                logger.error(f"Telegram Listener Error: {self._sanitize(e)}")
                time.sleep(10)

    # ═══════════════════════════════════════════════════════════════════
    #  SLASH COMMANDS — AGI Features
    # ═══════════════════════════════════════════════════════════════════

    def _handle_slash_command(self, text: str, chat_id: str, username: str):
        """Route slash commands"""
        # 0. Check for active Automation Q&A Sessions
        if self.brain and 'automation' in self.brain.skills:
            auto_skill = self.brain.skills['automation']
            if chat_id in auto_skill.active_sessions:
                result = auto_skill.process_answer(chat_id, text)
                self._send_reply(chat_id, result.get("message", "Processed."))
                return

        parts = text.strip().split(maxsplit=1)
        cmd = parts[0].lower()
        args = parts[1] if len(parts) > 1 else ""

        handlers = {
            "/help": lambda: self._cmd_help(chat_id),
            "/status": lambda: self._cmd_status(chat_id),
            "/start": lambda: self._cmd_help(chat_id),
            
            # AGI Memory
            "/memory": lambda: self._cmd_memory(chat_id),
            "/remember": lambda: self._cmd_remember(args, chat_id),
            "/recall": lambda: self._cmd_recall(args, chat_id),
            "/facts": lambda: self._cmd_facts(chat_id),
            
            # Tasks
            "/task": lambda: self._cmd_add_task(args, chat_id),
            "/tasks": lambda: self._cmd_list_tasks(chat_id),
            "/done": lambda: self._cmd_done_task(args, chat_id),
            
            # System Intelligence
            "/sysinfo": lambda: self._handle_telegram_command("system info", chat_id),
            "/cpu": lambda: self._handle_telegram_command("cpu info", chat_id),
            "/ram": lambda: self._handle_telegram_command("ram info", chat_id),
            "/disk": lambda: self._handle_telegram_command("disk info", chat_id),
            "/battery": lambda: self._handle_telegram_command("battery info", chat_id),
            "/network": lambda: self._handle_telegram_command("network info", chat_id),
            "/wifi": lambda: self._handle_telegram_command("wifi info", chat_id),
            "/processes": lambda: self._handle_telegram_command("running processes", chat_id),
            "/apps": lambda: self._handle_telegram_command("installed apps", chat_id),
            
            
            # App Creation & Management
            "/create": lambda: self._cmd_create(args, chat_id),
            "/edit": lambda: self._cmd_edit(args, chat_id),
            "/deploy": lambda: self._cmd_deploy(args, chat_id),
            "/domain": lambda: self._cmd_domain(args, chat_id),
            "/preview": lambda: self._cmd_preview(args, chat_id),
            "/projects": lambda: self._cmd_list_projects(chat_id),
            
            # Site Editor
            "/init_project": lambda: self._cmd_exec_action('site_init_project', {'name': args, 'chat_id': chat_id}, chat_id) if args else self._send_reply(chat_id, "Usage: /init_project <name>"),
            "/content_get": lambda: self._cmd_exec_action('site_content_get', {'path': args}, chat_id) if args else self._send_reply(chat_id, "Usage: /content_get <path>"),
            "/content_set": lambda: self._cmd_site_content_set(args, chat_id),
            "/asset_list": lambda: self._cmd_exec_action('site_asset_list', {}, chat_id),
            "/asset_set": lambda: self._cmd_site_asset_set(args, chat_id),
            "/site_preview": lambda: self._cmd_exec_action('site_preview', {}, chat_id),
            "/site_publish": lambda: self._cmd_exec_action('site_publish', {}, chat_id),
            "/site_rollback": lambda: self._cmd_exec_action('site_rollback', {'version': args}, chat_id),
            "/site_diff": lambda: self._cmd_exec_action('site_diff', {}, chat_id),
            "/site_status": lambda: self._cmd_exec_action('site_status', {}, chat_id),
            "/request_change": lambda: self._cmd_exec_action('site_request_change', {'text': args}, chat_id) if args else self._send_reply(chat_id, "Usage: /request_change <description>"),
            
            # Standard Commands
            "/run": lambda: self._handle_telegram_command(args, chat_id) if args else self._send_reply(chat_id, "Usage: /run <command>"),
            "/search": lambda: self._handle_telegram_command(f"search {args}", chat_id) if args else self._send_reply(chat_id, "Usage: /search <query>"),
            "/youtube": lambda: self._handle_telegram_command(f"play {args} on youtube", chat_id) if args else self._send_reply(chat_id, "Usage: /youtube <query>"),
            "/play": lambda: self._handle_telegram_command(f"play {args}", chat_id) if args else self._send_reply(chat_id, "Usage: /play <song>"),
            "/open": lambda: self._handle_telegram_command(f"go to {args}", chat_id) if args else self._send_reply(chat_id, "Usage: /open <url>"),
            "/launch": lambda: self._handle_telegram_command(f"open {args}", chat_id) if args else self._send_reply(chat_id, "Usage: /launch <app>"),
            "/close": lambda: self._handle_telegram_command(f"close {args}", chat_id) if args else self._send_reply(chat_id, "Usage: /close <app>"),
            "/screenshot": lambda: self._handle_telegram_command("take a screenshot", chat_id),
            
            # Deployment (handled by App Creation & Management section above)
            "/update": lambda: self._cmd_edit(args, chat_id),  # Alias for /edit
            
            # Volume / Media
            "/volume": lambda: self._handle_telegram_command(f"volume {args}", chat_id) if args else self._send_reply(chat_id, "Usage: /volume up|down|mute|unmute"),
            "/pause": lambda: self._handle_telegram_command("pause the music", chat_id),
            
            # Executive Assistant
            "/inbox": lambda: self._cmd_exec_action('exec_inbox_triage', {'count': int(args) if args.isdigit() else 20}, chat_id),
            "/agenda": lambda: self._cmd_exec_action('exec_daily_agenda', {}, chat_id),
            "/briefing": lambda: self._cmd_exec_action('exec_daily_briefing', {}, chat_id),
            "/tasks": lambda: self._cmd_exec_action('exec_list_tasks', {'status': args or 'pending'}, chat_id),
            "/newtask": lambda: self._cmd_exec_action('exec_create_task', {'task': args, 'priority': 'medium'}, chat_id) if args else self._send_reply(chat_id, "Usage: /newtask <description>"),
            "/meeting": lambda: self.agentic.cmd_meeting(args, chat_id),
            "/draft": lambda: self._handle_telegram_command(f"draft reply {args}", chat_id) if args else self._send_reply(chat_id, "Usage: /draft <instructions>"),
            "/approve": lambda: self._cmd_exec_action('exec_approve', {'id': args}, chat_id) if args else self._send_reply(chat_id, "Usage: /approve <id>"),
            "/deny": lambda: self._cmd_exec_action('exec_deny', {'id': args}, chat_id) if args else self._send_reply(chat_id, "Usage: /deny <id>"),
            "/pending": lambda: self._cmd_exec_action('exec_pending', {}, chat_id),
            "/prefs": lambda: self._cmd_exec_action('exec_get_preferences', {}, chat_id),
            "/vip": lambda: self._cmd_exec_action('exec_add_vip', {'contact': args}, chat_id) if args else self._send_reply(chat_id, "Usage: /vip <contact_name>"),
            "/weekplan": lambda: self._cmd_exec_action('exec_weekly_plan', {}, chat_id),
            "/followup": lambda: self._handle_telegram_command(f"set follow-up {args}", chat_id) if args else self._send_reply(chat_id, "Usage: /followup <details>"),
            "/status": lambda: self._cmd_exec_action('exec_status_update', {}, chat_id),
            
            # Update Manager
            "/preview": lambda: self._cmd_preview_update(args, chat_id, username),
            "/update_config": lambda: self._cmd_apply_update(args, chat_id, username),
            "/rollback": lambda: self._cmd_rollback(args, chat_id, username),
            "/redo": lambda: self._cmd_redo(chat_id, username),
            "/export_config": lambda: self._cmd_export_config(chat_id),
            
            # Offline / Wake
            "/wake": lambda: self._cmd_wake(chat_id),
            "/queue": lambda: self._cmd_queue_status(chat_id),
            "/local_status": lambda: self._cmd_local_status(chat_id),
            
            # System Control (Watcher handled)
            "/shutdown": lambda: self._cmd_shutdown(chat_id),
            "/watcher_status": lambda: self._send_reply(chat_id, "Watcher is monitoring this channel."),

            # ═══════════════════════════════════════════════════════
            #  NEW AGENTIC COMMANDS
            "/menu": lambda: self._cmd_menu(chat_id),
            "/sys_update": lambda: self._handle_telegram_command(f"update your system with {args}", chat_id) if args else self._send_reply(chat_id, "Usage: /sys_update <instruction>"),
            "/knowledge": lambda: self.agentic.cmd_knowledge(args, chat_id),
            "/prompt": lambda: self.agentic.cmd_knowledge(args, chat_id),
            "/automate": lambda: self.agentic.cmd_automate(args, chat_id),
            "/shell": lambda: self.agentic.cmd_shell(args, chat_id),
            "/sh": lambda: self.agentic.cmd_shell(args, chat_id),
            "/agent": lambda: self.agentic.cmd_agent(args, chat_id),
            "/demon": lambda: self.agentic.cmd_agent(f"Activate Demon Protocol: {args}" if args else "Activate Demon Protocol", chat_id),
            "/friday": lambda: self.agentic.cmd_friday(args, chat_id),
            "/developer": lambda: self.agentic.cmd_developer(args, chat_id),
            "/designer": lambda: self.agentic.cmd_designer(args, chat_id),
            "/architect": lambda: self.agentic.cmd_architect(args, chat_id),
            "/cybersec": lambda: self.agentic.cmd_cybersec(args, chat_id),
            "/prompteng": lambda: self.agentic.cmd_prompteng(args, chat_id),
            "/ask": lambda: self.agentic.cmd_ask(args, chat_id),
            "/script": lambda: self.agentic.cmd_script(args, chat_id),
            "/pip": lambda: self.agentic.cmd_pip(args, chat_id),
            "/git": lambda: self.agentic.cmd_git(args, chat_id),
            "/ls": lambda: self.agentic.cmd_ls(args, chat_id),
            "/cat": lambda: self.agentic.cmd_cat(args, chat_id),
            "/writefile": lambda: self.agentic.cmd_write_file(args, chat_id),
            "/clipboard": lambda: self.agentic.cmd_clipboard(args, chat_id),
            "/cron": lambda: self.agentic.cmd_cron(args, chat_id),
            "/cronlist": lambda: self.agentic.cmd_cron_list(chat_id),
            "/notify": lambda: self.agentic.cmd_notify(args, chat_id),
            "/time": lambda: self.agentic.cmd_time(chat_id),
            "/ip": lambda: self.agentic.cmd_ip(chat_id),
            "/weather": lambda: self.agentic.cmd_weather(args, chat_id),
            "/uptime": lambda: self.agentic.cmd_uptime(chat_id),
            "/whoami": lambda: self.agentic.cmd_whoami(chat_id),
        }

        handler = handlers.get(cmd)
        if handler:
            handler()
        else:
            # Unknown slash command -> treat as natural command
            self._handle_telegram_command(text, chat_id)

    # ═══════════════════════════════════════════════════════════════════
    #  INTERACTIVE MENU & CALLBACK HANDLING
    # ═══════════════════════════════════════════════════════════════════

    def _cmd_menu(self, chat_id: str):
        """Send the interactive main menu with inline keyboard"""
        kb = build_main_menu_keyboard()
        self._send_reply_with_keyboard(chat_id, "🎛️ JARVIS Control Panel\nSelect a category:", kb)

    def _answer_callback(self, callback_query_id: str):
        """Answer a callback query to dismiss the loading spinner"""
        try:
            url = f"https://api.telegram.org/bot{self.bot_token}/answerCallbackQuery"
            requests.post(url, json={"callback_query_id": callback_query_id}, timeout=5)
        except Exception:
            pass

    def _handle_callback(self, cb_data: str, chat_id: str, username: str):
        """Handle inline keyboard button presses"""
        # Sub-menu navigation
        if cb_data == "menu_main":
            kb = build_main_menu_keyboard()
            self._send_reply_with_keyboard(chat_id, "🎛️ JARVIS Control Panel\nSelect a category:", kb)
            return

        if cb_data == "menu_help":
            self._cmd_help(chat_id)
            return

        if cb_data.startswith("menu_"):
            kb = build_submenu_keyboard(cb_data)
            category_name = cb_data.replace("menu_", "").title()
            self._send_reply_with_keyboard(chat_id, f"📂 {category_name} Commands:", kb)
            return

        # Direct command execution
        if cb_data in CALLBACK_COMMAND_MAP:
            cmd_text = CALLBACK_COMMAND_MAP[cb_data]
            threading.Thread(
                target=self._handle_slash_command,
                args=(cmd_text, chat_id, username),
                daemon=True
            ).start()
            return

        # FRIDAY Confirmation Flow
        if cb_data == "friday_confirm":
            task = getattr(self.agentic, '_friday_pending', {}).get(chat_id)
            if task:
                self._send_reply(chat_id, "✅ Deployment authorized. Assembling FRIDAY and her specialist team for humanity...")
                threading.Thread(
                    target=self.agentic._execute_friday_task,
                    args=(task, chat_id),
                    daemon=True
                ).start()
                self.agentic._friday_pending.pop(chat_id, None)
            return

        if cb_data == "friday_cancel":
            self._send_reply(chat_id, "❌ Task cancelled. FRIDAY and the team are standing by.")
            if chat_id in getattr(self.agentic, '_friday_pending', {}):
                self.agentic._friday_pending.pop(chat_id, None)
            return

        # Specialist Confirmation Flow
        if cb_data == "specialist_confirm":
            pending = getattr(self.agentic, '_specialist_pending', {}).get(chat_id)
            if pending:
                task, role, emoji = pending
                self._send_reply(chat_id, f"✅ Authorized. Handing over exclusively to {role} {emoji}...")
                threading.Thread(
                    target=self.agentic._execute_specialist_task,
                    args=(task, chat_id, role, emoji),
                    daemon=True
                ).start()
                self.agentic._specialist_pending.pop(chat_id, None)
            return

        if cb_data == "specialist_cancel":
            self._send_reply(chat_id, "❌ Task cancelled. Specialist standing by.")
            if chat_id in getattr(self.agentic, '_specialist_pending', {}):
                self.agentic._specialist_pending.pop(chat_id, None)
            return

        # Prompt-based commands (need user text input)
        if cb_data in CALLBACK_PROMPT_MAP:
            prompt_msg, prefix = CALLBACK_PROMPT_MAP[cb_data]
            self._send_reply(chat_id, prompt_msg)
            if prefix:
                self._pending_prompt[chat_id] = prefix
            return

    def _send_reply_with_keyboard(self, chat_id: str, text: str, keyboard: dict):
        """Send a message with inline keyboard"""
        try:
            url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
            payload = {
                "chat_id": chat_id,
                "text": f"🤖 JARVIS:\n\n{text}",
                "reply_markup": keyboard,
            }
            requests.post(url, json=payload, timeout=10)
        except Exception as e:
            logger.error(f"Failed to send keyboard message: {e}")

    # ═══════════════════════════════════════════════════════════════════
    #  CORE COMMAND HANDLER
    # ═══════════════════════════════════════════════════════════════════

    def _handle_telegram_command(self, text: str, chat_id: str):
        """Process the command async via the JARVIS REST API - NO BLOCKING."""
        
        text_lower = text.lower()
        
        # Check wake phrase especially for voice transcribed text
        oq = _get_offline_queue()
        if oq and oq.is_wake_phrase(text):
            oq.heartbeat()
            if "wake up daddy's home" in text_lower or "wake up daddy's house" in text_lower:
                self._send_reply(chat_id, "Welcome Boss")
                threading.Thread(target=self._handle_slash_command, args=(f"/youtube https://www.youtube.com/watch?v=rrim6_9VSeM&list=RDrrim6_9VSeM&start_radio=1", chat_id, "Boss"), daemon=True).start()
                return
            elif "wake up" in text_lower or "status" in text_lower or "are you there" in text_lower:
                self._send_reply(chat_id, oq.wake_response())
                return
        
        # Check for special agent mode commands
        if "self learning" in text_lower or "activate self learning" in text_lower:
            self._send_reply(chat_id, "🧠 Activating self-learning mode...")
            if hasattr(self.agentic, 'cmd_self_learn'):
                threading.Thread(target=self.agentic.cmd_self_learn, args=(text, chat_id), daemon=True).start()
            else:
                self._send_reply(chat_id, "⚠️ Self-learning module not available. Falling back to standard processing...")
            return
        
        if "agent mode" in text.lower() or "activate agent mode" in text.lower():
            self._send_reply(chat_id, "🤖 Activating agent mode...")
            if hasattr(self.agentic, 'cmd_agent_mode'):
                threading.Thread(target=self.agentic.cmd_agent_mode, args=(text, chat_id), daemon=True).start()
            else:
                self._send_reply(chat_id, "⚠️ Agent mode not available. Falling back to standard processing...")
            return
        
        if "self heal" in text.lower() or "healing" in text.lower() and "self" in text.lower():
            self._send_reply(chat_id, "🔧 Initiating self-healing protocol...")
            if hasattr(self.agentic, 'cmd_self_heal'):
                threading.Thread(target=self.agentic.cmd_self_heal, args=(text, chat_id), daemon=True).start()
            else:
                self._send_reply(chat_id, "⚠️ Self-healing module not available. Falling back to standard processing...")
            return
        
        # Check if command is already being processed (prevent repetition)
        if self.command_queue.is_processing(text):
            self._send_reply(chat_id, f"⏸️ Command already processing. Please wait for completion...")
            logger.warning(f"Command repetition prevented: {text}")
            return
        
        # Mark command as executing
        if not self.command_queue.start_execution(text):
            self._send_reply(chat_id, f"⏸️ Command already queued. Please wait...")
            return
        
        def run_job():
            try:
                # FAST PATH BYPASS for status messages
                fast_cmds = ["daddy's home", "wake up", "status", "who are you", "hi", "hello"]
                is_fast = any(w in text_lower for w in fast_cmds)
                
                # Only send immediate "processing" response for heavy tasks
                if not is_fast:
                    self._send_reply(chat_id, f"⚙️ Processing: _{text}_", parse_mode="Markdown")
                
                # Setup payload for API gateway
                url = "http://localhost:8100/chat"
                payload = {
                    "message": text,
                    "session_id": str(chat_id),
                    "user_id": "telegram_user",
                    "metadata": {"source": "telegram", "chat_id": chat_id}
                }
                
                # Fetch API key from settings
                api_key = settings.JARVIS_API_KEY
                headers = {
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                }

                # Use the resilient execution bridge
                from core.telegram_execution_bridge import get_telegram_bridge
                import asyncio
                bridge = get_telegram_bridge()
                
                response_data = asyncio.run(bridge.execute_command_resilient(
                    url=url,
                    payload=payload,
                    headers=headers,
                    session_id=str(chat_id)
                ))
                
                actions = []
                if response_data.get("success"):
                    reply_text = response_data.get("response", "Processed command.")
                    actions = response_data.get("actions", [])
                else:
                    err = response_data.get("error", "Unknown API error")
                    reply_text = f"⚠️ JARVIS API Error: {err}"
                
                timing = response_data.get("execution_time_ms")
                if timing and timing > 5000:
                    logger.info(f"Slow response from API ({timing}ms) for text: {text}")

                self._send_reply(chat_id, reply_text)
                
                if actions:
                    for action in actions:
                        action_type = action.get("type") or action.get("action")
                        params = action.get("params", action)
                        
                        # [NEW] Check for native file dispatch to Telegram
                        if action_type == "file_prepare_send":
                            logger.info("Intercepted file_prepare_send inside Telegram loop.")
                            # Call the endpoint to resolve the file manually
                            try:
                                api_resp = api.execute_tool_admin(action_type, params)
                                if api_resp.get("success") and api_resp.get("send_dispatch") and api_resp.get("path"):
                                    self._send_reply(chat_id, api_resp.get("message", "Uploading document..."))
                                    self._send_document(chat_id, api_resp.get("path"), caption="Dispatched from JARVIS Core")
                                else:
                                    self._send_reply(chat_id, f"⚠️ Cannot prepare file: {api_resp.get('error', 'Unknown Error')}")
                            except Exception as e:
                                logger.error(f"Failed to resolve file dispatch: {e}")
                            continue # Skip standard handler
                            
                        if self.execute_action:
                            try:
                                res = self.execute_action(action_type, params)
                                if isinstance(res, dict):
                                    if res.get("success"):
                                        if res.get("screenshot"):
                                            self._send_document(chat_id, res.get("screenshot"), caption="✅ Proof of Work / Verification")
                                        else:
                                            self._send_reply(chat_id, f"✅ Task '{action_type}' completed successfully: {res.get('message', 'Done.')}")
                                    else:
                                        err_msg = res.get("error", "Unknown error")
                                        self._send_reply(chat_id, f"❌ Task '{action_type}' failed in execution: {err_msg}\n\nInitiating Self-Healing...")
                                        api.execute_tool_admin("self_heal", {"hint": f"Telegram action {action_type} failed: {err_msg}"})
                            except Exception as e:
                                self._send_reply(chat_id, f"❌ Task '{action_type}' crashed: {str(e)}")
                        else:
                            try:
                                api_res = api.execute_tool_admin(action_type, params)
                                if api_res.get("success"):
                                    if api_res.get("screenshot"):
                                        self._send_document(chat_id, api_res.get("screenshot"), caption="✅ Proof of Work / Verification")
                                    else:
                                        self._send_reply(chat_id, f"✅ Task '{action_type}' completed successfully: {api_res.get('message', 'Done.')}")
                                else:
                                    err_msg = api_res.get("error", "Unknown error")
                                    self._send_reply(chat_id, f"❌ Task '{action_type}' failed in execution: {err_msg}\n\nInitiating Self-Healing...")
                                    api.execute_tool_admin("self_heal", {"hint": f"Telegram action {action_type} failed: {err_msg}"})
                            except Exception as e:
                                logger.error(f"Failed to execute action from Telegram: {e}")
                                self._send_reply(chat_id, f"❌ API execution crashed for '{action_type}': {str(e)}")
            except requests.exceptions.Timeout as e:
                logger.error(f"API Gateway Timed Out processing command: {e}")
                # Mark command as timed out to prevent repetition loop
                self.command_queue.mark_timeout(text)
                self._send_reply(chat_id, "⏱️ Task processing took too long and timed out (180s max).\n\n✓ Command marked as processed.\n⚠️ If it hasn't completed yet, you can retry with a simpler version.")
            except requests.exceptions.RequestException as e:
                logger.error(f"Error processing text command (RequestException): {e}")
                self.command_queue.mark_failed(text, str(e))
                self._send_reply(chat_id, f"❌ API communication error: {str(e)}\n\nCommand marked as failed.")
            except Exception as e:
                logger.error(f"Error in telegram run_job: {e}")
                self.command_queue.mark_failed(text, str(e))
                self._send_reply(chat_id, f"❌ System error: {str(e)}\n\nCommand marked as failed.")
            else:
                # Mark successful
                self.command_queue.mark_completed(text)

        # Dispatch async in background thread (non-blocking)
        threading.Thread(target=run_job, daemon=True).start()

    def _cmd_shutdown(self, chat_id: str):
        """Shut down JARVIS safely"""
        self._send_reply(chat_id, "System shutting down. Goodbye, Boss.")
        time.sleep(1)
        # Kill the main process - watcher will detect this if it's running
        os.kill(os.getpid(), 9)

    def _cmd_exec_action(self, action_type: str, params: dict, chat_id: str):
        """Execute an executive assistant action directly and send result to Telegram"""
        try:
            if self.execute_action:
                def exec_bg():
                    try:
                        result = self.execute_action(action_type, params)
                        if result and result.get("success"):
                            msg = result.get("message", "Done.")
                            if len(msg) > 4000:
                                msg = msg[:4000] + "\n... (truncated)"
                            self._send_reply(chat_id, msg)
                        else:
                            err = result.get("error", "Unknown error") if result else "No result"
                            self._send_reply(chat_id, f"⚠️ {action_type} failed: {err}")
                    except Exception as e:
                        self._send_reply(chat_id, f"❌ Error: {e}")
                
                threading.Thread(target=exec_bg, daemon=True).start()
            else:
                self._send_reply(chat_id, "Execute action callback not available.")
        except Exception as e:
            self._send_reply(chat_id, f"❌ Error: {e}")

    # ═══════════════════════════════════════════════════════════════════
    #  UPDATE MANAGER COMMANDS
    # ═══════════════════════════════════════════════════════════════════

    def _cmd_preview_update(self, args: str, chat_id: str, username: str):
        """Preview a config update packet without applying"""
        mgr = _get_update_manager(self.brain)
        if not mgr:
            self._send_reply(chat_id, "❌ Update Manager not available.")
            return
        try:
            packet = json.loads(args)
            result = mgr.preview(packet, sender_id=str(chat_id))
            self._send_reply(chat_id, result.to_telegram())
        except json.JSONDecodeError:
            self._send_reply(chat_id, "❌ Invalid JSON. Send a valid update packet after /preview.")
        except Exception as e:
            self._send_reply(chat_id, f"❌ Preview error: {e}")

    def _cmd_apply_update(self, args: str, chat_id: str, username: str):
        """Apply a config update packet"""
        mgr = _get_update_manager(self.brain)
        if not mgr:
            self._send_reply(chat_id, "❌ Update Manager not available.")
            return
        try:
            packet = json.loads(args)
            self._send_reply(chat_id, "⏳ Validating and applying update...")
            
            def apply_bg():
                try:
                    result = mgr.update(packet, sender_id=str(chat_id))
                    msg = result.to_telegram()
                    if len(msg) > 4000:
                        msg = msg[:4000] + "\n... (truncated)"
                    self._send_reply(chat_id, msg)
                except Exception as e:
                    self._send_reply(chat_id, f"❌ Update failed: {e}")
            
            threading.Thread(target=apply_bg, daemon=True).start()
        except json.JSONDecodeError:
            self._send_reply(chat_id, "❌ Invalid JSON. Send a valid update packet after /update_config.")
        except Exception as e:
            self._send_reply(chat_id, f"❌ Error: {e}")

    def _cmd_rollback(self, args: str, chat_id: str, username: str):
        """Rollback to a previous config version"""
        mgr = _get_update_manager(self.brain)
        if not mgr:
            self._send_reply(chat_id, "❌ Update Manager not available.")
            return
        result = mgr.rollback(version_id=args.strip(), sender_id=str(chat_id))
        self._send_reply(chat_id, result.to_telegram())

    def _cmd_redo(self, chat_id: str, username: str):
        """Redo after a rollback"""
        mgr = _get_update_manager(self.brain)
        if not mgr:
            self._send_reply(chat_id, "❌ Update Manager not available.")
            return
        result = mgr.redo(sender_id=str(chat_id))
        self._send_reply(chat_id, result.to_telegram())

    def _cmd_export_config(self, chat_id: str):
        """Export active config JSON"""
        mgr = _get_update_manager(self.brain)
        if not mgr:
            self._send_reply(chat_id, "❌ Update Manager not available.")
            return
        config_json = mgr.export_config()
        if len(config_json) > 4000:
            config_json = config_json[:4000] + "\n... (truncated)"
        self._send_reply(chat_id, f"📋 Active Config:\n\n{config_json}")

    # ═══════════════════════════════════════════════════════════════════
    #  OFFLINE QUEUE / WAKE COMMANDS
    # ═══════════════════════════════════════════════════════════════════

    def _cmd_wake(self, chat_id: str):
        """Handle wake command"""
        oq = _get_offline_queue()
        if oq:
            self._send_reply(chat_id, oq.wake_response())
        else:
            self._send_reply(chat_id, "I'm awake, Boss. Local machine is active ✅.")

    def _cmd_queue_status(self, chat_id: str):
        """Show offline queue status"""
        oq = _get_offline_queue()
        if oq:
            self._send_reply(chat_id, oq.get_queue_summary())
        else:
            self._send_reply(chat_id, "Offline queue not available.")

    def _cmd_local_status(self, chat_id: str):
        """Show local machine status"""
        oq = _get_offline_queue()
        if oq:
            # Since we're running locally, heartbeat
            oq.heartbeat()
            self._send_reply(chat_id, oq.get_status_summary())
        else:
            self._send_reply(chat_id, "Local status check not available.")

    # ═══════════════════════════════════════════════════════════════════
    #  SITE EDITOR HELPERS
    # ═══════════════════════════════════════════════════════════════════

    def _cmd_site_content_set(self, args: str, chat_id: str):
        """Parse /content_set <path> <value> and execute."""
        if not args:
            self._send_reply(chat_id, 'Usage: /content_set home.hero.title "New Title"')
            return
        
        parts = args.split(None, 1)
        if len(parts) < 2:
            self._send_reply(chat_id, 'Usage: /content_set <path> <value>')
            return
        
        path = parts[0]
        value = parts[1].strip().strip('"').strip("'")
        self._cmd_exec_action('site_content_set', {'path': path, 'value': value}, chat_id)

    def _cmd_site_asset_set(self, args: str, chat_id: str):
        """Parse /asset_set <slot_path> <asset_id> and execute."""
        if not args:
            self._send_reply(chat_id, 'Usage: /asset_set <slot_path> <asset_id>')
            return
        
        parts = args.split(None, 1)
        if len(parts) < 2:
            self._send_reply(chat_id, 'Usage: /asset_set <slot_path> <asset_id>')
            return
        
        self._cmd_exec_action('site_asset_set', {'slot': parts[0], 'asset_id': parts[1]}, chat_id)

    # ═══════════════════════════════════════════════════════════════════
    #  MESSAGING
    # ═══════════════════════════════════════════════════════════════════

    def _send_reply(self, chat_id: str, text: str, parse_mode: str = None):
        """Helper to send a message to Telegram (supports long messages)"""
        try:
            url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
            
            sender_name = "JARVIS"
            bot_emoji = "🤖"
            
            # Check for generic agent marker format: [AGENT:NAME:EMOJI] message
            text_to_check = text.strip()
            if text_to_check.startswith("✅ "):
                text_to_check = text_to_check[2:].strip()
                
            if text_to_check.startswith("[AGENT:"):
                end_idx = text_to_check.find("]")
                if end_idx != -1:
                    header = text_to_check[7:end_idx].split(":")
                    sender_name = header[0]
                    if len(header) > 1 and header[1]:
                        bot_emoji = header[1]
                    text = text_to_check[end_idx+1:].strip()
            
            full_text = f"{bot_emoji} {sender_name}:\n\n{text}"
            
            # Telegram message limit
            MAX_LEN = 4000
            if len(full_text) <= MAX_LEN:
                payload = {"chat_id": chat_id, "text": full_text}
                if parse_mode:
                    payload["parse_mode"] = parse_mode
                
                response = self.session.post(url, json=payload, timeout=(30, 60))
                if response.status_code != 200 and parse_mode:
                    payload.pop("parse_mode", None)
                    self.session.post(url, json=payload, timeout=(30, 60))
            else:
                # Split into chunks
                chunks = [full_text[i:i + MAX_LEN] for i in range(0, len(full_text), MAX_LEN)]
                for chunk in chunks:
                    payload = {"chat_id": chat_id, "text": chunk}
                    self.session.post(url, json=payload, timeout=(30, 60))
                    time.sleep(0.5)
        except requests.exceptions.ConnectionError as e:
            logger.warning(f"Telegram DNS/Connection error: {self._sanitize(e)}. Retry likely in next poll.")
        except Exception as e:
            logger.error(f"Failed to send Telegram reply: {self._sanitize(e)}")

    def _send_document(self, chat_id: str, filepath: str, caption: str = ""):
        """Send a file to Telegram"""
        try:
            url = f"https://api.telegram.org/bot{self.bot_token}/sendDocument"
            with open(filepath, 'rb') as f:
                files = {"document": f}
                data = {"chat_id": chat_id, "caption": caption}
                self.session.post(url, data=data, files=files, timeout=(30, 90))
        except Exception as e:
            logger.error(f"Telegram doc send error: {self._sanitize(e)}")

    # ═══════════════════════════════════════════════════════════════════
    #  AGI COMMANDS: Memory
    # ═══════════════════════════════════════════════════════════════════

    def _cmd_help(self, chat_id: str):
        """Send help message"""
        help_text = """🤖 JARVIS Agentic AI — Full Command Reference

🎛️ Quick Access:
  /menu — Interactive button menu
  /start — Welcome message

🤖 Agent & AI:
  /ask <question> — Ask AI anything (Ollama)
  /agent <task> — Autonomous multi-step agent
  /script <code> — Run Python/Bash script

� Shell & System:
  /shell <cmd> — Execute shell command
  /sh <cmd> — Alias for /shell
  /sysinfo — Full system report
  /cpu /ram /disk /battery /network /wifi
  /processes — Running processes
  /apps — Installed apps
  /screenshot — Take screenshot
  /launch <app> — Open app
  /close <app> — Close app
  /uptime — System uptime
  /whoami — Mac info
  /ip — Show IP address
  /time — Current time
  /weather [city] — Weather info

📁 Files & Clipboard:
  /ls [path] — List files
  /cat <file> — Read file
  /writefile <path> <content> — Write file
  /clipboard — Read clipboard
  /clipboard set <text> — Write clipboard

📦 Dev Tools:
  /git <cmd> — Git commands
  /pip <cmd> — Pip commands
  /run <command> — JARVIS command

🧠 Memory:
  /memory — Memory report
  /remember <fact> — Store a fact
  /recall <topic> — Search memories
  /facts — Show all facts

� Tasks & Scheduling:
  /newtask <desc> — Create task
  /tasks — List tasks
  /done <id> — Complete task
  /cron <min> <cmd> — Schedule command
  /cronlist — List scheduled jobs
  /agenda — Today's agenda
  /briefing — Daily briefing

📧 Communication:
  /inbox — Triage emails
  /draft <text> — Draft reply
  /notify <msg> — Mac notification

🎵 Media:
  /search <q> — Google search
  /youtube <q> — Play YouTube
  /play <song> — Play music
  /volume up|down|mute
  /pause — Pause/resume

� Build & Deploy:
  /create <desc> — Create professional website
  /edit <name> <changes> — Edit existing website
  /deploy <name> [platform] — Deploy (Vercel/Netlify/Surge)
  /preview <name> — Open in browser
  /domain <name> <domain> — Custom domain
  /projects — List all projects
  /update <name> <changes> — Alias for /edit

🔧 Config:
  /prefs — Preferences
  /export_config — Export config

💡 Or just type naturally!
"search for Python tutorials" works too."""
        self._send_reply(chat_id, help_text)

    def _cmd_status(self, chat_id: str):
        """Show system status"""
        import platform
        from datetime import datetime
        
        status = f"""System Status:
  OS: macOS {platform.mac_ver()[0]} ({platform.machine()})
  Hostname: {platform.node()}
  Python: {platform.python_version()}
  Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"""
        
        if self.brain:
            mem = getattr(self.brain, 'persistent_memory', None)
            if mem:
                summary = mem.get_summary()
                status += f"""
  Conversations Stored: {summary['total_conversations']}
  Facts Known: {summary['facts_stored']}
  Projects: {summary['projects_tracked']}
  Active Tasks: {summary['active_tasks']}"""
        
        self._send_reply(chat_id, status)

    def _cmd_memory(self, chat_id: str):
        """Show memory report"""
        if not self.brain or not hasattr(self.brain, 'persistent_memory'):
            self._send_reply(chat_id, "Memory system not available.")
            return
        
        report = self.brain.persistent_memory.get_memory_report()
        self._send_reply(chat_id, f"JARVIS Memory Report:\n\n{report}")

    def _cmd_remember(self, fact: str, chat_id: str):
        """Remember a fact"""
        if not fact:
            self._send_reply(chat_id, "Usage: /remember <fact>")
            return
        
        if not self.brain or not hasattr(self.brain, 'persistent_memory'):
            self._send_reply(chat_id, "Memory system not available.")
            return
        
        # Parse "X is Y" format
        is_match = re.match(r'(.+?)\s+is\s+(.+)', fact)
        if is_match:
            key = is_match.group(1).strip()
            value = is_match.group(2).strip()
            self.brain.persistent_memory.remember_fact(key, value)
            self._send_reply(chat_id, f"Memorized: {key} = {value}")
        else:
            self.brain.persistent_memory.remember_fact(
                f"fact_{len(self.brain.persistent_memory.facts)+1}", fact
            )
            self._send_reply(chat_id, f"Memorized: {fact}")

    def _cmd_recall(self, query: str, chat_id: str):
        """Recall memories about a topic"""
        if not query:
            self._send_reply(chat_id, "Usage: /recall <topic>")
            return
        
        if not self.brain or not hasattr(self.brain, 'persistent_memory'):
            self._send_reply(chat_id, "Memory system not available.")
            return
        
        facts = self.brain.persistent_memory.search_facts(query)
        convos = self.brain.persistent_memory.search_conversations(query, limit=3)
        
        parts = []
        if facts:
            parts.append("Known Facts:")
            for key, val in facts[:5]:
                parts.append(f"  - {key}: {val}")
        
        if convos:
            parts.append("\nRelated Conversations:")
            for c in convos:
                parts.append(f"  You: {c['user'][:60]}")
                parts.append(f"  JARVIS: {c['assistant'][:60]}")
        
        if parts:
            self._send_reply(chat_id, f"Recall — {query}:\n\n" + "\n".join(parts))
        else:
            self._send_reply(chat_id, f"No memories found for '{query}'.")

    def _cmd_facts(self, chat_id: str):
        """Show all known facts"""
        if not self.brain or not hasattr(self.brain, 'persistent_memory'):
            self._send_reply(chat_id, "Memory system not available.")
            return
        
        facts = self.brain.persistent_memory.get_all_facts()
        if facts:
            lines = [f"  - {k}: {v}" for k, v in list(facts.items())[:20]]
            self._send_reply(chat_id, f"Known Facts ({len(facts)} total):\n\n" + "\n".join(lines))
        else:
            self._send_reply(chat_id, "No facts stored yet. Use /remember to teach me!")

    # ═══════════════════════════════════════════════════════════════════
    #  AGI COMMANDS: Tasks
    # ═══════════════════════════════════════════════════════════════════

    def _cmd_add_task(self, description: str, chat_id: str):
        """Add a new task"""
        if not description:
            self._send_reply(chat_id, "Usage: /task <description>")
            return
        
        if not self.brain or not hasattr(self.brain, 'persistent_memory'):
            self._send_reply(chat_id, "Memory system not available.")
            return
        
        task = self.brain.persistent_memory.add_task(description)
        self._send_reply(chat_id, f"Task added: #{task['id']} — {description}")

    def _cmd_list_tasks(self, chat_id: str):
        """List active tasks"""
        if not self.brain or not hasattr(self.brain, 'persistent_memory'):
            self._send_reply(chat_id, "Memory system not available.")
            return
        
        tasks = self.brain.persistent_memory.get_active_tasks()
        if tasks:
            lines = [f"  {t['id']}. {t['description']} ({t['priority']})" for t in tasks]
            self._send_reply(chat_id, f"Active Tasks ({len(tasks)}):\n\n" + "\n".join(lines))
        else:
            self._send_reply(chat_id, "No active tasks. You're all clear, Boss!")

    def _cmd_done_task(self, task_id_str: str, chat_id: str):
        """Complete a task"""
        if not task_id_str:
            self._send_reply(chat_id, "Usage: /done <task_id>")
            return
        
        if not self.brain or not hasattr(self.brain, 'persistent_memory'):
            self._send_reply(chat_id, "Memory system not available.")
            return
        
        try:
            task_id = int(task_id_str.strip())
            if self.brain.persistent_memory.complete_task(task_id):
                self._send_reply(chat_id, f"Task #{task_id} marked as complete!")
            else:
                self._send_reply(chat_id, f"Task #{task_id} not found.")
        except ValueError:
            self._send_reply(chat_id, "Please provide a valid task ID number.")



    # ═══════════════════════════════════════════════════════════════════
    #  AGI COMMANDS: App Creation
    # ═══════════════════════════════════════════════════════════════════

    def _cmd_create(self, description: str, chat_id: str):
        """Create an app/website and automatically deploy it"""
        if not description:
            self._send_reply(chat_id, "Usage: /create <app description>")
            return
        
        self._send_reply(chat_id, f"🔨 Architecting: {description}\n\n⏳ Generating modern, luxury code (this takes 1-2 minutes)...")
        
        if self.brain and hasattr(self.brain, 'code_generator'):
            def _do_create_and_deploy():
                try:
                    # 1. Generate the Code
                    result = self.brain.code_generator.generate(description=description, app_type="auto")
                    
                    if result.get("success"):
                        # Track in memory
                        self.brain.persistent_memory.add_project(
                            name=result.get("name", "unnamed"),
                            project_type=result.get("type", "html"),
                            path=result.get("path", ""),
                            description=description
                        )
                        
                        self._send_reply(chat_id, f"✅ Code Generated Successfully!\nPath: {result.get('path', '')}\n\n🚀 Now automatically deploying to Vercel...")
                        
                        # Send the main file
                        app_path = result.get('path', '')
                        for mf in ['index.html', 'app.py', 'api.py']:
                            fpath = os.path.join(app_path, mf)
                            if os.path.exists(fpath):
                                self._send_document(chat_id, fpath, caption=f"Source Code: {mf}")
                                break
                        
                        # 2. Automatically Deploy (Vercel)
                        deployer = getattr(self.brain, 'deployer', None)
                        if not deployer:
                            from skills.deployer import DeploymentAgent
                            deployer = DeploymentAgent()
                        
                        deploy_result = deployer.deploy_to_vercel({"path": app_path, "name": result.get("name")})
                        
                        if deploy_result.get("success"):
                            deploy_url = deploy_result.get("url", deploy_result.get("message", ""))
                            self._send_reply(chat_id, f"🎉 **DEPLOYMENT SUCCESSFUL**\n\n🌐 Live Link: {deploy_url}\n\nYour production-ready SAAS/website is now live on the internet! You can use /edit {result.get('name')} to modify it.")
                        else:
                            self._send_reply(chat_id, f"⚠️ Code was generated, but Auto-Deploy failed:\n{deploy_result.get('error', 'Unknown')}\n\nYou can manually retry with: /deploy {result.get('name')}")
                            
                    else:
                        self._send_reply(chat_id, f"❌ Generation Error: {result.get('error', 'Unknown')}")
                except Exception as e:
                    self._send_reply(chat_id, f"❌ Critical Error: {str(e)}")
            
            import threading
            threading.Thread(target=_do_create_and_deploy, daemon=True).start()
        else:
            # Fallback to regular command
            self._handle_telegram_command(f"create {description} app", chat_id)

    def _cmd_list_projects(self, chat_id: str):
        """List created projects with deploy status and edit hints"""
        if not self.brain or not hasattr(self.brain, 'persistent_memory'):
            self._send_reply(chat_id, "Memory system not available.")
            return
        
        projects = self.brain.persistent_memory.list_projects()
        if projects:
            lines = []
            for p in projects[:15]:
                line = f"  📁 {p['name']} ({p['type']})"
                if p.get('deploy_url'):
                    line += f"\n     🌐 {p['deploy_url']}"
                lines.append(line)
            msg = (
                f"🗂 Your Projects ({len(projects)}):\n\n"
                + "\n\n".join(lines)
                + "\n\n💡 Commands:\n"
                "  /edit <name> <changes>\n"
                "  /deploy <name>\n"
                "  /preview <name>"
            )
            self._send_reply(chat_id, msg)
        else:
            self._send_reply(chat_id, "No projects yet. Use:\n  /create <description>\n\nExample: /create a modern restaurant website with menu and reservations")

    def _cmd_edit(self, args: str, chat_id: str):
        """Edit/update an existing website via Telegram — finds project and applies changes"""
        if not args or len(args.strip()) < 3:
            self._send_reply(chat_id, 
                "✏️ Usage: /edit <project_name> <changes>\n\n"
                "Examples:\n"
                "  /edit furniture change the hero color to blue\n"
                "  /edit restaurant add a contact form section\n"
                "  /edit portfolio make the navbar fixed and transparent\n\n"
                "Use /projects to see your projects."
            )
            return
        
        if not self.brain or not hasattr(self.brain, 'code_generator'):
            self._send_reply(chat_id, "Code generator not available.")
            return
        
        # Parse: first word is project name, rest is the instruction
        parts = args.strip().split(None, 1)
        project_name = parts[0]
        instruction = parts[1] if len(parts) > 1 else "improve the design and add more content"
        
        # Find the project
        project_path = self.brain.code_generator.find_project(project_name)
        if not project_path:
            # Try to find in JARVIS_Apps by listing
            self._send_reply(chat_id, 
                f"❌ Project '{project_name}' not found.\n\n"
                f"Use /projects to see available projects."
            )
            return
        
        self._send_reply(chat_id, f"✏️ Editing '{project_name}'...\n\nApplying: {instruction}\n\n⏳ This may take 10-30 seconds...")
        
        def _do_edit():
            try:
                result = self.brain.code_generator.update_app(project_path, instruction)
                if result.get("success"):
                    self._send_reply(chat_id, result['message'])
                    
                    # Send the updated file
                    index_path = os.path.join(project_path, 'index.html')
                    if os.path.exists(index_path):
                        self._send_document(chat_id, index_path, caption=f"Updated: {instruction}")
                else:
                    self._send_reply(chat_id, f"❌ Edit failed: {result.get('error', 'Unknown')}")
            except Exception as e:
                self._send_reply(chat_id, f"❌ Error editing: {str(e)}")
        
        import threading
        threading.Thread(target=_do_edit, daemon=True).start()

    def _cmd_deploy(self, args: str, chat_id: str):
        """Deploy a project to Vercel, Netlify, Surge, or auto-detect the best platform"""
        if not args:
            self._send_reply(chat_id,
                "🚀 Usage: /deploy <project_name> [platform] [--domain=example.com]\n\n"
                "Platforms: vercel (default), netlify, surge, github\n\n"
                "Examples:\n"
                "  /deploy furniture\n"
                "  /deploy portfolio vercel\n"
                "  /deploy restaurant netlify\n"
                "  /deploy mysite vercel --domain=mybusiness.com\n\n"
                "Use /projects to see available projects."
            )
            return
        
        if not self.brain:
            self._send_reply(chat_id, "Brain not available.")
            return
        
        # Parse arguments
        parts = args.strip().split()
        project_name = parts[0]
        platform = "vercel"  # Default
        custom_domain = None
        
        for p in parts[1:]:
            if p.startswith('--domain='):
                custom_domain = p.split('=', 1)[1]
            elif p.lower() in ('vercel', 'netlify', 'surge', 'github'):
                platform = p.lower()
        
        # Find the project
        project_path = None
        if self.brain and hasattr(self.brain, 'code_generator'):
            project_path = self.brain.code_generator.find_project(project_name)
        
        if not project_path:
            self._send_reply(chat_id, f"❌ Project '{project_name}' not found. Use /projects to see available projects.")
            return
        
        self._send_reply(chat_id, 
            f"🚀 Deploying '{project_name}' to {platform.title()}...\n\n"
            f"📁 Source: {project_path}\n"
            + (f"🌐 Custom domain: {custom_domain}\n" if custom_domain else "")
            + "⏳ This may take 30-60 seconds..."
        )
        
        def _do_deploy():
            try:
                deployer = getattr(self.brain, 'deployer', None)
                if not deployer:
                    from skills.deployer import DeploymentAgent
                    deployer = DeploymentAgent()
                
                params = {"path": project_path, "name": project_name}
                
                if platform == "vercel":
                    result = deployer.deploy_to_vercel(params)
                elif platform == "netlify":
                    result = deployer.deploy_to_netlify(params)
                elif platform == "surge":
                    result = deployer.deploy_to_surge(params)
                elif platform == "github":
                    result = deployer.deploy_to_github_pages(params)
                else:
                    result = deployer.auto_deploy(params)
                
                if result.get("success"):
                    deploy_url = result.get("url", result.get("message", ""))
                    
                    # Save deploy URL to memory
                    try:
                        if hasattr(self.brain, 'persistent_memory'):
                            projects = self.brain.persistent_memory.list_projects()
                            for proj in projects:
                                if project_name.lower() in proj.get('name', '').lower():
                                    proj['deploy_url'] = deploy_url
                                    break
                    except Exception:
                        pass
                    
                    msg = f"✅ Deployed Successfully!\n\n{result.get('message', '')}"
                    
                    if custom_domain:
                        msg += f"\n\n🌐 Custom Domain Setup:\n"
                        if platform == "vercel":
                            msg += f"  Run: vercel domains add {custom_domain}\n"
                            msg += f"  Then add CNAME record: {custom_domain} → cname.vercel-dns.com"
                        elif platform == "netlify":
                            msg += f"  Go to Netlify dashboard → Domain settings → Add {custom_domain}\n"
                            msg += f"  Then add CNAME record pointing to your Netlify subdomain"
                    
                    self._send_reply(chat_id, msg)
                else:
                    self._send_reply(chat_id, f"❌ Deploy failed: {result.get('error', result.get('message', 'Unknown'))}")
            except Exception as e:
                self._send_reply(chat_id, f"❌ Deploy error: {str(e)}")
        
        import threading
        threading.Thread(target=_do_deploy, daemon=True).start()

    def _cmd_domain(self, args: str, chat_id: str):
        """Configure a custom domain for a deployed project"""
        if not args:
            self._send_reply(chat_id,
                "🌐 Usage: /domain <project_name> <your-domain.com>\n\n"
                "Example: /domain furniture mybusiness.com\n\n"
                "Steps JARVIS will automate:\n"
                "1. Add domain to your hosting provider\n"
                "2. Provide DNS records to configure\n"
                "3. Verify domain setup"
            )
            return
        
        parts = args.strip().split(None, 1)
        if len(parts) < 2:
            self._send_reply(chat_id, "Usage: /domain <project_name> <your-domain.com>")
            return
        
        project_name = parts[0]
        domain = parts[1]
        
        # Find the project
        project_path = None
        if self.brain and hasattr(self.brain, 'code_generator'):
            project_path = self.brain.code_generator.find_project(project_name)
        
        if not project_path:
            self._send_reply(chat_id, f"❌ Project '{project_name}' not found.")
            return
        
        def _do_domain():
            import subprocess
            try:
                # Try Vercel domain add
                result = subprocess.run(
                    ['vercel', 'domains', 'add', domain, '--yes'],
                    cwd=project_path, capture_output=True, text=True, timeout=30
                )
                
                if result.returncode == 0:
                    self._send_reply(chat_id,
                        f"✅ Domain '{domain}' added to {project_name}!\n\n"
                        f"📋 DNS Configuration:\n"
                        f"Add these records at your domain registrar:\n\n"
                        f"  Type: CNAME\n"
                        f"  Name: @ (or www)\n"
                        f"  Value: cname.vercel-dns.com\n\n"
                        f"  Type: A\n"
                        f"  Name: @\n"
                        f"  Value: 76.76.21.21\n\n"
                        f"⏳ SSL will be auto-provisioned after DNS propagation (5-30 min)."
                    )
                else:
                    self._send_reply(chat_id,
                        f"⚠️ Could not auto-add domain. Manual steps:\n\n"
                        f"1. Go to vercel.com/dashboard → {project_name} → Settings → Domains\n"
                        f"2. Add '{domain}'\n"
                        f"3. Configure DNS:\n"
                        f"   CNAME → cname.vercel-dns.com\n"
                        f"   A → 76.76.21.21\n\n"
                        f"Error: {result.stderr[:200]}"
                    )
            except FileNotFoundError:
                self._send_reply(chat_id,
                    f"⚠️ Vercel CLI not installed. Install with:\n"
                    f"  npm i -g vercel\n\n"
                    f"Then run:\n"
                    f"  cd {project_path}\n"
                    f"  vercel domains add {domain}"
                )
            except Exception as e:
                self._send_reply(chat_id, f"❌ Domain error: {str(e)}")
        
        import threading
        threading.Thread(target=_do_domain, daemon=True).start()

    def _cmd_preview(self, args: str, chat_id: str):
        """Open a project in the browser for preview"""
        if not args:
            self._send_reply(chat_id, "Usage: /preview <project_name>")
            return
        
        project_path = None
        if self.brain and hasattr(self.brain, 'code_generator'):
            project_path = self.brain.code_generator.find_project(args.strip())
        
        if not project_path:
            self._send_reply(chat_id, f"❌ Project '{args.strip()}' not found. Use /projects to see available projects.")
            return
        
        index_path = os.path.join(project_path, 'index.html')
        if os.path.exists(index_path):
            import subprocess
            subprocess.Popen(['open', index_path])
            self._send_reply(chat_id, f"🌐 Opening '{args.strip()}' in your browser...")
            
            # Also send the file via Telegram
            self._send_document(chat_id, index_path, caption=f"Preview: {args.strip()}")
        else:
            self._send_reply(chat_id, f"❌ No index.html found in {project_path}")
