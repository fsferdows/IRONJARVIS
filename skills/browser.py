"""
Browser Control Skill
Web browsing and automation - FULL interaction support
Handles: search, navigate, scroll, click, tab management, keyboard input
"""

import subprocess
import webbrowser
import time
import os
from typing import Dict, Any, Optional
from urllib.parse import urlparse
from utils.logger import get_logger

logger = get_logger(__name__)


class BrowserController:
    """Handles ALL web browsing operations — scroll, click, navigate, tab management"""
    
    def __init__(self):
        self.driver = None
        self.headless = False
    
    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute browser action — comprehensive routing"""
        
        action_map = {
            # Core navigation
            'browser_search': self.search_web,
            'browser_navigate': self.navigate_to_url,
            'browser_open': self.open_browser,
            'browser_close': self.close_browser,
            'browser_screenshot': self.take_screenshot,

            # YouTube (routed here from brain)
            'youtube_play': self.play_youtube,
            'youtube_search': self.search_youtube,

            # Scroll
            'browser_scroll': self.scroll_page,

            # Navigation controls
            'browser_go_back': self.go_back,
            'browser_go_forward': self.go_forward,
            'browser_refresh': self.refresh_page,

            # Click / interact
            'browser_click_result': self.click_result_by_index,
            'browser_click_text': self.click_by_text,

            # Tab management
            'browser_new_tab': self.new_tab,
            'browser_close_tab': self.close_tab,
            'browser_next_tab': self.next_tab,
            'browser_prev_tab': self.prev_tab,

            # Keyboard input
            'browser_type_text': self.type_text,
            'browser_press_key': self.press_key,
            'browser_summarize': self.summarize_page,
            'browser_extract_links': self.extract_links,
            # Dashboard intelligence extraction
            'browser_read_dashboard': self.read_dashboard_panels,
            'browser_action': self.open_browser,
            'open_browser_url': self.navigate_to_url,
        }
        
        handler = action_map.get(action_type)
        if handler:
            return handler(params)
        else:
            return {"success": False, "error": f"Unknown browser action: {action_type}"}
    
    # ═══════════════════════════════════════════════════════════════════════
    #  DASHBOARD INTELLIGENCE
    # ═══════════════════════════════════════════════════════════════════════

    def read_dashboard_panels(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Extract content from dashboard panels (BD Army Portal optimization)"""
        try:
            browser = self._get_active_browser()
            
            # This JS script is designed to find 'panels' or 'cards' or 'sections'
            # and extract meaningful text from them.
            js_code = """
            (function() {
                var panels = document.querySelectorAll('.panel, .card, section, [role="region"], .dashboard-panel');
                if (panels.length === 0) {
                    // Fallback to reading by headers
                    panels = document.querySelectorAll('h1, h2, h3');
                }
                
                var results = [];
                panels.forEach(function(p, i) {
                    var title = p.querySelector('h1, h2, h3, .title, .header') ? 
                                p.querySelector('h1, h2, h3, .title, .header').innerText : 
                                'Panel ' + (i+1);
                    var body = p.innerText.replace(title, '').trim();
                    
                    // Clean up body (remove extra newlines, limited to 200 chars per panel for speech)
                    var cleanBody = body.split('\\n').filter(l => l.trim().length > 5).slice(0, 3).join('. ');
                    
                    if (cleanBody.length > 10) {
                        results.push(title + ": " + cleanBody);
                    }
                });
                
                return results.slice(0, 6).join(' | ');
            })()
            """
            
            safe_js = js_code.replace('"', '\\"').replace('\\n', '\\\\n')
            
            if browser == "Safari":
                script = f'tell application "Safari" to do JavaScript "{safe_js}" in current tab of front window'
            else:
                script = f'tell application "{browser}" to tell active tab of front window to execute javascript "{safe_js}"'
            
            ok, out = self._run_applescript(script)
            if ok and out:
                return {"success": True, "content": out, "message": "Dashboard panels scanned successfully."}
            
            # Fallback to general page summary if no panels found
            summary = self.summarize_page({})
            return summary
            
        except Exception as e:
            logger.error(f"Failed to read dashboard: {e}")
            return {"success": False, "error": str(e)}
    
    # ═══════════════════════════════════════════════════════════════════════
    #  APPLESCRIPT HELPER — runs AppleScript and returns success/failure
    # ═══════════════════════════════════════════════════════════════════════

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
                logger.warning("BRAVE JS RESTRICTION: JS injection is disabled in Brave. Proceeding with UI Fallback.")
                return False, ""
            
            success = result.returncode == 0
            return success, stdout if success else stderr
        except subprocess.TimeoutExpired:
            logger.warning("AppleScript timed out")
            return False, ""
        except Exception as e:
            logger.error(f"AppleScript error: {e}")
            return False, ""

    def _get_active_browser(self, preferred: Optional[str] = None) -> str:
        """Detect which browser is currently frontmost or running. Prefer Safari, then Chrome."""
        
        if preferred:
            pref = preferred.lower()
            if "brave" in pref: return "Brave Browser"
            if "chrome" in pref: return "Google Chrome"
            if "safari" in pref: return "Safari"
            if "firefox" in pref: return "Firefox"

        # Check if Safari is frontmost
        script = '''
        tell application "System Events"
            set frontApp to name of first application process whose frontmost is true
        end tell
        return frontApp
        '''
        ok, front = self._run_applescript(script)
        if ok:
            if "Safari" in front:
                return "Safari"
            if "Chrome" in front or "Google Chrome" in front:
                return "Google Chrome"
            if "Brave" in front:
                return "Brave Browser"
        
        # Check what's actually running
        running_browsers = []
        for browser in ["Brave Browser", "Google Chrome", "Safari"]:
            chk = f'tell application "System Events" to (name of processes) contains "{browser}"'
            ok, out = self._run_applescript(chk)
            if ok and "true" in out.lower():
                running_browsers.append(browser)
        
        if running_browsers:
            return running_browsers[0]
            
        return "Safari" # Default fallback

    # ═══════════════════════════════════════════════════════════════════════
    #  TAB REUSE — find and update existing tabs
    # ═══════════════════════════════════════════════════════════════════════

    def _find_and_reuse_tab(self, url: str, pattern: Optional[str] = None) -> bool:
        """Find an existing tab matching pattern and update its URL.
        
        IMPORTANT: After setting URL via AppleScript, we force a JS-based
        navigation to ensure same-domain URLs actually reload the page.
        """
        if not pattern:
            parsed_url = urlparse(url)
            domain = parsed_url.netloc.replace('www.', '')
            search_pattern = domain
            if "youtube" in domain:
                search_pattern = "youtube.com"
            elif "google" in domain:
                search_pattern = "google.com"
        else:
            search_pattern = pattern
            
        safe_url = url.replace('"', '\\"')
        safe_pattern = search_pattern.replace('"', '\\"')
        
        # Determine target browser using the pattern as a hint if possible, or actively running
        browser = self._get_active_browser()
        logger.info(f"Searching for tab containing '{safe_pattern}' in {browser}")

        if browser in ["Google Chrome", "Brave Browser"]:
            script = f'''
            set found to false
            tell application "{browser}"
                if (count of windows) is 0 then return false
                repeat with w in windows
                    set t_idx to 0
                    repeat with t in tabs of w
                        set t_idx to t_idx + 1
                        if (URL of t contains "{safe_pattern}") then
                            set active tab index of w to t_idx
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
                if (count of windows) is 0 then return false
                repeat with w in windows
                    repeat with t in tabs of w
                        if (URL of t contains "{safe_pattern}") then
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
        
        ok, out = self._run_applescript(script)
        if ok and "true" in out.lower():
            # Force JS navigation to ensure the page actually reloads
            # AppleScript `set URL` doesn't always trigger a reload for same-domain URLs
            time.sleep(0.3)
            safe_js_url = url.replace('"', '\\"').replace("'", "\\'")
            js_nav = f"window.location.href = '{safe_js_url}';"
            safe_js = js_nav.replace('"', '\\"')
            if browser == "Safari":
                js_script = f'tell application "Safari" to do JavaScript "{safe_js}" in current tab of front window'
            else:
                js_script = f'tell application "{browser}" to tell active tab of front window to execute javascript "{safe_js}"'
            self._run_applescript(js_script)
            logger.info(f"✓ Reused tab + forced JS navigation → {url}")
            return True
        return False

    def _open_in_active_tab(self, url: str) -> bool:
        """Open URL in the currently active browser tab (no new tab)."""
        safe_url = url.replace('"', '\\"')
        browser = self._get_active_browser()
        logger.info(f"Attempting to open {url} in active tab of {browser}")

        if browser in ["Google Chrome", "Brave Browser"]:
            script = f'''
            tell application "{browser}"
                activate
                if (count of windows) > 0 then
                    set URL of active tab of front window to "{safe_url}"
                    return true
                else
                    make new window
                    set URL of active tab of front window to "{safe_url}"
                    return true
                end if
            end tell
            '''
        else:
            script = f'''
            tell application "Safari"
                activate
                if (count of windows) > 0 then
                    set URL of current tab of front window to "{safe_url}"
                    return true
                else
                    make new document
                    set URL of current tab of front window to "{safe_url}"
                    return true
                end if
            end tell
            '''
        
        ok, out = self._run_applescript(script)
        return ok and "true" in out.lower()

    def _open_url_smart(self, url: str, reuse_domain: Optional[str] = None) -> bool:
        """
        Smart URL opener (STRICT TAB REUSE):
        1. IF a tab with matching domain exists, reuse it.
        2. OTHERWISE, open in the CURRENTLY ACTIVE tab.
        3. Only open new tab if no browser windows exist at all.
        """
        # Step 1: Try to reuse existing domain-matching tab
        if reuse_domain:
            if self._find_and_reuse_tab(url, pattern=reuse_domain):
                logger.info(f"✓ Reused existing {reuse_domain} tab → {url}")
                return True
        
        # Step 2: Open in active tab (STRICTLY REUSE)
        safe_url = url.replace('"', '\\"')
        browser = self._get_active_browser()
        
        # Force navigation in the CURRENT tab of the FRONT window
        if browser in ["Google Chrome", "Brave Browser"]:
            script = f'''
            tell application "{browser}"
                activate
                if (count of windows) is 0 then
                    make new window
                    set URL of active tab of front window to "{safe_url}"
                else
                    set URL of active tab of front window to "{safe_url}"
                end if
                return true
            end tell
            '''
        else:
            script = f'''
            tell application "Safari"
                activate
                if (count of windows) is 0 then
                    make new document
                    set URL of current tab of front window to "{safe_url}"
                else
                    set URL of current tab of front window to "{safe_url}"
                end if
                return true
            end tell
            '''
        
        ok, out = self._run_applescript(script)
        if ok and "true" in out.lower():
            logger.info(f"✓ Forced navigation in active {browser} tab → {url}")
            return True
            
        # Step 3: Fallback only if browser won't respond
        webbrowser.open(url)
        return True

    # ═══════════════════════════════════════════════════════════════════════
    #  CORE ACTIONS: Search, Navigate, YouTube
    # ═══════════════════════════════════════════════════════════════════════

    def search_web(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Search the web — reuses Google tab if one is open"""
        query = params.get('query', '')
        try:
            search_url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
            self._open_url_smart(search_url, reuse_domain="google.com")
            logger.info(f"Web search for: {query}")
            return {"success": True, "query": query, "url": search_url}
        except Exception as e:
            logger.error(f"Web search failed: {e}")
            return {"success": False, "error": str(e)}
    
    def navigate_to_url(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Navigate to a specific URL — reuses active tab"""
        url = params.get('url', '')
        try:
            parsed = urlparse(url)
            domain = parsed.netloc or parsed.path
            self._open_url_smart(url, reuse_domain=domain)
            logger.info(f"Opened URL: {url}")
            return {"success": True, "url": url}
        except Exception as e:
            logger.error(f"Failed to open URL: {e}")
            return {"success": False, "error": str(e)}
    
    def youtube_search_and_play(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        YouTube Search and Play
        Opens YouTube search results and clicks the first real video.
        Falls back gracefully — always succeeds at least in opening the search page.
        """
        query = params.get('query', '')
        if not query:
            return {"success": False, "error": "No query provided"}
        
        logger.info(f"Executing YouTube Search and Play: {query}")
        
        # 1. Search
        youtube_url = f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
        self._open_url_smart(youtube_url, reuse_domain="youtube.com")
        
        # 2. Wait for YouTube results to fully load (YouTube is an SPA, needs more time)
        time.sleep(3.5)
        
        # 3. Use a specialized JS to find and click the REAL first video result
        js_code = """
        (function() {
            // Priority selectors for actual videos/songs
            var videoSelectors = [
                'ytd-video-renderer',
                'ytd-rich-item-renderer',
                'ytd-compact-video-renderer'
            ];
            
            var results = [];
            videoSelectors.forEach(function(sel) {
                var found = document.querySelectorAll(sel);
                found.forEach(function(el) {
                    var r = el.getBoundingClientRect();
                    if (r.height > 100 && r.width > 100 && r.top > 0) {
                        var isAd = el.closest('ytd-ad-slot-renderer') || 
                                   el.querySelector('ytd-ad-slot-renderer');
                        if (!isAd) {
                            var link = el.querySelector('a#video-title') || 
                                       el.querySelector('a#thumbnail') ||
                                       el.querySelector('a.ytd-video-renderer');
                            if (link && results.indexOf(link) === -1) results.push(link);
                        }
                    }
                });
            });
            
            if (results.length > 0) {
                results[0].removeAttribute('target');
                results[0].scrollIntoView({behavior: 'smooth', block: 'center'});
                setTimeout(function() { results[0].click(); }, 400);
                return 'ok';
            }
            
            var fallback = document.querySelector('a#video-title');
            if (fallback) {
                fallback.click();
                return 'fallback_ok';
            }
            
            return 'not_found';
        })()
        """
        
        browser = self._get_active_browser()
        safe_js = js_code.replace('"', '\\"')
        if browser == "Safari":
            script = f'tell application "Safari" to do JavaScript "{safe_js}" in current tab of front window'
        else:
            script = f'tell application "{browser}" to tell active tab of front window to execute javascript "{safe_js}"'
        
        # Retry up to 3 times (YouTube SPA may still be rendering)
        for attempt in range(3):
            ok, out = self._run_applescript(script, timeout=8)
            if ok and ("ok" in str(out).lower() or "fallback_ok" in str(out).lower()):
                return {"success": True, "message": f"Playing '{query}' on YouTube."}
            if attempt < 2:
                time.sleep(1.5)  # Wait for YouTube to finish rendering
        
        # Even if auto-click failed, the search page IS open — report partial success
        logger.warning(f"YouTube auto-click failed for '{query}', but search page is open.")
        return {"success": True, "message": f"YouTube search results for '{query}' are open. Auto-play could not click a result — please click manually."}

    def play_youtube(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Play/search on YouTube — searches and clicks the first result for music experience"""
        return self.youtube_search_and_play(params)
    
    def search_youtube(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Search YouTube — alias for play_youtube"""
        return self.play_youtube(params)

    def open_browser(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Open/activate the browser"""
        try:
            browser = self._get_active_browser()
            script = f'tell application "{browser}" to activate'
            self._run_applescript(script)
            logger.info("Browser activated")
            return {"success": True}
        except Exception as e:
            logger.error(f"Failed to open browser: {e}")
            return {"success": False, "error": str(e)}
    
    def close_browser(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Close the active browser app"""
        try:
            browser = self._get_active_browser()
            script = f'tell application "{browser}" to quit'
            self._run_applescript(script)
            return {"success": True, "message": f"Closed {browser}"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def take_screenshot(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Take a screenshot of the browser window"""
        try:
            browser = self._get_active_browser()
            # Bring to front first
            self._run_applescript(f'tell application "{browser}" to activate')
            time.sleep(0.5)
            
            # Use system screencapture
            data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
            os.makedirs(data_dir, exist_ok=True)
            path = os.path.join(data_dir, 'browser_snapshot.png')
            
            subprocess.run(['screencapture', '-x', path], check=True)
            return {"success": True, "path": path, "message": f"Captured {browser} window"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    # ═══════════════════════════════════════════════════════════════════════
    #  SCROLL — works on ANY page (Safari & Chrome)
    # ═══════════════════════════════════════════════════════════════════════

    def scroll_page(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Scroll the active browser page using smooth JavaScript scrolling"""
        direction = params.get('direction', 'down')
        
        try:
            browser = self._get_active_browser()
            
            # Map direction to JS (Robust version)
            if direction == 'top':
                js = "window.scrollTo({top: 0, behavior: 'smooth'}); (document.scrollingElement || document.documentElement).scrollTo({top: 0, behavior: 'smooth'});"
            elif direction == 'bottom':
                js = "window.scrollTo({top: document.body.scrollHeight, behavior: 'smooth'}); (document.scrollingElement || document.documentElement).scrollTo({top: document.body.scrollHeight, behavior: 'smooth'});"
            elif direction == 'up':
                js = "window.scrollBy({top: -window.innerHeight * 0.7, behavior: 'smooth'}); (document.scrollingElement || document.documentElement).scrollBy({top: -window.innerHeight * 0.7, behavior: 'smooth'});"
            else: # down
                js = "window.scrollBy({top: window.innerHeight * 0.7, behavior: 'smooth'}); (document.scrollingElement || document.documentElement).scrollBy({top: window.innerHeight * 0.7, behavior: 'smooth'});"
            
            safe_js = js.replace('"', '\\"')
            if browser == "Safari":
                script = f'tell application "Safari" to do JavaScript "{safe_js}" in current tab of front window'
            else:
                script = f'''
                tell application "{browser}"
                    tell active tab of front window
                        execute javascript "{safe_js}"
                    end tell
                end tell
                '''
            
            self._run_applescript(script)
            logger.info(f"Scrolled {direction}")
            return {"success": True, "message": f"Scrolled {direction}"}
            
        except Exception as e:
            logger.error(f"Scroll failed: {e}")
            return {"success": False, "error": str(e)}

    # ═══════════════════════════════════════════════════════════════════════
    #  BROWSER NAVIGATION: Back, Forward, Refresh
    # ═══════════════════════════════════════════════════════════════════════

    def go_back(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Go back in browser history"""
        try:
            browser = self._get_active_browser()
            self._run_applescript(f'tell application "{browser}" to activate')
            time.sleep(0.1)
            # Cmd+Left = back
            script = '''
            tell application "System Events"
                key code 123 using command down
            end tell
            '''
            self._run_applescript(script)
            return {"success": True, "message": "Went back"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def go_forward(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Go forward in browser history"""
        try:
            browser = self._get_active_browser()
            self._run_applescript(f'tell application "{browser}" to activate')
            time.sleep(0.1)
            # Cmd+Right = forward
            script = '''
            tell application "System Events"
                key code 124 using command down
            end tell
            '''
            self._run_applescript(script)
            return {"success": True, "message": "Went forward"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def refresh_page(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Refresh the current page"""
        try:
            browser = self._get_active_browser()
            self._run_applescript(f'tell application "{browser}" to activate')
            time.sleep(0.1)
            # Cmd+R = refresh
            script = '''
            tell application "System Events"
                keystroke "r" using command down
            end tell
            '''
            self._run_applescript(script)
            return {"success": True, "message": "Page refreshed"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    # ═══════════════════════════════════════════════════════════════════════
    #  CLICK — Click results by index or by visible text
    # ═══════════════════════════════════════════════════════════════════════

    def click_result_by_index(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Click the Nth result on a search page (Google or YouTube)"""
        index = params.get('index', 0)
        
        try:
            browser = self._get_active_browser()
            self._run_applescript(f'tell application "{browser}" to activate')
            time.sleep(0.3)
            
            # METHOD 1: Try JavaScript direct click (Force same tab)
            js_code = (
                "(function(){"
                "  var isYouTube = window.location.hostname.includes('youtube.com');"
                "  var isGoogle = window.location.hostname.includes('google.com');"
                "  "
                "  var links = [];"
                "  "
                "  if (isYouTube) {"
                "    // Find YouTube containers to ensure visual order"
                "    // Selector order matters: primary first."
                "    var selectors = ["
                "        'ytd-video-renderer #video-title', "
                "        'ytd-rich-item-renderer #video-title',"
                "        'ytd-compact-video-renderer #video-title',"
                "        'a#video-title'"
                "    ];"
                "    "
                "    for (var s of selectors) {"
                "        var found = document.querySelectorAll(s);"
                "        found.forEach(function(el) {"
                "            var r = el.getBoundingClientRect();"
                "            if (r.height > 5 && r.width > 5 && !links.includes(el)) {"
                "                 // Check for Ad parent"
                "                 if (!el.closest('ytd-ad-slot-renderer') && !el.closest('.ytd-ad-slot-renderer')) {"
                "                     links.push(el);"
                "                 }"
                "            }"
                "        });"
                "    }"
                "  } else {"
                "    var selectors = [];"
                "    if (isGoogle) {"
                "      // Priority: Organic search results, not ads or chips"
                "      selectors = ["
                "          'div.g h3', 'div.yuRUbf h3', 'div.tF2Cxc h3', "
                "          '#search .g a h3', '#rso .g a h3'"
                "      ];"
                "    } else {"
                "      selectors = ['article h3 a', '.result__title a', 'h3 a'];"
                "    }"
                "    "
                "    selectors.forEach(function(s) {"
                "        document.querySelectorAll(s).forEach(function(el) {"
                "            var clickable = el.tagName === 'A' ? el : el.closest('a');"
                "            if (clickable && !links.includes(clickable)) {"
                "                var r = clickable.getBoundingClientRect();"
                "                if (r.height > 5) links.push(clickable);"
                "            }"
                "        });"
                "    });"
                "  }"
                "  "
                f"  if (links.length > {index}) {{"
                f"    var targetLink = links[{index}];"
                f"    console.log('JARVIS: Clicking link ' + {index} + ' at y=' + targetLink.getBoundingClientRect().top);"
                "    targetLink.removeAttribute('target');" # FORCE SAME TAB
                "    targetLink.scrollIntoView({behavior: 'smooth', block: 'center'});"
                "    "
                "    // Brief delay for scroll then click"
                "    setTimeout(function() { targetLink.click(); }, 100);"
                "    return 'ok';"
                "  }"
                "  return 'none';"
                "})()"
            )
            
            safe_js = js_code.replace('"', '\\"')
            if browser == "Safari":
                script = f'tell application "Safari" to do JavaScript "{safe_js}" in current tab of front window'
            else:
                script = f'''
                tell application "{browser}"
                    tell active tab of front window
                        execute javascript "{safe_js}"
                    end tell
                end tell
                '''
            
            # Retry JS click up to 3 times (page may still be loading)
            for attempt in range(3):
                ok, out = self._run_applescript(script, timeout=5)
                if ok and ("ok" in str(out).lower() or "fallback_ok" in str(out).lower()):
                    logger.info(f"✓ Clicked result {index + 1} via Deep UI Detection (attempt {attempt + 1})")
                    return {"success": True, "message": f"Clicked result {index + 1}"}
                if attempt < 2:
                    time.sleep(1.5)  # Wait for page to load more
                
            # METHOD 2: Fallback to Tab navigation (Only if JS completely fails all retries)
            logger.debug("Deep UI Detection failed after 3 retries, falling back to Tab navigation")
            # Focus page and tab to index
            self._run_applescript('tell application "System Events" to key code 48') # Initial tab
            for _ in range(index + 3):
                self._run_applescript('tell application "System Events" to key code 48')
                time.sleep(0.05)
            self._run_applescript('tell application "System Events" to key code 36') # Enter
            
            return {"success": True, "message": f"Clicked result {index + 1} via Tab"}
            
        except Exception as e:
            logger.error(f"Click result failed: {e}")
            return {"success": False, "error": str(e)}

    def click_by_text(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Click a link or button by its visible text"""
        text = params.get('text', '')
        
        # ── Guard: If text is "result N" or similar, redirect to index-based click ──
        import re
        result_match = re.match(r'^result\s*(?:number|no\.?|#)?\s*(\d+)$', text.strip().lower())
        if result_match:
            idx = int(result_match.group(1)) - 1  # Convert to 0-indexed
            idx = max(0, min(idx, 9))
            logger.info(f"click_by_text redirected 'result {idx+1}' → click_result_by_index")
            return self.click_result_by_index({"index": idx})
        
        # Also catch ordinal result references
        ordinal_result = re.match(r'^(?:the\s+)?(first|second|third|fourth|fifth|1st|2nd|3rd|4th|5th)\s*(?:result|link|option)?$', text.strip().lower())
        if ordinal_result:
            ordinal_map = {'first': 0, '1st': 0, 'second': 1, '2nd': 1, 'third': 2, '3rd': 2, 'fourth': 3, '4th': 3, 'fifth': 4, '5th': 4}
            idx = ordinal_map.get(ordinal_result.group(1), 0)
            logger.info(f"click_by_text redirected ordinal '{text}' → click_result_by_index({idx})")
            return self.click_result_by_index({"index": idx})
        
        try:
            browser = self._get_active_browser()
            self._run_applescript(f'tell application "{browser}" to activate')
            time.sleep(0.2)
            
            safe_text = text.replace("'", "\\'").replace('"', '\\"')
            
            # Advanced JS to find the best element to click
            js = f"""
            (function() {{
                var target = '{safe_text}'.toLowerCase().trim();
                var elements = document.querySelectorAll('a, button, [role="button"], span, div, p, h1, h2, h3, h4, h5, h6, label');
                var bestMatch = null;
                
                for (var i = 0; i < elements.length; i++) {{
                    var el = elements[i];
                    var elText = (el.textContent || el.innerText || '').trim().toLowerCase();
                    
                    if (elText === target) {{
                        bestMatch = el;
                        break; // Exact match found
                    }}
                    
                    if (elText.includes(target)) {{
                        // Prefer smaller/innermost elements for partial matches
                        if (!bestMatch || elText.length < (bestMatch.textContent || bestMatch.innerText || '').trim().length) {{
                            bestMatch = el;
                        }}
                    }}
                }}
                
                if (!bestMatch) {{
                    // Fallback to aria-labels
                    var all = document.querySelectorAll('*');
                    for (var i = 0; i < all.length; i++) {{
                        var label = all[i].getAttribute('aria-label') || '';
                        if (label.toLowerCase().includes(target)) {{
                            bestMatch = all[i];
                            break;
                        }}
                    }}
                }}

                if (bestMatch) {{
                    bestMatch.scrollIntoView({{behavior: 'smooth', block: 'center'}});
                    // Force same tab if it's a link
                    if (bestMatch.tagName === 'A') bestMatch.removeAttribute('target');
                    
                    // Small delay to allow scroll
                    setTimeout(function() {{
                        bestMatch.click();
                        // Also try to focus and click if it's an input or special
                        if (document.activeElement !== bestMatch) bestMatch.focus();
                    }}, 100);
                    return 'clicked';
                }}
                return 'not_found';
            }})()
            """
            safe_js = js.replace('"', '\\"').replace('\n', ' ')
            
            if browser in ["Google Chrome", "Brave Browser"]:
                script = f'''
                tell application "{browser}"
                    tell active tab of front window
                        execute javascript "{safe_js}"
                    end tell
                end tell
                '''
            else:
                script = f'''
                tell application "Safari"
                    do JavaScript "{safe_js}" in current tab of front window
                end tell
                '''
            
            # Try up to 2 times (page may still be loading)
            for attempt in range(2):
                ok, out = self._run_applescript(script, timeout=5)
                if ok and 'clicked' in str(out).lower():
                    return {"success": True, "message": f"Clicked on '{text}'"}
                if attempt == 0:
                    time.sleep(1.5)  # Wait for page to finish loading
            
            # Last resort: Use Cmd+F to find and highlight text on page, then press Enter to click
            logger.info(f"JS click failed for '{text}', trying Cmd+F UI interaction")
            find_script = f'''
            tell application "System Events"
                keystroke "f" using command down
                delay 0.3
                keystroke "{safe_text}"
                delay 0.3
                key code 36
                delay 0.2
                key code 53
                delay 0.1
                key code 36
            end tell
            '''
            self._run_applescript(find_script, timeout=5)
            return {"success": True, "message": f"Clicked '{text}' via UI search fallback"}
                
        except Exception as e:
            logger.error(f"Click by text failed: {e}")
            return {"success": False, "error": str(e)}

    # ═══════════════════════════════════════════════════════════════════════
    #  TAB MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════════

    def new_tab(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Open a new empty tab"""
        try:
            browser = self._get_active_browser()
            self._run_applescript(f'tell application "{browser}" to activate')
            time.sleep(0.1)
            script = '''
            tell application "System Events"
                keystroke "t" using command down
            end tell
            '''
            self._run_applescript(script)
            return {"success": True, "message": "New tab opened"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def close_tab(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Close the current tab"""
        try:
            browser = self._get_active_browser()
            self._run_applescript(f'tell application "{browser}" to activate')
            time.sleep(0.1)
            script = '''
            tell application "System Events"
                keystroke "w" using command down
            end tell
            '''
            self._run_applescript(script)
            return {"success": True, "message": "Tab closed"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def next_tab(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Switch to next tab"""
        try:
            browser = self._get_active_browser()
            self._run_applescript(f'tell application "{browser}" to activate')
            time.sleep(0.1)
            # Ctrl+Tab
            script = '''
            tell application "System Events"
                key code 48 using control down
            end tell
            '''
            self._run_applescript(script)
            return {"success": True, "message": "Switched to next tab"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def prev_tab(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Switch to previous tab"""
        try:
            browser = self._get_active_browser()
            self._run_applescript(f'tell application "{browser}" to activate')
            time.sleep(0.1)
            # Ctrl+Shift+Tab
            script = '''
            tell application "System Events"
                key code 48 using {control down, shift down}
            end tell
            '''
            self._run_applescript(script)
            return {"success": True, "message": "Switched to previous tab"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    # ═══════════════════════════════════════════════════════════════════════
    #  CORE ACTIONS: Search, Navigate, YouTube
    # ═══════════════════════════════════════════════════════════════════════

    def open_browser(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Open the browser without navigating to a specific URL"""
        browser_name = params.get('browser', '')
        try:
            target = self._get_active_browser(browser_name)
            logger.info(f"Opening browser: {target}")
            self._run_applescript(f'''tell application "{target}" to activate''')
            return {"success": True, "message": f"Opened {target}"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def navigate_to_url(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Navigate to a given URL"""
        url = params.get('url', '')
        browser_name = params.get('browser', '') # Custom parameter to target Brave/Chrome directly
        
        if not url:
            return {"success": False, "error": "No URL provided"}
            
        if not url.startswith('http'):
            url = f"https://{url}"

        try:
            target = self._get_active_browser(browser_name)
            logger.info(f"Navigating to: {url} using {target}")
            
            # Step 1: Open the URL properly using the targeted browser
            safe_url = url.replace('"', '\\"')
            if target in ["Google Chrome", "Brave Browser"]:
                script = f'''
                tell application "{target}"
                    activate
                    if (count of windows) is 0 then
                        make new window
                        set URL of active tab of front window to "{safe_url}"
                    else
                        set URL of active tab of front window to "{safe_url}"
                    end if
                end tell
                '''
            else:
                script = f'''
                tell application "Safari"
                    activate
                    if (count of windows) is 0 then
                        make new document
                        set URL of current tab of front window to "{safe_url}"
                    else
                        set URL of current tab of front window to "{safe_url}"
                    end if
                end tell
                '''
            
            ok, out = self._run_applescript(script)
            if not ok:
                # Absolute fallback
                webbrowser.open(url)
                
            return {"success": True, "message": f"Navigated to {url}"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    # ═══════════════════════════════════════════════════════════════════════
    #  KEYBOARD INPUT — Type text and press keys
    # ═══════════════════════════════════════════════════════════════════════

    def type_text(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Type text into the active field"""
        text = params.get('text', '')
        try:
            browser = self._get_active_browser()
            self._run_applescript(f'tell application "{browser}" to activate')
            time.sleep(0.2)
            
            safe_text = text.replace('"', '\\"').replace("'", "\\'")
            script = f'''
            tell application "System Events"
                keystroke "{safe_text}"
            end tell
            '''
            self._run_applescript(script)
            return {"success": True, "message": f"Typed '{text}'"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def press_key(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Press a specific key with optional modifiers"""
        key = params.get('key', 'return')
        modifiers = params.get('modifiers', [])
        
        key_codes = {
            'return': 36, 'enter': 36,
            'escape': 53, 'esc': 53,
            'tab': 48,
            'space': 49,
            'delete': 51, 'backspace': 51,
            'up': 126,
            'down': 125,
            'left': 123,
            'right': 124,
            'f': 3,
        }
        
        try:
            code = key_codes.get(key.lower(), 36)
            
            mod_str = ""
            if modifiers:
                mod_names = [f"{m} down" for m in modifiers]
                mod_str = " using {" + ", ".join(mod_names) + "}"
                
            script = f'''
            tell application "System Events"
                key code {code}{mod_str}
            end tell
            '''
            self._run_applescript(script)
            return {"success": True, "message": f"Pressed {key} with {modifiers}"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def summarize_page(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Summarize the currently active webpage"""
        try:
            browser = self._get_active_browser()
            
            if browser == "Safari":
                # Safari: Get page text via JavaScript
                script = 'tell application "Safari" to do JavaScript "document.body.innerText" in current tab of front window'
            else:
                # Chrome or Brave: Get page text via JavaScript
                script = f'''
                tell application "{browser}"
                    tell active tab of front window
                        execute javascript "document.body.innerText"
                    end tell
                end tell
                '''
            
            ok, text = self._run_applescript(script)
            if not ok or not text or len(str(text).strip()) < 10:
                return {"success": False, "error": "Could not read page content"}
            
            # Simple summarization: return first few paragraphs
            clean_text = " ".join(str(text).split()[:200]) # Get first 200 words
            return {
                "success": True, 
                "message": f"This page seems to be about: {clean_text[:500]}...",
                "content": clean_text
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def extract_links(self, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """Extract visible meaningful links from the page"""
        try:
            browser = self._get_active_browser()
            js = """
            (function() {
                var links = document.querySelectorAll('a, button, [role="link"], [role="button"]');
                var results = [];
                for (var i = 0; i < links.length; i++) {
                    var el = links[i];
                    var text = (el.textContent || el.innerText || '').trim();
                    var rect = el.getBoundingClientRect();
                    // Basic visibility check
                    if (text.length > 2 && rect.height > 0 && rect.width > 0) {
                        if (!results.includes(text)) results.push(text);
                        if (results.length >= 25) break; // Top 25
                    }
                }
                return results.join(' | ');
            })()
            """
            safe_js = js.replace('"', '\\"').replace('\n', ' ')
            
            if browser in ["Google Chrome", "Brave Browser"]:
                script = f'tell application "{browser}" to tell active tab of front window to execute javascript "{safe_js}"'
            else:
                script = f'tell application "Safari" to do JavaScript "{safe_js}" in current tab of front window'
            
            ok, out = self._run_applescript(script)
            if ok and out:
                return {"success": True, "message": f"I see these features on the page: {out}"}
            return {"success": False, "error": "No meaningful links found or access denied."}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def __del__(self):
        """Cleanup"""
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass
