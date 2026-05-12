import asyncio
import aiohttp
import time
import json
import logging
import faiss
import numpy as np
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)

class Benchmark:
    def __init__(self):
        self.logs = []

    def log(self, agent: str, latency: float, length: int, success: bool):
        self.logs.append({
            "agent": agent,
            "latency": latency,
            "length": length,
            "success": success
        })

    def report(self):
        return self.logs

class AgentWeights:
    def __init__(self, agents: List[str]):
        self.weights = {agent: 1.0 for agent in agents}

    def update(self, agent: str, score: float):
        self.weights[agent] += score * 0.01

    def get_weight(self, agent: str) -> float:
        return self.weights.get(agent, 1.0)

class LightweightMemory:
    def __init__(self, dimension: int = 384):
        self.dimension = dimension
        self.index = faiss.IndexFlatL2(dimension)
        self.memory_vectors = []
        self.memory_texts = []
        
        # Super simple dummy sentence embedder simulation for performance reasons on 8GB Mac
        # In a real scenario, use sentence-transformers locally
        
    def _dummy_embed(self, text: str) -> np.ndarray:
        # A lightweight hash-based pseudo-embedding to keep it lightning fast
        np.random.seed(sum(bytearray(text[:50], 'utf-8')))
        return np.random.rand(self.dimension).astype('float32')

    def add_memory(self, text: str):
        vector = self._dummy_embed(text)
        self.memory_vectors.append(vector)
        self.memory_texts.append(text)
        self.index.add(np.array([vector]))

    def search_memory(self, query: str, k: int = 2) -> List[str]:
        if self.index.ntotal == 0:
            return []
        query_vector = self._dummy_embed(query)
        # Search the index
        try:
            D, I = self.index.search(np.array([query_vector]), k)
            return [self.memory_texts[i] for i in I[0] if i < len(self.memory_texts)]
        except Exception as e:
            logger.error(f"Memory search failed: {e}")
            return []

class JarvisOrchestrator:
    """Master Multi-Agent Orchestrator optimized for M1 8GB"""
    
    def __init__(self, ollama_url: str = "http://localhost:11434/api/generate"):
        self.ollama_url = ollama_url
        self.sem = asyncio.Semaphore(2)  # Max 2 concurrent workers to save RAM
        
        # Try to load Supreme Prompt, fallback if not exists
        try:
            with open("config/orchestration_prompt.json", "r") as f:
                self.config = json.load(f)
        except Exception:
            self.config = {
                "agent_structure": {
                    "workers": [
                        "CyberSecurity_Agent",
                        "BugHunter_Agent",
                        "Developer_Agent",
                        "Automation_Agent",
                        "Business_Strategy_Agent"
                    ]
                }
            }
            
        self.agents = self.config["agent_structure"].get("workers", [])
        self.benchmark = Benchmark()
        self.weights = AgentWeights(self.agents)
        self.memory = LightweightMemory()

    def choose_model(self, task_complexity: str) -> str:
        # We fallback to llama3:latest if others aren't available, but we respect the logic
        if task_complexity == "simple":
            return "llama3:latest" # In a perfect world: phi3:mini
        elif task_complexity == "medium":
            return "llama3:latest" # mistral:7b-instruct
        else:
            return "llama3:latest" # llama3:8b
            
    def score_output(self, text: str) -> float:
        score = 0
        if "ERROR" in text:
            return 0
        score += len(text) * 0.01
        score += text.count("step") * 2
        score += text.lower().count("optimize") * 1.5
        score += text.count("solution") * 1.0
        return score

    async def _async_call_ollama(self, prompt: str, model: str, temp: float = 0.2) -> str:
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
            except asyncio.TimeoutError:
                return "ERROR: TIMEOUT"
            except Exception as e:
                return f"ERROR: {e}"

    async def _safe_worker(self, agent_name: str, task: str) -> Dict[str, Any]:
        """Run a single worker agent safely"""
        async with self.sem:
            start = time.time()
            worker_model = self.choose_model("medium")
            
            prompt = (
                f"System: You are {agent_name}. Keep it under 150 words. Do not loop. "
                "Respond in a strictly structured format:\n"
                "agent: ...\nanalysis: ...\nsolution: ...\n\n"
                f"Task: {task}"
            )
            
            result = await self._async_call_ollama(prompt, model=worker_model, temp=0.2)
            
            # If failed, retry once with a simpler query
            if "ERROR" in result:
                logger.warning(f"[{agent_name}] timeout/error detected. Retrying with ultra-light constraints...")
                result = await self._async_call_ollama(prompt + "\nBe extremely brief.", model=worker_model, temp=0.1)
            
            end = time.time()
            latency = end - start
            success = "ERROR" not in result
            
            # Benchmark and Score
            self.benchmark.log(agent_name, latency, len(result), success)
            
            raw_score = self.score_output(result) if success else 0
            weighted_score = raw_score * self.weights.get_weight(agent_name)
            
            # Update Agent Weight Based on Performance
            self.weights.update(agent_name, raw_score)
            
            return {
                "agent": agent_name,
                "result": result,
                "latency": latency,
                "success": success,
                "score": weighted_score
            }

    async def execute_task(self, task: str) -> Dict[str, Any]:
        """Main Orchestration Loop"""
        logger.info(f"Orchestrating {len(self.agents)} agents for task: {task}")
        
        # Vector Memory Retrieve
        past_context = self.memory.search_memory(task, k=2)
        memory_str = "\\n".join(past_context) if past_context else "No prior memories."

        # Step 1: Run all workers with max 2 concurrency
        tasks = [self._safe_worker(agent, task) for agent in self.agents]
        worker_results = await asyncio.gather(*tasks)
        
        # Step 2: Score & Rank the results
        scored_results = sorted(worker_results, key=lambda x: x['score'], reverse=True)
        
        # Step 3: JARVIS Leader Merge (Using a heavier model context)
        merge_prompt = (
            f"System: JARVIS Leader Merge. Merge worker outputs into an optimized Master Plan. "
            f"Task: {task}\\nPast Memory: {memory_str}\\n\\nOutputs:\\n"
        )
        
        for res in scored_results:
            if res['success']:
                merge_prompt += f"\\n--- {res['agent']} (Score: {res['score']:.1f}) ---\\n{res['result'][:300]}"
                
        leader_model = self.choose_model("heavy")
        final_master_plan = await self._async_call_ollama(merge_prompt, model=leader_model, temp=0.2)
        
        # Store final result into memory
        if "ERROR" not in final_master_plan:
            self.memory.add_memory(f"Task: {task} | Solution: {final_master_plan[:500]}")
            
        return {
            "task": task,
            "worker_results": scored_results,
            "master_plan": final_master_plan,
            "benchmarks": self.benchmark.report()
        }
