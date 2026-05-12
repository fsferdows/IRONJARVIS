#!/usr/bin/env python3
"""
JARVIS Local API - Quick Start Script
═════════════════════════════════════════════════════════════════════════════

Start the JARVIS API server and test it immediately.

Usage:
    python3 jarvis_api_launcher.py
    python3 jarvis_api_launcher.py --port 8001
    python3 jarvis_api_launcher.py --host 0.0.0.0 --port 8001
"""

import asyncio
import argparse
import logging
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("JARVIS.Launcher")


async def main():
    """Main launcher"""
    
    parser = argparse.ArgumentParser(description="JARVIS Local API Launcher")
    parser.add_argument("--host", default="0.0.0.0", help="API server host")
    parser.add_argument("--port", type=int, default=8001, help="API server port")
    parser.add_argument("--no-brain", action="store_true", help="Run without JARVIS brain")
    parser.add_argument("--test", action="store_true", help="Run test after startup")
    
    args = parser.parse_args()
    
    logger.info("🚀 Starting JARVIS Local API Server")
    logger.info(f"   Host: {args.host}")
    logger.info(f"   Port: {args.port}")
    logger.info("")
    
    try:
        # Import server
        from core.jarvis_local_api import JarvisLocalAPIServer
        
        # Optionally load brain
        brain_ref = None
        if not args.no_brain:
            try:
                logger.info("📚 Loading JARVIS Brain...")
                from core.brain import Brain
                brain_ref = Brain()
                logger.info("✅ Brain loaded successfully")
            except Exception as e:
                logger.warning(f"⚠️  Could not load brain: {e}")
                logger.info("   Continuing without brain (LLM-only mode)")
        
        # Create and start server
        server = JarvisLocalAPIServer(
            brain_ref=brain_ref,
            host=args.host,
            port=args.port
        )
        
        # Run test if requested
        if args.test:
            logger.info("")
            logger.info("🧪 Running API test in 2 seconds...")
            await asyncio.sleep(2)
            
            try:
                from core.jarvis_api_client import JarvisAPIClient
                
                client = JarvisAPIClient(
                    api_url=f"http://localhost:{args.port}"
                )
                
                logger.info("📤 Sending test request...")
                response = client.messages.create(
                    model="jarvis-local",
                    max_tokens=100,
                    messages=[
                        {"role": "user", "content": "Say 'JARVIS API is running!'"}
                    ]
                )
                
                logger.info(f"📥 Response: {response.content[0].text[:100]}")
                logger.info("✅ API test successful!")
            except Exception as e:
                logger.warning(f"⚠️  API test failed: {e}")
        
        # Start server
        logger.info("")
        logger.info("=" * 70)
        logger.info("🌟 JARVIS Local API is running!")
        logger.info("")
        logger.info(f"📍 API URL:  http://localhost:{args.port}")
        logger.info(f"📚 Docs:     http://localhost:{args.port}/docs")
        logger.info(f"📋 OpenAPI:  http://localhost:{args.port}/openapi.json")
        logger.info("")
        logger.info("💡 Quick test:")
        logger.info(f"   curl http://localhost:{args.port}/health")
        logger.info("")
        logger.info("🔌 Python client:")
        logger.info("   from core.jarvis_api_client import JarvisAPIClient")
        logger.info("   client = JarvisAPIClient()")
        logger.info("   response = client.messages.create(...)")
        logger.info("")
        logger.info("Press Ctrl+C to stop")
        logger.info("=" * 70)
        logger.info("")
        
        # Start serving
        await server.start(host=args.host, port=args.port)
    
    except KeyboardInterrupt:
        logger.info("\n⛔ Server stopped by user")
    except Exception as e:
        logger.error(f"❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
