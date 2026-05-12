"""
Meta Skill for JARVIS
====================
Handles interactions with Meta (Facebook/Instagram) using the Graph API.
Enables posting, account management, and data retrieval.
"""

import os
import requests
from typing import Dict, Any, List, Optional
from utils.logger import get_logger
from config.settings import Settings

logger = get_logger(__name__)
settings = Settings()

class MetaSkill:
    """AGI Meta Manager - Handles Facebook and Instagram via API"""

    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self.app_id = os.getenv('META_APP_ID', '')
        self.app_secret = os.getenv('META_APP_SECRET', '')
        self.access_token = os.getenv('META_ACCESS_TOKEN', '')
        self.base_url = "https://graph.facebook.com/v19.0"
        
        logger.info("Meta Skill initialized.")

    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute Meta actions"""
        try:
            if not self.access_token and action_type != "meta_set_token":
                return {
                    "success": False, 
                    "error": "Meta Access Token is missing. Please provide a token using 'meta_set_token' or set META_ACCESS_TOKEN in .env"
                }

            if action_type == "meta_post_text":
                return self.post_text(params.get("message", ""), params.get("target_id", "me"))
            elif action_type == "meta_get_accounts":
                return self.get_accounts()
            elif action_type == "meta_get_me":
                return self.get_me()
            elif action_type == "meta_list_posts":
                return self.list_posts(params.get("target_id", "me"))
            elif action_type == "meta_set_token":
                return self.set_token(params.get("token", ""))
            elif action_type == "meta_get_token_guide":
                return self.get_token_guide()
            elif action_type == "meta_full_audit":
                return self.full_audit()
            else:
                return {"success": False, "error": f"Unknown meta action: {action_type}"}
        except Exception as e:
            logger.error(f"Meta Skill error: {e}")
            return {"success": False, "error": str(e)}

    def set_token(self, token: str) -> Dict[str, Any]:
        """Temporarily set the access token for this session"""
        if not token:
            return {"success": False, "error": "No token provided"}
        self.access_token = token
        return {"success": True, "message": "Meta Access Token updated for this session."}

    def get_me(self) -> Dict[str, Any]:
        """Fetch basic user details"""
        url = f"{self.base_url}/me?fields=id,name,email&access_token={self.access_token}"
        response = requests.get(url)
        data = response.json()
        
        if "error" in data:
            return {"success": False, "error": data["error"].get("message", "Unknown API error")}
            
        return {"success": True, "data": data, "message": f"Connected as {data.get('name')} (ID: {data.get('id')})"}

    def get_accounts(self) -> Dict[str, Any]:
        """Fetch list of pages/accounts the user manages"""
        url = f"{self.base_url}/me/accounts?access_token={self.access_token}"
        response = requests.get(url)
        data = response.json()
        
        if "error" in data:
            return {"success": False, "error": data["error"].get("message", "Unknown API error")}
            
        return {"success": True, "accounts": data.get("data", []), "message": f"Found {len(data.get('data', []))} managed accounts."}

    def post_text(self, message: str, target_id: str = "me") -> Dict[str, Any]:
        """Post a status update or feed post"""
        if not message:
            return {"success": False, "error": "No message content provided"}
            
        # If it's a page post, we might need a Page Access Token. 
        # For 'me/feed', the user access token works.
        endpoint = f"{target_id}/feed"
        url = f"{self.base_url}/{endpoint}"
        
        payload = {
            "message": message,
            "access_token": self.access_token
        }
        
        response = requests.post(url, data=payload)
        data = response.json()
        
        if "error" in data:
            return {"success": False, "error": data["error"].get("message", "Unknown API error")}
            
        return {"success": True, "post_id": data.get("id"), "message": f"Successfully posted to Meta: {message[:50]}..."}

    def list_posts(self, target_id: str = "me") -> Dict[str, Any]:
        """List recent posts from the feed"""
        url = f"{self.base_url}/{target_id}/feed?fields=id,message,created_time&access_token={self.access_token}"
        response = requests.get(url)
        data = response.json()
        
        if "error" in data:
            return {"success": False, "error": data["error"].get("message", "Unknown API error")}
            
        return {"success": True, "posts": data.get("data", []), "message": f"Retrieved {len(data.get('data', []))} recent posts."}

    def full_audit(self) -> Dict[str, Any]:
        """Perform a comprehensive detail pull from the account"""
        logger.info("Performing full Meta account audit...")
        me = self.get_me()
        accounts = self.get_accounts()
        posts = self.list_posts()
        
        audit_data = {
            "user": me.get("data") if me.get("success") else me.get("error"),
            "pages": accounts.get("accounts") if accounts.get("success") else accounts.get("error"),
            "recent_posts": posts.get("posts") if posts.get("success") else posts.get("error")
        }
        
        return {
            "success": True,
            "data": audit_data,
            "message": "Full Meta account audit complete. I have all your details, Boss."
        }

    def get_token_guide(self) -> Dict[str, Any]:
        """Provides instructions on how to get a Meta Access Token"""
        guide = (
            "To enable me to post and access your account details, I need a 'User Access Token'.\n"
            "1. Go to the Meta for Developers portal: https://developers.facebook.com/\n"
            "2. Select your app (1002595528817390).\n"
            "3. Go to 'Tools' -> 'Graph API Explorer'.\n"
            "4. Select your App and 'Get User Access Token'.\n"
            "5. Add permissions: 'public_profile', 'email', 'publish_video', 'pages_show_list', 'pages_read_engagement', 'pages_manage_posts'.\n"
            "6. Copy the token and say: 'Jarvis, set my meta token to [TOKEN]'.\n"
            "This will allow me to act autonomously on your behalf."
        )
        return {"success": True, "message": guide}
