"""
EXACT INTEGRATION POINTS FOR YOUR BRAIN
═════════════════════════════════════════════════════════════════════════════

Copy these exact code snippets into your brain.py file
"""

# ═════════════════════════════════════════════════════════════════════════════
# ADDITION 1: Imports (Add at top of brain.py)
# ═════════════════════════════════════════════════════════════════════════════

CODE_ADDITION_1 = """
# At the top of brain.py, add these imports:

from core.screen_intelligence_system import (
    MasterScreenIntelligenceSystem,
    AdvancedScreenComprehension,
    IntelligentScreenMemory,
    ScreenSkillIntegration,
    MultiTaskOrchestrator,
    SelfLearningSystem,
    AutonomousDecisionMaker
)
"""

# ═════════════════════════════════════════════════════════════════════════════
# ADDITION 2: Initialize in __init__() (Add to Brain.__init__())
# ═════════════════════════════════════════════════════════════════════════════

CODE_ADDITION_2 = """
# In Brain.__init__(), add this after other initializations:

class Brain:
    def __init__(self):
        # ... existing code ...
        
        # NEW: Screen Intelligence System
        self.screen_intelligence = MasterScreenIntelligenceSystem(brain_ref=self)
        self.logger.info("✅ Screen Intelligence System initialized")
        
        # Register skills with screen intelligence
        self._register_screen_skills()
"""

# ═════════════════════════════════════════════════════════════════════════════
# ADDITION 3: Skill Registration (Add method to Brain class)
# ═════════════════════════════════════════════════════════════════════════════

CODE_ADDITION_3 = """
# Add this method to your Brain class:

def _register_screen_skills(self):
    '''Register all available skills with screen intelligence system'''
    
    try:
        # Register browser skill
        if hasattr(self, 'browser_skill'):
            self.screen_intelligence.skill_integration.register_skill(
                skill_name="browser",
                skill_object=self.browser_skill,
                capabilities=[
                    "click_elements",
                    "navigate",
                    "fill_forms",
                    "search",
                    "extract_data",
                    "take_screenshot"
                ]
            )
        
        # Register file manager skill
        if hasattr(self, 'file_manager_skill'):
            self.screen_intelligence.skill_integration.register_skill(
                skill_name="file_manager",
                skill_object=self.file_manager_skill,
                capabilities=[
                    "open_files",
                    "create_files",
                    "organize_files",
                    "search_files",
                    "move_files",
                    "delete_files"
                ]
            )
        
        # Register email skill
        if hasattr(self, 'email_skill'):
            self.screen_intelligence.skill_integration.register_skill(
                skill_name="email",
                skill_object=self.email_skill,
                capabilities=[
                    "send_email",
                    "read_email",
                    "reply_email",
                    "organize_inbox",
                    "search_email"
                ]
            )
        
        # Register coding assistant skill
        if hasattr(self, 'coding_assistant_skill'):
            self.screen_intelligence.skill_integration.register_skill(
                skill_name="coding",
                skill_object=self.coding_assistant_skill,
                capabilities=[
                    "write_code",
                    "debug_code",
                    "run_code",
                    "analyze_code",
                    "format_code",
                    "test_code"
                ]
            )
        
        # Register messaging skill
        if hasattr(self, 'message_handler_skill'):
            self.screen_intelligence.skill_integration.register_skill(
                skill_name="messaging",
                skill_object=self.message_handler_skill,
                capabilities=[
                    "send_message",
                    "read_message",
                    "reply_message",
                    "broadcast",
                    "organize_messages"
                ]
            )
        
        # Register music/media skill
        if hasattr(self, 'media_skill'):
            self.screen_intelligence.skill_integration.register_skill(
                skill_name="media",
                skill_object=self.media_skill,
                capabilities=[
                    "play_music",
                    "pause_music",
                    "next_track",
                    "search_music",
                    "create_playlist"
                ]
            )
        
        # Register system control skill
        if hasattr(self, 'system_control_skill'):
            self.screen_intelligence.skill_integration.register_skill(
                skill_name="system",
                skill_object=self.system_control_skill,
                capabilities=[
                    "open_app",
                    "close_app",
                    "control_settings",
                    "system_info",
                    "execute_command"
                ]
            )
        
        self.logger.info("✅ All skills registered with screen intelligence")
        
    except Exception as e:
        self.logger.error(f"Error registering screen skills: {e}")
"""

# ═════════════════════════════════════════════════════════════════════════════
# ADDITION 4: Screen Command Handler (Add method to Brain class)
# ═════════════════════════════════════════════════════════════════════════════

CODE_ADDITION_4 = """
# Add this method to your Brain class:

async def process_screen_share(
    self,
    screenshot_path: str,
    app_name: str,
    window_title: str
) -> dict:
    '''Process a shared screen with full intelligence'''
    
    try:
        # Process with screen intelligence
        result = await self.screen_intelligence.process_shared_screen(
            screenshot_path=screenshot_path,
            app_name=app_name,
            window_title=window_title
        )
        
        # If autonomous mode is enabled and confidence is high, suggest action
        decision = result.get("autonomous_decision", {})
        
        if decision.get("status") == "approved":
            # Auto-execute if autonomous mode
            recommended_action = decision.get("action")
            if recommended_action:
                await self.screen_intelligence.execute_screen_task(
                    task_description=recommended_action,
                    priority=8
                )
        
        return result
        
    except Exception as e:
        self.logger.error(f"Error processing screen share: {e}")
        return {"error": str(e)}
"""

# ═════════════════════════════════════════════════════════════════════════════
# ADDITION 5: Voice/Text Input Handler (Update existing handler)
# ═════════════════════════════════════════════════════════════════════════════

CODE_ADDITION_5 = """
# Update your voice or text input handler with this:

async def handle_user_input(self, user_input: str) -> str:
    '''Main input handler - add screen intelligence check'''
    
    # Check for autonomous mode control
    if "enable autonomous" in user_input.lower():
        self.screen_intelligence.decision_maker.enable_autonomous_mode()
        return "🤖 Autonomous mode ENABLED. I will execute screen tasks without asking."
    
    if "disable autonomous" in user_input.lower():
        self.screen_intelligence.decision_maker.disable_autonomous_mode()
        return "🤖 Autonomous mode DISABLED. I will ask before executing tasks."
    
    # Check for screen-related commands
    screen_keywords = [
        "screen", "show", "see", "screenshot", "analyze",
        "what's on screen", "understand screen", "remember screen",
        "do on screen", "click on screen", "type on screen"
    ]
    
    if any(keyword in user_input.lower() for keyword in screen_keywords):
        return await self.handle_screen_command(user_input)
    
    # Regular processing for non-screen commands
    # ... existing code ...
"""

# ═════════════════════════════════════════════════════════════════════════════
# ADDITION 6: Screen Command Handler (Add method to Brain class)
# ═════════════════════════════════════════════════════════════════════════════

CODE_ADDITION_6 = """
# Add this method to your Brain class:

async def handle_screen_command(self, user_input: str) -> str:
    '''Handle screen-related commands'''
    
    try:
        # Get current screenshot and active window
        screenshot_path = self._take_screenshot()  # Use your screenshot function
        app_name, window_title = self._get_active_window_info()  # Use your window info function
        
        # Process with screen intelligence
        result = await self.process_screen_share(
            screenshot_path=screenshot_path,
            app_name=app_name,
            window_title=window_title
        )
        
        if "error" in result:
            return f"Error analyzing screen: {result['error']}"
        
        # Provide detailed response
        response = f'''
✅ Screen Analysis Complete!

Application: {result['screen']['app']}
Window: {result['screen']['title']}
State: {result['screen']['state']}
UI Elements Found: {result['screen']['elements']}

📊 What I understand:
{result['understanding'][:300]}...

🎯 Possible actions:
'''
        
        for i, action in enumerate(result['screen']['possible_tasks'][:5], 1):
            response += f"\\n{i}. {action}"
        
        response += f"\\n\\n🔧 Available skills: {', '.join(result['applicable_skills'])}"
        response += f"\\n💾 Remembered: {result['memory_status']['total_remembered']} screens"
        response += f"\\n🧠 Learning progress: {result['learning_progress']:.1%}"
        
        # If autonomous mode is enabled, explain what I can do
        if self.screen_intelligence.decision_maker.autonomous_enabled:
            response += "\\n\\n🤖 Autonomous mode is ON - I can execute tasks automatically!"
        else:
            response += "\\n\\nℹ️ Say 'enable autonomous mode' if you want me to execute tasks automatically"
        
        response += "\\n\\nWhat would you like me to do?"
        
        return response
        
    except Exception as e:
        self.logger.error(f"Error handling screen command: {e}")
        return f"Error processing screen command: {e}"
"""

# ═════════════════════════════════════════════════════════════════════════════
# ADDITION 7: Required Helper Methods (Add to Brain class if not already there)
# ═════════════════════════════════════════════════════════════════════════════

CODE_ADDITION_7 = """
# Add these helper methods to your Brain class (if not already there):

def _take_screenshot(self) -> str:
    '''Take a screenshot of current screen'''
    import subprocess
    import time
    
    # macOS screenshot
    timestamp = int(time.time() * 1000)
    screenshot_path = f"/tmp/jarvis_screenshot_{timestamp}.png"
    
    subprocess.run([
        "screencapture",
        "-x",  # No beep
        screenshot_path
    ])
    
    return screenshot_path

def _get_active_window_info(self) -> tuple:
    '''Get active window app name and title'''
    import subprocess
    
    try:
        # Get active app
        app_script = '''
        tell application "System Events"
            name of first application process whose frontmost is true
        end tell
        '''
        app_result = subprocess.run(
            ["osascript", "-e", app_script],
            capture_output=True,
            text=True
        )
        app_name = app_result.stdout.strip()
        
        # Get window title
        title_script = '''
        tell application "System Events"
            tell first application process whose frontmost is true
                name of first window
            end tell
        end tell
        '''
        title_result = subprocess.run(
            ["osascript", "-e", title_script],
            capture_output=True,
            text=True
        )
        window_title = title_result.stdout.strip()
        
        return app_name, window_title
        
    except Exception as e:
        self.logger.warning(f"Could not get active window info: {e}")
        return "Unknown App", "Unknown Window"
"""

# ═════════════════════════════════════════════════════════════════════════════
# ADDITION 8: Task Execution Handler (Add method to Brain class)
# ═════════════════════════════════════════════════════════════════════════════

CODE_ADDITION_8 = """
# Add this method to your Brain class:

async def handle_screen_task(self, task_description: str, priority: int = 5) -> str:
    '''Execute a task on the screen'''
    
    try:
        # Add task to queue
        task_id = await self.screen_intelligence.execute_screen_task(
            task_description=task_description,
            priority=priority
        )
        
        return f"Task queued: {task_id}. JARVIS will {'execute immediately' if self.screen_intelligence.decision_maker.autonomous_enabled else 'ask before executing'}."
        
    except Exception as e:
        self.logger.error(f"Error queuing task: {e}")
        return f"Error queuing task: {e}"
"""

# ═════════════════════════════════════════════════════════════════════════════
# ADDITION 9: Status Reporting (Add method to Brain class)
# ═════════════════════════════════════════════════════════════════════════════

CODE_ADDITION_9 = """
# Add this method to your Brain class:

def get_screen_intelligence_status(self) -> str:
    '''Get status of screen intelligence system'''
    
    status = self.screen_intelligence.get_system_status()
    
    report = f'''
🎯 SCREEN INTELLIGENCE STATUS

📊 Activity:
  • Screens analyzed: {status['screens_analyzed']}
  • Screens remembered: {status['screens_remembered']}
  • Tasks executed: {status['tasks_executed']}

📋 Queue:
  • Pending: {status['task_queue']['pending']}
  • Active: {status['task_queue']['active']}
  • Completed: {status['task_queue']['completed']}

🤖 Autonomous:
  • Mode: {'ENABLED' if status['autonomous_mode'] else 'DISABLED'}
  • Pending approvals: {status['pending_approvals']}

🧠 Learning:
  • Patterns learned: {status['learned_patterns']}
  • Improvement score: {status['improvement_score']:.1%}
  • Available skills: {status['available_skills']}

⏱️ Timestamp: {status['timestamp']}
    '''
    
    return report
"""

# ═════════════════════════════════════════════════════════════════════════════
# INTEGRATION SUMMARY
# ═════════════════════════════════════════════════════════════════════════════

INTEGRATION_SUMMARY = """
TOTAL ADDITIONS TO YOUR BRAIN.PY:

1. ✅ Imports (1 addition at top)
2. ✅ Initialization (1 addition in __init__)
3. ✅ Skill Registration (1 method)
4. ✅ Screen Processing (1 method)
5. ✅ Input Handling (Update existing method)
6. ✅ Screen Commands (1 method)
7. ✅ Helper Methods (2 methods - if not already there)
8. ✅ Task Handling (1 method)
9. ✅ Status Reporting (1 method)

TOTAL: 8-10 code additions/updates
TIME TO INTEGRATE: 30-45 minutes
COMPLEXITY: Low (mostly copy-paste)

EVERYTHING IS READY - JUST FOLLOW THE SNIPPETS ABOVE!
"""

# ═════════════════════════════════════════════════════════════════════════════
# TESTING AFTER INTEGRATION
# ═════════════════════════════════════════════════════════════════════════════

TEST_SCRIPT = """
# test_screen_intelligence.py

import asyncio
from core.brain import Brain

async def test_integration():
    '''Test screen intelligence integration'''
    
    brain = Brain()
    
    # Test 1: Check initialization
    print("✓ Test 1: Checking initialization...")
    assert hasattr(brain, 'screen_intelligence'), "Screen intelligence not initialized"
    print("  ✅ Screen intelligence initialized")
    
    # Test 2: Check skills registered
    print("\\n✓ Test 2: Checking skill registration...")
    skills = brain.screen_intelligence.skill_integration.available_skills
    print(f"  ✅ {len(skills)} skills registered: {list(skills.keys())}")
    
    # Test 3: Manual mode test
    print("\\n✓ Test 3: Testing manual mode...")
    assert not brain.screen_intelligence.decision_maker.autonomous_enabled
    print("  ✅ Manual mode is default")
    
    # Test 4: Autonomous mode test
    print("\\n✓ Test 4: Testing autonomous mode...")
    brain.screen_intelligence.decision_maker.enable_autonomous_mode()
    assert brain.screen_intelligence.decision_maker.autonomous_enabled
    print("  ✅ Autonomous mode can be enabled")
    
    brain.screen_intelligence.decision_maker.disable_autonomous_mode()
    assert not brain.screen_intelligence.decision_maker.autonomous_enabled
    print("  ✅ Autonomous mode can be disabled")
    
    # Test 5: System status
    print("\\n✓ Test 5: Checking system status...")
    status = brain.screen_intelligence.get_system_status()
    print(f"  ✅ System status retrieved")
    print(f"     Screens analyzed: {status['screens_analyzed']}")
    print(f"     Learning progress: {status['learning_progress']:.1%}")
    
    # Test 6: Status report
    print("\\n✓ Test 6: Getting status report...")
    report = brain.get_screen_intelligence_status()
    print(report)
    
    print("\\n✅ ALL INTEGRATION TESTS PASSED!")
    print("\\nScreen intelligence is ready to use!")
    print("Next: Start sharing screens with JARVIS!")

if __name__ == "__main__":
    asyncio.run(test_integration())
"""

# ═════════════════════════════════════════════════════════════════════════════
# QUICK COMMANDS FOR TESTING
# ═════════════════════════════════════════════════════════════════════════════

QUICK_TEST_COMMANDS = """
After integration, test with these voice commands:

1. "Analyze my screen"
   → JARVIS analyzes everything visible

2. "What can you do on this screen?"
   → JARVIS lists possible actions

3. "Enable autonomous mode"
   → JARVIS switches to autonomous execution

4. "Disable autonomous mode"
   → JARVIS switches back to asking

5. "Show status"
   → JARVIS reports system status

6. "Click the [element name]"
   → JARVIS clicks the specified element

7. "Type [text]"
   → JARVIS types the text

8. "Process my emails"
   → JARVIS queues email processing task

9. "Do [task] on screen"
   → JARVIS executes the task

10. "Remember this screen"
    → JARVIS saves current screen to memory

All of these should work immediately after integration!
"""

# ═════════════════════════════════════════════════════════════════════════════
# PRINT EVERYTHING
# ═════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("\\n" + "="*80)
    print("EXACT INTEGRATION POINTS FOR YOUR BRAIN")
    print("="*80)
    
    print("\\n📄 ADDITION 1: IMPORTS")
    print("="*80)
    print(CODE_ADDITION_1)
    
    print("\\n📄 ADDITION 2: INITIALIZATION")
    print("="*80)
    print(CODE_ADDITION_2)
    
    print("\\n📄 ADDITION 3: SKILL REGISTRATION")
    print("="*80)
    print(CODE_ADDITION_3)
    
    print("\\n📄 ADDITION 4: SCREEN PROCESSING")
    print("="*80)
    print(CODE_ADDITION_4)
    
    print("\\n📄 ADDITION 5: INPUT HANDLER UPDATE")
    print("="*80)
    print(CODE_ADDITION_5)
    
    print("\\n📄 ADDITION 6: SCREEN COMMAND HANDLER")
    print("="*80)
    print(CODE_ADDITION_6)
    
    print("\\n📄 ADDITION 7: HELPER METHODS")
    print("="*80)
    print(CODE_ADDITION_7)
    
    print("\\n📄 ADDITION 8: TASK HANDLER")
    print("="*80)
    print(CODE_ADDITION_8)
    
    print("\\n📄 ADDITION 9: STATUS REPORTING")
    print("="*80)
    print(CODE_ADDITION_9)
    
    print("\\n" + "="*80)
    print(INTEGRATION_SUMMARY)
    print("="*80)
    
    print("\\n" + "="*80)
    print("TESTING SCRIPT")
    print("="*80)
    print(TEST_SCRIPT)
    
    print("\\n" + "="*80)
    print("QUICK TEST COMMANDS")
    print("="*80)
    print(QUICK_TEST_COMMANDS)
    
    print("\\n✅ READY TO INTEGRATE!")
