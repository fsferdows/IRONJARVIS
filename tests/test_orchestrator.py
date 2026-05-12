import asyncio
import logging

logging.basicConfig(level=logging.INFO)

from core.orchestrator import JarvisOrchestrator

async def main():
    orc = JarvisOrchestrator()
    task = "Design a scalable AI workflow automation system for lead generation"
    
    print(f"Testing Orchestrator on task: {task}\n")
    
    result = await orc.execute_task(task)
    
    print("--- WORKER RESULTS ---")
    for w in result["worker_results"]:
        print(f"Agent: {w['agent']} | Latency: {w['latency']:.2f}s | Success: {w['success']}")
        
    print("\n--- JARVIS MASTER PLAN ---")
    print(result["master_plan"])

if __name__ == "__main__":
    asyncio.run(main())
