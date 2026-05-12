import pytest
from unittest.mock import MagicMock, patch

from core.service_registry import ServiceRegistry
from core.commander import Commander
from core.planner import UnifiedPlanner
from core.executor import AutonomicExecutor
from core.reviewer import PipelineReviewer

@pytest.fixture(autouse=True)
def setup_registry():
    ServiceRegistry.get().reset()
    yield
    ServiceRegistry.get().reset()

def test_full_execution_pipeline():
    registry = ServiceRegistry.get()
    
    # Mock brain
    mock_brain = MagicMock()
    mock_brain.ask_llm.return_value = '''
    {
        "thought": "Mock planning thought",
        "steps": [
            {
                "id": "step_1",
                "capability": "mock_tool",
                "description": "Mock action",
                "params": {"test": "value"}
            }
        ]
    }
    '''
    registry.register("brain", mock_brain)
    
    # Mock tool registry
    mock_tool_registry = MagicMock()
    mock_tool_registry.list_capabilities.return_value = ["mock_tool"]
    mock_tool = MagicMock()
    mock_tool.execute.return_value = {"success": True, "output": "Tool executed successfully"}
    mock_tool_registry.find_by_capability.return_value = mock_tool
    registry.register("tools", mock_tool_registry)
    
    # Mock Memory
    mock_memory = MagicMock()
    registry.register("memory", mock_memory)
    
    # Instantiate Pipeline
    commander = Commander()
    planner = UnifiedPlanner()
    executor = AutonomicExecutor()
    reviewer = PipelineReviewer()
    
    registry.register("commander", commander)
    registry.register("planner", planner)
    registry.register("executor", executor)
    registry.register("reviewer", reviewer)
    
    # Simulate a user command that intent_router classifies as a task building project
    with patch("core.commander.classify_intent", return_value="PROJECT_TASK"):
        result = commander.process("build a mock project")
        
    assert result["success"] is True
    assert result["pipeline"] == "task"
    assert result["intent"] == "PROJECT_TASK"
    assert "thought" in result
    
    # Executor should have generated history
    assert len(result["history"]) == 1
    
    # Reviewer evaluation
    final_output = reviewer.evaluate(result)
    assert "final_message" in final_output
    assert "Tool executed successfully" in final_output["final_message"]
    
def test_commander_chat_routing():
    registry = ServiceRegistry.get()
    mock_brain = MagicMock()
    mock_brain.ask_llm.return_value = "Hello! I am fine."
    registry.register("brain", mock_brain)
    
    mock_memory = MagicMock()
    mock_memory.get_context.return_value = []
    registry.register("memory", mock_memory)
    
    commander = Commander()
    
    with patch("core.commander.classify_intent", return_value="CHAT_TASK"):
        result = commander.process("hello jarvis")
        
    assert result["success"] is True
    assert result["pipeline"] == "chat"
    assert result["message"] == "Hello! I am fine."
