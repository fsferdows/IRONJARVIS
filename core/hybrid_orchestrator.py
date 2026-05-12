import asyncio
import aiohttp
import time
import json
import logging
import faiss
import numpy as np
import re
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)

class CloudLocalRouter:
    """Blueprint 1: Local ↔ Cloud Hybrid Adapter. Routes light models locally and heavy models to Cloud API."""
    def __init__(self, ollama_url="http://localhost:11434"):
        self.ollama_url = ollama_url + "/api/generate"
        self.cloud_url = "https://api.openai.com/v1/chat/completions" # Or Minimax, Kimi, Gemini
        
        # NOTE: Ideally fetched from your centralized Settings / .env file
        self.cloud_key = None 

    async def call_local(self, prompt: str, model="llama3:latest", temp=0.2) -> str:
        """Hits the M1 8GB local Ollama instance with strict token/context limits."""
        async with aiohttp.ClientSession() as session:
            try:
                async with session.post(
                    self.ollama_url,
                    json={
                        "model": model,
                        "prompt": prompt,
                        "stream": False,
                        "options": {
                            "temperature": temp,
                            "num_ctx": 2048,
                            "num_predict": 300
                        }
                    },
                    timeout=aiohttp.ClientTimeout(total=45)
                ) as response:
                    data = await response.json()
                    return data.get("response", "ERROR: Invalid Response")
            except Exception as e:
                logger.error(f"[Router] Local failure: {e}")
                return f"ERROR: Local Timeout or Failure"

    async def call_cloud(self, prompt: str, temp=0.2) -> str:
        """Bounces massive JARVIS merges / complex logic to a Cloud API to save local RAM."""
        if not self.cloud_key:
            logger.warning("[Router] No cloud key found. Falling back to local heavy-compute.")
            return await self.call_local(prompt, model="llama3:latest", temp=temp)
            
        async with aiohttp.ClientSession() as session:
            headers = {"Authorization": f"Bearer {self.cloud_key}", "Content-Type": "application/json"}
            payload = {
                "model": "gpt-4o-mini",
                "messages": [{"role": "user", "content": prompt}],
                "temperature": temp
            }
            try:
                async with session.post(self.cloud_url, headers=headers, json=payload, timeout=a_timeout) as res:
                    data = await res.json()
                    return data['choices'][0]['message']['content']
            except Exception as e:
                logger.error(f"[Router] Cloud API failure: {e}")
                # Ultimate resilience: If cloud fails, gracefully degrade back down to local Ollama
                return await self.call_local(prompt, temp=temp)

    async def generate(self, prompt: str, tier: str, temp=0.2) -> str:
        """Route intelligently based on needed computing power."""
        if tier == "light":
            # E.g. phi3:mini, qwen2.5:3b, or local llama3
            return await self.call_local(prompt, model="llama3:latest", temp=temp)
        elif tier == "heavy":
            # E.g. GPT-4o, Llama-3-70B via Kimi/Minimax
            return await self.call_cloud(prompt, temp=temp)
        else:
            return await self.call_local(prompt, model="llama3:latest", temp=temp)


class RLScoringEngine:
    """Blueprint 3: Reinforcement Learning Scoring/Weighting Engine."""
    def __init__(self, agents: List[str]):
        self.weights = {agent: 1.0 for agent in agents}
        
    def evaluate_output(self, text: str) -> float:
        """Compute the raw heuristic score out of 100 based on your metrics."""
        score = 30 # Base score for answering
        if "ERROR" in text: return 0
        
        # Clarity / Brevity
        if len(text) < 1500: score += 10
        # Correctness / Structured output
        if "solution_steps" in text.lower() or "step 1" in text.lower(): score += 20
        # Risk / Scalability
        if "risk" in text.lower(): score += 15
        if "scalability" in text.lower(): score += 10
        # Economic Potential
        if "roi" in text.lower() or "cost" in text.lower(): score += 15
        
        return min(score, 100)

    def update_weights(self, agent: str, raw_score: float):
        """Math snippet to clamp, track, and re-weight agent accuracy over time."""
        # Rule: increase weight by +0.02*(agent_total_score-35). Clamp to [0.7, 1.6].
        adjustment = 0.02 * (raw_score - 35)
        new_weight = self.weights[agent] + adjustment
        
        self.weights[agent] = max(0.7, min(1.6, new_weight))
        logger.info(f"[RL Engine] Updated {agent} weight to {self.weights[agent]:.2f} (Delta: {adjustment:+.2f})")


class HybridOrchestrator:
    """
    Blueprint 2 implementation: The V3 Autonomous Intelligence Engine
    integrating auto-complexity, RL scoring, goal-refinement loops, and hybrid routing.
    """
    def __init__(self):
        self.router = CloudLocalRouter()
        self.sem = asyncio.Semaphore(2)  # Controlled Concurrency

        try:
            with open("config/autonomous_intelligence_prompt.json", "r") as f:
                self.config = json.load(f)
        except Exception:
            self.config = {}

        self.all_agents = self.config.get("agent_structure", {}).get("workers", [
            "CyberSecurity_Agent", "BugHunter_Agent", "Developer_Agent", "Automation_Agent", "Business_Strategy_Agent"
        ])
        
        self.rl_engine = RLScoringEngine(self.all_agents)

    async def _refine_and_classify_goal(self, task: str) -> Dict[str, Any]:
        """Blueprint 2: The Autonomous Goal Planner Loop (Goal Refinement)"""
        prompt = (
            "System: You are the Goal Refinement Module. "
            "Analyze the task, rewrite it into measurable objectives, and explicitly classify its complexity "
            "as ONLY 'simple', 'medium', or 'complex'.\n"
            f"Task: {task}\nResponse Format: JSON strictly."
        )
        
        # Use simple local model to refine goal quickly
        result = await self.router.generate(prompt, tier="light")
        
        # Fallback parsing
        complexity = "medium"
        if "simple" in result.lower(): complexity = "simple"
        elif "complex" in result.lower(): complexity = "complex"
        
        return {
            "refined_goal": result,
            "complexity": complexity
        }

    async def _run_worker(self, agent_name: str, refined_task: str) -> Dict[str, Any]:
        async with self.sem:
            start = time.time()
            prompt = (
                f"System: You are {agent_name}. Ensure strict adherence to the mandatory JSON response format: "
                f"{{'agent': '{agent_name}', 'analysis': '...', 'solution_steps': [], 'risk_assessment': [], 'economic_potential': '...'}}\n"
                f"Context: {refined_task}"
            )
            
            # Workers always run on LIGHT/LOCAL hardware to save resources
            result = await self.router.generate(prompt, tier="light", temp=0.2)
            
            # Automatic failure mitigation
            if "ERROR" in result:
                result = await self.router.generate(prompt, tier="light", temp=0.1)

            latency = time.time() - start
            success = "ERROR" not in result
            
            # Process RL Scoring
            raw_score = self.rl_engine.evaluate_output(result) if success else 0
            weighted_score = raw_score * self.rl_engine.weights.get(agent_name, 1.0)
            self.rl_engine.update_weights(agent_name, raw_score)
            
            return {
                "agent": agent_name,
                "result": result,
                "latency": latency,
                "success": success,
                "weighted_score": weighted_score
            }

    async def execute_task(self, task: str) -> Dict[str, Any]:
        """Main V3 Run Loop"""
        logger.info(f"--- INIT V3 PIPELINE: {task} ---")
        
        # Layer 1: Goal Refinement & Classification
        planning = await self._refine_and_classify_goal(task)
        complexity = planning["complexity"]
        logger.info(f"Classified Complexity: {complexity.upper()}")

        # Layer 2: Dynamic Routing
        routing_policy = self.config.get("complexity_routing", {})
        active_agents = routing_policy.get(complexity, {}).get("agents", self.all_agents[:2])
        logger.info(f"Routed to Agents: {active_agents}")

        # Layer 3: Execution (Sequential/Controlled)
        tasks = [self._run_worker(agent, planning['refined_goal']) for agent in active_agents]
        worker_results = await asyncio.gather(*tasks)

        # Layer 4: Outcome Scoring & Sorting
        scored_results = sorted(worker_results, key=lambda x: x['weighted_score'], reverse=True)

        # Layer 5: Strategy Memory Update & Deep Merge (Heavy Compute)
        merge_prompt = f"System: As JARVIS, merge the agent strategies globally. Complexity: {complexity}.\n"
        for res in scored_results:
            if res['success']:
                merge_prompt += f"\nAgent: {res['agent']} | Score: {res['weighted_score']:.1f}\n{res['result'][:400]}\n"
        
        # Heavy model via Cloud ensures pristine json merging without local OOM timeout
        final_master_plan = await self.router.generate(merge_prompt, tier="heavy", temp=0.1)

        return {
            "initial_task": task,
            "complexity": complexity,
            "planning": planning['refined_goal'][:100] + "...",
            "worker_results": scored_results,
            "final_master_plan": final_master_plan,
            "weights_snapshot": self.rl_engine.weights.copy()
        }
