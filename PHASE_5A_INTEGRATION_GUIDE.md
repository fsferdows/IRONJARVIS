"""
PHASE 5A INTEGRATION GUIDE
===========================

How to integrate the Meta-Cognitive Engine into brain.py
This enables JARVIS's self-awareness and consciousness.

# ADD TO brain.py:

"""

# ─────────────────────────────────────────────────────────────

# STEP 1: ADD TO IMPORTS (around line 110)

# ─────────────────────────────────────────────────────────────

# Add this line with the other core imports:

from core.meta_cognitive_engine import MetaCognitiveEngine, ConfidenceLevel

# ─────────────────────────────────────────────────────────────

# STEP 2: ADD TO **init** (around line 320)

# ─────────────────────────────────────────────────────────────

# In the **init** method, add:

try:
self.meta_cognitive_engine = MetaCognitiveEngine(brain_ref=self)
logger.info("🧠 Meta-Cognitive Engine initialized - JARVIS is now self-aware!")
except Exception as e:
logger.warning(f"Meta-Cognitive Engine init failed: {e}")
self.meta_cognitive_engine = None

# ─────────────────────────────────────────────────────────────

# STEP 3: MODIFY process_command METHOD

# ─────────────────────────────────────────────────────────────

# In process_command, after parsing the command, add this:

async def process_command(self, command: str) -> Dict:
"""Process user command with meta-cognitive awareness"""

    try:
        logger.info(f"📨 Processing: {command}")

        # Parse the command
        parsed = await self.parse_command(command)

        # ─── NEW: META-COGNITIVE ANALYSIS ───────────────────────

        if self.meta_cognitive_engine and parsed.get("action"):

            # JARVIS thinks about what it's about to do
            cognitive_state = await self.meta_cognitive_engine.analyze_thinking(
                task=parsed.get("action", "unknown task"),
                proposed_decision=parsed,
                user_instruction=command
            )

            # Should we execute this?
            should_execute, reason = self.meta_cognitive_engine.should_execute(
                cognitive_state,
                safety_constraints={"strict_mode": False}
            )

            # If uncertain, ask for help first
            if not should_execute:
                help_request = self.meta_cognitive_engine.ask_for_help(cognitive_state)

                logger.warning(f"🤔 JARVIS asking for help: {cognitive_state.task}")
                logger.warning(f"   Confidence: {cognitive_state.confidence_level.name}")
                logger.warning(f"   Main concern: {cognitive_state.uncertainty_areas[0] if cognitive_state.uncertainty_areas else 'unknown'}")

                return {
                    "message": help_request,
                    "actions": [],
                    "requires_user_input": True,
                    "confidence": cognitive_state.confidence_score,
                    "recommendation": cognitive_state.recommendation
                }

            # Store reasoning for transparency
            parsed["internal_reasoning"] = self.meta_cognitive_engine.explain_reasoning(
                cognitive_state,
                include_alternatives=True
            )
            parsed["confidence"] = cognitive_state.confidence_score
            parsed["decision_quality"] = cognitive_state.decision_quality

        # ─── END: META-COGNITIVE ANALYSIS ───────────────────────

        # Continue with normal execution
        result = await self.execute_parsed_command(parsed)

        # Learn from the outcome
        if self.meta_cognitive_engine and parsed.get("action"):
            outcome = {
                "success": result.get("success", True),
                "quality": result.get("quality", 0.5),
                "time_ms": result.get("execution_time_ms", 0)
            }
            self.meta_cognitive_engine.should_learn_from_this(cognitive_state, outcome)

        return result

    except Exception as e:
        logger.error(f"Error processing command: {e}")
        return {"error": str(e), "actions": []}

# ─────────────────────────────────────────────────────────────

# STEP 4: ADD NEW METHOD for transparency

# ─────────────────────────────────────────────────────────────

async def show_thinking(self, command: str) -> str:
"""
JARVIS explains how it's thinking about a task.

    Usage:
        result = await jarvis.show_thinking("delete all files from 2020")
        print(result)
    """

    if not self.meta_cognitive_engine:
        return "Meta-cognitive engine not available"

    parsed = await self.parse_command(command)

    cognitive_state = await self.meta_cognitive_engine.analyze_thinking(
        task=parsed.get("action", "unknown"),
        proposed_decision=parsed,
        user_instruction=command
    )

    return self.meta_cognitive_engine.explain_reasoning(
        cognitive_state,
        include_alternatives=True
    )

# ─────────────────────────────────────────────────────────────

# STEP 5: ADD NEW METHOD for getting thinking stats

# ─────────────────────────────────────────────────────────────

def get_thinking_stats(self) -> Dict[str, Any]:
"""
Get statistics about JARVIS's thinking patterns.

    Shows:
    - How many tasks analyzed
    - Average confidence levels
    - Common uncertainties
    - Learning patterns

    Usage:
        stats = jarvis.get_thinking_stats()
        print(f"Tasks analyzed: {stats['tasks_analyzed']}")
    """

    if not self.meta_cognitive_engine:
        return {"meta_cognitive": "disabled"}

    return {
        "meta_cognitive": self.meta_cognitive_engine.get_stats(),
        "timestamp": datetime.now().isoformat()
    }

# ─────────────────────────────────────────────────────────────

# STEP 6: SAMPLE CONVERSATION WITH SELF-AWARE JARVIS

# ─────────────────────────────────────────────────────────────

"""
Example interaction with self-aware JARVIS:

USER: "Delete all files from 2020"

JARVIS (Internal thinking):
"This is a destructive, irreversible action. Let me analyze:

- Task clarity: Good (clear what to delete)
- My experience: Done similar tasks 5 times before
- Success rate: 100% on safe deletions
- BUT: I'm not 100% sure this is what the user wants
- Reversibility: 0% (deleted files are gone)
- Impact: HIGH (could lose important data)
- My confidence: 65%

Decision: This is irreversible and I'm not certain enough.
I should ask for confirmation first."

JARVIS (Output):
"Boss, I need your confirmation before I delete files:

Task: Delete all files from 2020

My Analysis:

- Confidence: MODERATE (65%)
- This is IRREVERSIBLE - once deleted, permanently gone
- I want to make sure this is what you really want

Key uncertainties:

- Are you sure you want to delete ALL files from 2020?
- Do you have backups of important files?
- Should I preserve any specific types of files?

My recommendation:

1. Let me create a list of files to delete first
2. You review the list
3. Then I'll delete only what you approve

Should I proceed with showing you the file list?"

---

If user confirms:

USER: "Yes, show me the list first"

JARVIS (With confidence):
"✅ I'm 95% confident in this approach.
Creating list of 2020 files...
[Shows list]"

If user says it's too risky:

USER: "Actually, let's be safe. Just backup 2020 files instead"

JARVIS (Adapts immediately):
"✅ Backing up all 2020 files instead.
This is fully reversible and safe.
Starting backup...
[Executes backup task]"
"""

# ═════════════════════════════════════════════════════════════════

# TEST THE INTEGRATION

# ═════════════════════════════════════════════════════════════════

"""
To test the meta-cognitive engine:

1. In your test file (test_jarvis.py):

import asyncio
from core.brain import Brain

async def test_metacognitive():
jarvis = Brain()

    # Test 1: Simple task
    result = await jarvis.process_command("show me the weather")
    print("Result:", result)

    # Test 2: Complex/risky task
    result = await jarvis.process_command("delete all database records")
    print("Result:", result)
    # Should ask for help since it's risky

    # Test 3: Show thinking
    thinking = await jarvis.show_thinking("execute this script")
    print("JARVIS thinking:")
    print(thinking)

    # Test 4: Get stats
    stats = jarvis.get_thinking_stats()
    print("Thinking stats:", stats)

asyncio.run(test_metacognitive())

2. Run the test:
   python test_jarvis.py

3. Expected output:

- Safe tasks: Execute immediately
- Risky tasks: Ask for confirmation
- Transparent reasoning shown
- Learning from outcomes
  """

# ═════════════════════════════════════════════════════════════════

# NEXT STEPS AFTER INTEGRATION

# ═════════════════════════════════════════════════════════════════

"""

1. Test thoroughly with sample commands
2. Observe how JARVIS's confidence improves over time
3. Monitor uncertainty areas
4. Add more task types to classification
5. Fine-tune confidence thresholds
6. Move to Phase 5B: Multimodal Sensory Processor

Phase 5B will add:

- Vision understanding (what JARVIS sees)
- Audio analysis (emotional tone, stress level)
- Temporal intelligence (timing, urgency)
- Result: JARVIS understands FULL context, not just words
  """
