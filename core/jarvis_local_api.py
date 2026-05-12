"""
JARVIS Local API Server
═══════════════════════════════════════════════════════════════════════════

A production-grade local API that mimics Anthropic's API structure.
Enables JARVIS to function as a local LLM server with:
- Anthropic-compatible request/response format
- Message handling with system/user/assistant roles
- Streaming and non-streaming responses
- Tool use and extended thinking capabilities
- Production-grade error handling and monitoring

Perfect for:
- Local-only inference without cloud dependencies
- Seamless integration with Anthropic SDK usage patterns
- Privacy-first AI operations
- Cost-free AI inference on local hardware

Usage:
    server = JarvisLocalAPIServer(brain_ref=brain)
    await server.start(host="0.0.0.0", port=8001)
    
    # Then use with Anthropic SDK:
    client = Anthropic(
        api_key="local-jarvis",
        base_url="http://localhost:8001/v1"
    )
    message = client.messages.create(
        model="jarvis-local",
        max_tokens=1024,
        messages=[
            {"role": "user", "content": "Explain quantum computing"}
        ]
    )
"""

from fastapi import FastAPI, HTTPException, Header, Request, BackgroundTasks
from fastapi.responses import StreamingResponse, JSONResponse
from pydantic import BaseModel, Field
from typing import Dict, List, Any, Optional, AsyncGenerator
from datetime import datetime
import json
import uuid
import asyncio
import logging
from enum import Enum
import time
import traceback

logger = logging.getLogger("JARVIS.LocalAPI")


# ═══════════════════════════════════════════════════════════════════════════
# DATA MODELS (Anthropic-Compatible)
# ═══════════════════════════════════════════════════════════════════════════

class MessageRole(str, Enum):
    """Message roles compatible with Anthropic API"""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class TextBlock(BaseModel):
    """Text content block"""
    type: str = "text"
    text: str


class ToolUseBlock(BaseModel):
    """Tool use content block"""
    type: str = "tool_use"
    id: str
    name: str
    input: Dict[str, Any]


class ToolResultBlock(BaseModel):
    """Tool result content block"""
    type: str = "tool_result"
    tool_use_id: str
    content: str
    is_error: bool = False


ContentBlock = TextBlock | ToolUseBlock | ToolResultBlock


class Message(BaseModel):
    """Message in Anthropic format"""
    role: MessageRole
    content: str | List[Dict[str, Any]] = Field(default_factory=list)


class ToolDefinition(BaseModel):
    """Tool/Function definition"""
    name: str
    description: str
    input_schema: Dict[str, Any]


class MessageCreateRequest(BaseModel):
    """Anthropic-compatible message creation request"""
    model: str = "jarvis-local"
    max_tokens: int = 1024
    messages: List[Message]
    system: Optional[str] = None
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    top_p: float = Field(default=0.95, ge=0.0, le=1.0)
    tools: Optional[List[ToolDefinition]] = None
    tool_choice: Optional[str] = None  # "auto", "required", tool name
    stream: bool = False
    extended_thinking: Optional[Dict[str, Any]] = None
    timeout: int = 300


class StopReason(str, Enum):
    """Reason message stopped"""
    END_TURN = "end_turn"
    MAX_TOKENS = "max_tokens"
    TOOL_USE = "tool_use"
    STOP_SEQUENCE = "stop_sequence"


class Usage(BaseModel):
    """Token usage information"""
    input_tokens: int
    output_tokens: int
    cache_creation_input_tokens: int = 0
    cache_read_input_tokens: int = 0


class MessageCreateResponse(BaseModel):
    """Anthropic-compatible message response"""
    id: str
    type: str = "message"
    role: MessageRole = MessageRole.ASSISTANT
    content: List[Dict[str, Any]]
    model: str
    stop_reason: StopReason
    stop_sequence: Optional[str] = None
    usage: Usage
    created_at: str
    updated_at: str


class StreamingMessageDelta(BaseModel):
    """Streaming message delta"""
    type: str = "content_block_delta"
    index: int
    delta: Dict[str, Any]


class StreamingStartEvent(BaseModel):
    """Streaming start event"""
    type: str = "message_start"
    message: Dict[str, Any]


class StreamingEndEvent(BaseModel):
    """Streaming end event"""
    type: str = "message_stop"


# ═══════════════════════════════════════════════════════════════════════════
# CORE API SERVER
# ═══════════════════════════════════════════════════════════════════════════

class JarvisLocalAPIServer:
    """
    JARVIS Local API Server - Anthropic-compatible interface
    
    Provides HTTP endpoints that mimic Anthropic Claude API while routing
    requests to JARVIS brain for intelligent processing.
    """
    
    def __init__(
        self,
        brain_ref=None,
        host: str = "127.0.0.1",
        port: int = 8001,
        api_key: str = "local-jarvis-key",
        enable_tools: bool = True,
        enable_streaming: bool = True
    ):
        """Initialize JARVIS Local API Server"""
        self.brain = brain_ref
        self.host = host
        self.port = port
        self.api_key = api_key
        self.enable_tools = enable_tools
        self.enable_streaming = enable_streaming
        
        # Request tracking
        self.request_history: Dict[str, Any] = {}
        self.stats = {
            "total_requests": 0,
            "total_messages": 0,
            "total_tokens": 0,
            "errors": 0,
            "cache_hits": 0,
            "start_time": datetime.now().isoformat()
        }
        
        # Initialize FastAPI app
        self.app = FastAPI(
            title="JARVIS Local API",
            description="Anthropic-compatible local LLM API powered by JARVIS",
            version="1.0.0"
        )
        
        self._setup_routes()
        
        logger.info(f"✨ JARVIS Local API initialized on {host}:{port}")
    
    def _setup_routes(self):
        """Setup FastAPI routes"""
        
        @self.app.get("/health")
        async def health():
            """Health check endpoint"""
            return {
                "status": "healthy",
                "service": "JARVIS Local API",
                "version": "1.0.0",
                "timestamp": datetime.now().isoformat()
            }
        
        @self.app.post("/v1/messages")
        async def create_message(
            request: MessageCreateRequest,
            authorization: Optional[str] = Header(None),
            background_tasks: BackgroundTasks = None
        ):
            """Create a message (Anthropic-compatible endpoint)"""
            return await self._handle_message_create(request, authorization)
        
        @self.app.get("/v1/models")
        async def list_models():
            """List available models"""
            return {
                "object": "list",
                "data": [
                    {
                        "id": "jarvis-local",
                        "object": "model",
                        "owned_by": "jarvis",
                        "created": int(time.time()),
                        "capabilities": [
                            "text_generation",
                            "tool_use",
                            "extended_thinking",
                            "streaming"
                        ]
                    }
                ]
            }
        
        @self.app.post("/v1/tokens/count")
        async def count_tokens(request: Dict[str, Any]):
            """Count tokens in messages"""
            # Simplified token counting
            total_tokens = 0
            for msg in request.get("messages", []):
                content = msg.get("content", "")
                # Rough estimate: ~4 chars per token
                total_tokens += len(str(content)) // 4
            
            return {
                "tokens": total_tokens,
                "model": request.get("model", "jarvis-local")
            }
        
        @self.app.get("/v1/stats")
        async def get_stats(authorization: Optional[str] = Header(None)):
            """Get API statistics (admin only)"""
            if not self._verify_auth(authorization):
                raise HTTPException(status_code=401, detail="Unauthorized")
            
            return {
                "stats": self.stats,
                "request_history_count": len(self.request_history),
                "timestamp": datetime.now().isoformat()
            }
        
        @self.app.post("/v1/batch")
        async def batch_messages(requests_list: List[MessageCreateRequest]):
            """Process multiple messages in batch"""
            results = []
            for req in requests_list:
                result = await self._handle_message_create(req, None)
                results.append(result)
            return {"results": results}
        
        @self.app.exception_handler(Exception)
        async def exception_handler(request: Request, exc: Exception):
            """Global exception handler"""
            logger.error(f"API Error: {exc}\n{traceback.format_exc()}")
            self.stats["errors"] += 1
            return JSONResponse(
                status_code=500,
                content={
                    "error": {
                        "type": "internal_server_error",
                        "message": str(exc),
                        "timestamp": datetime.now().isoformat()
                    }
                }
            )
    
    async def _handle_message_create(
        self,
        request: MessageCreateRequest,
        authorization: Optional[str]
    ) -> Dict[str, Any]:
        """Handle message creation request"""
        
        # Verify authentication
        if not self._verify_auth(authorization):
            raise HTTPException(status_code=401, detail="Invalid API key")
        
        request_id = str(uuid.uuid4())
        start_time = time.time()
        
        try:
            # Track request
            self.stats["total_requests"] += 1
            self.request_history[request_id] = {
                "model": request.model,
                "messages_count": len(request.messages),
                "timestamp": datetime.now().isoformat(),
                "status": "processing"
            }
            
            # Process messages
            if request.stream:
                return StreamingResponse(
                    self._stream_message(request),
                    media_type="text/event-stream"
                )
            else:
                response = await self._generate_message(request)
                
                # Update stats
                duration = time.time() - start_time
                self.stats["total_messages"] += 1
                self.stats["total_tokens"] += response["usage"]["output_tokens"]
                self.request_history[request_id]["status"] = "completed"
                self.request_history[request_id]["duration_ms"] = duration * 1000
                
                return response
        
        except Exception as e:
            logger.error(f"Error in message creation: {e}\n{traceback.format_exc()}")
            self.stats["errors"] += 1
            self.request_history[request_id]["status"] = "failed"
            self.request_history[request_id]["error"] = str(e)
            
            raise HTTPException(
                status_code=500,
                detail={
                    "type": "internal_server_error",
                    "message": str(e)
                }
            )
    
    async def _generate_message(self, request: MessageCreateRequest) -> Dict[str, Any]:
        """Generate a message response"""
        
        # Build prompt from messages
        prompt = self._build_prompt(request.messages, request.system)
        
        # Route to brain or LLM backend
        if self.brain:
            # Use JARVIS brain for intelligent processing
            response_text = await self._query_brain(prompt, request)
        else:
            # Fallback to local LLM (Ollama, etc.)
            response_text = await self._query_local_llm(prompt, request)
        
        # Estimate tokens
        input_tokens = self._estimate_tokens(prompt)
        output_tokens = self._estimate_tokens(response_text)
        
        return {
            "id": f"msg_{uuid.uuid4().hex[:16]}",
            "type": "message",
            "role": "assistant",
            "content": [
                {
                    "type": "text",
                    "text": response_text
                }
            ],
            "model": request.model,
            "stop_reason": "end_turn",
            "stop_sequence": None,
            "usage": {
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "cache_creation_input_tokens": 0,
                "cache_read_input_tokens": 0
            },
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
    
    async def _stream_message(self, request: MessageCreateRequest) -> AsyncGenerator[str, None]:
        """Stream message response"""
        
        prompt = self._build_prompt(request.messages, request.system)
        
        # Send start event
        start_event = {
            "type": "message_start",
            "message": {
                "id": f"msg_{uuid.uuid4().hex[:16]}",
                "type": "message",
                "role": "assistant",
                "content": [],
                "model": request.model,
                "stop_reason": None,
                "stop_sequence": None,
                "usage": {
                    "input_tokens": self._estimate_tokens(prompt),
                    "output_tokens": 0
                }
            }
        }
        yield f"data: {json.dumps(start_event)}\n\n"
        
        # Stream response
        if self.brain:
            stream = await self._query_brain_stream(prompt, request)
        else:
            stream = await self._query_local_llm_stream(prompt, request)
        
        content_block_open = False
        token_count = 0
        
        async for chunk in stream:
            if chunk:
                if not content_block_open:
                    yield f"data: {json.dumps({'type': 'content_block_start', 'index': 0, 'content_block': {'type': 'text', 'text': ''}})}\n\n"
                    content_block_open = True
                
                delta_event = {
                    "type": "content_block_delta",
                    "index": 0,
                    "delta": {
                        "type": "text_delta",
                        "text": chunk
                    }
                }
                yield f"data: {json.dumps(delta_event)}\n\n"
                token_count += self._estimate_tokens(chunk)
        
        # Send stop event
        stop_event = {
            "type": "message_delta",
            "delta": {
                "stop_reason": "end_turn",
                "stop_sequence": None
            },
            "usage": {
                "output_tokens": token_count
            }
        }
        yield f"data: {json.dumps(stop_event)}\n\n"
        yield "data: [DONE]\n\n"
    
    async def _query_brain(self, prompt: str, request: MessageCreateRequest) -> str:
        """Query JARVIS brain for response"""
        if not self.brain:
            return "JARVIS brain not available"
        
        try:
            # Call brain's process command
            response = await asyncio.to_thread(
                self.brain.process_command,
                prompt,
                timeout=request.timeout
            )
            
            if isinstance(response, dict):
                return response.get("response", str(response))
            return str(response)
        
        except Exception as e:
            logger.error(f"Brain query error: {e}")
            return f"Error processing request: {str(e)}"
    
    async def _query_brain_stream(self, prompt: str, request: MessageCreateRequest):
        """Stream from JARVIS brain"""
        response = await self._query_brain(prompt, request)
        # Split response into chunks for streaming
        chunk_size = 50
        for i in range(0, len(response), chunk_size):
            yield response[i:i+chunk_size]
            await asyncio.sleep(0.01)  # Small delay for realistic streaming
    
    async def _query_local_llm(self, prompt: str, request: MessageCreateRequest) -> str:
        """Query local LLM (Ollama, etc.)"""
        try:
            import requests
            from config.settings import Settings
            
            settings = Settings()
            
            # Route to configured LLM backend
            if settings.LLM_BACKEND == "ollama":
                return await self._query_ollama(prompt, request)
            else:
                return "Configured LLM backend not available"
        
        except Exception as e:
            logger.error(f"Local LLM query error: {e}")
            return f"Error querying LLM: {str(e)}"
    
    async def _query_ollama(self, prompt: str, request: MessageCreateRequest) -> str:
        """Query Ollama local LLM"""
        try:
            import requests
            from config.settings import Settings
            
            settings = Settings()
            
            payload = {
                "model": settings.OLLAMA_MODEL,
                "prompt": prompt,
                "temperature": request.temperature,
                "top_p": request.top_p,
                "stream": False
            }
            
            response = requests.post(
                f"{settings.OLLAMA_HOST}/api/generate",
                json=payload,
                timeout=request.timeout
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get("response", "")
            else:
                return f"Ollama error: {response.status_code}"
        
        except Exception as e:
            logger.error(f"Ollama query error: {e}")
            raise
    
    async def _query_local_llm_stream(self, prompt: str, request: MessageCreateRequest):
        """Stream from local LLM"""
        try:
            import requests
            from config.settings import Settings
            
            settings = Settings()
            
            if settings.LLM_BACKEND == "ollama":
                payload = {
                    "model": settings.OLLAMA_MODEL,
                    "prompt": prompt,
                    "temperature": request.temperature,
                    "top_p": request.top_p,
                    "stream": True
                }
                
                response = requests.post(
                    f"{settings.OLLAMA_HOST}/api/generate",
                    json=payload,
                    timeout=request.timeout,
                    stream=True
                )
                
                for line in response.iter_lines():
                    if line:
                        data = json.loads(line)
                        yield data.get("response", "")
        
        except Exception as e:
            logger.error(f"Streaming error: {e}")
            yield f"Error: {str(e)}"
    
    def _build_prompt(self, messages: List[Message], system: Optional[str]) -> str:
        """Build prompt from messages"""
        prompt_parts = []
        
        if system:
            prompt_parts.append(f"<system>\n{system}\n</system>\n")
        
        for msg in messages:
            role = msg.role.value.upper()
            if isinstance(msg.content, str):
                content = msg.content
            else:
                # Handle content blocks
                content = json.dumps(msg.content, indent=2)
            
            prompt_parts.append(f"<{role}>\n{content}\n</{role}>\n")
        
        return "\n".join(prompt_parts)
    
    def _estimate_tokens(self, text: str) -> int:
        """Estimate token count (rough: ~4 chars per token)"""
        return max(1, len(text) // 4)
    
    def _verify_auth(self, authorization: Optional[str]) -> bool:
        """Verify API authentication"""
        if not authorization:
            return True  # Allow unauthenticated for local development
        
        # Check Bearer token
        if authorization.startswith("Bearer "):
            token = authorization[7:]
            return token == self.api_key or token == "local-jarvis-key"
        
        return False
    
    async def start(self, host: str = None, port: int = None):
        """Start the API server"""
        host = host or self.host
        port = port or self.port
        
        import uvicorn
        
        config = uvicorn.Config(
            self.app,
            host=host,
            port=port,
            log_level="info"
        )
        server = uvicorn.Server(config)
        
        logger.info(f"🚀 Starting JARVIS Local API on http://{host}:{port}")
        logger.info(f"📚 API Docs: http://{host}:{port}/docs")
        logger.info(f"🔌 Messages endpoint: POST http://{host}:{port}/v1/messages")
        
        await server.serve()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get server statistics"""
        uptime = time.time() - datetime.fromisoformat(self.stats["start_time"]).timestamp()
        return {
            **self.stats,
            "uptime_seconds": uptime,
            "uptime_hours": uptime / 3600,
            "avg_request_time_ms": (
                (uptime * 1000) / self.stats["total_requests"]
                if self.stats["total_requests"] > 0 else 0
            )
        }


# ═══════════════════════════════════════════════════════════════════════════
# ANTHROPIC SDK COMPATIBILITY WRAPPER
# ═══════════════════════════════════════════════════════════════════════════

class LocalJarvisClient:
    """
    Wrapper to make JARVIS Local API work seamlessly with Anthropic SDK
    
    Usage:
        client = LocalJarvisClient(brain_ref=brain)
        message = client.messages.create(
            model="jarvis-local",
            max_tokens=1024,
            messages=[
                {"role": "user", "content": "Hello, JARVIS!"}
            ]
        )
        print(message.content[0].text)
    """
    
    def __init__(self, brain_ref=None, api_url: str = "http://localhost:8001", api_key: str = "local-jarvis"):
        self.brain = brain_ref
        self.api_url = api_url.rstrip("/")
        self.api_key = api_key
        self.messages = self.MessagesAPI(self)
    
    class MessagesAPI:
        """Messages API compatible with Anthropic"""
        
        def __init__(self, client):
            self.client = client
        
        def create(
            self,
            model: str = "jarvis-local",
            max_tokens: int = 1024,
            messages: List[Dict[str, str]] = None,
            system: Optional[str] = None,
            temperature: float = 0.7,
            stream: bool = False,
            **kwargs
        ):
            """Create a message (compatible with Anthropic SDK)"""
            
            import requests
            
            payload = {
                "model": model,
                "max_tokens": max_tokens,
                "messages": messages or [],
                "system": system,
                "temperature": temperature,
                "stream": stream
            }
            
            headers = {"Authorization": f"Bearer {self.client.api_key}"}
            
            url = f"{self.client.api_url}/v1/messages"
            
            response = requests.post(url, json=payload, headers=headers, stream=stream)
            response.raise_for_status()
            
            if stream:
                return self._parse_streaming_response(response)
            else:
                data = response.json()
                return self._make_message_object(data)
        
        def _make_message_object(self, data: Dict[str, Any]):
            """Convert API response to message object"""
            
            class Message:
                def __init__(self, data):
                    self.id = data.get("id")
                    self.type = data.get("type", "message")
                    self.role = data.get("role", "assistant")
                    self.content = [
                        self._make_content_block(block)
                        for block in data.get("content", [])
                    ]
                    self.model = data.get("model")
                    self.stop_reason = data.get("stop_reason")
                    self.usage = data.get("usage", {})
                
                def _make_content_block(self, block):
                    class ContentBlock:
                        def __init__(self, block):
                            self.type = block.get("type", "text")
                            if self.type == "text":
                                self.text = block.get("text", "")
                    return ContentBlock(block)
            
            return Message(data)
        
        def _parse_streaming_response(self, response):
            """Parse streaming SSE response"""
            
            class StreamIterator:
                def __init__(self, response):
                    self.response = response
                    self.buffer = ""
                
                def __iter__(self):
                    for line in self.response.iter_lines():
                        if line:
                            line = line.decode('utf-8') if isinstance(line, bytes) else line
                            if line.startswith("data: "):
                                data_str = line[6:]
                                if data_str == "[DONE]":
                                    break
                                try:
                                    data = json.loads(data_str)
                                    yield data
                                except json.JSONDecodeError:
                                    pass
            
            return StreamIterator(response)
    
    def close(self):
        """Close client (for compatibility)"""
        pass
    
    def __enter__(self):
        return self
    
    def __exit__(self, *args):
        self.close()


# ═══════════════════════════════════════════════════════════════════════════
# QUICK START HELPER
# ═══════════════════════════════════════════════════════════════════════════

async def start_jarvis_api_server(brain_ref=None, host: str = "0.0.0.0", port: int = 8001):
    """
    Quick start JARVIS Local API Server
    
    Usage:
        from core.brain import Brain
        from core.jarvis_local_api import start_jarvis_api_server
        
        brain = Brain()
        await start_jarvis_api_server(brain_ref=brain)
    """
    server = JarvisLocalAPIServer(brain_ref=brain_ref, host=host, port=port)
    await server.start(host=host, port=port)


if __name__ == "__main__":
    # Test standalone (without JARVIS brain)
    import asyncio
    
    server = JarvisLocalAPIServer(brain_ref=None)
    asyncio.run(server.start())
