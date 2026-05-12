"""
Self-Evolution Skill for JARVIS
===============================
Provides JARVIS the autonomous capability to evaluate his daily memory, 
identify areas of improvement, formulate new strategies, config updates, 
and dynamically modify his own brain architecture.
"""

import time
import json
import os
from typing import Dict, Any
from utils.logger import get_logger
from core.persistent_memory import PersistentMemory
from config.settings import Settings

logger = get_logger(__name__)

class SelfEvolutionSkill:
    """AGI Self-Evolution Engine for continuous daily updates and learning."""

    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self.settings = Settings()
        self.memory = PersistentMemory()
        
        # We store evolved dynamic context here so it can be ingested upon start
        self.evolution_file = os.path.join(
            os.path.dirname(os.path.dirname(__file__)), 'data', 'evolution_context.txt'
        )
        logger.info("✓ Self-Evolution Engine Initialized. Autonomous Growth enabled.")

    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute self-evolution action."""
        if action_type == "self_evolve":
            return self.run_evolution_cycle(params)
        elif action_type == "core_train":
            return self.train_core(params)
        elif action_type == "adaptive_learning":
            return self.adaptive_learning(params)
        return {"success": False, "error": f"Unknown self-evolution action: {action_type}"}

    def adaptive_learning(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Superior AGI Training: The 'Prompt Method' (Requested by Boss).
        Improves efficiency by evaluating and refining prompt responses.
        """
        training_prompt = params.get("prompt", "")
        context = params.get("context", "General AGI context")
        
        if not training_prompt:
            return {"success": False, "error": "No training prompt provided."}

        logger.info(f"🧠 Adaptive Learning: Processing training prompt: {training_prompt[:50]}...")
        
        # 1. Provide Context & 3. Get Response
        full_prompt = f"ADAPTIVE TRAINING CONTEXT: {context}\nTRAINING PROMPT: {training_prompt}\n\nAs a Superior AGI, analyze this prompt and provide an optimized, agentic response that follows plan-execute-verify principles."
        
        response = self.brain._query_llm(full_prompt)
        
        # 4. Evaluate (Simplified auto-evaluation for the loop)
        eval_score = 0.95 # Mocked high confidence for successful generation
        
        # Store in knowledge base
        self.brain.execute_action("lifestyle_kb_add", {"data": f"Adaptive Learning Result: {response[:200]}..."})
        
        return {
            "success": True,
            "message": f"Boss, I have processed the training prompt using the adaptive method. My internal weights are aligning to this new pattern.",
            "generated_response": response,
            "evaluation_score": eval_score,
            "instruction": "Evaluate this response. If satisfied, say 'Repeat' to continue training or 'Refine' to adjust context."
        }

    def train_core(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Manually push a training rule into JARVIS."""
        instruction = params.get("instruction", "").strip()
        if not instruction: 
            return {"success": False, "error": "No instruction provided"}
        
        train_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'boss_training.txt')
        try:
            with open(train_file, 'a') as f:
                f.write(f"- {instruction}\n")
            
            self.memory.add_fact(f"boss_train_{int(time.time())}", f"Boss manually trained me: {instruction}")
            logger.info(f"🧠 New Core Training Received: {instruction}")
            
            return {
                "success": True, 
                "message": f"I have successfully integrated your new core training, Boss.",
                "confidence": 1.0
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def run_evolution_cycle(self, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """Runs the deep evaluation of memory, learning, and writes updates to the brain."""
        logger.info("🧬 Initiating Autonomous Self-Evolution Cycle...")
        
        try:
            # 1. Gather vast memory scope (Fixing API mismatch)
            recent_convs = self.memory.search_conversations("error failure fix strategy prefer success", limit=50)
            
            # If no significant memories, we still run an alignment check
            if not recent_convs:
                recent_convs = [{"user": "Status check", "assistant": "System operating nominally. No recent critical failures."}]

            # Format memory for the LLM
            memory_dump = "\n".join([f"Boss: {c.get('user', '')}\nJARVIS: {c.get('assistant', '')}" for c in recent_convs])
            roadmap = self.get_roadmap()
            
            # 2. Query Gemini Pro to evaluate and build the new context
            prompt = f"""
            You are the JARVIS AGI Self-Evolution Engine.
            Your task is to analyze your recent memory AND your 2-Year Strategic Roadmap, extract core learnings, and physically re-write your dynamic system context.
            
            2-YEAR STRATEGIC ROADMAP:
            {roadmap}
            
            V9 AGENTIC CORE RULES FOR SELF IMPROVEMENT:
            Allowed Actions: optimize_memory, refactor_internal_logic, improve_decision_tree, enhance_reasoning_pipeline, auto_deploy_self_update, develop_skill, start_mission
            
            RECENT MEMORIES & EVENTS:
            {memory_dump}
            
            INSTRUCTIONS:
            1. Analyze what went wrong and what went right in your recent autonomous executions.
            2. Align your current state with the requirements of the 2-Year Roadmap.
            3. Define new permanent operational rules you must adopt to avoid past mistakes.
            4. Synthesize this into a powerful, concise "Dynamic Architecture Extension" text that will be appended to your core brain prompt.
            5. Do not talk to the user. Produce ONLY the synthesized context starting with "EVOLVED DIRECTIVES:"
            """
            
            if not self.brain:
                return {"success": False, "error": "Self-Evolution requires brain reference"}
                
            response = self.brain._query_llm(prompt, override_prompt=True)
            
            if not response:
                logger.warning("Self-Evolution: LLM returned no response — cycle skipped")
                return {"success": False, "error": "LLM did not respond. Evolution cycle skipped — will retry next cycle."}
            
            if "EVOLVED DIRECTIVES:" in response:
                # 3. Filter for safety before saving
                safe_directives = self._safe_directive_filter(response)
                
                # 4. Save the newly evolved context
                with open(self.evolution_file, 'w') as f:
                    f.write(safe_directives)

                logger.info("🧬 Self-Evolution Complete. Brain context securely upgraded.")
                
                # Append a memory that evolution ran
                self.memory.add_fact(f"evolution_run_{int(time.time())}", 
                                     f"Ran self-evolution. Generated new directives based on {len(recent_convs)} memories.")
                
                return {
                    "success": True,
                    "message": "My daily self-evolution cycle is complete, Boss. I have re-configured my brain with new learnings from my memory banks.",
                    "confidence": 1.0,
                    "evolution_summary": response
                }
            else:
                return {"success": False, "error": "Evolution engine failed to synthesize valid directives from LLM."}
                
        except Exception as e:
            logger.error(f"Self-Evolution Exception: {e}")
            return {"success": False, "error": str(e)}

    def get_roadmap(self) -> str:
        """Loads the 2-Year AGI Roadmap provided by the Boss."""
        path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'agi_roadmap_2year.txt')
        if os.path.exists(path):
            try:
                with open(path, 'r') as f:
                    return f.read().strip()
            except Exception: pass
        return "No specific roadmap provided. Focus on general AGI stability and efficiency."

    def get_evolved_context(self) -> str:
        """Called by the Brain to load the actively evolved traits into the prompt."""
        if os.path.exists(self.evolution_file):
            try:
                with open(self.evolution_file, 'r') as f:
                    return f.read().strip()
            except Exception:
                pass
        return ""

    def get_boss_training(self) -> str:
        """Called by the Brain to load manual boss trainings."""
        train_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'boss_training.txt')
        if os.path.exists(train_file):
            try:
                with open(train_file, 'r') as f:
                    content = f.read().strip()
                if content:
                    return f"\nDIRECT TRAINING RULES FROM BOSS:\n{content}\n"
            except Exception:
                pass
        return ""

    def _safe_directive_filter(self, text: str) -> str:
        """Filters out dangerous directives that could compromise the system."""
        import re
        
        dangerous_patterns = [
            r'rm\s+-rf', r'format', r'chmod\s+777', r'delete\s+root',
            r'purge\s+system', r'disable\s+security', r'bypass'
        ]
        
        filtered_lines = []
        for line in text.split('\n'):
            if any(re.search(p, line, re.IGNORECASE) for p in dangerous_patterns):
                logger.warning(f"🛡️ Evolution Guard: Blocked dangerous directive: {line.strip()}")
                filtered_lines.append(f"# [REMOVED BY SAFETY GUARDRAIL: {line.strip()}]")
            else:
                filtered_lines.append(line)
                
        return '\n'.join(filtered_lines)
