"""
JARVIS Human-AI Collaboration & Explainability Engine
=====================================================
Enables JARVIS to collaborate effectively with humans and explain
its decisions transparently. This module connects all advanced
intelligence subsystems (Knowledge Graph, Emotional Intelligence,
Ethical Framework, Continuous Learning) into a unified reasoning
pipeline.

Capabilities:
  1. Collaborative Goal Setting — work with Boss to define and refine goals
  2. Reasoning Trace — show step-by-step reasoning transparently
  3. Contextual Augmentation — inject relevant knowledge into every interaction
  4. Adaptive Communication — adjust style based on emotional context
  5. Proactive Insights — surface relevant knowledge/warnings automatically
  6. Multi-Modal Context — aggregate text, voice tone, and interaction signals
"""

import json
import time
from typing import Dict, List, Any, Optional
from datetime import datetime
from utils.logger import get_logger

logger = get_logger(__name__)


class ReasoningStep:
    """A single step in the explainable reasoning trace."""
    
    def __init__(self, phase: str, description: str, data: Any = None, duration_ms: float = 0):
        self.phase = phase          # parse, plan, knowledge, ethical, execute, verify
        self.description = description
        self.data = data
        self.duration_ms = duration_ms
        self.timestamp = time.time()
    
    def to_dict(self) -> dict:
        return {
            'phase': self.phase,
            'description': self.description,
            'data': str(self.data)[:200] if self.data else None,
            'duration_ms': round(self.duration_ms, 1),
        }


class ReasoningTrace:
    """Full reasoning trace for a single command/interaction."""
    
    def __init__(self, command: str):
        self.command = command
        self.steps: List[ReasoningStep] = []
        self.start_time = time.time()
        self.result: Optional[Dict] = None
    
    def add_step(self, phase: str, description: str, data: Any = None) -> 'ReasoningTrace':
        """Add a reasoning step (fluent API)."""
        elapsed = (time.time() - self.start_time) * 1000
        self.steps.append(ReasoningStep(phase, description, data, elapsed))
        return self
    
    def finalize(self, result: Dict) -> 'ReasoningTrace':
        """Finalize the trace with the result."""
        self.result = result
        self.add_step('complete', f"Finished in {(time.time() - self.start_time)*1000:.0f}ms")
        return self
    
    def to_explanation(self, verbose: bool = False) -> str:
        """Generate human-readable explanation of the reasoning."""
        lines = [f"Reasoning Trace for: \"{self.command}\""]
        
        for i, step in enumerate(self.steps, 1):
            if verbose or step.phase in ('parse', 'plan', 'ethical', 'verify', 'complete'):
                lines.append(f"  {i}. [{step.phase.upper()}] {step.description}")
                if verbose and step.data:
                    lines.append(f"     Data: {str(step.data)[:150]}")
        
        total_ms = (self.steps[-1].duration_ms if self.steps else 0)
        lines.append(f"  Total time: {total_ms:.0f}ms")
        
        return "\n".join(lines)
    
    def to_dict(self) -> dict:
        return {
            'command': self.command,
            'steps': [s.to_dict() for s in self.steps],
            'total_ms': round((time.time() - self.start_time) * 1000, 1),
        }


class CollaborationEngine:
    """
    Orchestrates human-AI collaboration and provides explainability.
    Acts as the connective tissue between all intelligence subsystems.
    """
    
    def __init__(self, knowledge_graph=None, emotional_intelligence=None, 
                 ethical_framework=None, continuous_learner=None):
        self.kg = knowledge_graph
        self.ei = emotional_intelligence
        self.ethics = ethical_framework
        self.learner = continuous_learner
        
        # Track active collaborative goals
        self.active_goals: List[Dict] = []
        self.trace_history: List[ReasoningTrace] = []
        self.max_trace_history = 50
        
        logger.info("✓ Collaboration Engine initialized — binding intelligence subsystems")
    
    # ─── AUGMENTED CONTEXT ────────────────────────────────────────────
    
    def build_augmented_context(self, command: str) -> str:
        """
        Build a comprehensive context string by querying all intelligence
        subsystems. This is injected into LLM prompts to enhance response quality.
        """
        context_parts = []
        
        # 1. Knowledge Graph context
        if self.kg:
            try:
                kg_context = self.kg.get_context_for_query(command, max_facts=3)
                if kg_context:
                    context_parts.append(kg_context)
            except Exception as e:
                logger.debug(f"KG context error: {e}")
        
        # 2. Emotional Intelligence context
        if self.ei:
            try:
                emotion = self.ei.detect_emotion(command)
                ei_context = self.ei.get_emotional_context_for_prompt()
                if ei_context:
                    context_parts.append(ei_context)
            except Exception as e:
                logger.debug(f"EI context error: {e}")
        
        # 3. Learning Engine context
        if self.learner:
            try:
                learn_context = self.learner.get_context_for_prompt(command)
                if learn_context:
                    context_parts.append(learn_context)
            except Exception as e:
                logger.debug(f"Learning context error: {e}")
        
        # 4. Ethical guardrails reminder (always present)
        if self.ethics:
            try:
                context_parts.append(self.ethics.get_collaboration_context())
            except Exception:
                pass
        
        # 5. Active goals context
        if self.active_goals:
            goals_str = "; ".join(g['description'] for g in self.active_goals[:3])
            context_parts.append(f"ACTIVE GOALS: {goals_str}")
        
        return "\n".join(context_parts) if context_parts else ""
    
    # ─── REASONING TRACE ──────────────────────────────────────────────
    
    def start_trace(self, command: str) -> ReasoningTrace:
        """Start a reasoning trace for a command."""
        trace = ReasoningTrace(command)
        trace.add_step('parse', f"Received command: \"{command}\"")
        return trace
    
    def finalize_trace(self, trace: ReasoningTrace, result: Dict) -> ReasoningTrace:
        """Finalize and store a reasoning trace."""
        trace.finalize(result)
        self.trace_history.append(trace)
        if len(self.trace_history) > self.max_trace_history:
            self.trace_history = self.trace_history[-self.max_trace_history:]
        return trace
    
    def get_last_explanation(self, verbose: bool = False) -> str:
        """Get the explanation for the last command."""
        if not self.trace_history:
            return "No reasoning trace available yet."
        return self.trace_history[-1].to_explanation(verbose)
    
    # ─── ETHICAL PRE-FLIGHT ───────────────────────────────────────────
    
    def ethical_preflight(self, actions: List[Dict], trace: ReasoningTrace = None) -> Dict[str, Any]:
        """
        Run ethical pre-flight checks on a planned set of actions.
        Returns approval status and any modifications needed.
        """
        if not self.ethics:
            return {'approved': True, 'actions': actions, 'warnings': []}
        
        approved_actions = []
        blocked_actions = []
        warnings = []
        
        for action in actions:
            action_type = action.get('type', 'unknown')
            params = action.get('params', {})
            
            assessment = self.ethics.assess_risk(action_type, params)
            
            if assessment['approved']:
                approved_actions.append(action)
                if trace:
                    trace.add_step('ethical', f"Action '{action_type}' approved ({assessment['risk_level']})")
            elif assessment.get('requires_confirmation'):
                approved_actions.append(action)
                warnings.append(f"Action '{action_type}' requires confirmation: {assessment['explanation']}")
                if trace:
                    trace.add_step('ethical', f"Action '{action_type}' needs confirmation ({assessment['risk_level']})")
            else:
                blocked_actions.append(action)
                warnings.append(f"Action '{action_type}' BLOCKED: {assessment['explanation']}")
                if trace:
                    trace.add_step('ethical', f"Action '{action_type}' BLOCKED: {assessment['explanation']}")
        
        return {
            'approved': len(blocked_actions) == 0,
            'actions': approved_actions,
            'blocked': blocked_actions,
            'warnings': warnings,
        }
    
    # ─── COLLABORATIVE GOALS ──────────────────────────────────────────
    
    def set_goal(self, description: str, priority: str = 'medium', deadline: str = None) -> Dict:
        """Set a collaborative goal that JARVIS and Boss work toward together."""
        goal = {
            'id': f"goal_{int(time.time())}",
            'description': description,
            'priority': priority,
            'deadline': deadline,
            'status': 'active',
            'progress': 0,
            'milestones': [],
            'created_at': datetime.now().isoformat(),
        }
        self.active_goals.append(goal)
        logger.info(f"🎯 New collaborative goal set: {description}")
        return goal
    
    def update_goal_progress(self, goal_id: str, progress: int, milestone: str = None) -> Optional[Dict]:
        """Update progress on a collaborative goal."""
        for goal in self.active_goals:
            if goal['id'] == goal_id:
                goal['progress'] = min(100, progress)
                if milestone:
                    goal['milestones'].append({
                        'description': milestone,
                        'timestamp': datetime.now().isoformat(),
                    })
                if progress >= 100:
                    goal['status'] = 'completed'
                    logger.info(f"🏆 Goal completed: {goal['description']}")
                return goal
        return None
    
    def get_active_goals(self) -> List[Dict]:
        """Get all active collaborative goals."""
        return [g for g in self.active_goals if g['status'] == 'active']
    
    # ─── PROACTIVE INSIGHTS ───────────────────────────────────────────
    
    def get_proactive_insights(self, command: str) -> List[Dict[str, str]]:
        """
        Generate proactive insights relevant to the current command.
        These are unsolicited but helpful observations.
        """
        insights = []
        
        # Knowledge-based insights
        if self.kg:
            try:
                results = self.kg.search(command, limit=2)
                for r in results:
                    if r['score'] > 1.5:
                        related = ', '.join(r.get('related', [])[:3])
                        if related:
                            insights.append({
                                'type': 'knowledge',
                                'message': f"Related knowledge: {r['entity']['name']} → {related}",
                            })
            except Exception:
                pass
        
        # Learning-based insights
        if self.learner:
            try:
                suggestions = self.learner.get_improvement_suggestions(limit=1)
                for s in suggestions:
                    if s['confidence'] > 0.7:
                        insights.append({
                            'type': 'learning',
                            'message': s['description'],
                        })
            except Exception:
                pass
        
        # Emotional insights
        if self.ei:
            try:
                trajectory = self.ei.get_mood_trajectory()
                if trajectory['trend'] == 'declining' and trajectory['stability'] < 0.5:
                    insights.append({
                        'type': 'emotional',
                        'message': "I've noticed increased stress signals. Would you like me to prioritize simpler tasks?",
                    })
            except Exception:
                pass
        
        return insights
    
    # ─── POST-ACTION LEARNING ─────────────────────────────────────────
    
    def post_action_learning(self, command: str, actions: List[str], success: bool,
                            duration_ms: float = 0, error: str = '', emotion: str = 'neutral'):
        """Record completed action for continuous learning."""
        if self.learner:
            self.learner.record(
                command=command,
                actions=actions,
                success=success,
                duration_ms=duration_ms,
                emotion=emotion,
                error=error,
            )
        
        # Feed knowledge graph with successful patterns
        if self.kg and success and actions:
            for action in actions:
                self.kg.add_relationship(command[:50], action, 'triggers', weight=0.5)
    
    # ─── EMPATHETIC WRAPPING ──────────────────────────────────────────
    
    def wrap_response_empathetically(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Wrap a response with empathetic adjustments based on emotional context.
        Modifies tone, adds empathetic prefix, adjusts verbosity.
        """
        if not self.ei:
            return response
        
        state = self.ei.current_state
        prefix = self.ei.get_empathetic_prefix(state)
        
        if prefix and response.get('message'):
            response['message'] = prefix + response['message']
        
        # Add emotional metadata
        response['_emotional_context'] = {
            'detected_emotion': state.primary,
            'confidence': state.confidence,
            'social_cues': state.social_cues,
        }
        
        return response
    
    # ─── STATUS & DIAGNOSTICS ─────────────────────────────────────────
    
    def get_intelligence_status(self) -> Dict[str, Any]:
        """Get status of all intelligence subsystems."""
        status = {
            'collaboration_engine': 'active',
            'active_goals': len(self.active_goals),
            'trace_history': len(self.trace_history),
        }
        
        if self.kg:
            status['knowledge_graph'] = self.kg.get_stats()
        if self.ei:
            status['emotional_intelligence'] = self.ei.get_boss_emotional_profile()
        if self.learner:
            status['continuous_learning'] = self.learner.get_learning_stats()
        if self.ethics:
            status['ethical_framework'] = 'active'
        
        return status
