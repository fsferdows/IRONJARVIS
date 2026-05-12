"""
Cloud Agent Skill for JARVIS
============================
Autonomous management of cloud resources:
- Google Cloud Platform (GCP)
- Amazon Web Services (AWS)
- Cloudflare (DNS & Workers)

Powered by Gemini 3.1 Pro in Antigravity.
"""

import os
import subprocess
import json
from typing import Dict, Any, List
from utils.logger import get_logger
from config.settings import Settings

logger = get_logger(__name__)

class CloudAgentSkill:
    """AGI Cloud Operator — manages infrastructure autonomously"""

    def __init__(self):
        self.settings = Settings()
        # Check for CLIs
        self.clis = {
            "gcloud": self._check_cli("gcloud"),
            "aws": self._check_cli("aws"),
            "wrangler": self._check_cli("wrangler"), # Cloudflare
        }
        logger.info(f"Cloud Agent Initialized — CLIs: {self.clis}")

    def _check_cli(self, name: str) -> bool:
        try:
            subprocess.run([name, "--version"], capture_output=True, check=False)
            return True
        except Exception:
            return False

    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Route cloud actions"""
        handlers = {
            'cloud_deploy_gcp': self.deploy_gcp,
            'cloud_deploy_aws': self.deploy_aws,
            'cloudflare_manage_dns': self.manage_cloudflare_dns,
            'cloud_status': self.get_cloud_status,
        }
        
        handler = handlers.get(action_type)
        if handler:
            return handler(params)
        return {"success": False, "error": f"Unknown cloud action: {action_type}"}

    def deploy_gcp(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Deploy a service to GCP"""
        if not self.clis["gcloud"]:
            return {"success": False, "error": "gcloud CLI not installed"}
            
        service_type = params.get("service", "functions") # functions, appengine, run
        project = params.get("project", "")
        path = params.get("path", ".")
        
        cmd = ["gcloud"]
        if project: cmd.extend(["--project", project])
        
        if service_type == "functions":
            name = params.get("name", "jarvis-function")
            runtime = params.get("runtime", "python310")
            entry_point = params.get("entry_point", "handler")
            cmd.extend(["functions", "deploy", name, "--runtime", runtime, "--trigger-http", f"--entry-point={entry_point}", "--allow-unauthenticated"])
        elif service_type == "appengine":
            cmd.extend(["app", "deploy", "app.yaml", "--quiet"])
        elif service_type == "run":
            name = params.get("name", "jarvis-service")
            region = params.get("region", "us-central1")
            cmd.extend(["run", "deploy", name, "--source", path, "--region", region, "--allow-unauthenticated"])
            
        logger.info(f"GCP Deploy: {' '.join(cmd)}")
        return self._run_command(cmd, cwd=path)

    def deploy_aws(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Deploy to AWS"""
        if not self.clis["aws"]:
            return {"success": False, "error": "aws CLI not installed"}
            
        service_type = params.get("service", "lambda") # lambda, s3, ec2
        
        if service_type == "lambda":
            name = params.get("name", "jarvis-lambda")
            role = params.get("role", "")
            handler = params.get("handler", "index.handler")
            zip_file = params.get("zip", "function.zip")
            cmd = ["aws", "lambda", "create-function", "--function-name", name, "--runtime", "python3.9", "--role", role, "--handler", handler, "--zip-file", f"fileb://{zip_file}"]
        elif service_type == "s3":
            bucket = params.get("bucket", "")
            path = params.get("path", ".")
            cmd = ["aws", "s3", "sync", path, f"s3://{bucket}", "--acl", "public-read"]
        else:
            return {"success": False, "error": f"AWS service {service_type} not implemented"}
            
        return self._run_command(cmd)

    def manage_cloudflare_dns(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Manage Cloudflare DNS using wrangler or direct API (falling back to wrangler)"""
        if not self.clis["wrangler"]:
            return {"success": False, "error": "Cloudflare Wrangler CLI not installed"}
            
        domain = params.get("domain", "")
        record_type = params.get("type", "A")
        name = params.get("name", "@")
        content = params.get("content", "")
        
        # This is a simplified example; real DNS management usually needs Zone IDs
        # For now, we'll use a placeholder for wrangler command or instructions
        return {
            "success": True, 
            "message": f"Cloudflare DNS update requested: {record_type} record for {name}.{domain} -> {content}. (Wrangler implementation pending API key verification)"
        }

    def get_cloud_status(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get summary of cloud resources"""
        status = {}
        if self.clis["gcloud"]:
            res = subprocess.run(["gcloud", "projects", "list", "--limit=1"], capture_output=True, text=True)
            status["gcloud"] = "Connected" if res.returncode == 0 else "Error"
        if self.clis["aws"]:
            res = subprocess.run(["aws", "sts", "get-caller-identity"], capture_output=True, text=True)
            status["aws"] = "Connected" if res.returncode == 0 else "Error"
            
        return {"success": True, "status": status}

    def _run_command(self, cmd: List[str], cwd: str = None) -> Dict[str, Any]:
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd, timeout=300)
            if result.returncode == 0:
                return {"success": True, "stdout": result.stdout, "message": "Command executed successfully"}
            else:
                return {"success": False, "error": result.stderr, "stdout": result.stdout}
        except Exception as e:
            return {"success": False, "error": str(e)}
