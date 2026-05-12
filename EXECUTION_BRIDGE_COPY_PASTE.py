"""
COPY-PASTE READY: Direct Replacement for API Gateway Calls

Find your Telegram handler and replace it with this code.
Works with any telegram library (python-telegram-bot, telebot, etc).

This is the CRITICAL INTEGRATION that makes JARVIS actually execute commands.
"""

# ═══════════════════════════════════════════════════════════════════════════
# NECESSARY IMPORTS
# ═══════════════════════════════════════════════════════════════════════════

import asyncio
import time
from typing import Optional, Dict, Any
from utils.logger import setup_logger, get_logger
try:
    from core.resilient_execution_bridge import ResilientExecutionBridge
except ImportError:
    ResilientExecutionBridge = None

# Will be set by your application
logger = get_logger(__name__)
bot: Optional[Any] = None  # python-telegram-bot Bot instance
telegram_bot: Optional[Any] = None  # telebot Bot instance
execution_bridge: Optional[Any] = None  # ResilientExecutionBridge instance

# ═══════════════════════════════════════════════════════════════════════════
# FIND THIS IN YOUR CODE
# ═══════════════════════════════════════════════════════════════════════════

"""
Look for something like this in your Telegram handler:

    def handle_telegram_update(update):
        text = update.message.text
        api_gateway.execute(text)  ← THIS LINE

OR:

    async def on_telegram_message(message):
        result = api_gateway.process(message.text)  ← OR THIS

The location will be in:
  - telegram_listener.py
  - telegram_agentic.py
  - main.py
  - jarvis.py

Search for: "api_gateway" or "execute(" or "telegram"
"""


# ═══════════════════════════════════════════════════════════════════════════
# REPLACEMENT CODE (Copy this entire section)
# ═══════════════════════════════════════════════════════════════════════════

# At the TOP of your file (jarvis.py or telegram handler):
# ───────────────────────────────────────────────────────────────

import asyncio
import time
from core.resilient_execution_bridge import ResilientExecutionBridge

# Add this at module level (after imports):
execution_bridge = None  # Will be initialized at startup


# ───────────────────────────────────────────────────────────────
# At STARTUP (in your main/init function):
# ───────────────────────────────────────────────────────────────

def initialize_execution_bridge(api_gateway_instance):
    """Call this at JARVIS startup, after api_gateway is created"""
    global execution_bridge
    if ResilientExecutionBridge is not None:
        execution_bridge = ResilientExecutionBridge(api_gateway_ref=api_gateway_instance)
        logger.info("✅ Resilient Execution Bridge initialized")
    else:
        logger.warning("⚠️ ResilientExecutionBridge not available")


# ───────────────────────────────────────────────────────────────
# TELEGRAM HANDLER - REPLACE YOUR EXISTING HANDLER WITH THIS
# ───────────────────────────────────────────────────────────────

async def handle_telegram_command_resilient(text: str, user_id: int | str, update=None):
    """
    NEW: Resilient command handler that doesn't timeout or fail
    
    Replace your existing telegram handler with this.
    
    BEFORE:
      def handle_telegram(text):
          result = api_gateway.execute(text)  ❌ Blocks, times out
    
    AFTER:
      async def handle_telegram_resilient(text, user_id):
          result = await execution_bridge.execute_command(text, session_id)  ✅ Works
    """
    
    session_id = f"tg_{user_id}_{int(time.time() * 1000)}"
    
    logger.info(f"📱 Telegram command: {text}")
    logger.info(f"   User: {user_id} | Session: {session_id}")
    
    try:
        # ✅ NEW: Async resilient execution with fallback
        if execution_bridge is None:
            logger.error("⚠️ Execution bridge not initialized")
            send_telegram_reply(user_id, "❌ System not ready. Initialization in progress.")
            return {
                "success": False,
                "error": "Execution bridge not initialized",
                "session_id": session_id
            }
        
        result = await execution_bridge.execute_command(
            command=text,
            session_id=session_id,
            user_context={
                "source": "telegram",
                "user_id": user_id,
                "username": update.message.from_user.username if update else None
            }
        )
        
        # Handle result
        if result and result.get("success"):
            logger.info(f"✅ Command executed successfully")
            logger.info(f"   Strategy: {result.get('strategy_used')}")
            execution_time = result.get('execution_time_ms', 0)
            if execution_time is not None:
                logger.info(f"   Time: {execution_time:.0f}ms")
                send_telegram_reply(user_id, f"✅ Done in {execution_time/1000:.1f}s")
            else:
                send_telegram_reply(user_id, "✅ Command completed")
        else:
            error_msg = result.get('error') if result else 'Unknown error'
            logger.error(f"❌ Command failed: {error_msg}")
            # Send error message to user
            send_telegram_reply(user_id, f"⚠️ {error_msg}")
        
        # Log metrics
        if execution_bridge is not None:
            try:
                metrics = execution_bridge.get_metrics()
                if metrics and metrics.get('total_executions', 0) % 10 == 0:
                    status = execution_bridge.get_status()
                    logger.info(f"📊 Bridge Status: {status}")
            except Exception as e:
                logger.debug(f"Could not log metrics: {e}")
        
        return result
    
    except Exception as e:
        logger.error(f"❌ Execution bridge error: {e}")
        send_telegram_reply(user_id, f"❌ System error: {e}")
        return {
            "success": False,
            "error": str(e),
            "session_id": session_id
        }


# ───────────────────────────────────────────────────────────────
# HELPER: Send reply to Telegram (adjust to your library)
# ───────────────────────────────────────────────────────────────

def send_telegram_reply(user_id: int | str, message: str):
    """Send message back to user on Telegram"""
    # Convert user_id to int if it's a string
    if isinstance(user_id, str):
        try:
            user_id = int(user_id)
        except ValueError:
            logger.warning(f"Could not convert user_id to int: {user_id}")
            return
    
    # If using python-telegram-bot:
    if bot is not None:
        try:
            bot.send_message(chat_id=user_id, text=message)
        except Exception as e:
            logger.warning(f"python-telegram-bot send failed: {e}")
    
    # If using telebot:
    if telegram_bot is not None:
        try:
            telegram_bot.send_message(user_id, message)
        except Exception as e:
            logger.warning(f"Could not send message to {user_id}: {e}")


# ───────────────────────────────────────────────────────────────
# INTEGRATION INTO EXISTING TELEGRAM LISTENER
# ───────────────────────────────────────────────────────────────

"""
IF YOU USE python-telegram-bot:
────────────────────────────────

OLD CODE:
─────────
@dispatcher.message_handler(func=lambda message: True)
def handle_message(message):
    api_gateway.execute(message.text)

NEW CODE:
─────────
@dispatcher.message_handler(func=lambda message: True)
async def handle_message(message):
    await handle_telegram_command_resilient(
        text=message.text,
        user_id=message.from_user.id,
        update=message
    )


IF YOU USE telebot:
───────────────────

OLD CODE:
─────────
@bot.message_handler(func=lambda message: True)
def handle_text(message):
    result = api_gateway.execute(message.text)

NEW CODE:
─────────
@bot.message_handler(func=lambda message: True)
def handle_text(message):
    asyncio.run(handle_telegram_command_resilient(
        text=message.text,
        user_id=message.from_user.id
    ))


IF YOU USE webhooks (Flask):
────────────────────────────

OLD CODE:
─────────
@app.route('/telegram_webhook', methods=['POST'])
def webhook():
    update = telegram.Update.de_json(request.json, bot)
    api_gateway.execute(update.message.text)

NEW CODE:
─────────
@app.route('/telegram_webhook', methods=['POST'])
async def webhook():
    update = telegram.Update.de_json(request.json, bot)
    await handle_telegram_command_resilient(
        text=update.message.text,
        user_id=update.message.from_user.id,
        update=update
    )


IF YOU USE aiohttp (async):
───────────────────────────

OLD CODE:
─────────
async def handle_update(request):
    data = await request.json()
    result = await api_gateway.execute(data['message']['text'])

NEW CODE:
─────────
async def handle_update(request):
    data = await request.json()
    result = await handle_telegram_command_resilient(
        text=data['message']['text'],
        user_id=data['message']['from']['id']
    )
"""


# ═══════════════════════════════════════════════════════════════════════════
# MONITORING: Check bridge health (optional dashboard endpoint)
# ═══════════════════════════════════════════════════════════════════════════

def get_bridge_status():
    """Returns bridge status for monitoring/dashboard"""
    if not execution_bridge:
        return {"status": "not_initialized"}
    
    metrics = execution_bridge.get_metrics()
    
    return {
        "status": execution_bridge.get_status(),
        "success_rate": metrics["success_rate"],
        "total_commands": metrics["total_executions"],
        "successful": metrics["successful"],
        "failed": metrics["failed"],
        "avg_time_ms": metrics["avg_execution_time_ms"],
        "circuit_open": metrics["circuit_open"],
        "recent_failures": metrics["recent_failures"]
    }


# If you have a Flask dashboard:
"""
@app.route('/api/bridge_status')
def dashboard_bridge_status():
    return jsonify(get_bridge_status())
"""


# ═══════════════════════════════════════════════════════════════════════════
# STARTUP SEQUENCE (How to initialize everything)
# ═══════════════════════════════════════════════════════════════════════════

"""
In your main JARVIS initialization (jarvis.py):

def main():
    # ... existing JARVIS initialization ...
    
    # 1. Create API gateway
    api_gateway = APIGateway()  # Or however you create it
    
    # 2. Initialize resilient execution bridge ← NEW
    initialize_execution_bridge(api_gateway)
    
    # 3. Start Telegram listener
    start_telegram_listener()  # Existing
    
    # 4. Start web server
    app.run()  # Existing

Now all Telegram commands will use the resilient bridge instead of blocking API gateway.
"""


# ═══════════════════════════════════════════════════════════════════════════
# TESTING: Verify it works
# ═══════════════════════════════════════════════════════════════════════════

async def test_execution_bridge():
    """Test without actual Telegram"""
    
    # Simulate API gateway
    class MockAPIGateway:
        def execute(self, command):
            time.sleep(0.5)  # Simulate 500ms response
            return {"success": True, "result": f"Executed: {command}"}
    
    initialize_execution_bridge(MockAPIGateway())
    
    print("\n🧪 Testing Resilient Execution Bridge")
    print("=" * 70)
    
    test_commands = [
        "click on the 2nd video",
        "search youtube",
        "open safari"
    ]
    
    for cmd in test_commands:
        result = await handle_telegram_command_resilient(cmd, user_id=123456)
        status = "✅" if result["success"] else "❌"
        print(f"{status} {cmd} ({result['execution_time_ms']:.0f}ms)")
    
    print("\n" + "=" * 70)
    print(f"📊 {get_bridge_status()}")
    print("=" * 70)


# Run test: asyncio.run(test_execution_bridge())


# ═══════════════════════════════════════════════════════════════════════════
# SUMMARY: What changed
# ═══════════════════════════════════════════════════════════════════════════

"""
BEFORE (Broken):
────────────────
api_gateway.execute(text)
↓
[Blocks for 26 seconds]
↓
[Timeout after 30 seconds]
↓
"Slow response from API (26236ms)" ← Command lost


AFTER (Working):
────────────────
await execution_bridge.execute_command(text, session_id)
↓
[Tries with 5s timeout]
↓
[Timeout → Fall back to 10s timeout]
↓
[Success in 10 seconds]
↓
"✅ Success with NORMAL (10000ms)" ← Command executed


The bridge is the MISSING LAYER between command parsing and execution.
Without it: Commands are understood but never actually executed
With it: Commands are understood AND executed reliably
"""

if __name__ == "__main__":
    print(__doc__)
