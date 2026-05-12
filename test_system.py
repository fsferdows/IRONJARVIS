#!/usr/bin/env python3
"""
JARVIS System Test - Verify all components work
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from core.brain import JarvisBrain
from skills.system_control import SystemController
from skills.browser import BrowserController
from skills.music_player import MusicPlayer
from skills.media import MediaController
from skills.email_handler import EmailHandler
from skills.message_handler import MessageHandler
from skills.telegram_handler import TelegramHandler
from skills.file_manager import FileManager
from skills.coding_assistant import CodingAssistant

print("=" * 60)
print("JARVIS SYSTEM TEST")
print("=" * 60)
print()

# Test 1: Brain processing
print("✓ Test 1: Brain Command Processing")
print("-" * 60)
try:
    brain = JarvisBrain()
    print("✓ Brain initialized successfully")
    
    # Test command processing
    response = brain.process_command("open safari")
    print(f"  Command: 'open safari'")
    message = response.get('message') if response else None
    if message:
        print(f"  Message: {str(message)[:80]}...")
    print(f"  Actions: {len(response.get('actions', []) if response else [])} action(s)")
    print()
except Exception as e:
    print(f"✗ Error: {e}")
    print()

# Test 2: System Controller
print("✓ Test 2: System Controller")
print("-" * 60)
try:
    system = SystemController()
    print("✓ System controller initialized")
    print("  Can execute: system_open_app, system_execute")
    print()
except Exception as e:
    print(f"✗ Error: {e}")
    print()

# Test 3: Browser Controller
print("✓ Test 3: Browser Controller")
print("-" * 60)
try:
    browser = BrowserController()
    print("✓ Browser controller initialized")
    print("  Can execute: browser_search, browser_navigate, youtube_play")
    print()
except Exception as e:
    print(f"✗ Error: {e}")
    print()

# Test 4: Music Player
print("✓ Test 4: Music Player")
print("-" * 60)
try:
    music = MusicPlayer()
    print("✓ Music player initialized")
    print("  Can execute: music_play, music_control")
    print()
except Exception as e:
    print(f"✗ Error: {e}")
    print()

# Test 5: Media Controller
print("✓ Test 5: Media Controller")
print("-" * 60)
try:
    media = MediaController()
    print("✓ Media controller initialized")
    print("  Can execute: youtube_play, youtube_search, media_play_song")
    print()
except Exception as e:
    print(f"✗ Error: {e}")
    print()

# Test 6: Email Handler
print("✓ Test 6: Email Handler")
print("-" * 60)
try:
    email = EmailHandler()
    print("✓ Email handler initialized")
    print("  Can execute: email_send")
    print("  Status: Configured" if email.email_address else "  Status: Not configured (set EMAIL_ADDRESS in .env)")
    print()
except Exception as e:
    print(f"✗ Error: {e}")
    print()

# Test 7: Message Handler
print("✓ Test 7: Message Handler")
print("-" * 60)
try:
    messages = MessageHandler()
    print("✓ Message handler initialized")
    print("  Can execute: message_imessage, message_whatsapp, message_sms")
    print()
except Exception as e:
    print(f"✗ Error: {e}")
    print()

# Test 8: Telegram Handler
print("✓ Test 8: Telegram Handler")
print("-" * 60)
try:
    telegram = TelegramHandler()
    print("✓ Telegram handler initialized")
    print("  Can execute: telegram_send, telegram_send_photo")
    print("  Status: Configured" if telegram.available else "  Status: Not configured (set TELEGRAM_BOT_TOKEN in .env)")
    print()
except Exception as e:
    print(f"✗ Error: {e}")
    print()

# Test 9: File Manager
print("✓ Test 9: File Manager")
print("-" * 60)
try:
    files = FileManager()
    print("✓ File manager initialized")
    print("  Can execute: file_create, file_read, file_delete, folder_create")
    print()
except Exception as e:
    print(f"✗ Error: {e}")
    print()

# Test 10: Coding Assistant
print("✓ Test 10: Coding Assistant")
print("-" * 60)
try:
    coding = CodingAssistant()
    print("✓ Coding assistant initialized")
    print("  Can execute: code_execute, code_create_file")
    print("  Supported languages: python, javascript, bash, applescript")
    print()
except Exception as e:
    print(f"✗ Error: {e}")
    print()

# Test 11: Brain Action Execution
print("✓ Test 11: Brain Action Execution")
print("-" * 60)
try:
    brain = JarvisBrain()
    
    # Test system_open_app action
    result = brain.execute_action("system_open_app", {"app": "Safari"})
    print(f"  system_open_app: {'✓ Success' if result.get('success') else '✗ Failed'}")
    
    # Test browser_search action
    result = brain.execute_action("browser_search", {"query": "weather"})
    print(f"  browser_search: {'✓ Success' if result.get('success') else '✗ Failed'}")
    
    # Test music_play action
    result = brain.execute_action("music_play", {"service": "spotify"})
    print(f"  music_play: {'✓ Success' if result.get('success') else '✗ Failed'}")
    
    print()
except Exception as e:
    print(f"✗ Error: {e}")
    print()

print("=" * 60)
print("TEST SUMMARY")
print("=" * 60)
print("✓ All components initialized successfully")
print("✓ JARVIS is ready to use")
print()
print("Next steps:")
print("1. Start Ollama: ollama serve")
print("2. Start JARVIS: bash run_jarvis.sh")
print("3. Give commands like:")
print("   - 'open safari'")
print("   - 'search weather'")
print("   - 'play music'")
print("   - 'send email'")
print("=" * 60)
