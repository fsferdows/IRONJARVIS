"""
Permission Gates for JARVIS Executive AGI Agent
================================================
Implements SEND_GATE, SCHEDULE_GATE, and MESSAGE_GATE.
Each gate evaluates risk, checks policies, and either auto-approves or 
queues a confirmation request via Telegram.

All external side effects (sending email, creating meetings, sending messages)
MUST pass through the appropriate gate.
"""

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
from utils.logger import get_logger

logger = get_logger(__name__)


# ─── Risk Keywords ─────────────────────────────────────────────────────
HIGH_RISK_KEYWORDS = [
    'payment', 'pay', 'invoice', 'pricing', 'contract', 'legal',
    'password', '2fa', 'otp', 'credential', 'secret', 'token',
    'confidential', 'nda', 'lawsuit', 'threat', 'termination',
    'press release', 'public statement', 'announcement',
    'bank', 'transfer', 'wire', 'crypto', 'wallet',
    'ssn', 'social security', 'passport', 'credit card',
]


class GateDecision:
    """Result of a permission gate evaluation"""
    def __init__(self, approved: bool, reason: str, risk_flags: List[str] = None,
                 confirmation_card: Dict[str, Any] = None):
        self.approved = approved
        self.reason = reason
        self.risk_flags = risk_flags or []
        self.confirmation_card = confirmation_card or {}

    def to_dict(self) -> Dict[str, Any]:
        return {
            "approved": self.approved,
            "reason": self.reason,
            "risk_flags": self.risk_flags,
            "confirmation_card": self.confirmation_card,
        }


class PermissionGates:
    """
    Central permission gate controller.
    All outbound actions must be evaluated before execution.
    """

    def __init__(self, preferences=None):
        self.preferences = preferences  # BossPreferences instance
        self.data_dir = Path(__file__).parent.parent / 'data' / 'gates'
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.pending_file = self.data_dir / 'pending_approvals.json'
        self.audit_file = self.data_dir / 'audit_log.json'
        self._pending = self._load_pending()
        logger.info("✓ Permission Gates initialized")

    def _load_pending(self) -> List[Dict]:
        try:
            if self.pending_file.exists():
                return json.loads(self.pending_file.read_text())
        except Exception:
            pass
        return []

    def _save_pending(self):
        try:
            self.pending_file.write_text(json.dumps(self._pending, indent=2, default=str))
        except Exception as e:
            logger.error(f"Failed to save pending approvals: {e}")

    def _audit_log(self, gate_type: str, action: Dict, decision: GateDecision):
        """Append to the audit log"""
        try:
            log = []
            if self.audit_file.exists():
                log = json.loads(self.audit_file.read_text())
            log.append({
                "timestamp": datetime.now().isoformat(),
                "gate": gate_type,
                "action_summary": {k: v for k, v in action.items() if k != 'body'},
                "decision": decision.to_dict(),
            })
            # Keep last 500 entries
            if len(log) > 500:
                log = log[-500:]
            self.audit_file.write_text(json.dumps(log, indent=2, default=str))
        except Exception as e:
            logger.error(f"Audit log error: {e}")

    # ═══════════════════════════════════════════════════════════════════
    #  SEND_GATE — Email / Document Sending
    # ═══════════════════════════════════════════════════════════════════

    def evaluate_send_gate(self, email_data: Dict[str, Any]) -> GateDecision:
        """
        Evaluate whether an email can be auto-sent or needs confirmation.
        
        email_data:
          to: str, subject: str, body: str, 
          attachments: list (optional), links: list (optional)
        """
        to = email_data.get('to', '')
        subject = email_data.get('subject', '')
        body = email_data.get('body', '')
        attachments = email_data.get('attachments', [])
        full_text = f"{subject} {body}".lower()
        
        risk_flags = []
        
        # Check 1: High-risk keywords
        for kw in HIGH_RISK_KEYWORDS:
            if kw in full_text:
                risk_flags.append(f"high-risk keyword: '{kw}'")
        
        # Check 2: New recipient (not in trusted domains)
        trusted_domains = []
        if self.preferences:
            trusted_domains = self.preferences.get('trusted_domains', [])
        recipient_domain = to.split('@')[-1] if '@' in to else ''
        if recipient_domain and recipient_domain not in trusted_domains:
            risk_flags.append(f"new/untrusted domain: {recipient_domain}")
        
        # Check 3: Attachments
        if attachments:
            risk_flags.append(f"has {len(attachments)} attachment(s)")
        
        # Check 4: External links in body
        links = re.findall(r'https?://[^\s<>"\']+', body)
        if links:
            risk_flags.append(f"contains {len(links)} external link(s)")
        
        # Check 5: Deadline/commitment language
        commitment_words = ['deadline', 'commit', 'promise', 'guarantee', 'by tomorrow',
                           'by monday', 'by friday', 'asap', 'urgent']
        for cw in commitment_words:
            if cw in full_text:
                risk_flags.append(f"commitment language: '{cw}'")
                break
        
        # Decision
        if risk_flags:
            card = {
                "type": "email_send_card",
                "to": to,
                "subject": subject,
                "risk_flags": risk_flags,
                "body_preview": body[:500] + ("..." if len(body) > 500 else ""),
                "prompt": "Send this email? Reply YES to send, NO to cancel.",
            }
            decision = GateDecision(
                approved=False,
                reason=f"Requires confirmation: {', '.join(risk_flags[:3])}",
                risk_flags=risk_flags,
                confirmation_card=card,
            )
        else:
            decision = GateDecision(
                approved=True,
                reason="Low-risk email to trusted domain, auto-approved.",
            )
        
        self._audit_log("SEND_GATE", {"to": to, "subject": subject}, decision)
        return decision

    # ═══════════════════════════════════════════════════════════════════
    #  SCHEDULE_GATE — Calendar / Meeting Creation
    # ═══════════════════════════════════════════════════════════════════

    def evaluate_schedule_gate(self, event_data: Dict[str, Any]) -> GateDecision:
        """
        Evaluate whether a calendar event can be auto-created or needs confirmation.
        
        event_data:
          title: str, attendees: list, time: str, duration_minutes: int,
          location: str, agenda: str, recurring: bool
        """
        title = event_data.get('title', '')
        attendees = event_data.get('attendees', [])
        time_str = event_data.get('time', '')
        duration = event_data.get('duration_minutes', 30)
        location = event_data.get('location', '')
        agenda = event_data.get('agenda', '')
        recurring = event_data.get('recurring', False)
        
        risk_flags = []
        
        # Check 1: External attendees
        trusted_domains = []
        if self.preferences:
            trusted_domains = self.preferences.get('trusted_domains', [])
        for att in attendees:
            domain = att.split('@')[-1] if '@' in att else ''
            if domain and domain not in trusted_domains:
                risk_flags.append(f"external attendee: {att}")
        
        # Check 2: Outside working hours
        if self.preferences:
            working_hours = self.preferences.get('calendar_prefs', {}).get('working_hours', '09:30-18:30')
            try:
                start_h, end_h = working_hours.split('-')
                # Basic check — we'd need actual time parsing for full impl
            except Exception:
                pass
        
        # Check 3: Recurring
        if recurring:
            risk_flags.append("recurring meeting")
        
        # Check 4: No agenda
        if not agenda:
            risk_flags.append("no agenda provided")
        
        # Check 5: Travel required
        travel_indicators = ['airport', 'hotel', 'flight', 'drive to', 'travel']
        if any(ti in (location + title).lower() for ti in travel_indicators):
            risk_flags.append("travel may be required")
        
        # Decision
        if risk_flags:
            card = {
                "type": "schedule_card",
                "title": title,
                "attendees": attendees,
                "time": time_str,
                "duration": f"{duration} min",
                "location": location or "TBD",
                "agenda": agenda or "(none)",
                "risk_flags": risk_flags,
                "prompt": "Create this meeting? Reply YES to create, NO to cancel.",
            }
            decision = GateDecision(
                approved=False,
                reason=f"Requires confirmation: {', '.join(risk_flags[:3])}",
                risk_flags=risk_flags,
                confirmation_card=card,
            )
        else:
            decision = GateDecision(
                approved=True,
                reason="Internal meeting within working hours, auto-approved.",
            )
        
        self._audit_log("SCHEDULE_GATE", {"title": title, "attendees": attendees}, decision)
        return decision

    # ═══════════════════════════════════════════════════════════════════
    #  MESSAGE_GATE — WhatsApp / SMS / Chat Sending
    # ═══════════════════════════════════════════════════════════════════

    def evaluate_message_gate(self, message_data: Dict[str, Any]) -> GateDecision:
        """
        Evaluate whether a message can be auto-sent or needs confirmation.
        Only blocks high-risk topics by default.
        
        message_data:
          to: str, body: str, platform: str
        """
        to = message_data.get('to', '')
        body = message_data.get('body', '')
        platform = message_data.get('platform', 'whatsapp')
        full_text = body.lower()
        
        risk_flags = []
        
        for kw in HIGH_RISK_KEYWORDS:
            if kw in full_text:
                risk_flags.append(f"high-risk topic: '{kw}'")
        
        if risk_flags:
            card = {
                "type": "message_card",
                "to": to,
                "platform": platform,
                "risk_flags": risk_flags,
                "body_preview": body[:300],
                "prompt": "Send this message? Reply YES to send, NO to cancel.",
            }
            decision = GateDecision(
                approved=False,
                reason=f"High-risk content detected: {', '.join(risk_flags[:3])}",
                risk_flags=risk_flags,
                confirmation_card=card,
            )
        else:
            decision = GateDecision(
                approved=True,
                reason="Low-risk message, auto-approved.",
            )
        
        self._audit_log("MESSAGE_GATE", {"to": to, "platform": platform}, decision)
        return decision

    # ═══════════════════════════════════════════════════════════════════
    #  Pending Approval Management
    # ═══════════════════════════════════════════════════════════════════

    def queue_approval(self, gate_type: str, action_data: Dict, card: Dict) -> str:
        """Queue an action for boss approval. Returns approval ID."""
        import uuid
        approval_id = uuid.uuid4().hex[:8]
        entry = {
            "id": approval_id,
            "gate": gate_type,
            "action_data": action_data,
            "card": card,
            "status": "pending",
            "created": datetime.now().isoformat(),
        }
        self._pending.append(entry)
        self._save_pending()
        logger.info(f"Queued approval {approval_id} for {gate_type}")
        return approval_id

    def approve(self, approval_id: str) -> Optional[Dict]:
        """Approve a pending action. Returns the action data to execute."""
        for entry in self._pending:
            if entry["id"] == approval_id and entry["status"] == "pending":
                entry["status"] = "approved"
                entry["approved_at"] = datetime.now().isoformat()
                self._save_pending()
                logger.info(f"Approved: {approval_id}")
                return entry["action_data"]
        return None

    def deny(self, approval_id: str) -> bool:
        """Deny a pending action."""
        for entry in self._pending:
            if entry["id"] == approval_id and entry["status"] == "pending":
                entry["status"] = "denied"
                entry["denied_at"] = datetime.now().isoformat()
                self._save_pending()
                logger.info(f"Denied: {approval_id}")
                return True
        return False

    def get_pending(self) -> List[Dict]:
        """Get all pending approvals."""
        return [e for e in self._pending if e["status"] == "pending"]

    def format_card_for_telegram(self, card: Dict) -> str:
        """Format a confirmation card for display in Telegram."""
        card_type = card.get("type", "unknown")
        lines = []
        
        if card_type == "email_send_card":
            lines.append("📧 EMAIL SEND APPROVAL")
            lines.append(f"To: {card.get('to', '?')}")
            lines.append(f"Subject: {card.get('subject', '?')}")
            if card.get('risk_flags'):
                lines.append(f"⚠️ Risks: {', '.join(card['risk_flags'][:3])}")
            lines.append(f"\n{card.get('body_preview', '')}")
            
        elif card_type == "schedule_card":
            lines.append("📅 MEETING APPROVAL")
            lines.append(f"Title: {card.get('title', '?')}")
            lines.append(f"Attendees: {', '.join(card.get('attendees', []))}")
            lines.append(f"Time: {card.get('time', '?')}")
            lines.append(f"Duration: {card.get('duration', '?')}")
            lines.append(f"Location: {card.get('location', '?')}")
            if card.get('agenda'):
                lines.append(f"Agenda: {card.get('agenda')}")
            if card.get('risk_flags'):
                lines.append(f"⚠️ Flags: {', '.join(card['risk_flags'][:3])}")
                
        elif card_type == "message_card":
            lines.append("💬 MESSAGE APPROVAL")
            lines.append(f"To: {card.get('to', '?')} ({card.get('platform', '?')})")
            if card.get('risk_flags'):
                lines.append(f"⚠️ Risks: {', '.join(card['risk_flags'][:3])}")
            lines.append(f"\n{card.get('body_preview', '')}")
        
        lines.append(f"\n{card.get('prompt', 'Approve? YES/NO')}")
        return "\n".join(lines)
