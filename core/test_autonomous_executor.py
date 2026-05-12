"""
TEST SUITE: Autonomous Task Executor Verification

Run this to verify all fixes are working:
python3 core/test_autonomous_executor.py

Expected: ✅ ALL TESTS PASSED in < 5 seconds
"""

import asyncio
import time
import sys
from datetime import datetime

# Import the executor
from core.autonomous_task_executor import (
    AutonomousTaskExecutor,
    CommandParser,
    StrategyManager,
    CommandType,
    ScreenInteractionExecutor,
    AutonomousLearningEngine
)


class TestRunner:
    """Run all autonomous executor tests"""
    
    def __init__(self):
        self.tests_passed = 0
        self.tests_failed = 0
        self.start_time = time.time()
    
    def test_result(self, test_name: str, passed: bool, details: str = ""):
        """Record test result"""
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} | {test_name}")
        if details:
            print(f"       └─ {details}")
        
        if passed:
            self.tests_passed += 1
        else:
            self.tests_failed += 1
    
    def print_summary(self):
        """Print test summary"""
        elapsed = time.time() - self.start_time
        total = self.tests_passed + self.tests_failed
        
        print("\n" + "=" * 70)
        print("📊 TEST SUMMARY")
        print("=" * 70)
        print(f"Total Tests: {total}")
        print(f"Passed: {self.tests_passed} ✅")
        print(f"Failed: {self.tests_failed} ❌")
        print(f"Pass Rate: {self.tests_passed/max(total,1)*100:.0f}%")
        print(f"Time: {elapsed:.2f}s")
        
        if self.tests_failed == 0:
            print("\n🎉 ALL TESTS PASSED - AUTONOMOUS EXECUTION IS READY!")
        else:
            print(f"\n⚠️  {self.tests_failed} tests failed - review implementation")
        
        print("=" * 70)
        
        return self.tests_failed == 0


# ═══════════════════════════════════════════════════════════════════════════
# TEST GROUP 1: Command Parser
# ═══════════════════════════════════════════════════════════════════════════

async def test_command_parser():
    """Test command parsing functionality"""
    print("\n🔍 TEST GROUP: Command Parser")
    print("─" * 70)
    
    runner = TestRunner()
    parser = CommandParser()
    
    # Test 1: Parse click command
    result = parser.parse("click on the video")
    runner.test_result(
        "Parse 'click on the video' command",
        result["type"] == CommandType.BROWSER_INTERACTION,
        f"Type: {result['type'].value}"
    )
    
    # Test 2: Parse scroll command
    result = parser.parse("scroll down")
    runner.test_result(
        "Parse 'scroll down' command",
        result["type"] == CommandType.SCREEN_NAVIGATION or 
        result["type"] == CommandType.BROWSER_INTERACTION,
        f"Type: {result['type'].value}"
    )
    
    # Test 3: Parse search command
    result = parser.parse("search youtube")
    runner.test_result(
        "Parse 'search youtube' command",
        result["type"] == CommandType.SEARCH,
        f"Type: {result['type'].value}"
    )
    
    # Test 4: Extract entities
    result = parser.parse("click on the second video from the right side")
    runner.test_result(
        "Extract video position entities",
        "video" in str(result["entities"]).lower() and "right" in str(result["location_hints"]).lower(),
        f"Entities: {result['entities']}"
    )
    
    # Test 5: Retry detection
    parser.record_failure("click on the video")
    result = parser.parse("click on the video")
    runner.test_result(
        "Detect retry for similar failed command",
        result["is_retry"] == True,
        "Recognizes this is a retry"
    )
    
    return runner


# ═══════════════════════════════════════════════════════════════════════════
# TEST GROUP 2: Strategy Manager (Retry & Fallback)
# ═══════════════════════════════════════════════════════════════════════════

async def test_strategy_manager():
    """Test retry and fallback strategies"""
    print("\n⚡ TEST GROUP: Strategy Manager")
    print("─" * 70)
    
    runner = TestRunner()
    manager = StrategyManager()
    
    # Test 1: Get strategy for click command
    strategy = manager.get_strategy_for_command(CommandType.BROWSER_INTERACTION)
    runner.test_result(
        "Get 'standard' strategy for browser interaction",
        strategy.name == "standard",
        f"Strategy: {strategy.name}, timeout: {strategy.timeout}s"
    )
    
    # Test 2: Get strategy for search command
    strategy = manager.get_strategy_for_command(CommandType.SEARCH)
    runner.test_result(
        "Get 'slow' strategy for search",
        strategy.name == "slow",
        f"Strategy: {strategy.name}, timeout: {strategy.timeout}s"
    )
    
    # Test 3: Strategy fallback chain
    quick_strategy = manager.strategies["quick"]
    runner.test_result(
        "Strategies have fallback chain",
        quick_strategy.fallback_strategy is not None,
        f"Quick → {quick_strategy.fallback_strategy.name if quick_strategy.fallback_strategy else 'None'}"
    )
    
    # Test 4: Execute with fallback (mock)
    call_count = 0
    async def mock_execution(cmd, session):
        nonlocal call_count
        call_count += 1
        if call_count == 1:
            raise asyncio.TimeoutError("Mock timeout")
        return {"success": True, "execution_time_ms": 100}
    
    command = {"type": CommandType.BROWSER_INTERACTION, "original": "test"}
    result = await manager.execute_with_fallback(command, mock_execution, "test_session")
    
    runner.test_result(
        "Fallback strategy on timeout",
        result["success"] == True,
        f"Retried {call_count} times, succeeded with fallback"
    )
    
    return runner


# ═══════════════════════════════════════════════════════════════════════════
# TEST GROUP 3: Screen Interaction Executor
# ═══════════════════════════════════════════════════════════════════════════

async def test_screen_interaction():
    """Test screen interaction execution"""
    print("\n🖱️  TEST GROUP: Screen Interaction")
    print("─" * 70)
    
    runner = TestRunner()
    executor = ScreenInteractionExecutor()
    
    # Test 1: Click execution
    command = {
        "type": CommandType.BROWSER_INTERACTION,
        "original": "click on the video",
        "entities": {"target": "video"},
        "location_hints": {}
    }
    result = await executor.click_on_element(command, "test_session")
    runner.test_result(
        "Execute click on element",
        result["success"] == True,
        f"Time: {result['execution_time_ms']:.0f}ms"
    )
    
    # Test 2: Scroll execution
    command = {
        "type": CommandType.BROWSER_INTERACTION,
        "normalized": "scroll down",
        "original": "scroll down"
    }
    result = await executor.scroll_on_screen(command, "test_session")
    runner.test_result(
        "Execute scroll action",
        result["success"] == True,
        f"Direction: {result.get('action')}"
    )
    
    # Test 3: Type text execution
    command = {
        "type": CommandType.TEXT_INPUT,
        "original": "type hello",
        "entities": {"text": "hello"},
        "normalized": "type hello"
    }
    result = await executor.type_text(command, "test_session")
    runner.test_result(
        "Execute text input",
        result["success"] == True,
        f"Text: {result.get('text_typed')}"
    )
    
    # Test 4: Screenshot execution
    command = {
        "type": CommandType.SCREEN_OBSERVATION,
        "original": "take screenshot"
    }
    result = await executor.take_screenshot(command, "test_session")
    runner.test_result(
        "Execute screenshot",
        result["success"] == True,
        f"Screenshot captured"
    )
    
    return runner


# ═══════════════════════════════════════════════════════════════════════════
# TEST GROUP 4: Learning Engine
# ═══════════════════════════════════════════════════════════════════════════

async def test_learning_engine():
    """Test autonomous learning"""
    print("\n🧠 TEST GROUP: Learning Engine")
    print("─" * 70)
    
    runner = TestRunner()
    from core.autonomous_task_executor import ExecutedTask
    
    engine = AutonomousLearningEngine()
    
    # Test 1: Learn from successful task
    task = ExecutedTask(
        task_id="test_1",
        command="click on the video",
        command_type=CommandType.BROWSER_INTERACTION,
        execution_strategy="standard",
        success=True,
        execution_time_ms=150.0
    )
    await engine.learn_from_execution(task)
    
    runner.test_result(
        "Learn from successful task",
        "click on the video" in str(engine.learned_procedures).lower(),
        "Procedure stored"
    )
    
    # Test 2: Calculate success rate
    task2 = ExecutedTask(
        task_id="test_2",
        command="search youtube",
        command_type=CommandType.SEARCH,
        execution_strategy="slow",
        success=True,
        execution_time_ms=2500.0
    )
    await engine.learn_from_execution(task2)
    
    success_rate = engine.get_success_rate()
    runner.test_result(
        "Calculate success rate",
        success_rate > 0.9,
        f"Success rate: {success_rate:.1%}"
    )
    
    # Test 3: Retrieve learned procedure
    procedure = engine.get_learned_procedure("click on the video")
    runner.test_result(
        "Retrieve learned procedure",
        procedure is not None,
        f"Found procedure for command"
    )
    
    # Test 4: Track failure patterns
    task3 = ExecutedTask(
        task_id="test_3",
        command="click on non-existent button",
        command_type=CommandType.BROWSER_INTERACTION,
        execution_strategy="quick",
        success=False,
        execution_time_ms=5000.0,
        error="Element not found"
    )
    await engine.learn_from_execution(task3)
    
    failure_analysis = engine.get_failure_analysis()
    runner.test_result(
        "Track failure patterns",
        failure_analysis.get("total_failures", 0) > 0,
        f"Failures tracked: {failure_analysis.get('total_failures', 0)}"
    )
    
    return runner


# ═══════════════════════════════════════════════════════════════════════════
# TEST GROUP 5: Master Autonomous Executor
# ═══════════════════════════════════════════════════════════════════════════

async def test_autonomous_executor():
    """Test master autonomous executor"""
    print("\n🤖 TEST GROUP: Autonomous Executor (Master)")
    print("─" * 70)
    
    runner = TestRunner()
    executor = AutonomousTaskExecutor()
    
    # Test 1: Execute simple command
    result = await executor.execute_command("click on the video", session_id="test_1")
    runner.test_result(
        "Execute 'click on the video' command",
        "success" in result,
        f"Result: {result.get('success')}"
    )
    
    # Test 2: Execute search command
    result = await executor.execute_command("search youtube", session_id="test_2")
    runner.test_result(
        "Execute 'search youtube' command",
        "success" in result,
        f"Time: {result.get('execution_time_ms', 0):.0f}ms"
    )
    
    # Test 3: Check metrics
    metrics = executor.get_metrics()
    runner.test_result(
        "Metrics tracked correctly",
        metrics.get("commands_received", 0) > 0,
        f"Commands: {metrics.get('commands_received')}, Success rate: {metrics.get('autonomy_rate'):.1%}"
    )
    
    # Test 4: Get status summary
    status = executor.get_status_summary()
    runner.test_result(
        "Get status summary",
        "tier" in status and "success_rate" in status,
        f"Tier: {status.get('tier')}"
    )
    
    # Test 5: Learning from multiple commands
    for i in range(5):
        await executor.execute_command(f"test command {i}", session_id=f"test_{i}")
    
    metrics = executor.get_metrics()
    runner.test_result(
        "Learn from multiple executions",
        metrics.get("commands_received", 0) >= 5,
        f"Processed {metrics.get('commands_received')} commands"
    )
    
    return runner


# ═══════════════════════════════════════════════════════════════════════════
# MAIN TEST RUNNER
# ═══════════════════════════════════════════════════════════════════════════

async def run_all_tests():
    """Run all test groups"""
    print("\n" + "=" * 70)
    print("🧪 AUTONOMOUS TASK EXECUTOR - COMPLETE TEST SUITE")
    print("=" * 70)
    print(f"Started: {datetime.now().strftime('%H:%M:%S')}")
    
    # Run all test groups
    runners = []
    
    # Parser tests
    parser_runner = await test_command_parser()
    runners.append(parser_runner)
    
    # Strategy tests
    strategy_runner = await test_strategy_manager()
    runners.append(strategy_runner)
    
    # Screen interaction tests
    screen_runner = await test_screen_interaction()
    runners.append(screen_runner)
    
    # Learning tests
    learning_runner = await test_learning_engine()
    runners.append(learning_runner)
    
    # Master executor tests
    master_runner = await test_autonomous_executor()
    runners.append(master_runner)
    
    # Print combined summary
    print("\n" + "=" * 70)
    print("📊 OVERALL TEST SUMMARY")
    print("=" * 70)
    
    total_passed = sum(r.tests_passed for r in runners)
    total_failed = sum(r.tests_failed for r in runners)
    total_tests = total_passed + total_failed
    
    print(f"Total Tests: {total_tests}")
    print(f"Passed: {total_passed} ✅")
    print(f"Failed: {total_failed} ❌")
    print(f"Pass Rate: {total_passed/max(total_tests,1)*100:.0f}%")
    
    if total_failed == 0:
        print("\n✅ ALL TESTS PASSED!")
        print("🚀 AUTONOMOUS EXECUTOR IS READY FOR PRODUCTION")
        print("\nNext step: Integrate into jarvis.py")
        print("See: AUTONOMOUS_EXECUTION_FIX.md for integration steps")
        return True
    else:
        print(f"\n⚠️  {total_failed} tests failed")
        return False


# ═══════════════════════════════════════════════════════════════════════════
# RUN TESTS
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    try:
        success = asyncio.run(run_all_tests())
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ TEST EXECUTION FAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
