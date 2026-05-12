"""
Music Player Skill
Control Spotify, Apple Music, YouTube Music, and local audio
"""

import subprocess
import os
from pathlib import Path
from typing import Dict, Any, Optional
from utils.logger import get_logger

logger = get_logger(__name__)


class MusicPlayer:
    """Handle music playback control - supports multiple services"""

    def __init__(self):
        logger.info("Music player initialized")
        # Music file extensions
        self.audio_extensions = {'.mp3', '.m4a', '.flac', '.wav', '.aac', '.ogg'}
        # Common music apps on macOS
        self.music_apps = {
            'spotify': 'Spotify',
            'music': 'Music',
            'itunes': 'iTunes',
            'vlc': 'VLC',
            'youtube music': 'Google Chrome',
            'apple music': 'Music'
        }

    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a music action"""
        try:
            if action_type == "music_play":
                return self.play(params.get("query", ""))
            elif action_type == "music_control":
                return self.control(params.get("action", "play"))
            else:
                return {"success": False, "error": f"Unknown music action: {action_type}"}
        except Exception as e:
            logger.error(f"Music error: {e}")
            return {"success": False, "error": str(e)}

    def play(self, query: str) -> Dict[str, Any]:
        """Play music - prioritizes YouTube via tab reuse (NO new tabs)"""
        try:
            if not query:
                return {"success": False, "error": "No query provided"}

            query = query.strip()
            
            # Method 0: Context-aware playback (e.g., "play the first one", "play it")
            context_keywords = ["first", "top", "play it", "play that", "play this", "the one"]
            browser = self._get_active_browser()
            if any(kw in query_lower for kw in context_keywords) and len(query_lower.split()) <= 4:
                logger.info(f"🎯 Context-aware playback triggered for: {query}")
                self._autoclick_first_youtube_result(browser)
                return {"success": True, "message": "Playing top result from current page"}

            # Method 1: Try to play from local files first
            local_result = self._play_local_file(query)
            if local_result["success"]:
                return local_result

            # Method 2: Play on YouTube via tab-reuse (PRIMARY method)
            yt_result = self._play_youtube_tab_reuse(query)
            if yt_result["success"]:
                return yt_result

            # Method 3: Try Spotify (if installed)
            spotify_result = self._play_spotify(query)
            if spotify_result["success"]:
                return spotify_result
            
            # Method 4: Try Apple Music
            apple_result = self._play_apple_music(query)
            if apple_result["success"]:
                return apple_result
            
            # Method 5: Final fallback — open YouTube in active tab
            return self._play_browser_fallback(query)

        except Exception as e:
            logger.error(f"Error playing music: {e}")
            return {"success": False, "error": str(e)}

    def _get_active_browser(self) -> str:
        """Detect which browser is currently active"""
        try:
            script = 'tell application "System Events" to get name of first process whose frontmost is true'
            res = subprocess.run(['osascript', '-e', script], capture_output=True, text=True, timeout=5)
            out = res.stdout.strip()
            if "Safari" in out: return "Safari"
            if "Chrome" in out: return "Google Chrome"
            if "Brave" in out: return "Brave Browser"
        except Exception:
            pass
        return "Safari"

    def _play_youtube_tab_reuse(self, query: str) -> Dict[str, Any]:
        """Play on YouTube by reusing existing YouTube tab or using active tab (NO NEW TABS)"""
        try:
            encoded_query = query.replace(' ', '+')
            url = f"https://www.youtube.com/results?search_query={encoded_query}"
            safe_url = url.replace('"', '\\"')
            browser = self._get_active_browser()

            # Step 1: Try to find and reuse existing YouTube tab
            if browser in ["Google Chrome", "Brave Browser"]:
                reuse_script = f'''
                set found to false
                tell application "{browser}"
                    repeat with w in windows
                        set tIdx to 0
                        repeat with t in tabs of w
                            set tIdx to tIdx + 1
                            if URL of t contains "youtube.com" then
                                set URL of t to "{safe_url}"
                                set active tab index of w to tIdx
                                set index of w to 1
                                activate
                                set found to true
                                exit repeat
                            end if
                        end repeat
                        if found then exit repeat
                    end repeat
                end tell
                return found
                '''
            else:
                reuse_script = f'''
                set found to false
                tell application "Safari"
                    repeat with w in windows
                        repeat with t in tabs of w
                            if URL of t contains "youtube.com" then
                                set URL of t to "{safe_url}"
                                set current tab of w to t
                                set index of w to 1
                                activate
                                set found to true
                                exit repeat
                            end if
                        end repeat
                        if found then exit repeat
                    end repeat
                end tell
                return found
                '''

            res = subprocess.run(['osascript', '-e', reuse_script], capture_output=True, text=True, timeout=10)
            tab_reused = "true" in res.stdout.lower()

            # Step 2: If no YouTube tab found, navigate in active tab
            if not tab_reused:
                if browser in ["Google Chrome", "Brave Browser"]:
                    nav_script = f'''
                    tell application "{browser}"
                        activate
                        if (count of windows) > 0 then
                            set URL of active tab of front window to "{safe_url}"
                        else
                            make new window
                            set URL of active tab of front window to "{safe_url}"
                        end if
                    end tell
                    '''
                else:
                    nav_script = f'''
                    tell application "Safari"
                        activate
                        if (count of windows) > 0 then
                            set URL of current tab of front window to "{safe_url}"
                        else
                            make new document
                            set URL of current tab of front window to "{safe_url}"
                        end if
                    end tell
                    '''
                subprocess.run(['osascript', '-e', nav_script], check=False, timeout=10)

            # Step 3: Wait for results and auto-click first video
            import time
            time.sleep(3.0)
            self._autoclick_first_youtube_result(browser)

            logger.info(f"✓ Playing on YouTube (tab reuse): {query}")
            return {"success": True, "message": f"Playing {query} on YouTube"}

        except Exception as e:
            logger.warning(f"YouTube tab-reuse playback failed: {e}")
            return {"success": False, "error": str(e)}

    def _autoclick_first_youtube_result(self, browser: str):
        """Use JavaScript to auto-click the first real video result on YouTube"""
        js_code = """(function(){
            var selectors = [
                'ytd-video-renderer a#video-title',
                'ytd-rich-item-renderer a#video-title',
                'ytd-compact-video-renderer a#video-title',
                'a#video-title'
            ];
            for (var s of selectors) {
                var found = document.querySelectorAll(s);
                for (var el of found) {
                    var r = el.getBoundingClientRect();
                    if (r.height > 5 && r.width > 5) {
                        if (!el.closest('ytd-ad-slot-renderer')) {
                            el.removeAttribute('target');
                            el.scrollIntoView({behavior:'smooth',block:'center'});
                            setTimeout(function(){el.click();},300);
                            return 'ok';
                        }
                    }
                }
            }
            var fb = document.querySelector('a#video-title');
            if (fb) { fb.click(); return 'fallback_ok'; }
            return 'not_found';
        })()"""
        safe_js = js_code.replace('"', '\\"').replace('\n', ' ')
        if browser in ["Google Chrome", "Brave Browser"]:
            script = f'tell application "{browser}" to tell active tab of front window to execute javascript "{safe_js}"'
        else:
            script = f'tell application "Safari" to do JavaScript "{safe_js}" in current tab of front window'
        try:
            subprocess.run(['osascript', '-e', script], capture_output=True, text=True, timeout=10)
        except Exception as e:
            logger.warning(f"YouTube auto-click JS failed: {e}")

    def _play_local_file(self, query: str) -> Dict[str, Any]:
        """Search and play local music files"""
        try:
            music_dirs = [
                Path.home() / "Music",
                Path.home() / "Downloads",
            ]
            query_lower = query.lower()
            for music_dir in music_dirs:
                if not music_dir.exists():
                    continue
                for audio_file in music_dir.rglob('*'):
                    if audio_file.suffix.lower() in self.audio_extensions:
                        if query_lower in audio_file.stem.lower():
                            subprocess.run(['open', str(audio_file)], check=False, timeout=5)
                            logger.info(f"✓ Playing local file: {audio_file.name}")
                            return {"success": True, "message": f"Playing local music: {audio_file.stem}"}
            return {"success": False, "error": "Local file not found"}
        except Exception as e:
            logger.warning(f"Local file playback failed: {e}")
            return {"success": False, "error": str(e)}

    def _play_spotify(self, query: str) -> Dict[str, Any]:
        """Play song on Spotify - works within existing app"""
        try:
            result = subprocess.run(['mdfind', '-name', 'Spotify.app'], capture_output=True, timeout=5)
            if not result.stdout:
                return {"success": False, "error": "Spotify not installed"}
            safe_query = query.replace('"', '\\"')
            script = f'''
            tell application "Spotify"
                if not running then activate
                delay 1
                activate
                delay 1
                tell application "System Events"
                    key code 37 using {{command down}}
                    delay 0.5
                    type "{safe_query}"
                    delay 0.5
                    key code 36
                    delay 2
                    key code 48
                    delay 0.5
                    key code 36
                    delay 1
                end tell
            end tell
            '''
            subprocess.run(['osascript', '-e', script], check=False, timeout=15)
            logger.info(f"✓ Playing on Spotify: {query}")
            return {"success": True, "message": f"Playing on Spotify: {query}"}
        except Exception as e:
            logger.warning(f"Spotify playback failed: {e}")
            return {"success": False, "error": str(e)}

    def _play_apple_music(self, query: str) -> Dict[str, Any]:
        """Play song on Apple Music - works within Music app"""
        try:
            safe_query = query.replace('"', '\\"')
            script = f'''
            tell application "Music"
                if not running then activate
                delay 1
                activate
                tell application "System Events"
                    key code 3 using {{command down}}
                    delay 1
                    type "{safe_query}"
                    delay 1
                    key code 125
                    delay 0.5
                    key code 36
                    delay 1
                end tell
            end tell
            '''
            subprocess.run(['osascript', '-e', script], check=False, timeout=10)
            logger.info(f"✓ Playing on Apple Music: {query}")
            return {"success": True, "message": f"Playing on Apple Music: {query}"}
        except Exception as e:
            logger.warning(f"Apple Music playback failed: {e}")
            return {"success": False, "error": str(e)}

    def _play_browser_fallback(self, query: str) -> Dict[str, Any]:
        """Fallback: Play on YouTube using active tab (NO NEW WINDOWS)"""
        try:
            encoded_query = query.replace(' ', '+')
            url = f"https://www.youtube.com/results?search_query={encoded_query}"
            safe_url = url.replace('"', '\\"')
            browser = self._get_active_browser()
            
            if browser in ["Google Chrome", "Brave Browser"]:
                script = f'''
                tell application "{browser}"
                    activate
                    if (count of windows) > 0 then
                        set URL of active tab of front window to "{safe_url}"
                    else
                        make new window
                        set URL of active tab of front window to "{safe_url}"
                    end if
                end tell
                '''
            else:
                script = f'''
                tell application "Safari"
                    activate
                    if (count of windows) > 0 then
                        set URL of current tab of front window to "{safe_url}"
                    else
                        make new document
                        set URL of current tab of front window to "{safe_url}"
                    end if
                end tell
                '''
            subprocess.run(['osascript', '-e', script], check=False, timeout=10)
            
            import time
            time.sleep(3.0)
            self._autoclick_first_youtube_result(browser)
            
            logger.info(f"✓ Playing via browser fallback: {query}")
            return {"success": True, "message": f"Playing {query} on YouTube"}
        except Exception as e:
            logger.warning(f"Browser fallback playback failed: {e}")
            return {"success": False, "error": str(e)}

    def control(self, action: str) -> Dict[str, Any]:
        """Control music playback"""
        try:
            action_lower = action.lower()

            if action_lower == "play":
                script = 'tell application "Music" to play'
            elif action_lower == "pause":
                script = 'tell application "Music" to pause'
            elif action_lower == "next":
                script = 'tell application "Music" to next track'
            elif action_lower == "previous":
                script = 'tell application "Music" to previous track'
            else:
                return {"success": False, "error": f"Unknown action: {action}"}

            subprocess.run(['osascript', '-e', script], check=False)
            logger.info(f"✓ Music {action}")
            return {"success": True, "message": f"Music {action}"}

        except Exception as e:
            logger.error(f"Error controlling music: {e}")
            return {"success": False, "error": str(e)}
