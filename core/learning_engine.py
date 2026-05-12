"""
Continuous Feedback & Learning Engine

Captures outcomes from agent actions and learns:
- Successful strategies
- Common failure patterns
- Performance improvements
- Emergent behaviors
- Optimization opportunities
"""

import json
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta
from enum import Enum
from collections import defaultdict
import statistics
import threading

from utils.logger import get_logger

logger = get_logger(__name__)


class OutcomeType(Enum):
    """Types of outcomes"""
    SUCCESS = "success"
    PARTIAL_SUCCESS = "partial_success"
    FAILURE = "failure"
    TIMEOUT = "timeout"
    ERROR = "error"


@dataclass
class ExecutionOutcome:
    """Represents the outcome of an agent execution"""
    execution_id: str
    agent_type: str
    task_name: str
    outcome_type: OutcomeType
    duration: float
    timestamp: datetime = field(default_factory=datetime.now)
    success_score: float = 0.0  # 0.0 to 1.0
    resource_usage: Dict[str, float] = field(default_factory=dict)
    error_message: Optional[str] = None
    feedback: Dict[str, Any] = field(default_factory=dict)
    learned_insights: List[str] = field(default_factory=list)
    impact_score: float = 0.0  # Impact on goal achievement


@dataclass
class StrategyPerformance:
    """Track performance of execution strategies"""
    strategy_name: str
    total_executions: int = 0
    successful_executions: int = 0
    avg_duration: float = 0.0
    avg_success_score: float = 0.0
    improvement_trend: float = 0.0  # -1 to +1
    last_used: Optional[datetime] = None


@dataclass
class AgentLearningProfile:
    """Learning profile for individual agents"""
    agent_type: str
    total_tasks: int = 0
    successful_tasks: int = 0
    failed_tasks: int = 0
    avg_execution_time: float = 0.0
    reliability_score: float = 0.5
    specialization_areas: Dict[str, float] = field(default_factory=dict)  # Task type -> success rate
    lessons_learned: List[str] = field(default_factory=list)
    improvement_opportunities: List[str] = field(default_factory=list)


class LearningEngine:
    """Core learning and optimization engine"""

    def __init__(self, history_size: int = 10000):
        self.execution_history: List[ExecutionOutcome] = []
        self.history_size = history_size
        self.agent_profiles: Dict[str, AgentLearningProfile] = {}
        self.strategy_performance: Dict[str, StrategyPerformance] = {}
        self.patterns: Dict[str, List[Any]] = defaultdict(list)
        self.lock = threading.RLock()
        self.last_optimization_time = datetime.now()
        self.optimization_interval = timedelta(minutes=5)

    def record_execution(self, outcome: ExecutionOutcome):
        """Record an execution outcome for learning"""
        with self.lock:
            self.execution_history.append(outcome)

            # Maintain history size
            if len(self.execution_history) > self.history_size:
                self.execution_history.pop(0)

            # Update agent profile
            self._update_agent_profile(outcome)

            # Extract patterns
            self._extract_patterns(outcome)

            logger.info(
                f"Recorded execution: {outcome.task_name} on {outcome.agent_type} - "
                f"Success: {outcome.success_score:.2%}"
            )

    def _update_agent_profile(self, outcome: ExecutionOutcome):
        """Update learning profile for agent"""
        agent_type = outcome.agent_type
        if agent_type not in self.agent_profiles:
            self.agent_profiles[agent_type] = AgentLearningProfile(agent_type=agent_type)

        profile = self.agent_profiles[agent_type]
        profile.total_tasks += 1

        if outcome.outcome_type == OutcomeType.SUCCESS:
            profile.successful_tasks += 1
        elif outcome.outcome_type == OutcomeType.FAILURE:
            profile.failed_tasks += 1

        # Update reliability score
        if profile.total_tasks > 0:
            profile.reliability_score = profile.successful_tasks / profile.total_tasks

        # Update execution time
        profile.avg_execution_time = (
            (profile.avg_execution_time * (profile.total_tasks - 1) + outcome.duration) /
            profile.total_tasks
        )

        # Track specialization
        task_type = outcome.task_name.split('_')[0]
        if task_type not in profile.specialization_areas:
            profile.specialization_areas[task_type] = 0.0

        profile.specialization_areas[task_type] = (
            (profile.specialization_areas[task_type] * (profile.total_tasks - 1) + outcome.success_score) /
            profile.total_tasks
        )

    def _extract_patterns(self, outcome: ExecutionOutcome):
        """Extract learnable patterns from execution"""
        # Pattern: Agent type + Task type
        key = f"{outcome.agent_type}:{outcome.task_name}"
        self.patterns[key].append({
            'outcome': outcome.outcome_type.value,
            'success_score': outcome.success_score,
            'duration': outcome.duration,
            'timestamp': outcome.timestamp.isoformat()
        })

        # Keep pattern history limited
        if len(self.patterns[key]) > 100:
            self.patterns[key].pop(0)

    def get_best_strategies(self, task_name: str, limit: int = 5) -> List[Tuple[str, float]]:
        """Get best performing strategies for a task"""
        task_patterns = {}

        with self.lock:
            # Analyze execution history
            for outcome in self.execution_history:
                if outcome.task_name == task_name:
                    key = f"{outcome.agent_type}:{task_name}"
                    if key not in task_patterns:
                        task_patterns[key] = {'score': 0.0, 'count': 0}

                    task_patterns[key]['score'] += outcome.success_score
                    task_patterns[key]['count'] += 1

        # Calculate average scores
        strategies = [
            (key, data['score'] / data['count'])
            for key, data in task_patterns.items()
        ]

        # Sort by success rate
        strategies.sort(key=lambda x: x[1], reverse=True)
        return strategies[:limit]

    def get_agent_insights(self, agent_type: str) -> Dict[str, Any]:
        """Get learning insights for an agent"""
        with self.lock:
            profile = self.agent_profiles.get(agent_type)
            if not profile:
                return {}

            insights = {
                'agent_type': agent_type,
                'total_tasks': profile.total_tasks,
                'successful_tasks': profile.successful_tasks,
                'failure_rate': (profile.failed_tasks / profile.total_tasks) if profile.total_tasks > 0 else 0,
                'reliability_score': profile.reliability_score,
                'avg_execution_time': profile.avg_execution_time,
                'specialization_areas': profile.specialization_areas,
                'lessons_learned': profile.lessons_learned,
                'improvement_opportunities': profile.improvement_opportunities
            }

            return insights

    def get_failure_analysis(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Analyze common failures and patterns"""
        failures = []

        with self.lock:
            for outcome in self.execution_history[-self.history_size:]:
                if outcome.outcome_type == OutcomeType.FAILURE:
                    failures.append({
                        'task': outcome.task_name,
                        'agent': outcome.agent_type,
                        'error': outcome.error_message,
                        'timestamp': outcome.timestamp.isoformat(),
                        'duration': outcome.duration
                    })

        # Group by error type
        error_groups = defaultdict(int)
        for failure in failures:
            error_groups[failure['error']] += 1

        return failures[-limit:]

    def identify_bottlenecks(self) -> List[Dict[str, Any]]:
        """Identify performance bottlenecks"""
        bottlenecks = []

        with self.lock:
            # Find slowest task types
            task_times = defaultdict(list)
            for outcome in self.execution_history:
                task_times[outcome.task_name].append(outcome.duration)

            for task_name, durations in task_times.items():
                if len(durations) > 5:
                    avg_time = statistics.mean(durations)
                    max_time = max(durations)
                    variance = statistics.variance(durations) if len(durations) > 1 else 0

                    if max_time > avg_time * 2:  # More than 2x average
                        bottlenecks.append({
                            'task': task_name,
                            'avg_duration': avg_time,
                            'max_duration': max_time,
                            'variance': variance,
                            'severity': 'high' if max_time > avg_time * 5 else 'medium'
                        })

        return sorted(bottlenecks, key=lambda x: x['max_duration'], reverse=True)

    def recommend_optimizations(self) -> List[str]:
        """Generate optimization recommendations"""
        recommendations = []

        with self.lock:
            # Analyze failure patterns
            failures = self.get_failure_analysis(limit=100)
            if failures:
                error_counts = defaultdict(int)
                for failure in failures:
                    error_counts[failure['error']] += 1

                most_common = max(error_counts.items(), key=lambda x: x[1])
                if most_common[1] > 3:
                    recommendations.append(
                        f"Address recurring error: {most_common[0]} (occurred {most_common[1]} times)"
                    )

            # Identify slow agents
            bottlenecks = self.identify_bottlenecks()
            for bottleneck in bottlenecks[:3]:
                recommendations.append(
                    f"Optimize {bottleneck['task']} task (avg: {bottleneck['avg_duration']:.2f}s, "
                    f"max: {bottleneck['max_duration']:.2f}s)"
                )

            # Agent-specific recommendations
            for agent_type, profile in self.agent_profiles.items():
                if profile.reliability_score < 0.7:
                    recommendations.append(
                        f"Improve {agent_type} reliability ({profile.reliability_score:.1%})"
                    )

                # Find weak areas
                weak_areas = [
                    task for task, score in profile.specialization_areas.items()
                    if score < 0.6
                ]
                if weak_areas:
                    recommendations.append(
                        f"Enhance {agent_type} for: {', '.join(weak_areas)}"
                    )

        return recommendations

    def learn_from_outcome(self, outcome: ExecutionOutcome) -> Dict[str, Any]:
        """Learn actionable insights from an outcome"""
        insights = {}

        # Success insights
        if outcome.outcome_type == OutcomeType.SUCCESS:
            insights['what_worked'] = [
                f"Agent {outcome.agent_type} successfully completed {outcome.task_name}",
                f"Execution time: {outcome.duration:.2f}s",
                f"Success score: {outcome.success_score:.2%}"
            ]

            # If exceptional performance, note it
            if outcome.success_score > 0.9:
                insights['exceptional'] = True

        # Failure insights
        elif outcome.outcome_type == OutcomeType.FAILURE:
            insights['what_failed'] = [
                f"Agent {outcome.agent_type} failed on {outcome.task_name}",
                f"Error: {outcome.error_message}"
            ]

            insights['recovery_suggestions'] = [
                "Try alternative agent",
                "Adjust task parameters",
                "Check resource availability"
            ]

        # General learning
        insights['learned_insights'] = outcome.learned_insights
        insights['impact_score'] = outcome.impact_score

        # Store in profile
        profile = self.agent_profiles.get(outcome.agent_type)
        if profile and insights.get('what_worked'):
            for insight in insights['what_worked']:
                if insight not in profile.lessons_learned:
                    profile.lessons_learned.append(insight)

        return insights

    def get_learning_summary(self) -> Dict[str, Any]:
        """Get comprehensive learning summary"""
        with self.lock:
            total_outcomes = len(self.execution_history)
            successful = sum(1 for o in self.execution_history if o.outcome_type == OutcomeType.SUCCESS)

            return {
                'total_executions': total_outcomes,
                'successful_executions': successful,
                'success_rate': successful / total_outcomes if total_outcomes > 0 else 0,
                'agent_profiles': {
                    agent_type: asdict(profile)
                    for agent_type, profile in self.agent_profiles.items()
                },
                'bottlenecks': self.identify_bottlenecks(),
                'recommendations': self.recommend_optimizations(),
                'top_failure_reasons': self._get_top_failures(limit=5)
            }

    def _get_top_failures(self, limit: int = 5) -> List[Tuple[str, int]]:
        """Get most common failure reasons"""
        error_counts = defaultdict(int)

        with self.lock:
            for outcome in self.execution_history:
                if outcome.outcome_type == OutcomeType.FAILURE and outcome.error_message:
                    error_counts[outcome.error_message] += 1

        return sorted(error_counts.items(), key=lambda x: x[1], reverse=True)[:limit]


# Singleton instance
_learning_engine = None


def get_learning_engine() -> LearningEngine:
    """Get or create singleton learning engine"""
    global _learning_engine
    if _learning_engine is None:
        _learning_engine = LearningEngine()
    return _learning_engine
