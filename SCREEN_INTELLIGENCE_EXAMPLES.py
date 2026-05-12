"""
SCREEN INTELLIGENCE EXAMPLES
═════════════════════════════════════════════════════════════════════════════

Complete working examples showing how to use JARVIS Screen Intelligence System
"""

import asyncio
from core.screen_intelligence_system import (
    MasterScreenIntelligenceSystem,
    AdvancedScreenComprehension,
    IntelligentScreenMemory,
    ScreenSkillIntegration,
    MultiTaskOrchestrator,
    SelfLearningSystem,
    AutonomousDecisionMaker
)


# ═════════════════════════════════════════════════════════════════════════════
# EXAMPLE 1: BASIC SCREEN ANALYSIS
# ═════════════════════════════════════════════════════════════════════════════

async def example_1_basic_screen_analysis():
    """
    JARVIS analyzes your screen when you share it.
    It understands everything on the screen.
    """
    
    print("=" * 80)
    print("EXAMPLE 1: JARVIS Analyzes Your Screen")
    print("=" * 80)
    
    # Initialize
    intelligence = MasterScreenIntelligenceSystem()
    
    # Simulate sharing a screen (Gmail)
    result = await intelligence.process_shared_screen(
        screenshot_path="/Users/user/Gmail_screenshot.png",
        app_name="Google Chrome",
        window_title="Gmail - Inbox"
    )
    
    print(f"\n✅ Screen Analysis Complete!")
    print(f"\nApplication: {result['screen']['app']}")
    print(f"Window: {result['screen']['title']}")
    print(f"State Detected: {result['screen']['state']}")
    print(f"UI Elements Found: {result['screen']['elements']}")
    
    print(f"\nWHAT JARVIS UNDERSTANDS:")
    print(result['understanding'])
    
    print(f"\nPOSSIBLE ACTIONS:")
    for action in result['screen']['possible_tasks'][:5]:
        print(f"  • {action}")
    
    print(f"\nAPPLICABLE SKILLS:")
    for skill in result['applicable_skills']:
        print(f"  • {skill}")
    
    print(f"\nLEARNING STATUS:")
    print(f"  Remembered screens: {result['memory_status']['total_remembered']}")
    print(f"  Learning progress: {result['learning_progress']:.2%}")


# ═════════════════════════════════════════════════════════════════════════════
# EXAMPLE 2: REMEMBER EVERY SCREEN
# ═════════════════════════════════════════════════════════════════════════════

async def example_2_remember_screens():
    """
    JARVIS remembers every screen you share.
    It can recall similar interactions for faster execution.
    """
    
    print("\n" + "=" * 80)
    print("EXAMPLE 2: JARVIS Remembers Every Screen")
    print("=" * 80)
    
    intelligence = MasterScreenIntelligenceSystem()
    
    # Simulate multiple screen shares
    screens = [
        ("/Gmail_1.png", "Gmail", "Gmail - Inbox"),
        ("/Gmail_2.png", "Gmail", "Gmail - Compose"),
        ("/Gmail_3.png", "Gmail", "Gmail - Inbox"),
    ]
    
    for i, (path, app, title) in enumerate(screens, 1):
        print(f"\nAnalyzing screen {i}...")
        
        result = await intelligence.process_shared_screen(
            screenshot_path=path,
            app_name=app,
            window_title=title
        )
        
        # Remember this interaction
        intelligence.screen_memory.remember_interaction(
            frame=result.get("_frame"),
            actions=[f"Screen {i} analyzed"],
            outcome="success",
            semantic_tags=["email", "gmail", "communication"]
        )
    
    # Now try to recall
    print("\n\nRECALLING SIMILAR INTERACTIONS:")
    similar = intelligence.screen_memory.recall_similar_interactions(
        app_name="Gmail",
        semantic_tags=["email", "gmail"],
        limit=3
    )
    
    print(f"Found {len(similar)} similar past interactions!")
    for entry in similar:
        print(f"  • {entry.timestamp}: {entry.actions_taken}")
    
    # Check what JARVIS learned
    print("\n\nLEARNED KNOWLEDGE:")
    knowledge = intelligence.self_learning.get_learned_knowledge(category="screen_task")
    print(f"Total patterns learned: {knowledge['total_learned']}")
    for entry in knowledge['entries'][:3]:
        print(f"  • {entry['category']}: {entry['content']}")


# ═════════════════════════════════════════════════════════════════════════════
# EXAMPLE 3: USE ALL SKILLS ON SCREEN
# ═════════════════════════════════════════════════════════════════════════════

async def example_3_use_all_skills():
    """
    JARVIS automatically uses all available skills for screen tasks.
    It picks the right skill for each situation.
    """
    
    print("\n" + "=" * 80)
    print("EXAMPLE 3: JARVIS Uses All Skills on Screen")
    print("=" * 80)
    
    intelligence = MasterScreenIntelligenceSystem()
    
    # Simulate skills being registered
    class MockBrowserSkill:
        def can_handle(self, task):
            return "click" in task.lower() or "browser" in task.lower()
        
        async def execute(self, task, context):
            return {"status": "success", "action": f"Executed browser task: {task}"}
    
    class MockFileSkill:
        def can_handle(self, task):
            return "file" in task.lower()
        
        async def execute(self, task, context):
            return {"status": "success", "action": f"Executed file task: {task}"}
    
    # Register skills
    intelligence.skill_integration.register_skill(
        "browser",
        MockBrowserSkill(),
        ["click", "navigate", "form_fill", "data_extract"]
    )
    
    intelligence.skill_integration.register_skill(
        "file_manager",
        MockFileSkill(),
        ["open", "save", "organize", "search"]
    )
    
    # Simulate screen context (browser window with file buttons)
    screen_context = {
        "app": "Google Chrome",
        "title": "Documents",
        "state": "viewing",
        "elements": 25
    }
    
    # JARVIS automatically selects right skill
    print("\n\nTASK 1: 'Click the download file button'")
    applicable = intelligence.skill_integration.get_applicable_skills(screen_context)
    print(f"Applicable skills: {list(applicable.keys())}")
    
    result = await intelligence.skill_integration.execute_with_skills(
        task_description="Click the download file button",
        screen_context=screen_context,
        available_actions=["click_download", "open_file", "save_file"]
    )
    print(f"Result: {result}")
    
    print("\n\nTASK 2: 'Organize the downloaded files'")
    result = await intelligence.skill_integration.execute_with_skills(
        task_description="Organize the downloaded files",
        screen_context=screen_context,
        available_actions=["rename", "move", "delete", "organize"]
    )
    print(f"Result: {result}")


# ═════════════════════════════════════════════════════════════════════════════
# EXAMPLE 4: MULTI-TASK ON SCREEN
# ═════════════════════════════════════════════════════════════════════════════

async def example_4_multitask():
    """
    JARVIS handles multiple screen tasks simultaneously.
    It manages dependencies and priorities.
    """
    
    print("\n" + "=" * 80)
    print("EXAMPLE 4: JARVIS Handles Multiple Screen Tasks")
    print("=" * 80)
    
    intelligence = MasterScreenIntelligenceSystem()
    
    # Add multiple tasks
    print("\nAdding tasks to queue:")
    
    task1 = intelligence.multi_task_orchestrator.add_task(
        description="Send email to John",
        priority=8
    )
    print(f"  ✓ Task 1 added: Send email to John (Priority: 8)")
    
    task2 = intelligence.multi_task_orchestrator.add_task(
        description="Organize files in Documents",
        priority=5
    )
    print(f"  ✓ Task 2 added: Organize files (Priority: 5)")
    
    task3 = intelligence.multi_task_orchestrator.add_task(
        description="Reply to 3 important emails",
        priority=9,
        dependencies=[task1]  # Depends on task1
    )
    print(f"  ✓ Task 3 added: Reply to emails (Priority: 9, depends on task 1)")
    
    # Simulate execution
    async def mock_executor(task):
        await asyncio.sleep(0.1)  # Simulate work
        return {"status": "completed", "task": task.description}
    
    print("\n\nExecuting tasks in parallel (respecting dependencies):")
    results = await intelligence.multi_task_orchestrator.execute_pending_tasks(
        executor_fn=mock_executor
    )
    
    for task_id, result in results.items():
        print(f"  ✓ {result['task']}")
    
    # Check queue status
    queue_status = intelligence.multi_task_orchestrator.get_queue_status()
    print(f"\n\nQueue Status:")
    print(f"  Pending: {queue_status['pending']}")
    print(f"  Active: {queue_status['active']}")
    print(f"  Completed: {queue_status['completed']}")


# ═════════════════════════════════════════════════════════════════════════════
# EXAMPLE 5: SELF-LEARNING & IMPROVEMENT
# ═════════════════════════════════════════════════════════════════════════════

async def example_5_self_learning():
    """
    JARVIS learns from every screen interaction.
    It improves accuracy and speed over time.
    """
    
    print("\n" + "=" * 80)
    print("EXAMPLE 5: JARVIS Self-Learning")
    print("=" * 80)
    
    intelligence = MasterScreenIntelligenceSystem()
    
    # Simulate learning from interactions
    print("\nJARVIS learning from interactions:\n")
    
    interactions = [
        ("Gmail inbox navigation", 0.95, "First time learning the pattern"),
        ("Gmail inbox navigation", 0.97, "Second time, better understanding"),
        ("Gmail inbox navigation", 0.99, "Third time, mastered it"),
        ("Email reply composition", 0.88, "Learning new task"),
        ("Email reply composition", 0.93, "Second attempt, improving"),
    ]
    
    for interaction, accuracy, note in interactions:
        intelligence.self_learning.learn_from_interaction(
            category="screen_navigation",
            content=interaction,
            accuracy=accuracy,
            outcome="success"
        )
        print(f"  {note}")
        print(f"    ↳ {interaction} (accuracy: {accuracy:.1%})")
    
    # Check improvement
    print("\n\nLearning Progress:")
    improvement = intelligence.self_learning.get_improvement_score()
    print(f"  Overall improvement score: {improvement:.2%}")
    
    print("\n\nLearned Knowledge Base:")
    knowledge = intelligence.self_learning.get_learned_knowledge()
    print(f"  Total patterns learned: {knowledge['total_learned']}")
    
    print("\n  Top patterns (by confidence):")
    for entry in knowledge['entries'][:3]:
        print(f"    • {entry['content']}")
        print(f"      Confidence: {entry['confidence']:.2%}")
        print(f"      Accuracy: {entry['accuracy']:.2%}")
        print(f"      Used: {entry['usage']} times")


# ═════════════════════════════════════════════════════════════════════════════
# EXAMPLE 6: AUTONOMOUS EXECUTION WITH PERMISSION
# ═════════════════════════════════════════════════════════════════════════════

async def example_6_autonomous():
    """
    With permission, JARVIS executes screen tasks autonomously.
    No need to ask for confirmation each time.
    """
    
    print("\n" + "=" * 80)
    print("EXAMPLE 6: JARVIS Autonomous Execution")
    print("=" * 80)
    
    intelligence = MasterScreenIntelligenceSystem()
    
    print("\n1. WITHOUT AUTONOMOUS MODE:")
    print("   JARVIS will ask before each action")
    
    # Make decision without autonomous mode
    decision1 = await intelligence.decision_maker.make_decision(
        situation={"app": "Gmail", "state": "inbox"},
        available_actions=["click_email", "delete", "reply"],
        confidence=0.92
    )
    print(f"\n   Decision: {decision1['status']}")
    print(f"   Action recommended: {decision1.get('recommendation')}")
    
    print("\n\n2. WITH AUTONOMOUS MODE ENABLED:")
    print("   JARVIS executes automatically without asking")
    
    # Enable autonomous mode
    intelligence.decision_maker.enable_autonomous_mode()
    print("\n   ✓ Autonomous mode activated!")
    
    # Make same decision with autonomous mode
    decision2 = await intelligence.decision_maker.make_decision(
        situation={"app": "Gmail", "state": "inbox"},
        available_actions=["click_email", "delete", "reply"],
        confidence=0.92
    )
    print(f"\n   Decision: {decision2['status']}")
    print(f"   Action: {decision2.get('action')}")
    print(f"   ✓ Executing immediately without asking!")
    
    print("\n\n3. DISABLING AUTONOMOUS MODE:")
    intelligence.decision_maker.disable_autonomous_mode()
    print("   ✓ Autonomous mode deactivated")
    print("   JARVIS back to asking for confirmations")


# ═════════════════════════════════════════════════════════════════════════════
# EXAMPLE 7: COMPLETE AUTONOMOUS SESSION
# ═════════════════════════════════════════════════════════════════════════════

async def example_7_full_autonomous_session():
    """
    Complete autonomous session where JARVIS handles everything on screen.
    """
    
    print("\n" + "=" * 80)
    print("EXAMPLE 7: Complete Autonomous Screen Session")
    print("=" * 80)
    
    intelligence = MasterScreenIntelligenceSystem()
    
    print("\n🤖 Starting Full Autonomous Session\n")
    
    # Register some mock skills
    class MockSkill:
        async def execute(self, task, context):
            return {"status": "success", "result": f"Executed: {task}"}
    
    intelligence.skill_integration.register_skill(
        "browser",
        MockSkill(),
        ["click", "navigate", "form_fill"]
    )
    
    # Enable autonomous mode
    intelligence.decision_maker.enable_autonomous_mode()
    print("✓ Autonomous mode enabled")
    
    # Add high-priority tasks
    print("\nAdding autonomous tasks:")
    tasks = [
        "Check important emails",
        "Reply to urgent messages",
        "Update task list",
        "Send pending files"
    ]
    
    for task in tasks:
        task_id = await intelligence.execute_screen_task(
            task_description=task,
            priority=9
        )
        print(f"  ✓ {task}")
    
    # Run autonomous session briefly
    print("\nAutonomous Session Running:")
    print("(In real use, this would continue indefinitely)\n")
    
    # Simulate a few execution cycles
    async def mock_task_executor(task):
        await asyncio.sleep(0.1)
        return {"status": "success", "completed": task.description}
    
    for cycle in range(3):
        print(f"  Cycle {cycle + 1}: Checking for tasks...")
        results = await intelligence.multi_task_orchestrator.execute_pending_tasks(
            executor_fn=mock_task_executor
        )
        
        if results:
            for task_id, result in results.items():
                if result.get("status") == "success":
                    print(f"    ✓ {result.get('completed')}")
        
        await asyncio.sleep(0.5)
    
    # Get final status
    status = intelligence.get_system_status()
    print(f"\n\nSession Summary:")
    print(f"  Screens analyzed: {status['screens_analyzed']}")
    print(f"  Tasks executed: {status['tasks_executed']}")
    print(f"  Learning progress: {status['learning_progress']:.2%}")
    print(f"  Autonomous mode: {status['autonomous_mode']}")
    
    # Stop session
    intelligence.stop_autonomous_session()
    print("\n✓ Autonomous session ended")


# ═════════════════════════════════════════════════════════════════════════════
# MAIN: RUN ALL EXAMPLES
# ═════════════════════════════════════════════════════════════════════════════

async def main():
    """Run all examples"""
    
    print("\n" + "🎯" * 40)
    print("JARVIS SCREEN INTELLIGENCE EXAMPLES")
    print("🎯" * 40)
    
    try:
        await example_1_basic_screen_analysis()
        await example_2_remember_screens()
        await example_3_use_all_skills()
        await example_4_multitask()
        await example_5_self_learning()
        await example_6_autonomous()
        await example_7_full_autonomous_session()
        
        print("\n" + "=" * 80)
        print("✅ ALL EXAMPLES COMPLETED SUCCESSFULLY")
        print("=" * 80)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
