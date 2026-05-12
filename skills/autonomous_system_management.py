import os
import subprocess
import logging
import json

class AutonomousSystemManagementSkill:
    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self.logger = logging.getLogger(__name__)

    def execute(self, action_type: str, params: dict) -> dict:
        try:
            if action_type == "restart_service":
                service_name = params.get("service_name")
                if service_name:
                    self.logger.info(f"Restarting service {service_name}")
                    subprocess.run(f"systemctl restart {service_name}", shell=True, check=True)
                    return {"success": True, "message": f"Service {service_name} restarted successfully"}
                else:
                    return {"success": False, "error": "Service name is required"}
            elif action_type == "update_package":
                package_name = params.get("package_name")
                if package_name:
                    self.logger.info(f"Updating package {package_name}")
                    subprocess.run(f"apt update && apt install -y {package_name}", shell=True, check=True)
                    return {"success": True, "message": f"Package {package_name} updated successfully"}
                else:
                    return {"success": False, "error": "Package name is required"}
            elif action_type == "check_disk_space":
                self.logger.info("Checking disk space")
                disk_space = subprocess.run("df -h", shell=True, stdout=subprocess.PIPE, check=True)
                return {"success": True, "message": disk_space.stdout.decode("utf-8")}
            else:
                return {"success": False, "error": "Invalid action type"}
        except subprocess.CalledProcessError as e:
            return {"success": False, "error": f"Command failed with return code {e.returncode}"}
        except Exception as e:
            return {"success": False, "error": str(e)}