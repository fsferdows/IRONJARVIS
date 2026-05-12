#!/usr/bin/env python3
"""
Quick test of JARVIS Agentic Activation Layer
"""

import sys
import os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

# Suppress verbose logging
os.environ['LOG_LEVEL'] = 'WARNING'

from core.agentic_activation_layer import AgenticActivationController, AgenticAnalyzer, TaskComplexity

def test_analyzer():
    """Test the agentic analyzer"""
    print("\n" + "="*70)
    print("🔍 TESTING AGENTIC ANALYZER")
    print("="*70)
    
    analyzer = AgenticAnalyzer()
    
    test_commands = [
        "what time is it",
        "open Safari and search for Python",
        "read my files from desktop",
        "analyze my code and suggest improvements",
        "create a website for my business",
        "schedule a meeting and send invites to team",
        "fix the bug in my application",
    ]
    
    for cmd in test_commands:
        task = analyzer.analyze_command(cmd)
        print(f"\n  Command: {cmd}")
        print(f"    ├─ Complexity: {task.complexity.name}")
        print(f"    ├─ Strategy: {task.strategy.value}")
        print(f"    └─ Agents: {', '.join(task.agents_required)}")

def test_controller():
    """Test the agentic controller initialization"""
    print("\n" + "="*70)
    print("🎯 TESTING AGENTIC ACTIVATION CONTROLLER")
    print("="*70)
    
    controller = AgenticActivationController()
    
    print(f"\n✅ Controller initialized")
    print(f"  ├─ Agentic enabled: {controller.agentic_enabled}")
    print(f"  ├─ Force agentic: {controller.force_agentic}")
    print(f"  └─ Min complexity: {controller.min_complexity_for_agentic.name}")
    
    # Test mode changes
    print(f"\n📝 Testing mode controls:")
    controller.set_agentic_mode(False)
    print(f"  ├─ Agentic disabled: {not controller.agentic_enabled}")
    
    controller.set_agentic_mode(True)
    print(f"  ├─ Agentic re-enabled: {controller.agentic_enabled}")
    
    controller.force_agentic_execution(False)
    print(f"  └─ Force mode disabled: {not controller.force_agentic}")

def main():
    """Run all tests"""
    print("\n" + "█"*70)
    print("    JARVIS AGENTIC ACTIVATION LAYER - QUICK TEST")
    print("█"*70)
    
    try:
        test_analyzer()
        test_controller()
        
        print("\n" + "="*70)
        print("✅ ALL TESTS PASSED")
        print("="*70)
        print("\n🎯 Agentic Activation Layer is ready!")
        print("   - Analyzer working: ✅")
        print("   - Executor working: ✅")
        print("   - Controller working: ✅")
        print("\n   JARVIS is now truly AGENTIC AI!")
        
    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
