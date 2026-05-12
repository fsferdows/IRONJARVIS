import os
import re
import time
import importlib.util
import traceback
from typing import Dict, Any
from core.persistent_memory import PersistentMemory
from utils.logger import get_logger

logger = get_logger(__name__)

class SkillDeveloper:
    """Agentic AI skill developer with a self-healing learning loop."""

    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self.memory = PersistentMemory()
        self.skills_dir = os.path.dirname(os.path.abspath(__file__))
        self.max_retries = 3

    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        if action_type == "develop_skill":
            return self.develop_skill(params.get("instruction", ""))
        return {"success": False, "error": f"Unknown action: {action_type}"}

    def develop_skill(self, instruction: str) -> Dict[str, Any]:
        """Generates a new skill, tests it, self-heals any errors, and installs it."""
        if not instruction:
            return {"success": False, "error": "No instruction provided for skill development."}

        logger.info(f"🧠 [AGENTIC] Commencing skill development for: {instruction}")

        # Derive a suitable filename
        filename_prompt = f"Given the instruction: '{instruction}', provide a short, snake_case python filename for this skill (e.g., 'system_brightness'). Only output the name without .py."
        filename_response = self.brain._query_llm(filename_prompt, override_prompt=True)
        if not filename_response:
            filename_response = f"auto_skill_{int(time.time())}"
        filename = re.sub(r'[^a-z0-9_]', '', filename_response.lower().strip())
        if not filename:
            filename = f"auto_skill_{int(len(self.memory.get_memory()) / 10)}"
        
        filepath = os.path.join(self.skills_dir, f"{filename}.py")
        
        class_name = "".join(x.capitalize() for x in filename.split('_')) + "Skill"

        prompt = f"""You are the internal 'Skill Developer' agent of JARVIS.
The user wants you to develop a new skill with the following objective: "{instruction}"

You must output a complete, flawless Python script that defines a class `{class_name}`.
The class MUST have:
1. An `__init__(self, brain_ref=None)` method.
2. An `execute(self, action_type: str, params: dict) -> dict` method that performs the requested action.

CRITICAL RULES:
- Include all necessary imports at the top (e.g., `import os`, `import subprocess`).
- Handle exceptions safely using `try`/`except`.
- Output ONLY the raw Python code. NO MARKDOWN FORMATTING ALLOWED. DO NOT WRAP IN ```python.

STRICT TEMPLATE TO FOLLOW:
import os
# ... other imports ...

class {class_name}:
    def __init__(self, brain_ref=None):
        self.brain = brain_ref

    def execute(self, action_type: str, params: dict) -> dict:
        try:
            # your logic here
            return {{"success": True, "message": "Success"}}
        except Exception as e:
            return {{"success": False, "error": str(e)}}
"""
        
        current_error = None
        code = ""

        # Self-healing loop
        for attempt in range(self.max_retries):
            logger.info(f"⚙️ Generating skill code (Attempt {attempt + 1}/{self.max_retries})...")
            
            if current_error:
                error_prompt = f"""The previous code generation failed with the following traceback/error:
{current_error}

Update the code to fix this error. Remember to output ONLY the raw Python code. NO Markdown, NO JSON!"""
                code_response = self.brain._query_llm(error_prompt, override_prompt=True)
            else:
                code_response = self.brain._query_llm(prompt, override_prompt=True)
            
            # Clean up potential markdown
            code = re.sub(r'^```python\s*\n?', '', str(code_response or ''), flags=re.MULTILINE)
            code = re.sub(r'\n?```\s*$', '', str(code), flags=re.MULTILINE).strip()

            # Save the code momentarily to test compilation
            with open(filepath, 'w') as f:
                f.write(code)

            try:
                # Test dynamic compilation / syntax
                spec = importlib.util.spec_from_file_location(filename, filepath)
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)

                # Check if class exists
                if not hasattr(module, class_name):
                    raise AttributeError(f"Class '{class_name}' not found in generated code.")

                logger.info(f"✅ Skill {class_name} generated and compiled successfully on attempt {attempt + 1}.")
                
                # Try to register it dynamically in the running brain!
                try:
                    skill_instance = getattr(module, class_name)(brain_ref=self.brain)
                    self.brain.skills[filename] = skill_instance
                    
                    # Update brain.skill_map so the action_type points to this new skill
                    if hasattr(self.brain, 'skill_map'):
                        # Heuristic: if instruction has something like 'create X action', we map X. 
                        # Better: add the class handle. 
                        # We'll map the filename as the skill name, and use a default action type 
                        # or ask the module for its handled actions.
                        action_type_guess = filename # Fallback
                        self.brain.skill_map[action_type_guess] = filename
                        logger.info(f"✅ Action '{action_type_guess}' mapped to skill '{filename}'")
                    
                    logger.info(f"✅ Skill {filename} dynamically injected into JARVIS Brain")
                except Exception as register_err:
                    logger.warning(f"Could not instantly register skill, but file is saved: {register_err}")

                return {
                    "success": True,
                    "message": f"Boss, I have successfully developed and healed the new skill '{class_name}'. It is now part of my agentic capabilities!",
                    "confidence": 1.0
                }

            except Exception as e:
                current_error = traceback.format_exc()
                logger.error(f"❌ Error compiling skill on attempt {attempt + 1}: {e}")
                # Remove broken file
                if os.path.exists(filepath):
                    os.remove(filepath)
        
        return {
            "success": False,
            "error": f"Failed to develop skill after {self.max_retries} attempts due to unhandled errors.",
            "last_traceback": current_error
        }
