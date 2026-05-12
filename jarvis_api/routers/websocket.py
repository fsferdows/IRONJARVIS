"""
WebSocket API
=============
Streams task updates and provider status mirroring the HUD.
"""
import asyncio
import json
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from jarvis_api.logging_config import get_logger
from jarvis_api.services.task_service import store

logger = get_logger("websocket")
router = APIRouter(prefix="/ws", tags=["WebSocket"])

# Very simple unauthenticated broadcast for HUD compatibility
active_connections = []

@router.websocket("/events")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    active_connections.append(websocket)
    try:
        while True:
            # Broadcast state tick occasionally
            await asyncio.sleep(5)
            payload = {
                "type": "tasks_update",
                "tasks": store.list_all()
            }
            await websocket.send_text(json.dumps(payload))
            
    except WebSocketDisconnect:
        active_connections.remove(websocket)
        logger.info("Client disconnected from WebSocket stream")
