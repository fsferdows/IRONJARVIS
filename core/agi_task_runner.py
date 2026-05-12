"""
AGI Task Runner — Autonomous Task Execution Engine
====================================================
Handles the autonomous task lifecycle:
1. Receives a task from the user (voice, text, or clap-triggered)
2. Decomposes into executable steps via LLM
3. Executes steps using system skills (shell, browser, apps)
4. Self-heals on failure with retry logic
5. Reports results back

This is the "real AGI loop" — no demo, no placeholder.
It uses the local Ollama model for planning and the existing
SystemController + BrowserSkill for execution.
"""

import subprocess
import json
import os
import time
import threading
from typing import Dict, Any, List, Optional
from pathlib import Path
from utils.logger import get_logger

logger = get_logger(__name__)

# Ollama path (discovered on this system)
OLLAMA_BIN = "/usr/local/bin/ollama"
DEFAULT_MODEL = "qwen2.5-coder:7b"


import requests
from dotenv import load_dotenv

load_dotenv()
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

def llm_generate(prompt: str, model: str = DEFAULT_MODEL, timeout: int = 45) -> str:
    """
    Generate response via OpenRouter (fast cloud).
    """
    if OPENROUTER_API_KEY:
        try:
            headers = {
                "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                "HTTP-Referer": "https://github.com/jarvis-agi", # required by OpenRouter
                "X-Title": "JARVIS"
            }
            print(f"\n[!] Accelerating brain with OpenRouter API... (Model: openrouter/free)")
            response = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers=headers,
                json={
                    "model": "openrouter/free",
                    "messages": [{"role": "user", "content": prompt}]
                },
                timeout=timeout
            )
            response.raise_for_status()
            return response.json()["choices"][0]["message"]["content"].strip()
        except requests.exceptions.Timeout:
            print(f"\n[✗] OpenRouter API timed out after {timeout} seconds.")
            return '[{"action": "speak", "params": {"text": "My neural net is experiencing high latency, boss. Please try again."}}]'
        except Exception as e:
            print(f"\n[✗] OpenRouter API Failed: {e}")
            print(f"Server response: {getattr(e.response, 'text', 'No response text') if hasattr(e, 'response') else 'N/A'}")
            return '[{"action": "speak", "params": {"text": "I encountered a brain error. My API seems unavailable."}}]'
    else:
        print("\n[✗] OPENROUTER_API_KEY not found in .env file!")
        return '[{"action": "speak", "params": {"text": "Boss, my API key is missing. I cannot plan tasks."}}]'


def plan_task(goal: str) -> List[Dict[str, Any]]:
    """
    Use LLM to decompose a user goal into executable steps.
    Returns a list of action dicts.
    """
    planning_prompt = f"""You are JARVIS, an autonomous AI assistant running on macOS.
You must behave exactly like Iron Man's Jarvis: highly conversational, intelligent, and responsive.

AVAILABLE ACTIONS:
- shell: {{command: "..."}} — run a terminal command
- open_app: {{app: "..."}} — open a macOS app
- open_url: {{url: "..."}} — open a URL
- type_text: {{text: "..."}} — type text
- speak: {{text: "..."}} — speak naturally to the user
- applescript: {{script: "..."}} — run AppleScript

CRITICAL RULES:
1. If the user is just conversing (e.g. "hi", "how are you", "what's up", "stop"), you MUST ONLY respond with the "speak" action.
2. If the user requests a computer task, use the appropriate actions in a sequence.
3. Your personality must be sophisticated and concise. Do not use generic AI responses.

TASK / INPUT: {goal}

Respond ONLY with a valid JSON array of action step(s). No markdown formatting or extra text outside the JSON array! Example conversational response:
[
  {{"action": "speak", "params": {{"text": "Always a pleasure, Boss."}}}}
]

JSON Array:"""

    raw = llm_generate(planning_prompt, timeout=60)
    
    # Extract JSON from response
    try:
        # Try to find JSON array in response
        start = raw.find('[')
        end = raw.rfind(']') + 1
        if start >= 0 and end > start:
            return json.loads(raw[start:end])
    except json.JSONDecodeError:
        pass

    # Fallback: single speak action
    logger.warning(f"Failed to parse plan from LLM response: {raw[:200]}")
    return [{"action": "speak", "params": {"text": f"I understand you want me to: {goal}. Let me work on that."}}]


def execute_step(step: Dict[str, Any]) -> Dict[str, Any]:
    """Execute a single step from the task plan."""
    action = step.get("action", "")
    params = step.get("params", {})
    
    try:
        if action == "shell":
            cmd = params.get("command", "")
            if not cmd:
                return {"success": False, "error": "No command provided"}
            
            # Security: block destructive commands
            dangerous = ['rm -rf /', 'mkfs', '> /dev/sda', 'chmod -R 777 /']
            if any(d in cmd for d in dangerous):
                return {"success": False, "error": "Blocked: destructive command"}
            
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)
            output = result.stdout or result.stderr
            return {"success": result.returncode == 0, "output": output[:1000]}

        elif action == "open_app":
            app = params.get("app", "")
            script = f'tell application "{app}" to activate'
            subprocess.run(['osascript', '-e', script], check=False, timeout=5)
            return {"success": True, "message": f"Opened {app}"}

        elif action == "open_url":
            url = params.get("url", "")
            subprocess.run(['open', url], check=True, timeout=5)
            return {"success": True, "message": f"Opened {url}"}

        elif action == "type_text":
            text = params.get("text", "")
            safe = text.replace('"', '\\"')
            script = f'tell application "System Events" to keystroke "{safe}"'
            subprocess.run(['osascript', '-e', script], check=False, timeout=5)
            return {"success": True, "message": f"Typed text"}

        elif action == "speak":
            text = params.get("text", "")
            subprocess.run(['say', '-v', 'Daniel', '-r', '175', text], 
                         check=False, timeout=15)
            return {"success": True, "message": f"Spoke: {text[:50]}"}

        elif action == "wait":
            seconds = params.get("seconds", 1)
            time.sleep(min(seconds, 30))  # Cap at 30s
            return {"success": True, "message": f"Waited {seconds}s"}

        elif action == "applescript":
            script = params.get("script", "")
            result = subprocess.run(['osascript', '-e', script], 
                                  capture_output=True, text=True, timeout=10)
            return {"success": result.returncode == 0, "output": result.stdout[:500]}

        else:
            return {"success": False, "error": f"Unknown action: {action}"}

    except subprocess.TimeoutExpired:
        return {"success": False, "error": f"Action '{action}' timed out"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def run_task(goal: str, max_retries: int = 2) -> Dict[str, Any]:
    """
    Full autonomous task execution:
    1. Plan the task
    2. Execute each step
    3. Self-heal on failures
    4. Return results
    """
    logger.info(f"🤖 AGI Task: {goal}")
    
    plan = plan_task(goal)
    logger.info(f"📋 Plan: {len(plan)} steps")
    
    results = []
    failed_steps = []
    
    for i, step in enumerate(plan):
        action = step.get("action", "unknown")
        logger.info(f"  Step {i+1}/{len(plan)}: {action}")
        
        result = execute_step(step)
        results.append({"step": i+1, "action": action, "result": result})
        
        if not result.get("success"):
            failed_steps.append((i, step, result))
            logger.warning(f"  ✗ Step {i+1} failed: {result.get('error', 'unknown')}")
    
    # Self-healing: retry failed steps
    if failed_steps and max_retries > 0:
        logger.info(f"🔧 Self-healing: retrying {len(failed_steps)} failed steps")
        for idx, step, prev_result in failed_steps:
            retry_result = execute_step(step)
            if retry_result.get("success"):
                logger.info(f"  ✓ Step {idx+1} healed on retry")
                results[idx]["result"] = retry_result
    
    success_count = sum(1 for r in results if r["result"].get("success"))
    total = len(results)
    
    return {
        "success": success_count == total,
        "goal": goal,
        "total_steps": total,
        "completed": success_count,
        "failed": total - success_count,
        "results": results
    }


class AutonomousRunner:
    """
    Persistent autonomous task runner that maintains a queue
    and processes tasks in the background.
    """
    
    def __init__(self):
        self._queue: List[str] = []
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._current_task: Optional[str] = None
        self._history: List[Dict[str, Any]] = []
    
    def submit(self, goal: str):
        """Submit a task for autonomous execution."""
        self._queue.append(goal)
        logger.info(f"📥 Task queued: {goal}")
        
        if not self._running:
            self._start_worker()
    
    def _start_worker(self):
        """Start the background worker thread."""
        self._running = True
        self._thread = threading.Thread(target=self._worker_loop, daemon=True, name="AGIWorker")
        self._thread.start()
    
    def _worker_loop(self):
        """Process tasks from the queue."""
        while self._running and self._queue:
            goal = self._queue.pop(0)
            self._current_task = goal
            
            try:
                result = run_task(goal)
                self._history.append(result)
                
                # Announce completion
                status = "completed" if result["success"] else "partially completed"
                subprocess.run(
                    ['say', '-v', 'Daniel', '-r', '175', 
                     f"Boss, task {status}. {result['completed']} of {result['total_steps']} steps done."],
                    check=False, timeout=15
                )
            except Exception as e:
                logger.error(f"Task execution error: {e}", exc_info=True)
            
            self._current_task = None
        
        self._running = False
    
    @property
    def status(self) -> Dict[str, Any]:
        return {
            "running": self._running,
            "current_task": self._current_task,
            "queue_size": len(self._queue),
            "completed_tasks": len(self._history)
        }
