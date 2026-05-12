import logging
import asyncio
from core.unified_orchestrator import UnifiedOrchestrator

logger = logging.getLogger(__name__)

class TelegramCommandCenter:
    """
    Pure command router. Passes Telegram text directly into the 
    UnifiedOrchestrator architecture safely.
    """
    
    def __init__(self):
        self.orchestrator = UnifiedOrchestrator()
        
    async def route_command(self, command: str, args: str, active_project: str = "default_saas") -> str:
        """Takes /agent or /preview and returns the markdown response."""
        
        command = command.lower().strip()
        logger.info(f"[TCC] Received {command} {args} for {active_project}")
        
        try:
            if command == "/agent":
                return await self.orchestrator.cmd_agent(active_project, args)
                
            elif command == "/preview":
                return await self.orchestrator.cmd_preview(active_project)
                
            elif command == "/files":
                return await self.orchestrator.cmd_files(active_project)
                
            elif command == "/open":
                if not args: return "Usage: /open <relative_path>"
                return await self.orchestrator.cmd_open(active_project, args)
                
            elif command == "/change":
                if not args: return "Usage: /change <instruction>"
                return await self.orchestrator.cmd_change(active_project, args)
                
            elif command == "/rollback":
                # args optionally contains snapshot_id
                return await self.orchestrator.cmd_rollback(active_project, args if args else None)
                
            elif command == "/deploy":
                return await self.orchestrator.cmd_deploy_request(active_project)
                
            elif command == "/deploy_confirm":
                if not args: return "Usage: /deploy_confirm <token>"
                return await self.orchestrator.cmd_deploy_confirm(args)
                
            else:
                return "❌ Unknown SaaS Factory command."
                
        except Exception as e:
            logger.error(f"[TCC] Exception routing '{command}': {e}")
            return f"❌ System Error while routing: {str(e)}"
