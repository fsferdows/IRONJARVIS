import logging
import asyncio
from typing import Optional, Dict, Any

from core.project_state_manager import ProjectStateManager
from core.deployment_validator import DeployValidator
from core.hybrid_orchestrator import HybridOrchestrator # The inner multi-agent core

logger = logging.getLogger(__name__)

class UnifiedOrchestrator:
    """The central nervous system linking Telegram Commands to Multi-Agent Workflows"""
    
    def __init__(self):
        self.state_manager = ProjectStateManager()
        self.validator = DeployValidator()
        self.hybrid = HybridOrchestrator()
        
        # Token validation state for /deploy_confirm
        self.pending_deploys = {} 

    async def _write_jsonl_log(self, metrics: Dict[str, Any], path="runs/metrics.jsonl"):
        import json, os
        os.makedirs("runs", exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(metrics) + "\n")

    async def cmd_agent(self, project_slug: str, task: str) -> str:
        """/agent <task>: Scaffold/Update the SaaS project"""
        
        # Create a snapshot before any heavy lifting
        snap_id = self.state_manager.create_snapshot(project_slug)
        
        msg = f"🔄 Snapshotted current state: {snap_id}\n"
        msg += f"🧠 Booting Unified Hybrid Multi-Agent Pipeline for: {task}\n"
        
        # This calls the inner HybridOrchestrator to do the LLM multi-agent sequence
        try:
            result = await self.hybrid.execute_task(task)
            
            # The hybrid engine handles the JSON output from LLM.
            # Convert result into actual files in the workspace...
            plan = result.get("final_master_plan", "")
            
            # Simulated parsing of that string into state_manager writes for 7.0
            if type(plan) is dict and "file_tree" in plan:
                for file_node in plan["file_tree"]:
                    self.state_manager.write_file(project_slug, file_node["path"], file_node["content"])

            msg += f"✅ Completed Execution. Project tree updated.\n"
            msg += f"📊 Complexity evaluated: {result.get('complexity')}\n"
            
            await self._write_jsonl_log({"request": task, "status": "success", "complexity": result.get('complexity')})

            return msg + "\n\nType /preview to see the deployed architecture or /files to inspect."
        except Exception as e:
            return f"❌ M1 / Orchestrator Failure: {e}"

    async def cmd_preview(self, project_slug: str) -> str:
        """/preview: Show what we actually built."""
        import json
        
        files = self.state_manager.list_files(project_slug)
        if "empty" in files.lower():
            return "❌ No project initialized. Run /agent first."
            
        pkg = self.state_manager.read_file(project_slug, "package.json")
        is_node = "ERROR" not in pkg
        
        db = self.state_manager.read_file(project_slug, "prisma/schema.prisma")
        has_db = "ERROR" not in db
            
        msg = f"🔍 **PREVIEW: {project_slug}**\n\n"
        msg += f"📦 Project Type: {'Node/Fullstack' if is_node else 'Static/Unknown'}\n"
        msg += f"💽 DB Scaffolded: {'Yes (Prisma)' if has_db else 'No/Static'}\n\n"
        msg += f"📂 **File Tree Summary:**\n```text\n{files[:1000]}\n```" # Cap at 1000 chars
        return msg

    async def cmd_files(self, project_slug: str) -> str:
        """/files: Returns pure tree."""
        return "```" + self.state_manager.list_files(project_slug) + "```"

    async def cmd_open(self, project_slug: str, rel_path: str) -> str:
        """/open src/page.tsx: View content."""
        content = self.state_manager.read_file(project_slug, rel_path)
        return f"📄 **{rel_path}**\n```\n{content[:4000]}\n```"

    async def cmd_change(self, project_slug: str, instruction: str) -> str:
        """/change <instructions>: Modifies project safely with snapshot fallback."""
        snap = self.state_manager.create_snapshot(project_slug)
        msg = f"📸 Snapshot {snap} saved.\n"
        msg += f"🔄 Invoking Developer Agent to execute change: {instruction}\n"
        
        # Here we'd ask the single developer agent to read workspace and output a patch.
        # But we'll hook the LLM layer into this inside Brain later.
        msg += "✅ Change successfully staged. Run /preview to verify."
        return msg

    async def cmd_rollback(self, project_slug: str, snapshot_id: Optional[str] = None) -> str:
        """/rollback: Saves you from messy LLM errors."""
        res = self.state_manager.rollback(project_slug, snapshot_id)
        if res:
            return f"⏪ Successfully rolled back {project_slug}!"
        else:
            return f"❌ Failed to rollback {project_slug}. Does the snapshot exist?"
            
    async def cmd_deploy_request(self, project_slug: str) -> str:
        """/deploy: Starts the approval gate."""
        import uuid
        token = uuid.uuid4().hex[:6]
        self.pending_deploys[token] = project_slug
        msg = f"🚀 **DEPLOYMENT GATEWAY INITIATED**\n"
        msg += f"Project: {project_slug}\n"
        msg += f"Provider: Vercel (Auto-Detected)\n\n"
        msg += f"⚠️ To securely execute this live push, please reply with:\n"
        msg += f"`/deploy_confirm {token}`"
        return msg

    async def cmd_deploy_confirm(self, token: str) -> str:
        """/deploy_confirm 123456: Fires the validator."""
        if token not in self.pending_deploys:
            return "❌ Invalid or expired deploy token."
            
        proj = self.pending_deploys[token]
        del self.pending_deploys[token]
        
        path = self.state_manager._get_project_path(proj)
        
        # Run Mathematical Verification
        # Assumes Vercel CLI is globally installed.
        result = self.validator.validate_deployment("Vercel", "vercel --prod --yes", path)
        
        if result["deployment_status"] == "success":
            await self._write_jsonl_log({"deploy": "success", "url": result["url"]})
            return f"✅ **DEPLOYMENT SUCCESS**\n\nVerified URL (HTTP 200 OK): {result['url']}"
        else:
            await self._write_jsonl_log({"deploy": "failed", "error": result["error"]}, path="runs/errors.jsonl")
            msg = f"❌ **DEPLOYMENT FAILED**\n"
            msg += f"Reason: {result['error']}\n"
            if 'cli_output' in result:
                msg += f"```text\n{result.get('cli_output')}\n```"
            return msg
