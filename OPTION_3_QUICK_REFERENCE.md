# ⚡ OPTION 3: QUICK REFERENCE & CHEAT SHEET

**Use this during implementation for fast lookup of code patterns**

---

## 🚀 QUICK PHASE OVERVIEW

| Phase | Time | What                 | Where                                       | Status |
| ----- | ---- | -------------------- | ------------------------------------------- | ------ |
| 1     | 2h   | API Calls Never Fail | `resilient_api_gateway.py`                  | Ready  |
| 2     | 3h   | Clicks Always Work   | `intelligent_screen_interaction.py`         | Ready  |
| 3     | 2h   | Errors Self-Heal     | `self_healing_error_manager.py`             | Ready  |
| 4     | 2h   | Context Preserved    | `conversation_manager.py`                   | Design |
| 5     | 3h   | Tasks Complete       | `task_executor.py`                          | Design |
| 6     | 2h   | Skills Auto-Activate | `skill_registry.py` + `skill_activation.py` | Design |

---

## 📋 PHASE 1 QUICK REFERENCE (API Gateway)

### Import

```python
from core.resilient_api_gateway import ResilientAPIGateway, OperationType
```

### Initialize

```python
self.api_gateway = ResilientAPIGateway(
    max_concurrent_requests=20,
    circuit_breaker_threshold=0.5,
    timeout=30
)
```

### Start/Stop

```python
# Startup
await jarvis.api_gateway.start_processing()

# Shutdown
await jarvis.api_gateway.stop_processing()
```

### Use (Replace All API Calls)

```python
# OLD:
result = await http_client.get(endpoint)

# NEW:
result = await self.api_gateway.queue_request(
    endpoint="/api/command",
    method="GET",
    operation_type=OperationType.SIMPLE_QUERY,  # 5s timeout
    priority=5
)
```

### Operation Types

```python
OperationType.SIMPLE_QUERY       # 5s timeout
OperationType.COMPLEX_TASK       # 15s timeout
OperationType.SEARCH_OPERATION   # 20s timeout
OperationType.FILE_DOWNLOAD      # 60s timeout
OperationType.TRAINING           # 300s timeout
```

### Test

```python
metrics = jarvis.api_gateway.get_gateway_metrics()
print(f"Success rate: {metrics['success_rate']*100:.1f}%")
```

**Target: 99.99% success rate**

---

## 📋 PHASE 2 QUICK REFERENCE (Screen Interaction)

### Import

```python
from core.intelligent_screen_interaction import IntelligentScreenInteraction
```

### Initialize

```python
self.screen_interaction = IntelligentScreenInteraction(
    vision_system_ref=self.vision,
    brain_ref=self
)
```

### Context Setup

```python
self.conversation_memory = deque(maxlen=200)
self.last_clicked_element = None
```

### Use

```python
result = await self.screen_interaction.execute_click_command(
    user_command="click 'Save Button'",
    context={
        'conversation_history': list(self.conversation_memory)[-10:],
        'last_object': self.last_clicked_element,
        'page_type': self.current_page_type
    }
)

if result.get('success'):
    self.last_clicked_element = result.get('element')
```

### Element Finding Strategies

The system tries 8 strategies automatically:

1. Context history (95%)
2. Exact text match (95%)
3. Partial text match (85%)
4. Visual properties (80%)
5. Element type (70%)
6. Position relative (75%)
7. OCR search (85%)
8. AI visual matching (90%)

**Target: 100% click accuracy**

---

## 📋 PHASE 3 QUICK REFERENCE (Error Recovery)

### Import

```python
from core.self_healing_error_manager import SelfHealingErrorManager
```

### Initialize

```python
self.error_manager = SelfHealingErrorManager()
```

### Pattern 1: Simple Wrap

```python
recovery = await self.error_manager.handle_error_with_learning(
    error=e,
    component="email_handler",
    retry_function=lambda: retry_operation()
)

if recovery.get('success'):
    return recovery.get('result')
```

### Pattern 2: Decorator (if supported)

```python
@self.error_manager.auto_recover(component="api_handler")
async def call_api(self, endpoint):
    return await self.api.call(endpoint)
```

### Register Custom Strategy

```python
async def recover_connection(error_event):
    logger.info("Reconnecting...")
    await asyncio.sleep(2)
    # Reconnect logic
    return {"success": True, "action": "reconnect"}

self.error_manager.register_recovery_function(
    "ConnectionError",
    recover_connection
)
```

### Recovery Strategies

1. RETRY (exponential backoff)
2. RESET_COMPONENT (restart)
3. CLEAR_CACHE (purge cache)
4. REINITIALIZE_CONNECTION (reconnect)
5. FALLBACK_MODE (degraded mode)
6. ESCALATE (human help)
7. IGNORE (safe to ignore)

### Monitor

```python
summary = self.error_manager.get_error_summary()
print(f"Recovery rate: {summary['recovery_rate']*100:.1f}%")
```

**Target: 95%+ recovery rate**

---

## 📋 PHASE 4 QUICK REFERENCE (Conversation)

### Create conversation_manager.py

```python
from dataclasses import dataclass, field
from typing import Dict, List, Optional

@dataclass
class ConversationState:
    conversation_id: str
    messages: List[Dict] = field(default_factory=list)
    context_entities: Dict[str, str] = field(default_factory=dict)
    conversation_topic: str = ""
    intent: str = ""

class ConversationManager:
    def __init__(self):
        self.states: Dict[str, ConversationState] = {}

    def create_conversation(self) -> str:
        conv_id = str(uuid.uuid4())
        self.states[conv_id] = ConversationState(conversation_id=conv_id)
        return conv_id

    def add_message(self, conv_id: str, role: str, content: str) -> None:
        if conv_id not in self.states:
            self.states[conv_id] = ConversationState(conversation_id=conv_id)
        self.states[conv_id].messages.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })

    def resolve_pronouns(self, conv_id: str, text: str) -> str:
        # Find last noun from conversation
        last_noun = self._find_last_noun(conv_id)
        if last_noun:
            text = text.replace(" it ", f" {last_noun} ")
        return text

    def get_context(self, conv_id: str) -> Dict:
        return {
            "entities": self.states[conv_id].context_entities,
            "last_messages": [m["content"] for m in self.states[conv_id].messages[-5:]]
        }
```

### Use in Process Flow

```python
# Create conversation
if not self.current_conversation_id:
    self.current_conversation_id = self.conversation_manager.create_conversation()

# Add message
self.conversation_manager.add_message(
    self.current_conversation_id,
    "user",
    user_input
)

# Resolve pronouns
resolved = self.conversation_manager.resolve_pronouns(
    self.current_conversation_id,
    user_input
)

# Get context
context = self.conversation_manager.get_context(self.current_conversation_id)

# Process with context
result = await self.process_command(resolved, context)
```

**Target: 100% context preservation**

---

## 📋 PHASE 5 QUICK REFERENCE (Task Execution)

### Create task_executor.py

```python
from dataclasses import dataclass

@dataclass
class Task:
    task_id: str
    description: str
    subtasks: List['Task']
    status: str = "pending"
    result: Dict = field(default_factory=dict)

class TaskDecomposer:
    def decompose(self, description: str) -> Task:
        # Split by "and"
        phrases = description.split(" and ")
        subtasks = [
            Task(
                task_id=str(uuid.uuid4()),
                description=phrase.strip(),
                subtasks=[]
            )
            for phrase in phrases
        ]
        return Task(
            task_id=str(uuid.uuid4()),
            description=description,
            subtasks=subtasks
        )

class TaskExecutor:
    def __init__(self, brain_ref):
        self.brain = brain_ref
        self.learned_procedures: Dict[str, List[str]] = {}

    async def execute_task(self, task: Task) -> Dict:
        task.status = "executing"

        for subtask in task.subtasks:
            result = await self._execute_subtask(subtask)
            if result.get('success'):
                subtask.status = "completed"

        # Verify completion
        is_complete = all(st.status == "completed" for st in task.subtasks)

        if is_complete:
            task.status = "completed"
            await self._learn_procedure(task)
            return {"success": True}

        return {"success": False}

    async def _execute_subtask(self, subtask: Task) -> Dict:
        # Check if learned
        if subtask.description in self.learned_procedures:
            return await self._execute_learned_procedure(
                self.learned_procedures[subtask.description]
            )

        # Otherwise execute normally
        return await self.brain.execute_command(subtask.description)

    async def _learn_procedure(self, task: Task) -> None:
        procedure = [st.description for st in task.subtasks if st.status == "completed"]
        self.learned_procedures[task.description] = procedure
```

### Use

```python
task = self.task_decomposer.decompose("Click button and submit form")
result = await self.task_executor.execute_task(task)

# Check learned procedures
procedures = self.task_executor.get_learned_procedures()
```

**Target: 99%+ task completion**

---

## 📋 PHASE 6 QUICK REFERENCE (Skills)

### Create skill_registry.py

```python
from enum import Enum

class Skill(Enum):
    BROWSER = "browser"
    EMAIL = "email"
    FILE_MANAGER = "file_manager"
    CODING = "coding"
    MUSIC = "music"

class SkillRegistry:
    def __init__(self):
        self.skills: Dict[Skill, bool] = {}
        self._register_default_skills()

    def _register_default_skills(self):
        # Skills: Skill, keywords
        skills_map = {
            Skill.BROWSER: ["click", "visit", "search", "navigate"],
            Skill.EMAIL: ["send email", "mail", "compose"],
            Skill.FILE_MANAGER: ["file", "download", "upload"],
            Skill.CODING: ["code", "write", "script"],
            Skill.MUSIC: ["music", "play", "song"],
        }

        for skill, keywords in skills_map.items():
            self.skills[skill] = {
                "keywords": keywords,
                "active": False
            }

    def identify_required_skills(self, user_input: str) -> List[Skill]:
        required = []
        input_lower = user_input.lower()

        for skill, config in self.skills.items():
            for keyword in config['keywords']:
                if keyword in input_lower:
                    required.append(skill)
                    break

        return required

    def activate_skills(self, skills: List[Skill]) -> Dict[Skill, bool]:
        results = {}
        for skill in skills:
            self.skills[skill]['active'] = True
            results[skill] = True
        return results
```

### Create skill_activation.py

```python
class AutoSkillActivationEngine:
    def __init__(self, brain_ref, skill_registry):
        self.brain = brain_ref
        self.registry = skill_registry

    async def process_with_skills(self, user_input: str) -> Dict:
        # Identify skills
        skills = self.registry.identify_required_skills(user_input)

        # Activate
        self.registry.activate_skills(skills)

        # Execute in parallel
        results = {}
        tasks = []

        for skill in skills:
            task = asyncio.create_task(self._execute_skill(skill, user_input))
            tasks.append((skill, task))

        for skill, task in tasks:
            try:
                result = await asyncio.wait_for(task, timeout=30)
                results[skill.value] = result
            except asyncio.TimeoutError:
                results[skill.value] = {"error": "timeout"}

        return {
            "skills_used": [s.value for s in skills],
            "results": results,
            "success": len(results) > 0
        }

    async def _execute_skill(self, skill, command: str):
        # Route to appropriate skill handler
        if skill == Skill.BROWSER:
            return await self.brain.browser.handle_command(command)
        # ... other skills
```

### Use

```python
result = await self.skill_activation_engine.process_with_skills(
    "Search and download the file"
)
```

**Target: 10x+ parallel tasks**

---

## 🧪 TESTING COMMANDS

### Test Each Phase

```bash
# Phase 1: API Gateway
python -c "await jarvis.api_gateway.queue_request(...)"

# Phase 2: Screen
python -c "await jarvis.screen_interaction.execute_click_command(...)"

# Phase 3: Errors
python -c "await jarvis.error_manager.handle_error_with_learning(...)"

# Phase 4: Conversation
python -c "jarvis.conversation_manager.add_message(...)"

# Phase 5: Tasks
python -c "await jarvis.task_executor.execute_task(...)"

# Phase 6: Skills
python -c "await jarvis.skill_activation_engine.process_with_skills(...)"
```

### Monitor System

```python
# Get status
status = jarvis.enterprise_system.get_system_status()

# Check quality gates
gates = jarvis.enterprise_system.check_quality_gates()

# View errors
errors = jarvis.error_manager.get_error_summary()
```

---

## ⚠️ COMMON ISSUES & FIXES

### Issue: API calls still timing out

**Fix:** Make sure you're using `api_gateway.queue_request()` for ALL API calls, not just some

### Issue: Clicks still missing

**Fix:** Pass context in `execute_click_command()` - context helps accuracy

### Issue: Errors still repeat

**Fix:** Register recovery functions for specific error types, don't just handle them

### Issue: Context lost between turns

**Fix:** Create ONE conversation per session, add all messages to it

### Issue: Tasks don't complete

**Fix:** Verify subtasks status is set to "completed" after execution

### Issue: Skills don't activate

**Fix:** Check keywords match user input, use lowercase for matching

---

## 🎯 SUCCESS METRICS

### Phase 1

```
✓ API success rate > 99.99%
✓ P95 latency < 500ms
✓ Circuit breaker triggered < 5%
```

### Phase 2

```
✓ Click accuracy > 99%
✓ Context-aware clicks > 95%
✓ Pronoun resolution > 90%
```

### Phase 3

```
✓ Error recovery > 95%
✓ Component health > 0.8
✓ Learning happening (procedures > 5)
```

### Phase 4

```
✓ Context preservation 100%
✓ Intent detection > 90%
✓ Pronoun resolution > 90%
```

### Phase 5

```
✓ Task completion > 99%
✓ Subtask success > 95%
✓ Learning happening (procedures > 10)
```

### Phase 6

```
✓ Skill identification 100%
✓ Parallel activation works
✓ Concurrent tasks > 5
```

---

## 📞 HELPFUL SHORTCUTS

### Quick Status

```python
print(jarvis.enterprise_system.get_system_status())
```

### Quick Test

```python
await jarvis.api_gateway.queue_request("/test", operation_type=OperationType.SIMPLE_QUERY)
```

### View Logs

```python
jarvis.logging_system.search_logs(component="api_gateway", level="ERROR")
```

### Reset System

```python
# Soft reset (keeps learned data)
await jarvis.api_gateway.stop_processing()
await jarvis.api_gateway.start_processing()

# Full restart
# Kill and restart JARVIS process
```

---

## ✅ BEFORE YOU START

1. [ ] Back up current code
2. [ ] Read IMPLEMENTATION_PLAN_OPTION_3.md
3. [ ] Have IMPLEMENTATION_CHECKLIST_OPTION_3.md open
4. [ ] Use this quick reference for code patterns
5. [ ] Keep terminal open for testing
6. [ ] Monitor logs during testing
7. [ ] Test after each phase before moving on

---

**Ready? Start with Phase 1 now! 🚀**

Follow the detailed plan + this quick reference + the checklist for systematic success.

Good luck! 💪
