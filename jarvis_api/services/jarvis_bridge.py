"""
JARVIS Bridge Service
=====================
This adapter layer safely imports and wraps the existing JARVIS brain,
acting as a facade so the API and core JARVIS remain decoupled.
"""
import sys
import threading
from typing import Dict, Any, Optional

from jarvis_api.config import config
from jarvis_api.exceptions import BridgeError
from jarvis_api.logging_config import get_logger

logger = get_logger("bridge")

# Global variables for lazy initialization
_jarvis_brain = None
_jarvis_lock = threading.Lock()
_jarvis_initialized = False

def initialize_brain() -> bool:
    """
    Lazily import and initialize the main JARVIS brain.
    We do this lazily so if the existing codebase breaks, the API still runs in degraded mode.
    """
    global _jarvis_brain, _jarvis_initialized
    
    if _jarvis_initialized:
        return _jarvis_brain is not None
        
    with _jarvis_lock:
        if _jarvis_initialized:
            return _jarvis_brain is not None
            
        logger.info("Initializing connection to JARVIS core brain...")
        
        try:
            # Add workspace to path to allow imports from core JARVIS
            if config.WORKSPACE not in sys.path:
                sys.path.insert(0, config.WORKSPACE)
                
            # Safely import the main JARVIS brain
            from core.brain import JarvisBrain
            
            _jarvis_brain = JarvisBrain()
            _jarvis_initialized = True
            logger.info("✅ JARVIS Brain successfully bridged")
            return True
            
        except Exception as exc:
            logger.error(f"❌ Failed to bridge to JARVIS Brain: {str(exc)}", exc_info=True)
            _jarvis_initialized = True
            _jarvis_brain = None
            return False

def get_brain() -> Any:
    """Get the JARVIS brain instance, raising BridgeError if unavailable."""
    if not _jarvis_initialized:
        initialize_brain()
        
    if _jarvis_brain is None:
        raise BridgeError("JARVIS core brain failed to load — operating in degraded mode")
        
    return _jarvis_brain


# ── Facade Methods ─────────────────────────────────────────────────────────

async def process_chat(message: str, session_id: Optional[str] = None, 
                 user_id: str = "boss", metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Pass a chat message to JARVIS's process_command loop."""
    brain = get_brain()
    
    # We build a tiny context object for session context if needed
    context = []
    if session_id:
        context.append({"role": "system", "content": f"Session ID: {session_id}"})
    if metadata:
         context.append({"role": "system", "content": f"Metadata: {metadata}"})
         
    try:
        # Use existing brain logic (which handles intent routing, fast parse, LLM, actions)
        result = await brain.process_command(message, context=context)
        return result
    except Exception as exc:
        logger.error(f"Brain failed to process command: {exc}", exc_info=True)
        raise BridgeError(f"Error processing command in core: {exc}")


async def run_agent_task(goal: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Directly start an agentic task via the Mission Control or Agent Engine."""
    brain = get_brain()
    try:
        if hasattr(brain, 'agent_mode') and getattr(brain, 'agent_mode'):
            # V2 Agent Mode (Screen Control)
            return brain.agent_mode.execute_goal(goal)
        elif hasattr(brain, 'agent_engine'):
            # V1 Agent Engine (Headless Plan -> Exec)
            plan = brain.agent_engine.create_plan(goal)
            return await brain.agent_engine.execute_plan(plan)
        else:
            raise BridgeError("Agent systems are offline or unavailable in core")
    except Exception as exc:
         raise BridgeError(f"Agent engine error: {exc}")


def get_system_status() -> Dict[str, Any]:
    """Extract health metrics from the CNS and Brain."""
    if not _jarvis_initialized:
        initialize_brain()
        
    if _jarvis_brain is None:
        return {"status": "offline", "cns_health": "unknown", "soul": "unknown"}
        
    brain = _jarvis_brain
    
    cns_status = {}
    if hasattr(brain, 'cns') and brain.cns:
        try:
            cns_status = brain.cns.get_full_status()
        except:
             pass
             
    vitals = cns_status.get("vitals", {})
    
    return {
        "status": "online",
        "llm_backend": getattr(brain, "llm_backend", "unknown"),
        "offline_mode": getattr(brain, "offline_mode", False),
        "uptime": vitals.get("uptime_minutes", 0),
        "health_score": vitals.get("health_score", 100),
        "emotional_state": vitals.get("emotional_state", "neutral"),
        "immune_system": "active" if hasattr(brain, 'self_heal') else "offline",
        "cns": "active" if hasattr(brain, 'cns') and brain.cns else "offline"
    }


def search_memory(query: str, top_k: int = 5) -> Dict[str, Any]:
    """Interface with persistent memory/KG."""
    brain = get_brain()
    
    results = []
    
    # 1. Check Knowledge Graph
    if hasattr(brain, 'knowledge_graph'):
        kg_res = brain.knowledge_graph.search(query, limit=top_k)
        for r in kg_res:
            results.append({"source": "kg", "content": r.get('properties', {})})
            
    # 2. Check Persistent Memory Facts
    if hasattr(brain, 'persistent_memory'):
        pm_res = brain.persistent_memory.search_facts(query, limit=top_k)
        for key, val in pm_res:
            results.append({"source": "fact", "key": key, "content": val})
            
    return {"query": query, "results": results}


def execute_action(action: str, params: Dict[str, Any], is_admin: bool = False) -> Any:
    """Execute a single atomic tool action from the core skillset."""
    brain = get_brain()
    
    # We need to reach into the skill router or CNS to execute a raw action.
    # We emulate what TelegramListener does: ask the CNS/router for execution.
    try:
        if not is_admin:
            from core.action_validator import validate_action
            val = validate_action(action, params)
            if not val.get("allowed"):
                raise BridgeError(f"Action validation failed: {val.get('reason')}")
            
        # Try routing to skills via the Brain's action router
        if hasattr(brain, 'execute_action'):
             return brain.execute_action(action, params)
             
        raise BridgeError("Could not route action: Brain execution engine offline")
    except Exception as exc:
        raise BridgeError(f"Execute action failed: {str(exc)}")
