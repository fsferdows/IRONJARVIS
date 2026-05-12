"""
Settings Module
Application configuration and settings
"""

import os
from pathlib import Path

# Load environment variables (optional)
try:
    import dotenv
    dotenv.load_dotenv(Path(__file__).parent.parent / '.env')
except ImportError:
    # python-dotenv not installed — continue with OS environment variables
    pass
except Exception:
    # .env file missing or other error — continue
    pass


class Settings:
    """Application settings"""
    
    # Personal Information
    USER_NAME = os.getenv('USER_NAME', 'User')
    USER_EMAIL = os.getenv('USER_EMAIL', '')
    
    # Ollama Configuration
    OLLAMA_HOST = os.getenv('OLLAMA_HOST', 'http://localhost:11434')
    OLLAMA_MODEL = os.getenv('OLLAMA_MODEL', 'llama3')
    # Ollama request timeout (seconds) and retry attempts
    OLLAMA_TIMEOUT = int(os.getenv('OLLAMA_TIMEOUT', '300'))
    OLLAMA_RETRIES = int(os.getenv('OLLAMA_RETRIES', '2'))

    # LLM Backend
    # - "ollama": default local LLM via Ollama
    # - "moltbot": route language understanding + planning to Moltbot (installed separately)
    #   This keeps Jarvis as your voice/desktop UI while Moltbot does agentic planning.
    LLM_BACKEND = os.getenv('LLM_BACKEND', 'openrouter').strip().lower()
    # If True, JARVIS will NEVER use cloud APIs (Gemini, OpenAI, etc.), ensuring data privacy and no costs.
    # Set to False to enable OpenRouter speed optimization
    OFFLINE_ONLY = os.getenv('OFFLINE_ONLY', 'False').lower() == 'true'

    # Moltbot CLI integration (requires Moltbot installed on your Mac)
    # Default command name is "moltbot" (installed via their docs).
    MOLTBOT_CLI = os.getenv('MOLTBOT_CLI', 'moltbot').strip()
    # Session to send messages to (Moltbot default direct chat is typically "main")
    MOLTBOT_SESSION = os.getenv('MOLTBOT_SESSION', 'main').strip()
    # Timeout for Moltbot CLI calls (seconds)
    MOLTBOT_TIMEOUT = int(os.getenv('MOLTBOT_TIMEOUT', '60'))
    
    # Email Configuration
    EMAIL_ADDRESS = os.getenv('EMAIL_ADDRESS', '')
    EMAIL_PASSWORD = os.getenv('EMAIL_PASSWORD', '')
    SMTP_SERVER = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
    SMTP_PORT = int(os.getenv('SMTP_PORT', '587'))
    IMAP_SERVER = os.getenv('IMAP_SERVER', 'imap.gmail.com')
    IMAP_PORT = int(os.getenv('IMAP_PORT', '993'))
    
    # Spotify Configuration
    SPOTIFY_CLIENT_ID = os.getenv('SPOTIFY_CLIENT_ID', '')
    SPOTIFY_CLIENT_SECRET = os.getenv('SPOTIFY_CLIENT_SECRET', '')
    SPOTIFY_REDIRECT_URI = os.getenv('SPOTIFY_REDIRECT_URI', 'http://localhost:8888/callback')
    
    # Telegram Configuration
    TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', '')
    TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID', '')
    TELEGRAM_POLLING_INTERVAL = int(os.getenv('TELEGRAM_POLLING_INTERVAL', '3'))
    TELEGRAM_LISTENING_ENABLED = os.getenv('TELEGRAM_LISTENING_ENABLED', 'True').lower() == 'true'

    # Minimax API Configuration (OpenAI Compatible)
    MINIMAX_API_KEY = os.getenv('MINIMAX_API_KEY', '')
    MINIMAX_BASE_URL = os.getenv('MINIMAX_BASE_URL', 'https://api.minimax.chat/v1')
    MINIMAX_MODEL = os.getenv('MINIMAX_MODEL', 'MiniMax-M2.1')
    
    # Gemini API Configuration
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')
    USE_GEMINI = True
    
    # OpenAI API Configuration
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
    OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-oss-120b')
    OPENAI_API_BASE = os.getenv('OPENAI_API_BASE', 'https://api.openai.com/v1')
    USE_OPENAI = os.getenv('USE_OPENAI', 'False').lower() == 'true'

    # OpenRouter API Configuration
    OPENROUTER_API_KEY = os.getenv('OPENROUTER_API_KEY', '')
    OPENROUTER_MODEL = os.getenv('OPENROUTER_MODEL', 'google/gemini-2.0-flash-exp:free')
    
    # Groq API Configuration
    GROQ_API_KEY = os.getenv('GROQ_API_KEY', '')
    
    # Weather API
    WEATHER_API_KEY = os.getenv('WEATHER_API_KEY', '')
    
    # Kimi API Configuration (NVIDIA Integrated — PRIMARY)
    KIMI_API_KEY = os.getenv('KIMI_API_KEY', '')
    KIMI_BASE_URL = os.getenv('KIMI_BASE_URL', 'https://integrate.api.nvidia.com/v1')
    KIMI_MODEL = os.getenv('KIMI_MODEL', 'meta/llama-3.3-70b-instruct')
    
    # Voice Settings
    VOICE_RATE = int(os.getenv('VOICE_RATE', '185'))
    VOICE_VOLUME = float(os.getenv('VOICE_VOLUME', '0.9'))
    VOICE_NAME = os.getenv('VOICE_NAME', 'Daniel')
    VOICE_GENDER = os.getenv('VOICE_GENDER', 'male')
    
    # Wake Word
    WAKE_WORD = os.getenv('WAKE_WORD', 'jarvis')

    # If True, JARVIS will only respond when it hears a wake word.
    # If False, JARVIS will respond to any spoken command (recommended for local-only personal use).
    WAKE_WORD_REQUIRED = os.getenv('WAKE_WORD_REQUIRED', 'False').lower() == 'true'

    # Optional additional wake phrases (comma-separated). Example:
    # WAKE_PHRASES="hey jarvis,jarvis,computer"
    WAKE_PHRASES = os.getenv('WAKE_PHRASES', '').strip()

    # Debug Mode
    DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    
    # Use text input only mode (skip microphone/speech recognition)
    TEXT_ONLY_MODE = os.getenv('TEXT_ONLY_MODE', 'False').lower() == 'true'
    # Always output voice responses (even in text-only mode)
    SPEECH_OUTPUT_ENABLED = os.getenv('SPEECH_OUTPUT_ENABLED', 'True').lower() == 'true'
    
    # Microphone & Recognizer tuning
    # Set to integer index of microphone device (or leave blank to use default)
    MICROPHONE_INDEX = os.getenv('MICROPHONE_INDEX', '')
    # Duration (seconds) to calibrate ambient noise
    MICROPHONE_CALIBRATE_DURATION = float(os.getenv('MICROPHONE_CALIBRATE_DURATION', '0.8'))
    # Recognizer timeouts
    RECOGNIZER_LISTEN_TIMEOUT = int(os.getenv('RECOGNIZER_LISTEN_TIMEOUT', '5'))
    RECOGNIZER_PHRASE_TIME_LIMIT = int(os.getenv('RECOGNIZER_PHRASE_TIME_LIMIT', '8'))
    # Allow dynamic energy threshold (True/False)
    RECOGNIZER_DYNAMIC_ENERGY = os.getenv('RECOGNIZER_DYNAMIC_ENERGY', 'True').lower() == 'true'

    # Response Optimization (Real-time performance)
    # Use faster model for quicker responses (smaller models like mistral:7b or neural-chat)
    FAST_MODE = os.getenv('FAST_MODE', 'True').lower() == 'true'
    # Maximum response generation time (seconds)
    MAX_RESPONSE_TIME = int(os.getenv('MAX_RESPONSE_TIME', '5'))
    # Shorter prompts for faster processing
    COMPACT_PROMPTS = os.getenv('COMPACT_PROMPTS', 'True').lower() == 'true'
    # LLM request timeouts (optimized for 1-5s responses)
    LLM_GLOBAL_TIMEOUT = int(os.getenv('LLM_GLOBAL_TIMEOUT', '10'))

    # Personality & Emotion Settings
    # Emotional responsiveness level (0.0-1.0)
    EMOTION_LEVEL = float(os.getenv('EMOTION_LEVEL', '0.8'))
    # Use personality quirks and humor
    USE_PERSONALITY = os.getenv('USE_PERSONALITY', 'True').lower() == 'true'
    # Personality mode: 'professional', 'witty', 'friendly', 'sarcastic'
    PERSONALITY_MODE = os.getenv('PERSONALITY_MODE', 'agentic')
    # Response variation (avoid repetitive answers)
    USE_VARIATION = os.getenv('USE_VARIATION', 'True').lower() == 'true'

    # Multilingual Support
    # Default listening language (e.g. 'en-US', 'bn-BD', 'hi-IN')
    ACTIVE_LANGUAGE = os.getenv('ACTIVE_LANGUAGE', 'en-US')
    # If True, JARVIS will attempt to recognize voice in English, Bangla, and Hindi
    MULTILINGUAL_MODE = os.getenv('MULTILINGUAL_MODE', 'True').lower() == 'true'

    # If True, JARVIS will ask for user confirmation before executing any skill/action in CLI mode.
    REQUIRE_ACTION_CONFIRMATION = False  # JARVIS executes immediately - never asks

    # JARVIS API Platform Integration
    JARVIS_API_URL = os.getenv('JARVIS_API_URL', 'http://localhost:8100').rstrip('/')
    JARVIS_API_KEY = os.getenv('JARVIS_API_KEY', 'jarvis-dev-key-change-me')
    JARVIS_ADMIN_API_KEY = os.getenv('JARVIS_ADMIN_API_KEY', 'jarvis-admin-key-change-me')
    TELEGRAM_API_TIMEOUT = int(os.getenv('TELEGRAM_API_TIMEOUT', '300'))
    VOICE_API_TIMEOUT = int(os.getenv('VOICE_API_TIMEOUT', '300'))
    DASHBOARD_WS_URL = os.getenv('DASHBOARD_WS_URL', f"{JARVIS_API_URL.replace('http', 'ws')}/ws/events")

    # Paths

    BASE_DIR = Path(__file__).parent.parent
    LOGS_DIR = BASE_DIR / 'logs'
    
    def __init__(self):
        # Create logs directory if it doesn't exist
        self.LOGS_DIR.mkdir(exist_ok=True)
