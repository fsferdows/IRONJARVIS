"""
JARVIS Telegram Site Editor
============================
Content management system for deployed websites, controlled via Telegram.
Boss can edit website text, images, and settings from Telegram without redeploying.

Architecture:
  1. Site loads content from a JSON content store (local file + CDN)
  2. Boss edits content via Telegram commands
  3. Changes go to staging first, then publish to production
  4. Full version history with rollback
  5. Asset management for images

Commands:
  /init_project <name>        — Initialize project workspace
  /content_get <path>         — Read content value
  /content_set <path> <value> — Set content value (staging)
  /asset_list                 — List asset slots
  /asset_set <slot> <id>      — Assign asset to slot
  /preview                    — Preview staging changes  
  /publish                    — Push staging to production
  /rollback <version>         — Rollback to previous version
  /diff                       — Show staging vs production diff
  /request_change <text>      — Natural language edit request
"""

import json
import copy
import uuid
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
from utils.logger import get_logger

logger = get_logger(__name__)


class SiteContentStore:
    """Versioned content store with staging/production separation."""

    def __init__(self, project_name: str, data_dir: Path = None):
        self.project_name = project_name
        self.data_dir = (data_dir or Path(__file__).parent.parent / 'data' / 'sites') / project_name
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        self.production_file = self.data_dir / 'content_production.json'
        self.staging_file = self.data_dir / 'content_staging.json'
        self.versions_file = self.data_dir / 'content_versions.json'
        self.assets_file = self.data_dir / 'assets.json'
        self.audit_file = self.data_dir / 'audit_log.json'
        self.schema_file = self.data_dir / 'content_schema.json'
        
        self.production = self._load(self.production_file, {})
        self.staging = self._load(self.staging_file, {})
        self.versions = self._load(self.versions_file, [])
        self.assets = self._load(self.assets_file, {})

    # ─── Content CRUD ──────────────────────────────────────────────

    def get(self, path: str, source: str = "production") -> Any:
        """Read a content value by dot-path. e.g., 'home.hero.title'"""
        data = self.staging if source == "staging" else self.production
        keys = path.split('.')
        current = data
        for key in keys:
            if isinstance(current, dict) and key in current:
                current = current[key]
            elif isinstance(current, list):
                try:
                    current = current[int(key)]
                except (ValueError, IndexError):
                    return None
            else:
                return None
        return current

    def set(self, path: str, value: Any, who: str = "boss") -> Dict[str, Any]:
        """Set a content value in staging. Returns diff info."""
        old_value = self.get(path, "staging")
        
        keys = path.split('.')
        if not self.staging:
            self.staging = copy.deepcopy(self.production)
        
        current = self.staging
        for key in keys[:-1]:
            if key not in current:
                current[key] = {}
            current = current[key]
        
        current[keys[-1]] = value
        self._save(self.staging_file, self.staging)
        
        self._audit("content_set", who, f"{path}: {repr(old_value)[:50]} → {repr(value)[:50]}")
        
        return {
            "path": path,
            "old_value": old_value,
            "new_value": value,
            "status": "staged",
        }

    def get_diff(self) -> List[Dict]:
        """Compare staging vs production, return list of changes."""
        diffs = []
        self._diff_recursive(self.production, self.staging, "", diffs)
        return diffs

    def _diff_recursive(self, prod: Any, staging: Any, prefix: str, diffs: list):
        if isinstance(staging, dict):
            all_keys = set(list(prod.keys() if isinstance(prod, dict) else []) + list(staging.keys()))
            for key in all_keys:
                path = f"{prefix}.{key}" if prefix else key
                prod_val = prod.get(key) if isinstance(prod, dict) else None
                stag_val = staging.get(key)
                if prod_val != stag_val:
                    if isinstance(stag_val, dict) and isinstance(prod_val, dict):
                        self._diff_recursive(prod_val, stag_val, path, diffs)
                    else:
                        diffs.append({"path": path, "production": prod_val, "staging": stag_val})
        elif staging != prod:
            diffs.append({"path": prefix, "production": prod, "staging": staging})

    def publish(self, who: str = "boss") -> Dict[str, Any]:
        """Promote staging to production with versioning."""
        diffs = self.get_diff()
        if not diffs:
            return {"success": False, "error": "No changes to publish."}
        
        # Save current production as version
        version_id = f"v{len(self.versions) + 1}-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
        self.versions.append({
            "version_id": version_id,
            "timestamp": datetime.now().isoformat(),
            "content": copy.deepcopy(self.production),
            "changes": [{"path": d["path"], "from": str(d["production"])[:100], "to": str(d["staging"])[:100]} for d in diffs],
            "published_by": who,
        })
        
        # Keep max 50 versions
        if len(self.versions) > 50:
            self.versions = self.versions[-50:]
        
        self.production = copy.deepcopy(self.staging)
        self._save(self.production_file, self.production)
        self._save(self.versions_file, self.versions)
        
        self._audit("publish", who, f"{version_id}: {len(diffs)} changes")
        
        return {
            "success": True,
            "version_id": version_id,
            "changes_count": len(diffs),
            "changes": diffs,
        }

    def rollback(self, version_id: str = "", who: str = "boss") -> Dict[str, Any]:
        """Rollback production to a previous version."""
        if not self.versions:
            return {"success": False, "error": "No versions to rollback to."}
        
        if version_id:
            target = None
            for v in self.versions:
                if v["version_id"] == version_id:
                    target = v
                    break
            if not target:
                return {"success": False, "error": f"Version {version_id} not found."}
        else:
            target = self.versions[-1]
        
        self.production = copy.deepcopy(target["content"])
        self.staging = copy.deepcopy(target["content"])
        self._save(self.production_file, self.production)
        self._save(self.staging_file, self.staging)
        
        self._audit("rollback", who, f"to {target['version_id']}")
        
        return {
            "success": True,
            "version_id": target["version_id"],
            "message": f"Rolled back to {target['version_id']}",
        }

    # ─── Asset Management ──────────────────────────────────────────

    def register_asset(self, asset_id: str, url: str, slot: str = "", 
                       filename: str = "", who: str = "boss") -> Dict:
        self.assets[asset_id] = {
            "url": url,
            "slot": slot,
            "filename": filename,
            "uploaded_at": datetime.now().isoformat(),
            "uploaded_by": who,
        }
        self._save(self.assets_file, self.assets)
        self._audit("asset_upload", who, f"{asset_id}: {filename} → {slot}")
        return {"asset_id": asset_id, "url": url}

    def assign_asset(self, slot_path: str, asset_id: str, who: str = "boss") -> Dict:
        asset = self.assets.get(asset_id)
        if not asset:
            return {"success": False, "error": f"Asset {asset_id} not found."}
        
        result = self.set(slot_path, asset["url"], who)
        asset["slot"] = slot_path
        self._save(self.assets_file, self.assets)
        return {"success": True, "slot": slot_path, "url": asset["url"], **result}

    def list_assets(self) -> Dict:
        return self.assets

    # ─── Schema ──────────────────────────────────────────────────

    def generate_schema(self, content: Dict = None) -> Dict:
        """Generate an editable content schema from current content."""
        schema = {}
        data = content or self.production
        self._schema_recursive(data, "", schema)
        self._save(self.schema_file, schema)
        return schema

    def _schema_recursive(self, data: Any, prefix: str, schema: dict):
        if isinstance(data, dict):
            for key, value in data.items():
                path = f"{prefix}.{key}" if prefix else key
                if isinstance(value, dict):
                    self._schema_recursive(value, path, schema)
                elif isinstance(value, list):
                    schema[path] = f"list[{len(value)} items]"
                else:
                    schema[path] = type(value).__name__
        elif isinstance(data, list):
            schema[prefix] = f"list[{len(data)} items]"

    def get_editable_slots(self) -> List[str]:
        """Get all editable content paths."""
        schema = self._load(self.schema_file, {})
        if not schema:
            schema = self.generate_schema()
        return list(schema.keys())

    # ─── Helpers ──────────────────────────────────────────────────

    def _load(self, path: Path, default=None):
        try:
            if path.exists():
                return json.loads(path.read_text())
        except Exception:
            pass
        return default if default is not None else {}

    def _save(self, path: Path, data):
        try:
            path.write_text(json.dumps(data, indent=2, default=str, ensure_ascii=False))
        except Exception as e:
            logger.error(f"Save failed {path}: {e}")

    def _audit(self, event: str, who: str, details: str):
        try:
            log = self._load(self.audit_file, [])
            log.append({"timestamp": datetime.now().isoformat(), "event": event, "who": who, "details": details})
            if len(log) > 500:
                log = log[-500:]
            self._save(self.audit_file, log)
        except Exception:
            pass


class TelegramSiteEditor:
    """
    Telegram-based website content editor.
    Manages project workspaces, content editing, asset management,
    and publishing — all from Telegram.
    """

    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self.data_dir = Path(__file__).parent.parent / 'data' / 'sites'
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.projects_file = self.data_dir / 'projects.json'
        self.projects = self._load(self.projects_file, {})
        self.stores: Dict[str, SiteContentStore] = {}
        
        # Admin allowlist
        self.admin_ids = {"1908231493"}
        
        logger.info(f"✓ Telegram Site Editor initialized ({len(self.projects)} projects)")

    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Route site editor actions."""
        handlers = {
            'site_init_project': self.init_project,
            'site_content_get': self.content_get,
            'site_content_set': self.content_set,
            'site_asset_list': self.asset_list,
            'site_asset_set': self.asset_set,
            'site_preview': self.preview,
            'site_publish': self.publish,
            'site_rollback': self.rollback,
            'site_diff': self.diff,
            'site_status': self.status,
            'site_request_change': self.request_change,
        }
        handler = handlers.get(action_type)
        if handler:
            return handler(params)
        return {"success": False, "error": f"Unknown site action: {action_type}"}

    # ═══════════════════════════════════════════════════════════════════
    #  PROJECT MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════

    def init_project(self, params: Dict) -> Dict[str, Any]:
        """Initialize a project workspace with content schema."""
        project_name = params.get("name", "").strip()
        url = params.get("url", "")
        chat_id = params.get("chat_id", "")
        
        if not project_name:
            return {"success": False, "error": "Project name required."}
        
        # Create content store
        store = self._get_store(project_name)
        
        # Initialize with default content schema
        default_content = {
            "brand": {"name": project_name, "tagline": "Built with JARVIS"},
            "theme": {"primaryColor": "#6366f1", "radius": 8, "font": "Inter"},
            "home": {
                "hero": {
                    "title": f"Welcome to {project_name}",
                    "subtitle": "Your next-generation platform",
                    "ctaText": "Get Started",
                    "ctaHref": "#features",
                    "image": "",
                },
                "features": [
                    {"title": "Fast", "desc": "Lightning performance", "icon": "⚡"},
                    {"title": "Secure", "desc": "Enterprise security", "icon": "🔒"},
                    {"title": "Smart", "desc": "AI-powered insights", "icon": "🧠"},
                ],
                "faq": [],
                "footer": {
                    "email": "",
                    "socials": [],
                },
            },
        }
        
        store.production = default_content
        store.staging = copy.deepcopy(default_content)
        store._save(store.production_file, store.production)
        store._save(store.staging_file, store.staging)
        schema = store.generate_schema()
        
        # Register project
        self.projects[project_name] = {
            "url": url,
            "chat_id": chat_id,
            "created_at": datetime.now().isoformat(),
            "content_version": "v0",
        }
        self._save(self.projects_file, self.projects)
        
        # Build hub message
        editable_slots = list(schema.keys())
        slots_preview = "\n".join([f"  • {s}" for s in editable_slots[:15]])
        
        return {
            "success": True,
            "message": (
                f"📁 Project '{project_name}' initialized!\n\n"
                f"🌐 URL: {url or '(not deployed yet)'}\n"
                f"📝 Editable slots ({len(editable_slots)}):\n{slots_preview}\n\n"
                f"Quick commands:\n"
                f"  /content_get home.hero.title\n"
                f"  /content_set home.hero.title \"New Title\"\n"
                f"  /diff — see changes\n"
                f"  /publish — push to production\n"
                f"  /rollback — undo last publish"
            ),
        }

    def _get_store(self, project_name: str) -> SiteContentStore:
        """Get or create content store for a project."""
        if project_name not in self.stores:
            self.stores[project_name] = SiteContentStore(project_name, self.data_dir)
        return self.stores[project_name]

    def _resolve_project(self, params: Dict) -> Tuple[Optional[SiteContentStore], str]:
        """Resolve project from params or use the most recent one."""
        name = params.get("project", "")
        if not name and len(self.projects) == 1:
            name = list(self.projects.keys())[0]
        elif not name and len(self.projects) > 1:
            return None, f"Multiple projects exist. Specify with project=<name>. Available: {', '.join(self.projects.keys())}"
        elif not name:
            return None, "No projects initialized. Use /init_project <name> first."
        
        if name not in self.projects:
            return None, f"Project '{name}' not found."
        
        return self._get_store(name), name

    # ═══════════════════════════════════════════════════════════════════
    #  CONTENT EDITING
    # ═══════════════════════════════════════════════════════════════════

    def content_get(self, params: Dict) -> Dict[str, Any]:
        """Read a content value."""
        store, name = self._resolve_project(params)
        if not store:
            return {"success": False, "error": name}
        
        path = params.get("path", "")
        if not path:
            return {"success": False, "error": "Path required. e.g., home.hero.title"}
        
        prod_val = store.get(path, "production")
        stag_val = store.get(path, "staging")
        
        msg = f"📖 {name} → {path}\n\n"
        msg += f"  Production: {json.dumps(prod_val, default=str)[:200]}\n"
        if stag_val != prod_val:
            msg += f"  Staging: {json.dumps(stag_val, default=str)[:200]} ← pending\n"
        
        return {"success": True, "message": msg, "value": prod_val}

    def content_set(self, params: Dict) -> Dict[str, Any]:
        """Set a content value in staging."""
        store, name = self._resolve_project(params)
        if not store:
            return {"success": False, "error": name}
        
        path = params.get("path", "")
        value = params.get("value", "")
        who = params.get("who", "boss")
        
        if not path:
            return {"success": False, "error": "Path required."}
        
        # Safety checks
        if self._is_high_risk_change(path, value):
            return {
                "success": False,
                "error": f"⚠️ High-risk change detected ({path}). Use /publish with confirmation.",
                "requires_confirmation": True,
            }
        
        result = store.set(path, value, who)
        return {
            "success": True,
            "message": (
                f"✏️ Staged: {path}\n"
                f"  Old: {result['old_value']}\n"
                f"  New: {value}\n"
                f"Use /diff to review, /publish to go live."
            ),
        }

    def _is_high_risk_change(self, path: str, value: Any) -> bool:
        """Check if a change is high-risk and requires confirmation."""
        high_risk_paths = ['ctaHref', 'pricing', 'legal', 'policy', 'terms']
        for hrp in high_risk_paths:
            if hrp in path.lower():
                return True
        
        # Check for external URLs being added
        if isinstance(value, str) and ('http://' in value or 'https://' in value):
            if 'ctaHref' in path or 'href' in path.lower():
                return True
        
        return False

    # ═══════════════════════════════════════════════════════════════════
    #  PREVIEW / PUBLISH / ROLLBACK
    # ═══════════════════════════════════════════════════════════════════

    def diff(self, params: Dict) -> Dict[str, Any]:
        """Show staging vs production diff."""
        store, name = self._resolve_project(params)
        if not store:
            return {"success": False, "error": name}
        
        diffs = store.get_diff()
        if not diffs:
            return {"success": True, "message": f"📊 {name}: No pending changes (staging = production)."}
        
        lines = [f"📊 {name} — {len(diffs)} pending change(s):\n"]
        for d in diffs[:20]:
            old = str(d.get('production', ''))[:60]
            new = str(d.get('staging', ''))[:60]
            lines.append(f"  {d['path']}:")
            lines.append(f"    - {old}")
            lines.append(f"    + {new}")
        
        if len(diffs) > 20:
            lines.append(f"\n  ... and {len(diffs) - 20} more changes")
        
        lines.append(f"\n/publish to apply | /rollback to undo")
        return {"success": True, "message": "\n".join(lines)}

    def preview(self, params: Dict) -> Dict[str, Any]:
        """Generate preview info."""
        store, name = self._resolve_project(params)
        if not store:
            return {"success": False, "error": name}
        
        diffs = store.get_diff()
        project_info = self.projects.get(name, {})
        url = project_info.get("url", "N/A")
        
        msg_lines = [
            f"🔍 Preview for {name}",
            f"🌐 Production URL: {url}",
            f"📝 Pending changes: {len(diffs)}",
        ]
        
        if diffs:
            msg_lines.append("\nChanges:")
            for d in diffs[:10]:
                msg_lines.append(f"  {d['path']}: {str(d.get('staging', ''))[:50]}")
        
        msg_lines.append("\n/publish to apply these changes")
        return {"success": True, "message": "\n".join(msg_lines)}

    def publish(self, params: Dict) -> Dict[str, Any]:
        """Promote staging to production."""
        store, name = self._resolve_project(params)
        if not store:
            return {"success": False, "error": name}
        
        who = params.get("who", "boss")
        result = store.publish(who)
        
        if not result["success"]:
            return result
        
        # Export production content for the site to consume
        self._export_content_json(name, store)
        
        msg_lines = [
            f"✅ Published {name} — {result['version_id']}",
            f"📝 {result['changes_count']} change(s) applied.",
        ]
        for c in result.get("changes", [])[:5]:
            msg_lines.append(f"  • {c['path']}")
        
        msg_lines.append(f"\n↩️ /rollback {result['version_id']}")
        
        return {
            "success": True,
            "message": "\n".join(msg_lines),
            "version_id": result["version_id"],
        }

    def rollback(self, params: Dict) -> Dict[str, Any]:
        """Rollback to a previous version."""
        store, name = self._resolve_project(params)
        if not store:
            return {"success": False, "error": name}
        
        version_id = params.get("version", "")
        who = params.get("who", "boss")
        result = store.rollback(version_id, who)
        
        if result["success"]:
            self._export_content_json(name, store)
        
        return result

    def _export_content_json(self, project_name: str, store: SiteContentStore):
        """Export production content as a JSON file the site can fetch at runtime."""
        export_dir = self.data_dir / project_name / 'public'
        export_dir.mkdir(exist_ok=True)
        export_file = export_dir / 'content.json'
        
        export_data = {
            "version": store.versions[-1]["version_id"] if store.versions else "v0",
            "updated_at": datetime.now().isoformat(),
            "content": store.production,
        }
        
        try:
            export_file.write_text(json.dumps(export_data, indent=2, default=str, ensure_ascii=False))
            logger.info(f"Exported content.json for {project_name}")
        except Exception as e:
            logger.error(f"Export failed: {e}")

    # ═══════════════════════════════════════════════════════════════════
    #  ASSET MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════

    def asset_list(self, params: Dict) -> Dict[str, Any]:
        """List all assets."""
        store, name = self._resolve_project(params)
        if not store:
            return {"success": False, "error": name}
        
        assets = store.list_assets()
        if not assets:
            return {"success": True, "message": f"📸 {name}: No assets uploaded yet.\nSend an image in this chat to upload."}
        
        lines = [f"📸 {name} — {len(assets)} asset(s):\n"]
        for aid, info in assets.items():
            slot = info.get('slot', 'unassigned')
            lines.append(f"  [{aid}] → {slot}")
            lines.append(f"    URL: {info.get('url', 'N/A')}")
        
        return {"success": True, "message": "\n".join(lines)}

    def asset_set(self, params: Dict) -> Dict[str, Any]:
        """Assign an asset to a content slot."""
        store, name = self._resolve_project(params)
        if not store:
            return {"success": False, "error": name}
        
        slot = params.get("slot", "")
        asset_id = params.get("asset_id", "")
        who = params.get("who", "boss")
        
        if not slot or not asset_id:
            return {"success": False, "error": "Usage: /asset_set <slot_path> <asset_id>"}
        
        result = store.assign_asset(slot, asset_id, who)
        if result.get("success"):
            return {"success": True, "message": f"✅ Asset {asset_id} assigned to {slot}\nURL: {result.get('url')}"}
        return result

    # ═══════════════════════════════════════════════════════════════════
    #  STATUS / INFO
    # ═══════════════════════════════════════════════════════════════════

    def status(self, params: Dict) -> Dict[str, Any]:
        """Show project status."""
        store, name = self._resolve_project(params)
        if not store:
            if len(self.projects) == 0:
                return {"success": True, "message": "No projects initialized. Use /init_project <name>"}
            # List all projects
            lines = ["📁 Projects:\n"]
            for pname, pinfo in self.projects.items():
                lines.append(f"  • {pname} — {pinfo.get('url', 'no URL')}")
            return {"success": True, "message": "\n".join(lines)}
        
        project_info = self.projects.get(name, {})
        diffs = store.get_diff()
        v_count = len(store.versions)
        a_count = len(store.assets)
        
        return {
            "success": True,
            "message": (
                f"📊 Project: {name}\n"
                f"🌐 URL: {project_info.get('url', 'N/A')}\n"
                f"📝 Pending changes: {len(diffs)}\n"
                f"📦 Versions: {v_count}\n"
                f"📸 Assets: {a_count}\n"
                f"⏱️ Created: {project_info.get('created_at', 'N/A')}"
            ),
        }

    def request_change(self, params: Dict) -> Dict[str, Any]:
        """Natural language change request — converts to content_set operations."""
        store, name = self._resolve_project(params)
        if not store:
            return {"success": False, "error": name}
        
        text = params.get("text", "")
        if not text:
            return {"success": False, "error": "Describe what you want to change."}
        
        # Simple NLP parsing for common patterns
        changes = []
        text_lower = text.lower()
        
        if "title" in text_lower or "heading" in text_lower or "headline" in text_lower:
            # Extract quoted text
            import re
            quoted = re.findall(r'"([^"]+)"', text)
            if quoted:
                changes.append(("home.hero.title", quoted[0]))
        
        if "subtitle" in text_lower or "description" in text_lower:
            import re
            quoted = re.findall(r'"([^"]+)"', text)
            if quoted:
                target = quoted[-1] if len(quoted) > 1 else quoted[0]
                changes.append(("home.hero.subtitle", target))
        
        if "cta" in text_lower or "button" in text_lower:
            import re
            quoted = re.findall(r'"([^"]+)"', text)
            if quoted:
                changes.append(("home.hero.ctaText", quoted[0]))
        
        if "tagline" in text_lower:
            import re
            quoted = re.findall(r'"([^"]+)"', text)
            if quoted:
                changes.append(("brand.tagline", quoted[0]))
        
        if "color" in text_lower or "colour" in text_lower:
            import re
            colors = re.findall(r'#[0-9a-fA-F]{3,8}', text)
            if colors:
                changes.append(("theme.primaryColor", colors[0]))
        
        if not changes:
            return {
                "success": True,
                "message": (
                    f"🤔 I couldn't parse that automatically.\n"
                    f"Try being specific:\n"
                    f"  /content_set home.hero.title \"Your New Title\"\n\n"
                    f"Available slots:\n"
                    + "\n".join([f"  • {s}" for s in store.get_editable_slots()[:15]])
                ),
            }
        
        # Apply all parsed changes
        results = []
        for path, value in changes:
            r = store.set(path, value, "boss")
            results.append(f"  ✏️ {path} → {value}")
        
        return {
            "success": True,
            "message": (
                f"📝 Parsed {len(changes)} change(s) from your request:\n"
                + "\n".join(results) +
                f"\n\nUse /diff to review, /publish to go live."
            ),
        }

    # ─── Helpers ──────────────────────────────────────────────────

    def _load(self, path: Path, default=None):
        try:
            if path.exists():
                return json.loads(path.read_text())
        except Exception:
            pass
        return default if default is not None else {}

    def _save(self, path: Path, data):
        try:
            path.write_text(json.dumps(data, indent=2, default=str, ensure_ascii=False))
        except Exception as e:
            logger.error(f"Save error: {e}")
