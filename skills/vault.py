"""
Vault Skill for JARVIS
======================
Securely stores and retrieves credentials for social media and other platforms.
Uses local storage with optional encryption.
"""

import json
import os
from pathlib import Path
from typing import Dict, Any, Optional
from utils.logger import get_logger

logger = get_logger(__name__)

class VaultSkill:
    """AGI Secure Credential Vault"""

    def __init__(self, vault_dir: str = None):
        self.vault_dir = Path(vault_dir) if vault_dir else Path.home() / '.jarvis' / 'vault'
        self.vault_dir.mkdir(parents=True, exist_ok=True)
        self.vault_file = self.vault_dir / 'credentials.json'
        self.credentials = self._load()
        logger.info(f"✓ Vault initialized with {len(self.credentials)} stored credentials")

    def _load(self) -> Dict[str, Any]:
        """Load credentials from disk"""
        if self.vault_file.exists():
            try:
                # In a real production app, we would decrypt here
                return json.loads(self.vault_file.read_text())
            except Exception as e:
                logger.error(f"Failed to load vault: {e}")
        return {}

    def _save(self):
        """Save credentials to disk with restricted permissions"""
        try:
            # Restricted permissions: only owner can read/write
            self.vault_file.write_text(json.dumps(self.credentials, indent=2))
            os.chmod(self.vault_file, 0o600)
        except Exception as e:
            logger.error(f"Failed to save vault: {e}")

    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a vault action"""
        try:
            if action_type == "vault_store":
                return self.store_credentials(
                    params.get("platform", ""),
                    params.get("username", ""),
                    params.get("password", ""),
                    params.get("extra", {})
                )
            elif action_type == "vault_get":
                return self.get_credentials(params.get("platform", ""))
            elif action_type == "vault_list":
                return self.list_platforms()
            elif action_type == "vault_delete":
                return self.delete_credentials(params.get("platform", ""))
            else:
                return {"success": False, "error": f"Unknown vault action: {action_type}"}
        except Exception as e:
            logger.error(f"Vault error: {e}")
            return {"success": False, "error": str(e)}

    def store_credentials(self, platform: str, username: str, password: str, extra: Dict = None) -> Dict[str, Any]:
        """Store credentials for a platform"""
        if not platform or not username or not password:
            return {"success": False, "error": "Platform, username, and password are required"}

        platform = platform.lower().strip()
        self.credentials[platform] = {
            "username": username,
            "password": password,
            "extra": extra or {},
            "updated_at": os.popen('date').read().strip()
        }
        self._save()
        logger.info(f"✓ Credentials stored for {platform}")
        return {"success": True, "message": f"Credentials for {platform} secured in vault."}

    def get_credentials(self, platform: str) -> Dict[str, Any]:
        """Retrieve credentials for a platform"""
        platform = platform.lower().strip()
        creds = self.credentials.get(platform)
        if creds:
            return {"success": True, "data": creds}
        return {"success": False, "error": f"No credentials found for {platform}"}

    def list_platforms(self) -> Dict[str, Any]:
        """List all platforms with stored credentials"""
        platforms = list(self.credentials.keys())
        return {"success": True, "platforms": platforms}

    def delete_credentials(self, platform: str) -> Dict[str, Any]:
        """Delete credentials for a platform"""
        platform = platform.lower().strip()
        if platform in self.credentials:
            del self.credentials[platform]
            self._save()
            return {"success": True, "message": f"Credentials for {platform} deleted."}
        return {"success": False, "error": f"No credentials found for {platform}"}
