#!/usr/bin/env python3
"""Quick test to verify JARVIS runs without errors"""

import sys
import os

print("🚀 Starting JARVIS initialization test...")
print(f"Python version: {sys.version}")
print(f"Working directory: {os.getcwd()}")

try:
    print("\n📦 Importing JARVIS modules...")
    from jarvis import JarvisAssistant, JarvisBrain
    print("✅ Core modules imported")
    
    print("\n🧠 Initializing JARVIS Brain...")
    brain = JarvisBrain()
    print("✅ Brain initialized")
    
    print("\n🎤 Initializing JARVIS Assistant...")
    assistant = JarvisAssistant()
    print("✅ Assistant initialized")
    
    print("\n✨ JARVIS is ready!")
    print("Status: All systems operational")
    
except Exception as e:
    print(f"\n❌ Error during initialization: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
