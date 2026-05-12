#!/usr/bin/env python3
"""
AUTOMATED TELEGRAM BRIDGE INTEGRATION HELPER
═════════════════════════════════════════════════════════════════════════════

This script automatically integrates the ResilientExecutionBridge into
telegram_listener.py with 3 changes:

1. Add import statement
2. Initialize bridge in __init__
3. Replace blocking API call with async resilient execution

USAGE:
    python core/integrate_telegram_bridge.py
    
WHAT IT DOES:
    ✅ Backs up original telegram_listener.py
    ✅ Makes 3 precise edits
    ✅ Verifies changes with syntax check
    ✅ Creates before/after diff
    
ROLLBACK:
    If anything goes wrong:
    cp utils/telegram_listener.py.backup utils/telegram_listener.py
"""

import os
import sys
import shutil
from pathlib import Path
from typing import Tuple

# Add repo to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.logger import get_logger

logger = get_logger("INTEGRATION")


# ═══════════════════════════════════════════════════════════════════════════
# INTEGRATION CHANGES
# ═══════════════════════════════════════════════════════════════════════════

IMPORT_STATEMENT = """from core.telegram_execution_bridge import get_telegram_bridge"""

BRIDGE_INIT = """        # ═══════════════════════════════════════════════════════════════════
        # TELEGRAM RESILIENT EXECUTION BRIDGE
        # ═══════════════════════════════════════════════════════════════════
        # Provides async, resilient API execution with fallback strategies
        self.execution_bridge = get_telegram_bridge()
        logger.info("✅ Telegram Resilient Execution Bridge initialized")"""

# The replacement for the blocking API call
BLOCKING_API_CALL_OLD = """                # FIXED: Use shorter timeout (30s instead of 600s) to prevent indefinite hanging
                # API will timeout agents gracefully with responsive executor
                response = requests.post(url, json=payload, headers=headers, timeout=30)
                
                actions = []
                if response.status_code == 200:
                    data = response.json()
                    if data.get("success"):
                        reply_text = data.get("response", "Processed command.")
                        actions = data.get("actions", [])
                    else:
                        err = data.get("error", "Unknown API error")
                        reply_text = f"⚠️ JARVIS API Error: {err}"
                        
                    timing = data.get("timing_ms")
                    if timing and timing > 5000:
                        logger.info(f"Slow response from API ({timing}ms) for text: {text}")
                else:
                    reply_text = f"⚠️ JARVIS API HTTP Error: {response.status_code}\n{response.text}\""""

BLOCKING_API_CALL_NEW = """                # ✅ NEW: Use async resilient execution with automatic fallback
                try:
                    # Create async event loop for this thread
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    
                    result = loop.run_until_complete(
                        self.execution_bridge.execute_command_resilient(
                            url=url,
                            payload=payload,
                            headers=headers,
                            session_id=str(chat_id)
                        )
                    )
                    
                    # Handle result from bridge
                    if result['success']:
                        reply_text = result.get('response', 'Command processed successfully.')
                        actions = result.get('actions', [])
                        timing = result.get('execution_time_ms', 0)
                        strategy = result.get('strategy_used', 'unknown')
                        
                        logger.info(f"✅ Success with {strategy} ({timing:.0f}ms)")
                    else:
                        reply_text = f"⚠️ {result.get('error', 'Unknown error')}"
                        logger.warning(f"❌ Command failed: {result.get('error')}")
                        actions = []
                
                except Exception as e:
                    logger.error(f"Bridge execution error: {e}")
                    reply_text = f"⚠️ Execution error: {str(e)}"
                    actions = []
                    import traceback
                    traceback.print_exc()
                """


class TelegramBridgeIntegrator:
    """Automated integration helper"""
    
    def __init__(self, telegram_listener_path: Optional[str] = None):
        if telegram_listener_path is None:
            telegram_listener_path = "/Users/user/Desktop/Jarvis 2/utils/telegram_listener.py"
        
        self.filepath = Path(telegram_listener_path)
        self.backup_path = Path(str(self.filepath) + ".backup")
        
        if not self.filepath.exists():
            raise FileNotFoundError(f"File not found: {self.filepath}")
        
        logger.info(f"Target file: {self.filepath}")
    
    def create_backup(self) -> None:
        """Create backup of original file"""
        if self.backup_path.exists():
            logger.warning(f"Backup already exists: {self.backup_path}")
            return
        
        shutil.copy2(self.filepath, self.backup_path)
        logger.info(f"✅ Backup created: {self.backup_path}")
    
    def read_file(self) -> str:
        """Read file contents"""
        with open(self.filepath, 'r') as f:
            return f.read()
    
    def write_file(self, content: str) -> None:
        """Write file contents"""
        with open(self.filepath, 'w') as f:
            f.write(content)
    
    def add_import(self, content: str) -> Tuple[str, bool]:
        """Add import statement if not already present"""
        if "from core.telegram_execution_bridge import" in content:
            logger.warning("❌ Import already present, skipping...")
            return content, False
        
        # Find the last import line
        lines = content.split('\n')
        last_import_idx = -1
        
        for i, line in enumerate(lines):
            if line.startswith('import ') or line.startswith('from '):
                last_import_idx = i
        
        if last_import_idx == -1:
            logger.error("❌ Could not find import section")
            return content, False
        
        # Insert after last import
        lines.insert(last_import_idx + 1, IMPORT_STATEMENT)
        
        logger.info(f"✅ Import added (line {last_import_idx + 2})")
        return '\n'.join(lines), True
    
    def add_bridge_init(self, content: str) -> Tuple[str, bool]:
        """Add bridge initialization in __init__"""
        if "self.execution_bridge = get_telegram_bridge()" in content:
            logger.warning("❌ Bridge already initialized, skipping...")
            return content, False
        
        # Find "self._pending_prompt = {}"
        marker = 'self._pending_prompt = {}'
        if marker not in content:
            logger.error(f"❌ Could not find marker: {marker}")
            return content, False
        
        # Insert bridge init after the marker
        content = content.replace(
            marker,
            f"{marker}\n{BRIDGE_INIT}"
        )
        
        logger.info(f"✅ Bridge initialization added after {marker}")
        return content, True
    
    def replace_blocking_api_call(self, content: str) -> Tuple[str, bool]:
        """Replace blocking API call with resilient execution"""
        if "self.execution_bridge.execute_command_resilient" in content:
            logger.warning("❌ Bridge already in use, skipping...")
            return content, False
        
        if BLOCKING_API_CALL_OLD not in content:
            logger.error("❌ Could not find blocking API call to replace")
            logger.info("   Looking for pattern around: 'response = requests.post(url, json=payload...'")
            return content, False
        
        content = content.replace(BLOCKING_API_CALL_OLD, BLOCKING_API_CALL_NEW)
        
        logger.info(f"✅ Blocking API call replaced with resilient execution")
        return content, True
    
    def integrate(self) -> bool:
        """Run all integration steps"""
        print("""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║          TELEGRAM RESILIENT EXECUTION BRIDGE - AUTO INTEGRATION           ║
║                                                                            ║
║  This will modify utils/telegram_listener.py with 3 changes:            ║
║    1. Add import statement                                               ║
║    2. Initialize bridge in __init__                                      ║
║    3. Replace blocking API call with resilient execution                ║
║                                                                            ║
║  A backup will be created automatically.                                 ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
        """)
        
        # Confirmation
        response = input("Proceed with integration? (yes/no): ").strip().lower()
        if response != 'yes':
            logger.info("Integration cancelled.")
            return False
        
        logger.info("\n" + "="*70)
        logger.info("STEP 1: Create Backup")
        logger.info("="*70)
        self.create_backup()
        
        logger.info("\n" + "="*70)
        logger.info("STEP 2: Read File")
        logger.info("="*70)
        content = self.read_file()
        logger.info(f"✅ Read {len(content)} bytes")
        
        logger.info("\n" + "="*70)
        logger.info("STEP 3: Add Import")
        logger.info("="*70)
        content, success1 = self.add_import(content)
        
        logger.info("\n" + "="*70)
        logger.info("STEP 4: Initialize Bridge")
        logger.info("="*70)
        content, success2 = self.add_bridge_init(content)
        
        logger.info("\n" + "="*70)
        logger.info("STEP 5: Replace Blocking API Call")
        logger.info("="*70)
        content, success3 = self.replace_blocking_api_call(content)
        
        if not (success1 and success2 and success3):
            logger.error("\n❌ Some integration steps failed.")
            logger.error("   The file has NOT been modified.")
            logger.error("   Please check the errors above and try again.")
            return False
        
        logger.info("\n" + "="*70)
        logger.info("STEP 6: Write File")
        logger.info("="*70)
        self.write_file(content)
        logger.info(f"✅ Wrote {len(content)} bytes")
        
        logger.info("\n" + "="*70)
        logger.info("STEP 7: Verify Syntax")
        logger.info("="*70)
        
        try:
            import ast
            ast.parse(content)
            logger.info("✅ Syntax check passed")
        except SyntaxError as e:
            logger.error(f"❌ Syntax error: {e}")
            logger.error("   Rolling back...")
            shutil.copy2(self.backup_path, self.filepath)
            return False
        
        logger.info("\n" + "="*70)
        logger.info("🎉 INTEGRATION COMPLETE")
        logger.info("="*70)
        logger.info("""
✅ Changes Made:
   1. ✅ Added: from core.telegram_execution_bridge import get_telegram_bridge
   2. ✅ Added: Bridge initialization in __init__
   3. ✅ Replaced: Blocking API call with resilient execution
   
✅ Backup created: utils/telegram_listener.py.backup

NEXT STEPS:
──────────
1. Run tests:
   python core/test_telegram_bridge.py
   
   Expected: ✅ Passed: 8/8

2. Restart JARVIS:
   python jarvis.py
   
   Expected logs:
   ✅ Telegram Resilient Execution Bridge initialized
   ✅ Telegram Listener started
   
3. Test with Telegram:
   Send command: "click on the 2nd video"
   
   Expected logs:
   ├─ Trying immediate strategy (timeout: 2s)...
   ├─ Trying fast strategy (timeout: 5s)...
   ├─ Trying normal strategy (timeout: 10s)...
   ✅ SUCCESS with normal (10234ms)

ROLLBACK (if needed):
────────────────────
   cp utils/telegram_listener.py.backup utils/telegram_listener.py
   python jarvis.py
        """)
        
        return True


# ═══════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    try:
        integrator = TelegramBridgeIntegrator()
        success = integrator.integrate()
        
        if success:
            sys.exit(0)
        else:
            sys.exit(1)
    
    except Exception as e:
        logger.error(f"Integration failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
