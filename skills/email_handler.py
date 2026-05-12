"""
Email Handler Skill
Send and manage emails
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, Any
from utils.logger import get_logger
from config.settings import Settings

logger = get_logger(__name__)
settings = Settings()


class EmailHandler:
    """Handles email operations"""
    
    def __init__(self):
        self.smtp_server = settings.SMTP_SERVER
        self.smtp_port = settings.SMTP_PORT
        self.email_address = settings.EMAIL_ADDRESS
        self.email_password = settings.EMAIL_PASSWORD
    
    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute email action"""
        
        action_map = {
            'email_send': self.send_email,
            'email': self.send_email,
        }
        
        handler = action_map.get(action_type)
        if handler:
            return handler(params)
        else:
            return {"success": False, "error": f"Unknown action: {action_type}"}
    
    def send_email(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Send an email"""
        to_email = params.get('to', '')
        subject = params.get('subject', 'No Subject')
        body = params.get('body', '')
        
        try:
            # Create message
            message = MIMEMultipart()
            message['From'] = self.email_address
            message['To'] = to_email
            message['Subject'] = subject
            
            # Add body
            message.attach(MIMEText(body, 'plain'))
            
            # Connect to SMTP server
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.email_address, self.email_password)
                server.send_message(message)
            
            logger.info(f"Email sent to {to_email}")
            return {"success": True, "to": to_email, "subject": subject}
            
        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            return {"success": False, "error": str(e)}
