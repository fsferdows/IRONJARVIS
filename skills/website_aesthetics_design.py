import subprocess
import json
from typing import Dict

class WebsiteAestheticsDesignSkill:
    def __init__(self, brain_ref=None):
        self.brain_ref = brain_ref
        self.actions = {
            "create_website": self.create_website,
            "add_page": self.add_page,
            "add_component": self.add_component,
            "style_website": self.style_website
        }

    def execute(self, action_type: str, params: Dict) -> Dict:
        try:
            if action_type in self.actions:
                return self.actions[action_type](params)
            else:
                return {"error": "Invalid action type"}
        except Exception as e:
            return {"error": str(e)}

    def create_website(self, params: Dict) -> Dict:
        try:
            website_name = params.get("website_name")
            if not website_name:
                return {"error": "Website name is required"}
            subprocess.run(["mkdir", website_name])
            subprocess.run(["touch", f"{website_name}/index.html"])
            return {"message": f"Website {website_name} created successfully"}
        except Exception as e:
            return {"error": str(e)}

    def add_page(self, params: Dict) -> Dict:
        try:
            website_name = params.get("website_name")
            page_name = params.get("page_name")
            if not website_name or not page_name:
                return {"error": "Website name and page name are required"}
            subprocess.run(["touch", f"{website_name}/{page_name}.html"])
            return {"message": f"Page {page_name} added to website {website_name} successfully"}
        except Exception as e:
            return {"error": str(e)}

    def add_component(self, params: Dict) -> Dict:
        try:
            website_name = params.get("website_name")
            page_name = params.get("page_name")
            component_name = params.get("component_name")
            if not website_name or not page_name or not component_name:
                return {"error": "Website name, page name, and component name are required"}
            subprocess.run(["echo", f"<div>{component_name}</div>", ">>", f"{website_name}/{page_name}.html"])
            return {"message": f"Component {component_name} added to page {page_name} of website {website_name} successfully"}
        except Exception as e:
            return {"error": str(e)}

    def style_website(self, params: Dict) -> Dict:
        try:
            website_name = params.get("website_name")
            if not website_name:
                return {"error": "Website name is required"}
            subprocess.run(["echo", "<style>body { background-color: #f2f2f2; }</style>", ">>", f"{website_name}/style.css"])
            subprocess.run(["echo", "<link rel='stylesheet' href='style.css'>", ">>", f"{website_name}/index.html"])
            return {"message": f"Website {website_name} styled successfully"}
        except Exception as e:
            return {"error": str(e)}