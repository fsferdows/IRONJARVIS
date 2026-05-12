"""
Health Monitoring Service
=========================
Rolls up system health metrics across JARVIS components and LLM providers.
"""
import psutil
import time
from typing import Dict, Any

from jarvis_api.config import config
from jarvis_api.services.jarvis_bridge import get_system_status
from jarvis_api.services.llm_router import router

START_TIME = time.time()

def get_full_health() -> Dict[str, Any]:
    
    # 1. Base OS metrics
    cpu_percent = psutil.cpu_percent(interval=0.1)
    mem = psutil.virtual_memory()
    
    # 2. JARVIS Core status
    try:
        core_status = get_system_status()
    except Exception as e:
        core_status = {"status": "degraded", "error": str(e)}
        
    # 3. Provider status
    provider_reports = router.get_status_report()
    healthy_providers = sum(1 for p in provider_reports if p["status"] == "available")
    
    is_healthy = core_status.get("status") == "online" and healthy_providers > 0
    
    return {
        "healthy": is_healthy,
        "details": {
            "uptime_seconds": int(time.time() - START_TIME),
            "os_metrics": {
                "cpu_percent": cpu_percent,
                "memory_used_mb": int(mem.used / 1024 / 1024),
                "memory_percent": mem.percent
            },
            "jarvis_core": core_status,
            "llm_providers": {
                "total": len(provider_reports),
                "available": healthy_providers,
                "degraded_mode": healthy_providers == 0,
                "reports": provider_reports
            }
        }
    }
    
