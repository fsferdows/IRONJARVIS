"""
Boss Preferences Store for JARVIS Executive AGI Agent
=====================================================
Stores and learns the Boss's communication style, schedule preferences,
VIP contacts, trusted domains, and per-contact tone rules.

Follows the preference_memory_schema from the spec:
- tone, email_style, calendar_prefs, vip_contacts, trusted_domains
- Never stores passwords, 2FA codes, credit cards, private keys
"""

import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional
from utils.logger import get_logger

logger = get_logger(__name__)

DEFAULT_PREFERENCES = {
    "tone": {
        "default": "concise, polite, professional",
        "per_contact": {}
    },
    "email_style": {
        "greeting_default": "Hi {name},",
        "signoff_default": "Best regards,",
        "length_preference": "short"
    },
    "calendar_prefs": {
        "working_hours": "09:30-18:30",
        "timezone": "Asia/Dhaka",
        "no_meeting_blocks": ["13:00-14:00"],
        "default_meeting_duration_minutes": 30,
        "buffer_minutes_before_after": 10
    },
    "vip_contacts": [],
    "trusted_domains": [],
    "auto_send_threads": [],
    "follow_up_defaults": {
        "reminder_after_hours": 72,
        "max_reminders": 2
    },
    "draft_edit_history": [],
    "locations": {
        "home": "Dhaka, Bangladesh",
        "work": "Dhaka, Bangladesh",
        "last_known": "Dhaka, Bangladesh"
    }
}


class BossPreferences:
    """
    Persistent boss preference store with continuous learning.
    
    Learning modes:
    - Observe edits: when boss rewrites a draft, extract style deltas
    - Observe approvals: update risk thresholds carefully  
    - Store only preference rules, not long personal histories
    """

    def __init__(self):
        self.data_dir = Path(__file__).parent.parent / 'data' / 'executive'
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.prefs_file = self.data_dir / 'boss_preferences.json'
        self.prefs = self._load()
        logger.info("✓ Boss Preferences loaded")

    def _load(self) -> Dict[str, Any]:
        try:
            if self.prefs_file.exists():
                data = json.loads(self.prefs_file.read_text())
                # Merge with defaults for any missing keys
                merged = {**DEFAULT_PREFERENCES, **data}
                for section in ['tone', 'email_style', 'calendar_prefs', 'follow_up_defaults']:
                    if section in DEFAULT_PREFERENCES and isinstance(DEFAULT_PREFERENCES[section], dict):
                        merged[section] = {**DEFAULT_PREFERENCES[section], **data.get(section, {})}
                return merged
        except Exception as e:
            logger.error(f"Failed to load preferences: {e}")
        return dict(DEFAULT_PREFERENCES)

    def _save(self):
        try:
            self.prefs_file.write_text(json.dumps(self.prefs, indent=2, default=str))
        except Exception as e:
            logger.error(f"Failed to save preferences: {e}")

    def get(self, key: str, default=None):
        """Get a preference value by dot-notation key (e.g., 'calendar_prefs.working_hours')"""
        keys = key.split('.')
        val = self.prefs
        for k in keys:
            if isinstance(val, dict):
                val = val.get(k)
            else:
                return default
            if val is None:
                return default
        return val

    def set(self, key: str, value: Any):
        """Set a preference value by dot-notation key"""
        keys = key.split('.')
        target = self.prefs
        for k in keys[:-1]:
            if k not in target or not isinstance(target[k], dict):
                target[k] = {}
            target = target[k]
        target[keys[-1]] = value
        self._save()
        logger.info(f"Preference updated: {key} = {value}")

    # ═══════════════════════════════════════════════════════════════════
    #  VIP & Trusted Domain Management
    # ═══════════════════════════════════════════════════════════════════

    def add_vip(self, contact: str):
        """Add a contact to VIP list"""
        vips = self.prefs.get('vip_contacts', [])
        if contact not in vips:
            vips.append(contact)
            self.prefs['vip_contacts'] = vips
            self._save()
            logger.info(f"VIP added: {contact}")

    def remove_vip(self, contact: str):
        vips = self.prefs.get('vip_contacts', [])
        if contact in vips:
            vips.remove(contact)
            self.prefs['vip_contacts'] = vips
            self._save()

    def is_vip(self, contact: str) -> bool:
        return contact.lower() in [v.lower() for v in self.prefs.get('vip_contacts', [])]

    def add_trusted_domain(self, domain: str):
        """Add a domain to trusted list (auto-send allowed)"""
        domains = self.prefs.get('trusted_domains', [])
        if domain not in domains:
            domains.append(domain)
            self.prefs['trusted_domains'] = domains
            self._save()
            logger.info(f"Trusted domain added: {domain}")

    # ═══════════════════════════════════════════════════════════════════
    #  Tone & Style Learning
    # ═══════════════════════════════════════════════════════════════════

    def set_contact_tone(self, contact: str, tone: str):
        """Set tone preference for a specific contact"""
        self.prefs['tone']['per_contact'][contact.lower()] = tone
        self._save()
        logger.info(f"Tone for {contact}: {tone}")

    def get_contact_tone(self, contact: str) -> str:
        """Get the tone for a specific contact, or default"""
        return self.prefs['tone']['per_contact'].get(
            contact.lower(),
            self.prefs['tone']['default']
        )

    def learn_from_draft_edit(self, original: str, edited: str, contact: str = ""):
        """Learn style preferences from boss's edits to drafts"""
        # Store a compact delta for analysis
        history = self.prefs.get('draft_edit_history', [])
        history.append({
            "timestamp": datetime.now().isoformat(),
            "contact": contact,
            "original_length": len(original),
            "edited_length": len(edited),
            "made_shorter": len(edited) < len(original),
            "made_longer": len(edited) > len(original),
        })
        # Keep last 50 edit observations
        self.prefs['draft_edit_history'] = history[-50:]
        
        # Infer preferences
        if len(history) >= 5:
            shorter_count = sum(1 for h in history[-10:] if h.get('made_shorter'))
            if shorter_count >= 7:
                self.prefs['email_style']['length_preference'] = 'very_short'
                logger.info("[LEARN] Boss prefers very short emails (observed 70%+ shortening)")
            elif shorter_count >= 5:
                self.prefs['email_style']['length_preference'] = 'short'
        
        self._save()

    def learn_signoff(self, signoff: str):
        """Learn a common sign-off from observed emails"""
        signoffs = self.prefs.get('common_signoffs', [])
        if signoff not in signoffs:
            signoffs.append(signoff)
            self.prefs['common_signoffs'] = signoffs[-10:]  # Keep last 10
            self._save()

    # ═══════════════════════════════════════════════════════════════════
    #  Calendar Preferences
    # ═══════════════════════════════════════════════════════════════════

    def get_working_hours(self) -> str:
        return self.prefs.get('calendar_prefs', {}).get('working_hours', '09:30-18:30')

    def get_timezone(self) -> str:
        return self.prefs.get('calendar_prefs', {}).get('timezone', 'Asia/Dhaka')

    def get_default_meeting_duration(self) -> int:
        return self.prefs.get('calendar_prefs', {}).get('default_meeting_duration_minutes', 30)

    def get_no_meeting_blocks(self) -> List[str]:
        return self.prefs.get('calendar_prefs', {}).get('no_meeting_blocks', [])

    def set_working_hours(self, hours: str):
        self.prefs['calendar_prefs']['working_hours'] = hours
        self._save()

    # ═══════════════════════════════════════════════════════════════════
    #  Summary for Telegram / Prompt
    # ═══════════════════════════════════════════════════════════════════

    def get_summary(self) -> str:
        """Human-readable summary for Telegram"""
        cal = self.prefs.get('calendar_prefs', {})
        tone = self.prefs.get('tone', {})
        email = self.prefs.get('email_style', {})
        vips = self.prefs.get('vip_contacts', [])
        
        lines = [
            "📋 Boss Preferences:",
            f"  Timezone: {cal.get('timezone', 'Asia/Dhaka')}",
            f"  Working Hours: {cal.get('working_hours', '09:30-18:30')}",
            f"  No-Meeting Blocks: {', '.join(cal.get('no_meeting_blocks', []))}",
            f"  Default Meeting: {cal.get('default_meeting_duration_minutes', 30)} min",
            f"  Tone: {tone.get('default', 'concise, polite')}",
            f"  Email Length: {email.get('length_preference', 'short')}",
            f"  Sign-off: {email.get('signoff_default', 'Best regards,')}",
            f"  VIPs: {', '.join(vips[:5]) if vips else 'none set'}",
        ]
        return "\n".join(lines)

    def get_for_prompt(self) -> str:
        """Compact version for LLM prompt injection"""
        cal = self.prefs.get('calendar_prefs', {})
        tone = self.prefs.get('tone', {})
        email = self.prefs.get('email_style', {})
        
        return (
            f"Boss prefs: tone={tone.get('default')}, "
            f"email_length={email.get('length_preference')}, "
            f"signoff='{email.get('signoff_default')}', "
            f"working_hours={cal.get('working_hours')}, "
            f"tz={cal.get('timezone')}, "
            f"meeting_default={cal.get('default_meeting_duration_minutes')}min"
        )
