"""
Advanced Web Automator for JARVIS
==================================
Full browser automation using Selenium + AppleScript hybrid approach.
Supports:
- Page interaction (fill forms, click buttons, submit)
- Screenshot capture with analysis
- Content extraction & scraping
- Form filling automation
- Cookie/session management
- Multi-tab coordination
"""

import subprocess
import time
import re
import json
import os
import google.generativeai as genai
from typing import Dict, Any, Optional, List
from utils.logger import get_logger
from config.settings import Settings

logger = get_logger(__name__)


class WebAutomator:
    """Advanced web automation — making JARVIS control websites like a human"""

    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self.selenium_available = False
        self.driver = None
        self._check_selenium()
        self.settings = Settings()
        self.api_key = getattr(self.settings, 'GEMINI_API_KEY', '')
        self.model = None
        if self.api_key:
            try:
                genai.configure(api_key=self.api_key)
                self.model = genai.GenerativeModel('gemini-2.0-flash')
            except Exception as e:
                logger.warning(f"Gemini model init failed: {e}")
        logger.info("✓ Web Automator initialized (with Brain Fallback support)")

    def _check_selenium(self):
        """Check if Selenium is available"""
        try:
            from selenium import webdriver
            self.selenium_available = True
        except ImportError:
            self.selenium_available = False
            logger.info("Selenium not available — using AppleScript automation")

    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a web automation action"""
        try:
            actions = {
                'web_fill_form': self.fill_form,
                'web_submit_form': self.submit_form,
                'web_extract_text': self.extract_page_text,
                'web_book_ride': self.book_ride,
                'web_extract_data': self.extract_structured_data,
                'web_screenshot_full': self.full_screenshot,
                'web_login': self.auto_login,
                'web_download_file': self.download_file,
                'web_get_page_info': self.get_page_info,
                'web_execute_js': self.execute_javascript,
                'web_wait_for': self.wait_for_element,
                'web_fill_field': self.fill_field_by_label,
                'web_smart_interact': self.smart_interact,
                'web_fast_visual_click': self.fast_visual_click,
            }
            
            handler = actions.get(action_type)
            if handler:
                return handler(params)
            return {"success": False, "error": f"Unknown web action: {action_type}"}
            
        except Exception as e:
            logger.error(f"Web automation error: {e}")
            return {"success": False, "error": str(e)}

    def book_ride(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Book a ride using Uber or Pathao web interfaces"""
        service = params.get("service", "uber").lower()
        pickup = params.get("pickup", "current location")
        dropoff = params.get("dropoff", "")
        
        if not dropoff:
            return {"success": False, "error": "Dropoff location is required"}
            
        logger.info(f"🚗 Booking ride via {service.title()} from {pickup} to {dropoff}")
        
        if service == "uber":
            url = f"https://m.uber.com/looking?pickup={pickup}&dropoff={dropoff}"
        elif service == "pathao":
            # Pathao is mostly app-based, but we can search for it or use their web portal if available
            url = f"https://pathao.com/"
        else:
            url = f"https://www.google.com/search?q=book+ride+from+{pickup}+to+{dropoff}"
            
        # 1. Open the URL
        browser = self._detect_browser()
        self._run_applescript(f'''tell application "{browser}" to open location "{url}"''')
        time.sleep(3)
        
        # 2. Start the vision-guided interaction loop to actually click the booking buttons
        instruction = f"Book a ride from {pickup} to {dropoff} on this platform. Log in if necessary, select the cheapest/standard ride option, and confirm the booking."
        
        return self.smart_interact({
            "instruction": instruction,
            "max_steps": 8  # More steps for booking flow
        })

    def fill_form(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Fill a form with multiple fields using AppleScript"""
        fields = params.get("fields", {})
        
        if not fields:
            return {"success": False, "error": "No form fields provided"}

        results = []
        for field_label, value in fields.items():
            result = self.fill_field_by_label({"label": field_label, "value": value})
            results.append(result)
            time.sleep(0.3)

        success_count = sum(1 for r in results if r.get("success"))
        return {
            "success": success_count > 0,
            "message": f"Filled {success_count}/{len(fields)} form fields"
        }

    def fill_field_by_label(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Fill a form field by its label text"""
        label = params.get("label", "")
        value = params.get("value", "")
        
        if not label or not value:
            return {"success": False, "error": "Label and value required"}

        # Use JavaScript in Safari/Chrome to find and fill the field
        js_code = f"""
        (function() {{
            // Try by label
            var labels = document.querySelectorAll('label');
            for (var i = 0; i < labels.length; i++) {{
                if (labels[i].textContent.toLowerCase().includes('{label.lower()}')) {{
                    var input = document.getElementById(labels[i].htmlFor);
                    if (!input) {{
                        input = labels[i].querySelector('input, textarea, select');
                    }}
                    if (input) {{
                        input.value = '{value}';
                        input.dispatchEvent(new Event('input', {{ bubbles: true }}));
                        input.dispatchEvent(new Event('change', {{ bubbles: true }}));
                        return 'filled';
                    }}
                }}
            }}
            
            // Try by placeholder
            var inputs = document.querySelectorAll('input, textarea');
            for (var i = 0; i < inputs.length; i++) {{
                var ph = inputs[i].placeholder || inputs[i].name || inputs[i].id || '';
                if (ph.toLowerCase().includes('{label.lower()}')) {{
                    inputs[i].value = '{value}';
                    inputs[i].dispatchEvent(new Event('input', {{ bubbles: true }}));
                    inputs[i].dispatchEvent(new Event('change', {{ bubbles: true }}));
                    return 'filled';
                }}
            }}
            
            // Try by aria-label
            var ariaInputs = document.querySelectorAll('[aria-label]');
            for (var i = 0; i < ariaInputs.length; i++) {{
                if (ariaInputs[i].getAttribute('aria-label').toLowerCase().includes('{label.lower()}')) {{
                    ariaInputs[i].value = '{value}';
                    ariaInputs[i].dispatchEvent(new Event('input', {{ bubbles: true }}));
                    return 'filled';
                }}
            }}
            
            return 'not_found';
        }})()
        """
        
        return self._execute_js_in_browser(js_code, f"Filling field '{label}'")

    def submit_form(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Submit the current form"""
        js_code = """
        (function() {
            // Try to find and click a submit button
            var submitBtns = document.querySelectorAll(
                'button[type="submit"], input[type="submit"], button.submit, .btn-submit, [data-action="submit"]'
            );
            if (submitBtns.length > 0) {
                submitBtns[0].click();
                return 'submitted_by_button';
            }
            
            // Try to submit the first form
            var forms = document.querySelectorAll('form');
            if (forms.length > 0) {
                forms[0].submit();
                return 'submitted_by_form';
            }
            
            // Press Enter on the focused element
            var active = document.activeElement;
            if (active) {
                active.dispatchEvent(new KeyboardEvent('keydown', {key: 'Enter', code: 'Enter', keyCode: 13, bubbles: true}));
                return 'submitted_by_enter';
            }
            
            return 'no_form_found';
        })()
        """
        return self._execute_js_in_browser(js_code, "Submitting form")

    def extract_page_text(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Extract all visible text from the current page"""
        selector = params.get("selector", "body")
        
        js_code = f"""
    (function() {{
        var el = document.querySelector('{selector}') || document.body;
        var info = [];
        
        // 1. Get Interactive Elements (The most important part)
        var items = el.querySelectorAll('button, a, input, textarea, [role="button"], [role="link"]');
        var interactive = [];
        items.forEach(function(item) {{
            var label = (item.innerText || item.getAttribute('aria-label') || item.placeholder || item.value || item.title || "").trim();
            var role = item.tagName.toLowerCase();
            if (label.length > 0) {{
                interactive.push("[" + role.toUpperCase() + ": " + label + "]");
            }}
        }});
        
        // 2. Get Visible Text
        var walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT, null, false);
        var texts = [];
        var node;
        while (node = walker.nextNode()) {{
            var t = node.textContent.trim();
            var parent = node.parentElement;
            if (t.length > 2 && parent && !['SCRIPT', 'STYLE', 'NOSCRIPT'].includes(parent.tagName)) {{
                texts.push(t);
            }}
        }}
        
        return "URL: " + window.location.href + "\\n\\nINTERACTIVE ELEMENTS:\\n" + interactive.join(", ") + "\\n\\nPAGE TEXT (TRUNCATED):\\n" + texts.join(" | ").substring(0, 3000);
    }})()
    """
    
        return self._execute_js_in_browser(js_code, "Extracting page data")

    def extract_structured_data(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Extract structured data from the page (headings, links, images)"""
        js_code = """
        (function() {
            var data = {
                title: document.title,
                url: window.location.href,
                headings: [],
                links: [],
                images: []
            };
            
            // Headings
            var headings = document.querySelectorAll('h1, h2, h3');
            headings.forEach(function(h) {
                var text = h.textContent.trim();
                if (text) data.headings.push({tag: h.tagName, text: text.substring(0, 100)});
            });
            
            // Links
            var links = document.querySelectorAll('a[href]');
            var seenUrls = new Set();
            links.forEach(function(a) {
                var text = a.textContent.trim();
                var href = a.href;
                if (text && href && !seenUrls.has(href) && text.length > 2) {
                    data.links.push({text: text.substring(0, 80), url: href});
                    seenUrls.add(href);
                }
            });
            data.links = data.links.slice(0, 20);
            
            // Images
            var images = document.querySelectorAll('img[src]');
            images.forEach(function(img) {
                var alt = img.alt || '';
                var src = img.src;
                if (src) data.images.push({alt: alt.substring(0, 50), src: src});
            });
            data.images = data.images.slice(0, 10);
            
            return JSON.stringify(data);
        })()
        """
        
        result = self._execute_js_in_browser(js_code, "Extracting page data")
        if result.get("success"):
            try:
                data = json.loads(result.get("output", "{}"))
                result["data"] = data
                result["message"] = f"Extracted: {len(data.get('headings', []))} headings, {len(data.get('links', []))} links"
            except json.JSONDecodeError:
                pass
        return result

    def full_screenshot(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Take a full-page screenshot and save to data/screenshots"""
        try:
            timestamp = int(time.time())
            screenshot_dir = os.path.join(os.getcwd(), "data", "screenshots")
            os.makedirs(screenshot_dir, exist_ok=True)
            path = os.path.join(screenshot_dir, f"screen_{timestamp}.png")
            
            # Ensure the browser is in front before taking screenshot
            browser = self._detect_browser()
            self._run_applescript(f'tell application "{browser}" to activate')
            time.sleep(1) # Brief pause to allow focus to settle
            
            result = subprocess.run(
                ['screencapture', '-x', path],
                capture_output=True, timeout=10
            )
            
            if result.returncode == 0:
                logger.info(f"📸 Screenshot captured: {path}")
                return {"success": True, "message": f"Screenshot saved: {path}", "path": path}
            else:
                error_msg = "Screenshot failed — Check Screen Recording permissions."
                logger.error(error_msg)
                return {"success": False, "error": error_msg}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def auto_login(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Attempt automated login on a page"""
        username = params.get("username", "")
        password = params.get("password", "")
        
        if not username or not password:
            return {"success": False, "error": "Username and password required"}

        js_code = f"""
        (function() {{
            // Find username/email field
            var userFields = document.querySelectorAll(
                'input[type="email"], input[type="text"][name*="email"], input[type="text"][name*="user"], ' +
                'input[name*="login"], input[id*="email"], input[id*="user"], input[id*="login"], ' +
                'input[placeholder*="email" i], input[placeholder*="user" i]'
            );
            
            // Find password field
            var passFields = document.querySelectorAll('input[type="password"]');
            
            if (userFields.length === 0 || passFields.length === 0) {{
                return 'login_fields_not_found';
            }}
            
            userFields[0].value = '{username}';
            userFields[0].dispatchEvent(new Event('input', {{ bubbles: true }}));
            
            passFields[0].value = '{password}';
            passFields[0].dispatchEvent(new Event('input', {{ bubbles: true }}));
            
            return 'credentials_filled';
        }})()
        """
        
        result = self._execute_js_in_browser(js_code, "Auto-login")
        
        if result.get("output") == "credentials_filled":
            # Try to submit
            time.sleep(0.5)
            self.submit_form({})
            
        return result

    def download_file(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Download a file via the browser"""
        url = params.get("url", "")
        if not url:
            return {"success": False, "error": "No URL provided"}

        try:
            downloads_dir = os.path.expanduser("~/Downloads")
            filename = url.split("/")[-1].split("?")[0] or f"download_{int(time.time())}"
            filepath = os.path.join(downloads_dir, filename)
            
            result = subprocess.run(
                ['curl', '-L', '-o', filepath, url],
                capture_output=True, text=True, timeout=120
            )
            
            if result.returncode == 0 and os.path.exists(filepath):
                size = os.path.getsize(filepath)
                return {
                    "success": True,
                    "message": f"Downloaded {filename} ({size} bytes) to Downloads",
                    "path": filepath
                }
            return {"success": False, "error": "Download failed"}
            
        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_page_info(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get information about the current page"""
        js_code = """
        (function() {
            return JSON.stringify({
                title: document.title,
                url: window.location.href,
                domain: window.location.hostname,
                protocol: window.location.protocol,
                readyState: document.readyState,
                scrollHeight: document.body.scrollHeight,
                scrollTop: window.scrollY,
                viewportHeight: window.innerHeight,
                formCount: document.forms.length,
                linkCount: document.links.length,
                imageCount: document.images.length,
                inputCount: document.querySelectorAll('input, textarea, select').length
            });
        })()
        """
        
        result = self._execute_js_in_browser(js_code, "Getting page info")
        if result.get("success"):
            try:
                data = json.loads(result.get("output", "{}"))
                result["data"] = data
                result["message"] = f"Page: {data.get('title', 'Unknown')} ({data.get('domain', '')})"
            except json.JSONDecodeError:
                pass
        return result

    def execute_javascript(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute custom JavaScript in the browser"""
        code = params.get("code", "")
        if not code:
            return {"success": False, "error": "No JavaScript code provided"}
        return self._execute_js_in_browser(code, "Executing JavaScript")

    def wait_for_element(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Wait for an element to appear on the page"""
        selector = params.get("selector", "")
        text = params.get("text", "")
        timeout = params.get("timeout", 10)
        
        if not selector and not text:
            return {"success": False, "error": "Selector or text required"}

        start = time.time()
        while time.time() - start < timeout:
            if selector:
                js_code = f"document.querySelector('{selector}') !== null ? 'found' : 'not_found'"
            else:
                js_code = f"document.body.innerText.includes('{text}') ? 'found' : 'not_found'"
            
            result = self._execute_js_in_browser(js_code, "Checking element")
            if result.get("output") == "found":
                return {"success": True, "message": f"Element found after {time.time()-start:.1f}s"}
            time.sleep(0.5)

        return {"success": False, "error": f"Element not found within {timeout}s"}

    def fast_visual_click(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Use Gemini Flash native bounding box prediction to click an element directly."""
        description = params.get("description", "")
        if not description:
            return {"success": False, "error": "Element description required"}
            
        logger.info(f"👁️ Fast Visual Click: Locating '{description}' via Gemini 2.0")
        
        # 1. Capture screen
        screenshot_res = self.full_screenshot({})
        if not screenshot_res.get("success"):
            return screenshot_res
            
        path = screenshot_res.get("path")
        
        # 2. Ask Gemini for Coordinates
        if not self.model or not path or not os.path.exists(path):
            # Try to ask the brain if it has a vision-capable fallback
            if self.brain and hasattr(self.brain, '_query_llm'):
                logger.info("Gemini local model unavailable, requesting Brain for vision coordinate prediction")
                prompt = f"Find the bounding box for: {description} on this screen. Return ONLY a valid JSON object: {{\"ymin\": 0, \"xmin\": 0, \"ymax\": 0, \"xmax\": 0}}"
                # This assumes the brain can handle vision if given a path
                text = self.brain._query_llm(prompt, image_path=path, override_prompt=True)
            else:
                return {"success": False, "error": "Gemini API or screenshot unavailable for visual click"}
        else:
            try:
                from PIL import Image
                img = Image.open(path)
                prompt = f"Find the bounding box for: {description}. Return ONLY a valid JSON object strictly matching this format, with no markdown code blocks: {{\"ymin\": 0, \"xmin\": 0, \"ymax\": 0, \"xmax\": 0}}"
                
                response = self.model.generate_content([prompt, img])
                text = response.text.strip()
            except Exception as e:
                if "expired" in str(e).lower() and self.brain:
                    logger.warning("Gemini key expired, falling back to Brain for text-based click prediction")
                    # Fallback to text-based or search through the brain
                    return {"success": False, "error": "API Key Expired. Brain fallback for vision not yet implemented for coords."}
                raise e
                
        try:
            match = re.search(r'\{[^{}]*\}', text)
            if not match:
                return {"success": False, "error": f"Failed to get exact coordinates: {text}"}
                
            box = json.loads(match.group(0))
            
            ymin, xmin, ymax, xmax = box.get("ymin", 0), box.get("xmin", 0), box.get("ymax", 0), box.get("xmax", 0)
            
            # Gemini bbox uses 0-1000 normalized coordinates
            center_x = int(((xmin + xmax) / 2000.0) * width)
            center_y = int(((ymin + ymax) / 2000.0) * height)
            
            # macOS Retina scaling adjustment logic
            import platform
            if platform.mac_ver()[0]:
                 center_x = center_x // 2
                 center_y = center_y // 2
            
            logger.info(f"🖱️ Visually snapping to: {center_x}, {center_y}")
            
            # Fire AppleScript click via internal bridge mechanism
            self._call_bridge("click", [str(center_x), str(center_y)])
            
            return {
                "success": True, 
                "message": f"Successfully clicked '{description}'", 
                "coords": {"x": center_x, "y": center_y}
            }
            
        except Exception as e:
            logger.error(f"Visual click exception: {e}")
            return {"success": False, "error": f"Visual click failed: {str(e)}"}

    def _execute_js_in_browser(self, js_code: str, description: str = "") -> Dict[str, Any]:
        """Execute JavaScript in the active browser (Safari or Chrome)"""
        browser = self._detect_browser()
        
        if browser == "Safari":
            return self._execute_js_safari(js_code, description)
        elif browser == "Google Chrome" or browser == "Brave Browser":
            return self._execute_js_chrome(js_code, description)
        else:
            return {"success": False, "error": f"No supported browser detected: {browser}"}

    def _open_or_reuse_tab(self, url: str):
        """Find an existing tab with the URL or domain, or open a new one"""
        browser = self._detect_browser()
        domain = url.split("//")[-1].split("/")[0] if "//" in url else url
        
        # AppleScript to find a tab containing the domain and focus it, or open new
        if browser == "Safari":
            script = f'''
            tell application "Safari"
                activate
                set found to false
                repeat with w in windows
                    repeat with t in tabs of w
                        if URL of t contains "{domain}" then
                            set current tab of w to t
                            set index of w to 1
                            set URL of t to "{url}"
                            set found to true
                            exit repeat
                        end if
                    end repeat
                    if found then exit repeat
                end repeat
                if not found then open location "{url}"
            end tell
            '''
        elif browser == "Google Chrome" or browser == "Brave Browser":
            script = f'''
            tell application "{browser}"
                activate
                set found to false
                repeat with w in windows
                    set tabIndex to 1
                    repeat with t in tabs of w
                        if URL of t contains "{domain}" then
                            set active tab index of w to tabIndex
                            set index of w to 1
                            set URL of t to "{url}"
                            set found to true
                            exit repeat
                        end if
                        set tabIndex to tabIndex + 1
                    end repeat
                    if found then exit repeat
                end repeat
                if not found then open location "{url}"
            end tell
            '''
        else:
            script = f'open location "{url}"'
            
        self._run_applescript(script)

    def _detect_browser(self) -> str:
        """Detect the best running browser for automation (Priority: Brave, Chrome, Safari)"""
        try:
            cmd = 'tell application "System Events" to get name of every process whose background only is false'
            result = subprocess.run(['osascript', '-e', cmd], capture_output=True, text=True)
            processes = result.stdout.strip()
            
            if "Brave Browser" in processes:
                return "Brave Browser"
            if "Google Chrome" in processes:
                return "Google Chrome"
            if "Safari" in processes:
                return "Safari"
            return "Safari" # Default fallback
        except:
            return "Safari"

    def _execute_js_safari(self, js_code: str, description: str) -> Dict[str, Any]:
        """Execute JavaScript in Safari"""
        escaped = js_code.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n')
        script = f'''
        tell application "Safari"
            set jsResult to do JavaScript "{escaped}" in current tab of window 1
            return jsResult as text
        end tell
        '''
        try:
            result = subprocess.run(
                ['osascript', '-e', script],
                capture_output=True, text=True, timeout=15
            )
            output = result.stdout.strip()
            if result.returncode == 0:
                return {"success": True, "message": description or "JS executed", "output": output}
            else:
                return {"success": False, "error": result.stderr.strip(), "output": output}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _execute_js_chrome(self, js_code: str, description: str) -> Dict[str, Any]:
        """Execute JavaScript in Chrome or Brave"""
        browser = self._detect_browser()
        escaped = js_code.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n')
        script = f'''
        tell application "{browser}"
            set jsResult to execute active tab of window 1 javascript "{escaped}"
            return jsResult as text
        end tell
        '''
        try:
            result = subprocess.run(
                ['osascript', '-e', script],
                capture_output=True, text=True, timeout=15
            )
            output = result.stdout.strip()
            if result.returncode == 0:
                return {"success": True, "message": description or "JS executed", "output": output}
            else:
                return {"success": False, "error": result.stderr.strip(), "output": output}
        except Exception as e:
            return {"success": False, "error": str(e)}

    # ═══════════════════════════════════════════════════════════════
    #  AGI THINK & ACT (Vision-Guided Browsing)
    # ═══════════════════════════════════════════════════════════════

    def smart_interact(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """AGI Vision-guided interaction loop — Jarvis thinks and acts on the page"""
        instruction = params.get("instruction", "")
        url = params.get("url", "")
        max_steps = params.get("max_steps", 5)

        if url:
            # Tab-Aware Navigation: Reuse existing tab if possible
            self._open_or_reuse_tab(url)
            time.sleep(5) # Wait for load

        logger.info(f"Starting Smart Interaction: {instruction}")
        
        last_actions = []
        
        for step in range(max_steps):
            # 1. Capture Current State
            screenshot_res = self.full_screenshot({})
            screenshot_path = screenshot_res.get("path") if screenshot_res.get("success") else None
            
            page_info_res = self.get_page_info({})
            page_info = page_info_res.get("data", {})
            dom_text_res = self.extract_page_text({})
            dom_text = dom_text_res.get("output", "")
            
            # 2. Ask Gemini for next action
            action = self._think(instruction, screenshot_path, page_info, dom_text)
            
            # [LOOP DETECTION]
            action_key = f"{action.get('action')}:{action.get('selector') or action.get('text') or action.get('key')}"
            last_actions.append(action_key)
            if len(last_actions) > 3:
                last_actions.pop(0)
            
            if len(last_actions) == 3 and len(set(last_actions)) == 1:
                logger.error(f"🛑 LOOP DETECTED: Action '{action_key}' repeated 3 times. Aborting.")
                return {
                    "success": False,
                    "error": "loop_detected",
                    "message": "Aborted due to repetitive action loop.",
                    "screenshot": screenshot_path
                }

            logger.info(f"Step {step+1}: Jarvis decided to: {action.get('thought')}")
            
            # 3. Execute Action
            if action.get("action") == "DONE":
                return {
                    "success": True, 
                    "message": f"Goal achieved in {step+1} steps: {action.get('thought')}",
                    "screenshot": screenshot_path
                }
            
            exec_res = self._execute_smart_action(action)
            if not exec_res.get("success"):
                logger.warning(f"Action failed ({exec_res.get('error')}). Initiating AGI Self-Healing Fallback...")
                
                # SELF-HEALING: If standard interaction failed, try a MACRO fallback
                if action.get("action") in ["CLICK", "TYPE"]:
                    healing_action = action.copy()
                    if action.get("action") == "CLICK":
                        healing_action["action"] = "MACRO_PRESS"
                        healing_action["key"] = "enter"
                    else:
                        healing_action["action"] = "MACRO_TYPE"
                    
                    logger.info(f"Self-Healing: Retrying with {healing_action.get('action')} fallback")
                    exec_res = self._execute_smart_action(healing_action)
            
            time.sleep(2) # Wait for page reaction
            
        return {
            "success": False, 
            "error": f"Did not reach goal in {max_steps} steps",
            "screenshot": screenshot_path
        }

    def _think(self, instruction: str, screenshot_path: str, page_info: Dict, dom_text: str) -> Dict[str, Any]:
        """Use Gemini to decide what to do next — with Fallback to Brain's centralized LLM"""
        # Strategy: Try local vision model FIRST, fallback to Brain's centralized LLM (Groq/Kimi) if needed
        
        prompt = f"""
        instruction: "{instruction}"
        current_url: {page_info.get('url')}
        page_title: {page_info.get('title')}
        
        You are JARVIS, an autonomous AGI. You are navigating a browser to fulfill the instruction.
        
        { "I have provided a screenshot of the current page state." if screenshot_path else "[NOTE: SCREENSHOT FAILED/UNAVAILABLE]" }
        
        VISIBLE TEXT CONTENT (TRUNCATED):
        ---
        {dom_text}
        ---
        
        Based on the instruction and the available context, decide the NEXT single action.
        
        AVAILABLE ACTIONS (JSON ONLY):
        - CLICK: {{"action": "CLICK", "selector": "css_selector", "thought": "why"}}
        - CLICK_BY_TEXT: {{"action": "CLICK_BY_TEXT", "text": "visible_label", "thought": "click button"}}
        - TYPE: {{"action": "TYPE", "selector": "css_selector", "text": "value", "thought": "why"}}
        - MACRO_TYPE: {{"action": "MACRO_TYPE", "text": "value", "thought": "Type physical keys"}}
        - MACRO_PRESS: {{"action": "MACRO_PRESS", "key": "tab/enter/down", "thought": "Press physical key"}}
        - SCROLL: {{"action": "SCROLL", "direction": "down/up", "thought": "why"}}
        - WAIT: {{"action": "WAIT", "seconds": 2, "thought": "why"}}
        - KEY_COMBINATION: {{"action": "KEY_COMBINATION", "keys": "command+enter", "thought": "send"}}
        - TAKE_SCREENSHOT: {{"action": "TAKE_SCREENSHOT", "thought": "verify"}}
        - DONE: {{"action": "DONE", "thought": "mission complete"}}
        
        Rules:
        1. Only return valid JSON. Format: {{"action": "...", "selector": "...", "thought": "..."}}
        2. SOCIAL MEDIA: Click post box -> type -> click post button.
        """

        # 1. Try local Gemini Vision Model
        if self.model and screenshot_path and os.path.exists(screenshot_path):
            try:
                from PIL import Image
                img = Image.open(screenshot_path)
                response = self.model.generate_content([prompt, img], timeout=20)
                text = response.text.strip()
                match = re.search(r'\{.*\}', text, re.DOTALL)
                if match:
                    return json.loads(match.group(0))
            except Exception as e:
                logger.warning(f"Local Gemini thinking failed (likely API error or timeout): {e}")
        
        # 2. Fallback to Central Brain (Groq/Kimi/etc.) — Text-based reasoning
        if self.brain and hasattr(self.brain, '_query_llm'):
            logger.info("🧠 Gemini failed/unavailable. Using Central Brain (Groq/Kimi) for text-only web reasoning...")
            # We strip the image but provide the DOM text which is often enough
            text = self.brain._query_llm(prompt, override_prompt=True)
            try:
                match = re.search(r'\{.*\}', text, re.DOTALL)
                if match:
                    return json.loads(match.group(0))
            except Exception as pe:
                logger.error(f"Fallback brain response parsing failed: {pe}")

        return {"action": "DONE", "thought": "Critical: No LLM available for web thinking."}

    def _execute_smart_action(self, action: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a smart action decided by the LLM"""
        act = action.get("action")
        selector = action.get("selector", "")
        
        if act == "CLICK":
            # AGI Hardening: Ensure browser is frontmost before clicking
            browser = self._detect_browser()
            self._run_applescript(f'tell application "{browser}" to activate')
            
            js = f"""
            (function() {{
                var el = document.querySelector('{selector}');
                if(el) {{
                    // Try to trigger a real click event
                    el.click();
                    // 2. Event sequence for modern SPAs
                    ['mousedown', 'mouseup', 'click'].forEach(type => {{
                        el.dispatchEvent(new MouseEvent(type, {{bubbles: true, cancelable: true, view: window}}));
                    }});
                    return "clicked";
                }}
                return "not_found";
            }})()
            """
            return self.execute_javascript({"code": js})
        elif act == "TYPE":
            text = action.get("text", "")
            # Try JS first, but fall back to MACRO_TYPE for contentEditable (e.g. Facebook, Twitter)
            js = f"""
            (function() {{
                var el = document.querySelector('{selector}');
                if (!el) return 'not_found';
                if (el.isContentEditable || el.getAttribute('contenteditable') === 'true' || el.getAttribute('role') === 'textbox') {{
                    return 'contenteditable';
                }}
                el.value = '{text.replace(chr(39), chr(92)+chr(39))}';
                el.dispatchEvent(new Event('input', {{bubbles:true}}));
                el.dispatchEvent(new Event('change', {{bubbles:true}}));
                return 'typed';
            }})()
            """
            result = self.execute_javascript({"code": js})
            output = result.get("output", "")
            if output in ("contenteditable", "not_found") or not result.get("success"):
                # Fall back to clipboard paste which works on all fields
                logger.info(f"TYPE JS failed ({output}), falling back to MACRO_TYPE")
                return self._call_bridge("type", [text])
            return result
        elif act == "MACRO_TYPE":
            text = action.get("text", "")
            return self._call_bridge("type", [text])
        elif act == "SCROLL":
            direction = action.get("direction", "down")
            # Limit scroll amount and add verification logic
            amount = 400 if direction == "down" else -400
            js = f"window.scrollBy(0, {amount});"
            logger.info(f"🖱️ Scrolling {direction}...")
            return self.execute_javascript({"code": js})
        elif act == "KEY_COMBINATION":
            keys = action.get("keys", "")
            return self._run_applescript(f'tell application "System Events" to keystroke "{keys}"')
        elif act == "TAKE_SCREENSHOT":
            # Just wait a bit and return success, as the next step will take a fresh screenshot
            return {"success": True, "message": "Screenshot captured for verification"}
        elif act == "WAIT":
            seconds = action.get("seconds", 2)
            time.sleep(seconds)
            return {"success": True, "message": f"Waited {seconds}s"}
        
        elif act == "CLICK_BY_TEXT":
            text = action.get("text", "")
            js = f"""
            (function() {{
                var walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, null, false);
                var node;
                var toolbarHeight = window.outerHeight - window.innerHeight;
                while(node = walk.nextNode()) {{
                    if (node.textContent.includes("{text}")) {{
                        var el = node.parentElement;
                        var rect = el.getBoundingClientRect();
                        return JSON.stringify({{
                            x: Math.round(rect.left + rect.width/2 + window.screenX), 
                            y: Math.round(rect.top + rect.height/2 + window.screenY + toolbarHeight), 
                            found: true
                        }});
                    }}
                }}
                return JSON.stringify({{found: false}});
            }})()
            """
            res = self.execute_javascript({"code": js})
            if res.get("success"):
                try:
                    import json
                    data = json.loads(res.get("output"))
                    if data.get("found"):
                        x, y = data["x"], data["y"]
                        # Adjust coordinates based on browser window offset
                        return self._call_bridge("click", [str(x), str(y)])
                except:
                    pass
            return {"success": False, "error": f"Could not find element with text: {text}"}
        
        elif act == "CLICK_BY_COORDINATES":
            x = action.get("x", 0)
            y = action.get("y", 0)
            return self._call_bridge("click", [str(x), str(y)])
        
        return {"success": False, "error": "Unknown action type"}

    def _call_bridge(self, cmd: str, args: List[str]) -> Dict[str, Any]:
        """Execute a command via the high-privilege JARVIS Bridge.app"""
        try:
            bridge_path = os.path.join(os.getcwd(), "JARVIS Bridge.app")
            script_path = os.path.join(bridge_path, "Contents/Resources/Scripts/main.scpt")
            
            if not os.path.exists(script_path):
                # Fallback: Use clipboard paste for typing (pyautogui.write garbles on macOS)
                if cmd == "type":
                    text = args[0] if args else ""
                    # Use pbcopy + Cmd+V for reliable text input on macOS
                    import subprocess as _sp
                    _sp.run(['pbcopy'], input=text.encode('utf-8'), check=True)
                    time.sleep(0.3)
                    # Cmd+V to paste
                    self._run_applescript(
                        'tell application "System Events" to keystroke "v" using command down'
                    )
                    time.sleep(0.5)
                    logger.info(f"✅ Typed {len(text)} chars via clipboard paste")
                elif cmd == "press":
                    key = args[0] if args else "return"
                    key_map = {"enter": 36, "return": 36, "tab": 48, "escape": 53, "down": 125, "up": 126}
                    key_code = key_map.get(key.lower())
                    if key_code:
                        self._run_applescript(
                            f'tell application "System Events" to key code {key_code}'
                        )
                    else:
                        self._run_applescript(
                            f'tell application "System Events" to keystroke "{key}"'
                        )
                elif cmd == "click":
                    try:
                        import pyautogui
                        x, y = int(args[0]), int(args[1])
                        pyautogui.click(x, y)
                    except Exception as ce:
                        logger.warning(f"Click fallback failed: {ce}")
                        return {"success": False, "error": str(ce)}
                return {"success": True, "message": f"Bridge fallback executed: {cmd}"}
            
            # Use osascript to load and run the script inside the bridge bundle
            # This ensures arguments are passed as a list to the 'on run' handler
            params_str = ", ".join([f'"{a}"' for a in [cmd] + args])
            osa_cmd = [
                'osascript',
                '-e', f'set theScript to load script POSIX file "{script_path}"',
                '-e', f'run script theScript with parameters {{{params_str}}}'
            ]
            
            subprocess.run(osa_cmd, check=True, capture_output=True)
            return {"success": True, "message": f"Executed via Bridge: {cmd} {args}"}
        except Exception as e:
            logger.error(f"Bridge call failed: {e}")
            return {"success": False, "error": str(e)}

    def _run_applescript(self, script: str) -> bool:
        """Run AppleScript and return success status"""
        try:
            subprocess.run(['osascript', '-e', script], check=True)
            return True
        except Exception:
            return False
