"""
File Manager Skill
File and folder operations
"""

import os
import shutil
from typing import Dict, Any
from pathlib import Path
from utils.logger import get_logger

logger = get_logger(__name__)


class FileManager:
    """Handles file and folder operations"""
    
    def __init__(self):
        self.home_dir = os.path.expanduser('~')
    
    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute file operation"""
        
        action_map = {
            'file_create': self.create_file,
            'file_read': self.read_file,
            'file_write': self.write_file,
            'file_delete': self.delete_file,
            'file_move': self.move_file,
            'file_copy': self.copy_file,
            'file_list': self.list_directory,
            'list_files': self.list_directory, # LLM alias
            'folder_create': self.create_folder,
        }
        
        handler = action_map.get(action_type)
        if handler:
            return handler(params)
        else:
            return {"success": False, "error": f"Unknown action: {action_type}"}
    
    def create_file(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new file with auto-directory resolution"""
        path = params.get('path') or params.get('filename') or params.get('file_path') or ''
        content = params.get('content', '')
        
        if not path:
            return {"success": False, "error": "No file path provided."}
            
        # Ensure path is absolute or relative to workspace
        workspace = os.getenv("JARVIS_WORKSPACE") or os.getcwd()
        if not os.path.isabs(path):
            path = os.path.join(workspace, path)
            
        try:
            # Create parent dirs automatically
            dir_path = os.path.dirname(path)
            if dir_path:
                os.makedirs(dir_path, exist_ok=True)
            
            with open(path, 'w') as f:
                f.write(content)
            
            logger.info(f"Created file: {path}")
            return {"success": True, "path": path}
            
        except Exception as e:
            logger.error(f"Failed to create file: {e}")
            return {"success": False, "error": str(e)}
    
    def read_file(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Read a file with auto-path resolution"""
        path = params.get('path') or params.get('filename') or params.get('file_path') or ''
        
        if not path:
            return {"success": False, "error": "No file path provided."}
            
        # Ensure path is absolute or relative to workspace
        workspace = os.getenv("JARVIS_WORKSPACE") or os.getcwd()
        if not os.path.isabs(path):
            path = os.path.join(workspace, path)
            
        try:
            with open(path, 'r') as f:
                content = f.read()
            
            logger.info(f"Read file: {path}")
            return {"success": True, "path": path, "content": content}
            
        except Exception as e:
            logger.error(f"Failed to read file: {e}")
            return {"success": False, "error": str(e)}
    
    def write_file(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Write to a file"""
        path = params.get('path', '')
        content = params.get('content', '')
        mode = params.get('mode', 'w')  # 'w' or 'a'
        
        try:
            with open(path, mode) as f:
                f.write(content)
            
            logger.info(f"Wrote to file: {path}")
            return {"success": True, "path": path}
            
        except Exception as e:
            logger.error(f"Failed to write file: {e}")
            return {"success": False, "error": str(e)}
    
    def delete_file(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Delete a file"""
        path = params.get('path', '')
        
        try:
            os.remove(path)
            logger.info(f"Deleted file: {path}")
            return {"success": True, "path": path}
            
        except Exception as e:
            logger.error(f"Failed to delete file: {e}")
            return {"success": False, "error": str(e)}
    
    def move_file(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Move a file"""
        source = params.get('source', '')
        destination = params.get('destination', '')
        
        try:
            shutil.move(source, destination)
            logger.info(f"Moved {source} to {destination}")
            return {"success": True, "source": source, "destination": destination}
            
        except Exception as e:
            logger.error(f"Failed to move file: {e}")
            return {"success": False, "error": str(e)}
    
    def copy_file(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Copy a file"""
        source = params.get('source', '')
        destination = params.get('destination', '')
        
        try:
            shutil.copy2(source, destination)
            logger.info(f"Copied {source} to {destination}")
            return {"success": True, "source": source, "destination": destination}
            
        except Exception as e:
            logger.error(f"Failed to copy file: {e}")
            return {"success": False, "error": str(e)}
    
    def list_directory(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """List directory contents"""
        path = params.get('path', self.home_dir)
        
        try:
            items = []
            for item in os.listdir(path):
                item_path = os.path.join(path, item)
                items.append({
                    'name': item,
                    'is_dir': os.path.isdir(item_path),
                    'size': os.path.getsize(item_path) if os.path.isfile(item_path) else 0
                })
            
            logger.info(f"Listed directory: {path}")
            return {"success": True, "path": path, "items": items}
            
        except Exception as e:
            logger.error(f"Failed to list directory: {e}")
            return {"success": False, "error": str(e)}
    
    def create_folder(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a folder"""
        path = params.get('path', '')
        
        try:
            os.makedirs(path, exist_ok=True)
            logger.info(f"Created folder: {path}")
            return {"success": True, "path": path}
            
        except Exception as e:
            logger.error(f"Failed to create folder: {e}")
            return {"success": False, "error": str(e)}
