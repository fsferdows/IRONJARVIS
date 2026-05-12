import subprocess
import json
import os

class CyberSecuritySkill:
    def __init__(self, brain_ref=None):
        self.brain_ref = brain_ref
        self.actions = {
            "scan_for_vulnerabilities": self.scan_for_vulnerabilities,
            "check_for_updates": self.check_for_updates,
            "get_system_info": self.get_system_info
        }

    def execute(self, action_type: str, params: dict) -> dict:
        try:
            if action_type in self.actions:
                return self.actions[action_type](params)
            else:
                return {"error": "Invalid action type"}
        except Exception as e:
            return {"error": str(e)}

    def scan_for_vulnerabilities(self, params: dict) -> dict:
        try:
            # Use nmap to scan for vulnerabilities
            command = ["nmap", "-sV", params.get("ip_address", "127.0.0.1")]
            result = subprocess.check_output(command, stderr=subprocess.STDOUT)
            return {"result": result.decode("utf-8")}
        except subprocess.CalledProcessError as e:
            return {"error": e.output.decode("utf-8")}
        except Exception as e:
            return {"error": str(e)}

    def check_for_updates(self, params: dict) -> dict:
        try:
            # Use apt-get to check for updates
            command = ["apt-get", "update", "-s"]
            result = subprocess.check_output(command, stderr=subprocess.STDOUT)
            return {"result": result.decode("utf-8")}
        except subprocess.CalledProcessError as e:
            return {"error": e.output.decode("utf-8")}
        except Exception as e:
            return {"error": str(e)}

    def get_system_info(self, params: dict) -> dict:
        try:
            # Get system info using os and json
            system_info = {
                "platform": os.name,
                "release": os.release(),
                "version": os.sys.platform,
                "machine": os.machine(),
                "processor": os.processor()
            }
            return {"result": json.dumps(system_info)}
        except Exception as e:
            return {"error": str(e)}