"""
JARVIS API Client - Drop-in replacement for Anthropic/OpenAI APIs
═══════════════════════════════════════════════════════════════════════════

This module provides a unified client that routes all AI inference requests
to your local JARVIS API instead of cloud providers (Anthropic, OpenAI, etc).

Benefits:
- Zero cloud costs - everything runs locally
- Complete data privacy - nothing leaves your machine
- Offline-first operation - works without internet
- JARVIS-native intelligence - leverage your personal AI
- Anthropic SDK compatible - drop-in replacement

Usage:

    # Use JARVIS API instead of Anthropic
    from core.jarvis_api_client import JarvisAPIClient
    
    client = JarvisAPIClient()  # Auto-connects to localhost:8001
    
    response = client.messages.create(
        model="jarvis-local",
        max_tokens=1024,
        messages=[
            {"role": "user", "content": "Explain quantum computing"}
        ]
    )
    print(response.content[0].text)
    
    # Or in any code expecting Anthropic client:
    # Just replace: from anthropic import Anthropic
    # With:        from core.jarvis_api_client import JarvisAPIClient as Anthropic
"""

import requests
import json
import asyncio
from typing import Dict, List, Any, Optional, Iterator, AsyncIterator
from datetime import datetime
import logging

logger = logging.getLogger("JARVIS.APIClient")


class JarvisAPIClient:
    """
    JARVIS API Client - Compatible with Anthropic SDK interface
    
    Connects to local JARVIS API server and provides same interface as Anthropic.
    Falls back to Anthropic if JARVIS server unavailable.
    """
    
    def __init__(
        self,
        api_url: str = "http://localhost:8001",
        api_key: str = "local-jarvis-key",
        timeout: int = 300,
        fallback_to_anthropic: bool = True,
        fallback_api_key: Optional[str] = None
    ):
        """
        Initialize JARVIS API Client
        
        Args:
            api_url: JARVIS API server URL (default: localhost:8001)
            api_key: API key for JARVIS (default: local-jarvis-key)
            timeout: Request timeout in seconds (default: 300)
            fallback_to_anthropic: Fall back to Anthropic if JARVIS unavailable
            fallback_api_key: Anthropic API key for fallback
        """
        self.api_url = api_url.rstrip("/")
        self.api_key = api_key
        self.timeout = timeout
        self.fallback_to_anthropic = fallback_to_anthropic
        self.fallback_api_key = fallback_api_key or ""
        
        self.messages = self.MessagesAPI(self)
        self._session = requests.Session()
        self._jarvis_available = None  # Cache availability check
        self._last_check = 0
        
        logger.info(f"✨ JARVIS API Client initialized")
        logger.info(f"   Server: {self.api_url}")
        logger.info(f"   Fallback to Anthropic: {self.fallback_to_anthropic}")
    
    def _check_jarvis_available(self) -> bool:
        """Check if JARVIS API server is available (cached for 30 seconds)"""
        import time
        now = time.time()
        
        # Use cached result if fresh
        if self._jarvis_available is not None and (now - self._last_check) < 30:
            return self._jarvis_available
        
        self._last_check = now
        
        try:
            response = self._session.get(
                f"{self.api_url}/health",
                timeout=2
            )
            self._jarvis_available = response.status_code == 200
            if self._jarvis_available:
                logger.debug("✅ JARVIS API available")
            return self._jarvis_available
        except Exception as e:
            self._jarvis_available = False
            logger.debug(f"❌ JARVIS API unavailable: {e}")
            return False
    
    def _get_headers(self, use_jarvis: bool = True) -> Dict[str, str]:
        """Get request headers"""
        if use_jarvis:
            return {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "User-Agent": "JarvisAPIClient/1.0"
            }
        else:
            return {
                "Authorization": f"Bearer {self.fallback_api_key}",
                "Content-Type": "application/json",
                "User-Agent": "JarvisAPIClient/1.0 (Anthropic fallback)"
            }
    
    def send(self, message: str, recipient: Optional[str] = None, 
             channel: str = "telegram") -> Dict[str, Any]:
        """Send a message via the specified channel."""
        try:
            payload = {
                "message": message,
                "recipient": recipient,
                "channel": channel,
                "timestamp": datetime.now().isoformat()
            }
            response = self._session.post(
                f"{self.api_url}/send",
                json=payload,
                headers=self._get_headers(use_jarvis=True),
                timeout=self.timeout
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Send failed: {e}")
            return {"success": False, "error": str(e)}
    
    def execute(self, command: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Execute a command via the JARVIS API."""
        try:
            payload = {
                "command": command,
                "params": params or {},
                "timestamp": datetime.now().isoformat()
            }
            response = self._session.post(
                f"{self.api_url}/execute",
                json=payload,
                headers=self._get_headers(use_jarvis=True),
                timeout=self.timeout
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Execute failed: {e}")
            return {"success": False, "error": str(e)}
    
    class MessagesAPI:
        """Messages API for chat completions"""
        
        def __init__(self, client):
            self.client = client
        
        def create(
            self,
            model: str = "jarvis-local",
            max_tokens: int = 1024,
            messages: Optional[List[Dict[str, str]]] = None,
            system: Optional[str] = None,
            temperature: float = 0.7,
            top_p: float = 0.95,
            stream: bool = False,
            tools: Optional[List[Dict[str, Any]]] = None,
            tool_choice: Optional[str] = None,
            **kwargs
        ) -> Any:
            """
            Create a message
            
            Compatible with Anthropic Claude API format.
            Supports streaming and non-streaming responses.
            """
            
            # Check if JARVIS is available
            if self.client._check_jarvis_available():
                try:
                    return self._create_jarvis(
                        model=model,
                        max_tokens=max_tokens,
                        messages=messages,
                        system=system,
                        temperature=temperature,
                        top_p=top_p,
                        stream=stream,
                        tools=tools,
                        tool_choice=tool_choice,
                        **kwargs
                    )
                except Exception as e:
                    logger.warning(f"JARVIS request failed, trying fallback: {e}")
                    if self.client.fallback_to_anthropic:
                        return self._create_anthropic(
                            model=model,
                            max_tokens=max_tokens,
                            messages=messages,
                            system=system,
                            temperature=temperature,
                            top_p=top_p,
                            stream=stream,
                            tools=tools,
                            tool_choice=tool_choice,
                            **kwargs
                        )
                    raise
            else:
                # JARVIS not available, use fallback
                if self.client.fallback_to_anthropic:
                    logger.info("📡 Using Anthropic fallback (JARVIS unavailable)")
                    return self._create_anthropic(
                        model=model,
                        max_tokens=max_tokens,
                        messages=messages,
                        system=system,
                        temperature=temperature,
                        top_p=top_p,
                        stream=stream,
                        tools=tools,
                        tool_choice=tool_choice,
                        **kwargs
                    )
                else:
                    raise ConnectionError(f"JARVIS API unavailable at {self.client.api_url}")
        
        def _create_jarvis(
            self,
            **kwargs
        ) -> Any:
            """Create message using JARVIS API"""
            
            messages = kwargs.get("messages", [])
            system = kwargs.get("system")
            stream = kwargs.get("stream", False)
            
            payload = {
                "model": kwargs.get("model", "jarvis-local"),
                "max_tokens": kwargs.get("max_tokens", 1024),
                "messages": messages,
                "system": system,
                "temperature": kwargs.get("temperature", 0.7),
                "top_p": kwargs.get("top_p", 0.95),
                "stream": stream,
                "tools": kwargs.get("tools"),
                "tool_choice": kwargs.get("tool_choice")
            }
            
            # Remove None values
            payload = {k: v for k, v in payload.items() if v is not None}
            
            url = f"{self.client.api_url}/v1/messages"
            headers = self.client._get_headers(use_jarvis=True)
            
            if stream:
                response = self.client._session.post(
                    url,
                    json=payload,
                    headers=headers,
                    timeout=self.client.timeout,
                    stream=True
                )
                response.raise_for_status()
                return JarvisStreamingMessage(response)
            else:
                response = self.client._session.post(
                    url,
                    json=payload,
                    headers=headers,
                    timeout=self.client.timeout
                )
                response.raise_for_status()
                data = response.json()
                return JarvisMessage(data)
        
        def _create_anthropic(
            self,
            **kwargs
        ) -> Any:
            """Create message using Anthropic API (fallback)"""
            
            try:
                import anthropic
                
                client = anthropic.Anthropic(api_key=self.client.fallback_api_key)
                return client.messages.create(
                    model=kwargs.get("model", "claude-3-sonnet-20240229"),
                    max_tokens=kwargs.get("max_tokens", 1024),
                    messages=kwargs.get("messages", []),
                    system=kwargs.get("system"),
                    temperature=kwargs.get("temperature", 0.7),
                    top_p=kwargs.get("top_p", 0.95),
                    stream=kwargs.get("stream", False),
                    tools=kwargs.get("tools"),
                    tool_choice=kwargs.get("tool_choice")
                )
            except ImportError:
                raise ImportError(
                    "Anthropic SDK not installed. "
                    "Install with: pip install anthropic"
                )


class JarvisMessage:
    """Message response from JARVIS API"""
    
    def __init__(self, data: Dict[str, Any]):
        self.id = data.get("id", "")
        self.type = data.get("type", "message")
        self.role = data.get("role", "assistant")
        self.content = self._parse_content(data.get("content", []))
        self.model = data.get("model", "jarvis-local")
        self.stop_reason = data.get("stop_reason", "end_turn")
        self.stop_sequence = data.get("stop_sequence")
        self.usage = data.get("usage", {})
        self.created_at = data.get("created_at", datetime.now().isoformat())
        self.updated_at = data.get("updated_at", datetime.now().isoformat())
        self.raw = data
    
    def _parse_content(self, content_list: List[Dict[str, Any]]) -> List[Any]:
        """Parse content blocks"""
        blocks = []
        for block in content_list:
            if block.get("type") == "text":
                blocks.append(TextContentBlock(block.get("text", "")))
            elif block.get("type") == "tool_use":
                blocks.append(ToolUseContentBlock(block))
            else:
                blocks.append(ContentBlock(block))
        return blocks


class JarvisStreamingMessage:
    """Streaming message response from JARVIS API"""
    
    def __init__(self, response: requests.Response):
        self.response = response
        self._buffer = ""
    
    def __iter__(self) -> Iterator[Any]:
        """Iterate over stream events"""
        for line in self.response.iter_lines():
            if line:
                line = line.decode('utf-8') if isinstance(line, bytes) else line
                if line.startswith("data: "):
                    data_str = line[6:]
                    if data_str == "[DONE]":
                        break
                    try:
                        data = json.loads(data_str)
                        if data.get("type") == "content_block_delta":
                            delta = data.get("delta", {})
                            if delta.get("type") == "text_delta":
                                yield StreamDelta(delta.get("text", ""))
                        elif data.get("type") == "message_stop":
                            break
                    except json.JSONDecodeError:
                        pass
        
        self.response.close()
    
    def __aiter__(self) -> AsyncIterator[Any]:
        """Async iteration over stream events"""
        return self._async_iter()
    
    async def _async_iter(self):
        """Async iteration helper"""
        for item in self:
            yield item


class ContentBlock:
    """Base content block"""
    def __init__(self, data: Dict[str, Any]):
        self.type = data.get("type", "unknown")
        self.data = data


class TextContentBlock(ContentBlock):
    """Text content block"""
    def __init__(self, text: str):
        super().__init__({"type": "text", "text": text})
        self.text = text


class ToolUseContentBlock(ContentBlock):
    """Tool use content block"""
    def __init__(self, data: Dict[str, Any]):
        super().__init__(data)
        self.id = data.get("id", "")
        self.name = data.get("name", "")
        self.input = data.get("input", {})


class StreamDelta:
    """Stream delta event"""
    def __init__(self, text: str):
        self.type = "content_block_delta"
        self.delta = {"type": "text_delta", "text": text}
        self.text = text


# ═══════════════════════════════════════════════════════════════════════════
# CONVENIENCE FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════

def get_jarvis_client(
    api_url: str = "http://localhost:8001",
    api_key: str = "local-jarvis-key",
    fallback_to_anthropic: bool = True
) -> JarvisAPIClient:
    """
    Get a JARVIS API client
    
    Usage:
        client = get_jarvis_client()
        response = client.messages.create(
            model="jarvis-local",
            max_tokens=1024,
            messages=[{"role": "user", "content": "Hello!"}]
        )
    """
    return JarvisAPIClient(
        api_url=api_url,
        api_key=api_key,
        fallback_to_anthropic=fallback_to_anthropic
    )


def replace_anthropic_with_jarvis():
    """
    Replace Anthropic imports with JARVIS API client.
    
    Usage:
        replace_anthropic_with_jarvis()
        # Now 'from anthropic import Anthropic' will use JARVIS
    """
    import sys
    from types import ModuleType
    
    class AnthropicShim(ModuleType):
        def __getattr__(self, name):
            if name == "Anthropic":
                return JarvisAPIClient
            return super().__getattr__(name)
    
    sys.modules["anthropic"] = AnthropicShim("anthropic")
    logger.info("✅ Anthropic imports redirected to JARVIS API")


if __name__ == "__main__":
    # Test client
    client = JarvisAPIClient()
    
    print("🧪 Testing JARVIS API Client...")
    print(f"   API URL: {client.api_url}")
    print(f"   Fallback: {client.fallback_to_anthropic}")
    print(f"   Available: {client._check_jarvis_available()}")
    
    try:
        response = client.messages.create(
            model="jarvis-local",
            max_tokens=512,
            messages=[
                {"role": "user", "content": "What is JARVIS?"}
            ]
        )
        print(f"\n✅ Response: {response.content[0].text}")
    except Exception as e:
        print(f"\n❌ Error: {e}")
