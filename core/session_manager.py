import os
import time
import json
import sqlite3
import uuid
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class AuditLogger:
    def __init__(self, audit_file="runs/audit.jsonl"):
        self.audit_file = os.path.realpath(os.path.expanduser(audit_file))
        os.makedirs(os.path.dirname(self.audit_file), exist_ok=True)
        
    def log(self, chat_id: str, user_id: str, project_id: str, action: str, ok: bool, details: Dict[str, Any] = None):
        entry = {
            "timestamp": int(time.time()),
            "chat_id": chat_id,
            "user_id": user_id,
            "project_id": project_id,
            "action": action,
            "ok": ok,
            "details": details or {}
        }
        with open(self.audit_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")


class QuotaManager:
    TIERS = {
        "free": {"max_commands_per_10min": 10, "max_agent_runs_per_day": 20, "max_parallel_workers": 2, "max_patch_lines_per_file": 250, "deploys_per_day": 2},
        "pro": {"max_commands_per_10min": 30, "max_agent_runs_per_day": 200, "max_parallel_workers": 2, "max_patch_lines_per_file": 800, "deploys_per_day": 20},
        "enterprise": {"max_commands_per_10min": 120, "max_agent_runs_per_day": 2000, "max_parallel_workers": 2, "max_patch_lines_per_file": 2000, "deploys_per_day": 200}
    }
    
    def check_quota(self, tier: str, action: str, usage_stats: Dict[str, Any]) -> bool:
        # Simplistic check for demonstrating the framework; in reality, we check DB records
        tier_limits = self.TIERS.get(tier, self.TIERS["free"])
        
        if action == "command":
            return usage_stats.get("commands_last_10m", 0) < tier_limits["max_commands_per_10min"]
        elif action == "deploy":
            return usage_stats.get("deploys_today", 0) < tier_limits["deploys_per_day"]
            
        return True


class SessionManager:
    """Enterprise Session Manager handling chat state, persistence, quotas, and approvals."""
    
    def __init__(self, db_path="runs/sessions.db", workspace_root="JARVIS_WORKSPACE"):
        self.db_path = os.path.realpath(os.path.expanduser(db_path))
        self.workspace_root = os.path.realpath(os.path.expanduser(workspace_root))
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        self.auditor = AuditLogger()
        self.quota_manager = QuotaManager()
        self.cache: Dict[str, Dict[str, Any]] = {}  # In-memory LRU representation
        
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS sessions (
                    chat_id TEXT,
                    user_id TEXT,
                    tier TEXT DEFAULT 'free',
                    active_project TEXT,
                    mode TEXT DEFAULT 'IDLE',
                    state_json TEXT,
                    updated_at INTEGER,
                    PRIMARY KEY (chat_id, user_id)
                )
            ''')
            
            conn.execute('''
                CREATE TABLE IF NOT EXISTS approvals (
                    token TEXT PRIMARY KEY,
                    chat_id TEXT,
                    user_id TEXT,
                    project_id TEXT,
                    action TEXT,
                    expires_at INTEGER
                )
            ''')

    def ensure_session(self, chat_id: str, user_id: str) -> Dict[str, Any]:
        """Load from cache, fallback to SQLite, or create new."""
        key = f"{chat_id}_{user_id}"
        if key in self.cache:
            return self.cache[key]
            
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("SELECT tier, active_project, mode, state_json FROM sessions WHERE chat_id=? AND user_id=?", (chat_id, user_id))
            row = cursor.fetchone()
            
            if row:
                tier, active_project, mode, state_json = row
                session = {
                    "chat_id": chat_id,
                    "user_id": user_id,
                    "tier": tier,
                    "active_project": active_project,
                    "mode": mode,
                    "state": json.loads(state_json) if state_json else {}
                }
            else:
                session = {
                    "chat_id": chat_id,
                    "user_id": user_id,
                    "tier": "free",
                    "active_project": None,
                    "mode": "IDLE",
                    "state": {"usage": {"commands_last_10m": 0, "deploys_today": 0}}
                }
                self._save_session(session)
                
            self.cache[key] = session
            return session

    def _save_session(self, session: Dict[str, Any]):
        key = f"{session['chat_id']}_{session['user_id']}"
        self.cache[key] = session
        
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''
                INSERT OR REPLACE INTO sessions (chat_id, user_id, tier, active_project, mode, state_json, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                session['chat_id'], 
                session['user_id'], 
                session['tier'], 
                session['active_project'], 
                session['mode'],
                json.dumps(session.get('state', {})),
                int(time.time())
            ))

    def set_mode(self, chat_id: str, user_id: str, mode: str):
        session = self.ensure_session(chat_id, user_id)
        session["mode"] = mode
        self._save_session(session)
        self.auditor.log(chat_id, user_id, session.get("active_project", ""), f"set_mode_{mode}", True)

    def set_active_project(self, chat_id: str, user_id: str, project_slug: str):
        session = self.ensure_session(chat_id, user_id)
        session["active_project"] = project_slug
        self._save_session(session)
        self.auditor.log(chat_id, user_id, project_slug, "set_project", True)

    def get_active_project(self, chat_id: str, user_id: str) -> Optional[str]:
        return self.ensure_session(chat_id, user_id).get("active_project")

    def create_approval(self, chat_id: str, user_id: str, project_id: str, action: str, ttl_seconds=600) -> str:
        token = uuid.uuid4().hex[:8]
        expires_at = int(time.time()) + ttl_seconds
        
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT INTO approvals (token, chat_id, user_id, project_id, action, expires_at) VALUES (?, ?, ?, ?, ?, ?)",
                (token, chat_id, user_id, project_id, action, expires_at)
            )
            
        self.auditor.log(chat_id, user_id, project_id, f"create_approval_{action}", True, {"token": token})
        return token

    def validate_approval(self, chat_id: str, user_id: str, project_id: str, token: str, action: str) -> bool:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "SELECT expires_at FROM approvals WHERE token=? AND chat_id=? AND user_id=? AND project_id=? AND action=?",
                (token, chat_id, user_id, project_id, action)
            )
            row = cursor.fetchone()
            
            if row:
                expires_at = row[0]
                conn.execute("DELETE FROM approvals WHERE token=?", (token,)) # Single use
                
                if int(time.time()) <= expires_at:
                    self.auditor.log(chat_id, user_id, project_id, f"use_approval_{action}", True)
                    return True

        self.auditor.log(chat_id, user_id, project_id, f"use_approval_{action}", False)
        return False

    def check_quota(self, chat_id: str, user_id: str, action: str) -> bool:
        session = self.ensure_session(chat_id, user_id)
        ok = self.quota_manager.check_quota(session.get("tier", "free"), action, session.get("state", {}).get("usage", {}))
        
        if not ok:
            self.auditor.log(chat_id, user_id, session.get("active_project", ""), f"quota_denied_{action}", False)
            
        return ok

    def load_or_create_project(self, chat_id: str, user_id: str, project_slug: str) -> str:
        """Handles directory path generation securely."""
        if '..' in project_slug or '/' in project_slug:
            raise ValueError("Invalid project slug. Directory traversal blocked.")
            
        project_path = os.path.join(self.workspace_root, "projects", project_slug)
        os.makedirs(project_path, exist_ok=True)
        self.set_active_project(chat_id, user_id, project_slug)
        return project_path
