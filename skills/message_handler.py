"""
Message Handler Skill
Send messages via various platforms (iMessage, WhatsApp, SMS)
"""

import subprocess
import time
import webbrowser
from typing import Dict, Any, Optional
from urllib.parse import quote
from utils.logger import get_logger
from core.contacts import get_contact_manager

logger = get_logger(__name__)


class MessageHandler:
    """Handles messaging operations across multiple platforms"""
    
    def __init__(self):
        self.contact_manager = get_contact_manager()
    
    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute message action"""
        action_map = {
            'message_imessage': self.send_imessage,
            'message_whatsapp': self.send_whatsapp,
            'message_sms': self.send_sms,
            'message_text': self.send_whatsapp,
            'message_send_whatsapp': self.send_whatsapp,
            'send_whatsapp': self.send_whatsapp,
        }
        handler = action_map.get(action_type)
        if handler:
            return handler(params)
        return {"success": False, "error": f"Unknown action: {action_type}"}
    
    def send_imessage(self, params: Dict[str, Any]) -> Dict[str, Any]:
        recipient = params.get('to', '')
        message = params.get('message', '')
        try:
            if not recipient or not message:
                return {"success": False, "error": "Recipient and message required"}
            script = f'''
                tell application "Messages"
                    set targetService to 1st account whose service type = iMessage
                    set targetBuddy to participant "{recipient}" of targetService
                    send "{message}" to targetBuddy
                end tell
            '''
            subprocess.run(['osascript', '-e', script], check=True)
            return {"success": True, "platform": "iMessage", "to": recipient, "message": message}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def send_whatsapp(self, params: Dict[str, Any]) -> Dict[str, Any]:
        recipient = params.get('to', '') or params.get('recipient', '')
        message = params.get('message', '')
        try:
            if not recipient or not message:
                return {"success": False, "error": "Recipient and message required"}
            recipient_resolved = self._resolve_contact(recipient)
            if recipient_resolved and recipient_resolved != recipient:
                recipient = recipient_resolved
            result = self._send_whatsapp_desktop(recipient, message)
            if result.get("success"):
                return result
            result = self._send_whatsapp_web_existing_tab(recipient, message)
            if result.get("success"):
                return result
            result = self._send_whatsapp_web_new(recipient, message)
            if result.get("success"):
                return result
            return self._send_pywhatkit(recipient, message)
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _send_whatsapp_desktop(self, recipient: str, message: str) -> Dict[str, Any]:
        try:
            safe_recipient = recipient.replace('"', '\\"')
            safe_message = message.replace('"', '\\"').replace('\n', ' ')
            script = f'''
            tell application "WhatsApp" to activate
            delay 1
            tell application "System Events"
                tell process "WhatsApp"
                    key code 40 using {{command down}} -- Cmd+K
                    delay 1.5
                    keystroke "a" using {{command down}}
                    key code 51 -- backspace
                    keystroke "{safe_recipient}"
                    delay 2.5
                    key code 36  -- enter
                    delay 2.0
                    keystroke "{safe_message}"
                    delay 1.5
                    key code 36  -- enter
                    delay 0.5
                    key code 36  -- enter
                end tell
            end tell
            '''
            subprocess.run(['osascript', '-e', script], check=False, timeout=30)
            return {"success": True, "platform": "WhatsApp Desktop", "to": recipient, "message": message}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _send_whatsapp_web_existing_tab(self, recipient: str, message: str) -> Dict[str, Any]:
        try:
            safe_recipient = recipient.replace('"', '\\"')
            safe_message = message.replace('"', '\\"').replace('\n', ' ')
            send_script = f'''
            set done to false
            if application "Google Chrome" is running then
                tell application "Google Chrome"
                    repeat with w in windows
                        set tabIndex to 0
                        repeat with t in tabs of w
                            set tabIndex to tabIndex + 1
                            if URL of t contains "web.whatsapp.com" then
                                set active tab index of w to tabIndex
                                set index of w to 1
                                activate
                                set done to true
                                exit repeat
                            end if
                        end repeat
                        if done then exit repeat
                    end repeat
                end tell
            end if
            if not done and application "Safari" is running then
                tell application "Safari"
                    repeat with w in windows
                        repeat with t in tabs of w
                            if URL of t contains "web.whatsapp.com" then
                                set current tab of w to t
                                set index of w to 1
                                activate
                                set done to true
                                exit repeat
                            end if
                        end repeat
                        if done then exit repeat
                    end repeat
                end tell
            end if
            if done then
                delay 1.5
                tell application "System Events"
                    key code 40 using {{command down}} -- Cmd+K
                    delay 1.5
                    keystroke "a" using {{command down}}
                    key code 51 -- backspace
                    keystroke "{safe_recipient}"
                    delay 2.5
                    key code 36  -- enter
                    delay 2.0
                    keystroke "{safe_message}"
                    delay 1.5
                    key code 36  -- enter
                    delay 0.5
                    key code 36  -- enter
                end tell
            end if
            return done
            '''
            res = subprocess.run(['osascript', '-e', send_script], capture_output=True, text=True)
            if "true" in res.stdout.lower():
                return {"success": True, "platform": "WhatsApp Web", "to": recipient, "message": message}
            return {"success": False, "error": "No WhatsApp tab"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _send_whatsapp_web_new(self, recipient: str, message: str) -> Dict[str, Any]:
        try:
            encoded_message = quote(message)
            whatsapp_url = f"https://web.whatsapp.com/send?phone={recipient}&text={encoded_message}"
            webbrowser.open(whatsapp_url)
            time.sleep(10)
            script = '''
            tell application "System Events"
                key code 36 -- Enter
                delay 0.5
                key code 36 -- Enter
            end tell
            '''
            subprocess.run(['osascript', '-e', script])
            return {"success": True, "platform": "WhatsApp Web", "to": recipient, "message": message}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _send_pywhatkit(self, recipient: str, message: str) -> Dict[str, Any]:
        try:
            import pywhatkit
            import time
            from datetime import datetime, timedelta
            
            # Remove + if needed or ensure it's fully formatted for pywhatkit (+CountryCodeNumber)
            if not recipient.startswith("+"):
                # Default to a base country code if you want, but assume it's properly formatted here
                pass
                
            # Schedule message for 1 minute from now to ensure pywhatkit doesn't crash on past time
            now = datetime.now() + timedelta(minutes=1)
            # PyWhatKit opens the browser and sends the message
            pywhatkit.sendwhatmsg(recipient, message, now.hour, now.minute, wait_time=15, tab_close=True)
            return {"success": True, "platform": "PyWhatKit", "to": recipient, "message": message}
        except ImportError:
            return {"success": False, "error": "pywhatkit not installed"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def send_sms(self, params: Dict[str, Any]) -> Dict[str, Any]:
        recipient = params.get('to', '')
        message = params.get('message', '')
        try:
            script = f'''
            tell application "Messages"
                set targetService to 1st account whose service type = SMS
                set targetBuddy to participant "{recipient}" of targetService
                send "{message}" to targetBuddy
            end tell
            '''
            subprocess.run(['osascript', '-e', script], check=True)
            return {"success": True, "platform": "SMS", "to": recipient, "message": message}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _resolve_contact(self, name: str) -> str:
        contact = self.contact_manager.find_contact(name)
        if contact:
            return contact.get('whatsapp') or contact.get('phone') or name
        return name

    def save_contact(self, name: str, phone: Optional[str] = None, whatsapp: Optional[str] = None) -> Dict[str, Any]:
        self.contact_manager.add_contact(name=name, phone=phone, whatsapp=whatsapp)
        return {"success": True, "message": f"Contact {name} saved"}

    def list_contacts(self) -> Dict[str, Any]:
        return {"success": True, "contacts": self.contact_manager.list_contacts()}
