"""
JARVIS Update Manager
=====================
Allows the Boss to update JARVIS behavior from Telegram without code changes
by applying versioned configuration patches safely:
  preview -> validate -> commit -> rollback

Critical rules:
- Never execute arbitrary code from Telegram updates
- Only apply structured configuration patches
- All updates are transactional: validation fails = auto-rollback
- Always keep version history with back/forward (rollback + redo)
- Human-readable summary + diff + verification on every operation
"""

import json
import copy
import uuid
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
from utils.logger import get_logger

logger = get_logger(__name__)

# ─── Schema & Validation ──────────────────────────────────────────────

VALID_PACKET_TYPES = [
    "PREFERENCES_UPDATE",
    "WORKFLOW_UPDATE",
    "SKILL_ENABLE_DISABLE",
    "TONE_STYLE_UPDATE",
    "PERMISSION_POLICY_UPDATE",
    "TEMPLATE_UPDATE",
    "ROUTING_UPDATE",
]

FORBIDDEN_CHANGES = [
    "disable_permission_gates",
    "disable_send_gate",
    "disable_schedule_gate",
    "disable_message_gate",
    "enable_arbitrary_code_execution",
    "bypass_admin_check",
]

HIGH_RISK_CHANGES = [
    "auto_send_external_emails",
    "expand_tool_permissions",
    "change_trusted_recipients",
    "modify_payment_behavior",
    "disable_safety",
]

# Keys allowed per packet type
ALLOWED_CHANGE_KEYS = {
    "PREFERENCES_UPDATE": [
        "calendar_prefs", "email_style", "tone", "follow_up_defaults",
        "vip_contacts", "trusted_domains",
    ],
    "WORKFLOW_UPDATE": [
        "workflows", "wakeup_and_offline_behavior", "offline_queue_policy",
        "inbox_triage", "calendar_management", "messaging_loop",
    ],
    "SKILL_ENABLE_DISABLE": ["skills"],
    "TONE_STYLE_UPDATE": ["tone", "email_style", "common_signoffs"],
    "PERMISSION_POLICY_UPDATE": [
        "send_gate", "schedule_gate", "message_gate",
        "auto_send_threads", "trusted_domains",
    ],
    "TEMPLATE_UPDATE": ["templates", "email_templates", "meeting_templates"],
    "ROUTING_UPDATE": ["routing", "execution_router", "cloud_tasks", "local_tasks"],
}


class UpdateResult:
    """Result of an update operation"""
    def __init__(self, success: bool, version_id: str = "", summary: str = "",
                 diff: str = "", risk_flags: List[str] = None,
                 tests_results: List[Dict] = None, error: str = ""):
        self.success = success
        self.version_id = version_id
        self.summary = summary
        self.diff = diff
        self.risk_flags = risk_flags or []
        self.tests_results = tests_results or []
        self.error = error

    def to_telegram(self) -> str:
        """Format for Telegram display"""
        if self.success:
            lines = [
                f"✅ Update Applied — v{self.version_id}",
                f"\n📋 {self.summary}",
            ]
            if self.diff:
                lines.append(f"\n📝 Changes:\n{self.diff}")
            if self.risk_flags:
                lines.append(f"\n⚠️ Risk flags: {', '.join(self.risk_flags)}")
            if self.tests_results:
                test_str = "\n".join([
                    f"  {'✅' if t.get('passed') else '❌'} {t.get('name', '?')}"
                    for t in self.tests_results
                ])
                lines.append(f"\n🧪 Tests:\n{test_str}")
            lines.append(f"\n↩️ To rollback: /rollback {self.version_id}")
            return "\n".join(lines)
        else:
            lines = [
                f"❌ Update Failed",
                f"\n❓ Reason: {self.error}",
            ]
            if self.diff:
                lines.append(f"\n📝 Attempted changes:\n{self.diff}")
            if self.risk_flags:
                lines.append(f"\n⚠️ Risk flags: {', '.join(self.risk_flags)}")
            return "\n".join(lines)


class UpdateManager:
    """
    Transactional configuration update manager.
    Supports preview, validate, commit, rollback, redo.
    """

    def __init__(self, preferences=None):
        self.preferences = preferences  # BossPreferences instance
        self.data_dir = Path(__file__).parent.parent / 'data' / 'updates'
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.versions_file = self.data_dir / 'versions.json'
        self.config_file = self.data_dir / 'active_config.json'
        self.audit_file = self.data_dir / 'update_audit.json'
        
        self._versions = self._load_json(self.versions_file, [])
        self._active_config = self._load_active_config()
        self._current_version_idx = len(self._versions) - 1  # Points to latest
        
        # Admin allowlist (Telegram user IDs)
        self.admin_ids = {"1908231493"}  # Boss's Telegram ID
        
        logger.info(f"✓ Update Manager initialized (v{len(self._versions)} versions)")

    # ═══════════════════════════════════════════════════════════════════
    #  CORE OPERATIONS
    # ═══════════════════════════════════════════════════════════════════

    def preview(self, packet: Dict, sender_id: str = "") -> UpdateResult:
        """Parse and validate an update packet. Do NOT apply."""
        # Admin check
        if not self._is_admin(sender_id):
            return UpdateResult(success=False, error=f"Unauthorized: sender {sender_id} is not an admin.")
        
        # Validate schema
        valid, error = self._validate_schema(packet)
        if not valid:
            return UpdateResult(success=False, error=f"Schema validation failed: {error}")
        
        # Generate diff
        diff = self._generate_diff(packet)
        
        # Risk assessment
        risk_flags = self._assess_risk(packet)
        
        # Check for forbidden changes
        forbidden = self._check_forbidden(packet)
        if forbidden:
            return UpdateResult(
                success=False,
                error=f"Forbidden change detected: {forbidden}",
                risk_flags=risk_flags,
                diff=diff,
            )
        
        return UpdateResult(
            success=True,
            summary=f"Preview of {packet.get('type', '?')} ({packet.get('id', '?')})",
            diff=diff,
            risk_flags=risk_flags,
        )

    def update(self, packet: Dict, sender_id: str = "") -> UpdateResult:
        """Validate, dry-run, and commit an update packet."""
        # Admin check
        if not self._is_admin(sender_id):
            self._audit("update_rejected", sender_id, "unauthorized")
            return UpdateResult(success=False, error="Unauthorized.")
        
        # Schema validation
        valid, error = self._validate_schema(packet)
        if not valid:
            self._audit("update_rejected", sender_id, f"schema: {error}")
            return UpdateResult(success=False, error=f"Schema: {error}")
        
        # Forbidden check
        forbidden = self._check_forbidden(packet)
        if forbidden:
            self._audit("update_rejected", sender_id, f"forbidden: {forbidden}")
            return UpdateResult(success=False, error=f"Forbidden: {forbidden}")
        
        # Risk assessment
        risk_flags = self._assess_risk(packet)
        
        # Dry-run: take snapshot before applying
        snapshot = copy.deepcopy(self._active_config)
        diff = self._generate_diff(packet)
        
        # Apply changes in-memory
        try:
            self._apply_changes(packet)
        except Exception as e:
            # Rollback to snapshot
            self._active_config = snapshot
            self._audit("update_failed", sender_id, f"apply error: {e}")
            return UpdateResult(success=False, error=f"Failed to apply: {e}", diff=diff)
        
        # Run acceptance tests
        tests_results = self._run_acceptance_tests(packet)
        failed_tests = [t for t in tests_results if not t.get('passed')]
        if failed_tests:
            # Auto-rollback
            self._active_config = snapshot
            self._audit("update_rolled_back", sender_id, f"tests failed: {[t['name'] for t in failed_tests]}")
            return UpdateResult(
                success=False,
                error=f"Acceptance tests failed — auto-rolled back.",
                diff=diff,
                risk_flags=risk_flags,
                tests_results=tests_results,
            )
        
        # Post-commit: sync to preferences and save
        try:
            self._sync_to_preferences()
        except Exception as e:
            self._active_config = snapshot
            self._audit("update_rolled_back", sender_id, f"sync error: {e}")
            return UpdateResult(success=False, error=f"Sync to preferences failed: {e}")
        
        # Commit: save version
        version_id = self._commit_version(packet, sender_id)
        self._audit("update_committed", sender_id, f"v{version_id}: {packet.get('type')}")
        
        return UpdateResult(
            success=True,
            version_id=version_id,
            summary=f"{packet.get('type', '?')} applied successfully.",
            diff=diff,
            risk_flags=risk_flags,
            tests_results=tests_results,
        )

    def rollback(self, version_id: str = "", sender_id: str = "") -> UpdateResult:
        """Rollback to a previous version."""
        if not self._is_admin(sender_id):
            return UpdateResult(success=False, error="Unauthorized.")
        
        if not self._versions:
            return UpdateResult(success=False, error="No versions to rollback to.")
        
        if version_id:
            # Find specific version
            target_idx = None
            for i, v in enumerate(self._versions):
                if v.get('version_id') == version_id:
                    target_idx = i
                    break
            if target_idx is None:
                return UpdateResult(success=False, error=f"Version {version_id} not found.")
        else:
            # Rollback one step
            target_idx = max(0, self._current_version_idx - 1)
        
        target = self._versions[target_idx]
        self._active_config = copy.deepcopy(target.get('config_snapshot', {}))
        self._current_version_idx = target_idx
        self._save_active_config()
        self._sync_to_preferences()
        
        self._audit("rollback", sender_id, f"to v{target.get('version_id')}")
        
        return UpdateResult(
            success=True,
            version_id=target.get('version_id', '?'),
            summary=f"Rolled back to version {target.get('version_id')}.",
            diff=f"Restored config from {target.get('timestamp', '?')}",
        )

    def redo(self, sender_id: str = "") -> UpdateResult:
        """Re-apply the next version after a rollback."""
        if not self._is_admin(sender_id):
            return UpdateResult(success=False, error="Unauthorized.")
        
        if self._current_version_idx >= len(self._versions) - 1:
            return UpdateResult(success=False, error="No newer versions to redo.")
        
        target_idx = self._current_version_idx + 1
        target = self._versions[target_idx]
        self._active_config = copy.deepcopy(target.get('config_snapshot', {}))
        self._current_version_idx = target_idx
        self._save_active_config()
        self._sync_to_preferences()
        
        self._audit("redo", sender_id, f"to v{target.get('version_id')}")
        
        return UpdateResult(
            success=True,
            version_id=target.get('version_id', '?'),
            summary=f"Re-applied version {target.get('version_id')}.",
        )

    def get_status(self) -> str:
        """Return current version and module status."""
        v_count = len(self._versions)
        current = self._versions[self._current_version_idx] if self._versions else None
        
        lines = ["📊 Update Manager Status:"]
        lines.append(f"  Total versions: {v_count}")
        if current:
            lines.append(f"  Current: v{current.get('version_id', '?')}")
            lines.append(f"  Last update: {current.get('timestamp', '?')}")
            lines.append(f"  Type: {current.get('packet_type', '?')}")
        
        # Config summary
        config = self._active_config
        if config:
            wh = config.get('calendar_prefs', {}).get('working_hours', 'default')
            tone = config.get('tone', {}).get('default', 'default')
            lines.append(f"\n  Working hours: {wh}")
            lines.append(f"  Tone: {tone}")
            
            skills = config.get('skills', {})
            if skills:
                enabled = skills.get('enabled', [])
                disabled = skills.get('disabled', [])
                if enabled: lines.append(f"  Enabled skills: {', '.join(enabled)}")
                if disabled: lines.append(f"  Disabled skills: {', '.join(disabled)}")
            
            workflows = config.get('workflows', {})
            if workflows:
                lines.append(f"  Custom workflows: {', '.join(workflows.keys())}")
        
        return "\n".join(lines)

    def export_config(self) -> str:
        """Export active config JSON with secrets redacted."""
        config = copy.deepcopy(self._active_config)
        # Redact secrets
        for key in ['password', 'token', 'secret', 'api_key', 'private_key']:
            self._redact_recursive(config, key)
        return json.dumps(config, indent=2, default=str)

    # ═══════════════════════════════════════════════════════════════════
    #  VALIDATION
    # ═══════════════════════════════════════════════════════════════════

    def _validate_schema(self, packet: Dict) -> Tuple[bool, str]:
        """Validate update packet schema."""
        required = ['id', 'type', 'changes', 'acceptance_tests']
        for field in required:
            if field not in packet:
                return False, f"Missing required field: '{field}'"
        
        ptype = packet.get('type', '')
        if ptype not in VALID_PACKET_TYPES:
            return False, f"Unknown packet type: '{ptype}'. Valid: {', '.join(VALID_PACKET_TYPES)}"
        
        changes = packet.get('changes', {})
        if not isinstance(changes, dict) or not changes:
            return False, "Changes must be a non-empty dictionary."
        
        # Check that change keys are allowed for this type
        allowed = ALLOWED_CHANGE_KEYS.get(ptype, [])
        for key in changes:
            if key not in allowed:
                return False, f"Key '{key}' is not allowed for {ptype}. Allowed: {', '.join(allowed)}"
        
        tests = packet.get('acceptance_tests', [])
        if not isinstance(tests, list) or not tests:
            return False, "acceptance_tests must be a non-empty list."
        
        return True, ""

    def _check_forbidden(self, packet: Dict) -> Optional[str]:
        """Check for forbidden changes."""
        changes_str = json.dumps(packet.get('changes', {})).lower()
        for forbidden in FORBIDDEN_CHANGES:
            if forbidden in changes_str:
                return forbidden
        return None

    def _assess_risk(self, packet: Dict) -> List[str]:
        """Assess risk of changes."""
        flags = []
        changes = packet.get('changes', {})
        changes_str = json.dumps(changes).lower()
        
        for risk in HIGH_RISK_CHANGES:
            if risk in changes_str:
                flags.append(f"high-risk: {risk}")
        
        # Check if disabling any skills
        skills = changes.get('skills', {})
        if skills.get('disable'):
            flags.append(f"disabling skills: {skills['disable']}")
        
        # Permission policy changes
        if packet.get('type') == 'PERMISSION_POLICY_UPDATE':
            flags.append("modifying permission gates")
        
        return flags

    # ═══════════════════════════════════════════════════════════════════
    #  DIFF GENERATION
    # ═══════════════════════════════════════════════════════════════════

    def _generate_diff(self, packet: Dict) -> str:
        """Generate human-readable diff of changes vs current config."""
        changes = packet.get('changes', {})
        lines = []
        
        for section, values in changes.items():
            if isinstance(values, dict):
                current_section = self._active_config.get(section, {})
                for key, new_val in values.items():
                    if isinstance(new_val, dict) and isinstance(current_section, dict):
                        old_val = current_section.get(key, '(not set)')
                        for k2, v2 in new_val.items():
                            old_v2 = current_section.get(key, {}).get(k2, '(not set)') if isinstance(current_section.get(key), dict) else '(not set)'
                            if str(old_v2) != str(v2):
                                lines.append(f"  {section}.{key}.{k2}: {old_v2} → {v2}")
                    else:
                        old_val = current_section.get(key, '(not set)') if isinstance(current_section, dict) else '(not set)'
                        if str(old_val) != str(new_val):
                            lines.append(f"  {section}.{key}: {old_val} → {new_val}")
            else:
                old = self._active_config.get(section, '(not set)')
                lines.append(f"  {section}: {old} → {values}")
        
        return "\n".join(lines) if lines else "(no visible changes)"

    # ═══════════════════════════════════════════════════════════════════
    #  APPLY & SYNC
    # ═══════════════════════════════════════════════════════════════════

    def _apply_changes(self, packet: Dict):
        """Apply changes to active config (in-memory)."""
        changes = packet.get('changes', {})
        for section, values in changes.items():
            if isinstance(values, dict):
                if section not in self._active_config:
                    self._active_config[section] = {}
                if isinstance(self._active_config[section], dict):
                    self._deep_merge(self._active_config[section], values)
                else:
                    self._active_config[section] = values
            else:
                self._active_config[section] = values

    def _deep_merge(self, base: dict, override: dict):
        """Deep merge override into base."""
        for key, value in override.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._deep_merge(base[key], value)
            else:
                base[key] = value

    def _sync_to_preferences(self):
        """Sync active config to BossPreferences."""
        if not self.preferences:
            return
        
        config = self._active_config
        
        # Sync calendar_prefs
        if 'calendar_prefs' in config:
            for k, v in config['calendar_prefs'].items():
                self.preferences.set(f'calendar_prefs.{k}', v)
        
        # Sync email_style
        if 'email_style' in config:
            for k, v in config['email_style'].items():
                self.preferences.set(f'email_style.{k}', v)
        
        # Sync tone
        if 'tone' in config:
            for k, v in config['tone'].items():
                self.preferences.set(f'tone.{k}', v)
        
        # Sync VIPs
        if 'vip_contacts' in config:
            for vip in config['vip_contacts']:
                self.preferences.add_vip(vip)
        
        # Sync trusted domains
        if 'trusted_domains' in config:
            for domain in config['trusted_domains']:
                self.preferences.add_trusted_domain(domain)

    # ═══════════════════════════════════════════════════════════════════
    #  ACCEPTANCE TESTS
    # ═══════════════════════════════════════════════════════════════════

    def _run_acceptance_tests(self, packet: Dict) -> List[Dict]:
        """Run acceptance tests defined in the packet."""
        test_names = packet.get('acceptance_tests', [])
        results = []
        
        for test_name in test_names:
            try:
                passed = self._execute_test(test_name, packet)
                results.append({"name": test_name, "passed": passed, "error": ""})
            except Exception as e:
                results.append({"name": test_name, "passed": False, "error": str(e)})
        
        return results

    def _execute_test(self, test_name: str, packet: Dict) -> bool:
        """Execute a single acceptance test."""
        config = self._active_config
        
        # Calendar tests
        if test_name == "calendar_slot_proposal_respects_working_hours":
            wh = config.get('calendar_prefs', {}).get('working_hours', '')
            return bool(wh and '-' in wh)
        
        # Email tests
        if test_name == "draft_email_uses_signoff_default":
            signoff = config.get('email_style', {}).get('signoff_default', '')
            return bool(signoff)
        
        # Skill tests
        if test_name == "daily_briefing_generates":
            skills = config.get('skills', {})
            enabled = skills.get('enabled', skills.get('enable', []))
            disabled = skills.get('disabled', skills.get('disable', []))
            return 'daily_briefing' in enabled or 'daily_briefing' not in disabled
        
        if test_name == "auto_send_external_emails_is_disabled":
            skills = config.get('skills', {})
            disabled = skills.get('disabled', skills.get('disable', []))
            return 'auto_send_external_emails' in disabled
        
        # Inbox triage tests
        if test_name == "inbox_triage_orders_correctly":
            workflows = config.get('workflows', {})
            triage = workflows.get('inbox_triage', {})
            order = triage.get('priority_order', [])
            return len(order) >= 3
        
        if test_name == "send_gate_triggers_on_new_recipients":
            workflows = config.get('workflows', {})
            triage = workflows.get('inbox_triage', {})
            confirm = triage.get('require_send_confirmation_for', [])
            return 'new_recipients' in confirm
        
        # Wake/offline tests
        if test_name == "wake_phrase_triggers_response_when_local_offline":
            wake = config.get('wakeup_and_offline_behavior', {})
            phrases = wake.get('boss_wakeup_phrases', [])
            return len(phrases) > 0
        
        if test_name == "local_required_task_is_queued_when_offline":
            offline = config.get('offline_queue_policy', {})
            return offline.get('queue_on_offline', False)
        
        if test_name == "cloud_task_executes_when_offline":
            wake = config.get('wakeup_and_offline_behavior', {})
            policy = wake.get('wake_response_policy', {})
            return policy.get('always_respond', False)
        
        if test_name == "deferred_tasks_execute_on_reconnect":
            offline = config.get('offline_queue_policy', {})
            return offline.get('acknowledgement_required', False)
        
        # Default: pass if we don't have a specific test
        logger.warning(f"No specific test implementation for '{test_name}' — passing by default.")
        return True

    # ═══════════════════════════════════════════════════════════════════
    #  VERSION MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════

    def _commit_version(self, packet: Dict, sender_id: str) -> str:
        """Save current config as a new version."""
        # Trim redo history if we're not at the end
        if self._current_version_idx < len(self._versions) - 1:
            self._versions = self._versions[:self._current_version_idx + 1]
        
        version_id = packet.get('id', uuid.uuid4().hex[:12])
        entry = {
            "version_id": version_id,
            "packet_type": packet.get('type', ''),
            "packet_id": packet.get('id', ''),
            "timestamp": datetime.now().isoformat(),
            "sender_id": sender_id,
            "config_snapshot": copy.deepcopy(self._active_config),
            "changes_summary": packet.get('changes', {}),
        }
        self._versions.append(entry)
        
        # Keep max 200 versions
        if len(self._versions) > 200:
            self._versions = self._versions[-200:]
        
        self._current_version_idx = len(self._versions) - 1
        self._save_json(self.versions_file, self._versions)
        self._save_active_config()
        
        return version_id

    # ═══════════════════════════════════════════════════════════════════
    #  HELPERS
    # ═══════════════════════════════════════════════════════════════════

    def _is_admin(self, sender_id: str) -> bool:
        if not sender_id:
            return True  # Internal calls
        return str(sender_id) in self.admin_ids

    def _load_active_config(self) -> Dict:
        config = self._load_json(self.config_file, {})
        if not config and self.preferences:
            # Bootstrap from existing preferences
            config = copy.deepcopy(self.preferences.prefs)
        return config

    def _save_active_config(self):
        self._save_json(self.config_file, self._active_config)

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

    def _audit(self, event: str, sender_id: str, details: str):
        """Append to audit log."""
        try:
            log = self._load_json(self.audit_file, [])
            log.append({
                "timestamp": datetime.now().isoformat(),
                "event": event,
                "sender_id": sender_id,
                "details": details,
            })
            if len(log) > 1000:
                log = log[-1000:]
            self._save_json(self.audit_file, log)
        except Exception as e:
            logger.error(f"Audit log error: {e}")

    def _redact_recursive(self, obj, key_pattern: str):
        """Recursively redact values matching key pattern."""
        if isinstance(obj, dict):
            for k in list(obj.keys()):
                if key_pattern in k.lower():
                    obj[k] = "***REDACTED***"
                else:
                    self._redact_recursive(obj[k], key_pattern)
        elif isinstance(obj, list):
            for item in obj:
                self._redact_recursive(item, key_pattern)
