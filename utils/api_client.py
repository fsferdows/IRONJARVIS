"""
JARVIS API Client Adapter
=========================
A unified, resilient client adapter replacing direct core JARVIS imports
for external interfaces (Telegram, Voice, Dashboard, Scripts).

This module routes all interaction logic through HTTP to the JARVIS API,
making the system loosely coupled and highly resilient.
"""
import time
import requests
from typing import Dict, Any, Optional

from config.settings import Settings

config = Settings()

class JarvisAPIClient:
    """Central adapter to interface with the FastAPI JARVIS gateway."""
    
    def __init__(self, api_url: str = config.JARVIS_API_URL, 
                 api_key: str = config.JARVIS_API_KEY, 
                 admin_key: str = config.JARVIS_ADMIN_API_KEY):
        self.api_url = api_url.rstrip("/")
        self.headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
        self.admin_headers = {"Authorization": f"Bearer {admin_key}", "Content-Type": "application/json"}
    
    def _post(self, endpoint: str, 
              payload: Dict[str, Any], 
              timeout: int = 300, 
              retries: int = 2,
              use_admin: bool = False) -> Dict[str, Any]:
        """Send an HTTP POST with automatic retries on failure."""
        
        headers = self.admin_headers if use_admin else self.headers
        url = f"{self.api_url}{endpoint}"
        
        last_exception = None
        for attempt in range(1, retries + 2):
            try:
                response = requests.post(url, json=payload, headers=headers, timeout=timeout)
                response.raise_for_status()
                data = response.json()
                
                # If the API returned a structured error internally but HTTP 200/400
                if not data.get("success", False) and "error" in data:
                    return {"success": False, "error": data["error"]}
                    
                return data
                
            except requests.exceptions.RequestException as e:
                last_exception = str(e)
                if response := getattr(e, 'response', None):
                    try:
                        err = response.json().get("detail", str(e))
                        return {"success": False, "error": err}
                    except ValueError:
                        pass # Not JSON
                time.sleep(1) # Backoff before retry
                
        return {"success": False, "error": f"API Request failed after retries: {last_exception}"}

    def _get(self, endpoint: str, timeout: int = 15) -> Dict[str, Any]:
        """Send an HTTP GET."""
        url = f"{self.api_url}{endpoint}"
        try:
            res = requests.get(url, headers=self.headers, timeout=timeout)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.RequestException as e:
            return {"success": False, "error": str(e)}

    # --- Core Features ---

    def check_health(self) -> Dict[str, Any]:
        """Ping API health without auth."""
        try:
            res = requests.get(f"{self.api_url}/health", timeout=5)
            return res.json()
        except Exception as e:
            return {"success": False, "healthy": False, "error": str(e)}

    def process_chat(self, message: str, session_id: Optional[str] = None, 
                     user_id: str = "client", metadata: Optional[Dict[str, Any]] = None,
                     timeout: int = config.TELEGRAM_API_TIMEOUT) -> Dict[str, Any]:
        """Send a standard user query to be processed by the brain."""
        payload = {
            "message": message,
            "session_id": session_id,
            "user_id": user_id,
            "metadata": metadata or {}
        }
        return self._post("/chat", payload, timeout=timeout)

    def run_agent_task(self, goal: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Start an autonomous agent workflow in the background (Requires Admin)."""
        payload = {
            "goal": goal,
            "context": context or {},
            "user_id": "admin"
        }
        return self._post("/agent/run", payload, timeout=10, use_admin=True)

    def get_agent_task(self, task_id: str) -> Dict[str, Any]:
        """Poll the status of an autonomous task."""
        return self._get(f"/agent/task/{task_id}")
        
    def execute_tool(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Trigger an internal atomic tool securely."""
        return self._post("/tools/run", {"action": action, "params": params}, timeout=1800)
        
    def execute_tool_admin(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Trigger any tool with admin privileges."""
        return self._post("/tools/run", {"action": action, "params": params}, timeout=1800, use_admin=True)

    def send(self, message: str, recipient: Optional[str] = None, 
             channel: str = "telegram") -> Dict[str, Any]:
        """Send a message via the specified channel (telegram, email, etc.)."""
        payload = {
            "message": message,
            "recipient": recipient,
            "channel": channel
        }
        return self._post("/send", payload, timeout=30)

    def search_memory(self, query: str, top_k: int = 5) -> Dict[str, Any]:
        """Search the universal knowledge graph/memory vectors."""
        return self._post("/memory/search", {"query": query, "top_k": top_k}, timeout=15)

    def get_system_status(self) -> Dict[str, Any]:
        """Get JARVIS diagnostic health."""
        return self._get("/system/status", timeout=10)
        
    def reload_brain(self) -> Dict[str, Any]:
        """Force a hot-reload of the backend model parameters via admin privileges."""
        return self._post("/system/reload", payload={}, timeout=15, use_admin=True)

# Singleton global instance
api = JarvisAPIClient()
