"""
JARVIS Continuous Learning Engine
==================================
Implements adaptive learning that evolves JARVIS's behavior over time.
Goes beyond simple preference storage — this engine analyzes interaction
patterns, detects behavioral shifts, generates optimization proposals,
and self-corrects failure patterns.

Learning Streams:
  1. Command Pattern Learner — learns frequent commands → builds shortcuts
  2. Error Pattern Learner — tracks failures → prevents recurrence
  3. Preference Adaptation — learns Boss preferences → adjusts defaults
  4. Performance Optimizer — tracks timing → optimizes execution
  5. Conversation Style Learner — adapts communication style
  6. Skill Gap Detector — identifies missing capabilities
"""

import json
import os
import time
import re
from collections import Counter, defaultdict
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from utils.logger import get_logger

logger = get_logger(__name__)


class InteractionRecord:
    """Represents a single interaction for learning analysis."""
    
    __slots__ = ['command', 'actions', 'success', 'duration_ms', 'emotion', 
                 'error', 'timestamp', 'domain', 'confidence', 'reward', 'penalty',
                 'strategy', 'feedback_type']
    
    def __init__(self, command: str, actions: List[str] = None, success: bool = True,
                 duration_ms: float = 0, emotion: str = 'neutral', error: str = '',
                 domain: str = 'general', confidence: float = 0.9, reward: float = 0.0,
                 penalty: float = 0.0, strategy: str = 'standard', feedback_type: str = None):
        self.command = command
        self.actions = actions or []
        self.success = success
        self.duration_ms = duration_ms
        self.emotion = emotion
        self.error = error
        self.timestamp = datetime.now().isoformat()
        self.domain = domain
        self.confidence = confidence
        self.reward = reward
        self.penalty = penalty
        self.strategy = strategy
        self.feedback_type = feedback_type # correction, praise, clarification, neutral
    
    def to_dict(self) -> dict:
        return {
            'command': self.command, 'actions': self.actions, 'success': self.success,
            'duration_ms': self.duration_ms, 'emotion': self.emotion, 'error': self.error,
            'timestamp': self.timestamp, 'domain': self.domain, 'confidence': self.confidence,
            'reward': self.reward, 'penalty': self.penalty, 'strategy': self.strategy,
            'feedback_type': self.feedback_type
        }
    
    @classmethod
    def from_dict(cls, d: dict) -> 'InteractionRecord':
        r = cls(d['command'], d.get('actions', []), d.get('success', True),
                d.get('duration_ms', 0), d.get('emotion', 'neutral'), d.get('error', ''),
                d.get('domain', 'general'), d.get('confidence', 0.9),
                d.get('reward', 0.0), d.get('penalty', 0.0), d.get('strategy', 'standard'),
                d.get('feedback_type', None))
        r.timestamp = d.get('timestamp', r.timestamp)
        return r


class LearnedPattern:
    """A pattern discovered through analysis."""
    
    def __init__(self, pattern_type: str, description: str, evidence: List[str] = None,
                 confidence: float = 0.5, action: str = '', priority: int = 0):
        self.pattern_type = pattern_type  # shortcut, error_prevention, preference, optimization, skill_gap
        self.description = description
        self.evidence = evidence or []
        self.confidence = confidence
        self.action = action
        self.priority = priority
        self.discovered_at = datetime.now().isoformat()
        self.applied = False
    
    def to_dict(self) -> dict:
        return {
            'pattern_type': self.pattern_type, 'description': self.description,
            'evidence': self.evidence[:5], 'confidence': self.confidence,
            'action': self.action, 'priority': self.priority,
            'discovered_at': self.discovered_at, 'applied': self.applied,
        }


class ContinuousLearner:
    """
    Advanced continuous learning engine for JARVIS.
    Analyzes patterns, optimizes performance, and self-improves.
    """
    
    MAX_RECORDS = 2000
    ANALYSIS_INTERVAL = 50  # Analyze every N interactions
    
    def __init__(self, data_dir: str = None, brain_ref=None):
        if data_dir is None:
            data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
        os.makedirs(data_dir, exist_ok=True)
        
        self.brain = brain_ref
        self.storage_path = os.path.join(data_dir, 'continuous_learning.json')
        self.patterns_path = os.path.join(data_dir, 'learned_patterns.json')
        
        self.records: List[InteractionRecord] = []
        self.patterns: List[LearnedPattern] = []
        self.command_shortcuts: Dict[str, str] = {}  # shorthand → full command
        self.error_memory: Dict[str, List[str]] = {}  # error_pattern → [solutions]
        self.diagnostic_trails: Dict[str, List[dict]] = {}  # error_key → history of fixes
        self.performance_baseline: Dict[str, float] = {}  # action_type → avg_duration
        self.preference_model: Dict[str, Any] = {}  # learned preferences
        self.learning_strategies: Dict[str, float] = {'active': 0.8, 'transfer': 0.5, 'meta': 0.3}
        self.meta_learning_rate = 0.01
        self.interaction_count = 0
        
        self._load()
        logger.info(f"✓ Continuous Learner initialized: {len(self.records)} records, {len(self.patterns)} patterns")
    
    def _load(self):
        """Load learning data from disk."""
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, 'r') as f:
                    data = json.load(f)
                self.records = [InteractionRecord.from_dict(d) for d in data.get('records', [])[-self.MAX_RECORDS:]]
                self.command_shortcuts = data.get('command_shortcuts', {})
                self.error_memory = data.get('error_memory', {})
                self.diagnostic_trails = data.get('diagnostic_trails', {})
                self.performance_baseline = data.get('performance_baseline', {})
                self.preference_model = data.get('preference_model', {})
                self.learning_strategies = data.get('learning_strategies', {'active': 0.8, 'transfer': 0.5, 'meta': 0.3})
                self.interaction_count = data.get('interaction_count', 0)
            except Exception as e:
                logger.warning(f"Failed to load learning data: {e}")
        
        if os.path.exists(self.patterns_path):
            try:
                with open(self.patterns_path, 'r') as f:
                    data = json.load(f)
                self.patterns = []
                for d in data:
                    try:
                        p = LearnedPattern(
                            pattern_type=d.get('pattern_type', 'unknown'),
                            description=d.get('description', ''),
                            evidence=d.get('evidence', []),
                            confidence=d.get('confidence', 0.5),
                            action=d.get('action', ''),
                            priority=d.get('priority', 0),
                        )
                        if 'discovered_at' in d:
                            p.discovered_at = d['discovered_at']
                        if 'applied' in d:
                            p.applied = d['applied']
                        self.patterns.append(p)
                    except Exception:
                        pass  # Skip corrupted patterns
            except Exception as e:
                logger.warning(f"Failed to load patterns: {e}")
    
    def _save(self):
        """Persist learning data."""
        try:
            data = {
                'records': [r.to_dict() for r in self.records[-self.MAX_RECORDS:]],
                'command_shortcuts': self.command_shortcuts,
                'error_memory': self.error_memory,
                'diagnostic_trails': self.diagnostic_trails,
                'performance_baseline': self.performance_baseline,
                'preference_model': self.preference_model,
                'learning_strategies': self.learning_strategies,
                'interaction_count': self.interaction_count,
                'last_saved': datetime.now().isoformat(),
            }
            with open(self.storage_path, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save learning data: {e}")
    
    def _save_patterns(self):
        """Persist discovered patterns."""
        try:
            with open(self.patterns_path, 'w') as f:
                json.dump([p.to_dict() for p in self.patterns[-100:]], f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save patterns: {e}")
    
    # ─── RECORDING ────────────────────────────────────────────────────
    
    def record(self, command: str, actions: List[str] = None, success: bool = True,
               duration_ms: float = 0, emotion: str = 'neutral', error: str = '',
               domain: str = 'general', confidence: float = 0.9, strategy: str = 'standard'):
        """Record an interaction for learning with advanced RL and diagnostic tracking."""
        
        # 1. Feedback Detection (Reinforcement Learning)
        reward = 1.0 if success else 0.0
        penalty = 0.0 if success else 1.0
        feedback_type = 'neutral'
        
        cmd_lower = command.lower()
        if any(w in cmd_lower for w in ['good job', 'perfect', 'exactly', 'thanks', 'correct']):
            reward += 2.0
            feedback_type = 'praise'
        elif any(w in cmd_lower for w in ['wrong', 'no', 'incorrect', 'not what i wanted', 'bad']):
            penalty += 2.0
            feedback_type = 'correction'
        elif '?' in command or any(w in cmd_lower for w in ['how', 'why', 'what is']):
            feedback_type = 'clarification'

        record = InteractionRecord(
            command, actions, success, duration_ms, emotion, error, 
            domain, confidence, reward, penalty, strategy, feedback_type
        )
        self.records.append(record)
        self.interaction_count += 1
        
        # 2. Strategy Adjustment (Meta-Learning)
        if feedback_type == 'praise':
            self.learning_strategies[strategy] = min(1.0, self.learning_strategies.get(strategy, 0.5) + self.meta_learning_rate)
        elif feedback_type == 'correction':
            self.learning_strategies[strategy] = max(0.0, self.learning_strategies.get(strategy, 0.5) - self.meta_learning_rate)

        # 3. Performance baseline update
        for action in (actions or []):
            if action in self.performance_baseline:
                self.performance_baseline[action] = 0.9 * self.performance_baseline[action] + 0.1 * duration_ms
            else:
                self.performance_baseline[action] = duration_ms
        
        # 4. Diagnostic Resolution (Diagnosis -> Resolution)
        if success and len(self.records) > 1:
            last_record = self.records[-2]
            if not last_record.success and last_record.error:
                error_key = self._normalize_error(last_record.error)
                if error_key not in self.diagnostic_trails:
                    self.diagnostic_trails[error_key] = []
                
                # "This command fixed that error"
                self.diagnostic_trails[error_key].append({
                    'fix_command': command,
                    'fix_actions': actions,
                    'last_failed_command': last_record.command,
                    'timestamp': datetime.now().isoformat()
                })
                logger.info(f"🧠 Learned resolution for error: {error_key[:50]}...")

        # 5. Error Pattern Recording
        if not success and error:
            error_key = self._normalize_error(error)
            if error_key not in self.error_memory:
                self.error_memory[error_key] = []
            self.error_memory[error_key].append(command)
        
        # Auto-analyze periodically
        if self.interaction_count % self.ANALYSIS_INTERVAL == 0:
            self.analyze_all()
        
        # Save periodically
        if self.interaction_count % 10 == 0:
            self._save()
    
    def _normalize_error(self, error: str) -> str:
        """Normalize error messages for pattern matching."""
        # Remove line numbers, memory addresses, and timestamps
        normalized = re.sub(r'line \d+', 'line N', error)
        normalized = re.sub(r'0x[0-9a-f]+', '0xADDR', normalized)
        normalized = re.sub(r'\d{4}-\d{2}-\d{2}', 'DATE', normalized)
        return normalized[:200]
    
    # ─── ANALYSIS ENGINES ─────────────────────────────────────────────
    
    def analyze_all(self) -> List[LearnedPattern]:
        """Run all analysis engines and return new patterns."""
        new_patterns = []
        new_patterns.extend(self._analyze_command_patterns())
        new_patterns.extend(self._analyze_error_patterns())
        new_patterns.extend(self._analyze_preferences())
        new_patterns.extend(self._analyze_performance())
        new_patterns.extend(self._detect_skill_gaps())
        new_patterns.extend(self._analyze_transfer_capabilities())
        new_patterns.extend(self._analyze_active_learning())
        
        self.patterns.extend(new_patterns)
        if new_patterns:
            self._save_patterns()
            logger.info(f"🧠 Continuous Learning: Discovered {len(new_patterns)} new patterns")
        
        return new_patterns

    def _analyze_transfer_capabilities(self) -> List[LearnedPattern]:
        """Transfer Learning: Identify success patterns that cross domains (Prompt 4)."""
        patterns = []
        domain_success = defaultdict(list)
        for r in self.records[-500:]:
            if r.success:
                domain_success[r.domain].append(r.command.lower())
        
        # Heuristic: If 'git' works in 'coding', maybe similar logic works in 'deployment'
        # This is a stub for real cross-domain intent alignment
        for domain, commands in domain_success.items():
            if len(commands) > 10:
                patterns.append(LearnedPattern(
                    pattern_type='transfer',
                    description=f"Strong success pattern in {domain} — can be utilized as a baseline for new tasks",
                    confidence=0.4,
                    priority=1
                ))
        return patterns

    def _analyze_active_learning(self) -> List[LearnedPattern]:
        """Active Learning: Did our questions/clarifications help? (Prompt 2)."""
        patterns = []
        # Look for clarification -> success sequence
        for i in range(1, len(self.records)):
            curr = self.records[i]
            prev = self.records[i-1]
            if prev.feedback_type == 'clarification' and curr.success:
                patterns.append(LearnedPattern(
                    pattern_type='active_learning',
                    description=f"Clarification for '{prev.command}' led to success. Active inquiry strategy prioritized.",
                    evidence=[prev.command, curr.command],
                    confidence=0.8,
                    priority=5
                ))
        return patterns
    
    def _analyze_command_patterns(self) -> List[LearnedPattern]:
        """Identify frequently repeated commands → suggest shortcuts."""
        patterns = []
        recent = self.records[-200:]
        
        # Count command frequencies (normalized)
        cmd_counts = Counter()
        for r in recent:
            normalized = r.command.lower().strip()
            if len(normalized) > 5:  # Skip trivially short commands
                cmd_counts[normalized] += 1
        
        # Commands repeated 5+ times → suggest shortcut
        for cmd, count in cmd_counts.most_common(10):
            if count >= 5 and cmd not in self.command_shortcuts.values():
                # Generate shortcut name
                words = cmd.split()[:3]
                shortcut = '_'.join(w[:4] for w in words)
                
                pattern = LearnedPattern(
                    pattern_type='shortcut',
                    description=f"Command '{cmd}' used {count} times — suggested shortcut: /{shortcut}",
                    evidence=[cmd],
                    confidence=min(1.0, count / 10),
                    action=f"Create shortcut /{shortcut} → '{cmd}'",
                    priority=count,
                )
                patterns.append(pattern)
                self.command_shortcuts[shortcut] = cmd
        
        return patterns
    
    def _analyze_error_patterns(self) -> List[LearnedPattern]:
        """Identify recurring errors → suggest preventive measures."""
        patterns = []
        
        recent_errors = [r for r in self.records[-100:] if not r.success]
        if len(recent_errors) < 3:
            return patterns
        
        # Group errors by normalized message
        error_groups = defaultdict(list)
        for r in recent_errors:
            key = self._normalize_error(r.error)
            error_groups[key].append(r)
        
        for error_key, records in error_groups.items():
            if len(records) >= 3:
                commands_involved = list(set(r.command for r in records))[:3]
                pattern = LearnedPattern(
                    pattern_type='error_prevention',
                    description=f"Recurring error ({len(records)}x): {error_key[:100]}",
                    evidence=commands_involved,
                    confidence=min(1.0, len(records) / 5),
                    action=f"Investigate and fix root cause of: {error_key[:80]}",
                    priority=len(records) * 2,
                )
                patterns.append(pattern)
        
        return patterns
    
    def _analyze_preferences(self) -> List[LearnedPattern]:
        """Learn user preferences from interaction patterns."""
        patterns = []
        recent = self.records[-200:]
        
        if len(recent) < 20:
            return patterns
        
        # Time-of-day preferences
        hour_counts = defaultdict(list)
        for r in recent:
            try:
                hour = datetime.fromisoformat(r.timestamp).hour
                hour_counts[hour].append(r.command)
            except Exception:
                pass
        
        # Detect peak usage hours
        if hour_counts:
            peak_hour = max(hour_counts, key=lambda h: len(hour_counts[h]))
            peak_count = len(hour_counts[peak_hour])
            
            if peak_count > 10 and 'peak_hour' not in self.preference_model:
                self.preference_model['peak_hour'] = peak_hour
                patterns.append(LearnedPattern(
                    pattern_type='preference',
                    description=f"Peak activity at {peak_hour}:00 ({peak_count} commands)",
                    confidence=0.7,
                    action=f"Optimize responsiveness around {peak_hour}:00",
                    priority=1,
                ))
        
        # App usage patterns
        app_mentions = Counter()
        for r in recent:
            for app in ['chrome', 'safari', 'vscode', 'terminal', 'slack', 'discord', 'telegram', 'spotify']:
                if app in r.command.lower():
                    app_mentions[app] += 1
        
        if app_mentions:
            top_apps = app_mentions.most_common(3)
            self.preference_model['favorite_apps'] = [a[0] for a in top_apps]
        
        return patterns
    
    def _analyze_performance(self) -> List[LearnedPattern]:
        """Identify slow operations → suggest optimizations."""
        patterns = []
        
        # Find actions that are consistently slow
        action_timings = defaultdict(list)
        for r in self.records[-200:]:
            for action in r.actions:
                if r.duration_ms > 0:
                    action_timings[action].append(r.duration_ms)
        
        for action, timings in action_timings.items():
            if len(timings) >= 5:
                avg = sum(timings) / len(timings)
                if avg > 5000:  # Slower than 5 seconds
                    patterns.append(LearnedPattern(
                        pattern_type='optimization',
                        description=f"Action '{action}' averages {avg:.0f}ms ({len(timings)} samples)",
                        confidence=0.6,
                        action=f"Optimize or cache results for '{action}'",
                        priority=int(avg / 1000),
                    ))
        
        return patterns
    
    def _detect_skill_gaps(self) -> List[LearnedPattern]:
        """Identify commands that consistently fail → missing skills."""
        patterns = []
        
        failed_commands = [r for r in self.records[-100:] if not r.success]
        if len(failed_commands) < 3:
            return patterns
        
        # Group by command similarity
        cmd_groups = defaultdict(int)
        for r in failed_commands:
            # Extract action intent
            words = r.command.lower().split()[:3]
            intent = ' '.join(words)
            cmd_groups[intent] += 1
        
        for intent, count in cmd_groups.items():
            if count >= 3:
                patterns.append(LearnedPattern(
                    pattern_type='skill_gap',
                    description=f"Repeated failures for '{intent}' ({count}x) — possible missing capability",
                    confidence=min(1.0, count / 5),
                    action=f"Consider developing skill for: {intent}",
                    priority=count * 3,
                ))
        
        return patterns
    
    # ─── QUERY INTERFACE ──────────────────────────────────────────────
    
    def get_shortcut(self, shortcut: str) -> Optional[str]:
        """Look up a learned shortcut."""
        return self.command_shortcuts.get(shortcut.strip('/'))
    
    def get_error_solutions(self, error: str) -> List[str]:
        """Get previously seen solutions for a similar error."""
        normalized = self._normalize_error(error)
        return self.error_memory.get(normalized, [])
    
    def get_context_for_prompt(self, command: str) -> str:
        """Get learning-enhanced context for LLM prompt injection (Prompt 3-5)."""
        parts = []
        
        # 1. Meta-Strategy (Prompt 5)
        # Select highest-performing strategy
        best_strategy = max(self.learning_strategies, key=self.learning_strategies.get)
        parts.append(f"META-STRATEGY: Prioritize {best_strategy} learning (confidence: {self.learning_strategies[best_strategy]:.2f})")

        # 2. Diagnostic Memory (Prompt 1-2)
        # If the current command might refer to a previous error
        cmd_words = set(command.lower().split())
        for error_key, trails in self.diagnostic_trails.items():
            error_words = set(error_key.lower().split())
            if cmd_words.intersection(error_words):
                # We mention this as a reminder: "last time you hit X, Y fixed it"
                latest_trail = trails[-1]
                parts.append(f"DIAGNOSTIC_MEMORY: Last time this happened, the fix was: {latest_trail['fix_command']}")
                break

        # 3. Relevant Patterns
        relevant = [p for p in self.patterns if p.confidence > 0.7 and not p.applied][:2]
        if relevant:
            parts.append("LEARNED INSIGHTS: " + "; ".join(p.description for p in relevant))
        
        # 4. Performance Context
        if self.preference_model.get('peak_hour'):
            current_hour = datetime.now().hour
            if abs(current_hour - self.preference_model['peak_hour']) <= 1:
                parts.append("Note: Boss is in peak productivity window")
        
        return " | ".join(parts) if parts else ""
    
    def get_learning_stats(self) -> Dict[str, Any]:
        """Get expanded learning engine statistics."""
        recent = self.records[-100:]
        success_rate = sum(1 for r in recent if r.success) / max(len(recent), 1)
        
        pattern_counts = Counter(p.pattern_type for p in self.patterns)
        
        return {
            'total_interactions': self.interaction_count,
            'recent_success_rate': round(success_rate, 2),
            'total_patterns': len(self.patterns),
            'pattern_breakdown': dict(pattern_counts),
            'shortcuts_learned': len(self.command_shortcuts),
            'error_patterns_known': len(self.error_memory),
            'diagnostic_trails_known': len(self.diagnostic_trails),
            'learning_strategies': self.learning_strategies,
            'performance_baselines': len(self.performance_baseline),
            'preferences_learned': len(self.preference_model),
        }
    
    def get_improvement_suggestions(self, limit: int = 5) -> List[Dict[str, Any]]:
        """Get top improvement suggestions based on learned patterns."""
        # Sort by priority descending, unapplied first
        suggestions = sorted(
            [p for p in self.patterns if not p.applied],
            key=lambda p: p.priority,
            reverse=True
        )[:limit]
        
        return [
            {
                'type': p.pattern_type,
                'description': p.description,
                'action': p.action,
                'confidence': p.confidence,
                'priority': p.priority,
            }
            for p in suggestions
        ]
