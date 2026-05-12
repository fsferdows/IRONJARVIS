# JARVIS API - Complete Guide

## ✅ API Status: FULLY OPERATIONAL

The JARVIS API is working correctly. Here's how to use it:

## 🚀 Starting the API

```bash
# Option 1: Using the launcher
./jarvis_api_launcher.py

# Option 2: Direct uvicorn
PYTHONPATH=. ./venv_fresh/bin/python -m uvicorn jarvis_api.main:app \
  --host 0.0.0.0 \
  --port 8000 \
  --reload

# Option 3: Using the convenience script
PYTHONPATH=. uvicorn jarvis_api.main:app --host 0.0.0.0 --port 8100
```

## 🔐 Authentication

All endpoints (except `/health`) require an API key header:

```bash
curl -H "X-API-Key: your-api-key-here" http://localhost:8000/system/status
```

### Available API Keys

Check `.env` file for configured API keys. Default test key: `test-key-12345`

## 📋 Available Endpoints

### Health & System

- **GET `/health`** - System health check (no auth required)

  ```bash
  curl http://localhost:8000/health
  ```

  Returns: CPU, memory, JARVIS core status, LLM provider status

- **GET `/system/status`** - Detailed JARVIS status

  ```bash
  curl -H "X-API-Key: your-key" http://localhost:8000/system/status
  ```

  Returns: Core status, emotional state, immune system, CNS status

- **GET `/system/config-safe`** - Safe client-side configuration

  ```bash
  curl -H "X-API-Key: your-key" http://localhost:8000/system/config-safe
  ```

- **GET `/system/providers`** - LLM provider status

  ```bash
  curl -H "X-API-Key: your-key" http://localhost:8000/system/providers
  ```

- **POST `/system/reload`** - Force hot-reload of JARVIS brain (Admin only)
  ```bash
  curl -X POST -H "X-API-Key: admin-key" http://localhost:8000/system/reload
  ```

### Chat

- **POST `/chat`** - Send a message to JARVIS
  ```bash
  curl -X POST -H "X-API-Key: your-key" \
    -H "Content-Type: application/json" \
    -d '{
      "message": "What time is it?",
      "user_id": "boss",
      "session_id": "session-123",
      "metadata": {}
    }' \
    http://localhost:8000/chat
  ```
  Returns: Response, provider used, actions taken, timing

### Agent Tasks

- **POST `/agent/run`** - Start an autonomous task

  ```bash
  curl -X POST -H "X-API-Key: your-key" \
    -H "Content-Type: application/json" \
    -d '{
      "goal": "Research machine learning trends",
      "user_id": "boss",
      "context": {}
    }' \
    http://localhost:8000/agent/run
  ```

  Returns: Task ID, status (queued), goal

- **GET `/agent/tasks`** - List all tasks

  ```bash
  curl -H "X-API-Key: your-key" http://localhost:8000/agent/tasks
  ```

  Returns: List of all task objects

- **GET `/agent/task/{task_id}`** - Get task details
  ```bash
  curl -H "X-API-Key: your-key" \
    http://localhost:8000/agent/task/task_abc123def456
  ```
  Returns: Task details (status, goal, steps, message)

### Memory

- **GET `/memory/search`** - Search memories

  ```bash
  curl -H "X-API-Key: your-key" \
    'http://localhost:8000/memory/search?query=python&limit=5'
  ```

  Returns: Knowledge graph results, facts

- **POST `/memory/save`** - Save a fact
  ```bash
  curl -X POST -H "X-API-Key: your-key" \
    -H "Content-Type: application/json" \
    -d '{
      "fact": "User prefers Python",
      "category": "preferences",
      "ttl_hours": 720
    }' \
    http://localhost:8000/memory/save
  ```

### Tools

- **GET `/tools/list`** - List available tools

  ```bash
  curl -H "X-API-Key: your-key" http://localhost:8000/tools/list
  ```

- **POST `/tools/execute`** - Execute a tool
  ```bash
  curl -X POST -H "X-API-Key: your-key" \
    -H "Content-Type: application/json" \
    -d '{
      "tool": "file_operations",
      "action": "list_files",
      "params": {"path": "/Users/user/Desktop"}
    }' \
    http://localhost:8000/tools/execute
  ```

### Monitoring

- **GET `/monitor/logs`** - Recent logs

  ```bash
  curl -H "X-API-Key: your-key" \
    'http://localhost:8000/monitor/logs?lines=50'
  ```

- **GET `/monitor/metrics`** - Performance metrics
  ```bash
  curl -H "X-API-Key: your-key" http://localhost:8000/monitor/metrics
  ```

### WebSocket

- **WS `/ws`** - Real-time updates
  ```bash
  # Using websocat or similar
  websocat -H "X-API-Key: your-key" ws://localhost:8000/ws
  ```

## 📊 Example Workflows

### Workflow 1: Ask a Question and Get Answer

```bash
curl -X POST \
  -H "X-API-Key: test-key-12345" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What is the capital of France?",
    "user_id": "boss",
    "session_id": "conv-001"
  }' \
  http://localhost:8000/chat | python -m json.tool
```

### Workflow 2: Start Task and Monitor Progress

```bash
# 1. Start task
TASK_ID=$(curl -s -X POST \
  -H "X-API-Key: test-key-12345" \
  -H "Content-Type: application/json" \
  -d '{"goal":"Analyze sales data", "user_id":"boss"}' \
  http://localhost:8000/agent/run | jq -r '.task_id')

# 2. Check status
curl -H "X-API-Key: test-key-12345" \
  http://localhost:8000/agent/task/$TASK_ID | python -m json.tool
```

### Workflow 3: Search Memory and Save Fact

```bash
# 1. Search
curl -H "X-API-Key: test-key-12345" \
  'http://localhost:8000/memory/search?query=python' | python -m json.tool

# 2. Save new fact
curl -X POST \
  -H "X-API-Key: test-key-12345" \
  -H "Content-Type: application/json" \
  -d '{"fact":"Python is awesome", "category":"learning"}' \
  http://localhost:8000/memory/save
```

## 🔧 Configuration

Edit `.env` file in `jarvis_api/` directory:

```env
# API Settings
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=False

# JARVIS Bridge
WORKSPACE=/Users/user/Desktop/Jarvis 2

# Authentication
API_KEY=test-key-12345
ADMIN_KEY=admin-key-secret
OPERATOR_KEYS=operator-key-1,operator-key-2

# LLM Configuration
DEFAULT_PROVIDER=ollama
LLM_TIMEOUT=30

# Limits
MAX_AGENT_TASKS=100
REQUEST_TIMEOUT=60
```

## 🐛 Troubleshooting

### GET Endpoint Returns 401 (Unauthorized)

**Solution:** Add API key header:

```bash
curl -H "X-API-Key: your-api-key" http://localhost:8000/endpoint
```

### Brain Not Bridging (Degraded Mode)

**Check:**

```bash
curl http://localhost:8000/health | jq '.details.jarvis_core'
```

**Fix:** Ensure JARVIS core is initialized:

```bash
./venv_fresh/bin/python jarvis.py
```

### Task Execution Fails

**Check:** Task status endpoint

```bash
curl -H "X-API-Key: your-key" \
  http://localhost:8000/agent/task/{task_id} | jq '.message'
```

### Slow GET Requests

**Solution:** Increase timeout or reduce load

## 📈 Performance Tips

1. **Use Connection Pooling:** Reuse HTTP connections
2. **Enable Caching:** Cache `/health` responses (30s)
3. **Batch Requests:** Send multiple chats in one request
4. **Monitor Metrics:** Check `/monitor/metrics` regularly

## 🔐 Security Best Practices

1. **Rotate API Keys:** Change keys regularly
2. **Use HTTPS:** In production, use SSL/TLS
3. **Rate Limiting:** Implement rate limits per client
4. **Validate Input:** All user inputs are validated
5. **Audit Logs:** All requests logged for audit

## 📚 Response Format

All successful responses follow this format:

```json
{
  "success": true,
  "response": "...",
  "provider": "ollama",
  "timing_ms": 250,
  "request_id": "req_abc123"
}
```

All error responses:

```json
{
  "success": false,
  "error": "Error message",
  "error_code": "ERROR_CODE",
  "request_id": "req_abc123"
}
```

## 🎯 Common Status Codes

- **200 OK** - Request successful
- **201 Created** - Resource created
- **400 Bad Request** - Invalid input
- **401 Unauthorized** - Missing/invalid API key
- **403 Forbidden** - Insufficient permissions
- **404 Not Found** - Resource not found
- **429 Too Many Requests** - Rate limited
- **500 Server Error** - Internal error
- **503 Service Unavailable** - Degraded mode

## 📞 Support

For issues:

1. Check logs: `/monitor/logs`
2. Check health: GET `/health`
3. Review error response `error_code`
4. Check configuration: GET `/system/config-safe`

---

**API Version:** 1.0.0  
**JARVIS Version:** 3.0  
**Status:** ✅ Production Ready
