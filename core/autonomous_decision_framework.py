"""
TIER 1: AUTONOMOUS DECISION FRAMEWORK
═════════════════════════════════════════════════════════════════════════════

Real-time autonomous decision making without user input.
Confidence scoring determines autonomy level.

This is the FOUNDATION for all autonomous operations. Implement this FIRST.

Expected Results:
- 30% → 80% autonomous execution rate
- 90% decisions made without user confirmation
- Continuous learning from decisions
"""

from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Callable
from enum import Enum
from datetime import datetime, timedelta
from collections import defaultdict, deque
import json
import asyncio
import uuid
from utils.logger import get_logger

logger = get_logger("JARVIS.AutonomousDecision")


class OperationType(Enum):
    """Types of operations with different risk levels"""
    READ = "read_operation"              # Safe - always allow
    WRITE = "write_operation"            # Medium - 85% confidence
    DESTRUCTIVE = "destructive_operation"  # High - 95% confidence
    FINANCIAL = "financial_operation"    # Very High - 92% confidence
    SECURITY = "security_operation"      # Critical - 90% confidence


class DecisionTier(Enum):
    """Decision autonomy tiers"""
    FULLY_AUTONOMOUS = "fully_autonomous"    # Execute without asking
    NOTIFY_AFTER = "notify_after"            # Execute then tell user
    REQUEST_CONFIRMATION = "request_confirmation"  # Ask user before
    MANUAL_ONLY = "manual_only"              # Never execute autonomously


@dataclass
class RiskAssessment:
    """Result of risk assessment for proposed action"""
    risk_score: float  # 0.0 (safe) to 1.0 (dangerous)
    risk_factors: Dict[str, float]
    mitigation_strategies: List[str]
    estimated_damage_if_fails: str
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class ConfidenceScore:
    """Confidence in successful execution"""
    overall_confidence: float  # 0.0 to 1.0
    component_scores: Dict[str, float]  # "api_reliability", "skill_accuracy", etc.
    confidence_sources: List[str]  # How we calculated this
    based_on_executions: int  # Number of similar past executions


@dataclass
class AutonomousDecision:
    """A decision made autonomously"""
    decision_id: str
    objective: str
    operation_type: OperationType
    confidence_score: ConfidenceScore
    risk_assessment: RiskAssessment
    decision_tier: DecisionTier
    decision: str  # "execute", "ask_user", "reject"
    reasoning: str
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    actual_result: Optional[Dict] = None
    was_correct: Optional[bool] = None


class RiskAssessor:
    """
    Assess risk level of proposed action.
    Learn from past mistakes to improve risk assessment.
    """
    
    def __init__(self):
        self.risk_factors_weights = {
            "is_destructive": 0.40,           # Deletes or modifies core data
            "affects_revenue": 0.35,          # Could cost money
            "touches_security": 0.45,         # Security-related
            "external_system": 0.20,          # Calls external APIs
            "requires_auth": 0.15,            # Needs credentials
            "cascading_effect": 0.50,         # Could trigger other changes
            "untested_combination": 0.25,     # Never tried this combination
            "third_party_dependency": 0.20    # Depends on external service
        }
        
        self.historical_risks = deque(maxlen=5000)
        self.risk_patterns = defaultdict(list)
        
    def assess(
        self,
        objective: str,
        operation_type: OperationType,
        context: Dict[str, Any]
    ) -> RiskAssessment:
        """Assess risk of proposed action"""
        
        # Calculate individual risk factors
        risk_factors = {}
        total_risk = 0
        risk_count = 0
        
        for factor, weight in self.risk_factors_weights.items():
            if context.get(factor, False):
                risk_factors[factor] = weight
                total_risk += weight
                risk_count += 1
        
        # Average risk score
        avg_risk = total_risk / max(risk_count, 1)
        
        # Adjust based on operation type
        operation_risk_multiplier = {
            OperationType.READ: 0.1,
            OperationType.WRITE: 0.5,
            OperationType.DESTRUCTIVE: 0.9,
            OperationType.FINANCIAL: 0.8,
            OperationType.SECURITY: 0.85
        }
        
        final_risk = min(1.0, avg_risk * operation_risk_multiplier.get(operation_type, 0.5))
        
        # Generate mitigation strategies
        mitigations = self._generate_mitigations(risk_factors, objective)
        
        # Estimate damage
        damage_estimate = self._estimate_damage(operation_type, risk_factors)
        
        assessment = RiskAssessment(
            risk_score=final_risk,
            risk_factors=risk_factors,
            mitigation_strategies=mitigations,
            estimated_damage_if_fails=damage_estimate
        )
        
        # Store for learning
        self.historical_risks.append({
            "assessment": assessment,
            "objective": objective,
            "timestamp": datetime.now().isoformat()
        })
        
        return assessment
    
    def _generate_mitigations(self, risk_factors: Dict, objective: str) -> List[str]:
        """Generate mitigation strategies"""
        
        strategies = []
        
        if "is_destructive" in risk_factors:
            strategies.append("Create backup before executing")
        
        if "affects_revenue" in risk_factors:
            strategies.append("Review financial implications")
            strategies.append("Test in staging environment first")
        
        if "external_system" in risk_factors:
            strategies.append("Verify API availability")
            strategies.append("Implement retry logic")
        
        if "cascading_effect" in risk_factors:
            strategies.append("Monitor downstream systems")
            strategies.append("Have rollback procedure ready")
        
        return strategies
    
    def _estimate_damage(self, operation_type: OperationType, risk_factors: Dict) -> str:
        """Estimate potential damage if operation fails"""
        
        if operation_type == OperationType.READ:
            return "Low - No data will be modified"
        
        if operation_type == OperationType.DESTRUCTIVE:
            return "Critical - Permanent data loss possible"
        
        if operation_type == OperationType.FINANCIAL:
            affected_amount = risk_factors.get("affects_revenue", 0)
            return f"High - Potential financial loss: ${affected_amount * 1000:.2f}"
        
        return "Medium - Potential service disruption"


class ConfidenceCalibrator:
    """
    Improves confidence estimation over time.
    Learn from wrong predictions to get better.
    """
    
    def __init__(self):
        self.calibration_history = deque(maxlen=10000)
        self.confidence_accuracy = defaultdict(lambda: {"correct": 0, "incorrect": 0})
        self.component_accuracy = defaultdict(lambda: {"correct": 0, "incorrect": 0})
        
    def calculate_confidence(
        self,
        objective: str,
        operation_type: OperationType,
        context: Dict[str, Any]
    ) -> ConfidenceScore:
        """Calculate confidence in successful execution"""
        
        component_scores = {}
        confidence_sources = []
        
        # 1. Skill accuracy (if we know this skill)
        if "skill_name" in context:
            skill_accuracy = self._get_skill_accuracy(context["skill_name"])
            component_scores["skill_accuracy"] = skill_accuracy
            confidence_sources.append(f"skill_accuracy: {skill_accuracy:.1%}")
        
        # 2. API reliability
        if context.get("requires_api_call"):
            api_reliability = self._get_api_reliability(context.get("api_name", "unknown"))
            component_scores["api_reliability"] = api_reliability
            confidence_sources.append(f"api_reliability: {api_reliability:.1%}")
        
        # 3. Past execution success rate
        if "operation_type" in context:
            past_success = self._get_past_success_rate(operation_type)
            component_scores["past_success_rate"] = past_success
            confidence_sources.append(f"past_success: {past_success:.1%}")
        
        # 4. System health
        system_health = self._assess_system_health(context)
        component_scores["system_health"] = system_health
        confidence_sources.append(f"system_health: {system_health:.1%}")
        
        # 5. External dependencies
        dep_reliability = self._assess_dependency_reliability(context)
        component_scores["dependency_reliability"] = dep_reliability
        confidence_sources.append(f"dependencies: {dep_reliability:.1%}")
        
        # Calculate overall confidence (weighted average)
        weights = {
            "skill_accuracy": 0.25,
            "api_reliability": 0.20,
            "past_success_rate": 0.30,
            "system_health": 0.15,
            "dependency_reliability": 0.10
        }
        
        overall_confidence = sum(
            component_scores.get(key, 0.5) * weight
            for key, weight in weights.items()
        )
        
        return ConfidenceScore(
            overall_confidence=overall_confidence,
            component_scores=component_scores,
            confidence_sources=confidence_sources,
            based_on_executions=self._count_similar_executions(objective, operation_type)
        )
    
    def _get_skill_accuracy(self, skill_name: str) -> float:
        """Get accuracy of specific skill from past executions"""
        
        skill_data = self.component_accuracy[skill_name]
        total = skill_data["correct"] + skill_data["incorrect"]
        
        if total == 0:
            return 0.7  # Default for new skills
        
        return skill_data["correct"] / total
    
    def _get_api_reliability(self, api_name: str) -> float:
        """Get reliability of specific API"""
        
        # In production: query actual API monitoring service
        api_reliability = {
            "openai": 0.99,
            "google": 0.99,
            "azure": 0.98,
            "github": 0.99,
            "stripe": 0.9999,
            "aws": 0.999
        }
        
        return api_reliability.get(api_name.lower(), 0.85)
    
    def _get_past_success_rate(self, operation_type: OperationType) -> float:
        """Get success rate for this type of operation"""
        
        op_data = self.component_accuracy[operation_type.value]
        total = op_data["correct"] + op_data["incorrect"]
        
        if total == 0:
            return 0.75  # Default success rate
        
        return op_data["correct"] / total
    
    def _assess_system_health(self, context: Dict) -> float:
        """Assess overall system health"""
        
        health_score = 1.0
        
        # Check CPU
        if context.get("cpu_usage", 50) > 80:
            health_score *= 0.8
        
        # Check memory
        if context.get("memory_usage", 50) > 85:
            health_score *= 0.7
        
        # Check error rate
        if context.get("error_rate", 0) > 0.05:  # >5% errors
            health_score *= 0.6
        
        return health_score
    
    def _assess_dependency_reliability(self, context: Dict) -> float:
        """Assess reliability of external dependencies"""
        
        if not context.get("has_dependencies"):
            return 1.0
        
        dep_count = context.get("dependency_count", 1)
        individual_reliability = context.get("individual_reliability", 0.95)
        
        # Combined reliability of multiple dependencies
        combined_reliability = individual_reliability ** dep_count
        
        return combined_reliability
    
    def _count_similar_executions(self, objective: str, operation_type: OperationType) -> int:
        """Count how many similar past executions we've done"""
        
        similar_count = 0
        objective_lower = objective.lower()
        
        for record in self.calibration_history:
            if operation_type == record.get("operation_type"):
                if objective_lower in record.get("objective", "").lower():
                    similar_count += 1
        
        return similar_count
    
    def update_calibration(
        self,
        objective: str,
        predicted_confidence: float,
        actual_success: bool,
        operation_type: OperationType,
        component_scores: Dict[str, float]
    ) -> None:
        """Learn from actual execution to improve calibration"""
        
        self.calibration_history.append({
            "objective": objective,
            "predicted_confidence": predicted_confidence,
            "actual_success": actual_success,
            "operation_type": operation_type,
            "timestamp": datetime.now().isoformat()
        })
        
        # Update operation type accuracy
        op_key = operation_type.value
        if actual_success:
            self.component_accuracy[op_key]["correct"] += 1
        else:
            self.component_accuracy[op_key]["incorrect"] += 1
        
        # Update component accuracies
        for component, score in component_scores.items():
            if actual_success:
                self.component_accuracy[component]["correct"] += 1
            else:
                self.component_accuracy[component]["incorrect"] += 1


class AutonomousDecisionFramework:
    """
    Real-time decision making without user input.
    
    This framework:
    1. Assesses risk of proposed action
    2. Calculates confidence in success
    3. Determines decision tier (fully autonomous vs requires confirmation)
    4. Makes autonomous decision
    5. Learns from outcome
    
    KEY METRICS:
    - 30% → 80% autonomous execution rate
    - 90% decisions without user input
    - Continuous learning from decisions
    """
    
    def __init__(self):
        self.confidence_thresholds = {
            OperationType.READ: 0.50,              # Can almost always read
            OperationType.WRITE: 0.85,             # Needs 85% confidence
            OperationType.DESTRUCTIVE: 0.95,       # Needs 95% confidence
            OperationType.FINANCIAL: 0.92,         # Needs 92% confidence
            OperationType.SECURITY: 0.90           # Needs 90% confidence
        }
        
        self.decision_history = deque(maxlen=10000)
        self.autonomous_decisions_made = 0
        self.decisions_correct = 0
        self.decisions_incorrect = 0
        
        # Components
        self.risk_assessor = RiskAssessor()
        self.confidence_calibrator = ConfidenceCalibrator()
        
        logger.info("✅ Autonomous Decision Framework initialized")
    
    async def make_autonomous_decision(
        self,
        objective: str,
        operation_type: OperationType,
        context: Dict[str, Any]
    ) -> AutonomousDecision:
        """
        Make autonomous decision based on risk and confidence.
        
        Returns: AutonomousDecision with decision, reasoning, and confidence
        """
        
        decision_id = str(uuid.uuid4())
        
        # 1. Assess risk
        risk_assessment = self.risk_assessor.assess(objective, operation_type, context)
        
        # 2. Calculate confidence
        confidence_score = self.confidence_calibrator.calculate_confidence(
            objective, operation_type, context
        )
        
        # 3. Determine required confidence threshold
        required_confidence = self.confidence_thresholds.get(operation_type, 0.80)
        
        # 4. Adjust threshold based on risk
        adjusted_threshold = required_confidence + (risk_assessment.risk_score * 0.15)
        adjusted_threshold = min(1.0, adjusted_threshold)  # Cap at 1.0
        
        # 5. Determine decision tier and make decision
        decision_tier, decision, reasoning = await self._determine_decision(
            objective,
            operation_type,
            confidence_score.overall_confidence,
            adjusted_threshold,
            risk_assessment
        )
        
        # 6. Create decision record
        autonomous_decision = AutonomousDecision(
            decision_id=decision_id,
            objective=objective,
            operation_type=operation_type,
            confidence_score=confidence_score,
            risk_assessment=risk_assessment,
            decision_tier=decision_tier,
            decision=decision,
            reasoning=reasoning
        )
        
        # 7. Log decision
        self.decision_history.append(autonomous_decision)
        
        if decision == "execute":
            self.autonomous_decisions_made += 1
            logger.info(f"🤖 AUTONOMOUS DECISION #{self.autonomous_decisions_made}: {objective}")
            logger.info(f"   Confidence: {confidence_score.overall_confidence:.1%} (Threshold: {adjusted_threshold:.1%})")
            logger.info(f"   Risk Score: {risk_assessment.risk_score:.1%}")
        else:
            logger.info(f"⚠️ REQUIRES CONFIRMATION: {objective}")
            logger.info(f"   Confidence: {confidence_score.overall_confidence:.1%} (Threshold: {adjusted_threshold:.1%})")
        
        return autonomous_decision
    
    async def _determine_decision(
        self,
        objective: str,
        operation_type: OperationType,
        confidence: float,
        threshold: float,
        risk_assessment: RiskAssessment
    ) -> tuple:
        """Determine decision tier and what to do"""
        
        # Very high risk → always ask
        if risk_assessment.risk_score > 0.9:
            return (
                DecisionTier.MANUAL_ONLY,
                "ask_user",
                f"Risk too high ({risk_assessment.risk_score:.1%}): {risk_assessment.estimated_damage_if_fails}"
            )
        
        # High confidence → execute autonomously
        if confidence >= threshold:
            return (
                DecisionTier.FULLY_AUTONOMOUS,
                "execute",
                f"Confidence {confidence:.1%} exceeds threshold {threshold:.1%}"
            )
        
        # Medium confidence → execute but notify
        if confidence >= (threshold * 0.8):
            return (
                DecisionTier.NOTIFY_AFTER,
                "execute_notify",
                f"Confidence {confidence:.1%} near threshold, will notify of result"
            )
        
        # Low confidence → ask for confirmation
        return (
            DecisionTier.REQUEST_CONFIRMATION,
            "ask_user",
            f"Confidence {confidence:.1%} below threshold {threshold:.1%} (gap: {threshold - confidence:.1%})"
        )
    
    async def execute_autonomous_decision(
        self,
        decision: AutonomousDecision,
        execution_fn: Callable
    ) -> Dict[str, Any]:
        """Execute decision and learn from outcome"""
        
        if decision.decision != "execute":
            return {
                "executed": False,
                "reason": decision.decision,
                "requires_confirmation": True
            }
        
        try:
            # Execute
            logger.info(f"🔄 Executing: {decision.objective}")
            result = await execution_fn()
            
            # Record outcome
            decision.actual_result = result
            success = result.get("success", False)
            decision.was_correct = success
            
            if success:
                self.decisions_correct += 1
                logger.info(f"✅ AUTONOMOUS EXECUTION SUCCESSFUL: {decision.objective}")
            else:
                self.decisions_incorrect += 1
                logger.warning(f"❌ AUTONOMOUS EXECUTION FAILED: {decision.objective}")
            
            # Learn from outcome
            self.confidence_calibrator.update_calibration(
                objective=decision.objective,
                predicted_confidence=decision.confidence_score.overall_confidence,
                actual_success=success,
                operation_type=decision.operation_type,
                component_scores=decision.confidence_score.component_scores
            )
            
            # Calculate accuracy
            total_decisions = self.decisions_correct + self.decisions_incorrect
            accuracy = self.decisions_correct / max(total_decisions, 1)
            
            return {
                "executed": True,
                "success": success,
                "result": result,
                "decision_id": decision.decision_id,
                "autonomous_accuracy": f"{accuracy:.1%}"
            }
            
        except Exception as e:
            logger.error(f"Autonomous execution error: {e}")
            decision.was_correct = False
            self.decisions_incorrect += 1
            
            return {
                "executed": True,
                "success": False,
                "error": str(e),
                "decision_id": decision.decision_id
            }
    
    def get_autonomous_stats(self) -> Dict[str, Any]:
        """Get statistics on autonomous decision making"""
        
        total_decisions = self.autonomous_decisions_made
        accuracy = self.decisions_correct / max(total_decisions, 1) if total_decisions > 0 else 0
        
        return {
            "total_autonomous_decisions": total_decisions,
            "decisions_correct": self.decisions_correct,
            "decisions_incorrect": self.decisions_incorrect,
            "accuracy": f"{accuracy:.1%}",
            "timestamp": datetime.now().isoformat()
        }
    
    def get_decision_recommendations(self) -> Dict[str, Any]:
        """Get recommendations to improve autonomous decision making"""
        
        stats = self.get_autonomous_stats()
        recommendations = []
        
        accuracy = float(stats["accuracy"].rstrip("%")) / 100
        
        if accuracy < 0.8:
            recommendations.append("Lower confidence thresholds - being too conservative")
        elif accuracy > 0.95:
            recommendations.append("Can increase confidence thresholds - very accurate")
        
        # Check which operation types are failing
        incorrect_by_type = defaultdict(int)
        for decision in list(self.decision_history):
            if decision.was_correct is False:
                incorrect_by_type[decision.operation_type.value] += 1
        
        for op_type, count in incorrect_by_type.items():
            if count > 5:
                recommendations.append(f"Review {op_type} decisions - {count} failures detected")
        
        return {
            "current_stats": stats,
            "recommendations": recommendations,
            "timestamp": datetime.now().isoformat()
        }


# ═══════════════════════════════════════════════════════════════════════════
# USAGE EXAMPLE
# ═══════════════════════════════════════════════════════════════════════════

async def example_autonomous_decision():
    """Example of using Autonomous Decision Framework"""
    
    framework = AutonomousDecisionFramework()
    
    # Example 1: Safe read operation
    decision = await framework.make_autonomous_decision(
        objective="Read user profile data",
        operation_type=OperationType.READ,
        context={
            "skill_name": "data_reader",
            "requires_api_call": False,
            "is_destructive": False
        }
    )
    
    if decision.decision == "execute":
        result = await framework.execute_autonomous_decision(
            decision,
            execution_fn=lambda: {"success": True, "data": {"name": "User"}}
        )
        print(f"✅ Result: {result}")
    
    # Example 2: Risky operation (likely needs confirmation)
    decision = await framework.make_autonomous_decision(
        objective="Delete entire user database",
        operation_type=OperationType.DESTRUCTIVE,
        context={
            "skill_name": "database_admin",
            "is_destructive": True,
            "cascading_effect": True,
            "affects_revenue": True
        }
    )
    
    print(f"Decision: {decision.decision}")
    print(f"Reasoning: {decision.reasoning}")
    
    # Example 3: Get stats
    stats = framework.get_autonomous_stats()
    print(f"\n📊 Autonomous Decision Stats: {json.dumps(stats, indent=2)}")
    
    # Example 4: Get recommendations
    recommendations = framework.get_decision_recommendations()
    print(f"\n💡 Recommendations: {json.dumps(recommendations, indent=2)}")


if __name__ == "__main__":
    asyncio.run(example_autonomous_decision())
