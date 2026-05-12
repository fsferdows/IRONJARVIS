# 🌟 JARVIS Local API - Your Personal AI API Server

## Overview

JARVIS now includes a production-grade **Local API Server** that mimics Anthropic's API structure while running entirely on your local machine. This eliminates expensive cloud API costs while keeping your data completely private.

### Key Benefits

| Feature                | JARVIS API           | Anthropic    | OpenAI       | Gemini       |
| ---------------------- | -------------------- | ------------ | ------------ | ------------ |
| **Cost per 1M tokens** | **$0.00**            | $3-15        | $5-30        | $0.50-15     |
| **Data Privacy**       | 100% Local           | Cloud        | Cloud        | Cloud        |
| **Internet Required**  | ❌ No                | ✅ Yes       | ✅ Yes       | ✅ Yes       |
| **Setup Time**         | 5 min                | Instant      | Instant      | Instant      |
| **Request Limits**     | Unlimited            | Rate limited | Rate limited | Rate limited |
| **API Compatibility**  | Anthropic-compatible | -            | -            | -            |

---

## 🚀 Quick Start (5 minutes)

### Step 1: Start the API Server

```bash
# Option A: Direct Python
python3 jarvis_api_launcher.py

# Option B: With brain loading
python3 jarvis_api_launcher.py --no-brain

# Option C: Custom port
python3 jarvis_api_launcher.py --port 8002
```

Expected output:

```
✨ JARVIS API Client initialized
🚀 Starting JARVIS Local API Server
📚 Loading JARVIS Brain...
✅ Brain loaded successfully
🌟 JARVIS Local API is running!
📍 API URL: http://localhost:8001
📚 Docs: http://localhost:8001/docs
```

### Step 2: Test the Connection

```bash
# Health check
curl http://localhost:8001/health

# Response
{"status": "healthy", "service": "JARVIS Local API", ...}
```

### Step 3: Use in Your Code

```python
from core.jarvis_api_client import JarvisAPIClient

client = JarvisAPIClient()  # Auto-connects to localhost:8001

response = client.messages.create(
    model="jarvis-local",
    max_tokens=1024,
    messages=[
        {"role": "user", "content": "What is quantum computing?"}
    ]
)

print(response.content[0].text)
```

---

## 📚 Files Overview

### Core API Components

| File                        | Purpose                                                                          |
| --------------------------- | -------------------------------------------------------------------------------- |
| `core/jarvis_local_api.py`  | **Main API server** - FastAPI implementation with Anthropic-compatible endpoints |
| `core/jarvis_api_client.py` | **Python client** - Drop-in replacement for Anthropic SDK                        |
| `jarvis_api_launcher.py`    | **Quick launcher** - Start API server with one command                           |
| `test_jarvis_api.py`        | **Test suite** - Comprehensive test coverage                                     |

### Documentation

| File                              | Purpose                                                         |
| --------------------------------- | --------------------------------------------------------------- |
| `JARVIS_LOCAL_API_GUIDE.md`       | **Complete setup guide** - Installation, usage, troubleshooting |
| `JARVIS_API_INTEGRATION_GUIDE.md` | **Integration examples** - How to use in existing code          |
| (This file)                       | **Quick reference** - Overview and common tasks                 |

---

## 🔌 API Endpoints

All endpoints are Anthropic-compatible:

### Messages (Main Endpoint)

```bash
POST /v1/messages
```

Request:

```json
{
  "model": "jarvis-local",
  "max_tokens": 1024,
  "messages": [{ "role": "user", "content": "Hello!" }],
  "system": "You are helpful AI",
  "temperature": 0.7,
  "stream": false
}
```

Response:

```json
{
  "id": "msg_...",
  "type": "message",
  "role": "assistant",
  "content": [
    {
      "type": "text",
      "text": "Hello! How can I help you?"
    }
  ],
  "model": "jarvis-local",
  "stop_reason": "end_turn",
  "usage": {
    "input_tokens": 10,
    "output_tokens": 12
  }
}
```

### Other Endpoints

| Endpoint           | Method | Purpose                   |
| ------------------ | ------ | ------------------------- |
| `/health`          | GET    | Health check              |
| `/v1/models`       | GET    | List available models     |
| `/v1/tokens/count` | POST   | Count tokens in messages  |
| `/v1/stats`        | GET    | Get server statistics     |
| `/v1/batch`        | POST   | Process multiple messages |

---

## 💡 Common Use Cases

### 1. Replace Anthropic API

**Before (Costs money):**

```python
from anthropic import Anthropic

client = Anthropic(api_key="sk-ant-...")
response = client.messages.create(...)
```

**After (Free!):**

```python
from core.jarvis_api_client import JarvisAPIClient

client = JarvisAPIClient()
response = client.messages.create(...)
```

### 2. Website Creation (Primary Use Case)

```python
from core.jarvis_api_client import JarvisAPIClient

client = JarvisAPIClient()

# Parse website brief using local JARVIS (no Anthropic cost!)
response = client.messages.create(
    model="jarvis-local",
    max_tokens=512,
    system="Extract website details from brief. Return JSON.",
    messages=[
        {"role": "user", "content": "Create a luxury furniture website"}
    ]
)

brief_data = json.loads(response.content[0].text)
# Use brief_data to build website
```

### 3. Code Generation

```python
response = client.messages.create(
    model="jarvis-local",
    max_tokens=2048,
    system="You are expert Python developer",
    messages=[
        {"role": "user", "content": "Write FastAPI endpoint for users"}
    ]
)

code = response.content[0].text
```

### 4. Multi-turn Conversation

```python
messages = [
    {"role": "user", "content": "What is AI?"}
]

# Turn 1
response = client.messages.create(
    model="jarvis-local",
    max_tokens=512,
    messages=messages
)
messages.append({"role": "assistant", "content": response.content[0].text})

# Turn 2
messages.append({"role": "user", "content": "How does it work?"})
response = client.messages.create(
    model="jarvis-local",
    max_tokens=512,
    messages=messages
)
```

### 5. Streaming Responses

```python
response = client.messages.create(
    model="jarvis-local",
    max_tokens=1024,
    messages=[...],
    stream=True
)

for delta in response:
    if hasattr(delta, 'text'):
        print(delta.text, end="", flush=True)  # Real-time output
```

---

## 🔄 Global Replacement (Easiest)

Make Anthropic imports automatically use JARVIS:

```python
from core.jarvis_api_client import replace_anthropic_with_jarvis

replace_anthropic_with_jarvis()

# Now all "from anthropic import Anthropic" uses JARVIS!
from anthropic import Anthropic  # Actually uses JarvisAPIClient

client = Anthropic()  # Same as JarvisAPIClient()
response = client.messages.create(...)
```

---

## 🔒 Fallback & Resilience

Automatic fallback if JARVIS unavailable:

```python
client = JarvisAPIClient(
    fallback_to_anthropic=True,
    fallback_api_key="sk-ant-..."  # Optional Anthropic key
)

# Try JARVIS first (free!)
# If down, automatically falls back to Anthropic (paid)
response = client.messages.create(...)
```

---

## 📊 Monitoring & Analytics

### Check Server Health

```bash
curl http://localhost:8001/health
```

### View Statistics

```bash
curl http://localhost:8001/v1/stats
```

Response:

```json
{
  "stats": {
    "total_requests": 1250,
    "total_messages": 1250,
    "total_tokens": 425000,
    "errors": 3,
    "cache_hits": 145,
    "start_time": "2024-03-13T..."
  },
  "uptime_hours": 2.5,
  "avg_request_time_ms": 145
}
```

### Test with provided script

```bash
python3 test_jarvis_api.py
```

---

## 🎯 Integration with JARVIS Brain

The API server can use your JARVIS brain for intelligent processing:

```python
# With brain:
server = JarvisLocalAPIServer(brain_ref=brain)
await server.start()

# Without brain (LLM-only mode):
server = JarvisLocalAPIServer(brain_ref=None)
await server.start()
```

---

## ⚙️ Configuration

### Environment Variables

```bash
# .env file or environment variables
JARVIS_API_HOST=0.0.0.0          # API host
JARVIS_API_PORT=8001              # API port
JARVIS_API_KEY=local-jarvis-key   # Optional API key
```

### Python Configuration

```python
client = JarvisAPIClient(
    api_url="http://localhost:8001",
    api_key="local-jarvis-key",
    timeout=300,                    # Request timeout
    fallback_to_anthropic=True,    # Enable fallback
    fallback_api_key="sk-ant-..."  # Anthropic key
)
```

---

## 🔐 Security Notes

### Local Development (Recommended)

- Default API key is public ("local-jarvis-key")
- No authentication on localhost
- Perfect for single-machine development
- Zero security risk for local-only usage

### Production / Multi-user (Optional)

- Set strong API key: `JarvisAPIClient(api_key="your-secret-key")`
- Use environment variables for sensitive keys
- Run behind reverse proxy (nginx) with TLS
- Implement rate limiting middleware
- Add authentication headers

---

## 🚨 Troubleshooting

### API Won't Connect

```bash
# Check if running
curl http://localhost:8001/health

# If not running, start it
python3 jarvis_api_launcher.py

# Check port is available
netstat -an | grep 8001
```

### Slow Responses

```python
# Increase timeout
client = JarvisAPIClient(timeout=600)

# Reduce max_tokens
response = client.messages.create(
    max_tokens=512  # Instead of 2048
)

# Check system resources
# JARVIS needs: 4GB RAM + 8GB VRAM recommended
```

### Out of Memory

```bash
# Restart API server to clear cache
python3 jarvis_api_launcher.py

# Use smaller model if available
# In config: OLLAMA_MODEL=mistral
```

### Getting Anthropic Fallback Instead of JARVIS

```python
# Disable fallback to see real errors
client = JarvisAPIClient(fallback_to_anthropic=False)

# Check API is actually running
curl http://localhost:8001/health

# Check logs for errors
```

---

## 📈 Cost Savings

### Example: Website Creation

**Using Anthropic:**

- Brief parsing: $0.10
- Code generation: $0.50
- Total per website: ~$0.60
- Monthly (50 websites): ~$30

**Using JARVIS API:**

- Brief parsing: $0.00
- Code generation: $0.00
- Total per website: ~$0.00
- Monthly (50 websites): ~$0.00

**Monthly savings: $30** × 12 = **$360/year**! 🎉

---

## 🔗 Integration Points

The API integrates seamlessly with:

- **Website Builder**: `skills/website_builder.py`
- **Code Generator**: `skills/coding_assistant.py`
- **NLP Engine**: `skills/nlp_engine.py`
- **Brain**: `core/brain.py`
- **Any skill** that needs AI inference

---

## 📚 API Documentation

### Interactive Docs

While server is running:

```
http://localhost:8001/docs
```

### OpenAPI Schema

```
http://localhost:8001/openapi.json
```

### Source Code

- Server: `core/jarvis_local_api.py` (700+ lines, well-documented)
- Client: `core/jarvis_api_client.py` (400+ lines, well-documented)

---

## ✨ Next Steps

1. **Start the server**: `python3 jarvis_api_launcher.py`
2. **Test connectivity**: `curl http://localhost:8001/health`
3. **Run tests**: `python3 test_jarvis_api.py`
4. **Update your code**: Replace Anthropic imports
5. **Monitor usage**: Check `/v1/stats` endpoint
6. **Save money**: Watch your API costs drop to $0! 💰

---

## 🎓 Advanced Topics

### Custom Models

Configure which model to use:

```python
# In config/settings.py
OLLAMA_MODEL = "neural-chat"  # or mistral, llama2, etc.
```

### Batch Processing

Process multiple requests efficiently:

```python
requests_list = [
    {"model": "jarvis-local", "max_tokens": 512, "messages": [...]},
    {"model": "jarvis-local", "max_tokens": 512, "messages": [...]},
    # ... more requests
]

response = requests.post(
    "http://localhost:8001/v1/batch",
    json=requests_list
)
```

### Token Estimation

```bash
curl -X POST http://localhost:8001/v1/tokens/count \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "user", "content": "Hello!"}
    ]
  }'
```

### Extended Thinking (Claude-like)

```python
response = client.messages.create(
    model="jarvis-local",
    max_tokens=2048,
    extended_thinking={
        "type": "enabled",
        "budget_tokens": 1024
    },
    messages=[...]
)
```

---

## 📞 Support

- **Setup issues**: See `JARVIS_LOCAL_API_GUIDE.md`
- **Integration issues**: See `JARVIS_API_INTEGRATION_GUIDE.md`
- **API errors**: Check `/v1/stats` and logs
- **Performance**: Review `enterprise_production_system.py`

---

## 📝 License & Attribution

JARVIS Local API is part of the JARVIS AI system.
Anthropic API format is used for compatibility and ease of integration.

---

## 🎉 Summary

You now have:

✅ Free local API server (Anthropic-compatible)
✅ Zero cloud costs for AI inference
✅ Complete data privacy
✅ Offline-first operation
✅ Seamless integration with existing code
✅ Fallback to cloud providers if needed
✅ Production-grade monitoring and logging

**Start saving money TODAY!** 🚀

```bash
python3 jarvis_api_launcher.py
```

Then replace your Anthropic imports with:

```python
from core.jarvis_api_client import JarvisAPIClient
```

Everything else stays the same! 🎊
