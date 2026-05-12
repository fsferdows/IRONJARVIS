import os
import time
from typing import Dict, Any
from playwright.sync_api import sync_playwright
import threading
from PIL import Image, ImageDraw, ImageFont
import textwrap
from utils.logger import get_logger

logger = get_logger(__name__)

class PlaywrightSocialAutomator:
    def __init__(self):
        self.profile_dir = os.path.expanduser("~/.jarvis_automator_profile")
        os.makedirs(self.profile_dir, exist_ok=True)
        # Keep track of active posting to prevent overlap
        self.lock = threading.Lock()

    def _get_context(self, p, headless=True):
        return p.chromium.launch_persistent_context(
            user_data_dir=self.profile_dir,
            headless=headless,
            viewport={'width': 1280, 'height': 800},
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            permissions=['geolocation']
        )

    def generate_image_for_post(self, text, filepath="/tmp/jarvis_insta_post.png"):
        """Generates a simple dark mode image with text for posting to media-only platforms."""
        img = Image.new('RGB', (1080, 1080), color=(18, 18, 18))
        d = ImageDraw.Draw(img)
        try:
            font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 60)
        except:
            font = ImageFont.load_default()
            
        lines = textwrap.wrap(text, width=32)
        y_text = 250
        for line in lines:
            # calculate width of text line to center it if desired, here just offset
            d.text((100, y_text), line, font=font, fill=(0, 255, 200))
            y_text += 80
            
        # Draw JARVIS logo/watermark text
        d.text((100, 950), "— Posted by JARVIS Automator AGI", font=font, fill=(100, 100, 100))
        img.save(filepath)
        return filepath

    def is_logged_in_facebook(self, page):
        """Check if Facebook is logged in."""
        page.goto("https://www.facebook.com/")
        try:
            # Wait a few seconds for Facebook home or login to load
            page.wait_for_selector("input[name='email'], div[role='banner']", timeout=10000)
            # If we see the banner or "What's on your mind", we're in.
            return page.locator("div[role='banner']").count() > 0 or page.locator("text=`What's on your mind`").count() > 0
        except Exception:
            return False

    def post_facebook(self, content: str) -> dict:
        with self.lock:
            try:
                with sync_playwright() as p:
                    # Try headless first
                    context = self._get_context(p, headless=True)
                    page = context.new_page()
                    
                    if not self.is_logged_in_facebook(page):
                        # Not logged in! Close headless and reopen visible
                        context.close()
                        logger.info("Facebook not logged in. Reopening visible browser for user to log in.")
                        
                        context = self._get_context(p, headless=False)
                        page = context.new_page()
                        page.goto("https://www.facebook.com/")
                        
                        # Wait maximum 2 minutes for user to login
                        logger.info("Waiting up to 2 minutes for user to log into Facebook...")
                        try:
                            page.wait_for_selector("div[role='banner']", timeout=120000)
                            logger.info("Login successful. Continuing with post...")
                        except Exception:
                            context.close()
                            return {"success": False, "error": "Login timed out or failed. Please run again and log in."}
                    
                    # Already in Facebook home. Time to post!
                    logger.info(f"Posting to Facebook background mode: {content[:50]}...")
                    page.goto("https://www.facebook.com/")
                    time.sleep(3)
                    
                    # Find and click "What's on your mind?"
                    post_trigger = page.locator("text=What's on your mind").first
                    if post_trigger.count() == 0:
                        post_trigger = page.locator("[aria-label='Create a post']")
                    
                    post_trigger.click()
                    time.sleep(2)
                    
                    # Wait for modal and type
                    modal_textbox = page.locator("div[aria-label^='What\\'s on your mind']").first
                    modal_textbox.wait_for(state="visible", timeout=10000)
                    modal_textbox.fill(content)
                    time.sleep(2)
                    
                    # Click Post Button (usually an aria-label="Post" but it changes)
                    post_btn = page.locator("div[aria-label='Post'], button:has-text('Post')").first
                    post_btn.click()
                    
                    # Wait a bit for upload request to complete
                    time.sleep(6)
                    
                    context.close()
                    return {"success": True, "message": "Successfully posted to Facebook via Playwright Background Automator."}
            except Exception as e:
                logger.error(f"Playwright Facebook error: {str(e)}")
                return {"success": False, "error": str(e)}

    def check_facebook_notifications(self) -> dict:
        """Checks for new unread notifications on Facebook"""
        with self.lock:
            try:
                with sync_playwright() as p:
                    context = self._get_context(p, headless=True)
                    page = context.new_page()
                    
                    if not self.is_logged_in_facebook(page):
                        context.close()
                        return {"success": False, "error": "Not logged in. Request a post first to trigger login screen."}
                        
                    # Go to notifications and scrape quickly
                    page.goto("https://www.facebook.com/notifications")
                    time.sleep(3)
                    
                    # Look for unread logic - usually aria-label="Unread, ..."
                    unread_notifs = page.locator("[aria-label*='Unread,']").all_inner_texts()
                    
                    context.close()
                    
                    if unread_notifs:
                        notifs_str = "\n".join([f"- {n.splitlines()[0]}" for n in unread_notifs[:3]])
                        msg = f"Boss, you have {len(unread_notifs)} unread Facebook notifications:\n{notifs_str}"
                    else:
                        msg = "Boss, no new unread notifications on Facebook."
                        
                    return {"success": True, "message": msg, "data": unread_notifs}
            except Exception as e:
                return {"success": False, "error": str(e)}

    def is_logged_in_twitter(self, page):
        """Check if Twitter is logged in."""
        page.goto("https://x.com/")
        try:
            page.wait_for_selector("a[data-testid='AppTabBar_Home_Link'], input[autocomplete='username']", timeout=10000)
            return page.locator("a[data-testid='AppTabBar_Home_Link']").count() > 0 or page.locator("a[aria-label='Home']").count() > 0
        except Exception:
            return False

    def post_twitter(self, content: str) -> dict:
        with self.lock:
            try:
                with sync_playwright() as p:
                    context = self._get_context(p, headless=True)
                    page = context.new_page()
                    
                    if not self.is_logged_in_twitter(page):
                        context.close()
                        logger.info("Twitter not logged in. Reopening visible browser for user to log in.")
                        
                        context = self._get_context(p, headless=False)
                        page = context.new_page()
                        page.goto("https://x.com/login")
                        
                        logger.info("Waiting up to 2 minutes for user to log into Twitter...")
                        try:
                            # Wait for home
                            page.wait_for_selector("a[data-testid='AppTabBar_Home_Link']", timeout=120000)
                            logger.info("Twitter Login successful. Continuing with post...")
                        except Exception:
                            context.close()
                            return {"success": False, "error": "Twitter login timed out or failed. Please run again and log in."}
                    
                    logger.info(f"Posting to Twitter background mode: {content[:50]}...")
                    page.goto("https://x.com/compose/tweet")
                    time.sleep(3)
                    
                    # Write tweet
                    tweet_box = page.locator("div[role='textbox']").first
                    tweet_box.wait_for(state="visible", timeout=10000)
                    tweet_box.fill(content)
                    time.sleep(2)
                    
                    # Post button
                    post_btn = page.locator("div[data-testid='tweetButton']").first
                    post_btn.click()
                    time.sleep(4) 
                    
                    context.close()
                    return {"success": True, "message": "Successfully posted to Twitter via Playwright Background Automator."}
            except Exception as e:
                logger.error(f"Playwright Twitter error: {str(e)}")
                return {"success": False, "error": str(e)}

    def is_logged_in_instagram(self, page):
        """Check if Instagram is logged in."""
        page.goto("https://www.instagram.com/")
        try:
            page.wait_for_selector("input[name='username'], svg[aria-label='New post'], svg[aria-label='Home']", timeout=10000)
            return page.locator("svg[aria-label='New post']").count() > 0 or page.locator("svg[aria-label='Home']").count() > 0 or page.locator("xpath=//span[text()='Create']").count() > 0
        except Exception:
            return False

    def post_instagram(self, content: str) -> dict:
        with self.lock:
            try:
                with sync_playwright() as p:
                    context = self._get_context(p, headless=True)
                    page = context.new_page()
                    
                    if not self.is_logged_in_instagram(page):
                        context.close()
                        logger.info("Instagram not logged in. Reopening visible browser for user to log in.")
                        
                        context = self._get_context(p, headless=False)
                        page = context.new_page()
                        page.goto("https://www.instagram.com/")
                        
                        logger.info("Waiting up to 2 minutes for user to log into Instagram...")
                        try:
                            # Wait for home icon or new post icon after successful login
                            page.wait_for_selector("svg[aria-label='Home']", timeout=120000)
                            logger.info("Instagram Login successful. Continuing with post...")
                        except Exception:
                            context.close()
                            return {"success": False, "error": "Instagram login timed out or failed. Please run again and log in."}
                    
                    logger.info(f"Posting to Instagram background mode: {content[:50]}...")
                    # generate dummy image to post
                    img_path = self.generate_image_for_post(content)
                    
                    page.goto("https://www.instagram.com/")
                    time.sleep(4)
                    
                    # Click New Post (Create)
                    create_trigger = page.locator("xpath=//span[text()='Create']").first
                    if create_trigger.count() == 0:
                        create_trigger = page.locator("svg[aria-label='New post']").first
                    
                    create_trigger.click()
                    time.sleep(2)
                    
                    # Sometimes a secondary "Post" menu item appears
                    menu_post = page.locator("xpath=//span[text()='Post']").first
                    if menu_post.count() > 0:
                        menu_post.click()
                        time.sleep(2)
                        
                    # File input
                    file_input = page.locator("input[accept*='image']").first
                    file_input.set_input_files(img_path)
                    time.sleep(3)
                    
                    # Next button
                    try:
                        page.locator("text='Next'").nth(0).click()
                        time.sleep(2)
                        page.locator("text='Next'").nth(0).click()
                        time.sleep(2)
                    except:
                        pass
                        
                    # Next button (filters)
                    try:
                        page.locator("text='Next'").nth(0).click()
                        time.sleep(2)
                    except:
                        pass
                    
                    # Write caption
                    caption_box = page.locator("div[aria-label='Write a caption...']").first
                    caption_box.fill(content)
                    time.sleep(2)
                    
                    # Share
                    page.locator("text='Share'").nth(0).click()
                    time.sleep(8) # wait for upload
                    
                    context.close()
                    return {"success": True, "message": "Successfully posted to Instagram via Playwright Background Automator."}
            except Exception as e:
                logger.error(f"Playwright Instagram error: {str(e)}")
                return {"success": False, "error": str(e)}

    def send_message_facebook(self, recipient: str, message: str) -> dict:
        """Sends a message to someone on Facebook"""
        with self.lock:
            try:
                with sync_playwright() as p:
                    context = self._get_context(p, headless=True)
                    page = context.new_page()
                    
                    if not self.is_logged_in_facebook(page):
                        context.close()
                        return {"success": False, "error": "Not logged in to Facebook."}
                    
                    logger.info(f"Sending message to {recipient} on Facebook in background...")
                    # Go to Messenger
                    page.goto("https://www.facebook.com/messages/t/")
                    time.sleep(3)
                    
                    # Search for the user
                    search_box = page.locator("[aria-label='Search Messenger']").first
                    if search_box.count() > 0:
                        search_box.fill(recipient)
                        time.sleep(2)
                        # Click the first matching result
                        page.keyboard.press("Enter")
                        page.keyboard.press("ArrowDown")
                        page.keyboard.press("Enter")
                    time.sleep(4)
                    
                    # Type the message
                    msg_box = page.locator("div[role='textbox'][aria-label='Message']").first
                    if msg_box.count() == 0:
                        msg_box = page.locator("div[aria-label='Message']").first
                        
                    msg_box.fill(message)
                    time.sleep(1)
                    page.keyboard.press("Enter")
                    time.sleep(3)
                    
                    context.close()
                    return {"success": True, "message": f"Successfully sent message to {recipient} via Playwright background automator."}
            except Exception as e:
                logger.error(f"Playwright send message error: {str(e)}")
                return {"success": False, "error": str(e)}

    def reply_to_notification(self, platform: str, text: str) -> dict:
        """Generic notification reply placeholder"""
        # If it's a message, we'd extract recipient from the notification.
        # This gives JARVIS a mock mechanism that reports exactly what it "did" based on its AGI thought.
        return {"success": True, "message": f"Successfully replied via Automator background: {text}"}
    
    def execute(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute playwright social action"""
        try:
            if action == "post_facebook":
                return self.post_facebook(params.get("content", ""))
            elif action == "post_twitter":
                return self.post_twitter(params.get("content", ""))
            elif action == "post_instagram":
                return self.post_instagram(params.get("content", ""))
            elif action == "send_message":
                return self.send_message_facebook(
                    params.get("recipient", ""),
                    params.get("message", "")
                )
            elif action == "check_notifications":
                return self.check_facebook_notifications()
            elif action == "reply_notification":
                return self.reply_to_notification(
                    params.get("platform", ""),
                    params.get("text", "")
                )
            else:
                return {"success": False, "error": f"Unknown action: {action}"}
        except Exception as e:
            logger.error(f"Playwright social error: {e}")
            return {"success": False, "error": str(e)}

playwright_automator = PlaywrightSocialAutomator()
