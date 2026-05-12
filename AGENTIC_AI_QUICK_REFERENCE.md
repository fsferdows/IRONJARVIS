# 🚀 JARVIS Agentic AI - Quick Reference Card

## Getting Started (Copy-Paste Ready)

### Option 1: Simple Integration (Add to jarvis.py)

```python
from core.agentic_brain_enhancer import create_agentic_brain

# After creating brain...
agentic_brain = create_agentic_brain(brain)

# Now use:
# - agentic_brain.handle_command_agentic(cmd)
# - agentic_brain.start_autonomous_operation()
# - agentic_brain.get_status()
```

### Option 2: Full Agentic (New main file)

```python
import asyncio
from core.unified_agentic_ai import get_unified_agentic_ai
from core.agent_pool_manager import AgentCapability

async def main():
    agentic_ai = get_unified_agentic_ai()

    # Register agents
    agent_registry = {
        'YourAgent': {
            'instance': your_agent_instance,
            'type': 'agent_type',
            'capabilities': {
                'capability': AgentCapability(...)
            }
        }
    }

    agentic_ai.register_all_agents(agent_registry)
    agentic_ai.async_executor.start()

    # Process command
    result = await agentic_ai.process_user_input("do something", {})
    print(result)

asyncio.run(main())
```

---

## Core Objects

### Get Instances

```python
from core.unified_agentic_ai import get_unified_agentic_ai
from core.agent_pool_manager import get_agent_pool
from core.async_executor import get_async_executor
from core.learning_engine import get_learning_engine

agentic_ai = get_unified_agentic_ai()  # Everything in one
pool = get_agent_pool()                 # Just agent management
executor = get_async_executor()         # Just task execution
learner = get_learning_engine()         # Just learning
```

---

## Common Tasks

### Register an Agent

```python
from core.agent_pool_manager import AgentCapability

agent_id = agentic_ai.agent_pool.register_agent(
    agent_instance=my_agent,
    agent_name="MyAgent",
    agent_type="my_type",
    capabilities={
        'do_something': AgentCapability(
            name='do_something',
            description='Does something',
            timeout=30.0
        )
    }
)
```

### Submit a Task

```python
import asyncio

async def run_task():
    task_id = await agentic_ai.async_executor.submit_coroutine(
        name="MyTask",
        coro=my_coroutine(),
        priority=3,
        timeout=30
    )
    result = await agentic_ai.async_executor.wait_task(task_id)
    return result
```

### Record an Outcome

```python
from core.learning_engine import ExecutionOutcome, OutcomeType

outcome = ExecutionOutcome(
    execution_id="exec_123",
    agent_type="MyAgent",
    task_name="my_task",
    outcome_type=OutcomeType.SUCCESS,  # or FAILURE, PARTIAL_SUCCESS
    duration=1.5,
    success_score=0.95
)
agentic_ai.learning_engine.record_execution(outcome)
```

### Get Status

```python
# Full status
status = agentic_ai.get_unified_status()

# Pool only
pool_status = agentic_ai.agent_pool.get_pool_status()

# Learning only
learning = agentic_ai.learning_engine.get_learning_summary()

# All insights
insights = agentic_ai.get_learning_insights()
```

---

## Status Objects

### Pool Status

```python
{
    'total_agents': 50,
    'healthy_agents': 48,
    'degraded_agents': 2,
    'unavailable_agents': 0,
    'agents': [
        {
            'agent_id': '...',
            'agent_name': 'SecurityAgent',
            'health': 'healthy',
            'reliability_score': 0.95,
            'request_count': 100,
            'success_count': 95,
            'avg_response_time': 1.23
        }
    ]
}
```

### Learning Summary

```python
{
    'total_executions': 1000,
    'successful_executions': 950,
    'success_rate': 0.95,
    'agent_profiles': {...},
    'bottlenecks': [
        {
            'task': 'scan_system',
            'avg_duration': 5.0,
            'max_duration': 45.0,
            'severity': 'high'
        }
    ],
    'recommendations': [
        'Address recurring error: Timeout (occurred 5 times)',
        'Optimize scan_system task...'
    ]
}
```

---

## Configuration

### In config/settings.py

```python
AGENTIC_AI_ENABLED = True
AGENT_POOL_SIZE = 50
MAX_CONCURRENT_TASKS = 20
LOAD_BALANCE_STRATEGY = 'capability_match'
TASK_TIMEOUT = 60
LEARNING_HISTORY_SIZE = 10000
HEALTH_CHECK_INTERVAL = 30
```

---

## Load Balancing Strategies

```python
from core.agent_pool_manager import LoadBalanceStrategy

# Round-robin selection
LoadBalanceStrategy.ROUND_ROBIN

# Select least busy agent
LoadBalanceStrategy.LEAST_BUSY

# Best capability match with highest reliability
LoadBalanceStrategy.CAPABILITY_MATCH  # RECOMMENDED

# By reliability score
LoadBalanceStrategy.PRIORITY

# Random selection
LoadBalanceStrategy.RANDOM
```

---

## Execution Modes

```python
from core.async_executor import ExecutionMode

ExecutionMode.SEQUENTIAL        # One task at a time
ExecutionMode.PARALLEL          # All at once
ExecutionMode.PRIORITY_QUEUE    # By priority
ExecutionMode.PIPELINE          # Task dependencies
```

---

## Outcome Types

```python
from core.learning_engine import OutcomeType

OutcomeType.SUCCESS             # Completed successfully
OutcomeType.PARTIAL_SUCCESS     # Partially completed
OutcomeType.FAILURE             # Failed
OutcomeType.TIMEOUT             # Timed out
OutcomeType.ERROR               # Error occurred
```

---

## Debugging Checklist

```python
# 1. Check pool health
pool_status = agentic_ai.agent_pool.get_pool_status()
assert pool_status['total_agents'] > 0, "No agents registered"
assert pool_status['healthy_agents'] > 0, "No healthy agents"

# 2. Check learning
learning = agentic_ai.learning_engine.get_learning_summary()
assert learning['total_executions'] > 0, "No executions recorded"
assert learning['success_rate'] > 0.8, "Low success rate"

# 3. Check async executor
async_status = agentic_ai.async_executor.get_status()
assert async_status['is_running'], "Executor not running"
assert async_status['queued_tasks'] < 100, "Too many queued tasks"

# 4. Check if agent is registered
agent_id = agentic_ai.agent_pool.select_agent(
    capability_name='my_capability'
)
assert agent_id is not None, "Agent not found for capability"
```

---

## Common Errors & Fixes

| Error                     | Fix                                            |
| ------------------------- | ---------------------------------------------- |
| "No suitable agent found" | Register agent with matching capability        |
| "Task timeout"            | Increase timeout or check agent health         |
| "Executor not running"    | Call `async_executor.start()`                  |
| "Learning not recording"  | Create ExecutionOutcome with proper fields     |
| "Agent health is error"   | Check agent.get_status() method                |
| "Queue full"              | Reduce concurrent tasks or check blocking code |

---

## Performance Tips

1. **Use async_executor** - Don't block with sync calls
2. **Set appropriate timeouts** - Match capability to real duration
3. **Monitor pool health** - Check `get_pool_status()` regularly
4. **Review learning insights** - Use recommendations to optimize
5. **Use correct load strategy** - `capability_match` usually best
6. **Adjust concurrency** - More for I/O, less for CPU tasks

---

## Testing

```bash
# Run all tests
python test_agentic_ai.py

# Run specific test class
python -m unittest test_agentic_ai.TestAgenticCore

# Run with verbose output
python -m unittest test_agentic_ai -v

# Run with coverage
coverage run -m unittest test_agentic_ai
coverage report
```

---

## One-Liner Examples

```python
# Initialize
from core.unified_agentic_ai import get_unified_agentic_ai
agentic_ai = get_unified_agentic_ai()

# Register agent
agentic_ai.agent_pool.register_agent(agent, "Name", "type", {})

# Get status
agentic_ai.get_unified_status()

# Get insights
agentic_ai.get_learning_insights()

# Process command
await agentic_ai.process_user_input("command", {})

# Start async work
agentic_ai.async_executor.start()

# Stop async work
agentic_ai.async_executor.stop()

# Get pool status
agentic_ai.agent_pool.get_pool_status()

# Get learning summary
agentic_ai.learning_engine.get_learning_summary()

# Check agent health
agentic_ai.agent_pool.get_agent_status(agent_id)
```

---

## File Reference

| File                             | Purpose                |
| -------------------------------- | ---------------------- |
| `core/agentic_core_unified.py`   | Core agentic system    |
| `core/agent_pool_manager.py`     | Agent management       |
| `core/async_executor.py`         | Task execution         |
| `core/learning_engine.py`        | Learning & insights    |
| `core/unified_agentic_ai.py`     | Integration hub        |
| `core/agentic_brain_enhancer.py` | Enhance existing brain |
| `test_agentic_ai.py`             | Tests & examples       |

---

## Documentation Links

- **Full Integration Guide:** `AGENTIC_AI_INTEGRATION_GUIDE.md`
- **Architecture Details:** `AGENTIC_AI_TRANSFORMATION.md`
- **Complete Summary:** `AGENTIC_AI_COMPLETE_SUMMARY.md`
- **This Quick Ref:** `AGENTIC_AI_QUICK_REFERENCE.md`

---

**Happy Agentic Coding! 🚀**
