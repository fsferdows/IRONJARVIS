"""
JARVIS Watcher Service — Absolute AGI Persistence & Gateway
This script is the SOLE listener for Telegram. 
It manages the JARVIS Core process and forwards messages to it via HTTP when it's online.
"""

import time
import os
import subprocess
import requests
import json
import logging
from pathlib import Path

# Configure minimal logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - WATCHER - %(levelname)s - %(message)s')
logger = logging.getLogger("Watcher")

# Configuration (mirrored from settings)
BOT_TOKEN = "8508427894:AAENp4_SurFTEuuJE_RLh2R7Kv-NLuSCxWE"
CHAT_ID = "1908231493"
BASE_DIR = Path(__file__).parent.parent
JARVIS_PATH = BASE_DIR / "fsferdows.py"
VENV_PATH = BASE_DIR / ".venv" / "bin" / "python3"
API_URL = "http://127.0.0.1:5001/command"

WAKE_WORDS = ["jarvis", "jarvis wake up", "daddy's house", "hey jarvis", "jarvis online"]
SHUTDOWN_WORDS = ["jarvis sleep", "jarvis shutdown", "jarvis offline", "/shutdown"]

class JarvisWatcher:
    def __init__(self):
        self.last_update_id = 0
        self.is_waking_up = False

    def is_jarvis_running(self):
        """Check if fsferdows.py or jarvis.py is currently running"""
        try:
            # Check for process with fsferdows.py in its command line
            output = subprocess.check_output(["pgrep", "-f", "fsferdows.py"]).decode().strip()
            return len(output) > 0
        except subprocess.CalledProcessError:
            return False

    def start_jarvis(self):
        """Launch fsferdows.py asynchronously"""
        if self.is_jarvis_running():
            logger.info("JARVIS is already running.")
            return True
        
        logger.info(f"🚀 Waking up JARVIS at {JARVIS_PATH}...")
        try:
            python_exec = str(VENV_PATH) if VENV_PATH.exists() else "python3"
            subprocess.Popen([python_exec, str(JARVIS_PATH)], 
                             cwd=str(BASE_DIR), 
                             start_new_session=True,
                             stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL)
            
            self.send_telegram("System online. JARVIS AGI is waking up... Initializing circuits.")
            self.is_waking_up = True
            return True
        except Exception as e:
            logger.error(f"Failed to start JARVIS: {e}")
            self.send_telegram(f"Error waking up JARVIS: {e}")
            return False

    def stop_jarvis(self):
        """Kill the JARVIS process"""
        try:
            subprocess.run(["pkill", "-f", "fsferdows.py"], check=False)
            subprocess.run(["pkill", "-f", "jarvis.py"], check=False)
            logger.info("JARVIS has been put to sleep.")
            self.send_telegram("JARVIS AGI is now offline. Standing by for wake word.")
        except Exception as e:
            logger.error(f"Error stopping JARVIS: {e}")

    def send_telegram(self, text, is_thinking=False):
        """Send status updates or forward JARVIS responses (supports long messages)"""
        try:
            url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
            prefix = "🧠" if is_thinking else "🤖"
            full_text = f"{prefix} {text}"
            
            # Telegram has a 4096 char limit per message
            MAX_LEN = 4000
            if len(full_text) <= MAX_LEN:
                payload = {"chat_id": CHAT_ID, "text": full_text}
                return requests.post(url, json=payload, timeout=15).json()
            else:
                # Split into chunks
                chunks = [full_text[i:i + MAX_LEN] for i in range(0, len(full_text), MAX_LEN)]
                last_res = None
                for chunk in chunks:
                    payload = {"chat_id": CHAT_ID, "text": chunk}
                    last_res = requests.post(url, json=payload, timeout=15).json()
                    time.sleep(0.5) # Avoid flood limits
                return last_res
        except Exception as e:
            logger.error(f"Failed to send Telegram: {e}")
            return None

    def delete_message(self, message_id):
        """Delete thinking placeholder"""
        try:
            url = f"https://api.telegram.org/bot{BOT_TOKEN}/deleteMessage"
            requests.post(url, json={"chat_id": CHAT_ID, "message_id": message_id}, timeout=5)
        except:
            pass

    def forward_to_jarvis(self, text):
        """Forward message to JARVIS Core via HTTP"""
        try:
            logger.info(f"Forwarding to JARVIS Core: {text}")
            # Extended timeout for LLM processing
            response = requests.post(API_URL, json={"text": text}, timeout=180)
            
            if response.status_code == 200:
                result = response.json()
                return result.get("message", "Processed.")
            else:
                return f"Core error: HTTP {response.status_code}."
        except Exception as e:
            logger.error(f"Forwarding failed: {e}")
            return "Connection with Core timed out."

    def run(self):
        """Main monitoring loop - Always On Mode"""
        logger.info("Watcher Process Monitor Online. Ensuring JARVIS is Always On...")
        
        while True:
            try:
                if not self.is_jarvis_running():
                    # If JARVIS isn't running, start it up automatically per "Always On" requirement
                    logger.warning("JARVIS went offline. Restarting automatically for Always On mode...")
                    self.start_jarvis()
                
                # Check every 10 seconds without polling Telegram to avoid 409 conflicts
                time.sleep(10)
            except Exception as e:
                logger.error(f"Watcher Error: {e}")
                time.sleep(10)

if __name__ == "__main__":
    watcher = JarvisWatcher()
    watcher.run()

