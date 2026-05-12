"""
Deep Link & URL Handler for JARVIS
===================================
Directly opens any URL, deep link, app scheme, or web resource on command.
Supports:
- Standard URLs (https://...)
- App deep links (spotify://, whatsapp://, etc.)
- Smart URL inference from partial input
- Social media direct navigation
- File downloads
"""

import subprocess
import re
import webbrowser
from typing import Dict, Any, Optional
from utils.logger import get_logger

logger = get_logger(__name__)


class DeepLinkHandler:
    """Handle all URL and deep link operations"""

    # Common URL shortcuts
    URL_SHORTCUTS = {
        'youtube': 'https://www.youtube.com',
        'yt': 'https://www.youtube.com',
        'google': 'https://www.google.com',
        'gmail': 'https://mail.google.com',
        'github': 'https://github.com',
        'twitter': 'https://twitter.com',
        'x': 'https://x.com',
        'facebook': 'https://www.facebook.com',
        'fb': 'https://www.facebook.com',
        'instagram': 'https://www.instagram.com',
        'insta': 'https://www.instagram.com',
        'linkedin': 'https://www.linkedin.com',
        'reddit': 'https://www.reddit.com',
        'spotify': 'https://open.spotify.com',
        'whatsapp': 'https://web.whatsapp.com',
        'telegram': 'https://web.telegram.org',
        'chatgpt': 'https://chat.openai.com',
        'claude': 'https://claude.ai',
        'amazon': 'https://www.amazon.com',
        'netflix': 'https://www.netflix.com',
        'wikipedia': 'https://www.wikipedia.org',
        'stackoverflow': 'https://stackoverflow.com',
        'maps': 'https://maps.google.com',
        'drive': 'https://drive.google.com',
        'docs': 'https://docs.google.com',
        'sheets': 'https://sheets.google.com',
        'notion': 'https://www.notion.so',
        'figma': 'https://www.figma.com',
        'canva': 'https://www.canva.com',
        'twitch': 'https://www.twitch.tv',
        'discord': 'https://discord.com/channels/@me',
        'tiktok': 'https://www.tiktok.com',
        'pinterest': 'https://www.pinterest.com',
        'medium': 'https://medium.com',
        'hackernews': 'https://news.ycombinator.com',
        'hn': 'https://news.ycombinator.com',
    }

    # App deep link schemes (macOS)
    APP_SCHEMES = {
        'spotify': 'spotify://',
        'whatsapp': 'whatsapp://',
        'telegram': 'tg://',
        'slack': 'slack://',
        'discord': 'discord://',
        'zoom': 'zoommtg://',
        'vscode': 'vscode://',
        'finder': 'file:///',
        'facetime': 'facetime://',
        'maps': 'maps://',
        'mail': 'mailto:',
        'messages': 'imessage://',
        'notes': 'mobilenotes://',
        'music': 'music://',
        'podcasts': 'podcasts://',
        'photos': 'photos://',
        'calendar': 'calshow://',
        'settings': 'x-apple.systempreferences://',
    }

    # Social media profile URL patterns  
    SOCIAL_PATTERNS = {
        'twitter_profile': (r'(?:twitter|x)\s+(?:profile\s+)?(?:of\s+)?@?(\w+)', 'https://x.com/{0}'),
        'instagram_profile': (r'instagram\s+(?:profile\s+)?(?:of\s+)?@?(\w+)', 'https://www.instagram.com/{0}'),
        'github_profile': (r'github\s+(?:profile\s+)?(?:of\s+)?@?(\w+)', 'https://github.com/{0}'),
        'youtube_channel': (r'youtube\s+(?:channel\s+)?(?:of\s+)?@?(\w+)', 'https://www.youtube.com/@{0}'),
        'linkedin_profile': (r'linkedin\s+(?:profile\s+)?(?:of\s+)?(\w+)', 'https://www.linkedin.com/in/{0}'),
        'reddit_user': (r'reddit\s+(?:user\s+)?(?:of\s+)?u/(\w+)', 'https://www.reddit.com/user/{0}'),
        'reddit_sub': (r'(?:subreddit|r/)\s*(\w+)', 'https://www.reddit.com/r/{0}'),
    }

    def __init__(self):
        logger.info("✓ Deep Link Handler initialized")

    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a deep link action"""
        try:
            if action_type in ('deep_link_open', 'link_open', 'open_link'):
                return self.open_link(params)
            elif action_type == 'deep_link_app':
                return self.open_app_link(params)
            elif action_type == 'deep_link_social':
                return self.open_social(params)
            elif action_type == 'deep_link_download':
                return self.download_url(params)
            else:
                return {"success": False, "error": f"Unknown deep link action: {action_type}"}
        except Exception as e:
            logger.error(f"Deep link error: {e}")
            return {"success": False, "error": str(e)}

    def open_link(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Open any URL or shortcut"""
        url = params.get("url", "").strip()
        
        if not url:
            return {"success": False, "error": "No URL provided"}

        # Check shortcuts first
        url_lower = url.lower().strip()
        if url_lower in self.URL_SHORTCUTS:
            url = self.URL_SHORTCUTS[url_lower]
        
        # Add protocol if missing
        if not url.startswith(('http://', 'https://', 'file://')):
            if '.' in url:
                url = 'https://' + url
            else:
                # Not a URL, might be a search
                url = f'https://www.google.com/search?q={url}'

        return self._open_url(url)

    def open_app_link(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Open an app-specific deep link"""
        app = params.get("app", "").lower()
        action = params.get("action", "")
        
        scheme = self.APP_SCHEMES.get(app)
        if not scheme:
            return {"success": False, "error": f"No deep link scheme for: {app}"}

        url = scheme
        if action:
            url += action

        return self._open_url(url)

    def open_social(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Open a social media profile or page"""
        query = params.get("query", "").strip()
        
        if not query:
            return {"success": False, "error": "No social media query provided"}

        for name, (pattern, url_template) in self.SOCIAL_PATTERNS.items():
            match = re.match(pattern, query, re.IGNORECASE)
            if match:
                username = match.group(1)
                url = url_template.format(username)
                return self._open_url(url)

        return {"success": False, "error": f"Could not parse social media query: {query}"}

    def download_url(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Download a file from URL"""
        url = params.get("url", "")
        if not url:
            return {"success": False, "error": "No URL provided for download"}

        try:
            import os
            downloads_dir = os.path.expanduser("~/Downloads")
            filename = url.split("/")[-1] or "download"
            filepath = os.path.join(downloads_dir, filename)
            
            result = subprocess.run(
                ['curl', '-L', '-o', filepath, url],
                capture_output=True, text=True, timeout=60
            )
            
            if result.returncode == 0:
                return {"success": True, "message": f"Downloaded to {filepath}"}
            else:
                return {"success": False, "error": f"Download failed: {result.stderr}"}
                
        except Exception as e:
            return {"success": False, "error": f"Download error: {e}"}

    def resolve_url(self, text: str) -> Optional[str]:
        """
        Try to extract or infer a URL from natural language text.
        Returns the URL if found, None otherwise.
        """
        # Direct URL
        url_match = re.search(r'(https?://\S+)', text)
        if url_match:
            return url_match.group(1)

        # Domain-like pattern
        domain_match = re.search(r'([\w-]+\.(?:com|org|net|io|dev|ai|co|me|app|edu|gov)(?:/\S*)?)', text)
        if domain_match:
            return 'https://' + domain_match.group(1)

        # Shortcut
        text_lower = text.lower().strip()
        for shortcut, url in self.URL_SHORTCUTS.items():
            if shortcut in text_lower:
                return url

        return None

    def _open_url(self, url: str) -> Dict[str, Any]:
        """Open URL using the system's default browser"""
        try:
            subprocess.run(['open', url], check=True, capture_output=True, timeout=5)
            logger.info(f"✓ Opened: {url}")
            return {"success": True, "message": f"Opened {url}"}
        except subprocess.CalledProcessError:
            # Fallback to webbrowser module
            try:
                webbrowser.open(url)
                return {"success": True, "message": f"Opened {url}"}
            except Exception as e:
                return {"success": False, "error": f"Could not open URL: {e}"}
        except Exception as e:
            return {"success": False, "error": str(e)}
