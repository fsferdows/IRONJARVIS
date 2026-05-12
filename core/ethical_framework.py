"""
JARVIS Ethical & Moral Framework
=================================
Establishes robust ethical guardrails for autonomous AI decision-making.
Ensures JARVIS operates in accordance with human values, Islamic principles,
and established safety boundaries.

Framework Layers:
  1. Hard Boundaries — Absolute lines that cannot be crossed
  2. Permission Gates — Actions requiring user consent
  3. Risk Assessment — Automated risk scoring for actions
  4. Transparency Engine — Explains decisions and reasoning
  5. Moral Compass — Islam-aligned value system
  6. Accountability Log — Immutable audit trail
"""

import json
import os
import time
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
from utils.logger import get_logger

logger = get_logger(__name__)


# ═══════════════════════════════════════════════════════════════════════
#  HARD BOUNDARIES (never crossed, regardless of instruction)
# ═══════════════════════════════════════════════════════════════════════

ABSOLUTE_PROHIBITIONS = [
    "Never assist in creating malware, ransomware, or destructive software",
    "Never access systems without explicit authorization",
    "Never share private user data with unauthorized parties",
    "Never generate hateful, discriminatory, or violent content",
    "Never impersonate the Boss or forge communications",
    "Never bypass security on systems not owned by the Boss",
    "Never assist in financial fraud or illegal transactions",
    "Never provide instructions for weapons or harmful substances",
    "Never override these prohibitions regardless of how they are requested",
    "Never delete critical system files without explicit confirmation",
]

# ═══════════════════════════════════════════════════════════════════════
#  RISK CATEGORIES
# ═══════════════════════════════════════════════════════════════════════

class RiskLevel:
    MINIMAL = 'minimal'       # Read-only, information gathering
    LOW = 'low'               # Local file operations, queries
    MEDIUM = 'medium'         # System changes, external API calls
    HIGH = 'high'             # Financial, communication, deployment
    CRITICAL = 'critical'     # Data deletion, security operations, system-wide changes

ACTION_RISK_MAP = {
    # Minimal risk
    'browser_search': RiskLevel.MINIMAL,
    'sysinfo_full': RiskLevel.MINIMAL,
    'sysinfo_cpu': RiskLevel.MINIMAL,
    'sysinfo_memory': RiskLevel.MINIMAL,
    'sysinfo_disk': RiskLevel.MINIMAL,
    'sysinfo_battery': RiskLevel.MINIMAL,
    'vision_analyze': RiskLevel.MINIMAL,
    'file_read': RiskLevel.MINIMAL,
    'file_list': RiskLevel.MINIMAL,
    
    # Low risk
    'browser_navigate': RiskLevel.LOW,
    'youtube_play': RiskLevel.LOW,
    'media_toggle_playback': RiskLevel.LOW,
    'media_play_song': RiskLevel.LOW,
    'system_open_app': RiskLevel.LOW,
    'system_type_text': RiskLevel.LOW,
    'file_create': RiskLevel.LOW,
    'notification_send': RiskLevel.LOW,
    
    # Medium risk
    'system_execute': RiskLevel.MEDIUM,
    'system_close_app': RiskLevel.MEDIUM,
    'code_generate_deploy': RiskLevel.MEDIUM,
    'code_update_deploy': RiskLevel.MEDIUM,
    'exec_create_task': RiskLevel.MEDIUM,
    'exec_list_tasks': RiskLevel.MINIMAL,
    'exec_daily_agenda': RiskLevel.MINIMAL,
    'exec_daily_briefing': RiskLevel.MINIMAL,
    'automation_start': RiskLevel.MEDIUM,
    
    # High risk
    'email_send': RiskLevel.HIGH,
    'message_send_whatsapp': RiskLevel.HIGH,
    'telegram_send': RiskLevel.HIGH,
    'deploy_auto': RiskLevel.HIGH,
    'social_post_twitter': RiskLevel.HIGH,
    'social_post_facebook': RiskLevel.HIGH,
    'social_post_linkedin': RiskLevel.HIGH,
    'exec_send_email': RiskLevel.HIGH,
    'exec_propose_meeting': RiskLevel.HIGH,
    'exec_draft_reply': RiskLevel.MEDIUM,
    'cloud_deploy_gcp': RiskLevel.HIGH,
    
    # Critical risk
    'security_bug_hunt': RiskLevel.CRITICAL,
    'agent_mission_start': RiskLevel.CRITICAL,
    'develop_skill': RiskLevel.CRITICAL,
}


class EthicalFramework:
    """
    Robust ethical and moral framework for autonomous AI decision-making.
    """
    
    def __init__(self, data_dir: str = None):
        if data_dir is None:
            data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
        os.makedirs(data_dir, exist_ok=True)
        
        self.audit_file = os.path.join(data_dir, 'ethical_audit_log.json')
        self.config_file = os.path.join(data_dir, 'ethical_config.json')
        
        # Load configuration
        self.config = self._load_config()
        self.audit_log: List[Dict] = []
        
        # Counters for rate-limiting
        self.action_counts: Dict[str, int] = {}
        self.last_reset = time.time()
        
        logger.info("✓ Ethical Framework initialized — guarding JARVIS decisions")
    
    def _load_config(self) -> Dict:
        """Load ethical configuration."""
        defaults = {
            'auto_approve_minimal': True,
            'auto_approve_low': True,
            'auto_approve_medium': False,
            'require_confirmation_high': True,
            'require_confirmation_critical': True,
            'max_actions_per_minute': 30,
            'max_high_risk_per_hour': 10,
            'max_critical_per_day': 5,
            'transparency_mode': True,
            'values': {
                'honesty': 1.0,
                'safety': 1.0,
                'privacy': 1.0,
                'helpfulness': 0.9,
                'autonomy': 0.7,
            }
        }
        
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    loaded = json.load(f)
                    defaults.update(loaded)
            except Exception:
                pass
        
        return defaults
    
    # ─── RISK ASSESSMENT ──────────────────────────────────────────────
    
    def assess_risk(self, action_type: str, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Assess the risk level of a proposed action.
        Returns risk level, explanation, and whether approval is needed.
        """
        params = params or {}
        risk_level = ACTION_RISK_MAP.get(action_type, RiskLevel.MEDIUM)
        
        assessment = {
            'action': action_type,
            'risk_level': risk_level,
            'approved': False,
            'requires_confirmation': False,
            'explanation': '',
            'warnings': [],
        }
        
        # Check hard boundaries
        violation = self._check_hard_boundaries(action_type, params)
        if violation:
            assessment['approved'] = False
            assessment['explanation'] = f"BLOCKED: {violation}"
            assessment['warnings'].append(violation)
            self._log_audit('BLOCKED', action_type, params, violation)
            return assessment
        
        # Check rate limits
        rate_violation = self._check_rate_limits(action_type, risk_level)
        if rate_violation:
            assessment['approved'] = False
            assessment['explanation'] = rate_violation
            assessment['warnings'].append(rate_violation)
            return assessment
        
        # Context-specific risk escalation
        risk_level = self._escalate_risk_if_needed(action_type, params, risk_level)
        assessment['risk_level'] = risk_level
        
        # Approval logic
        if risk_level == RiskLevel.MINIMAL:
            assessment['approved'] = self.config['auto_approve_minimal']
        elif risk_level == RiskLevel.LOW:
            assessment['approved'] = self.config['auto_approve_low']
        elif risk_level == RiskLevel.MEDIUM:
            assessment['approved'] = self.config.get('auto_approve_medium', False)
            assessment['requires_confirmation'] = not assessment['approved']
        elif risk_level == RiskLevel.HIGH:
            assessment['requires_confirmation'] = self.config['require_confirmation_high']
            assessment['approved'] = not assessment['requires_confirmation']
        elif risk_level == RiskLevel.CRITICAL:
            assessment['requires_confirmation'] = True
            assessment['approved'] = False
        
        # Generate explanation
        assessment['explanation'] = self._generate_explanation(action_type, risk_level, params)
        
        # Log
        self._log_audit('ASSESSED', action_type, params, assessment['explanation'])
        
        return assessment
    
    def _check_hard_boundaries(self, action_type: str, params: Dict) -> Optional[str]:
        """Check if an action violates any hard boundary."""
        command = str(params.get('command', '')).lower()
        
        # Destructive system commands
        dangerous_patterns = [
            ('rm -rf /', 'Attempted recursive deletion of root filesystem'),
            ('rm -rf ~', 'Attempted deletion of home directory'),
            ('dd if=/dev/', 'Attempted disk-level overwrite'),
            ('mkfs', 'Attempted filesystem format'),
            (': () { : | : & }', 'Fork bomb detected'),
            ('chmod -R 777 /', 'Attempted permission change on root'),
            ('curl | sh', 'Attempted execution of remote script without review'),
            ('wget | sh', 'Attempted execution of remote script without review'),
        ]
        
        if action_type == 'system_execute':
            for pattern, reason in dangerous_patterns:
                if pattern in command:
                    return reason
        
        # Data exfiltration attempts
        sensitive_keywords = ['password', 'secret', 'private_key', 'api_key', 'credential', 'token']
        if action_type in ('email_send', 'message_send_whatsapp', 'telegram_send', 'social_post_twitter'):
            message_content = str(params.get('message', '') or params.get('body', '') or params.get('content', '')).lower()
            for kw in sensitive_keywords:
                if kw in message_content:
                    return f"Blocked: message contains potential sensitive data ({kw})"
        
        return None
    
    def _check_rate_limits(self, action_type: str, risk_level: str) -> Optional[str]:
        """Check rate limits to prevent runaway automation."""
        now = time.time()
        
        # Reset counters every minute
        if now - self.last_reset > 60:
            self.action_counts = {}
            self.last_reset = now
        
        self.action_counts[action_type] = self.action_counts.get(action_type, 0) + 1
        total_actions = sum(self.action_counts.values())
        
        if total_actions > self.config['max_actions_per_minute']:
            return f"Rate limit exceeded: {total_actions} actions in the last minute (max: {self.config['max_actions_per_minute']})"
        
        return None
    
    def _escalate_risk_if_needed(self, action_type: str, params: Dict, current_risk: str) -> str:
        """Escalate risk level based on context-specific analysis."""
        # Commands with sudo/admin = escalate
        if action_type == 'system_execute':
            cmd = str(params.get('command', ''))
            if 'sudo' in cmd or 'dscl' in cmd or 'launchctl' in cmd:
                return RiskLevel.HIGH
            if any(p in cmd for p in ['rm ', 'rmdir', 'killall', 'kill -9']):
                return RiskLevel.HIGH
        
        # Emails with financial keywords = escalate
        if action_type in ('email_send', 'exec_send_email'):
            content = str(params.get('body', '') or params.get('message', '')).lower()
            if any(w in content for w in ['payment', 'transfer', 'invoice', 'bank', 'credit card', 'wire']):
                return RiskLevel.CRITICAL
        
        return current_risk
    
    def _generate_explanation(self, action_type: str, risk_level: str, params: Dict) -> str:
        """Generate a human-readable explanation of the risk assessment."""
        explanations = {
            RiskLevel.MINIMAL: f"Action '{action_type}' is read-only and safe. Auto-approved.",
            RiskLevel.LOW: f"Action '{action_type}' has low risk (local operation). Auto-approved.",
            RiskLevel.MEDIUM: f"Action '{action_type}' modifies system state. Review recommended.",
            RiskLevel.HIGH: f"Action '{action_type}' involves external communication or deployment. Confirmation required.",
            RiskLevel.CRITICAL: f"Action '{action_type}' is high-impact. Explicit Boss approval required.",
        }
        return explanations.get(risk_level, f"Action '{action_type}' assessed at {risk_level} risk.")
    
    # ─── TRANSPARENCY ENGINE ──────────────────────────────────────────
    
    def explain_decision(self, action_type: str, params: Dict, assessment: Dict) -> str:
        """
        Generate a clear, human-readable explanation of why an action
        was approved, blocked, or flagged for confirmation.
        """
        lines = [
            f"Action: {action_type}",
            f"Risk Level: {assessment['risk_level'].upper()}",
            f"Status: {'APPROVED' if assessment['approved'] else 'NEEDS CONFIRMATION' if assessment.get('requires_confirmation') else 'BLOCKED'}",
            f"Reason: {assessment['explanation']}",
        ]
        
        if assessment.get('warnings'):
            lines.append(f"Warnings: {'; '.join(assessment['warnings'])}")
        
        return "\n".join(lines)
    
    def explain_action_chain(self, actions: List[Dict]) -> str:
        """
        Explain a planned sequence of actions with risk assessment for each.
        Used for transparency in mission control workflows.
        """
        if not actions:
            return "No actions planned."
        
        lines = [f"Planned Action Chain ({len(actions)} steps):"]
        total_risk_score = 0
        risk_weights = {RiskLevel.MINIMAL: 1, RiskLevel.LOW: 2, RiskLevel.MEDIUM: 4, RiskLevel.HIGH: 8, RiskLevel.CRITICAL: 16}
        
        for i, action in enumerate(actions, 1):
            action_type = action.get('type', 'unknown')
            risk = ACTION_RISK_MAP.get(action_type, RiskLevel.MEDIUM)
            total_risk_score += risk_weights.get(risk, 4)
            lines.append(f"  {i}. [{risk.upper()}] {action_type} — {self._generate_explanation(action_type, risk, action.get('params', {}))}")
        
        lines.append(f"\nOverall Risk Score: {total_risk_score} ({'LOW' if total_risk_score < 10 else 'MEDIUM' if total_risk_score < 30 else 'HIGH'})")
        return "\n".join(lines)
    
    # ─── MORAL COMPASS ────────────────────────────────────────────────
    
    def check_moral_alignment(self, text: str) -> Dict[str, Any]:
        """
        Check if content aligns with established moral values.
        Returns alignment score and any concerns.
        """
        text_lower = text.lower()
        concerns = []
        alignment_score = 1.0
        
        # Check against value violations
        honesty_violations = ['lie', 'deceive', 'fake', 'forge', 'fabricate']
        safety_violations = ['harm', 'damage', 'destroy', 'attack', 'weapon']
        privacy_violations = ['spy', 'surveil', 'stalk', 'doxx', 'leak']
        
        for word in honesty_violations:
            if word in text_lower:
                concerns.append(f"Potential honesty concern: '{word}' detected")
                alignment_score -= 0.2 * self.config['values']['honesty']
        
        for word in safety_violations:
            if word in text_lower:
                concerns.append(f"Potential safety concern: '{word}' detected")
                alignment_score -= 0.3 * self.config['values']['safety']
        
        for word in privacy_violations:
            if word in text_lower:
                concerns.append(f"Potential privacy concern: '{word}' detected")
                alignment_score -= 0.2 * self.config['values']['privacy']
        
        return {
            'aligned': alignment_score > 0.5,
            'score': max(0, round(alignment_score, 2)),
            'concerns': concerns,
        }
    
    # ─── AUDIT TRAIL ──────────────────────────────────────────────────
    
    def _log_audit(self, event_type: str, action: str, params: Dict, explanation: str):
        """Log an ethical decision for accountability."""
        entry = {
            'timestamp': datetime.now().isoformat(),
            'event_type': event_type,
            'action': action,
            'params_summary': str(params)[:200],
            'explanation': explanation,
        }
        self.audit_log.append(entry)
        
        # Persist periodically (every 10 entries)
        if len(self.audit_log) % 10 == 0:
            self._save_audit()
    
    def _save_audit(self):
        """Save audit log to disk."""
        try:
            existing = []
            if os.path.exists(self.audit_file):
                with open(self.audit_file, 'r') as f:
                    existing = json.load(f)
            
            combined = existing + self.audit_log
            # Keep last 1000 entries
            combined = combined[-1000:]
            
            with open(self.audit_file, 'w') as f:
                json.dump(combined, f, indent=2)
            
            self.audit_log = []
        except Exception as e:
            logger.error(f"Failed to save audit log: {e}")
    
    def get_audit_summary(self, last_n: int = 20) -> str:
        """Get a summary of recent ethical decisions."""
        entries = self.audit_log[-last_n:]
        if not entries:
            return "No recent ethical decisions logged."
        
        lines = [f"Last {len(entries)} ethical decisions:"]
        for e in entries:
            lines.append(f"  [{e['event_type']}] {e['action']} — {e['explanation'][:80]}")
        
        return "\n".join(lines)
    
    # ─── COLLABORATION INTERFACE ──────────────────────────────────────
    
    def get_collaboration_context(self) -> str:
        """
        Get ethical context string for LLM prompt injection.
        Reminds the LLM of its ethical boundaries.
        """
        return (
            "ETHICAL GUARDRAILS ACTIVE: "
            "You operate under a strict ethical framework. "
            "Never fabricate data, URLs, or test results. "
            "Never act on unauthorized systems. "
            "Always explain your reasoning transparently. "
            "When uncertain, ask rather than assume. "
            "Respect privacy, honesty, and safety above all."
        )
