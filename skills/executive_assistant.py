"""
Executive Assistant Skill for JARVIS
=====================================
Boss-first executive assistant that handles:
- Email triage, summarization, and drafting
- Calendar/schedule management with conflict resolution
- Message drafting and sending (WhatsApp/Telegram/SMS)
- Daily briefings and productivity workflows
- Task creation and follow-up reminders

All outbound actions pass through Permission Gates (SEND_GATE, SCHEDULE_GATE, MESSAGE_GATE).
Continuously learns the Boss's preferences.
"""

import os
import json
import re
import imaplib
import email as email_lib
from email.header import decode_header
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from pathlib import Path
from utils.logger import get_logger
from config.settings import Settings
from core.permission_gates import PermissionGates, GateDecision
from core.boss_preferences import BossPreferences

logger = get_logger(__name__)
settings = Settings()


class ExecutiveAssistant:
    """
    Boss-first Executive Assistant — manages communications, schedule, and productivity.
    All controlled from Telegram.
    """

    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self.preferences = BossPreferences()
        self.gates = PermissionGates(preferences=self.preferences)
        
        # Data storage
        self.data_dir = Path(__file__).parent.parent / 'data' / 'executive'
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.tasks_file = self.data_dir / 'tasks.json'
        self.followups_file = self.data_dir / 'followups.json'
        self.drafts_file = self.data_dir / 'drafts.json'
        
        # Email config
        self.imap_server = getattr(settings, 'IMAP_SERVER', 'imap.gmail.com')
        self.imap_port = getattr(settings, 'IMAP_PORT', 993)
        self.email_address = getattr(settings, 'EMAIL_ADDRESS', '')
        self.email_password = getattr(settings, 'EMAIL_PASSWORD', '')
        
        logger.info("✓ Executive Assistant initialized")

    def set_brain(self, brain_ref):
        self.brain = brain_ref

    # ═══════════════════════════════════════════════════════════════════
    #  ACTION ROUTER
    # ═══════════════════════════════════════════════════════════════════

    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Route executive assistant actions"""
        handlers = {
            # Email
            'exec_inbox_triage': self.inbox_triage,
            'exec_inbox_summary': self.inbox_summary,
            'exec_draft_reply': self.draft_reply,
            'exec_send_email': self.send_email_gated,
            'exec_email_followup': self.set_email_followup,
            
            # Calendar
            'exec_check_availability': self.check_availability,
            'exec_propose_meeting': self.propose_meeting,
            'exec_create_meeting': self.create_meeting_gated,
            'exec_reschedule': self.reschedule_meeting,
            'exec_daily_agenda': self.daily_agenda,
            
            # Messaging
            'exec_draft_message': self.draft_message,
            'exec_send_message': self.send_message_gated,
            'exec_summarize_chat': self.summarize_chat,
            
            # Productivity
            'exec_create_task': self.create_task,
            'exec_list_tasks': self.list_tasks,
            'exec_daily_briefing': self.daily_briefing,
            'exec_weekly_plan': self.weekly_plan,
            'exec_status_update': self.status_update,
            
            # Preferences
            'exec_set_preference': self.set_preference,
            'exec_get_preferences': self.get_preferences,
            'exec_add_vip': self.add_vip,
            'exec_add_trusted_domain': self.add_trusted_domain,
            
            # Approvals
            'exec_approve': self.handle_approval,
            'exec_deny': self.handle_denial,
            'exec_pending': self.list_pending_approvals,
        }
        
        handler = handlers.get(action_type)
        if handler:
            try:
                return handler(params)
            except Exception as e:
                logger.error(f"Executive action {action_type} failed: {e}")
                return {"success": False, "error": str(e)}
        return {"success": False, "error": f"Unknown executive action: {action_type}"}

    # ═══════════════════════════════════════════════════════════════════
    #  EMAIL OPERATIONS
    # ═══════════════════════════════════════════════════════════════════

    def _connect_imap(self) -> Optional[imaplib.IMAP4_SSL]:
        """Connect to IMAP server"""
        if not self.email_address or not self.email_password:
            return None
        try:
            mail = imaplib.IMAP4_SSL(self.imap_server, self.imap_port)
            mail.login(self.email_address, self.email_password)
            return mail
        except Exception as e:
            logger.error(f"IMAP connection failed: {e}")
            return None

    def _decode_header_value(self, value):
        """Decode email header value"""
        if not value:
            return ""
        decoded_parts = decode_header(value)
        result = ""
        for part, encoding in decoded_parts:
            if isinstance(part, bytes):
                result += part.decode(encoding or 'utf-8', errors='replace')
            else:
                result += part
        return result

    def inbox_triage(self, params: Dict) -> Dict[str, Any]:
        """Triage inbox: categorize emails as urgent/important/waiting/newsletter"""
        count = params.get('count', 20)
        
        mail = self._connect_imap()
        if not mail:
            return {"success": False, "error": "Email not configured. Set IMAP_SERVER, EMAIL_ADDRESS, EMAIL_PASSWORD in .env"}
        
        try:
            mail.select('INBOX')
            _, message_ids = mail.search(None, 'UNSEEN')
            ids = message_ids[0].split()[-count:] if message_ids[0] else []
            
            emails = []
            for eid in ids:
                _, msg_data = mail.fetch(eid, '(RFC822)')
                msg = email_lib.message_from_bytes(msg_data[0][1])
                
                from_addr = self._decode_header_value(msg.get('From', ''))
                subject = self._decode_header_value(msg.get('Subject', ''))
                date = msg.get('Date', '')
                
                # Get body preview
                body = ""
                if msg.is_multipart():
                    for part in msg.walk():
                        if part.get_content_type() == 'text/plain':
                            body = part.get_payload(decode=True).decode('utf-8', errors='replace')[:500]
                            break
                else:
                    body = msg.get_payload(decode=True).decode('utf-8', errors='replace')[:500]
                
                emails.append({
                    "id": eid.decode(),
                    "from": from_addr,
                    "subject": subject,
                    "date": date,
                    "body_preview": body[:200],
                })
            
            mail.logout()
            
            if not emails:
                return {"success": True, "message": "Inbox is clean — no unread emails, Boss."}
            
            # Use LLM to categorize if brain is available
            if self.brain:
                email_list = "\n".join([
                    f"{i+1}. From: {e['from']}\n   Subject: {e['subject']}\n   Preview: {e['body_preview'][:100]}"
                    for i, e in enumerate(emails)
                ])
                
                prompt = f"""Triage these {len(emails)} unread emails into categories. For each email, assign:
- Category: URGENT / IMPORTANT / WAITING / NEWSLETTER / SPAM
- Action needed: reply / follow-up / read / archive / delete
- Priority: 1 (highest) to 5 (lowest)

Emails:
{email_list}

Respond with a concise summary organized by priority. Start with urgent items."""

                triage_result = self.brain._query_llm(prompt, user_command="email triage")
                
                return {
                    "success": True,
                    "message": f"📧 Inbox Triage ({len(emails)} unread):\n\n{triage_result or 'Could not analyze — showing raw list.'}",
                    "email_count": len(emails),
                    "emails": emails,
                }
            
            # Fallback without LLM
            summary_lines = [f"📧 {len(emails)} unread emails:"]
            for i, e in enumerate(emails):
                vip_tag = "⭐" if self.preferences.is_vip(e['from']) else ""
                summary_lines.append(f"{i+1}. {vip_tag} {e['from']}: {e['subject']}")
            
            return {"success": True, "message": "\n".join(summary_lines), "emails": emails}
            
        except Exception as e:
            logger.error(f"Inbox triage error: {e}")
            if mail:
                try: mail.logout()
                except: pass
            return {"success": False, "error": str(e)}

    def inbox_summary(self, params: Dict) -> Dict[str, Any]:
        """Quick summary of inbox status"""
        return self.inbox_triage(params)

    def draft_reply(self, params: Dict) -> Dict[str, Any]:
        """Draft a reply to an email using Boss's tone preferences"""
        to = params.get('to', '')
        subject = params.get('subject', '')
        original_body = params.get('original', '')
        instructions = params.get('instructions', 'Reply professionally')
        
        tone = self.preferences.get_contact_tone(to)
        greeting = self.preferences.get('email_style.greeting_default', 'Hi,')
        signoff = self.preferences.get('email_style.signoff_default', 'Best regards,')
        length = self.preferences.get('email_style.length_preference', 'short')
        
        if self.brain:
            prompt = f"""Draft an email reply.

Original email from {to}: "{original_body[:500]}"
Subject: {subject}

Instructions: {instructions}
Tone: {tone}
Length preference: {length}
Greeting style: {greeting}
Sign-off: {signoff}

Write ONLY the email body (greeting through sign-off). No subject line."""

            draft = self.brain._query_llm(prompt, user_command=f"Draft reply to {to}")
            
            if draft:
                # Store draft for later approval
                draft_data = {
                    "to": to,
                    "subject": f"Re: {subject}" if not subject.startswith('Re:') else subject,
                    "body": draft,
                    "created": datetime.now().isoformat(),
                }
                self._save_draft(draft_data)
                
                return {
                    "success": True,
                    "message": f"📝 Draft Reply to {to}:\n\nSubject: {draft_data['subject']}\n\n{draft}\n\n---\nSay 'send it' to approve, or 'edit: <changes>' to revise.",
                    "draft": draft_data,
                }
        
        return {"success": False, "error": "Could not generate draft — LLM unavailable."}

    def send_email_gated(self, params: Dict) -> Dict[str, Any]:
        """Send an email through SEND_GATE permission check"""
        decision = self.gates.evaluate_send_gate(params)
        
        if decision.approved:
            # Auto-send
            return self._execute_send_email(params)
        else:
            # Queue for approval
            approval_id = self.gates.queue_approval("SEND_GATE", params, decision.confirmation_card)
            card_text = self.gates.format_card_for_telegram(decision.confirmation_card)
            return {
                "success": True,
                "message": f"{card_text}\n\nApproval ID: {approval_id}\nReply /approve {approval_id} or /deny {approval_id}",
                "pending_approval": True,
                "approval_id": approval_id,
            }

    def _execute_send_email(self, params: Dict) -> Dict[str, Any]:
        """Actually send the email"""
        if self.brain:
            return self.brain.execute_action('email_send', params)
        return {"success": False, "error": "Brain not available"}

    def set_email_followup(self, params: Dict) -> Dict[str, Any]:
        """Set a follow-up reminder for an email"""
        to = params.get('to', '')
        subject = params.get('subject', '')
        hours = params.get('hours', 72)
        
        followups = self._load_json(self.followups_file, [])
        followups.append({
            "to": to,
            "subject": subject,
            "remind_at": (datetime.now() + timedelta(hours=hours)).isoformat(),
            "status": "pending",
            "created": datetime.now().isoformat(),
        })
        self._save_json(self.followups_file, followups)
        
        return {
            "success": True,
            "message": f"⏰ Follow-up set: Remind about '{subject}' to {to} in {hours}h."
        }

    # ═══════════════════════════════════════════════════════════════════
    #  CALENDAR OPERATIONS
    # ═══════════════════════════════════════════════════════════════════

    def check_availability(self, params: Dict) -> Dict[str, Any]:
        """Check calendar availability"""
        date = params.get('date', datetime.now().strftime('%Y-%m-%d'))
        working_hours = self.preferences.get_working_hours()
        no_meeting = self.preferences.get_no_meeting_blocks()
        duration = params.get('duration', self.preferences.get_default_meeting_duration())
        
        # In a full implementation, this would query Google Calendar API
        # For now, provide intelligent scheduling based on preferences
        return {
            "success": True,
            "message": (
                f"📅 Availability for {date}:\n"
                f"Working hours: {working_hours}\n"
                f"Blocked: {', '.join(no_meeting)}\n"
                f"Requested duration: {duration}min\n\n"
                f"💡 To fully integrate, configure Google Calendar API credentials in .env.\n"
                f"Available slots based on preferences will be calculated."
            ),
            "working_hours": working_hours,
            "blocked": no_meeting,
        }

    def propose_meeting(self, params: Dict) -> Dict[str, Any]:
        """Propose meeting times based on preferences"""
        with_whom = params.get('attendees', params.get('person', ''))
        duration = params.get('duration', self.preferences.get_default_meeting_duration())
        preferred_days = params.get('days', 'next week')
        topic = params.get('topic', params.get('title', 'Meeting'))
        
        working_hours = self.preferences.get_working_hours()
        no_meeting = self.preferences.get_no_meeting_blocks()
        tz = self.preferences.get_timezone()
        
        if self.brain:
            prompt = f"""Propose 3-4 meeting time slots for a {duration}-minute meeting.

Topic: {topic}
With: {with_whom}
Preferred timing: {preferred_days}
Working hours: {working_hours} ({tz})
No-meeting blocks: {', '.join(no_meeting)}
Buffer: {self.preferences.get('calendar_prefs.buffer_minutes_before_after', 10)}min before/after

Return format: numbered list of proposed slots with day and time."""

            proposals = self.brain._query_llm(prompt, user_command=f"Propose meeting with {with_whom}")
            
            return {
                "success": True,
                "message": f"📅 Proposed times for '{topic}' with {with_whom}:\n\n{proposals or 'LLM unavailable — use manual scheduling.'}"
            }
        
        return {
            "success": True,
            "message": f"📅 Meeting proposal for '{topic}' with {with_whom}.\nDuration: {duration}min\nI recommend slots within {working_hours} ({tz}), avoiding {', '.join(no_meeting)}."
        }

    def create_meeting_gated(self, params: Dict) -> Dict[str, Any]:
        """Create a meeting through SCHEDULE_GATE"""
        decision = self.gates.evaluate_schedule_gate(params)
        
        if decision.approved:
            return self._execute_create_meeting(params)
        else:
            approval_id = self.gates.queue_approval("SCHEDULE_GATE", params, decision.confirmation_card)
            card_text = self.gates.format_card_for_telegram(decision.confirmation_card)
            return {
                "success": True,
                "message": f"{card_text}\n\nApproval ID: {approval_id}\nReply /approve {approval_id} or /deny {approval_id}",
                "pending_approval": True,
                "approval_id": approval_id,
            }

    def _execute_create_meeting(self, params: Dict) -> Dict[str, Any]:
        """Actually create the calendar event"""
        title = params.get('title', 'Meeting')
        time = params.get('time', '')
        duration = params.get('duration_minutes', self.preferences.get_default_meeting_duration())
        attendees = params.get('attendees', [])
        
        # In full implementation: Google Calendar API call
        # For now: create a local record and open calendar
        events_file = self.data_dir / 'events.json'
        events = self._load_json(events_file, [])
        event = {
            "title": title,
            "time": time,
            "duration_minutes": duration,
            "attendees": attendees,
            "status": "created",
            "created": datetime.now().isoformat(),
        }
        events.append(event)
        self._save_json(events_file, events)
        
        return {
            "success": True,
            "message": f"✅ Meeting created: '{title}' at {time} ({duration}min) with {', '.join(attendees) if attendees else 'no attendees'}.",
            "event": event,
        }

    def reschedule_meeting(self, params: Dict) -> Dict[str, Any]:
        """Reschedule a meeting"""
        original = params.get('original', '')
        new_time = params.get('new_time', '')
        
        return {
            "success": True,
            "message": f"📅 Reschedule request: '{original}' → {new_time}\n\n💡 Full Google Calendar integration needed for automatic rescheduling. I can draft a reschedule email to attendees."
        }

    def daily_agenda(self, params: Dict) -> Dict[str, Any]:
        """Prepare a daily agenda"""
        events_file = self.data_dir / 'events.json'
        events = self._load_json(events_file, [])
        tasks = self._load_json(self.tasks_file, [])
        
        today = datetime.now().strftime('%Y-%m-%d')
        tz = self.preferences.get_timezone()
        
        agenda_lines = [f"📋 Daily Agenda — {today} ({tz})\n"]
        
        # Events
        today_events = [e for e in events if today in e.get('time', '')]
        if today_events:
            agenda_lines.append("📅 Meetings:")
            for e in today_events:
                agenda_lines.append(f"  • {e['time']}: {e['title']} ({e.get('duration_minutes', 30)}min)")
        else:
            agenda_lines.append("📅 No meetings scheduled today.")
        
        # Tasks
        pending = [t for t in tasks if t.get('status') == 'pending']
        if pending:
            agenda_lines.append(f"\n📝 Pending Tasks ({len(pending)}):")
            for t in pending[:5]:
                agenda_lines.append(f"  • {t['task']}")
        
        # Follow-ups due
        followups = self._load_json(self.followups_file, [])
        due = [f for f in followups if f.get('status') == 'pending' and f.get('remind_at', '') <= datetime.now().isoformat()]
        if due:
            agenda_lines.append(f"\n⏰ Follow-ups Due ({len(due)}):")
            for f in due:
                agenda_lines.append(f"  • {f['subject']} to {f['to']}")
        
        return {"success": True, "message": "\n".join(agenda_lines)}

    # ═══════════════════════════════════════════════════════════════════
    #  MESSAGING OPERATIONS
    # ═══════════════════════════════════════════════════════════════════

    def draft_message(self, params: Dict) -> Dict[str, Any]:
        """Draft a WhatsApp/SMS message in Boss's voice"""
        to = params.get('to', '')
        context = params.get('context', '')
        instructions = params.get('instructions', 'Reply appropriately')
        platform = params.get('platform', 'whatsapp')
        
        tone = self.preferences.get_contact_tone(to)
        
        if self.brain:
            prompt = f"""Draft a {platform} message.
To: {to}
Context: {context}
Instructions: {instructions}
Tone: {tone}
Keep it short and natural (this is a chat message, not an email)."""

            draft = self.brain._query_llm(prompt, user_command=f"Draft {platform} message to {to}")
            
            return {
                "success": True,
                "message": f"💬 Draft to {to} ({platform}):\n\n{draft}\n\n---\nSay 'send it' to approve or 'edit: <changes>'.",
                "draft": {"to": to, "body": draft, "platform": platform},
            }
        
        return {"success": False, "error": "LLM unavailable for drafting."}

    def send_message_gated(self, params: Dict) -> Dict[str, Any]:
        """Send a message through MESSAGE_GATE"""
        decision = self.gates.evaluate_message_gate(params)
        
        if decision.approved:
            platform = params.get('platform', 'whatsapp')
            if platform == 'whatsapp':
                return self.brain.execute_action('send_whatsapp', params) if self.brain else {"success": False}
            elif platform == 'telegram':
                return self.brain.execute_action('telegram_send', params) if self.brain else {"success": False}
            else:
                return {"success": False, "error": f"Unknown platform: {platform}"}
        else:
            approval_id = self.gates.queue_approval("MESSAGE_GATE", params, decision.confirmation_card)
            card_text = self.gates.format_card_for_telegram(decision.confirmation_card)
            return {
                "success": True,
                "message": f"{card_text}\n\nApproval ID: {approval_id}\nReply /approve {approval_id} or /deny {approval_id}",
                "pending_approval": True,
                "approval_id": approval_id,
            }

    def summarize_chat(self, params: Dict) -> Dict[str, Any]:
        """Summarize a chat conversation"""
        chat_text = params.get('text', '')
        if not chat_text:
            return {"success": False, "error": "No chat text provided."}
        
        if self.brain:
            prompt = f"""Summarize this chat conversation concisely. Extract:
1. Key decisions made
2. Action items (with owners if identifiable)
3. Open questions

Chat:
{chat_text[:3000]}"""
            summary = self.brain._query_llm(prompt, user_command="Summarize chat")
            return {"success": True, "message": f"📝 Chat Summary:\n\n{summary}"}
        
        return {"success": False, "error": "LLM unavailable."}

    # ═══════════════════════════════════════════════════════════════════
    #  PRODUCTIVITY
    # ═══════════════════════════════════════════════════════════════════

    def create_task(self, params: Dict) -> Dict[str, Any]:
        """Create a task"""
        task = params.get('task', '')
        priority = params.get('priority', 'medium')
        due = params.get('due', '')
        
        if not task:
            return {"success": False, "error": "No task description provided."}
        
        tasks = self._load_json(self.tasks_file, [])
        tasks.append({
            "task": task,
            "priority": priority,
            "due": due,
            "status": "pending",
            "created": datetime.now().isoformat(),
        })
        self._save_json(self.tasks_file, tasks)
        
        return {"success": True, "message": f"✅ Task added: {task} (Priority: {priority})"}

    def list_tasks(self, params: Dict) -> Dict[str, Any]:
        """List all tasks"""
        tasks = self._load_json(self.tasks_file, [])
        status_filter = params.get('status', 'pending')
        
        filtered = [t for t in tasks if t.get('status') == status_filter] if status_filter != 'all' else tasks
        
        if not filtered:
            return {"success": True, "message": f"No {status_filter} tasks."}
        
        lines = [f"📝 Tasks ({status_filter}):"]
        for i, t in enumerate(filtered):
            prio = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(t.get('priority', 'medium'), "⚪")
            due = f" (due: {t['due']})" if t.get('due') else ""
            lines.append(f"  {i+1}. {prio} {t['task']}{due}")
        
        return {"success": True, "message": "\n".join(lines)}

    def daily_briefing(self, params: Dict) -> Dict[str, Any]:
        """Comprehensive daily briefing: agenda + inbox + tasks + weather"""
        parts = []
        
        # Agenda
        agenda = self.daily_agenda({})
        parts.append(agenda.get('message', ''))
        
        # Inbox count (quick check)
        mail = self._connect_imap()
        if mail:
            try:
                mail.select('INBOX')
                _, ids = mail.search(None, 'UNSEEN')
                count = len(ids[0].split()) if ids[0] else 0
                parts.append(f"\n📧 Unread emails: {count}")
                mail.logout()
            except Exception:
                parts.append("\n📧 Email: unable to check")
        else:
            parts.append("\n📧 Email: not configured")
        
        # Pending approvals
        pending = self.gates.get_pending()
        if pending:
            parts.append(f"\n🔔 Pending approvals: {len(pending)}")
        
        now = datetime.now()
        greeting = "Good morning" if now.hour < 12 else "Good afternoon" if now.hour < 17 else "Good evening"
        
        return {
            "success": True,
            "message": f"{greeting}, Boss.\n\n" + "\n".join(parts)
        }

    def weekly_plan(self, params: Dict) -> Dict[str, Any]:
        """Create a weekly plan"""
        if self.brain:
            tasks = self._load_json(self.tasks_file, [])
            pending = [t for t in tasks if t.get('status') == 'pending']
            task_str = "\n".join([f"- {t['task']} ({t.get('priority', 'medium')})" for t in pending[:10]])
            
            working_hours = self.preferences.get_working_hours()
            no_meeting = self.preferences.get_no_meeting_blocks()
            
            prompt = f"""Create a weekly plan for the Boss. 

Pending tasks:
{task_str or "No pending tasks"}

Working hours: {working_hours}
No-meeting blocks: {', '.join(no_meeting)}

Create a day-by-day plan (Mon-Fri) that:
1. Prioritizes high-priority items early in the week
2. Groups related tasks
3. Includes breaks and buffer time
4. Suggests best days for meetings vs deep work"""

            plan = self.brain._query_llm(prompt, user_command="Weekly plan")
            return {"success": True, "message": f"📅 Weekly Plan:\n\n{plan or 'Could not generate plan.'}"}
        
        return {"success": False, "error": "LLM unavailable."}

    def status_update(self, params: Dict) -> Dict[str, Any]:
        """Generate a status update"""
        tasks = self._load_json(self.tasks_file, [])
        completed = [t for t in tasks if t.get('status') == 'completed']
        pending = [t for t in tasks if t.get('status') == 'pending']
        
        return {
            "success": True,
            "message": (
                f"📊 Status Update:\n"
                f"  Completed: {len(completed)} tasks\n"
                f"  Pending: {len(pending)} tasks\n"
                f"  Follow-ups: {len(self._load_json(self.followups_file, []))} active"
            )
        }

    # ═══════════════════════════════════════════════════════════════════
    #  PREFERENCES MANAGEMENT (Telegram commands)
    # ═══════════════════════════════════════════════════════════════════

    def set_preference(self, params: Dict) -> Dict[str, Any]:
        """Set a boss preference"""
        key = params.get('key', '')
        value = params.get('value', '')
        if not key:
            return {"success": False, "error": "No preference key provided."}
        self.preferences.set(key, value)
        return {"success": True, "message": f"✅ Preference set: {key} = {value}"}

    def get_preferences(self, params: Dict) -> Dict[str, Any]:
        """Show all preferences"""
        return {"success": True, "message": self.preferences.get_summary()}

    def add_vip(self, params: Dict) -> Dict[str, Any]:
        """Add a VIP contact"""
        contact = params.get('contact', '')
        if not contact:
            return {"success": False, "error": "No contact provided."}
        self.preferences.add_vip(contact)
        return {"success": True, "message": f"⭐ VIP added: {contact}"}

    def add_trusted_domain(self, params: Dict) -> Dict[str, Any]:
        """Add a trusted email domain"""
        domain = params.get('domain', '')
        if not domain:
            return {"success": False, "error": "No domain provided."}
        self.preferences.add_trusted_domain(domain)
        return {"success": True, "message": f"✅ Trusted domain added: {domain}"}

    # ═══════════════════════════════════════════════════════════════════
    #  APPROVAL HANDLING
    # ═══════════════════════════════════════════════════════════════════

    def handle_approval(self, params: Dict) -> Dict[str, Any]:
        """Approve a pending action"""
        approval_id = params.get('id', '')
        if not approval_id:
            return {"success": False, "error": "No approval ID provided."}
        
        action_data = self.gates.approve(approval_id)
        if action_data:
            # Execute the approved action
            gate_entry = None
            for e in self.gates._pending:
                if e["id"] == approval_id:
                    gate_entry = e
                    break
            
            if gate_entry:
                gate_type = gate_entry.get("gate", "")
                if gate_type == "SEND_GATE":
                    result = self._execute_send_email(action_data)
                elif gate_type == "SCHEDULE_GATE":
                    result = self._execute_create_meeting(action_data)
                elif gate_type == "MESSAGE_GATE":
                    platform = action_data.get('platform', 'whatsapp')
                    if self.brain:
                        result = self.brain.execute_action(f'send_{platform}', action_data)
                    else:
                        result = {"success": False, "error": "Brain unavailable"}
                else:
                    result = {"success": False, "error": f"Unknown gate type: {gate_type}"}
                
                return {
                    "success": result.get("success", False),
                    "message": f"✅ Approved and executed ({approval_id}).\n{result.get('message', result.get('error', ''))}"
                }
        
        return {"success": False, "error": f"Approval {approval_id} not found or already processed."}

    def handle_denial(self, params: Dict) -> Dict[str, Any]:
        """Deny a pending action"""
        approval_id = params.get('id', '')
        if self.gates.deny(approval_id):
            return {"success": True, "message": f"❌ Denied ({approval_id}). Action cancelled."}
        return {"success": False, "error": f"Denial failed for {approval_id}."}

    def list_pending_approvals(self, params: Dict) -> Dict[str, Any]:
        """List all pending approvals"""
        pending = self.gates.get_pending()
        if not pending:
            return {"success": True, "message": "No pending approvals."}
        
        lines = [f"🔔 Pending Approvals ({len(pending)}):"]
        for p in pending:
            card = p.get('card', {})
            lines.append(f"\n  ID: {p['id']} ({p['gate']})")
            lines.append(f"  {card.get('type', '?')}: {card.get('to', card.get('title', '?'))}")
            if card.get('risk_flags'):
                lines.append(f"  ⚠️ {', '.join(card['risk_flags'][:2])}")
        
        lines.append("\nUse /approve <id> or /deny <id>")
        return {"success": True, "message": "\n".join(lines)}

    # ═══════════════════════════════════════════════════════════════════
    #  HELPERS
    # ═══════════════════════════════════════════════════════════════════

    def _load_json(self, path: Path, default=None):
        try:
            if path.exists():
                return json.loads(path.read_text())
        except Exception:
            pass
        return default if default is not None else []

    def _save_json(self, path: Path, data):
        try:
            path.write_text(json.dumps(data, indent=2, default=str))
        except Exception as e:
            logger.error(f"Failed to save {path}: {e}")

    def _save_draft(self, draft_data: Dict):
        drafts = self._load_json(self.drafts_file, [])
        drafts.append(draft_data)
        # Keep last 50 drafts
        self._save_json(self.drafts_file, drafts[-50:])
