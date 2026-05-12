"""
File Operations Skill for JARVIS
================================
Provides JARVIS with the ability to find, read, and manage local OS files.
Supports macOS mdfind (Spotlight) for rapid file system search.
"""

import os
import subprocess
from typing import Dict, Any, List
from utils.logger import get_logger

logger = get_logger(__name__)

class FileOpsSkill:
    """Handles OS-level file finding and reading operations."""

    def __init__(self):
        logger.info("File Ops Skill Initialized")

    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        handlers = {
            'file_search': self.search_files,
            'file_read': self.read_file,
            'file_prepare_send': self.prepare_for_send,
            'file_get_latest': self.get_latest_file,
            'file_create': self.create_file,
            'file_list': self.list_files,
            'file_delete': self.delete_file
        }
        
        handler = handlers.get(action_type)
        if handler:
            return handler(params)
        return {"success": False, "error": f"Unknown file action: {action_type}"}

    def get_latest_file(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Find the most recently modified file in a directory"""
        dir_path = params.get('directory', '~/Downloads')
        dir_path = os.path.expanduser(dir_path)
        
        if not os.path.exists(dir_path):
            return {"success": False, "error": f"Directory not found: {dir_path}"}
            
        try:
            # Get all files, sort by mtime
            files = [os.path.join(dir_path, f) for f in os.listdir(dir_path)]
            files = [f for f in files if os.path.isfile(f)]
            
            if not files:
                return {"success": False, "error": f"No files found in {dir_path}"}
                
            latest_file = max(files, key=os.path.getmtime)
            
            return self.prepare_for_send({'path': latest_file})
        except Exception as e:
            return {"success": False, "error": str(e)}

    def search_files(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Search for a file on the Mac using mdfind and find"""
        query = params.get('query', '')
        if not query:
            return {"success": False, "error": "Search query required"}
            
        logger.info(f"Searching local file system for: {query}")
        
        # 1. First try exactly matching name or broad spotlight search
        try:
            # mdfind is extremely fast on macOS
            process = subprocess.run(
                ['mdfind', '-name', query],
                capture_output=True, text=True, timeout=10
            )
            
            results = [p for p in process.stdout.strip().split('\n') if p]
            
            # If no results name matched, try content or broad match
            if not results:
                process = subprocess.run(
                    ['mdfind', query],
                    capture_output=True, text=True, timeout=10
                )
                results = [p for p in process.stdout.strip().split('\n') if p]

            # Filter out some noise (e.g. system libraries if they overwhelm)
            filtered = []
            for r in results:
                if 'Library/Caches' not in r and 'Library/Containers' not in r:
                    filtered.append(r)
                    
            filtered = filtered[:10]  # Cap at 10 to avoid text overflow

            if not filtered:
                return {"success": False, "error": f"Could not find any files matching '{query}' on the system."}

            return {
                "success": True, 
                "files": filtered,
                "message": f"Found {len(filtered)} matching files.\n" + "\n".join(filtered)
            }
            
        except subprocess.TimeoutExpired:
            return {"success": False, "error": "File search timed out"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def read_file(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Read text from a local file"""
        path = params.get('path', '')
        if not path or not os.path.exists(path):
            return {"success": False, "error": f"File not found: {path}"}
            
        try:
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read(5000) # Read up to 5000 chars to prevent overflow
                
            return {
                "success": True, 
                "message": f"Read {len(content)} characters from {os.path.basename(path)}",
                "content": content
            }
        except UnicodeDecodeError:
            return {"success": False, "error": "Cannot read file: It appears to be a binary file."}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def prepare_for_send(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Validates a file path exists so the Telegram Agentic core can dispatch it"""
        path = params.get('path', '')
        if not path:
            return {"success": False, "error": "No file path provided to send"}
            
        # If it's just a filename, try to find it first
        if not path.startswith('/'):
            search_res = self.search_files({'query': path})
            if not search_res.get('success'):
                return search_res
            # Pick the first/best match
            path = search_res['files'][0]
            
        if not os.path.exists(path):
            return {"success": False, "error": f"Verified file path not found: {path}"}
            
        size = os.path.getsize(path)
        if size > 50 * 1024 * 1024: # 50MB telegram bot limit
            return {"success": False, "error": f"File '{os.path.basename(path)}' is too large ({size/1024/1024:.1f}MB) for Telegram."}
            
        logger.info(f"File validated for sending: {path}")
        return {
            "success": True,
            "send_dispatch": True,
            "path": path,
            "filename": os.path.basename(path),
            "size_bytes": size,
            "message": f"File {os.path.basename(path)} located and prepared for transfer."
        }

    def create_file(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new file with content"""
        path = params.get('path', '')
        content = params.get('content', '')
        
        if not path:
            return {"success": False, "error": "Path required for file creation"}
            
        path = os.path.expanduser(path)
        try:
            # Create directories if they don't exist
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'w', encoding='utf-8') as f:
                f.write(content)
            return {"success": True, "message": f"Successfully created file: {path}"}
        except Exception as e:
            return {"success": False, "error": f"Failed to create file: {str(e)}"}

    def list_files(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """List files in a directory"""
        directory = params.get('directory', '.')
        directory = os.path.expanduser(directory)
        
        if not os.path.isdir(directory):
            return {"success": False, "error": f"Not a directory: {directory}"}
            
        try:
            files = os.listdir(directory)
            return {
                "success": True, 
                "files": files,
                "message": f"Found {len(files)} items in {directory}:\n" + ", ".join(files[:50])
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def delete_file(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Delete a file"""
        path = params.get('path', '')
        if not path:
            return {"success": False, "error": "Path required for deletion"}
            
        path = os.path.expanduser(path)
        if not os.path.exists(path):
            return {"success": False, "error": f"File not found: {path}"}
            
        try:
            if os.path.isdir(path):
                import shutil
                shutil.rmtree(path)
            else:
                os.remove(path)
            return {"success": True, "message": f"Successfully deleted: {path}"}
        except Exception as e:
            return {"success": False, "error": str(e)}
