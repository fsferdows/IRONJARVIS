#!/usr/bin/env python3
"""
JARVIS AGI Launcher
====================
Production entry point that provides:
1. Double-clap detection → opens YouTube song + terminal with ollama
2. Interactive AGI mode → voice/text commands executed autonomously
3. Self-healing error recovery loop

Usage:
    python3 jarvis_agi.py
    
Press Ctrl+C to quit.
"""

import sys
import os
import signal
import subprocess
import time
import threading
from pathlib import Path

# Ensure project root is in path
sys.path.insert(0, str(Path(__file__).parent))

from core.clap_detector import ClapDetector
from core.agi_task_runner import (
    llm_generate, run_task, execute_step, AutonomousRunner, OLLAMA_BIN, DEFAULT_MODEL
)
from utils.logger import get_logger

logger = get_logger(__name__)

# ─── Constants ───────────────────────────────────────────────────────
YOUTUBE_SONG_URL = "https://www.youtube.com/watch?v=rrim6_9VSeM&list=RDrrim6_9VSeM&start_radio=1"
OLLAMA_MODEL = "qwen2.5-coder:7b"

# ─── Color output helpers ───────────────────────────────────────────
CYAN = "\033[96m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
BOLD = "\033[1m"
DIM = "\033[2m"
RESET = "\033[0m"


def speak(text: str):
    """Speak text using macOS say command."""
    try:
        subprocess.run(['say', '-v', 'Daniel', '-r', '175', text], 
                     check=False, timeout=20,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass


def on_double_clap():
    """
    Triggered when user claps twice.
    1. Opens the YouTube song
    2. Opens Terminal and launches ollama with qwen2.5-coder:7b
    """
    logger.info("🎵 Double clap! Executing clap actions...")
    speak("Welcome Boss")
    
    # 1. Open YouTube song in default browser
    try:
        subprocess.Popen(['open', YOUTUBE_SONG_URL])
        logger.info(f"✓ Opened YouTube: {YOUTUBE_SONG_URL}")
    except Exception as e:
        logger.error(f"Failed to open YouTube: {e}")
    
    time.sleep(1)
    
    # 2. Open Terminal and run ollama
    try:
        # Use AppleScript to open Terminal and run the command
        applescript = f'''
        tell application "Terminal"
            activate
            do script "ollama run claude --model qwen2.5-coder:7b"
        end tell
        '''
        subprocess.run(['osascript', '-e', applescript], check=False, timeout=5)
        logger.info(f"✓ Launched Terminal with ollama {OLLAMA_MODEL}")
    except Exception as e:
        logger.error(f"Failed to launch terminal: {e}")


def print_banner():
    """Print the JARVIS AGI startup banner."""
    banner = f"""
{CYAN}{BOLD}
    ╔══════════════════════════════════════════════════════╗
    ║                                                      ║
    ║         ██╗ █████╗ ██████╗ ██╗   ██╗██╗███████╗      ║
    ║         ██║██╔══██╗██╔══██╗██║   ██║██║██╔════╝      ║
    ║         ██║███████║██████╔╝██║   ██║██║███████╗      ║
    ║    ██   ██║██╔══██║██╔══██╗╚██╗ ██╔╝██║╚════██║      ║
    ║    ╚█████╔╝██║  ██║██║  ██║ ╚████╔╝ ██║███████║      ║
    ║     ╚════╝ ╚═╝  ╚═╝╚═╝  ╚═╝  ╚═══╝  ╚═╝╚══════╝      ║
    ║                                                      ║
    ║           A G I   M O D E   A C T I V E              ║
    ║                                                      ║
    ╚══════════════════════════════════════════════════════╝
{RESET}
    {GREEN}✓ Double-Clap Detection  → YouTube + Ollama{RESET}
    {GREEN}✓ Autonomous Task Runner → Real tool execution{RESET}
    {GREEN}✓ Self-Healing Loop      → Auto error recovery{RESET}
    {GREEN}✓ LLM Backend            → {OLLAMA_MODEL} (local){RESET}
    
    {DIM}Clap twice  → Opens music + AI terminal{RESET}
    {DIM}Type a task → JARVIS executes autonomously{RESET}
    {DIM}Ctrl+C      → Shutdown{RESET}
"""
    print(banner)


def interactive_loop(runner: AutonomousRunner, clap: ClapDetector):
    """Main interactive AGI loop."""
    
    print(f"\n{CYAN}●{RESET} {BOLD}What do you need, Boss?{RESET}\n")
    
    while True:
        try:
            # Show prompt
            sys.stdout.write(f"{CYAN}→ {RESET}")
            sys.stdout.flush()
            
            user_input = input().strip()
            
            if not user_input:
                continue
            
            # Exit commands
            if user_input.lower() in ['quit', 'exit', 'bye', 'shutdown']:
                speak("Goodbye Boss. Shutting down.")
                print(f"\n{YELLOW}Shutting down JARVIS...{RESET}")
                break
            
            # Status command
            if user_input.lower() in ['status', 'health']:
                status = runner.status
                print(f"\n{GREEN}System Status:{RESET}")
                print(f"  Running: {status['running']}")
                print(f"  Current: {status['current_task'] or 'idle'}")
                print(f"  Queue: {status['queue_size']}")
                print(f"  Completed: {status['completed_tasks']}\n")
                continue
            
            # Clap calibration
            if user_input.lower() in ['calibrate', 'calibrate clap']:
                print(f"{YELLOW}Calibrating... stay quiet for 3 seconds{RESET}")
                threshold = clap.calibrate(3.0)
                print(f"{GREEN}✓ Threshold set to {threshold:.4f}{RESET}\n")
                continue
            
            # Direct commands — execute immediately without LLM planning
            if user_input.startswith('!'):
                cmd = user_input[1:].strip()
                print(f"{DIM}Executing: {cmd}{RESET}")
                result = execute_step({"action": "shell", "params": {"command": cmd}})
                if result.get("success"):
                    output = result.get("output", "").strip()
                    if output:
                        print(f"{GREEN}{output}{RESET}")
                    print(f"{GREEN}✓ Done{RESET}\n")
                else:
                    print(f"{RED}✗ {result.get('error')}{RESET}\n")
                continue
            
            # AGI Mode: plan and execute the task autonomously
            print(f"\n{YELLOW}💭 Planning...{RESET}")
            speak("On it, Boss.")
            
            result = run_task(user_input)
            
            # Report results
            if result["success"]:
                print(f"\n{GREEN}✓ Task completed: {result['completed']}/{result['total_steps']} steps{RESET}")
            else:
                print(f"\n{YELLOW}⚠ Partial: {result['completed']}/{result['total_steps']} steps succeeded{RESET}")
            
            # Show step details
            for r in result.get("results", []):
                step_result = r["result"]
                icon = f"{GREEN}✓{RESET}" if step_result.get("success") else f"{RED}✗{RESET}"
                msg = step_result.get("message") or step_result.get("output", "")[:80] or step_result.get("error", "")
                print(f"  {icon} Step {r['step']}: {r['action']} — {msg}")
            
            print()
            
        except KeyboardInterrupt:
            print(f"\n\n{YELLOW}Shutting down JARVIS...{RESET}")
            speak("Goodbye Boss.")
            break
        except EOFError:
            break
        except Exception as e:
            logger.error(f"Loop error: {e}", exc_info=True)
            print(f"{RED}Error: {e}{RESET}")
            print(f"{YELLOW}🔧 Self-healing... continuing.{RESET}\n")
            continue


def main():
    """Entry point for JARVIS AGI."""
    
    print_banner()
    
    # 1. Initialize Clap Detector
    clap = ClapDetector(threshold=0.15)
    clap.on_double_clap(on_double_clap)
    clap_started = clap.start()
    
    if clap_started:
        print(f"{GREEN}✓ Clap detector active{RESET}")
    else:
        print(f"{YELLOW}⚠ Clap detector unavailable (no microphone?){RESET}")
    
    # 2. Initialize Autonomous Runner
    runner = AutonomousRunner()
    
    # 3. Verify Ollama is running
    try:
        result = subprocess.run(
            [OLLAMA_BIN, 'list'], capture_output=True, text=True, timeout=5
        )
        if OLLAMA_MODEL in result.stdout or "qwen2.5-coder" in result.stdout:
            print(f"{GREEN}✓ Ollama ready with {OLLAMA_MODEL}{RESET}")
        else:
            print(f"{YELLOW}⚠ Model {OLLAMA_MODEL} not found — pulling...{RESET}")
    except Exception:
        print(f"{RED}✗ Ollama not reachable{RESET}")
    
    # 4. Greeting
    speak("JARVIS AGI mode activated. Ready for your commands, Boss.")
    
    # 5. Handle signals
    def shutdown_handler(sig, frame):
        print(f"\n{YELLOW}Signal received, shutting down...{RESET}")
        clap.stop()
        sys.exit(0)
    
    signal.signal(signal.SIGINT, shutdown_handler)
    signal.signal(signal.SIGTERM, shutdown_handler)
    
    # 6. Enter interactive loop
    try:
        interactive_loop(runner, clap)
    finally:
        clap.stop()
        print(f"{DIM}JARVIS offline.{RESET}")


if __name__ == "__main__":
    main()
