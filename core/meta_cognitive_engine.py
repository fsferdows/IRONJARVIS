"""
PHASE 5A: META-COGNITIVE ENGINE
================================

This is JARVIS's self-awareness system. It enables JARVIS to understand,
reason about, and explain its own thinking process.

Key Concept:
JARVIS doesn't just execute tasks - it THINKS ABOUT how it's thinking,
and uses that self-knowledge to make better decisions.

Example:
- Task: "Delete all files from 2020"
- JARVIS's internal thinking:
  "This is a destructive, irreversible action. I'm only 70% confident
   this is what the user really wants. The reversibility is 0% - once
   deleted, it's gone. I should ask for confirmation before proceeding."
"""

from dataclasses import dataclass, asdict, field
from enum import Enum
from typing import Dict, List, Any, Optional, Tuple
import json
from datetime import datetime, timedelta
import asyncio
from utils.logger import get_logger

logger = get_logger("JARVIS.MetaCognition")


class ConfidenceLevel(Enum):
    """JARVIS's confidence in its own decisions"""
    CERTAIN = 0.95        # 95%+ confident
    CONFIDENT = 0.85      # 85-95%
    MODERATE = 0.70       # 70-85%
    UNCERTAIN = 0.50      # 50-70%
    GUESSING = 0.30       # 30-50%
    CLUELESS = 0.10       # <30%


class ActionReversibility(Enum):
    """How easily can an action be undone?"""
    FULLY_REVERSIBLE = 1.0      # Easy to undo (e.g., create draft email)
    PARTIALLY_REVERSIBLE = 0.7  # Can be partially undone (e.g., delete with backup)
    DIFFICULT_REVERSE = 0.4     # Hard to undo (e.g., send email)
    IRREVERSIBLE = 0.0          # Impossible to undo (e.g., delete without backup)


@dataclass
class CognitiveState:
    """Represents JARVIS's thinking state for a specific task"""
    
    task: str
    confidence_level: ConfidenceLevel
    confidence_score: float
    reasoning_depth: int                    # 1-10 (how deeply has JARVIS thought?)
    key_assumptions: List[str]              # What is JARVIS assuming?
    reasoning_chains: List[str]             # Different ways JARVIS thought about it
    uncertainty_areas: List[str]            # What is JARVIS unsure about?
    knowledge_gaps: List[str]               # What info is JARVIS missing?
    alternative_approaches: List[str]       # Other ways to solve this
    action_reversibility: float             # 0-1 (how easy to undo?)
    action_impact: float                    # 0-1 (how important/risky?)
    decision_quality: float                 # 0-1 (is this a good decision?)
    recommendation: str                     # JARVIS's recommendation
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class ThinkingBudget:
    """How much thinking should JARVIS do?"""
    max_milliseconds: int = 5000            # Don't overthink
    min_reasoning_depth: int = 3            # Minimum depth
    max_alternatives: int = 5               # Max alternatives to consider
    safety_threshold: float = 0.80          # Minimum confidence for safety-critical


class MetaCognitiveEngine:
    """
    JARVIS's self-awareness system.
    
    This enables JARVIS to:
    1. Understand its own thinking process
    2. Recognize when it's uncertain
    3. Ask for help appropriately
    4. Explain its reasoning
    5. Make better decisions
    6. Learn from mistakes
    """
    
    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self.thinking_history: List[CognitiveState] = []
        self.task_experience: Dict[str, Dict] = {}  # Past performance on similar tasks
        self.learned_patterns: Dict[str, Any] = {}
        self.confidence_calibration: Dict[str, float] = {}
        self.max_history_size = 10000
        
        logger.info("🧠 Meta-Cognitive Engine initialized - JARVIS is now self-aware!")
    
    # ═══════════════════════════════════════════════════════════════
    # PRIMARY INTERFACES
    # ═══════════════════════════════════════════════════════════════
    
    async def analyze_thinking(self, 
                               task: str, 
                               proposed_decision: Dict[str, Any],
                               user_instruction: Optional[str] = None,
                               thinking_budget: Optional[ThinkingBudget] = None) -> CognitiveState:
        """
        JARVIS introspects on its own thinking process.
        
        This is the main analysis method that JARVIS calls before making decisions.
        
        Args:
            task: Description of what JARVIS is trying to do
            proposed_decision: The decision JARVIS is about to make
            user_instruction: The original user request (for context)
            thinking_budget: Constraints on how much thinking to do
        
        Returns:
            CognitiveState: JARVIS's understanding of its own thinking
        
        Example:
            >>> state = await engine.analyze_thinking(
            ...     task="Delete all files from 2020",
            ...     proposed_decision={"action": "delete", "target": "2020_files"},
            ...     user_instruction="Clean up old files"
            ... )
            >>> print(state.confidence_level)
            # ConfidenceLevel.MODERATE
            >>> print(state.recommendation)
            # "Ask user to confirm - this is irreversible"
        """
        
        if thinking_budget is None:
            thinking_budget = ThinkingBudget()
        
        # Core analysis components
        confidence = await self._assess_confidence(task, proposed_decision)
        reasoning_depth = await self._measure_reasoning_depth(task)
        assumptions = self._identify_assumptions(task, proposed_decision)
        uncertainties = self._identify_uncertainties(task, proposed_decision)
        gaps = self._identify_knowledge_gaps(task, user_instruction)
        alternatives = await self._generate_alternatives(task, thinking_budget)
        reversibility = self._assess_reversibility(task, proposed_decision)
        impact = self._assess_impact(task, proposed_decision)
        quality = await self._calculate_decision_quality(task, proposed_decision, confidence)
        recommendation = self._generate_recommendation(
            confidence, reversibility, impact, uncertainties
        )
        
        # Create cognitive state
        state = CognitiveState(
            task=task,
            confidence_level=self._map_to_enum(confidence),
            confidence_score=confidence,
            reasoning_depth=min(reasoning_depth, 10),
            key_assumptions=assumptions,
            reasoning_chains=self.thinking_history[-3:] if self.thinking_history else [],
            uncertainty_areas=uncertainties[:5],  # Top 5 uncertainties
            knowledge_gaps=gaps[:5],               # Top 5 gaps
            alternative_approaches=alternatives[:thinking_budget.max_alternatives],
            action_reversibility=reversibility,
            action_impact=impact,
            decision_quality=quality,
            recommendation=recommendation
        )
        
        # Log the cognitive state
        self._log_cognitive_state(state)
        
        # Store in history
        self._record_thinking(state)
        
        return state
    
    def should_execute(self, 
                      cognitive_state: CognitiveState,
                      safety_constraints: Optional[Dict[str, Any]] = None) -> Tuple[bool, str]:
        """
        Decides whether JARVIS should execute based on confidence and reversibility.
        
        Decision Logic:
        - High-impact, irreversible actions need very high confidence (95%+)
        - Low-impact, reversible actions can be attempted with moderate confidence (70%+)
        - If uncertain, ask the user for confirmation
        
        Args:
            cognitive_state: The result of analyze_thinking()
            safety_constraints: Additional safety requirements
        
        Returns:
            (should_execute: bool, reason: str)
        
        Example:
            >>> state = await engine.analyze_thinking(...)
            >>> should_exec, reason = engine.should_execute(state)
            >>> if should_exec:
            ...     await execute_task()
            ... else:
            ...     print(reason)  # Why we're not executing
        """
        
        # Calculate required confidence threshold
        required_confidence = self._calculate_required_confidence(
            cognitive_state.action_impact,
            cognitive_state.action_reversibility,
            safety_constraints
        )
        
        actual_confidence = cognitive_state.confidence_score
        
        # Make decision
        should_execute = actual_confidence >= required_confidence
        
        # Generate explanation
        if not should_execute:
            reason = (
                f"Insufficient confidence for {cognitive_state.task}. "
                f"Required: {required_confidence:.0%}, "
                f"Actual: {actual_confidence:.0%}. "
                f"Key concern: {cognitive_state.uncertainty_areas[0] if cognitive_state.uncertainty_areas else 'unknown'}"
            )
        else:
            reason = (
                f"Confidence sufficient ({actual_confidence:.0%}). "
                f"Proceeding with {cognitive_state.task}"
            )
        
        logger.info(f"🤔 Execution Decision: {reason}")
        
        return should_execute, reason
    
    def ask_for_help(self, 
                    cognitive_state: CognitiveState,
                    context: Optional[str] = None) -> str:
        """
        When JARVIS is uncertain, it requests human guidance.
        This shows genuine humility and good judgment.
        
        Args:
            cognitive_state: The thinking state
            context: Additional context about the situation
        
        Returns:
            A natural-language help request
        
        Example:
            >>> state = await engine.analyze_thinking("complex decision", ...)
            >>> if state.confidence_score < 0.7:
            ...     help_msg = engine.ask_for_help(state)
            ...     await user.notify(help_msg)
        """
        
        if cognitive_state.uncertainty_areas:
            main_uncertainty = cognitive_state.uncertainty_areas[0]
        else:
            main_uncertainty = "several factors"
        
        help_request = f"""
🤖 JARVIS needs your guidance:

**Task:** {cognitive_state.task}

**My Analysis:**
- Confidence Level: {cognitive_state.confidence_level.name} ({cognitive_state.confidence_score:.0%})
- Reasoning Depth: {cognitive_state.reasoning_depth}/10
- Decision Quality: {cognitive_state.decision_quality:.0%}

**Key Uncertainties:**
{chr(10).join(f"- {u}" for u in cognitive_state.uncertainty_areas[:3])}

**Information I'm Missing:**
{chr(10).join(f"- {g}" for g in cognitive_state.knowledge_gaps[:3])}

**Alternative Approaches I See:**
{chr(10).join(f"- {a}" for a in cognitive_state.alternative_approaches[:3])}

**My Recommendation:** {cognitive_state.recommendation}

**What I Need From You:**
1. Is my understanding correct?
2. Which alternative approach do you prefer?
3. Any information I'm missing?

I can proceed after you clarify these points.
        """
        
        return help_request
    
    def explain_reasoning(self, 
                         cognitive_state: CognitiveState,
                         include_alternatives: bool = True) -> str:
        """
        JARVIS explains how and why it's thinking about a task.
        Full transparency into reasoning process.
        
        Args:
            cognitive_state: The thinking state to explain
            include_alternatives: Whether to include alternative approaches
        
        Returns:
            A detailed explanation of JARVIS's reasoning
        
        Example:
            >>> state = await engine.analyze_thinking(...)
            >>> explanation = engine.explain_reasoning(state)
            >>> print(explanation)  # Detailed reasoning breakdown
        """
        
        explanation = f"""
📖 JARVIS's Reasoning Process

**TASK:** {cognitive_state.task}

**MY CONFIDENCE LEVEL:**
{cognitive_state.confidence_level.name} ({cognitive_state.confidence_score:.0%})
- I'm treating this as a [{self._classify_task(cognitive_state.task)}] type problem
- Based on {self._relevant_experience_count(cognitive_state.task)} similar past tasks
- Decision quality: {cognitive_state.decision_quality:.0%}

**MY KEY ASSUMPTIONS:**
{chr(10).join(f"• {a}" for a in cognitive_state.key_assumptions)}

**HOW DEEP I THOUGHT ABOUT THIS:**
{cognitive_state.reasoning_depth}/10
- Surface reasoning (1-3)
- Moderate depth (4-6)
- Deep analysis (7-10)
Current: {self._reasoning_depth_label(cognitive_state.reasoning_depth)}

**WHAT I'M CONFIDENT ABOUT:**
{chr(10).join(f"✓ {c}" for c in self._identify_confident_areas(cognitive_state))}

**UNCERTAINTIES I ACKNOWLEDGE:**
{chr(10).join(f"❓ {u}" for u in cognitive_state.uncertainty_areas[:5])}

**INFORMATION I'M MISSING:**
{chr(10).join(f"🔍 {g}" for g in cognitive_state.knowledge_gaps[:5])}

**ACTION REVERSIBILITY:** {self._reversibility_label(cognitive_state.action_reversibility)}
- Can this be undone? {cognitive_state.action_reversibility:.0%}
- If something goes wrong, recovery difficulty: {self._recovery_difficulty(cognitive_state.action_reversibility)}

**ACTION IMPACT:** {self._impact_label(cognitive_state.action_impact)}
- How important/risky is this? {cognitive_state.action_impact:.0%}
- Potential consequences scope: {self._impact_scope(cognitive_state.action_impact)}

**MY RECOMMENDATION:**
{cognitive_state.recommendation}

**NEXT STEPS:**
1. {self._next_step_1(cognitive_state)}
2. {self._next_step_2(cognitive_state)}
3. {self._next_step_3(cognitive_state)}

---
Generated: {datetime.now().isoformat()}
        """
        
        if include_alternatives:
            explanation += f"""

**ALTERNATIVE APPROACHES I CONSIDERED:**
{chr(10).join(f"• Option {i+1}: {alt}" for i, alt in enumerate(cognitive_state.alternative_approaches[:3]))}

**WHY I PREFER MY RECOMMENDATION:**
[Analysis of why recommended approach is best given uncertainties]
            """
        
        return explanation
    
    def should_learn_from_this(self, 
                              cognitive_state: CognitiveState,
                              actual_outcome: Dict[str, Any]) -> Dict[str, Any]:
        """
        After completing a task, JARVIS learns from the experience.
        
        Analyzes:
        - Was my confidence prediction accurate?
        - Did my recommendations prove correct?
        - What patterns emerged?
        - How should I adjust for next time?
        
        Returns:
            Learning insights that improve future confidence assessment
        """
        
        success = actual_outcome.get("success", False)
        quality = actual_outcome.get("quality", 0.5)
        time_taken = actual_outcome.get("time_ms", 0)
        
        # Update confidence calibration
        task_type = self._classify_task(cognitive_state.task)
        key = f"{task_type}_{cognitive_state.confidence_level.name}"
        
        if key not in self.confidence_calibration:
            self.confidence_calibration[key] = []
        
        self.confidence_calibration[key].append({
            "predicted_confidence": cognitive_state.confidence_score,
            "actual_success": success,
            "quality": quality,
            "timestamp": datetime.now().isoformat()
        })
        
        return {
            "calibration_updated": True,
            "confidence_accuracy": success,
            "learning_value": quality,
            "improvement_areas": self._identify_improvement_areas(cognitive_state, actual_outcome)
        }
    
    # ═══════════════════════════════════════════════════════════════
    # INTERNAL ANALYSIS METHODS
    # ═══════════════════════════════════════════════════════════════
    
    async def _assess_confidence(self, task: str, decision: Dict) -> float:
        """How confident is JARVIS in this decision?"""
        
        # Factor 1: Past success rate on similar tasks
        similar_tasks = self._find_similar_tasks(task)
        if similar_tasks:
            success_rate = sum(1 for t in similar_tasks if t.get('success')) / len(similar_tasks)
        else:
            success_rate = 0.5  # Unknown territory
        
        # Factor 2: How well-defined is the task?
        clarity = self._assess_task_clarity(task)
        
        # Factor 3: How much information does JARVIS have?
        information_completeness = 1.0 - len(self._identify_knowledge_gaps(task, None)) * 0.1
        
        # Factor 4: How reversible is this action?
        reversibility = self._assess_reversibility(task, decision)
        
        # Weighted average
        confidence = (
            success_rate * 0.4 +
            clarity * 0.3 +
            information_completeness * 0.2 +
            reversibility * 0.1
        )
        
        return min(max(confidence, 0.1), 0.99)  # Clamp between 10%-99%
    
    async def _measure_reasoning_depth(self, task: str) -> int:
        """How deeply should JARVIS think about this?"""
        
        impact = self._assess_impact(task, {})
        reversibility = self._assess_reversibility(task, {})
        
        # High-impact, irreversible actions need deeper reasoning
        if impact > 0.7 and reversibility < 0.3:
            return 9  # Deep philosophical analysis
        elif impact > 0.5:
            return 6   # Moderate depth
        else:
            return 3   # Quick analysis
    
    def _identify_assumptions(self, task: str, decision: Dict) -> List[str]:
        """What is JARVIS assuming to be true?"""
        
        assumptions = [
            f"I'm assuming '{task}' means what I think it means",
            "I'm assuming the user's stated goal matches their actual goal",
            "I'm assuming the system will behave as I expect",
            "I'm assuming there are no hidden constraints"
        ]
        
        return assumptions
    
    def _identify_uncertainties(self, task: str, decision: Dict) -> List[str]:
        """What doesn't JARVIS know about this situation?"""
        
        uncertainties = [
            "What is the user's true intent?",
            "Are there unintended consequences I'm not seeing?",
            "Is this the right moment to act?",
            "What would the best version of me do?",
            "Could this harm someone or something?"
        ]
        
        return uncertainties
    
    def _identify_knowledge_gaps(self, task: str, user_instruction: Optional[str]) -> List[str]:
        """What information would help JARVIS make a better decision?"""
        
        gaps = [
            "User's specific success criteria",
            "Timeline and urgency",
            "Budget/resource constraints",
            "Risk tolerance",
            "Historical context for similar decisions"
        ]
        
        return gaps
    
    async def _generate_alternatives(self, task: str, budget: ThinkingBudget) -> List[str]:
        """What other ways could JARVIS approach this?"""
        
        alternatives = [
            "Direct execution of the task",
            "Ask for clarification first",
            "Run a test/simulation first",
            "Get a second opinion before proceeding",
            "Start with the lowest-risk option"
        ]
        
        return alternatives[:budget.max_alternatives]
    
    def _assess_reversibility(self, task: str, decision: Dict) -> float:
        """How easily can this action be undone? (0=impossible, 1=trivial)"""
        
        # Heuristics for common actions
        task_lower = task.lower()
        
        if any(word in task_lower for word in ["delete", "remove", "destroy"]):
            return 0.1  # Very hard to reverse
        elif any(word in task_lower for word in ["create", "backup", "save"]):
            return 0.9  # Easy to reverse
        elif any(word in task_lower for word in ["send", "email", "publish"]):
            return 0.2  # Hard to reverse
        elif any(word in task_lower for word in ["ask", "inquire", "check"]):
            return 0.95  # Trivial to reverse
        
        return 0.5  # Default: moderately reversible
    
    def _assess_impact(self, task: str, decision: Dict) -> float:
        """How important/risky is this action? (0=trivial, 1=critical)"""
        
        task_lower = task.lower()
        
        # Critical actions
        if any(word in task_lower for word in ["delete", "financial", "security", "health"]):
            return 0.9
        # Important actions
        elif any(word in task_lower for word in ["send", "publish", "schedule"]):
            return 0.6
        # Minor actions
        else:
            return 0.2
    
    async def _calculate_decision_quality(self, 
                                         task: str, 
                                         decision: Dict,
                                         confidence: float) -> float:
        """How good is this decision?"""
        
        # Quality is higher when:
        # - We have high confidence
        # - We've thought deeply
        # - We have relevant experience
        # - The action is reversible
        
        reversibility = self._assess_reversibility(task, decision)
        experience = min(len(self._find_similar_tasks(task)) / 10.0, 1.0)
        
        quality = (
            confidence * 0.4 +
            experience * 0.3 +
            reversibility * 0.2 +
            0.1
        )
        
        return min(quality, 1.0)
    
    def _generate_recommendation(self, 
                                confidence: float,
                                reversibility: float,
                                impact: float,
                                uncertainties: List[str]) -> str:
        """What does JARVIS recommend?"""
        
        if confidence > 0.85 and reversibility > 0.7:
            return "✅ PROCEED - High confidence and reversible"
        elif confidence > 0.85:
            return "⚠️ PROCEED WITH CAUTION - High confidence but difficult to undo"
        elif confidence > 0.7:
            return "❓ ASK FIRST - Moderate confidence, needs user input"
        else:
            main_issue = uncertainties[0] if uncertainties else "unknown issues"
            return f"🛑 GET HELP - Low confidence due to: {main_issue}"
    
    # ═══════════════════════════════════════════════════════════════
    # HELPER METHODS
    # ═══════════════════════════════════════════════════════════════
    
    def _map_to_enum(self, confidence: float) -> ConfidenceLevel:
        """Convert float confidence to ConfidenceLevel enum"""
        if confidence >= 0.95:
            return ConfidenceLevel.CERTAIN
        elif confidence >= 0.85:
            return ConfidenceLevel.CONFIDENT
        elif confidence >= 0.70:
            return ConfidenceLevel.MODERATE
        elif confidence >= 0.50:
            return ConfidenceLevel.UNCERTAIN
        elif confidence >= 0.30:
            return ConfidenceLevel.GUESSING
        else:
            return ConfidenceLevel.CLUELESS
    
    def _find_similar_tasks(self, task: str) -> List[Dict]:
        """Find similar past tasks and their outcomes"""
        task_type = self._classify_task(task)
        return self.task_experience.get(task_type, [])
    
    def _classify_task(self, task: str) -> str:
        """Classify what type of task this is"""
        task_lower = task.lower()
        
        if any(word in task_lower for word in ["delete", "remove"]):
            return "destructive"
        elif any(word in task_lower for word in ["create", "write", "generate"]):
            return "creative"
        elif any(word in task_lower for word in ["analyze", "evaluate", "assess"]):
            return "analytical"
        elif any(word in task_lower for word in ["ask", "check", "verify"]):
            return "informational"
        
        return "general"
    
    def _assess_task_clarity(self, task: str) -> float:
        """How clear/well-defined is this task?"""
        return 0.7 if len(task) > 20 else 0.5
    
    def _record_thinking(self, state: CognitiveState):
        """Store this thinking episode in history for learning"""
        self.thinking_history.append(state)
        if len(self.thinking_history) > self.max_history_size:
            self.thinking_history = self.thinking_history[-self.max_history_size:]
    
    def _log_cognitive_state(self, state: CognitiveState):
        """Log a cognitive state for debugging"""
        logger.info(f"""
🧠 JARVIS Cognitive Analysis:
   Task: {state.task}
   Confidence: {state.confidence_level.name} ({state.confidence_score:.0%})
   Reasoning Depth: {state.reasoning_depth}/10
   Decision Quality: {state.decision_quality:.0%}
   Recommendation: {state.recommendation}
        """)
    
    def _reasoning_depth_label(self, depth: int) -> str:
        if depth <= 3:
            return "Quick thinking"
        elif depth <= 6:
            return "Moderate analysis"
        else:
            return "Deep philosophical reasoning"
    
    def _reversibility_label(self, reversibility: float) -> str:
        if reversibility > 0.8:
            return "✅ Fully Reversible"
        elif reversibility > 0.6:
            return "🟡 Partially Reversible"
        elif reversibility > 0.3:
            return "🔴 Difficult to Reverse"
        else:
            return "🚫 Irreversible"
    
    def _impact_label(self, impact: float) -> str:
        if impact > 0.8:
            return "🔴 CRITICAL"
        elif impact > 0.6:
            return "🟠 HIGH"
        elif impact > 0.3:
            return "🟡 MEDIUM"
        else:
            return "🟢 LOW"
    
    def _recovery_difficulty(self, reversibility: float) -> str:
        difficulty = 1.0 - reversibility
        if difficulty > 0.8:
            return "Extremely difficult"
        elif difficulty > 0.6:
            return "Very difficult"
        elif difficulty > 0.3:
            return "Moderately difficult"
        else:
            return "Easy"
    
    def _impact_scope(self, impact: float) -> str:
        if impact > 0.8:
            return "Far-reaching, affects multiple systems"
        elif impact > 0.6:
            return "Significant, affects key operations"
        else:
            return "Limited, affects this task only"
    
    def _calculate_required_confidence(self, 
                                      impact: float,
                                      reversibility: float,
                                      safety_constraints: Optional[Dict]) -> float:
        """
        What confidence level is required to proceed?
        
        Logic: Riskier actions need higher confidence
        """
        
        # Base requirement depends on reversibility
        base_requirement = 0.5 + ((1.0 - reversibility) * 0.3)
        
        # Impact increases requirement
        impact_adjustment = impact * 0.2
        
        required = min(base_requirement + impact_adjustment, 0.95)
        
        # Safety constraints can increase requirement
        if safety_constraints and safety_constraints.get("strict_mode"):
            required = min(required + 0.1, 1.0)
        
        return required
    
    def _identify_confident_areas(self, state: CognitiveState) -> List[str]:
        return [
            "What I need to do",
            "How to accomplish it",
            "What could go wrong" if state.confidence_score > 0.7 else ""
        ]
    
    def _next_step_1(self, state: CognitiveState) -> str:
        return "Review the key uncertainties above"
    
    def _next_step_2(self, state: CognitiveState) -> str:
        return "Provide any missing information if available"
    
    def _next_step_3(self, state: CognitiveState) -> str:
        return "Approve or adjust my recommendation"
    
    def _identify_improvement_areas(self, 
                                   state: CognitiveState,
                                   outcome: Dict) -> List[str]:
        return [
            "Better uncertainty assessment",
            "Earlier help-seeking",
            "More alternative consideration"
        ]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about JARVIS's thinking patterns"""
        
        if not self.thinking_history:
            return {"tasks_analyzed": 0}
        
        avg_confidence = sum(t.confidence_score for t in self.thinking_history) / len(self.thinking_history)
        avg_depth = sum(t.reasoning_depth for t in self.thinking_history) / len(self.thinking_history)
        
        return {
            "tasks_analyzed": len(self.thinking_history),
            "average_confidence": avg_confidence,
            "average_reasoning_depth": avg_depth,
            "most_common_uncertainty": self._most_common(
                [u for t in self.thinking_history for u in t.uncertainty_areas]
            ),
            "most_common_gap": self._most_common(
                [g for t in self.thinking_history for g in t.knowledge_gaps]
            )
        }
    
    def _most_common(self, items: List[str]) -> Optional[str]:
        """Find most common item in list"""
        if not items:
            return None
        return max(set(items), key=items.count)
