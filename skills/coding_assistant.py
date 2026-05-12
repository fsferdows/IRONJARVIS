"""
Coding Assistant Skill
Code generation and execution
"""

import subprocess
import tempfile
import os
from typing import Dict, Any
from utils.logger import get_logger

logger = get_logger(__name__)


class CodingAssistant:
    """Handles code generation and execution"""
    
    def __init__(self):
        self.supported_languages = ['python', 'javascript', 'bash', 'applescript']
    
    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute coding action"""
        
        action_map = {
            'code_execute': self.execute_code,
            'code_create_file': self.create_code_file,
        }
        
        handler = action_map.get(action_type)
        if handler:
            return handler(params)
        else:
            return {"success": False, "error": f"Unknown action: {action_type}"}
    
    def execute_code(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute code"""
        language = params.get('language', 'python').lower()
        code = params.get('code', '')
        
        if language not in self.supported_languages:
            return {"success": False, "error": f"Unsupported language: {language}"}
        
        try:
            # Create temporary file
            with tempfile.NamedTemporaryFile(mode='w', suffix=f'.{language}', delete=False) as f:
                f.write(code)
                temp_file = f.name
            
            # Execute based on language
            if language == 'python':
                result = subprocess.run(
                    ['python3', temp_file],
                    capture_output=True,
                    text=True,
                    timeout=10
                )
            elif language == 'javascript':
                result = subprocess.run(
                    ['node', temp_file],
                    capture_output=True,
                    text=True,
                    timeout=10
                )
            elif language == 'bash':
                result = subprocess.run(
                    ['bash', temp_file],
                    capture_output=True,
                    text=True,
                    timeout=10
                )
            elif language == 'applescript':
                result = subprocess.run(
                    ['osascript', temp_file],
                    capture_output=True,
                    text=True,
                    timeout=10
                )
            
            # Clean up
            os.unlink(temp_file)
            
            logger.info(f"Executed {language} code")
            return {
                "success": True,
                "language": language,
                "output": result.stdout,
                "error": result.stderr,
                "return_code": result.returncode
            }
            
        except subprocess.TimeoutExpired:
            os.unlink(temp_file)
            return {"success": False, "error": "Code execution timed out"}
        except Exception as e:
            logger.error(f"Code execution failed: {e}")
            if os.path.exists(temp_file):
                os.unlink(temp_file)
            return {"success": False, "error": str(e)}
    
    def create_code_file(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a code file"""
        filename = params.get('filename', '')
        code = params.get('code', '')
        
        try:
            with open(filename, 'w') as f:
                f.write(code)
            
            logger.info(f"Created code file: {filename}")
            return {"success": True, "filename": filename}
            
        except Exception as e:
            logger.error(f"Failed to create file: {e}")
            return {"success": False, "error": str(e)}
