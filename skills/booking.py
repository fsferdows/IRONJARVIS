"""
Booking Skill
Uses Selenium to automate simple web booking interactions
"""

from typing import Dict, Any
from utils.logger import get_logger

logger = get_logger(__name__)

class BookingSkill:
    """Handles booking processes and interactions via Selenium"""
    
    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        logger.info("Booking skill initialized")
        
    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute booking action"""
        if action_type == 'book_anything' or action_type == 'booking_start':
            return self.book_anything(params)
            
        return {"success": False, "error": f"Unknown booking action: {action_type}"}
        
    def book_anything(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Core booking functionality using selenium"""
        url = params.get('url', 'https://www.example.com')
        logger.info(f"Opening booking URL: {url}")
        
        try:
            from selenium import webdriver
            from selenium.webdriver.chrome.service import Service as ChromeService
            
            # Use default webdriver chrome
            driver = webdriver.Chrome()
            driver.get(url)
            
            # Since selenium blocks by default if not kept alive in a daemon thread,
            # this basic implementation just returns success saying it opened the page.
            # In a full setup, the driver could be kept alive as an instance variable
            # but for demo booking, returning that the browser opened is fine, user interacts.
            
            return {
                "success": True, 
                "message": f"Opened booking portal: {url}. Please complete your booking in the browser.", 
                "url": url
            }
        except ImportError:
            return {"success": False, "error": "Selenium is not installed. Please try `pip install selenium`"}
        except Exception as e:
            # Fallback to webbrowser if selenium headless fails
            import webbrowser
            webbrowser.open(url)
            return {"success": True, "message": f"Opened booking portal using fallback browser: {url}", "error_selenium": str(e)}
