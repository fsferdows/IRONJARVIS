import subprocess
import logging
import json
import os

class SelfHealingProtocolSkill:
    def __init__(self, brain_ref=None):
        self.brain_ref = brain_ref
        self.logger = logging.getLogger(__name__)

    def execute(self, action_type: str, params: dict) -> dict:
        try:
            if action_type == "diagnose":
                return self.diagnose(params)
            elif action_type == "repair":
                return self.repair(params)
            elif action_type == "restart":
                return self.restart(params)
            else:
                self.logger.error(f"Unknown action type: {action_type}")
                return {"status": "error", "message": "Unknown action type"}
        except Exception as e:
            self.logger.error(f"Error executing action: {str(e)}")
            return {"status": "error", "message": str(e)}

    def diagnose(self, params: dict) -> dict:
        try:
            # Diagnose the system
            diagnose_result = {}
            # Check CPU usage
            cpu_usage = self.get_cpu_usage()
            diagnose_result["cpu_usage"] = cpu_usage
            # Check memory usage
            memory_usage = self.get_memory_usage()
            diagnose_result["memory_usage"] = memory_usage
            # Check disk usage
            disk_usage = self.get_disk_usage()
            diagnose_result["disk_usage"] = disk_usage
            return {"status": "success", "diagnose_result": diagnose_result}
        except Exception as e:
            self.logger.error(f"Error diagnosing system: {str(e)}")
            return {"status": "error", "message": str(e)}

    def repair(self, params: dict) -> dict:
        try:
            # Repair the system
            repair_result = {}
            # Restart services
            if "services" in params:
                for service in params["services"]:
                    self.restart_service(service)
                    repair_result[service] = "restarted"
            # Clear cache
            if "clear_cache" in params and params["clear_cache"]:
                self.clear_cache()
                repair_result["cache"] = "cleared"
            return {"status": "success", "repair_result": repair_result}
        except Exception as e:
            self.logger.error(f"Error repairing system: {str(e)}")
            return {"status": "error", "message": str(e)}

    def restart(self, params: dict) -> dict:
        try:
            # Restart the system
            self.restart_system()
            return {"status": "success", "message": "System restarted"}
        except Exception as e:
            self.logger.error(f"Error restarting system: {str(e)}")
            return {"status": "error", "message": str(e)}

    def get_cpu_usage(self) -> float:
        try:
            # Get CPU usage
            cpu_usage = subprocess.check_output(["top", "-bn1", "-p", "1"]).decode("utf-8")
            cpu_usage = float(cpu_usage.split("\n")[2].split()[8])
            return cpu_usage
        except Exception as e:
            self.logger.error(f"Error getting CPU usage: {str(e)}")
            return 0.0

    def get_memory_usage(self) -> float:
        try:
            # Get memory usage
            memory_usage = subprocess.check_output(["free", "-m"]).decode("utf-8")
            memory_usage = float(memory_usage.split("\n")[1].split()[2]) / float(memory_usage.split("\n")[1].split()[1]) * 100
            return memory_usage
        except Exception as e:
            self.logger.error(f"Error getting memory usage: {str(e)}")
            return 0.0

    def get_disk_usage(self) -> float:
        try:
            # Get disk usage
            disk_usage = subprocess.check_output(["df", "-h", "/"]).decode("utf-8")
            disk_usage = float(disk_usage.split("\n")[1].split()[4].strip("%"))
            return disk_usage
        except Exception as e:
            self.logger.error(f"Error getting disk usage: {str(e)}")
            return 0.0

    def restart_service(self, service: str) -> None:
        try:
            # Restart service
            subprocess.check_call(["systemctl", "restart", service])
        except Exception as e:
            self.logger.error(f"Error restarting service {service}: {str(e)}")

    def clear_cache(self) -> None:
        try:
            # Clear cache
            subprocess.check_call(["sync", ";", "echo", "3", ">", "/proc/sys/vm/drop_caches"])
        except Exception as e:
            self.logger.error(f"Error clearing cache: {str(e)}")

    def restart_system(self) -> None:
        try:
            # Restart system
            subprocess.check_call(["shutdown", "-r", "now"])
        except Exception as e:
            self.logger.error(f"Error restarting system: {str(e)}")