"""
Telegram Handler Skill
Send and receive messages via Telegram
"""

import os
from typing import Dict, Any
from utils.logger import get_logger
from config.settings import Settings

logger = get_logger(__name__)
settings = Settings()


class TelegramHandler:
    """Handle Telegram messaging"""

    def __init__(self):
        self.bot_token = settings.TELEGRAM_BOT_TOKEN
        self.chat_id = settings.TELEGRAM_CHAT_ID
        self.available = bool(self.bot_token and self.chat_id)

        if not self.available:
            logger.warning("Telegram not configured: set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID")
        else:
            logger.info("✓ Telegram handler initialized")

    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a Telegram action"""
        try:
            if not self.available:
                return {"success": False, "error": "Telegram not configured"}

            if action_type == "telegram_send":
                return self.send_message(params.get("message", ""), params.get("chat_id", self.chat_id))
            elif action_type == "telegram_send_photo":
                return self.send_photo(params.get("photo_url", ""), params.get("caption", ""))
            elif action_type == "telegram_send_document":
                return self.send_document(params.get("file_path", ""), params.get("caption", ""))
            else:
                return {"success": False, "error": f"Unknown Telegram action: {action_type}"}

        except Exception as e:
            logger.error(f"Telegram error: {e}")
            return {"success": False, "error": str(e)}

    def send_message(self, message: str, chat_id: str = None) -> Dict[str, Any]:
        """Send a Telegram message"""
        try:
            if not message:
                return {"success": False, "error": "No message provided"}

            import requests

            chat_id = chat_id or self.chat_id
            url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
            payload = {
                "chat_id": chat_id,
                "text": message
            }

            response = requests.post(url, json=payload, timeout=10)

            if response.status_code == 200:
                logger.info(f"✓ Telegram message sent to {chat_id}")
                return {"success": True, "message": "Message sent to Telegram"}
            else:
                logger.error(f"Telegram API error: {response.status_code}")
                return {"success": False, "error": f"Telegram API error: {response.status_code}"}

        except Exception as e:
            logger.error(f"Error sending Telegram message: {e}")
            return {"success": False, "error": str(e)}

    def send_photo(self, photo_url: str, caption: str = "") -> Dict[str, Any]:
        """Send a Telegram photo"""
        try:
            import requests

            url = f"https://api.telegram.org/bot{self.bot_token}/sendPhoto"
            payload = {
                "chat_id": self.chat_id,
                "photo": photo_url,
                "caption": caption
            }

            response = requests.post(url, json=payload, timeout=10)

            if response.status_code == 200:
                logger.info("✓ Telegram photo sent")
                return {"success": True, "message": "Photo sent to Telegram"}
            else:
                return {"success": False, "error": f"Telegram API error: {response.status_code}"}

        except Exception as e:
            logger.error(f"Error sending Telegram photo: {e}")
            return {"success": False, "error": str(e)}

    def send_document(self, file_path: str, caption: str = "") -> Dict[str, Any]:
        """Send a document or file to Telegram"""
        try:
            import requests
            import os

            if not os.path.exists(file_path):
                return {"success": False, "error": f"File not found: {file_path}"}

            url = f"https://api.telegram.org/bot{self.bot_token}/sendDocument"
            data = {"chat_id": self.chat_id, "caption": caption}
            with open(file_path, "rb") as f:
                files = {"document": f}
                response = requests.post(url, data=data, files=files, timeout=60)

            if response.status_code == 200:
                logger.info(f"✓ Telegram document sent: {file_path}")
                return {"success": True, "message": f"File {os.path.basename(file_path)} sent to Boss via Telegram"}
            else:
                return {"success": False, "error": f"Telegram API error: {response.text}"}

        except Exception as e:
            logger.error(f"Error sending Telegram document: {e}")
            return {"success": False, "error": str(e)}
