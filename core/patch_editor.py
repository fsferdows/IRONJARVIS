import os
import difflib
import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

class PatchEditor:
    """Safely applies targeted code patches instead of destroying whole files."""
    
    def __init__(self, state_manager):
        self.state_manager = state_manager # For writing and snapshotting
        self.max_lines_per_patch = 250
        
    def generate_patch_preview(self, original: str, new_content: str, filename: str) -> str:
        """Shows diff without modifying."""
        o_lines = original.splitlines()
        n_lines = new_content.splitlines()
        diff = difflib.unified_diff(o_lines, n_lines, fromfile=f"a/{filename}", tofile=f"b/{filename}", lineterm='')
        return "\n".join(diff)

    def validate_patch_limits(self, original: str, new_content: str) -> bool:
        """Deny mass rewrites unless override applies."""
        diff_count = len(list(difflib.ndiff(original.splitlines(), new_content.splitlines())))
        if diff_count > self.max_lines_per_patch:
            logger.warning(f"Patch rejected: {diff_count} lines modified, exceeds {self.max_lines_per_patch}")
            return False
        return True

    def apply_patch(self, project_slug: str, rel_path: str, new_content: str) -> Dict[str, Any]:
        """Snapshots, validates, and writes a single file's modifications."""
        original = self.state_manager.read_file(project_slug, rel_path)
        if "ERROR" in original:
            original = "" # Create completely new
            
        if not self.validate_patch_limits(original, new_content):
            return {"status": "error", "message": f"Change exceeds {self.max_lines_per_patch} line limit. Use override token."}
            
        # Snapshot the whole workspace before writing anything
        snap_id = self.state_manager.create_snapshot(project_slug)
        
        # Write the file down
        success = self.state_manager.write_file(project_slug, rel_path, new_content)
        
        if success:
            return {"status": "success", "snapshot_id": snap_id, "diff": self.generate_patch_preview(original, new_content, rel_path)}
        else:
            return {"status": "error", "message": "File write failed. Sandboxing rule violation?"}
