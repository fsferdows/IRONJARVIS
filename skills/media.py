"""
Media Controller Skill - Session Persistence Overhaul
Handle YouTube, music playback, and media streaming with strict tab-reuse logic.
"""

import subprocess
import webbrowser
import time
from typing import Dict, Any
from utils.logger import get_logger
from config.settings import Settings

logger = get_logger(__name__)
settings = Settings()


class MediaController:
    """Handle media playback with strict session awareness and zero-clutter tab management"""

    def __init__(self):
        self.has_yt_dlp = self._check_yt_dlp()
        logger.info(f"Media controller initialized (yt-dlp available: {self.has_yt_dlp})")

    def _check_yt_dlp(self) -> bool:
        """Check if yt-dlp is installed"""
        try:
            subprocess.run(['which', 'yt-dlp'], capture_output=True, check=True)
            return True
        except Exception:
            return False

    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a media action with session priority"""
        try:
            if action_type == "youtube_play":
                return self.play_youtube(params.get("query", ""))
            elif action_type == "youtube_search":
                return self.play_youtube(params.get("query", ""))
            elif action_type == "youtube_search_and_play":
                # Delegate to browser controller's advanced search-and-play
                return self._youtube_search_and_play(params)
            elif action_type == "youtube_play_first_result":
                return self.youtube_play_nth_result({"index": 0})
            elif action_type == "media_open":
                return self.open_media_app(params.get("app", ""))
            elif action_type == "media_play_song":
                return self.play_song_on_youtube(params.get("query", ""))
            elif action_type == "youtube_play_nth_result":
                return self.youtube_play_nth_result(params)
            elif action_type == "play_music_on_youtube":
                return self.play_music_on_youtube(params.get("url", ""))
            elif action_type == "youtube_cli_search":
                return self.search_on_youtube(params.get("query", ""))
            elif action_type == "open_link":
                return self.open_link(params.get("url", ""))
            elif action_type == "youtube_scroll_down":
                return self.scroll_youtube("down")
            elif action_type == "youtube_scroll_up":
                return self.scroll_youtube("up")
            elif action_type == "youtube_click":
                return self.youtube_click_element(params)
            elif action_type == "youtube_back":
                return self.navigate_browser("back")
            elif action_type in ["media_toggle_playback", "youtube_pause", "media_pause", "media_play", "youtube_resume"]:
                return self.toggle_playback()
            elif action_type == "youtube_volume_up":
                return self.youtube_volume(delta=params.get("delta", 10))
            elif action_type == "youtube_volume_down":
                return self.youtube_volume(delta=-params.get("delta", 10))
            elif action_type == "youtube_volume":
                return self.youtube_volume(
                    delta=params.get("delta", 0),
                    mute=params.get("mute"),
                    absolute=params.get("absolute") or params.get("value")
                )
            elif action_type == "youtube_volume_mute":
                return self.youtube_volume(mute=True)
            elif action_type == "youtube_volume_unmute":
                return self.youtube_volume(mute=False)
            else:
                return {"success": False, "error": f"Unknown media action: {action_type}"}

        except Exception as e:
            logger.error(f"Media error: {e}")
            return {"success": False, "error": str(e)}

    def play_youtube(self, query: str) -> Dict[str, Any]:
        """Strict session-based YouTube interaction — NO NEW WINDOWS if not needed"""
        try:
            if not query:
                if self._activate_existing_youtube_tab():
                    return {"success": True, "message": "Activating your YouTube session."}
                query = "trending"

            # Attempt to update existing tab first (Session persistence)
            if self._update_existing_youtube_tab(query):
                logger.info(f"Updated existing YouTube tab for: {query}")
                # After search results load, auto-click first result
                time.sleep(2.5)
                self._autoplay_first_youtube_result_js()
                return {"success": True, "message": f"Playing {query} on YouTube."}

            # If no existing tab, open in the active browser's current tab
            search_url = f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
            
            browser = self._get_front_browser()
            if self._navigate_active_tab(browser, search_url):
                logger.info(f"Navigated active {browser} tab to YouTube: {query}")
                # Auto-click first result after page loads
                time.sleep(3.0)
                self._autoplay_first_youtube_result_js()
                return {"success": True, "message": f"Playing {query} on YouTube."}

            # Fallback — still reuse tab
            webbrowser.open(search_url)
            return {"success": True, "message": f"Playing {query} on YouTube."}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _youtube_search_and_play(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Search YouTube and auto-click the first real video result (no ads)"""
        query = params.get('query', '')
        if not query:
            return {"success": False, "error": "No query provided"}
        return self.play_youtube(query)

    def play_song_on_youtube(self, query: str) -> Dict[str, Any]:
        music_query = f"{query} music" if "music" not in query.lower() else query
        return self.play_youtube(music_query)

    def play_music_on_youtube(self, url: str) -> Dict[str, Any]:
        try:
            from pytube import YouTube
            yt = YouTube(url)
            stream = yt.streams.first()
            path = stream.download(output_path="/tmp")
            # Automatically play using default player
            subprocess.run(['open', path])
            return {"success": True, "message": f"Downloaded and playing: {yt.title}"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def search_on_youtube(self, search_query: str) -> Dict[str, Any]:
        try:
            from youtubesearchpython import VideosSearch
            vs = VideosSearch(search_query, limit=10)
            results = []
            for video in vs.result()["result"]:
                results.append(f"{video['title']} - {video.get('link', '')}")
            return {"success": True, "message": "YouTube Search Results", "results": results}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def open_link(self, link: str) -> Dict[str, Any]:
        try:
            webbrowser.open(link)
            return {"success": True, "message": f"Opened link: {link}"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _run_applescript(self, script: str, timeout: int = 10) -> tuple:
        """Run AppleScript, return (success: bool, stdout: str)"""
        try:
            result = subprocess.run(
                ['osascript', '-e', script],
                capture_output=True, text=True, timeout=timeout
            )
            stdout = result.stdout.strip()
            stderr = result.stderr.strip()
            
            # Check for Brave's JS restriction
            if "JavaScript from Apple Events" in stderr or "error 12" in stderr:
                logger.error("🛑 BRAVE JS RESTRICTION: JS injection is disabled.")
                msg = ("Brave Browser has 'Allow JavaScript from Apple Events' disabled. "
                       "Please enable it in: View -> Developer -> Allow JavaScript from Apple Events.")
                return False, f"ERROR_BRAVE_JS_DISABLED: {msg}"
            
            success = result.returncode == 0
            return success, stdout if success else stderr
        except Exception as e:
            logger.error(f"AppleScript error: {e}")
            return False, str(e)

    def _get_front_browser(self) -> str:
        """Get the frontmost browser (Safari, Google Chrome, or Brave Browser)"""
        ok, out = self._run_applescript('tell application "System Events" to get name of first process whose frontmost is true')
        if not ok: return "Brave Browser" # Default
        
        if "Safari" in out: return "Safari"
        if "Chrome" in out: return "Google Chrome"
        if "Brave" in out: return "Brave Browser"
        return "Brave Browser" 


    def _navigate_active_tab(self, browser: str, url: str) -> bool:
        """Force active tab to navigate to URL"""
        safe_url = url.replace('"', '\\"')
        if browser in ["Google Chrome", "Brave Browser"]:
            script = f'''
            tell application "{browser}"
                if (count of windows) > 0 then
                    set URL of active tab of front window to "{safe_url}"
                    activate
                    return true
                end if
            end tell
            return false
            '''
        else:
            script = f'''
            tell application "Safari"
                if (count of windows) > 0 then
                    set URL of current tab of front window to "{safe_url}"
                    activate
                    return true
                end if
            end tell
            return false
            '''
        res = subprocess.run(['osascript', '-e', script], capture_output=True, text=True)
        return "true" in res.stdout.lower()

    def _activate_existing_youtube_tab(self) -> bool:
        browser = self._get_front_browser()
        if browser in ["Google Chrome", "Brave Browser"]:
            script = f'''
            set found to false
            tell application "{browser}"
                repeat with w in windows
                    set tIdx to 0
                    repeat with t in tabs of w
                        set tIdx to tIdx + 1
                        if URL of t contains "youtube.com" then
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
            script = '''
            set found to false
            tell application "Safari"
                repeat with w in windows
                    repeat with t in tabs of w
                        if URL of t contains "youtube.com" then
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
        res = subprocess.run(['osascript', '-e', script], capture_output=True, text=True)
        return "true" in res.stdout.lower()

    def _update_existing_youtube_tab(self, query: str) -> bool:
        new_url = f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
        safe_url = new_url.replace('"', '\\"')
        browser = self._get_front_browser()
        if browser in ["Google Chrome", "Brave Browser"]:
            script = f'''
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
            script = f'''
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
        res = subprocess.run(['osascript', '-e', script], capture_output=True, text=True)
        return "true" in res.stdout.lower()

    def youtube_play_nth_result(self, params: Dict[str, Any]) -> Dict[str, Any]:
        index = params.get("index", 0)
        browser = self._get_front_browser()
        
        js_code = f"""
            (function() {{
                var selectors = [
                    'ytd-video-renderer a#video-title', 
                    'ytd-grid-video-renderer a#video-title', 
                    '#contents ytd-video-renderer a#thumbnail',
                    'a.ytd-video-renderer',
                    'a#video-title'
                ];
                var videos = [];
                selectors.forEach(s => {{
                    var found = document.querySelectorAll(s);
                    if (found.length > 0) {{
                        Array.from(found).forEach(v => {{
                            if (!videos.includes(v)) videos.push(v);
                        }});
                    }}
                }});
                if (videos.length > {index}) {{ 
                    videos[{index}].removeAttribute('target');
                    videos[{index}].click();
                    return true; 
                }}
                return false;
            }})()
        """
        
        safe_js = js_code.replace('"', '\\"')
        if browser in ["Google Chrome", "Brave Browser"]:
            script = f'tell application "{browser}" to tell active tab of front window to execute javascript "{safe_js}"'
        else:
            script = f'tell application "Safari" to do JavaScript "{safe_js}" in current tab of front window'
            
        try:
            subprocess.run(['osascript', '-e', script])
            return {"success": True, "message": f"Playing result {index+1}"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def scroll_youtube(self, direction: str) -> Dict[str, Any]:
        key_code = 125 if direction == "down" else 126
        script = f'''
        tell application "System Events"
            key code {key_code}
            delay 0.2
            key code {key_code}
        end tell
        '''
        subprocess.run(['osascript', '-e', script])
        return {"success": True, "message": f"Scrolled {direction}"}

    def youtube_click_element(self, params: Dict[str, Any]) -> Dict[str, Any]:
        selector = params.get("selector", "a#video-title")
        browser = self._get_front_browser()
        safe_selector = selector.replace("'", "\\'")
        
        if browser in ["Google Chrome", "Brave Browser"]:
            script = f'tell application "{browser}" to tell active tab of front window to execute javascript "document.querySelector(\'{safe_selector}\').click();"'
        else:
            script = f'tell application "Safari" to do JavaScript "document.querySelector(\'{safe_selector}\').click();" in current tab of front window'
            
        subprocess.run(['osascript', '-e', script])
        return {"success": True, "message": "Clicked"}

    def navigate_browser(self, direction: str) -> Dict[str, Any]:
        key = 123 if direction == "back" else 124
        script = f'''
        tell application "System Events"
            key code {key} using {{command down}}
        end tell
        '''
        subprocess.run(['osascript', '-e', script])
        return {"success": True, "message": f"Navigated {direction}"}

    def _autoplay_first_youtube_result(self):
        script = '''
        tell application "System Events"
            key code 36 -- Enter
        end tell
        '''
        subprocess.run(['osascript', '-e', script])

    def _autoplay_first_youtube_result_js(self):
        """Use precise JavaScript to click the first real video result on YouTube (avoiding ads)"""
        browser = self._get_front_browser()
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
        
        ok, out = self._run_applescript(script)
        if ok and "ok" in str(out).lower():
            logger.info("Auto-clicked first YouTube video result via JS")
        else:
            logger.warning(f"YouTube auto-click JS result: {out}")

    def search_youtube(self, query: str) -> Dict[str, Any]:
        return self.play_youtube(query)

    def open_media_app(self, app: str) -> Dict[str, Any]:
        subprocess.run(['open', '-a', app])
        return {"success": True, "message": f"Opened {app}"}

    def toggle_playback(self) -> Dict[str, Any]:
        """Toggle playback of the active YouTube video or any video playing"""
        self._activate_existing_youtube_tab()
        browser = self._get_front_browser()
        
        # Toggle via JS
        js_code = "var v = document.querySelector('video'); if(v) { if(v.paused) v.play(); else v.pause(); }"
        safe_js = js_code.replace('"', '\\"')
        
        if browser in ["Google Chrome", "Brave Browser"]:
            script = f'tell application "{browser}" to tell active tab of front window to execute javascript "{safe_js}"'
        else:
            script = f'tell application "Safari" to do JavaScript "{safe_js}" in current tab of front window'
            
        ok, out = self._run_applescript(script)
        if not ok:
            return {"success": False, "error": out}
        return {"success": True, "message": "Playback toggled."}

    def youtube_volume(self, delta: int = 0, mute: bool = None, absolute: int = None) -> Dict[str, Any]:
        """Adjust YouTube volume via JavaScript - handles relative and absolute values"""
        self._activate_existing_youtube_tab()
        browser = self._get_front_browser()
        
        if mute is not None:
            js_code = f"var v = document.querySelector('video'); if(v) v.muted = {'true' if mute else 'false'};"
        elif absolute is not None:
            # Set volume to absolute percentage (0.0 to 1.0)
            target = max(0, min(1, absolute / 100))
            js_code = f"var v = document.querySelector('video'); if(v) v.volume = {target};"
        else:
            # Change volume by delta
            js_code = f"var v = document.querySelector('video'); if(v) v.volume = Math.max(0, Math.min(1, v.volume + ({delta}/100)));"
            
        safe_js = js_code.replace('"', '\\"')
        if browser in ["Google Chrome", "Brave Browser"]:
            script = f'tell application "{browser}" to tell active tab of front window to execute javascript "{safe_js}"'
        else:
            script = f'tell application "Safari" to do JavaScript "{safe_js}" in current tab of front window'
            
        ok, out = self._run_applescript(script)
        if not ok:
            return {"success": False, "error": out}
            
        message = f"Mute: {mute}" if mute is not None else (f"Volume set to {absolute}%" if absolute is not None else f"Volume adjusted ({delta}% change)")
        return {"success": True, "message": message}
