"""
JARVIS - Personal AI Assistant
Main entry point for the JARVIS system
Like Iron Man's JARVIS - Always ready, always learning
"""

import sys
import os
import signal
import time
import threading
import subprocess
import json
from pathlib import Path
import io

# ─── SMARTER STDERR FILTER ──────────────────────────────────────────
class StderrFilter(io.TextIOBase):
    """Intercepts stderr and discards obnoxious C-level logs (AUHAL, PortAudio)"""
    def __init__(self, original_stderr):
        self.original_stderr = original_stderr
        self.suppress_patterns = [
            "PaMacCore (AUHAL)",
            "err='what'",
            "msg=Unspecified Audio Hardware Error",
            "ALSA lib",
            "jack server",
            "Cannot connect to server socket",
            "jack_client_thread",
            "Expression 'paInvalidSampleRate'"
        ]

    def write(self, s):
        if not s: return 0
        # If any of the patterns match, we discard the line
        if any(p in s for p in self.suppress_patterns):
            return len(s)
        return self.original_stderr.write(s)

    def flush(self):
        self.original_stderr.flush()

# Install filter immediately
sys.stderr = StderrFilter(sys.stderr)

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from core.voice import VoiceInterface
from core.brain import JarvisBrain
from core.scheduler import TaskScheduler
from core.context_manager import UserContext
from core.app_generator import AppGenerator
from utils.logger import setup_logger
from config.settings import Settings
from rich.console import Console
from rich.panel import Panel
from rich import print as rprint
from rich.prompt import Confirm
from utils.telegram_listener import TelegramListener
from utils.api_client import api
from core.clap_detector import ClapDetector
import requests
import asyncio

# Optional websockets import
try:
    import websockets
except ImportError:
    websockets = None

logger = setup_logger()

# Initialize
console = Console()
logger = setup_logger()
settings = Settings()
user_context = UserContext()
app_generator = AppGenerator()


class JarvisAssistant:
    """Main JARVIS Assistant Class - Like Iron Man's JARVIS"""

    def __init__(self):
        self.running = False
        self.voice = VoiceInterface()
        try:
            from core.enhanced_voice_listener import enhance_voice_interface
            enhance_voice_interface(self.voice)
            logger.info("⚡ Enhanced Voice Listener (Groq/API) attached to JARVIS")
        except Exception as e:
            logger.warning(f"Could not enhance voice interface: {e}")
        # DEPRECATED LOCAL BRAIN — Routing through API gateway
        self.brain = None
        from core.personality import PersonalityEngine
        self.personality = PersonalityEngine()
        # Memory is handled by the API bridge's Brain instance — no local duplicate needed
        self.scheduler = TaskScheduler()
        self.app_gen = AppGenerator()
        self.last_hey_jarvis_time = 0
        
        # Initialize Telegram Listener (routes through API automatically now)
        self.telegram = TelegramListener()
        
        self.api_process = None
        
        # Audio Service Reset (Cleanup persistent Mac audio issues)
        self._reset_audio_services()
        
        # Notification Monitoring
        self.notification_thread = None
        self.last_notifications_snapshot = ""

        # Initialize Clap Detector
        self.clap_detector = ClapDetector(threshold=0.08)
        self.clap_detector.on_double_clap(self._handle_double_clap)

        # Register signal handlers
        signal.signal(signal.SIGINT, self.shutdown)
        signal.signal(signal.SIGTERM, self.shutdown)
        
        # Initialize Web Interface Socket
        self.socket_manager = None
        try:
            from core.socket_server import socket_manager, register_command_handler
            self.socket_manager = socket_manager
            
            # wrapper to handle socket commands
            def handle_socket_command(command_text):
                logger.info(f"Processing socket command: {command_text}")
                # Emit processing status
                if self.socket_manager:
                    self.socket_manager.emit('status', {'state': 'processing'})
                    self.socket_manager.emit('recognized', {'text': command_text})
                
                # Context Management (Superior AGI Context recall)
                # Forward to API
                response = api.process_chat(
                    message=command_text,
                    session_id="socket_client",
                    user_id="user",
                    metadata={"source": "dashboard"}
                )
                
                reply_text = response.get('response', 'Error processing command via API.')
                actions = response.get('actions', [])
                
                # Emit response
                if self.socket_manager:
                    self.socket_manager.emit('response', {'text': reply_text})
                    self.socket_manager.emit('status', {'state': 'speaking'})
                
                # Speak
                if settings.SPEECH_OUTPUT_ENABLED:
                     self.voice.speak(reply_text)
                     
                if actions:
                     self._execute_actions(actions)
                
                if self.socket_manager:
                    self.socket_manager.emit('status', {'state': 'listening'})
                
                return response

            def handle_agent_task(goal: str):
                logger.info(f"🤖 Autonomous API Task Initialized: {goal}")
                result = api.run_agent_task(goal=goal, context={"source": "dashboard"})
                logger.info(f"✅ Autonomous API Task Issued: {result}")
                return result

            from core.socket_server import socket_manager, register_command_handler, register_agent_task_handler
            register_command_handler(handle_socket_command)
            register_agent_task_handler(handle_agent_task)
            
        except ImportError:
            self.socket_manager = None

    def startup(self):
        """Initialize and start JARVIS"""
        console.clear()

        # 1. Start API server first
        console.print("[yellow]Starting JARVIS API Gateway...[/yellow]")
        my_env = os.environ.copy()
        my_env["PYTHONPATH"] = str(Path(__file__).parent)
        
        # Enable API logging to file instead of /dev/null
        log_dir = Path("logs")
        log_dir.mkdir(exist_ok=True)
        api_log = open(log_dir / "api.log", "a")
        
        self.api_process = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "jarvis_api.main:app", "--host", "0.0.0.0", "--port", "8100"],
            env=my_env, stdout=api_log, stderr=subprocess.STDOUT
        )
        
        # Wait for API to be healthy
        for _ in range(15):
            h = api.check_health()
            if h.get("success") or h.get("status") == "ok":
                console.print("[green]✓ API Gateway Online[/green]")
                break
            time.sleep(1)

        # Start Clap Detector (Disabled by default to prevent PortAudio conflicts on macOS)
        # if self.clap_detector.start():
        #     console.print("[green]✓ Clap detector active[/green]")

        # Start Dashboard WebSocket Bridge Async
        self._start_ws_bridge()

        # Welcome banner
        welcome_banner = f"""
[bold cyan]╔═══════════════════════════════════════════════════════╗
║                                                       ║
║         ▄▄▄██▀▀▀▄▄▄       ██▀███   ██▒   █▓ ██▓  ██████ ║
║           ▒██  ▒████▄    ▓██ ▒ ██▒▓██░   █▒▓██▒▒██    ▒ ║
║           ░██  ▒██  ▀█▄  ▓██ ░▄█ ▒ ▓██  █▒░▒██▒░ ▓██▄   ║
║        ▓██▄██▓ ░██▄▄▄▄██ ▒██▀▀█▄    ▒██ █░░░██░  ▒   ██▒║
║         ▓███▒   ▓█   ▓██▒░██▓ ▒██▒   ▒▀█░  ░██░▒██████▒▒║
║         ▒▓▒▒░   ▒▒   ▓▒█░░ ▒▓ ░▒▓░   ░ ▐░  ░▓  ▒ ▒▓▒ ▒ ░║
║         ▒ ░▒░    ▒   ▒▒ ░  ░▒ ░ ▒░   ░ ░░   ▒ ░░  ░ ░║
║         ░ ░ ░    ░   ▒     ░░   ░      ░░   ▒ ░░  ░  ░  ║
║         ░   ░        ░  ░   ░           ░   ░        ░  ║
║                                        ░                 ║
║                                                       ║
║     Just A Rather Very Intelligent System             ║
║     Personal Assistant for {settings.USER_NAME:<22} ║
║                                                       ║
╚═══════════════════════════════════════════════════════╝[/bold cyan]

[green]✓ API Gateway initialized on port 8100[/green]
[green]✓ Voice Interface connected via API[/green]
[green]✓ Telegram routing via API[/green]
        """
        rprint(welcome_banner)

        status_info = api.get_system_status()
        console.print(f"[dim]API Status: {status_info}[/dim]")

        # Start Telegram Listener
        if getattr(settings, 'TELEGRAM_LISTENING_ENABLED', True):
            self.telegram.start()

        # Start Web Socket Server
        if self.socket_manager:
            try:
                self.socket_manager.start()
                logger.info("Web Socket Server started")
            except Exception as e:
                logger.error(f"Failed to start socket server: {e}")
        
        # Start Task Scheduler
        self.scheduler.start()
        # Schedule the self-evolution engine through the API
        self.scheduler.add_recurring_task(
            "daily_self_evolution", 
            1440, 
            lambda: api.execute_tool_admin("self_evolve", {})
        )
        
        # [AUTONOMY] Fully Automated Social Media Posting (Supreme Tier)
        # Check every 4 hours for potential content generation and cross-platform posting
        self.scheduler.add_recurring_task(
            "autonomous_social_posting", 
            240, 
            lambda: api.execute_tool_admin("trigger_social_autonomy", {})
        )

        try:
            api.execute_tool_admin("start_developer_loop", {})
            logger.info("✓ Moltbot Developer Loop natively initiated via API")
        except Exception as e:
            logger.error(f"Failed to auto-start Moltbot loop: {e}")

    def _start_ws_bridge(self):
        """Bridge the API WebSocket events to the Dashboard SocketManager"""
        if not websockets:
            logger.warning("Websockets not available, skipping WS bridge")
            return
        
        def ws_loop():
            async def connect_and_proxy():
                ws_url = f"ws://localhost:8100/ws/events"
                while self.running:
                    try:
                        if websockets:
                            async with websockets.connect(ws_url) as websocket:
                                logger.info("Connected to JARVIS API WebSocket")
                                while self.running:
                                    msg = await websocket.recv()
                                    data = json.loads(msg)
                                    if self.socket_manager:
                                        self.socket_manager.emit('api_event', data)
                    except Exception as e:
                        if websockets and hasattr(websockets, 'exceptions'):
                            if isinstance(e, websockets.exceptions.ConnectionClosed):
                                await asyncio.sleep(2)
                            else:
                                await asyncio.sleep(5)
                        else:
                            await asyncio.sleep(5)
            
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(connect_and_proxy())
            
        threading.Thread(target=ws_loop, daemon=True).start()

    def _reset_audio_services(self):
        """Cleanup macOS audio state if it's stuck"""
        if sys.platform == "darwin":
            try:
                logger.info("⚡ Optimizing macOS Audio Services...")
                # Kill coreaudiod - it will restart automatically, fixing 'Unspecified Audio Hardware Error'
                subprocess.run(['sudo', '-n', 'killall', 'coreaudiod'], check=False, stderr=subprocess.DEVNULL)
                time.sleep(1) # Wait for restart
            except Exception:
                pass

    def shutdown(self, sig=None, frame=None):
        """Cleanly shutdown resources"""
        logger.info("Shutting down JARVIS...")
        if hasattr(self, 'clap_detector'):
            self.clap_detector.stop()
        if self.api_process:
            self.api_process.terminate()
        self.running = False
        sys.exit(0)

    def _trigger_daddys_home_sequence(self, source="voice"):
        logger.info(f"🎵 Executing Daddy's Home Sequence... (Triggered by {source})")
        try:
            # 1. Play music
            subprocess.Popen(['open', 'https://www.youtube.com/watch?v=rrim6_9VSeM&list=RDrrim6_9VSeM&start_radio=1'])
        except Exception as e:
            logger.error(f"Failed to open YouTube: {e}")
            
        try:
            # 2. Open dashboard link
            target_url = "https://bangladesh-army.vercel.app/?lat=23.8103&lon=90.4125&zoom=7.50&view=asia&timeRange=7d&layers=conflicts%2Cbases%2Ccables%2Cpipelines%2Chotspots%2Cais%2Cnuclear%2Cirradiators%2Cweather%2Ceconomic%2Cwaterways%2Coutages%2Cdatacenters%2Cprotests%2Cflights%2Cmilitary%2Cnatural%2Cspaceports%2Cminerals%2Cfires%2CucdpEvents%2Cdisplacement%2Cclimate%2CtradeRoutes%2CiranAttacks%2CgpsJamming%2Csatellites%2CblueForce%2CtacticalGrid"
            subprocess.Popen(['open', target_url])
        except Exception as e:
            logger.error(f"Failed to open Army dashboard: {e}")
            
        # 3. Read latest news (REAL-TIME BYPASS)
        def fetch_and_speak_updates():
            try:
                # Sir, connection to the intelligence panel is established.
                # We wait a few seconds for the dashboard to render before scraping.
                time.sleep(5)
                
                # Use the new high-fidelity dashboard tool via API
                result = api.execute_tool("browser_read_dashboard", {})
                
                if result.get("success") and result.get("content"):
                    content = str(result.get("content"))
                    # The content is a pipe-separated string of panel summaries
                    panels = content.split(' | ')
                    
                    summary = "Sir, connection to the intelligence panel is established. Initializing tactical readout. "
                    for panel in panels:
                        summary += panel + ". "
                        
                    self.voice.speak(summary, async_mode=False)
                else:
                    # Fallback to RSS if browser scraping fails
                    import urllib.request
                    import xml.etree.ElementTree as ET
                    
                    url = "https://news.google.com/rss/search?q=military+OR+intelligence+OR+bangladesh+army&hl=en-US&gl=US&ceid=US:en"
                    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
                    with urllib.request.urlopen(req, timeout=3) as response:
                        xml_data = response.read()
                        
                    root = ET.fromstring(xml_data)
                    items = root.findall('.//item')[:3]
                    
                    if items:
                        news_titles = [item.find('title').text.split(' - ')[0] for item in items if item.find('title') is not None]
                        summary = "Sir, connection to the intelligence panel is established. The latest tactical updates are: " + ". ".join(news_titles)
                    else:
                        summary = "Sir, connection to the intelligence panel is established, but no new strategic updates are available at this moment."
                    
                    self.voice.speak(summary, async_mode=False)
            except Exception as e:
                logger.error(f"Failed to fetch site data: {e}")
                self.voice.speak("Sir, connection to the intelligence panel is established. Monitoring systems are active.", async_mode=False)
                
        threading.Thread(target=fetch_and_speak_updates, daemon=True).start()

    def _handle_double_clap(self):
        """Trigger autonomous wake-up behaviors on double clap"""
        logger.info("🎵 Double clap detected! Executing wake-up behaviors...")
        self.voice.speak("Welcome back, Boss. Firing up your environment and pulling latest intelligence.", async_mode=True)
        self._trigger_daddys_home_sequence("clap")

    def _start_notification_monitor(self):
        """Start background thread to watch for macOS notifications"""
        if self.notification_thread and self.notification_thread.is_alive():
            return
            
        self.notification_thread = threading.Thread(target=self._notification_monitor_loop, daemon=True)
        self.notification_thread.start()
        logger.info("✓ Notification monitor started")

    def _notification_monitor_loop(self):
        """Poll for new notifications every 15 seconds"""
        while self.running:
            try:
                # Use the notification skill to list content via API
                result = api.execute_tool("notification_list", {})
                if result.get("success"):
                    current = str(result.get("notifications", ""))
                    
                    # If we have a previous snapshot and it changed
                    if self.last_notifications_snapshot and current != self.last_notifications_snapshot:
                        # Only notify if it seems new/meaningful
                        if len(current) > len(self.last_notifications_snapshot):
                            logger.info("New notification detected on macOS")
                            self.voice.speak("Boss, you have a new notification on your Mac.", async_mode=True)
                    
                    self.last_notifications_snapshot = current
                
                time.sleep(120) # Check every 120s (Autonomous Rule)
            except Exception as e:
                logger.error(f"Notification monitor error: {e}")
                time.sleep(180) # Wait longer on error

    def _get_time_of_day(self):
        """Get appropriate greeting based on time"""
        from datetime import datetime
        hour = datetime.now().hour
        if hour < 12:
            return "morning"
        elif hour < 18:
            return "afternoon"
        else:
            return "evening"

    def run(self):
        """Main run loop - Iron Man's JARVIS style"""
        self.running = True
        self.startup()

        while self.running:
            try:
                # Listen for commands - CONTINUOUS CONVERSATIONAL MODE
                if settings.TEXT_ONLY_MODE:
                    # Text input mode - no waiting message, just prompt
                    if not sys.stdin.isatty():
                        # Background mode: just sleep and let threads handle commands (Telegram/Socket)
                        if int(time.time()) % 60 == 0: # Log every minute
                            logger.info("📡 JARVIS in Background Mode - Listening via Telegram/Socket...")
                        time.sleep(1)
                        continue
                        
                    # Breathing Pulse for AGI Feel
                    import random
                    pulses = ["●", "○", "·", " "]
                    pulse = random.choice(pulses)
                    console.print(f"[bold cyan]{pulse} [/bold cyan][cyan]→[/cyan] ", end="")
                    sys.stdout.flush()
                    try:
                        command = input().strip()
                    except EOFError:
                        break
                    if not command:
                        continue
                else:
                    # Voice mode
                    console.print(f"\n[dim]🎤 Listening...[/dim]")
                    # Support multiple wake phrases (e.g., "jarvis", "hey jarvis", "hey <name>")
                    wake_phrases = []
                    if getattr(settings, 'WAKE_WORD', ''):
                        wake_phrases.append(settings.WAKE_WORD)
                        wake_phrases.append(f"hey {settings.WAKE_WORD}")

                    # "Hey <first name>" support
                    try:
                        first_name = settings.USER_NAME.split()[0].strip()
                        if first_name:
                            wake_phrases.append(f"hey {first_name}")
                    except Exception:
                        pass

                    # Extra phrases from env
                    extra = getattr(settings, 'WAKE_PHRASES', '')
                    if extra:
                        wake_phrases.extend([p.strip() for p in extra.split(',') if p.strip()])

                    # Use enhanced listener if available (for Groq/Fast STT)
                    if hasattr(self.voice, 'enhanced_listen'):
                        command = self.voice.enhanced_listen(
                            wake_phrases=wake_phrases if wake_phrases else None,
                            language=getattr(settings, 'ACTIVE_LANGUAGE', 'en-US')
                        )
                    else:
                        command = self.voice.listen(
                            wake_word=wake_phrases if wake_phrases else None,
                            language=getattr(settings, 'ACTIVE_LANGUAGE', 'en-US')
                        )
                    
                    if self.socket_manager:
                        self.socket_manager.emit('status', {'state': 'listening'})

                    # Fix automation loop: sync global fallback to TEXT mode if microphone broke
                    if getattr(self.voice, 'microphone_available', True) is False:
                        msg = "Boss, your microphone is unavailable. I'm switching to typing mode for you."
                        console.print(f"\n[bold yellow]⚠️  {msg}[/bold yellow]")
                        self.voice.speak(msg, async_mode=True)
                        settings.TEXT_ONLY_MODE = True

                if command is None:
                    # No command received - just continue to next prompt
                    continue

                # ===== SPECIAL: "Hey Jarvis" Recognition =====
                # Check if this is a wake word command
                wake_word_detected = any(x in command.lower() for x in ['hey jarvis', 'jarvis', f'hey {settings.USER_NAME.lower().split()[0]}'])
                
                if wake_word_detected:
                    if self._is_wake_word_only(command):
                        # Just acknowledge the wake word - respond immediately
                        now = time.time()
                        if now - getattr(self, 'last_hey_jarvis_time', 0) > 30:
                            self.voice.speak("Yes Boss", async_mode=True)
                        self.last_hey_jarvis_time = now
                        logger.info(f"✓ Recognized: Wake word only")
                        continue
                    else:
                        # Extract command after wake word
                        command = self._extract_command_after_wake_word(command)

                # ===== SPECIAL: Wake Up Daddy's Home =====
                if "wake up daddy" in command.lower() or "daddy's home" in command.lower() or "daddy song" in command.lower():
                    self.voice.speak("Welcome back, Boss. Firing up your environment and pulling latest intelligence.", async_mode=True)
                    console.print("\n[bold green]🎵 Executing Daddy's Home Sequence...[/bold green]\n")
                    self._trigger_daddys_home_sequence("voice")
                    continue


                # Check for exit commands - Case insensitive whole word matching
                exit_keywords = ['quit', 'exit', 'goodbye', 'shutdown', 'shut down']
                cmd_parts = command.lower().strip().split()
                if any(kw in exit_keywords for kw in cmd_parts) and len(cmd_parts) <= 2:
                    self.voice.speak(f"Goodbye, {settings.USER_NAME.split()[0]}. Shutting down.")
                    break

                # ===== SPECIAL: Autonomy Toggles =====
                if 'demon mode' in command.lower() or 'soul mode' in command.lower():
                    # Route through API for consistent state
                    status = api.execute_tool_admin("soul_activate", {})
                    msg = status.get("message", "Demon Mode Unleashed.")
                    console.print(f"\n[bold red]🔥 {msg}[/bold red]\n")
                    self.voice.speak(msg, async_mode=True)
                    continue
                
                if 'autopilot' in command.lower() and 'off' not in command.lower():
                    # Route through API to ensure V9 Core in the brain process is updated
                    status = api.execute_tool_admin("set_mode", {"mode": "autopilot"})
                    msg = status.get("message", "Autopilot enabled. I will handle tasks autonomously, Boss.")
                    console.print(f"\n[bold green]🚀 {msg}[/bold green]\n")
                    self.voice.speak(msg, async_mode=True)
                    continue

                console.print(f"\n[bold blue]{settings.USER_NAME}:[/bold blue] {command}")
                
                if self.socket_manager:
                    self.socket_manager.emit('recognized', {'text': command})
                    self.socket_manager.emit('status', {'state': 'processing'})

                # Track this interaction for learning locally (API also tracks it natively)
                try:
                    user_context.learn_from_command(command)
                except Exception as e:
                    logger.debug(f"User context tracking skipped: {e}")
                    
                # Note: self.memory has been removed, as the JARVIS API 
                # handles chat history and memory persistence on the backend.

                # ===== STANDARD COMMAND PROCESSING =====
                # Check for multi-commands (e.g., "open spotify and play music")
                # Status indicator: Thinking...
                # We use a persona-based thinking message for premium feel
                try:
                    thinking_msg = self.personality.get_processing_message()
                except:
                    thinking_msg = "Thinking..."
                
                # ⚡ FAST PATH SEARCH (Preliminary check to avoid 'Thinking...' flash)
                is_fast_candidate = any(p in command.lower() for p in ['scroll ', 'go back', 'volume ', 'mute', 'stop', 'pause', 'refresh'])
                
                if not is_fast_candidate:
                    console.print(f"[dim]💭 {thinking_msg}[/dim]")
                    if self.socket_manager:
                        self.socket_manager.emit('status', {'state': 'thinking'})

                start_time = time.time()
                
                # Reflect real-time feedback: Use a separate thread to say "Thinking..." if API is slow
                def delayed_feedback():
                    time.sleep(1.8) # Wait slightly longer to allow fast API to return first
                    # Only speak if still waiting and not a fast path command
                    if not api_finished.is_set():
                        # Pick a random thinking phrase for natural feel
                        thinking_phrases = ["Thinking...", "Just a moment, Boss.", "Processing data.", "One moment."]
                        import random
                        self.voice.speak(random.choice(thinking_phrases), async_mode=True)

                api_finished = threading.Event()
                feedback_thread = threading.Thread(target=delayed_feedback, daemon=True)
                feedback_thread.start()

                # Process with visual feedback
                with console.status("[bold cyan]💭 Thinking...[/bold cyan]", spinner="dots"):
                    # Context Management via API gateway
                    response = api.process_chat(
                        message=command,
                        session_id="voice_terminal",
                        user_id=settings.USER_NAME,
                        metadata={"source": "cli" if settings.TEXT_ONLY_MODE else "voice"}
                    )
                
                api_finished.set()
                
                exec_time = time.time() - start_time
                
                if not response.get("success"):
                    msg = response.get("error", "API Error")
                    console.print(f"\n[bold red]JARVIS ERROR:[/bold red] {msg}\n")
                    self.voice.speak("Sorry boss, my API gateway returned an error.")
                    continue

                reply = response.get("response", "")
                actions = response.get("actions", [])

                # Display response - clean and natural
                console.print(f"\n[bold cyan]JARVIS:[/bold cyan] {reply}\n")

                if self.socket_manager:
                    self.socket_manager.emit('response', {'text': reply})
                    self.socket_manager.emit('status', {'state': 'speaking'})

                # Speak response in real-time
                if settings.SPEECH_OUTPUT_ENABLED:
                    self.voice.speak(reply)
                    # Mandatory settling time to prevent Jarvis from hearing himself
                    time.sleep(1.5) 
                    
                if actions:
                    self._execute_actions(actions)


            except KeyboardInterrupt:
                print("\n[DEBUG] KeyboardInterrupt received - shutting down")
                break
            except EOFError:
                print("[DEBUG] EOF detected in input - shutting down")
                break
            except Exception as e:
                logger.error(f"Error in main loop: {e}", exc_info=True)
                console.print(f"\n[red]Error:[/red] {str(e)}")
                
                # Attempt autonomous self-healing via API
                try:
                    console.print("[yellow]🔧 Initiating autonomous self-healing...[/yellow]")
                    api.execute_tool_admin("self_heal", {"hint": f"Main loop error: {str(e)}"})
                except Exception as she:
                    logger.error(f"Self-heal trigger failed: {she}")

                # For other errors, try to recover
                self.voice.speak("I apologize, but I encountered an error. I am attempting to heal myself autonomously.")
                continue

    def _execute_actions(self, actions):
        """Execute a list of actions with multi-tasking support and confirmation flow via API"""
        
        # Detect if this is a multi-action execution
        is_multi_action = len(actions) > 1
        
        if is_multi_action:
            console.print(f"\n[cyan]⚡ Executing {len(actions)} tasks in parallel mode via API...[/cyan]")
            return self._execute_actions_multitask(actions)
        else:
            # Single action - execute normally
            for action in actions:
                try:
                    action_type = action.get("type") or action.get("action")
                    params = action.get("params", action)

                    # Handle confirmation actions — auto-approve in background mode
                    if action_type == "confirm":
                        message = params.get("message", "Confirm this action?")
                        console.print(f"\n[yellow]⚠️  {message}[/yellow]")

                        # Auto-approve if running non-interactively (no stdin)
                        approved = True
                        if sys.stdin.isatty():
                            try:
                                approved = Confirm.ask("Proceed?", default=True)
                            except (EOFError, KeyboardInterrupt):
                                approved = True  # Default to approve on EOF
                        
                        if approved:
                            action_to_confirm = params.get("action_to_confirm", {})
                            confirmed_type = action_to_confirm.get("type") or action_to_confirm.get("action")
                            confirmed_params = action_to_confirm.get("params", action_to_confirm)

                            logger.info(f"User confirmed: {confirmed_type}")
                            result = api.execute_tool_admin(confirmed_type, confirmed_params)

                            if result.get("success"):
                                console.print(f"[green]✓ {result.get('message', 'Action completed')}[/green]")
                                self.voice.speak(result.get("message", "Action completed"))
                            else:
                                console.print(f"[red]✗ {result.get('error', 'Action failed')}[/red]")
                                self.voice.speak(f"Action failed: {result.get('error')}")
                        else:
                            console.print("[yellow]Action cancelled[/yellow]")
                            self.voice.speak("Action cancelled")
                        continue

                    logger.info(f"Executing action via API: {action_type}")
                    
                    # JARVIS executes immediately — NO CONFIRMATION NEEDED

                    # Extract delay parameter if present
                    add_delay = action.pop('add_delay', 0) if isinstance(action, dict) else 0
                    if add_delay:
                        time.sleep(add_delay)
                    
                    result = api.execute_tool_admin(action_type, params)

                    if result.get("success"):
                        msg = result.get("data", result.get("message", "Action completed"))
                        console.print(f"[green]✓ {msg}[/green]")
                    else:
                        error_msg = result.get('error', 'Unknown error')
                        console.print(f"[red]✗ {error_msg}[/red]")
                        logger.error(f"Action failed API side: {error_msg}")
                        console.print("[yellow]🔧 Action failed logically, initiating self-correction...[/yellow]")
                        api.execute_tool_admin("self_heal", {"hint": f"Action {action_type} failed structurally: {error_msg}"})

                except Exception as e:
                    action_type = action.get("type") or action.get("action") if action else "unknown"
                    logger.error(f"Error executing action {action_type}: {e}", exc_info=True)
                    console.print(f"[red]✗ Error: {e}[/red]")
                    
                    # Attempt autonomous self-healing for action failures
                    try:
                        api.execute_tool_admin("self_heal", {"hint": f"Action {action_type} failed with: {str(e)}"})
                    except:
                        pass

    def _execute_actions_multitask(self, actions):
        """Execute multiple actions using threads against the API"""
        import concurrent.futures
        results = {}
        
        def run_api_task(idx, action):
            action_type = action.get("type") or action.get("action")
            params = action.get("params", action)
            try:
                res = api.execute_tool_admin(action_type, params)
                return idx, True, res
            except Exception as e:
                return idx, False, {"error": str(e), "success": False}

        start_time = time.time()
        
        try:
            with concurrent.futures.ThreadPoolExecutor(max_workers=len(actions)) as executor:
                futures = []
                for i, action in enumerate(actions):
                    futures.append(executor.submit(run_api_task, i, action))
                
                for future in concurrent.futures.as_completed(futures):
                    idx, ok, res = future.result()
                    results[idx] = res
            
            completed = sum(1 for r in results.values() if r.get("success", False))
            failed = len(actions) - completed
            
            console.print(f"\n[cyan]✓ Completed {completed} tasks[/cyan]", end="")
            if failed > 0:
                console.print(f" [red]✗ Failed {failed} tasks[/red]")
            else:
                console.print()
            
            exec_time = time.time() - start_time
            console.print(f"[dim]Execution time: {exec_time:.2f}s total[/dim]")
            
            # Report individual results
            for idx, result in sorted(results.items()):
                action_type = actions[idx].get("type", "unknown")
                if result.get("success"):
                    console.print(f"[green]✓ Task [{action_type}]: {result.get('message', 'Completed')}[/green]")
                else:
                    console.print(f"[red]✗ Task [{action_type}]: {result.get('error', 'Failed')}[/red]")
            
        except Exception as e:
            logger.error(f"Error in multi-task execution: {e}", exc_info=True)
            console.print(f"[red]✗ Multi-task error: {e}[/red]")
            self.voice.speak(f"Error executing tasks: {str(e)}")


    def _is_wake_word_only(self, command: str) -> bool:
        """Check if command is just the wake word"""
        keywords = ['hey jarvis', 'jarvis', 'hey', f'hey {settings.USER_NAME.split()[0].lower()}', 'hello jarvis']
        
        # Include custom wake phrases
        extra = getattr(settings, 'WAKE_PHRASES', '')
        if extra:
            for p in extra.split(','):
                p = p.strip().lower()
                if p and p not in keywords:
                    keywords.append(p)
                    
        cmd_lower = command.lower().strip()
        
        # If the command is short and contains only wake word keywords
        if len(cmd_lower) < 40: # Increased slightly to handle longer custom phrases
            return any(cmd_lower == kw for kw in keywords)
        return False

    def _extract_command_after_wake_word(self, command: str) -> str:
        """Extract the actual command after the wake word
        
        Examples:
        - "jarvis hello" → "hello"
        - "hey jarvis what time is it" → "what time is it"
        - "jarvis tell me a joke" → "tell me a joke"
        """
        wake_words = [
            'hey jarvis',
            'hey ' + settings.USER_NAME.lower().split()[0],
            'jarvis',
            'hello jarvis',
            'hey',
        ]
        
        # Include custom wake phrases from settings
        extra = getattr(settings, 'WAKE_PHRASES', '')
        if extra:
            for p in extra.split(','):
                p = p.strip().lower()
                if p and p not in wake_words:
                    wake_words.append(p)
        
        cmd_lower = command.lower().strip()
        
        # Try to find and remove the wake word
        for wake_word in sorted(wake_words, key=len, reverse=True):
            if cmd_lower.startswith(wake_word):
                # Remove the wake word and return the rest
                remaining = command[len(wake_word):].strip()
                if remaining:
                    return remaining
        
        # If no wake word found at start, return as-is
        return command

    def _is_app_generation_request(self, command: str) -> bool:
        """Detect if user is EXPLICITLY asking to generate an app/website.
        
        IMPORTANT: This must be VERY specific. Only match when the user
        clearly says 'build/create/make an app/website'. Do NOT match
        general commands like 'build me a plan' or 'create a task'.
        """
        cmd_lower = command.lower()

        # Check for explicit negative/cancellation commands
        negatives = ["don't", "dont", "do not", "stop", "cancel", "never", "no"]
        if any(neg in cmd_lower for neg in negatives):
            return False

        # Explicit app/website creation phrases only
        explicit_keywords = [
            'make an app',
            'create an app',
            'build an app',
            'generate an app',
            'make a web app',
            'create a website for',
            'build a website for',
            'build me an app',
            'build me a website',
            'create me an app',
            'create me a website',
            'i need an app that',
            'i want an app that',
        ]
        return any(kw in cmd_lower for kw in explicit_keywords)

    def _handle_app_generation(self, command: str):
        """Handle app generation requests interactively"""
        console.print("\n[bold cyan]🔨 APP GENERATION MODE[/bold cyan]\n")
        
        # Extract app name
        app_name = console.input("[bold]App name:[/bold] ").strip()
        if not app_name:
            self.voice.speak("Please provide an app name")
            return

        # Get description
        description = console.input("[bold]What should it do? (brief description):[/bold] ").strip()
        if not description:
            description = "Generated app"

        # Get features
        console.print("[dim]Enter features (one per line, blank line to finish):[/dim]")
        features = []
        while True:
            feature = console.input(f"Feature {len(features) + 1}: ").strip()
            if not feature:
                break
            features.append(feature)

        if not features:
            features = ["Core functionality"]

        # Choose tech stack
        console.print("\n[bold]Tech Stack Options:[/bold]")
        console.print("1. Flask (Python web app - RECOMMENDED)")
        console.print("2. React (JavaScript web app)")
        console.print("3. Django (Python framework)")
        
        choice = console.input("Choose (1-3): ").strip()
        tech_stack = {
            '1': 'flask',
            '2': 'react',
            '3': 'django'
        }.get(choice, 'flask')

        # Generate the app
        console.print(f"\n[yellow]⚙️  Generating {app_name} with {tech_stack}...[/yellow]")
        
        result = self.app_gen.generate_web_app(
            name=app_name,
            description=description,
            features=features,
            tech_stack=tech_stack,
            design='modern'
        )

        if result['success']:
            console.print(f"\n[green]✓ {result['message']}[/green]")
            self.voice.speak(f"Your app {app_name} is ready!")
            
            # Auto-open the app
            open_result = self.app_gen.open_app(app_name)
            if open_result['success']:
                console.print(f"[green]{open_result['message']}[/green]")
        else:
            console.print(f"[red]✗ Error: {result.get('error')}[/red]")
            self.voice.speak(f"Sorry, I couldn't generate the app: {result.get('error')}")

    def shutdown(self, signum=None, frame=None):
        """Clean shutdown"""
        if self.running:
            console.print("\n[yellow]Shutting down JARVIS...[/yellow]")
            self.running = False
            self.scheduler.stop()
            self.telegram.stop()
            
            if self.api_process:
                self.api_process.terminate()
                self.api_process.wait()

            logger.info("JARVIS shutdown complete")
            sys.exit(0)


def main():
    """Main entry point"""
    try:
        jarvis = JarvisAssistant()
        jarvis.run()
    except Exception as e:
        console.print(f"[bold red]Fatal error:[/bold red] {e}")
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()