"""
Startup Hooks
=============
Boot sequence for the JARVIS API, warming models and loading configurations.
"""
import asyncio
from jarvis_api.config import config
from jarvis_api.logging_config import get_logger, setup_logging
from jarvis_api.services.ollama_client import ollama

logger = get_logger("startup")

async def run_startup_sequence():
    """Initialize system on boot gracefully."""
    setup_logging(config.LOG_LEVEL)
    logger.info("=".ljust(50, "="))
    logger.info(f"🚀 Booting {config.APP_NAME} Platform")
    logger.info(f"🔧 Workspace: {config.WORKSPACE}")
    logger.info("=".ljust(50, "="))
    
    # 1. Warm up Ollama locally if available
    logger.info("Probing local Ollama heartbeat...")
    is_health = await ollama.is_healthy()
    if is_health:
        logger.info(f"✅ Ollama Local Backend is ONLINE on {ollama.base_url}")
        try:
             models = await ollama.list_models()
             if config.OLLAMA_DEFAULT_MODEL in models:
                 logger.info(f"✅ Found primary model: {config.OLLAMA_DEFAULT_MODEL}")
             else:
                 logger.warning(f"⚠️ Primary model '{config.OLLAMA_DEFAULT_MODEL}' NOT found locally. Attempting pull or fallback may fail.")
        except:
             pass
    else:
        logger.warning("❌ Ollama Local Backend is OFFLINE or unreachable. The API will enter DEGRADED MODE unless cloud APIs are enabled.")
        
    # 2. Schedule lazy initialization of the JARVIS Python Core
    # We do this slightly after boot so the HTTP server binds fast
    logger.info("Scheduling JARVIS Core lazy bridging...")
    loop = asyncio.get_running_loop()
    loop.call_later(2.0, _trigger_jarvis_bridge_init)
    

def _trigger_jarvis_bridge_init():
    from jarvis_api.services.jarvis_bridge import initialize_brain
    
    # Do the massive import in a background thread to not hang asyncio
    import threading
    t = threading.Thread(target=initialize_brain, daemon=True)
    t.start()
