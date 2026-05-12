"""
Tool Execution Service
======================
Safely executes raw tools via JARVIS Actions Router.
"""
from typing import Dict, Any

from jarvis_api.services.jarvis_bridge import execute_action
from jarvis_api.exceptions import ToolNotAllowedError
from jarvis_api.config import config
from jarvis_api.logging_config import get_logger

logger = get_logger("tool_runner")

# Only explicitly safe tools are exposed by default.
ALLOWED_TOOLS = {
    "web_search",
    "open_browser_url",
    "system_status",
    "kb_query",
    "send_telegram_msg",
    "weather_check",
    "time_check",
    "social_post_facebook",
    "social_post_twitter",
    "social_post_linkedin",
    "social_post_messenger",
    "social_post_instagram",
    "social_post_all",
    "social_get_status",
    "file_get_latest",
    "live_vision_start",
    "live_vision_stop",
    "live_vision_status",
    "automator_run",
    "meta_post_text",
    "meta_get_accounts",
    "meta_get_me",
    "meta_list_posts",
    "meta_full_audit",
    "meta_set_token",
    "ui_ux_search",
    "create_website",
    "generate_from_brief"
}

def run_tool_safe(action: str, params: Dict[str, Any], is_admin: bool = False) -> Any:
    """Execute a tool. Admin gets bypass explicitly, else strictly verified."""
    if not is_admin and action not in ALLOWED_TOOLS:
        
        # Exception: if shell execution is explicitly enabled globally
        if action.startswith("system_execute") and config.ALLOW_SHELL_EXECUTION:
            pass # proceed
        else:
            raise ToolNotAllowedError(action)
            
    logger.info(f"Executing tool {action} (admin={is_admin})")
    
    # Run via bridged Action router / CNS
    return execute_action(action, params, is_admin=is_admin)

def get_allowed_tools() -> Dict[str, str]:
    return {
        "web_search": "Perform an internet search via DuckDuckGo/Google",
        "open_browser_url": "Open a website in the default browser",
        "system_status": "Get machine performance data",
        "kb_query": "Ask the internal knowledge graph",
        "send_telegram_msg": "Message the boss on Telegram",
        "weather_check": "Get current weather",
        "social_post_facebook": "Post a status on Facebook (Vision-guided)",
        "social_post_twitter": "Post a tweet on Twitter/X (Vision-guided)",
        "social_post_linkedin": "Post a professional update on LinkedIn (Vision-guided)",
        "social_get_status": "Summary of platform notifications and proof screenshot",
        "file_get_latest": "Find and send the newest file in a directory",
        "live_vision_start": "Start JARVIS's proactive screen monitoring",
        "live_vision_stop": "Stop JARVIS's proactive screen monitoring",
        "live_vision_status": "Get the status of the vision monitor",
        "automator_run": "Run a complex, vision-guided computer or web task",
        "meta_post_text": "Post a status/text to Facebook or Instagram",
        "meta_get_accounts": "List managed Facebook pages and Instagram accounts",
        "meta_get_me": "Get details about the connected Meta account",
        "meta_list_posts": "Fetch recent posts from the feed",
        "meta_full_audit": "Perform a deep dive into all account details and page stats"
    }
