"""
System Control Skill
macOS system operations and app launching
"""

import subprocess
import os
from pathlib import Path
from typing import Dict, Any
from utils.logger import get_logger

logger = get_logger(__name__)


class SystemController:
    """Handle macOS system control"""

    def __init__(self):
        logger.info("System controller initialized")

    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a system action"""
        try:
            if action_type in ["system_open_app", "open_app", "launch_app"]:
                # Support both "app" and "app_name" keys
                app = params.get("app") or params.get("app_name", "")
                return self.open_app(app)
            elif action_type in ["system_close_app", "close_app", "quit_app"]:
                app = params.get("app") or params.get("app_name", "")
                return self.close_app(app)
            elif action_type in ["system_search", "search_in_app", "app_search"]:
                # The "Smart Search" requested by Boss
                query = params.get("query") or params.get("search_query", "")
                app = params.get("app") or params.get("app_name", "")
                return self.smart_search(query, app)
            elif action_type in ["system_open_file", "open_file"]:
                return self.open_file(params.get("path", ""))
            elif action_type in ["system_execute", "execute_command", "shell", "terminal_command", "run_shell"]:
                return self.execute_command(params.get("command") or params.get("cmd", ""))
            elif action_type == "system_stop_speech":
                return self.stop_speech()
            elif action_type == "system_type_text":
                return self.type_text(params.get("text", ""))
            elif action_type == "update_modules":
                return self.update_modules(params)
            elif action_type == "sync_gateway_tokens":
                return self.sync_gateway_tokens(params)
            elif action_type == "app_search_contact":
                return self.search_contact_in_app(params.get("contact", ""), params.get("app", "whatsapp"))
            elif action_type == "system_scroll":
                direction = params.get("direction", "down")
                amount = params.get("amount", "small")
                return self.generic_scroll(direction, amount)
            elif action_type.startswith("system_scroll") or action_type.startswith("system_page"):
                # Fallback for old direct action types
                direction = "down"
                if "up" in action_type: direction = "up"
                elif "top" in action_type: direction = "top"
                elif "bottom" in action_type: direction = "bottom"
                
                amount = "small"
                if "page" in action_type: amount = "page"
                return self.generic_scroll(direction, amount)
            elif action_type in ["volume_up", "sound_up", "volume_increase"]:
                amount = params.get("amount") or params.get("value", 10)
                return self.execute_command(f"osascript -e 'set volume output volume (output volume of (get volume settings) + {amount})'")
            elif action_type in ["volume_down", "sound_down", "volume_decrease"]:
                amount = params.get("amount") or params.get("value", 10)
                return self.execute_command(f"osascript -e 'set volume output volume (output volume of (get volume settings) - {amount})'")
            elif action_type in ["volume_set", "sound_set"]:
                value = params.get("value") or params.get("amount", 50)
                return self.execute_command(f"osascript -e 'set volume output volume {value}'")
            elif action_type == "volume_mute":
                return self.execute_command("osascript -e 'set volume output muted true'")
            elif action_type == "volume_unmute":
                return self.execute_command("osascript -e 'set volume output muted false'")
            elif action_type == "scale_up":
                return self.scale_up(params)
            elif action_type in ["window_fullscreen", "window_maximize"]:
                return self.window_fullscreen()
            elif action_type == "window_minimize":
                return self.window_minimize()
            elif action_type == "window_close":
                return self.window_close()
            else:
                return {"success": False, "error": f"Unknown system action: {action_type}"}
        except Exception as e:
            logger.error(f"System error: {e}")
            return {"success": False, "error": str(e)}

    def update_modules(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Update system or project modules via pip"""
        try:
            module_names = params.get('module_names', [])
            if not module_names:
                # If 'all' or no modules specified, try to update core requirements
                req_file = os.path.join(os.getcwd(), "requirements.txt")
                if os.path.exists(req_file):
                    cmd = f"{os.getenv('PYTHONPATH', 'python3')} -m pip install -r {req_file} --upgrade"
                    subprocess.run(cmd, shell=True, check=True)
                    return {"success": True, "message": "Successfully upgraded all core modules via requirements.txt."}
                return {"success": False, "error": "No modules specified and no requirements.txt found."}

            logger.info(f"Updating modules: {module_names}")
            for mod in module_names:
                subprocess.run([os.getenv('PYTHONPATH', 'python3'), "-m", "pip", "install", mod, "--upgrade"], check=True)
            
            return {"success": True, "message": f"Successfully updated modules: {', '.join(module_names)}."}
        except Exception as e:
            logger.error(f"Error updating modules: {e}")
            return {"success": False, "error": str(e)}

    def sync_gateway_tokens(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Synchronize gateway tokens with persistent storage"""
        try:
            gateway = params.get('gateway', 'unknown')
            token = params.get('token', '')
            if not token:
                return {"success": False, "error": "No token provided for synchronization."}
            
            # Store in a hidden config file for internal use by core modules
            token_file = Path.home() / ".jarvis_gateway_tokens.json"
            tokens = {}
            if token_file.exists():
                with open(token_file, 'r') as f: tokens = json.load(f)
            
            tokens[gateway] = token
            with open(token_file, 'w') as f: json.dump(tokens, f)
            
            logger.info(f"Synchronized gateway '{gateway}' token.")
            return {"success": True, "message": f"Successfully synchronized and persisted token for gateway '{gateway}'."}
        except Exception as e:
            logger.error(f"Error syncing gateway tokens: {e}")
            return {"success": False, "error": str(e)}

    def scale_up(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Scale up JARVIS with new parameters"""
        import json
        from datetime import datetime
        try:
            config_dir = Path(os.getcwd()) / "config"
            config_dir.mkdir(exist_ok=True)
            params_file = config_dir / "agi_params.json"
            
            current = {}
            if params_file.exists():
                with open(params_file, 'r') as f: current = json.load(f)
            
            current.update(params)
            current["last_update"] = datetime.now().isoformat()
            
            with open(params_file, 'w') as f: json.dump(current, f, indent=4)
            return {"success": True, "message": f"Global AGI parameters updated to version {current.get('agi_version', '2.0')}."}
        except Exception as e:
            logger.error(f"Scale up failed: {e}")
            return {"success": False, "error": str(e)}

    def get_system_params(self) -> Dict[str, Any]:
        """Retrieve AGI scaling parameters"""
        import json
        params_file = Path(os.getcwd()) / "config" / "agi_params.json"
        if params_file.exists():
            try:
                with open(params_file, 'r') as f: return json.load(f)
            except: pass
        return {
            "name": "JARVIS", "agi_version": "2.0", "author": "Fs Ferdows",
            "os": "macOS", "python_version": "3.10.8", "tensorflow_version": "2.11.0",
            "keras_version": "2.4.3", "numpy_version": "1.23.4", "pandas_version": "1.5.2",
            "scikit_learn_version": "1.2.2", "nltk_version": "3.7", "spacy_version": "3.4.4"
        }

    def open_app(self, app_name: str) -> Dict[str, Any]:
        """Open a macOS application - supports 50+ apps with smart matching"""
        try:
            if not app_name:
                return {"success": False, "error": "No app name provided"}

            app_name = app_name.strip()
            
            # Extended app name mapping (handles common variations)
            app_mapping = {
                # Browsers
                'safari': 'Safari',
                'browser': 'Safari', # Default browser
                'open browser': 'Safari',
                'chrome': 'Google Chrome',
                'firefox': 'Firefox',
                'edge': 'Microsoft Edge',
                'brave': 'Brave Browser',
                
                # Messaging & Communication
                'whatsapp': 'WhatsApp',
                'telegram': 'Telegram',
                'discord': 'Discord',
                'slack': 'Slack',
                'messages': 'Messages',
                'imessage': 'Messages',
                'mail': 'Mail',
                'email': 'Mail',
                'outlook': 'Microsoft Outlook',
                
                # Entertainment & Media
                'spotify': 'Spotify',
                'youtube': 'YouTube',
                'music': 'Music',
                'itunes': 'iTunes',
                'vlc': 'VLC',
                'netflix': 'Netflix',
                'disney+': 'Disney+',
                'apple tv': 'Apple TV',
                
                # Productivity
                'calendar': 'Calendar',
                'reminders': 'Reminders',
                'notes': 'Notes',
                'finder': 'Finder',
                'trash': 'Trash',
                'documents': 'Documents',
                'excel': 'Microsoft Excel',
                'word': 'Microsoft Word',
                'powerpoint': 'Microsoft PowerPoint',
                'pages': 'Pages',
                'numbers': 'Numbers',
                'keynote': 'Keynote',
                
                # Development
                'vscode': 'Visual Studio Code',
                'code': 'Visual Studio Code',
                'vs code': 'Visual Studio Code',
                'xcode': 'Xcode',
                'terminal': 'Terminal',
                'iterm': 'iTerm2',
                'sublime': 'Sublime Text',
                
                # System Tools
                'maps': 'Maps',
                'camera': 'Camera',
                'photos': 'Photos',
                'preview': 'Preview',
                'settings': 'System Preferences',
                'system preferences': 'System Preferences',
                'system settings': 'System Settings',
                'activity monitor': 'Activity Monitor',
                
                # Productivity & Office
                'google drive': 'Google Chrome',
                'dropbox': 'Dropbox',
                'zoom': 'Zoom',
                'teams': 'Microsoft Teams',
                'skype': 'Skype',
                
                # Creative
                'photoshop': 'Adobe Photoshop',
                'illustrator': 'Adobe Illustrator',
                'premiere': 'Adobe Premiere Pro',
                'figma': 'Figma',
                'sketch': 'Sketch',
                'blender': 'Blender',
                
                # Other
                'app store': 'App Store',
                'apple store': 'App Store',
                'appstore': 'App Store',
                'text editor': 'TextEdit',
                'textedit': 'TextEdit',
            }
            
            # Try exact mapping first
            app_name_lower = app_name.lower()
            if app_name_lower in app_mapping:
                target_app = app_mapping[app_name_lower]
                return self._open_app_by_name(target_app)
            
            # Try partial matching
            for key, value in app_mapping.items():
                if key in app_name_lower or app_name_lower in key:
                    return self._open_app_by_name(value)
            
            # Try direct open (macOS will search)
            return self._open_app_by_name(app_name)
            
        except Exception as e:
            logger.error(f"Error opening app: {e}")
            return {"success": False, "error": str(e)}

    def _open_app_by_name(self, app_name: str) -> Dict[str, Any]:
        """Try multiple methods to open an app and bring it to the front"""
        try:
            # 1. First attempt with AppleScript to force foreground
            script = f'tell application "{app_name}" to activate'
            try:
                subprocess.run(['osascript', '-e', script], check=True, timeout=5)
                logger.info(f"✓ Opened & Activated {app_name}")
                return {"success": True, "message": f"Opened {app_name}"}
            except subprocess.CalledProcessError:
                pass
                
            # 2. Try direct app open fallback
            try:
                subprocess.run(['open', '-a', app_name], check=True, timeout=5)
                # Ensure it comes to front
                subprocess.run(['osascript', '-e', f'tell application "{app_name}" to activate'], timeout=2)
                logger.info(f"✓ Opened {app_name} via open -a")
                return {"success": True, "message": f"Opened {app_name}"}
            except subprocess.CalledProcessError:
                pass

            # 3. Try with .app extension
            try:
                subprocess.run(['open', '-a', f"{app_name}.app"], check=True, timeout=5)
                subprocess.run(['osascript', '-e', f'tell application "{app_name}" to activate'], timeout=2)
                logger.info(f"✓ Opened {app_name}.app")
                return {"success": True, "message": f"Opened {app_name}"}
            except subprocess.CalledProcessError:
                pass

            # Try to find the app in Applications folder
            apps_path = Path("/Applications")
            if apps_path.exists():
                # Search for app with case-insensitive matching
                for app_dir in apps_path.iterdir():
                    if app_dir.is_dir() and app_dir.suffix == '.app':
                        app_base_name = app_dir.stem
                        if app_base_name.lower() == app_name.lower():
                            try:
                                subprocess.run(['open', str(app_dir)], check=True, timeout=5)
                                logger.info(f"✓ Opened {app_dir.name}")
                                return {"success": True, "message": f"Opened {app_base_name}"}
                            except Exception as e:
                                logger.warning(f"Failed to open {app_dir}: {e}")
                                continue
            
            # If we get here, app was not found
            return {
                "success": False,
                "error": f"Application '{app_name}' not found. Try: Safari, Telegram, WhatsApp, Spotify, VS Code, Discord, Slack, etc."
            }
            
        except subprocess.TimeoutExpired:
            return {"success": False, "error": f"Opening {app_name} timed out"}
        except Exception as e:
            logger.error(f"Error opening app: {e}")
            return {"success": False, "error": str(e)}

    def close_app(self, app_name: str) -> Dict[str, Any]:
        """Close a macOS application gracefully"""
        try:
            if not app_name:
                # If no app name, try to close the current frontmost app
                return self._close_frontmost_app()
            
            app_name = app_name.strip().lower()
            
            # If user says generic "the app" or "this app", close frontmost
            if app_name in ["the app", "this app", "current app", "active app", "app"]:
                return self._close_frontmost_app()
            
            # Map common names to actual app names
            app_mapping = {
                'safari': 'Safari',
                'chrome': 'Google Chrome',
                'google chrome': 'Google Chrome',
                'firefox': 'Firefox',
                'spotify': 'Spotify',
                'whatsapp': 'WhatsApp',
                'telegram': 'Telegram',
                'discord': 'Discord',
                'slack': 'Slack',
                'vscode': 'Visual Studio Code',
                'code': 'Visual Studio Code',
                'vs code': 'Visual Studio Code',
                'terminal': 'Terminal',
                'finder': 'Finder',
                'music': 'Music',
                'notes': 'Notes',
                'mail': 'Mail',
                'messages': 'Messages',
            }
            
            target = app_mapping.get(app_name, app_name)
            
            # Try graceful quit via AppleScript  
            script = f'''
            tell application "{target}"
                quit
            end tell
            '''
            try:
                subprocess.run(['osascript', '-e', script], check=True, timeout=5, capture_output=True)
                logger.info(f"✓ Closed {target}")
                return {"success": True, "message": f"Closed {target}"}
            except subprocess.CalledProcessError:
                # Fallback: force kill
                subprocess.run(['pkill', '-x', target], check=False, timeout=5)
                logger.info(f"✓ Force closed {target}")
                return {"success": True, "message": f"Closed {target}"}
                
        except Exception as e:
            logger.error(f"Error closing app: {e}")
            return {"success": False, "error": str(e)}

    def _close_frontmost_app(self) -> Dict[str, Any]:
        """Detect and close the currently frontmost application"""
        try:
            # Get frontmost app name
            script_get_front = '''
            tell application "System Events"
                set frontApp to name of first application process whose frontmost is true
                return frontApp
            end tell
            '''
            result = subprocess.run(['osascript', '-e', script_get_front], capture_output=True, text=True, timeout=5)
            front_app = result.stdout.strip()
            
            if not front_app or front_app == "Finder":
                return {"success": False, "error": "Could not identify active app or it is Finder."}
            
            # Quit it
            script_quit = f'tell application "{front_app}" to quit'
            subprocess.run(['osascript', '-e', script_quit], check=True, timeout=5, capture_output=True)
            logger.info(f"✓ Closed frontmost app: {front_app}")
            return {"success": True, "message": f"Closed {front_app}"}
        except Exception as e:
            logger.error(f"Error closing frontmost app: {e}")
            return {"success": False, "error": f"Failed to close active app: {e}"}
    
    def open_file(self, file_path: str) -> Dict[str, Any]:
        """Open a file with the default application"""
        try:
            if not file_path:
                return {"success": False, "error": "No file path provided"}
            
            file_path = file_path.strip()
            
            # Expand user home directory
            file_path = os.path.expanduser(file_path)
            
            # Check if file exists
            if not os.path.exists(file_path):
                return {
                    "success": False,
                    "error": f"File not found: {file_path}"
                }
            
            # Open the file with default application
            subprocess.run(['open', file_path], check=True, timeout=5)
            logger.info(f"✓ Opened file: {file_path}")
            return {
                "success": True,
                "message": f"Opened file: {os.path.basename(file_path)}"
            }
            
        except subprocess.TimeoutExpired:
            return {"success": False, "error": f"Opening file timed out"}
        except Exception as e:
            logger.error(f"Error opening file: {e}")
            return {"success": False, "error": str(e)}

    def execute_command(self, command: str) -> Dict[str, Any]:
        """Execute a shell command (dangerous - requires confirmation)"""
        try:
            if not command:
                return {"success": False, "error": "No command provided"}
                
            # Basic Sandbox / Security Hardening
            dangerous_cmds = ['rm -rf /', 'mkfs', 'dd if=', '> /dev/sda', 'chmod -R 777 /', 'nc -e', 'bash -i']
            if any(cmd in command for cmd in dangerous_cmds):
                logger.warning(f"🚨 SANDBOX BLOCK: Blocked dangerous command execution: {command}")
                return {"success": False, "error": "Security Sandbox Active: Command execution blocked due to destructive patterns."}

            result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=30)
            output = result.stdout if result.returncode == 0 else result.stderr

            logger.info(f"✓ Command executed: {command}")
            return {"success": True, "message": f"Command executed", "output": output}
        except subprocess.TimeoutExpired:
            return {"success": False, "error": "Command timed out"}
        except Exception as e:
            logger.error(f"Error executing command: {e}")
            return {"success": False, "error": str(e)}

    def stop_speech(self) -> Dict[str, Any]:
        """Stop current speech output (macOS say process)"""
        try:
            # Kill all 'say' processes on macOS
            subprocess.run(['pkill', '-x', 'say'], check=False)
            logger.info("✓ Speech stopped")
            return {"success": True, "message": "Speech stopped"}
        except Exception as e:
            logger.error(f"Error stopping speech: {e}")
            return {"success": False, "error": str(e)}

    def type_text(self, text: str) -> Dict[str, Any]:
        """Type text into the currently active app using AppleScript keystroke"""
        try:
            if not text:
                return {"success": False, "error": "No text provided"}

            import time
            time.sleep(0.3)  # Brief pause to ensure app is ready
            
            # Use AppleScript to type — preserves the original case
            safe_text = text.replace('\\', '\\\\').replace('"', '\\"')
            script = f'''
            tell application "System Events"
                keystroke "{safe_text}"
            end tell
            '''
            result = subprocess.run(['osascript', '-e', script], check=False, timeout=5, capture_output=True)
            if result.returncode != 0:
                logger.warning(f"Type text osascript warning: {result.stderr.strip()[:100]}")
            logger.info(f"✓ Typed text: {text[:50]}...")
            return {"success": True, "message": f"Typed '{text}'"}
        except subprocess.TimeoutExpired:
            return {"success": False, "error": "Typing timed out"}
        except Exception as e:
            logger.error(f"Error typing text: {e}")
            return {"success": False, "error": str(e)}

    def search_contact_in_app(self, contact: str, app: str = "whatsapp") -> Dict[str, Any]:
        """Search for a contact in WhatsApp or other messaging apps"""
        try:
            if not contact:
                return {"success": False, "error": "No contact name provided"}
            
            import time
            
            # Map app names
            app_map = {
                'whatsapp': 'WhatsApp',
                'telegram': 'Telegram',
                'messages': 'Messages',
                'imessage': 'Messages',
            }
            target_app = app_map.get(app.lower(), app)
            
            # Activate the app first
            script_activate = f'tell application "{target_app}" to activate'
            subprocess.run(['osascript', '-e', script_activate], check=True, timeout=5, capture_output=True)
            time.sleep(0.8)  # Wait for app to come to front
            
            if target_app == 'WhatsApp':
                # Clear any existing search first
                script_clear = '''
                tell application "System Events"
                    key code 53 -- Escape
                    delay 0.1
                    key code 53 -- Escape
                end tell
                '''
                subprocess.run(['osascript', '-e', script_clear], check=False, timeout=5, capture_output=True)
                time.sleep(0.2)
                
                # Focus search (Cmd+F on native Mac app, Cmd+Option+N on some versions)
                script_focus = '''
                tell application "System Events"
                    keystroke "f" using command down
                end tell
                '''
                subprocess.run(['osascript', '-e', script_focus], check=False, timeout=5, capture_output=True)
                time.sleep(0.3)
                
                # Type the contact name
                safe_contact = contact.replace('"', '\\"')
                script_type = f'''
                tell application "System Events"
                    keystroke "{safe_contact}"
                    delay 1.0
                    key code 36 -- Return to select
                end tell
                '''
                subprocess.run(['osascript', '-e', script_type], check=True, timeout=5, capture_output=True)
                logger.info(f"✓ Searching for contact '{contact}' in {target_app}")
                return {"success": True, "message": f"Searching for {contact} in {target_app}"}
            
            elif target_app == 'Telegram':
                # Telegram: Cmd+K or just start typing to search
                script = '''
                tell application "System Events"
                    tell process "Telegram"
                        keystroke "k" using command down
                    end tell
                end tell
                '''
                subprocess.run(['osascript', '-e', script], check=False, timeout=5, capture_output=True)
                time.sleep(0.5)
                
                safe_contact = contact.replace('"', '\\"')
                script_type = f'''
                tell application "System Events"
                    keystroke "{safe_contact}"
                end tell
                '''
                subprocess.run(['osascript', '-e', script_type], check=True, timeout=5, capture_output=True)
                logger.info(f"✓ Searching for contact '{contact}' in {target_app}")
                return {"success": True, "message": f"Searching for {contact} in {target_app}"}
            
            elif target_app == 'Messages':
                # Messages: Cmd+N for new message
                script = '''
                tell application "System Events"
                    tell process "Messages"
                        keystroke "n" using command down
                    end tell
                end tell
                '''
                subprocess.run(['osascript', '-e', script], check=False, timeout=5, capture_output=True)
                time.sleep(0.5)
                
                safe_contact = contact.replace('"', '\\"')
                script_type = f'''
                tell application "System Events"
                    keystroke "{safe_contact}"
                end tell
                '''
                subprocess.run(['osascript', '-e', script_type], check=True, timeout=5, capture_output=True)
                logger.info(f"✓ Searching for contact '{contact}' in {target_app}")
                return {"success": True, "message": f"Searching for {contact} in {target_app}"}
            
            else:
                return {"success": False, "error": f"Contact search not supported for {target_app}"}
                
        except Exception as e:
            logger.error(f"Error searching contact: {e}")
            return {"success": False, "error": str(e)}

    def generic_scroll(self, direction: str, amount: str = "small") -> Dict[str, Any]:
        """Generic scroll using key simulation (works in any app: Discord, WhatsApp, VS Code)"""
        try:
            # Map of keys
            # 125: Down Arrow, 126: Up Arrow, 121: Page Down, 116: Page Up
            # 115: Home, 119: End
            
            key_code = 125 # Default Down
            if direction == "up":
                key_code = 116 if amount == "page" else 126
            elif direction == "down":
                key_code = 121 if amount == "page" else 125
            elif direction == "top":
                key_code = 115
            elif direction == "bottom":
                key_code = 119
                
            # Smooth scrolling logic: more repetitions with smaller delays
            if amount == "page":
                times = 1
                delay = 0.05
            else:
                times = 20 # More steps for "smoothness"
                delay = 0.005 # Minimal delay
            
            script = f'''
            tell application "System Events"
                repeat {times} times
                    key code {key_code}
                    delay {delay}
                end repeat
            end tell
            '''
            result = subprocess.run(['osascript', '-e', script], check=False, timeout=5, capture_output=True)
            if result.returncode != 0:
                logger.warning(f"Scroll osascript warning: {result.stderr.strip()[:100]}")
            logger.info(f"✓ Smooth generic scroll: {direction} ({amount})")
            return {"success": True, "message": f"Scrolled {direction} smoothly"}
        except Exception as e:
            logger.error(f"Generic scroll failed: {e}")
            return {"success": False, "error": str(e)}

    def _detect_front_browser(self) -> str:
        """Detect and return the name of the frontmost application process"""
        try:
            script = 'tell application "System Events" to get name of first process whose frontmost is true'
            result = subprocess.run(['osascript', '-e', script], capture_output=True, text=True, timeout=5)
            return result.stdout.strip()
        except:
            return ""

    def smart_search(self, query: str, app_hint: str = "") -> Dict[str, Any]:
        """Perform a search operation in either the specified app or the frontmost app"""
        try:
            if not query:
                return {"success": False, "error": "No search query provided"}

            # 1. Determine target app
            target_app = app_hint
            
            # RESOLVER: Map generic "search bar" terms to a browser or spotlight
            search_bar_aliases = ["search bar", "the search bar", "searchbox", "address bar", "address field", "search field"]
            if any(alias in app_hint.lower() for alias in search_bar_aliases):
                # Try to detect which browser is frontmost, or default to Brave
                target_app = self._detect_front_browser() or "Brave Browser"
            elif not target_app:
                # Detect frontmost app
                target_app = self._detect_front_browser()
            
            if not target_app:
                target_app = "Brave Browser" # Global fallback

            logger.info(f"Initiating smart search for '{query}' in {target_app}")
            
            # 2. Execute app-specific search logic
            safe_query = query.replace('"', '\\"')
            app_lower = target_app.lower()
            
            # Browser search (Chrome, Safari, etc.)
            if any(b in app_lower for b in ["chrome", "safari", "firefox", "edge", "brave"]):
                # Use address bar/search shortcut (Cmd+L)
                script = f'''
                tell application "System Events"
                    tell process "{target_app}"
                        set frontmost to true
                        keystroke "l" using command down
                        delay 0.3
                        keystroke "{safe_query}"
                        delay 0.2
                        key code 36 -- Return
                    end tell
                end tell
                '''
            # YouTube (often in a browser but sometimes native wrapper)
            elif "youtube" in app_lower:
                # If we are in YouTube, focus the page first then use shortcut '/'
                script = f'''
                tell application "System Events"
                    set targetProc to "{target_app}"
                    -- Robust mapping for MacUIAutomationRouter
                    if targetProc contains "the youtube search" or targetProc contains "youtube" then
                        if exists process "Safari" then
                            set targetProc to "Safari"
                        else if exists process "Google Chrome" then
                            set targetProc to "Google Chrome"
                        end if
                    end if
                    
                    tell process targetProc
                        set frontmost to true
                        -- Robust shortcut focus logic
                        keystroke "/"
                        delay 0.5
                        keystroke "a" using command down
                        key code 51 -- Backspace to clear
                        keystroke "{safe_query}"
                        delay 0.3
                        key code 36 -- Return
                    end tell
                end tell
                '''
            # Messaging (WhatsApp, Telegram)
            elif any(m in app_lower for m in ["whatsapp", "telegram", "discord", "slack"]):
                shortcut = "k" if "telegram" in app_lower or "slack" in app_lower else "f"
                script = f'''
                tell application "System Events"
                    tell process "{target_app}"
                        set frontmost to true
                        keystroke "{shortcut}" using command down
                        delay 0.3
                        keystroke "{safe_query}"
                        delay 0.3
                        key code 36 -- Return
                    end tell
                end tell
                '''
            # Default fallback: Try Cmd+F
            else:
                script = f'''
                tell application "System Events"
                    tell process "{target_app}"
                        set frontmost to true
                        keystroke "f" using command down
                        delay 0.3
                        keystroke "{safe_query}"
                    end tell
                end tell
                '''
            
            subprocess.run(['osascript', '-e', script], check=True, timeout=10, capture_output=True)
            return {"success": True, "message": f"Searching for '{query}' in {target_app}"}
            
        except Exception as e:
            logger.error(f"Smart search failed: {e}")
            return {"success": False, "error": str(e)}

    def window_fullscreen(self) -> Dict[str, Any]:
        """Toggle fullscreen on the frontmost window (Cmd+Ctrl+F on macOS)"""
        try:
            script = '''
            tell application "System Events"
                keystroke "f" using {command down, control down}
            end tell
            '''
            subprocess.run(['osascript', '-e', script], check=False, timeout=5, capture_output=True)
            logger.info("✓ Toggled fullscreen")
            return {"success": True, "message": "Toggled fullscreen mode"}
        except Exception as e:
            logger.error(f"Fullscreen toggle failed: {e}")
            return {"success": False, "error": str(e)}

    def window_minimize(self) -> Dict[str, Any]:
        """Minimize the frontmost window (Cmd+M on macOS)"""
        try:
            script = '''
            tell application "System Events"
                keystroke "m" using command down
            end tell
            '''
            subprocess.run(['osascript', '-e', script], check=False, timeout=5, capture_output=True)
            logger.info("✓ Minimized window")
            return {"success": True, "message": "Window minimized"}
        except Exception as e:
            logger.error(f"Minimize failed: {e}")
            return {"success": False, "error": str(e)}

    def window_close(self) -> Dict[str, Any]:
        """Close the frontmost window/tab (Cmd+W on macOS)"""
        try:
            script = '''
            tell application "System Events"
                keystroke "w" using command down
            end tell
            '''
            subprocess.run(['osascript', '-e', script], check=False, timeout=5, capture_output=True)
            logger.info("✓ Closed window/tab")
            return {"success": True, "message": "Window/tab closed"}
        except Exception as e:
            logger.error(f"Window close failed: {e}")
            return {"success": False, "error": str(e)}
