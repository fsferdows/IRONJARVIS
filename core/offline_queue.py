"""
JARVIS Offline Queue & Wake Behavior
=====================================
Manages cloud vs local task routing, wake phrase detection,
deferred task queuing when local Mac is offline, and reconnection processing.

Architecture:
  Cloud (always-on) → Telegram Webhook → Immediate response
  Cloud → Task Queue → Local Worker (WebSocket/long-poll)
  Local offline? → Queue as deferred_local → Process on reconnect
"""

import json
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional
from utils.logger import get_logger

logger = get_logger(__name__)

# ─── Task Classification ──────────────────────────────────────────────

CLOUD_EXECUTABLE_TASKS = [
    "exec_inbox_triage", "exec_inbox_summary", "exec_draft_reply",
    "exec_send_email", "exec_email_followup",
    "exec_check_availability", "exec_propose_meeting",
    "exec_create_meeting", "exec_reschedule", "exec_daily_agenda",
    "exec_draft_message", "exec_summarize_chat",
    "exec_create_task", "exec_list_tasks",
    "exec_daily_briefing", "exec_weekly_plan", "exec_status_update",
    "exec_set_preference", "exec_get_preferences",
    "exec_add_vip", "exec_add_trusted_domain",
    "exec_approve", "exec_deny", "exec_pending",
    "telegram_send",
]

LOCAL_REQUIRED_TASKS = [
    "system_open_app", "system_close_app", "system_execute",
    "browser_search", "browser_navigate", "browser_click_result",
    "youtube_play", "vision_analyze",
    "code_generate_deploy", "code_update_deploy",
    "deploy_netlify", "deploy_vercel", "deploy_surge", "deploy_auto",
    "file_create", "file_read", "file_write",
    "music_play", "music_pause", "music_next",
    "media_toggle_playback", "volume_up", "volume_down",
    "screenshot",
]

WAKE_PHRASES = [
    "jarvis, wake up",
    "jarvis wake up",
    "wake up daddy's house",
    "wake up daddy's home",
    "wake up jarvis",
    "hey jarvis",
    "jarvis are you there",
    "jarvis status",
]


class OfflineQueue:
    """
    Manages task queuing when local Mac is offline.
    Routes tasks to cloud-executable or deferred-local queue.
    """

    def __init__(self):
        self.data_dir = Path(__file__).parent.parent / 'data' / 'offline_queue'
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.queue_file = self.data_dir / 'deferred_queue.json'
        self.status_file = self.data_dir / 'local_status.json'
        
        self._queue = self._load_json(self.queue_file, [])
        self._local_status = self._load_json(self.status_file, {
            "online": True,
            "last_heartbeat": datetime.now().isoformat(),
            "last_error": None,
            "busy": False,
        })
        
        logger.info("✓ Offline Queue initialized")

    # ═══════════════════════════════════════════════════════════════════
    #  LOCAL STATUS
    # ═══════════════════════════════════════════════════════════════════

    def heartbeat(self):
        """Record a heartbeat from the local worker."""
        self._local_status["online"] = True
        self._local_status["last_heartbeat"] = datetime.now().isoformat()
        self._save_json(self.status_file, self._local_status)

    def is_local_online(self) -> bool:
        """Check if local worker is online (heartbeat within 90s)."""
        last_hb = self._local_status.get("last_heartbeat", "")
        if not last_hb:
            return False
        try:
            last = datetime.fromisoformat(last_hb)
            return (datetime.now() - last).total_seconds() < 90
        except Exception:
            return False

    def set_local_offline(self):
        """Mark local as offline."""
        self._local_status["online"] = False
        self._save_json(self.status_file, self._local_status)

    def set_local_error(self, error: str):
        """Record a local error."""
        self._local_status["last_error"] = error
        self._save_json(self.status_file, self._local_status)

    def get_status_summary(self) -> str:
        """Get human-readable local status."""
        online = self.is_local_online()
        status = "✅ Online" if online else "⚠️ Offline"
        last_hb = self._local_status.get("last_heartbeat", "never")
        last_err = self._local_status.get("last_error", "none")
        queued = len([q for q in self._queue if q.get('status') == 'pending'])
        
        return (
            f"🖥️ Local Mac: {status}\n"
            f"  Last heartbeat: {last_hb}\n"
            f"  Last error: {last_err}\n"
            f"  Queued tasks: {queued}"
        )

    # ═══════════════════════════════════════════════════════════════════
    #  WAKE PHRASE DETECTION
    # ═══════════════════════════════════════════════════════════════════

    @staticmethod
    def is_wake_phrase(text: str) -> bool:
        """Check if text is a wake phrase."""
        cleaned = text.strip().lower()
        return any(phrase in cleaned for phrase in WAKE_PHRASES)

    def wake_response(self) -> str:
        """Generate wake response based on local status."""
        if self.is_local_online():
            queued = len([q for q in self._queue if q.get('status') == 'pending'])
            msg = "I'm awake. Local is online ✅. Tell me what to do."
            if queued > 0:
                msg += f"\n📋 {queued} queued task(s) ready to process."
            return msg
        else:
            return (
                "I'm awake. Local is offline ⚠️.\n"
                "I can still handle cloud tasks (email/calendar/messages) now, "
                "and I'll queue local tasks (build/deploy/code) until the Mac reconnects."
            )

    # ═══════════════════════════════════════════════════════════════════
    #  TASK ROUTING
    # ═══════════════════════════════════════════════════════════════════

    @staticmethod
    def classify_task(action_type: str) -> str:
        """Classify a task as cloud-executable or local-required."""
        if action_type in CLOUD_EXECUTABLE_TASKS:
            return "cloud"
        if action_type in LOCAL_REQUIRED_TASKS:
            return "local"
        # Default: if it starts with exec_, it's cloud
        if action_type.startswith("exec_"):
            return "cloud"
        return "local"

    def route_task(self, action_type: str, params: Dict, boss_text: str = "",
                   source_message_id: str = "") -> Dict[str, Any]:
        """
        Route a task based on classification and local status.
        Returns routing decision with instructions.
        """
        classification = self.classify_task(action_type)
        local_online = self.is_local_online()
        
        if classification == "cloud" or local_online:
            return {
                "execute_now": True,
                "queued": False,
                "message": None,
            }
        else:
            # Local required but offline → queue
            queue_id = self.enqueue(action_type, params, boss_text, source_message_id)
            return {
                "execute_now": False,
                "queued": True,
                "queue_id": queue_id,
                "message": (
                    f"Queued ✅. Task '{action_type}' requires the local Mac.\n"
                    "I'll run this automatically when the Mac reconnects, then report results here."
                ),
            }

    # ═══════════════════════════════════════════════════════════════════
    #  QUEUE MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════

    def enqueue(self, action_type: str, params: Dict, boss_text: str = "",
                source_message_id: str = "") -> str:
        """Add a task to the deferred queue."""
        import uuid as uuid_mod
        queue_id = uuid_mod.uuid4().hex[:10]
        
        entry = {
            "id": queue_id,
            "action_type": action_type,
            "params": params,
            "boss_request_text": boss_text,
            "parsed_intent": action_type,
            "required_tools": [action_type],
            "risk_level": "normal",
            "status": "pending",
            "created_at": datetime.now().isoformat(),
            "source_message_id": source_message_id,
        }
        
        self._queue.append(entry)
        self._save_json(self.queue_file, self._queue)
        logger.info(f"Queued task {queue_id}: {action_type}")
        return queue_id

    def get_pending_tasks(self) -> List[Dict]:
        """Get all pending deferred tasks."""
        return [q for q in self._queue if q.get('status') == 'pending']

    def mark_completed(self, queue_id: str, result: Dict = None):
        """Mark a queued task as completed."""
        for entry in self._queue:
            if entry['id'] == queue_id:
                entry['status'] = 'completed'
                entry['completed_at'] = datetime.now().isoformat()
                entry['result'] = result or {}
                break
        self._save_json(self.queue_file, self._queue)

    def mark_failed(self, queue_id: str, error: str):
        """Mark a queued task as failed."""
        for entry in self._queue:
            if entry['id'] == queue_id:
                entry['status'] = 'failed'
                entry['failed_at'] = datetime.now().isoformat()
                entry['error'] = error
                break
        self._save_json(self.queue_file, self._queue)

    def process_queue(self, execute_fn) -> List[Dict]:
        """
        Process all pending deferred tasks in order.
        execute_fn(action_type, params) -> result dict
        Returns list of results.
        """
        pending = self.get_pending_tasks()
        if not pending:
            return []
        
        results = []
        for task in pending:
            try:
                result = execute_fn(task['action_type'], task['params'])
                self.mark_completed(task['id'], result)
                results.append({
                    "id": task['id'],
                    "action": task['action_type'],
                    "success": result.get('success', False) if result else False,
                    "message": result.get('message', '') if result else '',
                })
            except Exception as e:
                self.mark_failed(task['id'], str(e))
                results.append({
                    "id": task['id'],
                    "action": task['action_type'],
                    "success": False,
                    "error": str(e),
                })
                # Stop and escalate on error
                logger.error(f"Queue processing stopped at task {task['id']}: {e}")
                break
        
        return results

    def clear_completed(self):
        """Remove completed/failed tasks older than 7 days."""
        cutoff = datetime.now().timestamp() - (7 * 86400)
        self._queue = [
            q for q in self._queue
            if q.get('status') == 'pending' or 
            datetime.fromisoformat(q.get('completed_at', q.get('failed_at', datetime.now().isoformat()))).timestamp() > cutoff
        ]
        self._save_json(self.queue_file, self._queue)

    def get_queue_summary(self) -> str:
        """Human-readable queue summary."""
        pending = [q for q in self._queue if q.get('status') == 'pending']
        completed = [q for q in self._queue if q.get('status') == 'completed']
        failed = [q for q in self._queue if q.get('status') == 'failed']
        
        lines = [f"📋 Task Queue: {len(pending)} pending, {len(completed)} done, {len(failed)} failed"]
        
        if pending:
            lines.append("\nPending:")
            for p in pending[:5]:
                lines.append(f"  • [{p['id']}] {p['action_type']} — {p.get('boss_request_text', '')[:50]}")
        
        return "\n".join(lines)

    # ═══════════════════════════════════════════════════════════════════
    #  HELPERS
    # ═══════════════════════════════════════════════════════════════════

    def _load_json(self, path: Path, default=None):
        try:
            if path.exists():
                return json.loads(path.read_text())
        except Exception:
            pass
        return default if default is not None else {}

    def _save_json(self, path: Path, data):
        try:
            path.write_text(json.dumps(data, indent=2, default=str))
        except Exception as e:
            logger.error(f"Failed to save {path}: {e}")
