"""
Safe Patch Applier for JARVIS Agentic Dev Loop
Applies unified diffs via Git (preferred) or Patch, runs validations, and auto-restores backups on failure.
"""
import os
import re
import time
import shutil
import subprocess
import shlex
from utils.logger import get_logger

logger = get_logger(__name__)
class PatchApplier:
    def __init__(self):
        # Auto-detect Workspace root dynamically
        self.workspace = os.getenv("JARVIS_WORKSPACE") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.forbidden_patterns = [r"rm\s+-rf\s+/", r"mkfs", r"chmod\s+-R\s+777\s+/"]

    def _sanitize(self, text):
        """Redact Telegram token and sensitive material from patch logs"""
        token = os.getenv("TELEGRAM_BOT_TOKEN")
        res = str(text)
        if token:
            res = res.replace(token, "[REDACTED_BOT_TOKEN]")
        return res

    def _broadcast(self, status: str, details: str = ""):
        """Update the JARVIS HUD with current patching progress."""
        try:
            from core.socket_server import socket_manager
            from datetime import datetime
            socket_manager.emit('evolution_status', {
                "status": status,
                "details": details,
                "timestamp": datetime.now().isoformat()
            })
        except:
            pass

    def _verify_git(self):
        try:
            res = subprocess.run(["git", "--version"], cwd=self.workspace, capture_output=True, text=True, timeout=5)
            return res.returncode == 0
        except Exception:
            return False

    def apply_patch(self, task_id, diff_content, verification_steps=None) -> dict:
        """Apply a patch, verify, and auto-rollback if anything fails"""
        self._broadcast("SANITY_CHECK", "Analyzing patch safety and patterns...")
        logger.info(f"Attempting to apply patch for task {task_id}")
        
        # 1. Destructive pattern checks
        for pattern in self.forbidden_patterns:
            if re.search(pattern, diff_content):
                return {"success": False, "error": f"Rejected: Patch contains forbidden pattern '{pattern}'"}
        
        patch_file = os.path.join(self.workspace, f".tmp_patch_{task_id}.diff")
        with open(patch_file, 'w') as f:
            f.write(diff_content)
            
        # Extract modified files for isolation backup
        files_to_patch = []
        for line in diff_content.splitlines():
            if line.startswith("--- a/") or line.startswith("--- "):
                fname = line.split("--- ")[1].strip().split("\t")[0]
                if fname.startswith("a/"):
                    fname = fname[2:]
                elif fname.startswith("b/"):
                    fname = fname[2:]
                if fname != "/dev/null" and fname not in files_to_patch:
                    files_to_patch.append(fname)
            elif line.startswith("+++ b/") or line.startswith("+++ "):
                fname = line.split("+++ ")[1].strip().split("\t")[0]
                if fname.startswith("b/"):
                    fname = fname[2:]
                elif fname.startswith("a/"):
                    fname = fname[2:]
                if fname != "/dev/null" and fname not in files_to_patch:
                    files_to_patch.append(fname)
                    
        backups = {}
        try:
            # 2. Backup File Architectures
            for fpath in files_to_patch:
                abs_path = os.path.join(self.workspace, fpath)
                if os.path.exists(abs_path):
                    bak_path = f"{abs_path}.{int(time.time())}.bak"
                    shutil.copy2(abs_path, bak_path)
                    backups[abs_path] = bak_path
            
            self._broadcast("ISOLATION", f"Backed up {len(backups)} system files.")

            # 3. Apply Patch Safely (Prefer Git -> patch fallback)
            apply_res = None
            if self._verify_git() and os.path.exists(os.path.join(self.workspace, ".git")):
                self._broadcast("PATCH_CMD", "Applying patch via Git isolation...")
                apply_check = subprocess.run(["git", "apply", "--check", patch_file], cwd=self.workspace, capture_output=True, text=True)
                if apply_check.returncode == 0:
                    apply_res = subprocess.run(["git", "apply", patch_file], cwd=self.workspace, capture_output=True, text=True)
                else:
                    self._broadcast("PATCH_FALLBACK", "Git conflict detected. Falling back to GNU Patch...")
                    # Fallback to patch if git check fails
                    apply_res = subprocess.run(["patch", "-p1", "-i", patch_file], cwd=self.workspace, capture_output=True, text=True)
            else:
                self._broadcast("PATCH_CMD", "Applying patch via GNU Patch...")
                apply_res = subprocess.run(["patch", "-p1", "-i", patch_file], cwd=self.workspace, capture_output=True, text=True)
            
            if apply_res.returncode != 0:
                # Fallback to patch -p0
                apply_res_2 = subprocess.run(["patch", "-p0", "-i", patch_file], cwd=self.workspace, capture_output=True, text=True)
                if apply_res_2.returncode != 0:
                    self._rollback(backups)
                    return {"success": False, "error": f"Patch application failed:\n{self._sanitize(apply_res.stderr)}\n{self._sanitize(apply_res_2.stderr)}"}
            
            # 4. Independent Verification Check
            if verification_steps and isinstance(verification_steps, list):
                for cmd in verification_steps:
                    self._broadcast("VERIFYING", f"Executing: {cmd}")
                    logger.info(f"Running verification: {cmd}")
                    # Safe execution: no shell=True. Use shlex.
                    cmd_args = shlex.split(cmd)
                    verify_res = subprocess.run(cmd_args, cwd=self.workspace, capture_output=True, text=True, timeout=60, env=dict(os.environ, PYTHONUNBUFFERED="1"))
                    if verify_res.returncode != 0:
                        self._rollback(backups)
                        return {"success": False, "error": f"Verification failed on '{cmd}'! Rolled back.\n{self._sanitize(verify_res.stderr)}\n{self._sanitize(verify_res.stdout)}"}
            
            return {"success": True, "message": f"✅ Patch {task_id} logically applied and explicitly verified."}
            
        except Exception as e:
            self._rollback(backups)
            return {"success": False, "error": f"Critical Error in applying: {self._sanitize(e)}"}
        finally:
            if os.path.exists(patch_file):
                os.remove(patch_file)

    def _rollback(self, backups):
        """Restore workspace to pre-patch state"""
        for orig, bak in backups.items():
            if os.path.exists(bak):
                shutil.copy2(bak, orig)
                logger.info(f"System Rolled Back: Restored {orig}")
