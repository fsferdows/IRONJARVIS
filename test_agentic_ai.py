"""
JARVIS Agentic AI - Integration Tests & Verification

Tests to verify the agentic AI system is working correctly:
- Agent registration
- Task execution
- Learning feedback
- Autonomous operation
"""

import unittest
import asyncio
from typing import Dict, Any
from datetime import datetime

from core.agentic_core_unified import AgenticCore, Goal, ExecutionPriority
from core.agent_pool_manager import AgentPoolManager, AgentCapability, LoadBalanceStrategy
from core.async_executor import AsyncExecutor, AsyncTask, ExecutionMode, TaskState
from core.learning_engine import LearningEngine, ExecutionOutcome, OutcomeType
from core.unified_agentic_ai import UnifiedAgenticAI


class DummyAgent:
    """Dummy agent for testing"""
    
    def __init__(self, name: str):
        self.name = name
        self.task_count = 0
    
    def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        self.task_count += 1
        return {'success': True, 'result': f"Task executed by {self.name}"}
    
    def handle(self, params: Dict[str, Any]) -> Dict[str, Any]:
        return self.execute(params)
    
    def get_status(self) -> str:
        return f"Agent {self.name} - Tasks: {self.task_count}"


class TestAgenticCore(unittest.TestCase):
    """Test agentic core functionality"""
    
    def setUp(self):
        self.core = AgenticCore()
    
    def test_goal_generation(self):
        """Test autonomous goal generation"""
        context = {
            'mood': 'stressed',
            'has_pending_emails': True,
            'calendar_upcoming_event': True
        }
        
        goals = self.core.goal_engine.generate_goals_from_context(context)
        
        self.assertGreater(len(goals), 0, "Should generate at least one goal")
        self.assertTrue(all(isinstance(g, Goal) for g in goals), "All should be Goal instances")
    
    def test_goal_prioritization(self):
        """Test goal prioritization"""
        goals = [
            Goal(name="Low Priority", priority=ExecutionPriority.LOW),
            Goal(name="Critical", priority=ExecutionPriority.CRITICAL),
            Goal(name="Normal", priority=ExecutionPriority.NORMAL)
        ]
        
        sorted_goals = self.core.goal_engine.prioritize_goals(goals)
        
        # Critical should be first
        self.assertEqual(sorted_goals[0].priority, ExecutionPriority.CRITICAL)
        # Low should be last
        self.assertEqual(sorted_goals[-1].priority, ExecutionPriority.LOW)
    
    def test_plan_creation(self):
        """Test execution plan creation"""
        goal = Goal(name="Test Goal", description="Test goal for planning")
        agent_registry = {'DummyAgent': DummyAgent('test')}
        
        plan = self.core.planning_engine.create_plan(goal, agent_registry)
        
        self.assertIsNotNone(plan)
        self.assertEqual(plan.goal, goal)


class TestAgentPoolManager(unittest.TestCase):
    """Test agent pool management"""
    
    def setUp(self):
        self.pool = AgentPoolManager(load_balance_strategy=LoadBalanceStrategy.LEAST_BUSY)
        self.agent = DummyAgent("TestAgent")
    
    def test_agent_registration(self):
        """Test agent registration"""
        capabilities = {
            'test_operation': AgentCapability(
                name='test_operation',
                description='Test operation'
            )
        }
        
        agent_id = self.pool.register_agent(
            agent_instance=self.agent,
            agent_name="TestAgent",
            agent_type="test",
            capabilities=capabilities
        )
        
        self.assertIsNotNone(agent_id)
        self.assertIn(agent_id, self.pool.agents)
    
    def test_agent_selection(self):
        """Test agent selection"""
        capabilities = {
            'capability1': AgentCapability(name='capability1', description='Test')
        }
        
        agent_id = self.pool.register_agent(
            agent_instance=self.agent,
            agent_name="TestAgent",
            agent_type="test",
            capabilities=capabilities
        )
        
        selected = self.pool.select_agent(capability_name='capability1')
        self.assertEqual(selected, agent_id)


class TestAsyncExecutor(unittest.TestCase):
    """Test async task execution"""
    
    def setUp(self):
        self.executor = AsyncExecutor(max_concurrent=5)
    
    def test_task_submission(self):
        """Test task submission"""
        async def dummy_coro():
            await asyncio.sleep(0.1)
            return "success"
        
        async def run_test():
            task_id = await self.executor.submit_coroutine(
                name="TestTask",
                coro=dummy_coro(),
                priority=1
            )
            
            self.assertIsNotNone(task_id)
            return True
        
        result = asyncio.run(run_test())
        self.assertTrue(result)


class TestLearningEngine(unittest.TestCase):
    """Test learning and feedback"""
    
    def setUp(self):
        self.engine = LearningEngine()
    
    def test_outcome_recording(self):
        """Test recording execution outcomes"""
        outcome = ExecutionOutcome(
            execution_id="test_exec_1",
            agent_type="TestAgent",
            task_name="TestTask",
            outcome_type=OutcomeType.SUCCESS,
            duration=1.5,
            success_score=0.95
        )
        
        self.engine.record_execution(outcome)
        
        self.assertEqual(len(self.engine.execution_history), 1)
        self.assertIn("TestAgent", self.engine.agent_profiles)
    
    def test_strategy_learning(self):
        """Test learning best strategies"""
        # Record multiple outcomes for same task
        for i in range(5):
            outcome = ExecutionOutcome(
                execution_id=f"exec_{i}",
                agent_type="AgentA",
                task_name="CommonTask",
                outcome_type=OutcomeType.SUCCESS,
                duration=1.0,
                success_score=0.9
            )
            self.engine.record_execution(outcome)
        
        strategies = self.engine.get_best_strategies("CommonTask")
        
        self.assertGreater(len(strategies), 0, "Should find best strategies")


class TestUnifiedAgenticAI(unittest.TestCase):
    """Test unified agentic AI system"""
    
    def setUp(self):
        self.unified_ai = UnifiedAgenticAI()
        self.agent = DummyAgent("UnityTestAgent")
    
    def test_agent_registration_unified(self):
        """Test agent registration in unified system"""
        agent_registry = {
            'TestAgent': {
                'instance': self.agent,
                'type': 'test',
                'capabilities': {
                    'execute': AgentCapability(name='execute', description='Execute')
                },
                'metadata': {'test': True}
            }
        }
        
        # Should not raise exception
        self.unified_ai.register_all_agents(agent_registry)
        
        # Verify registration
        pool_status = self.unified_ai.agent_pool.get_pool_status()
        self.assertGreater(pool_status['total_agents'], 0)


class IntegrationTest(unittest.TestCase):
    """Integration test for complete agentic AI system"""
    
    def test_complete_autonomous_flow(self):
        """Test complete autonomous flow"""
        async def run_autonomous_test():
            # Create unified AI
            unified_ai = UnifiedAgenticAI()
            
            # Register agents
            agent_registry = {
                'Agent1': {
                    'instance': DummyAgent("Agent1"),
                    'type': 'test',
                    'capabilities': {
                        'execute': AgentCapability(name='execute', description='Execute')
                    }
                },
                'Agent2': {
                    'instance': DummyAgent("Agent2"),
                    'type': 'test',
                    'capabilities': {
                        'execute': AgentCapability(name='execute', description='Execute')
                    }
                }
            }
            
            unified_ai.register_all_agents(agent_registry)
            
            # Start executor
            unified_ai.async_executor.start()
            
            # Process a command
            result = await unified_ai.process_user_input(
                user_input="Test autonomous execution",
                user_context={'test': True}
            )
            
            # Verify result
            self.assertTrue(result.get('success'))
            self.assertIsNotNone(result.get('execution_id'))
            
            # Check learning
            insights = unified_ai.get_learning_insights()
            self.assertIsNotNone(insights)
            
            # Stop executor
            unified_ai.async_executor.stop()
            
            return True
        
        result = asyncio.run(run_autonomous_test())
        self.assertTrue(result)


def run_all_tests():
    """Run all tests"""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    suite.addTests(loader.loadTestsFromTestCase(TestAgenticCore))
    suite.addTests(loader.loadTestsFromTestCase(TestAgentPoolManager))
    suite.addTests(loader.loadTestsFromTestCase(TestAsyncExecutor))
    suite.addTests(loader.loadTestsFromTestCase(TestLearningEngine))
    suite.addTests(loader.loadTestsFromTestCase(TestUnifiedAgenticAI))
    suite.addTests(loader.loadTestsFromTestCase(IntegrationTest))
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_all_tests()
    exit(0 if success else 1)
