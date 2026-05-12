import subprocess
import json
from typing import Dict

class GlassmorphismBentoLayoutsSkill:
    def __init__(self, brain_ref=None):
        self.brain_ref = brain_ref
        self.tailwind_config = {
            "mode": "jit",
            "purge": ["./index.html"],
            "theme": {
                "extend": {
                    "colors": {
                        "glass": "#ffffff1a"
                    }
                }
            }
        }

    def execute(self, action_type: str, params: Dict) -> Dict:
        try:
            if action_type == "generate_css":
                return self.generate_css(params)
            elif action_type == "create_bento_layout":
                return self.create_bento_layout(params)
            else:
                return {"error": "Invalid action type"}
        except Exception as e:
            return {"error": str(e)}

    def generate_css(self, params: Dict) -> Dict:
        try:
            css_code = """
            .glassmorphism {
                background: linear-gradient(to bottom right, #ffffff1a, #ffffff1a);
                border-radius: 20px;
                box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37);
                backdrop-filter: blur(10px);
                -webkit-backdrop-filter: blur(10px);
                border: 1px solid rgba(255, 255, 255, 0.18);
            }
            """
            with open("glassmorphism.css", "w") as f:
                f.write(css_code)
            return {"success": "CSS generated successfully"}
        except Exception as e:
            return {"error": str(e)}

    def create_bento_layout(self, params: Dict) -> Dict:
        try:
            html_code = """
            <div class="glassmorphism w-full h-screen flex justify-center items-center">
                <div class="w-1/2 h-1/2 bg-white rounded-lg shadow-md">
                    <!-- Your content here -->
                </div>
            </div>
            """
            with open("index.html", "w") as f:
                f.write(html_code)
            return {"success": "Bento layout created successfully"}
        except Exception as e:
            return {"error": str(e)}

    def install_tailwind(self) -> Dict:
        try:
            subprocess.run(["npm", "install", "-D", "tailwindcss"], check=True)
            with open("tailwind.config.js", "w") as f:
                json.dump(self.tailwind_config, f, indent=4)
            return {"success": "Tailwind installed successfully"}
        except Exception as e:
            return {"error": str(e)}