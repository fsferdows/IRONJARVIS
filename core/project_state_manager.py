import os
import shutil
import time
import json
import logging
import uuid
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

class ProjectStateManager:
    """Manages workspace projects, snapshots, diffs, and rollbacks for the SaaS Factory."""
    
    def __init__(self, workspace_root: str = "JARVIS_WORKSPACE"):
        self.workspace_root = os.path.realpath(os.path.expanduser(workspace_root))
        self.projects_dir = os.path.join(self.workspace_root, "projects")
        self.snapshots_dir = os.path.join(self.workspace_root, "snapshots")
        
        os.makedirs(self.projects_dir, exist_ok=True)
        os.makedirs(self.snapshots_dir, exist_ok=True)

    def _get_project_path(self, project_slug: str) -> str:
        return os.path.join(self.projects_dir, project_slug)

    def _get_snapshot_dir(self, project_slug: str) -> str:
        return os.path.join(self.snapshots_dir, project_slug)

    def create_snapshot(self, project_slug: str, snapshot_id: Optional[str] = None) -> str:
        """Create a full copy of the project state before making a change."""
        if not snapshot_id:
            snapshot_id = f"snap_{int(time.time())}_{uuid.uuid4().hex[:6]}"
            
        src = self._get_project_path(project_slug)
        if not os.path.exists(src):
            logger.warning(f"Cannot snapshot non-existent project: {project_slug}")
            return "ERROR: Project not found."
            
        dst = os.path.join(self._get_snapshot_dir(project_slug), snapshot_id)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        
        try:
            shutil.copytree(src, dst, dirs_exist_ok=True)
            logger.info(f"Created snapshot for {project_slug} at {snapshot_id}")
            return snapshot_id
        except Exception as e:
            logger.error(f"Snapshot failed: {e}")
            return f"ERROR: {e}"

    def rollback(self, project_slug: str, snapshot_id: Optional[str] = None) -> bool:
        """Restore project state from a snapshot. If no ID provided, restore latest."""
        snap_dir = self._get_snapshot_dir(project_slug)
        if not os.path.exists(snap_dir):
            return False
            
        snapshots = sorted(os.listdir(snap_dir))
        if not snapshots:
            return False
            
        if not snapshot_id:
            snapshot_id = snapshots[-1]
            
        src = os.path.join(snap_dir, snapshot_id)
        dst = self._get_project_path(project_slug)
        
        try:
            if os.path.exists(dst):
                shutil.rmtree(dst)
            shutil.copytree(src, dst)
            logger.info(f"Rolled back {project_slug} to snapshot {snapshot_id}")
            return True
        except Exception as e:
            logger.error(f"Rollback failed: {e}")
            return False

    def list_files(self, project_slug: str) -> str:
        """Returns a string representation of the project file tree."""
        path = self._get_project_path(project_slug)
        if not os.path.exists(path):
            return "Project is empty or not initialized."
            
        tree = []
        for root, dirs, files in os.walk(path):
            if 'node_modules' in dirs: dirs.remove('node_modules')
            if '.git' in dirs: dirs.remove('.git')
            
            level = root.replace(path, '').count(os.sep)
            indent = ' ' * 4 * level
            tree.append(f"{indent}{os.path.basename(root)}/")
            subindent = ' ' * 4 * (level + 1)
            for f in files:
                tree.append(f"{subindent}{f}")
        return "\n".join(tree)

    def read_file(self, project_slug: str, rel_path: str) -> str:
        """Read file contents safely."""
        path = os.path.abspath(os.path.join(self._get_project_path(project_slug), rel_path))
        if not path.startswith(os.path.abspath(self.projects_dir)):
            return "ERROR: Path traversal blocked."
        if not os.path.exists(path):
            return "ERROR: File not found."
            
        if os.path.getsize(path) > 1024 * 50: # max 50kb
            return "ERROR: File exceeds 50kb limit. Too large to output here."
            
        with open(path, 'r', encoding='utf-8') as f:
            return f.read()
            
    def write_file(self, project_slug: str, rel_path: str, content: str) -> bool:
        """Write file contents safely."""
        path = os.path.abspath(os.path.join(self._get_project_path(project_slug), rel_path))
        if not path.startswith(os.path.abspath(self.projects_dir)):
            return False
            
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        return True
