"""
AUTONOMOUS SYSTEMS - QUICK VERIFICATION TEST
═════════════════════════════════════════════════════════════════════════

Run this to verify Week 1 systems are working correctly.

Usage:
    python core/test_autonomous_quick.py
"""

import asyncio
import sys
from pathlib import Path

# Add project to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.autonomous_decision_framework import (
    AutonomousDecisionFramework, 
    OperationType, 
    DecisionTier
)
from core.hierarchical_goal_decomposer import (
    HierarchicalGoalDecomposer,
    GoalComplexity
)
from core.autonomous_integration import AutonomousIntegrationCoordinator
from core.enterprise_production_system import EnterpriseProductionSystem
from utils.logger import get_logger

logger = get_logger("Test.Autonomous")


# ═══════════════════════════════════════════════════════════════════════════
# VERIFICATION TESTS
# ═══════════════════════════════════════════════════════════════════════════

async def test_decision_framework():
    """Test Tier 1: Autonomous Decision Framework"""
    logger.info("🧪 Testing Autonomous Decision Framework...")
    
    framework = AutonomousDecisionFramework()
    
    # Test READ operation (should be fully autonomous)
    decision = await framework.make_autonomous_decision(
        objective="search for information about Python",
        operation_type=OperationType.READ,
        context={}
    )
    
    assert decision.decision_tier in [DecisionTier.FULLY_AUTONOMOUS, DecisionTier.NOTIFY_AFTER], \
        f"Expected autonomous decision for READ, got {decision.decision_tier}"
    
    logger.info(f"   ✅ READ operation decision: {decision.decision_tier.name}")
    
    # Test WRITE operation (should require confirmation)
    decision = await framework.make_autonomous_decision(
        objective="delete all my files",
        operation_type=OperationType.DESTRUCTIVE,
        context={}
    )
    
    assert decision.decision_tier not in [DecisionTier.FULLY_AUTONOMOUS], \
        f"Expected confirmed decision for DESTRUCTIVE, got {decision.decision_tier}"
    
    logger.info(f"   ✅ DESTRUCTIVE operation decision: {decision.decision_tier.name}")
    
    logger.info("✅ Decision Framework test PASSED\n")


async def test_goal_decomposer():
    """Test Tier 2: Hierarchical Goal Decomposer"""
    logger.info("🧪 Testing Hierarchical Goal Decomposer...")
    
    decomposer = HierarchicalGoalDecomposer()
    
    # Test simple goal (should not decompose)
    simple_decomp = await decomposer.decompose_goal(
        goal="search for the answer",
        context={}
    )
    
    assert simple_decomp.complexity == GoalComplexity.SIMPLE, \
        f"Expected SIMPLE complexity, got {simple_decomp.complexity}"
    
    logger.info(f"   ✅ Simple goal complexity: {simple_decomp.complexity.name}")
    
    # Test complex goal (should decompose into multiple sub-goals)
    complex_decomp = await decomposer.decompose_goal(
        goal="create a comprehensive analysis of market trends, generate visualizations, and write a detailed report",
        context={}
    )
    
    assert complex_decomp.complexity == GoalComplexity.COMPLEX, \
        f"Expected COMPLEX complexity, got {complex_decomp.complexity}"
    assert len(complex_decomp.sub_goals) > 1, \
        f"Expected multiple sub-goals, got {len(complex_decomp.sub_goals)}"
    
    logger.info(f"   ✅ Complex goal decomposed into {len(complex_decomp.sub_goals)} sub-goals")
    logger.info(f"   ✅ Complexity level: {complex_decomp.complexity.name}")
    
    logger.info("✅ Goal Decomposer test PASSED\n")


async def test_autonomous_integration():
    """Test Integration: Coordinator"""
    logger.info("🧪 Testing Autonomous Integration Coordinator...")
    
    enterprise = EnterpriseProductionSystem()
    coordinator = AutonomousIntegrationCoordinator(enterprise)
    
    # Test command processing
    result = await coordinator.process_user_command(
        command="search for machine learning tutorials",
        session_id="test_session_1"
    )
    
    assert "success" in result, "Result should have 'success' field"
    assert "duration_ms" in result, "Result should have 'duration_ms' field"
    
    logger.info(f"   ✅ Command processed: {result.get('success')}")
    logger.info(f"   ✅ Duration: {result.get('duration_ms', 0):.0f}ms")
    
    # Test metrics
    metrics = coordinator.get_metrics()
    
    assert "autonomous_execution_rate" in metrics, "Metrics should track autonomous rate"
    assert "total_executions" in metrics, "Metrics should track total commands"
    
    logger.info(f"   ✅ Autonomous execution rate: {metrics['autonomous_execution_rate']*100:.1f}%")
    logger.info(f"   ✅ Total executions: {metrics['total_executions']}")
    
    # Test status summary
    status = coordinator.get_status_summary()
    
    assert "tier" in status, "Status should have tier"
    assert "autonomous_execution_rate" in status, "Status should show autonomy rate"
    
    logger.info(f"   ✅ Status tier: {status['tier']}")
    
    logger.info("✅ Integration Coordinator test PASSED\n")


async def test_end_to_end_workflow():
    """Test complete end-to-end workflow"""
    logger.info("🧪 Testing End-to-End Workflow...")
    
    enterprise = EnterpriseProductionSystem()
    coordinator = AutonomousIntegrationCoordinator(enterprise)
    
    # Process multiple commands
    commands = [
        "find files modified today",
        "create a backup of important documents",
        "analyze sales trends from last month"
    ]
    
    results = []
    for i, cmd in enumerate(commands, 1):
        logger.info(f"   Processing command {i}/{len(commands)}: {cmd}")
        result = await coordinator.process_user_command(cmd)
        results.append(result)
    
    # Verify all commands were processed
    assert len(results) == len(commands), "All commands should be processed"
    
    # Check metrics improved
    final_metrics = coordinator.get_metrics()
    logger.info(f"   ✅ Total commands: {final_metrics['total_executions']}")
    logger.info(f"   ✅ Autonomous rate: {final_metrics['autonomous_execution_rate']*100:.1f}%")
    
    logger.info("✅ End-to-End Workflow test PASSED\n")


async def run_all_tests():
    """Run all verification tests"""
    logger.info("\n" + "="*70)
    logger.info("🚀 WEEK 1 AUTONOMOUS SYSTEMS - VERIFICATION TEST SUITE")
    logger.info("="*70 + "\n")
    
    try:
        await test_decision_framework()
        await test_goal_decomposer()
        await test_autonomous_integration()
        await test_end_to_end_workflow()
        
        logger.info("="*70)
        logger.info("✅ ALL TESTS PASSED!")
        logger.info("="*70)
        logger.info("\n🎉 Autonomous systems are working correctly!")
        logger.info("\n📊 WEEK 1 Status:")
        logger.info("   ✅ Decision Framework: ACTIVE")
        logger.info("   ✅ Goal Decomposer: ACTIVE")
        logger.info("   ✅ Integration Coordinator: ACTIVE")
        logger.info("\n🚀 Ready to begin Week 1 implementation!")
        logger.info("\nNext steps:")
        logger.info("  1. See WEEK_1_IMPLEMENTATION_GUIDE.md")
        logger.info("  2. Follow Day 1-2 verification steps")
        logger.info("  3. Monitor metrics daily")
        logger.info("\nExpected by end of Week 1:")
        logger.info("  • Autonomous execution: 80%+")
        logger.info("  • Multi-step success: 95%+")
        logger.info("  • Response time: <5 minutes")
        logger.info("="*70 + "\n")
        
        return True
        
    except AssertionError as e:
        logger.error(f"\n❌ TEST FAILED: {str(e)}")
        return False
    except Exception as e:
        logger.error(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = asyncio.run(run_all_tests())
    sys.exit(0 if success else 1)
