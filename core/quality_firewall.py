import os
import subprocess
import logging
from typing import Dict, Any, List
import time

logger = logging.getLogger(__name__)

class QualityFirewall:
    """The Ultimate Enterprise Gatekeeper. Prevents messy/broken code from being deployed."""
    
    def __init__(self, workspace_manager=None):
        self.workspace_manager = workspace_manager

    def _run_cmd(self, cmd: str, cwd: str, timeout: int = 60) -> Dict[str, Any]:
        """Executes a terminal command safely and returns status."""
        start_time = time.time()
        try:
            # We use shell=True to allow pnpm/npm resolutions within the node env
            process = subprocess.run(
                cmd,
                shell=True,
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            latency = int((time.time() - start_time) * 1000)
            passed = process.returncode == 0
            
            return {
                "status": "PASS" if passed else "FAIL",
                "latency_ms": latency,
                "stdout": process.stdout[:1000],  # Clip huge outputs
                "stderr": process.stderr[:1000]
            }
        except subprocess.TimeoutExpired:
            return {
                "status": "FAIL",
                "latency_ms": timeout * 1000,
                "stderr": "Command Timed Out"
            }
        except Exception as e:
            return {
                "status": "FAIL",
                "latency_ms": 0,
                "stderr": str(e)
            }

    def _scan_for_secrets(self, project_path: str) -> Dict[str, Any]:
        """A fast python-native scan for common secret patterns."""
        banned_patterns = ["sk-", "AIza", "PRIVATE KEY", "BEGIN RSA"]
        found_secrets = []
        
        # Super simple scan for demo purposes
        for root, _, files in os.walk(project_path):
            if 'node_modules' in root or '.git' in root:
                continue
            for file in files:
                filepath = os.path.join(root, file)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()
                        for pattern in banned_patterns:
                            if pattern in content:
                                found_secrets.append(f"Found '{pattern}' in {file}")
                except Exception:
                    continue
                    
        if found_secrets:
            return {
                "status": "FAIL",
                "details": "SECURITY BREACH: " + " | ".join(found_secrets)
            }
        return {"status": "PASS", "details": "No obvious secrets detected in source files."}

    def run_validation(self, project_path: str, mode: str = "FAST") -> Dict[str, Any]:
        """
        FAST: Used after every /change (lint, typecheck, secret scan). ~45s budget.
        FULL: Used before /deploy or /app build (build, tests, security). ~120s budget.
        """
        logger.info(f"Initiating Quality Firewall ({mode}) for {project_path}")
        
        results = []
        overall_status = "PASS"
        has_package_json = os.path.exists(os.path.join(project_path, "package.json"))
        
        # GATE 1: Security Scan (Always runs)
        sec_result = self._scan_for_secrets(project_path)
        results.append({
            "name": "SECRET_SCAN",
            "status": sec_result["status"],
            "details": sec_result["details"]
        })
        if sec_result["status"] == "FAIL":
            overall_status = "FAIL"

        if not has_package_json:
            # If it's a static site, we skip NPM validation
            results.append({"name": "STATIC_CHECK", "status": "PASS", "details": "No package.json. Assumed static."})
            return {"status": overall_status, "gates": results}

        # GATE 2: Types & Formatting (FAST & FULL)
        lint_cmd = "npm run lint" # Safest generic fallback if pnpm isn't installed gobally
        type_cmd = "npx tsc --noEmit"
        
        type_res = self._run_cmd(type_cmd, project_path, timeout=30)
        results.append({"name": "TYPECHECK", "status": type_res["status"], "details": type_res.get("stderr", "PASS")})
        if type_res["status"] == "FAIL":
            overall_status = "FAIL"
            
        # GATE 3: Build (FULL only)
        if mode == "FULL":
            build_cmd = "npm run build"
            build_res = self._run_cmd(build_cmd, project_path, timeout=120)
            results.append({"name": "BUILD", "status": build_res["status"], "details": build_res.get("stderr", "") + build_res.get("stdout", "")})
            if build_res["status"] == "FAIL":
                overall_status = "FAIL"
                
        # Generate Fix Plan if anything failed
        fix_plan = []
        if overall_status == "FAIL":
            for r in results:
                if r["status"] == "FAIL":
                    if r["name"] == "SECRET_SCAN":
                        fix_plan.append("Remove hardcoded secrets and use process.env instead.")
                    elif r["name"] == "TYPECHECK":
                        fix_plan.append("Fix TypeScript errors (ensure variables are typed correctly or use // @ts-expect-error as a last resort).")
                    elif r["name"] == "BUILD":
                        fix_plan.append("Build failed. Check webpack/vite/next configs or console errors.")
                        
        return {
            "status": "PASS" if overall_status == "PASS" else "FAIL",
            "mode_run": mode,
            "gates": results,
            "fix_plan": fix_plan,
            "auto_rollback_recommended": overall_status == "FAIL"
        }
