import threading
from flask import Flask, request, send_from_directory
from flask_socketio import SocketIO, emit
from flask_cors import CORS
import logging
import os
from pathlib import Path

# Configure logger to be less verbose for Flask
log = logging.getLogger('werkzeug')
log.setLevel(logging.ERROR)

class SocketManager:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(SocketManager, cls).__new__(cls)
            cls._instance.app = Flask(__name__)
            CORS(cls._instance.app)
            cls._instance.socketio = SocketIO(cls._instance.app, cors_allowed_origins="*", async_mode='threading')
            cls._instance.thread = None
            cls._instance.running = False
            
            # Static file serving for UI
            cls._instance.ui_path = Path(__file__).parent.parent / "ui"
            
            @cls._instance.app.route('/')
            def serve_ui():
                return send_from_directory(cls._instance.ui_path, 'index.html')

            @cls._instance.app.route('/<path:path>')
            def serve_static(path):
                if os.path.exists(cls._instance.ui_path / path):
                    return send_from_directory(cls._instance.ui_path, path)
                return send_from_directory(cls._instance.ui_path, 'index.html')
        return cls._instance

    def start(self, host='0.0.0.0', port=5001):
        if not self.running:
            self.running = True
            def run_server():
                self.socketio.run(self.app, host=host, port=port, debug=False, use_reloader=False, allow_unsafe_werkzeug=True)
            
            self.thread = threading.Thread(target=run_server, daemon=True)
            self.thread.start()
            print(f"[SocketManager] Server started on http://{host}:{port}")

    def emit(self, event, data):
        if self.running:
            try:
                self.socketio.emit(event, data)
            except Exception as e:
                print(f"[SocketManager] Emit error: {e}")

    def on(self, event):
        return self.socketio.on(event)

# Global instance
socket_manager = SocketManager()
command_handler = None

# Register monitoring dashboard routes
try:
    from core.system_monitor import register_monitor_routes
    register_monitor_routes(socket_manager.app)
except Exception as e:
    print(f"[SocketManager] Monitor routes not loaded: {e}")

def register_command_handler(handler):
    global command_handler
    command_handler = handler
    print("[SocketManager] Command handler registered")

@socket_manager.on('connect')
def handle_connect():
    print("[SocketManager] Client connected")
    emit('status', {'state': 'connected', 'message': 'Connected to JARVIS Core'})

@socket_manager.on('command')
def handle_command(data):
    print(f"[SocketManager] Received command from UI: {data}")
    if command_handler:
        command_text = data.get('text', '')
        if command_text:
            # Execute handler in a thread to not block socket
            threading.Thread(target=command_handler, args=(command_text,), daemon=True).start()

moltbot_command_handler = None

def register_moltbot_command_handler(handler):
    global moltbot_command_handler
    moltbot_command_handler = handler
    print("[SocketManager] Moltbot command handler registered")

@socket_manager.on('moltbot_command')
def handle_moltbot_command(data):
    print(f"[SocketManager] Received Moltbot command from UI: {data}")
    if moltbot_command_handler:
        command_text = data.get('text', '')
        if command_text:
            threading.Thread(target=moltbot_command_handler, args=(command_text,), daemon=True).start()


@socket_manager.app.route('/command', methods=['POST'])
def http_command():
    from core.v9_agentic_core import v9_core
    if not v9_core.api_validation.validate_request(request.headers):
        return {"status": "error", "message": "Unauthorized: Missing Configuration or Authorization header (V9 Policy)"}, 401
    try:
        data = request.json
        if not data:
            return {"status": "error", "message": "No JSON data provided"}, 400
            
        command_text = data.get('text', '')
        if command_text and command_handler:
            # We want to return the actual response to the caller (Moltbot)
            # but still speak/act on the local system
            result = command_handler(command_text)
            
            if isinstance(result, dict) and "message" in result:
                return {"status": "success", "message": result["message"]}, 200
            else:
                return {"status": "success", "message": f"Command '{command_text}' received and processing"}, 200
        else:
            return {"status": "error", "message": "No command text or handler not registered"}, 400
    except Exception as e:
        return {"status": "error", "message": str(e)}, 500

agent_task_handler = None

def register_agent_task_handler(handler):
    global agent_task_handler
    agent_task_handler = handler
    print("[SocketManager] Agent Task handler registered")

@socket_manager.app.route('/api/agent/task', methods=['POST'])
def http_agent_task():
    """
    JARVIS OWN API TO COMPLETE ANY TASKS.
    Enables 100% autonomous task loops via HTTP request.
    Example payload: {"goal": "Search youtube for atif aslam and play"}
    """
    from core.v9_agentic_core import v9_core
    if not v9_core.api_validation.validate_request(request.headers):
        return {"status": "error", "message": "Unauthorized: Missing Configuration or Authorization header (V9 Policy)"}, 401
    
    try:
        data = request.json
        if not data:
            return {"status": "error", "message": "No JSON data provided"}, 400
            
        goal = data.get('goal', '')
        if goal and agent_task_handler:
            # We must execute Agent Mode synchronously so the caller gets the result,
            # or we could return early. Agent mode can take 10+ mins. Let's return a success
            # response immediately and run it in background, OR run synchronously for APIs.
            # We'll run in a background thread and return immediately to prevent HTTP timeouts.
            print(f"🚀 [JARVIS API] Autonomously initiating goal: {goal}")
            threading.Thread(target=agent_task_handler, args=(goal,), daemon=True).start()
            return {"status": "success", "message": f"Autonomous Agent Mode initiated for goal: {goal}"}, 202
        else:
            return {"status": "error", "message": "No goal provided or handler not registered"}, 400
    except Exception as e:
        return {"status": "error", "message": f"Agent API Error: {str(e)}"}, 500

@socket_manager.on('get_system_prompt')
def handle_get_system_prompt():
    from core.brain import JarvisBrain
    # We need access to the live brain instance.
    # Usually it's attached to the global 'jarvis' instance in jarvis.py
    # or we can try to find it. For now, we'll emit the current prompt if we can.
    if hasattr(socket_manager, 'brain'):
        prompt = getattr(socket_manager.brain, 'custom_system_prompt', '')
        emit('system_prompt', {'prompt': prompt})

@socket_manager.on('set_system_prompt')
def handle_set_system_prompt(data):
    prompt = data.get('prompt', '')
    if hasattr(socket_manager, 'brain'):
        socket_manager.brain.set_custom_system_prompt(prompt)
        emit('status', {'state': 'ready', 'message': 'System prompt updated successfully.'})

@socket_manager.on('toggle_soul_mode')
def handle_toggle_soul_mode(data):
    active = data.get('active', False)
    if hasattr(socket_manager, 'brain'):
        socket_manager.brain.soul_mode_active = active
        msg = "SUPREME AUTONOMY ACTIVATED" if active else "Supreme Autonomy Deactivated"
        emit('status', {'state': 'ready', 'message': msg})
        emit('soul_mode_update', {'active': active})
