"""
Main FastAPI Application Entrypoint
===================================
Constructs the JARVIS API.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from jarvis_api.config import config
from jarvis_api.startup import run_startup_sequence
from jarvis_api.shutdown import run_shutdown_sequence
from jarvis_api.middleware import RequestContextMiddleware

# Import routers
from jarvis_api.routers import chat, agent, system, memory, tools, monitor, websocket, autonomy
from jarvis_api import health

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Boot Sequence
    await run_startup_sequence()
    yield
    # Shutdown Sequence
    await run_shutdown_sequence()


def create_app() -> FastAPI:
    
    app = FastAPI(
        title=config.APP_NAME,
        version="1.0.0",
        description="Production API Gateway for the JARVIS System",
        lifespan=lifespan
    )

    # Middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"], # Tighten in production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    app.add_middleware(RequestContextMiddleware)

    # Base Health
    app.include_router(health.router)
    
    # Include grouped feature routers
    app.include_router(chat.router)
    app.include_router(agent.router)
    app.include_router(system.router)
    app.include_router(memory.router)
    app.include_router(tools.router)
    app.include_router(monitor.router)
    app.include_router(websocket.router)
    app.include_router(autonomy.router)

    return app

# Expose app for Uvicorn
app = create_app()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("jarvis_api.main:app", host=config.API_HOST, port=config.API_PORT, reload=config.DEBUG)
