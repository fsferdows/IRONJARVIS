# JARVIS API Platform 🚀

A production-grade FastAPI gateway transforming the local JARVIS core engine into a scalable, networked AI OS platform. This API enables web dashboards, mobile apps, telegram bots, and automation scripts to interact with your single, unified JARVIS Brain.

## 🏗 Architecture

The API uses an **Adapter/Facade Pattern** to safely wrap the monolithic core JARVIS Python engine without breaking its existing functionality.

```
┌────────────────────────────────────────────────────────┐
│                   External Clients                     │
│  (Web Dashboard, Extensions, Scripts, Mobile Apps)     │
└───────────────────────┬────────────────────────────────┘
                        ▼ REST / WebSockets
┌────────────────────────────────────────────────────────┐
│                   JARVIS FASTAPI                       │
│    Auth ➔ Middleware ➔ Routers ➔ Core Sub-Services     │
│             (Health, Tools, Memory, Agent)             │
└───────────────────────┬────────────────────────────────┘
                        ▼ Method Calls (Lazy Loaded)
┌────────────────────────────────────────────────────────┐
│                   JARVIS BRIDGE                        │
│   (Synchronizes threads, catches unhandled failures)   │
└───────────────────────┬────────────────────────────────┘
                        ▼ Direct Imports
┌────────────────────────────────────────────────────────┐
│                  CORE JARVIS ENGINE                    │
│      Brain ➔ CNS ➔ Agent Engine ➔ Skills ➔ Memory      │
└────────────────────────────────────────────────────────┘
```

## ✨ Key Features
- **Zero-Modification Bridge:** Connects to the existing JARVIS backend lazily. If JARVIS crashes, the API remains up in *Degraded Mode*.
- **Role-Based Auth (RBAC):** Bearer-token auth with User, Operator, and Admin tiers.
- **Circuit-Breaker LLM Fallbacks:** Primed to primarily use localhost Ollama. Falls back seamlessly to Groq, Gemini, OpenAI if Ollama hangs.
- **Autonomous Subroutines:** The `/agent/run` endpoint kicks off background tasks matching the `Boss -> Mission Control` CLI workflow.
- **JSON Structured Logging:** Production-ready `logger` exporting ISO timestamps, `request_id`, and timing latency.
- **Safety First:** Strict whitelisting for raw tool executions and anti-path-traversal on memory searches.

## 🛠 Installation

Requirements: Python 3.9+, existing JARVIS workspace.

### 1. Configure the Environment
```bash
cd jarvis_api
cp .env.example .env
# Edit .env to add your JARVIS_API_KEY and JARVIS_ADMIN_API_KEY
```

### 2. Install Dependencies
Assuming JARVIS base dependencies are installed. You will just need FastAPI add-ons.
```bash
# From workspace root
pip install fastapi uvicorn pydantic httpx python-dotenv
```

## 🚀 Running the API

Start the Uvicorn server (which will boot the FastAPI app and lazily connect the JARVIS core).

```bash
# Run from the workspace root (e.g. ~/Desktop/Jarvis 2)
# Adds the current dir to PYTHONPATH automatically.
PYTHONPATH=. uvicorn jarvis_api.main:app --host 0.0.0.0 --port 8100 --reload
```

## 🧪 Testing the Endpoints

### Health check (Unauthenticated)
```bash
curl http://localhost:8100/health
```

### Send a standard chat (User Role)
```bash
curl -X POST http://localhost:8100/chat \
  -H "Authorization: Bearer jarvis-dev-key-change-me" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Who are you and what time is it?",
    "session_id": "cli_test_1"
  }'
```

### Spawn a background Agent Task (Admin Role required)
```bash
curl -X POST http://localhost:8100/agent/run \
  -H "Authorization: Bearer jarvis-admin-key-change-me" \
  -H "Content-Type: application/json" \
  -d '{
    "goal": "Scan the logs directory and summarize the latest 5 errors.",
    "context": { "priority": "high" }
  }'
```

### Check System Status
```bash
curl -X GET http://localhost:8100/system/status \
  -H "Authorization: Bearer jarvis-dev-key-change-me"
```

## 🔐 Security Guide
- **NEVER** expose the `/tools/run` endpoint publicly without Admin auth enforcement.
- Keep `ALLOW_SHELL_EXECUTION=false` in `.env`.
- Ensure Uvicorn runs behind a reverse proxy (Nginx / Cloudflare Tunnel) if exposing to the internet.
- Configure `MAX_AGENT_TASKS=20` to prevent RAM-exhaustion DoS attacks.

## ⚙️ Development & Testing
Run pytest:
```bash
PYTHONPATH=. pytest jarvis_api/tests/ -v
```
