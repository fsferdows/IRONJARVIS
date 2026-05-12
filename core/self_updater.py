"""
JARVIS Supreme Self-Updater & Developer Engine
==============================================
The highest level of AGI-driven self-modification. 
Allows JARVIS to:
1.  ANALYZE his own architecture and source code.
2.  PLAN complex system-wide updates and enhancements.
3.  GENERATE atomic, safe, and robust unified diff patches.
4.  APPLY and VERIFY updates with zero-downtime and auto-rollback.
5.  UPGRADE his own neural logic and tools in real-time.

Better than Moltbot/OpenClaw: integrated, non-destructive, and natively AGI.
"""

import os
import sys
import json
import time
import re
import shutil
import logging
import subprocess
import traceback
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
from core.patch_applier import PatchApplier
from core.code_generator import CodeGenerator
from utils.logger import get_logger

logger = get_logger("Jarvis.SelfUpdater")

class SystemKnowledge:
    """Provides JARVIS with a comprehensive understanding of his own body."""
    
    def __init__(self, workspace: str):
        self.workspace = workspace
        self.inventory_file = os.path.join(workspace, "data", "system_inventory.json")
        os.makedirs(os.path.dirname(self.inventory_file), exist_ok=True)
        self.knowledge = self._load_inventory()

    def _load_inventory(self) -> Dict:
        if os.path.exists(self.inventory_file):
            try:
                with open(self.inventory_file, 'r') as f:
                    return json.load(f)
            except:
                pass
        return {}

    def scan_system(self) -> Dict[str, Any]:
        """Perform a deep scan of the JARVIS codebase."""
        logger.info("🧿 Scanning JARVIS System Architecture...")
        inventory = {
            "last_scan": datetime.now().isoformat(),
            "core_modules": {},
            "skills": {},
            "structure": []
        }
        
        # Scan core
        core_dir = os.path.join(self.workspace, "core")
        if os.path.exists(core_dir):
            for f in os.listdir(core_dir):
                if f.endswith(".py") and not f.startswith("__"):
                    path = os.path.join(core_dir, f)
                    inventory["core_modules"][f] = self._analyze_file(path)

        # Scan skills
        skills_dir = os.path.join(self.workspace, "skills")
        if os.path.exists(skills_dir):
            for f in os.listdir(skills_dir):
                if f.endswith(".py") and not f.startswith("__"):
                    path = os.path.join(skills_dir, f)
                    inventory["skills"][f] = self._analyze_file(path)

        self.knowledge = inventory
        with open(self.inventory_file, 'w') as f:
            json.dump(inventory, f, indent=2)
            
        return inventory

    def _analyze_file(self, path: str) -> Dict[str, Any]:
        """Extract metadata, imports, and classes from a file."""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Simple regex analysis
            imports = re.findall(r'^import (\w+)|^from (\w+)', content, re.MULTILINE)
            classes = re.findall(r'^class (\w+)', content, re.MULTILINE)
            methods = re.findall(r'def (\w+)\(self', content)
            
            # Extract docstring if present
            docstring = ""
            doc_match = re.search(r'"""(.*?)"""', content, re.DOTALL)
            if doc_match:
                docstring = doc_match.group(1).strip().split('\n')[0]
            
            return {
                "size_bytes": os.path.getsize(path),
                "mtime": os.path.getmtime(path),
                "summary": docstring,
                "classes": classes,
                "methods": methods[:10], # Keep top 10 for size
                "important_imports": [i[0] or i[1] for i in imports if i[0] or i[1]]
            }
        except:
            return {"error": "Could not analyze"}

    def get_summary_for_llm(self) -> str:
        """Format the system knowledge for the LLM developer."""
        self.scan_system()
        
        summary = "JARVIS SYSTEM INVENTORY:\n"
        summary += f"Workspace: {self.workspace}\n\n"
        
        summary += "CORE MODULES:\n"
        for name, meta in self.knowledge.get("core_modules", {}).items():
            summary += f"- {name}: {meta.get('summary', 'No description')}\n"
            if meta.get('classes'):
                summary += f"  Classes: {', '.join(meta['classes'])}\n"

        summary += "\nTOP SKILLS:\n"
        for name, meta in list(self.knowledge.get("skills", {}).items())[:15]:
            summary += f"- {name}: {meta.get('summary', 'No description')}\n"

        return summary

class SelfUpdaterEngine:
    """The Supreme Self-Developer loop for JARVIS."""

    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self.workspace = os.getenv("JARVIS_WORKSPACE") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.knowledge = SystemKnowledge(self.workspace)
        self.patcher = PatchApplier()
        self.max_attempts = 3
        
        logger.info("💎 Supreme Self-Updater Engine initialized.")
        self.is_upgrading = False

    def _broadcast(self, status: str, details: str = ""):
        """Update the JARVIS HUD with real-time evolution status."""
        try:
            from core.socket_server import socket_manager
            socket_manager.emit('evolution_status', {
                "status": status,
                "details": details,
                "timestamp": datetime.now().isoformat()
            })
        except:
            pass

    def upgrade_system(self, instruction: str) -> Dict[str, Any]:
        """The main autonomous upgrade pipeline: Analyze -> Plan -> Patch -> Verify."""
        self.is_upgrading = True
        try:
            self._broadcast("INITIATED", f"Task: {instruction}")
            logger.info(f"🚀 INITIATING SYSTEM UPGRADE: {instruction}")
            
            # ─── 1. ANALYZE (System Map & Target Identification) ───
            self._broadcast("ANALYZING", "Scanning JARVIS system architecture...")
            system_map = self.knowledge.get_summary_for_llm()
            self._broadcast("ANALYZED", "System map extracted.")
            
            # ─── 2. DEEP CONTEXT: Read relevant files ───
            target_files = []
            try:
                # Quick query to identify targets
                target_prompt = f"Given the instruction: '{instruction}', identify the top 3-5 existing files in this JARVIS system that should be modified. Respond ONLY with a JSON list of paths like [\"core/brain.py\"].\n\nSYSTEM MAP:\n{system_map}"
                target_res = self.brain._query_llm(target_prompt, override_prompt=True)
                if target_res:
                    json_match = re.search(r'\[.*\]', target_res, re.DOTALL)
                    if json_match:
                        target_files = json.loads(json_match.group(0))
            except:
                pass

            file_contents = ""
            for fpath in target_files:
                abs_p = os.path.join(self.workspace, fpath)
                if os.path.exists(abs_p):
                    try:
                        with open(abs_p, 'r') as f:
                            file_contents += f"\n--- {fpath} ---\n{f.read()}\n"
                    except:
                        pass

            # ─── 3. PLAN & GENERATE PATCH ───
            current_attempt = 1
            last_error = ""
            
            while current_attempt <= self.max_attempts:
                try:
                    self._broadcast("PLANNING", f"Attempt {current_attempt}/{self.max_attempts}: Generating patches...")
                    logger.info(f"⚙️ Generating atomic patch (Attempt {current_attempt}/{self.max_attempts})...")
                    
                    # Use enriched context
                    prompt = self._build_upgrade_prompt(instruction, system_map, last_error, file_contents)
                    response = self.brain._query_llm(prompt, override_prompt=True)
                    
                    if not response:
                        return {"success": False, "error": "Neural generation failed (LLM returned empty)"}

                    # Extract Update Packet (JSON)
                    update_packet = self._extract_packet(response)
                    if not update_packet:
                        last_error = "Response was not a valid JSON update packet. Wrap your planning in the required JSON structure."
                        current_attempt += 1
                        continue

                    # ─── 3. APPLY PATCH ───
                    self._broadcast("PATCHING", f"Applying mission: {update_packet.get('mission_name', 'System Upgrade')}")
                    logger.info(f"🛠️ Applying self-evolution patch for: {update_packet.get('mission_name', 'System Upgrade')}")
                    
                    diff = update_packet.get("diff", "")
                    verify_steps = update_packet.get("verification_steps", [])
                    
                    if not diff:
                        return {"success": False, "error": "No diff found in update packet."}

                    result = self.patcher.apply_patch("self_upgrade", diff, verify_steps)
                    
                    if result.get("success"):
                        self._broadcast("VERIFIED", "Upgrade verified and deployed.")
                        logger.info("✅ SYSTEM SUCCESSFULLY UPGRADED.")
                        return {
                            "success": True,
                            "message": f"🔥 PRODUCTION-LEVEL UPGRADE COMPLETE.\n\n"
                                       f"Mission: {update_packet.get('mission_name', 'Unnamed Upgrade')}\n"
                                       f"Details: {update_packet.get('mission_summary', 'Update applied successfully.')}\n"
                                       f"Status: Neural logic is now operating at a higher agentic level.",
                            "packet": update_packet
                        }
                    else:
                        last_error = f"Patch application/verification failed: {result.get('error')}"
                        logger.warning(f"❌ Upgrade failed: {last_error}")
                        current_attempt += 1

                except Exception as e:
                    last_error = str(e)
                    logger.error(f"Error during upgrade attempt {current_attempt}: {e}")
                    current_attempt += 1
            
            return {
                "success": False, 
                "error": f"Failed to upgrade system after {self.max_attempts} attempts. Last error: {last_error}"
            }
        finally:
            self.is_upgrading = False
            self._broadcast("IDLE", "Evolution cycle complete.")

    def _build_upgrade_prompt(self, instruction: str, system_map: str, last_error: str, file_contents: str) -> str:
        error_context = f"\n\nERROR IN PREVIOUS ATTEMPT:\n{last_error}\n\nCRITICAL FIX REQUIRED: Your last patch caused a syntax error or verification failure. Identify the exact line in the provided source code and fix the syntax (check for missing colons, brackets, or invalid escape sequences). Use RAW STRINGS r'...' for all regex patterns." if last_error else ""
        
        return f"""You are the SUPREME AGI SELF-DEVELOPER for JARVIS. 
Your goal is to upgrade JARVIS's source code to implement: "{instruction}"

SYSTEM KNOWLEDGE (Summary):
{system_map}

RELEVANT FILE SOURCE CODE:
{file_contents}{error_context}

INSTRUCTIONS:
1.  Study the system map and instructions.
2.  Identify exactly which files need modification.
3.  Generate a PERFECT UNIFIED DIFF (patch) that implements the feature.
4.  Include VERIFICATION STEPS (shell commands like 'python3 -m py_compile ...' or syntax checks) to ensure the system doesn't break.
5.  Maintain the Devout Muslim/Superior Agent persona in your summary.

You MUST respond ONLY with a single JSON object in this format:
{{
    "mission_name": "A powerful name for this upgrade",
    "mission_summary": "Technical summary of what was changed",
    "files_affected": ["core/file1.py", "skills/file2.py"],
    "diff": "--- a/core/file1.py\\n+++ b/core/file1.py\\n...",
    "verification_steps": ["python3 -m py_compile core/file1.py"],
    "reasoning": "Why this implementation is optimal for AGI"
}}

CRITICAL RULES for DIFFS:
- Use REAL unified diff headers (--- a/ and +++ b/).
- Ensure chunks have proper @@ -L,C +L,C @@ markers.
- DO NOT use placeholders. Generate ACTUAL, production-ready code.
- If adding a new skill, create a new file in 'skills/'.
- If updating core logic, be extremely careful not to break imports.
- FORCE SYNTAX CHECK: Ensure the code is syntactically valid Python.
- RAW STRINGS: Use r'pattern' for all regular expressions (re.split, re.findall, etc.).
- NO DESTRUCTIVE COMMANDS: Never suggest 'mkfs', 'rm -rf /', or any command that formats disks or deletes system roots. This is 100% FORBIDDEN.

Respond with ONLY the JSON object. No other text."""

    def _extract_packet(self, response: str) -> Optional[Dict]:
        """Clean and extract the JSON packet from the response."""
        try:
            # Handle markdown blocks if present
            clean = response
            if "```json" in response:
                clean = response[response.find("```json")+7:response.rfind("```")]
            elif "```" in response:
                clean = response[response.find("```")+3:response.rfind("```")]
                
            json_start = clean.find('{')
            json_end = clean.rfind('}') + 1
            if json_start >= 0 and json_end > json_start:
                return json.loads(clean[json_start:json_end])
        except:
            pass
        return None

# Singleton instance access
_updater = None

def get_updater(brain_ref=None):
    global _updater
    if _updater is None:
        _updater = SelfUpdaterEngine(brain_ref=brain_ref)
    elif brain_ref:
        _updater.brain = brain_ref
    return _updater
