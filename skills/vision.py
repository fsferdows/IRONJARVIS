"""
Vision Skill — AGI Screen Awareness
=====================================
Full monitor vision for JARVIS:
- Captures the entire screen or specific windows
- Uses Gemini Vision to understand what's on screen
- Can read text, identify apps, analyze layouts
- Provides contextual awareness for command execution
- Autonomous screen monitoring for proactive assistance
"""

import os
import subprocess
import time
import json
import re
from typing import Dict, Any, Optional, List
from utils.logger import get_logger
from config.settings import Settings

logger = get_logger(__name__)
settings = Settings()


class VisionSkill:
    """AGI-grade screen vision — JARVIS can see and understand the full monitor"""

    def __init__(self):
        self.data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
        os.makedirs(self.data_dir, exist_ok=True)
        
        self.screenshot_path = os.path.join(self.data_dir, 'current_screen.png')
        self.window_screenshot_path = os.path.join(self.data_dir, 'current_window.png')
        self.brain = None # Will be set by core brain
        
        # Vision memory — what we've seen
        self.last_analysis = None
        self.last_capture_time = 0
        self.screen_context = {}
        self.active_app = None
        self.visible_text = ""
        
        # Initialize NVIDIA Llama 3.2 Vision
        self.api_key = getattr(settings, 'KIMI_API_KEY', '')
        self.model = "meta/llama-3.2-90b-vision-instruct"
        if self.api_key:
            logger.info("✓ Vision Skill initialized with NVIDIA Llama 3.2 90B Vision")
        else:
            logger.warning("Vision Skill: KIMI_API_KEY not found")

    def _query_vision(self, prompt: str, image_path: str) -> str:
        """Main vision query entry point with multi-model fallback (NVIDIA -> Ollama -> Local)."""
        # 1. Primary: NVIDIA
        try:
            return self._query_nvidia_vision(prompt, image_path)
        except Exception as e:
            logger.warning(f"Vision: Primary NVIDIA API failed/timed out: {e}")
        
        # 2. Secondary: Ollama (Local)
        try:
            return self._query_ollama_vision(prompt, image_path)
        except Exception as e:
            logger.warning(f"Vision: Secondary Ollama fallback failed: {e}")
            
        return "Vision analysis unavailable. All vision models failed or timed out."

    def _query_nvidia_vision(self, prompt: str, image_path: str) -> str:
        if not self.api_key:
            raise Exception("NVIDIA API key not configured")
        
        import base64
        import requests
        
        try:
            with open(image_path, "rb") as image_file:
                b64 = base64.b64encode(image_file.read()).decode('utf-8')
        except Exception as e:
            raise Exception(f"Failed to read image: {e}")
            
        url = "https://integrate.api.nvidia.com/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        data = {
            "model": self.model,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}}
                    ]
                }
            ],
            "max_tokens": 1024,
            "temperature": 0.5
        }
        
        # Use a slightly shorter timeout for the primary so we can fallback quickly
        response = requests.post(url, headers=headers, json=data, timeout=30)
        if response.status_code == 200:
            return response.json().get('choices', [{}])[0].get('message', {}).get('content', '').strip()
        else:
            raise Exception(f"NVIDIA Vision Error: {response.status_code} - {response.text}")

    def _query_ollama_vision(self, prompt: str, image_path: str) -> str:
        """Fallback to local Ollama llama3.2-vision if API is down."""
        import base64
        import requests
        
        logger.info("📡 Vision: Attempting local Ollama fallback...")
        try:
            with open(image_path, "rb") as image_file:
                b64 = base64.b64encode(image_file.read()).decode('utf-8')
        except Exception as e:
            raise Exception(f"Ollama read image fail: {e}")

        ollama_host = getattr(settings, 'OLLAMA_HOST', 'http://localhost:11434')
        url = f"{ollama_host}/api/generate"
        
        payload = {
            "model": "llama3.2-vision",
            "prompt": prompt,
            "stream": False,
            "images": [b64]
        }
        
        response = requests.post(url, json=payload, timeout=60)
        if response.status_code == 200:
            return response.json().get('response', '').strip()
        else:
            raise Exception(f"Ollama Vision Error: {response.status_code}")

    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute vision actions"""
        handlers = {
            "vision_capture": self.capture_screen,
            "vision_analyze": self.analyze_screen,
            "vision_read_text": self.read_screen_text,
            "vision_find_element": self.find_on_screen,
            "vision_what_app": self.identify_active_app,
            "vision_full_context": self.get_full_context,
            "vision_monitor": self.monitor_screen,
            "vision_describe": self.describe_screen,
            "vision_capture_window": self.capture_active_window,
        }
        
        handler = handlers.get(action_type)
        if handler:
            return handler(params) if params else handler()
        return {"success": False, "error": f"Unknown vision action: {action_type}"}

    # ═══════════════════════════════════════════════════════════════
    #  SCREEN CAPTURE
    # ═══════════════════════════════════════════════════════════════

    def capture_screen(self, params: Dict = None) -> Dict[str, Any]:
        """Capture full screen"""
        try:
            result = subprocess.run(
                ['screencapture', '-x', self.screenshot_path],
                capture_output=True, text=True, timeout=10
            )
            if result.returncode != 0:
                return {"success": False, "error": "Screen capture failed — check Screen Recording permission"}
            
            self.last_capture_time = time.time()
            logger.info(f"✓ Screen captured: {self.screenshot_path}")
            return {
                "success": True,
                "path": self.screenshot_path,
                "message": "I can see your screen now, Boss."
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def capture_active_window(self, params: Dict = None) -> Dict[str, Any]:
        """Capture only the active window"""
        try:
            result = subprocess.run(
                ['screencapture', '-x', '-l', '0', self.window_screenshot_path],
                capture_output=True, text=True, timeout=10
            )
            if result.returncode != 0:
                # Fallback to full screen
                return self.capture_screen()
            
            return {
                "success": True,
                "path": self.window_screenshot_path,
                "message": "Active window captured, Boss."
            }
        except Exception:
            return self.capture_screen()

    # ═══════════════════════════════════════════════════════════════
    #  SCREEN ANALYSIS — Full understanding
    # ═══════════════════════════════════════════════════════════════

    def analyze_screen(self, params: Dict = None) -> Dict[str, Any]:
        """Full screen analysis with Gemini Vision"""
        # Capture first if needed
        if not os.path.exists(self.screenshot_path) or (time.time() - self.last_capture_time > 30):
            capture = self.capture_screen()
            if not capture.get("success"):
                return capture
        
        if not self.api_key:
            return {"success": False, "error": "NVIDIA Vision not configured."}
        
        try:
            prompt = """You are JARVIS's Vision System analyzing a macOS screen.

Provide a detailed analysis:
1. ACTIVE APP: What application is in focus?
2. VISIBLE CONTENT: What text/content is visible?
3. OPEN WINDOWS: List all visible windows/tabs
4. UI ELEMENTS: Notable buttons, menus, or interactive elements
5. STATUS: Any error messages, notifications, or alerts visible?
6. CONTEXT: What is the user currently doing?

Be precise, thorough, and concise. This data helps JARVIS understand the screen context."""

            description = self._query_vision(prompt, self.screenshot_path)
            
            # Parse out key info
            self.last_analysis = description
            self._parse_screen_context(description)
            
            return {
                "success": True,
                "description": description,
                "active_app": self.active_app,
                "message": f"I can see your screen, Boss.\n\n{description}"
            }
        except Exception as e:
            logger.error(f"Vision analysis failed: {e}")
            return {"success": False, "error": str(e)}

    def describe_screen(self, params: Dict = None) -> Dict[str, Any]:
        """Quick description of what's on screen"""
        question = params.get("question", "") if params else ""
        
        if not os.path.exists(self.screenshot_path) or (time.time() - self.last_capture_time > 30):
            capture = self.capture_screen()
            if not capture.get("success"):
                return capture
        
        if not self.api_key:
            return {"success": False, "error": "NVIDIA Vision not configured"}
        
        try:
            if question:
                prompt = f"Looking at this macOS screen, answer: {question}"
            else:
                prompt = "Briefly describe what's on this macOS screen in 2-3 sentences."
            
            desc = self._query_vision(prompt, self.screenshot_path)
            return {
                "success": True,
                "description": desc,
                "message": desc
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def read_screen_text(self, params: Dict = None) -> Dict[str, Any]:
        """Read all visible text on screen using vision"""
        if not os.path.exists(self.screenshot_path) or (time.time() - self.last_capture_time > 30):
            capture = self.capture_screen()
            if not capture.get("success"):
                return capture
        
        if not self.api_key:
            return {"success": False, "error": "NVIDIA Vision not configured"}
        
        try:
            prompt = """Read ALL visible text on this macOS screen.
Include:
- Window titles
- Menu items
- Button labels
- Document/code content
- Browser URLs and tabs
- Any text in dialogs or notifications

Output the text organized by window/section. Be thorough."""
            
            self.visible_text = self._query_vision(prompt, self.screenshot_path)
            
            return {
                "success": True,
                "text": self.visible_text,
                "message": f"Text read from screen:\n\n{self.visible_text}"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def find_on_screen(self, params: Dict = None) -> Dict[str, Any]:
        """Find a specific element on screen"""
        target = params.get("target", "") if params else ""
        if not target:
            return {"success": False, "error": "No target specified"}
        
        if not os.path.exists(self.screenshot_path) or (time.time() - self.last_capture_time > 30):
            capture = self.capture_screen()
            if not capture.get("success"):
                return capture
        
        if not self.api_key:
            return {"success": False, "error": "NVIDIA Vision not configured"}
        
        try:
            prompt = f"""Look at this macOS screen and find: "{target}"

Report:
1. Is it visible? (yes/no)
2. Where on screen? (describe location: top-left, center, etc.)
3. What type of element is it? (button, text, icon, tab, etc.)
4. What app/window is it in?
5. Is it clickable/interactive?"""
            
            desc = self._query_vision(prompt, self.screenshot_path)
            
            return {
                "success": True,
                "found": "yes" in desc.lower()[:50],
                "description": desc,
                "message": desc
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def identify_active_app(self, params: Dict = None) -> Dict[str, Any]:
        """Identify the currently active application"""
        try:
            result = subprocess.run(
                ['osascript', '-e', 'tell application "System Events" to get name of first application process whose frontmost is true'],
                capture_output=True, text=True, timeout=5
            )
            
            if result.returncode == 0:
                app = result.stdout.strip()
                self.active_app = app
                
                # Also get window title
                title_result = subprocess.run(
                    ['osascript', '-e', f'tell application "System Events" to get title of first window of (first application process whose frontmost is true)'],
                    capture_output=True, text=True, timeout=5
                )
                window_title = title_result.stdout.strip() if title_result.returncode == 0 else ""
                
                return {
                    "success": True,
                    "app": app,
                    "window_title": window_title,
                    "message": f"Active app: {app}" + (f" — {window_title}" if window_title else "")
                }
            
            return {"success": False, "error": "Could not identify active app"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_full_context(self, params: Dict = None) -> Dict[str, Any]:
        """Get complete screen context — app + analysis + text"""
        results = {}
        
        # 1. Active app
        app_result = self.identify_active_app()
        results["active_app"] = app_result.get("app", "Unknown")
        results["window_title"] = app_result.get("window_title", "")
        
        # 2. Screen capture + analysis
        analysis = self.analyze_screen()
        results["screen_analysis"] = analysis.get("description", "")
        
        # 3. Open apps
        try:
            r = subprocess.run(
                ['osascript', '-e', 'tell application "System Events" to get name of every application process whose visible is true'],
                capture_output=True, text=True, timeout=5
            )
            if r.returncode == 0:
                results["open_apps"] = r.stdout.strip().split(", ")
        except Exception:
            results["open_apps"] = []
        
        # 4. Browser URL if browser is active
        if results["active_app"] in ["Safari", "Google Chrome", "Firefox", "Brave Browser"]:
            try:
                app = results["active_app"]
                if app == "Google Chrome":
                    cmd = 'tell application "Google Chrome" to get URL of active tab of first window'
                elif app == "Safari":
                    cmd = 'tell application "Safari" to get URL of current tab of first window'
                else:
                    cmd = ""
                
                if cmd:
                    r = subprocess.run(['osascript', '-e', cmd], capture_output=True, text=True, timeout=5)
                    if r.returncode == 0:
                        results["browser_url"] = r.stdout.strip()
            except Exception:
                pass
        
        self.screen_context = results
        
        context_str = (
            f"Active App: {results.get('active_app', 'Unknown')}\n"
            f"Window: {results.get('window_title', '')}\n"
            f"Open Apps: {', '.join(results.get('open_apps', []))}\n"
        )
        if results.get("browser_url"):
            context_str += f"Browser URL: {results['browser_url']}\n"
        if results.get("screen_analysis"):
            context_str += f"\nScreen: {results['screen_analysis'][:300]}"
        
        return {
            "success": True,
            "context": results,
            "message": context_str
        }

    # ═══════════════════════════════════════════════════════════
    #  LIVE VISION MONITOR CONTROL
    # ═══════════════════════════════════════════════════════════

    def live_vision_start(self, params: Dict = None) -> Dict[str, Any]:
        """Start the background vision monitor."""
        if self.brain and hasattr(self.brain, 'vision_monitor'):
            self.brain.vision_monitor.start()
            return {"success": True, "message": "Proactive screen monitoring ENABLED. I'm watching your screen for issues, Boss."}
        return {"success": False, "error": "Vision monitor not available in core brain."}

    def live_vision_stop(self, params: Dict = None) -> Dict[str, Any]:
        """Stop the background vision monitor."""
        if self.brain and hasattr(self.brain, 'vision_monitor'):
            self.brain.vision_monitor.stop()
            return {"success": True, "message": "Proactive screen monitoring DISABLED, Boss."}
        return {"success": False, "error": "Vision monitor not available in core brain."}

    def live_vision_status(self, params: Dict = None) -> Dict[str, Any]:
        """Get the status of the background vision monitor."""
        if self.brain and hasattr(self.brain, 'vision_monitor'):
            status = self.brain.vision_monitor.get_status()
            active_str = "ACTIVE" if status.get("active") else "INACTIVE"
            return {
                "success": True, 
                "status": status,
                "message": f"Vision Monitor is currently {active_str}."
            }
        return {"success": False, "error": "Vision monitor not available in core brain."}

    def monitor_screen(self, params: Dict = None) -> Dict[str, Any]:
        """Monitor the screen and report changes"""
        interval = params.get("interval", 5) if params else 5
        
        # Capture and analyze
        result = self.analyze_screen()
        
        if result.get("success"):
            # Compare with previous
            changed = (self.last_analysis != result.get("description", ""))
            return {
                "success": True,
                "changed": changed,
                "message": result.get("description", ""),
                "active_app": self.active_app
            }
        
        return result

    # ═══════════════════════════════════════════════════════════════
    #  HELPER METHODS
    # ═══════════════════════════════════════════════════════════════

    def _parse_screen_context(self, analysis: str):
        """Parse analysis text to extract structured info"""
        analysis_lower = analysis.lower()
        
        # Try to identify active app
        app_patterns = [
            r'active app(?:lication)?:\s*(.+?)(?:\n|$)',
            r'(?:the )?(\w+(?:\s\w+)*) is (?:the )?(?:active|focused|foreground|current)',
            r'focus(?:ed)? on (?:the )?(\w+(?:\s\w+)*)',
        ]
        for pattern in app_patterns:
            match = re.search(pattern, analysis, re.IGNORECASE)
            if match:
                self.active_app = match.group(1).strip()
                break

    def get_screen_context(self) -> str:
        """Returns the last analysis — used by other modules"""
        if self.last_analysis:
            return f"[Screen Vision: {self.last_analysis[:300]}]"
        
        # Quick analysis
        analysis = self.analyze_screen()
        if analysis.get('success'):
            return f"[Screen Vision: {analysis.get('description', '')[:300]}]"
        
        return "[Screen Vision: unavailable]"
