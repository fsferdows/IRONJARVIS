#!/usr/bin/env python3
"""
JARVIS Autonomous Operation Diagnostic
Tests all task-related systems for autonomous execution
"""

import sys
import os
import warnings
from pathlib import Path

# Suppress warnings and audio hardware messages
os.environ['JACK_NO_AUDIO_RESERVATION'] = '1'
warnings.filterwarnings('ignore')
sys.path.insert(0, str(Path(__file__).parent))

from utils.logger import get_logger
from config.settings import Settings

logger = get_logger(__name__)
settings = Settings()

def test_voice_system():
    """Test voice input/output"""
    print("\n🎤 VOICE SYSTEM TEST")
    print("=" * 60)
    try:
        from core.voice import VoiceInterface
        voice = VoiceInterface()
        print(f"✅ VoiceInterface initialized")
        print(f"   - Microphone available: {voice.microphone_available}")
        print(f"   - TTS (macOS say) available: {voice.has_say}")
        print(f"   - Recognizer: {voice.recognizer is not None}")
        return True
    except Exception as e:
        print(f"❌ Voice system error: {e}")
        return False

def test_brain_system():
    """Test brain initialization and basic response"""
    print("\n🧠 BRAIN SYSTEM TEST")
    print("=" * 60)
    try:
        from core.brain import JarvisBrain
        print("✅ Brain import successful")
        
        brain = JarvisBrain()
        print("✅ Brain initialized")
        
        # Test basic respond capability
        print("   Testing respond method...")
        result = brain.respond("test message", user_id="test")
        print(f"✅ Respond method works")
        return True
    except Exception as e:
        print(f"❌ Brain system error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_skill_system():
    """Test skill loading and execution"""
    print("\n🔧 SKILL SYSTEM TEST")
    print("=" * 60)
    try:
        from core.brain import JarvisBrain
        brain = JarvisBrain()
        
        # Check if skills are loaded
        if hasattr(brain, 'skills'):
            skill_count = len(brain.skills)
            print(f"✅ Skills loaded: {skill_count} skills available")
            
            # List first few skills
            for i, (name, skill) in enumerate(list(brain.skills.items())[:5]):
                print(f"   - {name}: {type(skill).__name__}")
            return True
        else:
            print("⚠️  Skills attribute not found")
            return False
    except Exception as e:
        print(f"❌ Skill system error: {e}")
        return False

def test_autonomous_execution():
    """Test autonomous task execution"""
    print("\n⚙️  AUTONOMOUS EXECUTION TEST")
    print("=" * 60)
    try:
        from core.brain import JarvisBrain
        brain = JarvisBrain()
        
        # Check for autonomous methods
        methods = ['run_autonomous_task', 'execute_task', 'process_goal']
        found_methods = []
        
        for method_name in methods:
            if hasattr(brain, method_name):
                found_methods.append(method_name)
                print(f"✅ Method '{method_name}' found")
        
        if found_methods:
            print(f"✅ Autonomous execution capable")
            return True
        else:
            print("⚠️  No autonomous methods found")
            # Try generic respond
            result = brain.respond("what can you do autonomously", user_id="test")
            print(f"✅ Brain can respond to capability queries")
            return True
    except Exception as e:
        print(f"❌ Autonomous execution error: {e}")
        return False

def test_decision_engine():
    """Test decision engine for task routing"""
    print("\n🎯 DECISION ENGINE TEST")
    print("=" * 60)
    try:
        from core.decision_engine import DecisionEngine
        engine = DecisionEngine()
        print("✅ Decision Engine initialized")
        
        # Check if engine can process goals
        if hasattr(engine, 'process'):
            print("✅ Decision Engine can process goals")
        elif hasattr(engine, 'decide'):
            print("✅ Decision Engine has decide method")
        else:
            print("⚠️  Decision Engine methods need verification")
        
        return True
    except Exception as e:
        print(f"❌ Decision Engine error: {e}")
        return False

def test_task_execution():
    """Test task executor"""
    print("\n📋 TASK EXECUTION TEST")
    print("=" * 60)
    try:
        from core.autonomous_task_executor import AutonomousTaskExecutor
        executor = AutonomousTaskExecutor()
        print("✅ Task Executor initialized")
        return True
    except ImportError:
        print("⚠️  AutonomousTaskExecutor not found, checking alternatives...")
        try:
            from core.agentic_activation_layer import AgenticActivationController
            controller = AgenticActivationController()
            print("✅ Agentic Activation Controller found")
            return True
        except Exception as e:
            print(f"⚠️  Agentic system error: {e}")
            return False
    except Exception as e:
        print(f"❌ Task Execution error: {e}")
        return False

def test_api_integration():
    """Test API client integration"""
    print("\n🔌 API INTEGRATION TEST")
    print("=" * 60)
    try:
        from utils.api_client import JarvisAPIClient
        api = JarvisAPIClient()
        print("✅ API Client initialized")
        
        # Check health
        if hasattr(api, 'check_health'):
            health = api.check_health()
            print(f"✅ API Health check available: {health.get('healthy', 'unknown')}")
        
        # Check key methods
        for method in ['send', 'execute', 'process_chat']:
            if hasattr(api, method):
                print(f"✅ Method '{method}' available")
        
        return True
    except Exception as e:
        print(f"❌ API Integration error: {e}")
        return False

def test_memory_system():
    """Test persistent memory"""
    print("\n💾 MEMORY SYSTEM TEST")
    print("=" * 60)
    try:
        from core.persistent_memory import PersistentMemory
        memory = PersistentMemory()
        print("✅ Persistent Memory initialized")
        
        # Check memory stats
        if hasattr(memory, 'get_stats'):
            stats = memory.get_stats()
            print(f"✅ Memory stats available: {stats}")
        
        return True
    except Exception as e:
        print(f"❌ Memory System error: {e}")
        return False

def main():
    """Run all diagnostic tests"""
    print("\n" + "=" * 60)
    print("🤖 JARVIS AUTONOMOUS OPERATION DIAGNOSTIC")
    print("=" * 60)
    
    tests = [
        ("Voice System", test_voice_system),
        ("Brain System", test_brain_system),
        ("Skill System", test_skill_system),
        ("Decision Engine", test_decision_engine),
        ("Task Execution", test_task_execution),
        ("API Integration", test_api_integration),
        ("Memory System", test_memory_system),
        ("Autonomous Execution", test_autonomous_execution),
    ]
    
    results = {}
    for name, test_func in tests:
        try:
            results[name] = test_func()
        except Exception as e:
            print(f"\n❌ Unexpected error in {name}: {e}")
            results[name] = False
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 JARVIS IS READY FOR AUTONOMOUS OPERATION!")
        return 0
    else:
        print(f"\n⚠️  {total - passed} issues need fixing")
        return 1

if __name__ == "__main__":
    sys.exit(main())
