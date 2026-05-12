import subprocess
import json

class WebsiteExpansionRequirementsSkill:
    def __init__(self, brain_ref=None):
        self.brain_ref = brain_ref
        self.requirements = {
            "design": ["responsive", "user-friendly", "accessible"],
            "content": ["high-quality", "engaging", "relevant"],
            "performance": ["fast-loading", "optimized-images", "minified-code"],
            "security": ["https", "valid-certificates", "secure-passwords"],
            "search_engine_optimization": ["keyword-research", "meta-tags", "header-tags"]
        }

    def execute(self, action_type: str, params: dict) -> dict:
        try:
            if action_type == "get_requirements":
                return self.requirements
            elif action_type == "add_requirement":
                category = params.get("category")
                requirement = params.get("requirement")
                if category in self.requirements:
                    self.requirements[category].append(requirement)
                else:
                    self.requirements[category] = [requirement]
                return self.requirements
            elif action_type == "remove_requirement":
                category = params.get("category")
                requirement = params.get("requirement")
                if category in self.requirements:
                    if requirement in self.requirements[category]:
                        self.requirements[category].remove(requirement)
                return self.requirements
            elif action_type == "update_requirement":
                category = params.get("category")
                old_requirement = params.get("old_requirement")
                new_requirement = params.get("new_requirement")
                if category in self.requirements:
                    if old_requirement in self.requirements[category]:
                        self.requirements[category].remove(old_requirement)
                        self.requirements[category].append(new_requirement)
                return self.requirements
            else:
                return {"error": "Invalid action type"}
        except Exception as e:
            return {"error": str(e)}

    def run_shell_command(self, command):
        try:
            output = subprocess.check_output(command, shell=True)
            return output.decode("utf-8")
        except subprocess.CalledProcessError as e:
            return {"error": str(e)}
        except Exception as e:
            return {"error": str(e)}