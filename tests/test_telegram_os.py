import asyncio
import logging

logging.basicConfig(level=logging.INFO)

from core.telegram_command_center import TelegramCommandCenter
from core.project_state_manager import ProjectStateManager

async def main():
    tcc = TelegramCommandCenter()
    proj = "test_saas"
    
    print("\n--- [TEST] /agent ---")
    res = await tcc.route_command("/agent", "Build a small SaaS landing page", proj)
    print(res)
    
    print("\n--- [TEST] /preview ---")
    res = await tcc.route_command("/preview", "", proj)
    print(res)

    print("\n--- [TEST] /files ---")
    res = await tcc.route_command("/files", "", proj)
    print(res)
    
    print("\n--- [TEST] /change ---")
    res = await tcc.route_command("/change", "Add dark mode to tailwind config", proj)
    print(res)
    
    print("\n--- [TEST] /rollback ---")
    res = await tcc.route_command("/rollback", "", proj)
    print(res)
    
    print("\n--- [TEST] /deploy ---")
    res = await tcc.route_command("/deploy", "", proj)
    print(res)
    
    # Simulate confirmation using the pending deploy token from orchestrator dict
    tokens = list(tcc.orchestrator.pending_deploys.keys())
    if tokens:
        print(f"\n--- [TEST] /deploy_confirm {tokens[0]} ---")
        # In a real environment with vercel installed, this would attempt a deploy. 
        # Catching it to avoid failing the python script if vercel isn't found.
        try:
            res = await tcc.route_command("/deploy_confirm", tokens[0], proj)
            print(res)
        except Exception as e:
            print(f"Bypassed active deploy: {e}")

if __name__ == "__main__":
    asyncio.run(main())
