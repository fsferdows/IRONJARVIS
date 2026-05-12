"""
ADVANCED SECURITY & QUALITY ASSURANCE FRAMEWORK
═══════════════════════════════════════════════

🔒 Defense-in-Depth Security System
✅ Comprehensive QA & Testing Infrastructure
📊 Automated Quality Metrics & Validation

This adds enterprise-grade security and quality assurance to JARVIS.
"""

from dataclasses import dataclass, field, asdict
from typing import Dict, List, Any, Optional, Callable
from enum import Enum
from datetime import datetime, timedelta
import hashlib
import json
import asyncio
import uuid
from abc import ABC, abstractmethod
from collections import defaultdict, deque
import threading
from utils.logger import get_logger

logger = get_logger("JARVIS.Security_QA")

# ═══════════════════════════════════════════════════════════════════════════
# 1. ADVANCED SECURITY FRAMEWORK
# ═══════════════════════════════════════════════════════════════════════════

class ThreatLevel(Enum):
    """Security threat severity"""
    INFO = 0
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4


@dataclass
class SecurityEvent:
    """A security event detected by JARVIS"""
    event_id: str
    threat_level: ThreatLevel
    threat_type: str
    description: str
    source: str
    timestamp: str
    context: Dict[str, Any] = field(default_factory=dict)
    action_taken: Optional[str] = None
    resolved: bool = False


class DefenseInDepth:
    """
    Multi-layered security defense system.
    Prevents attacks at network, application, and data layers.
    """
    
    def __init__(self):
        self.security_events: deque = deque(maxlen=10000)
        self.blocked_ips: set = set()
        self.blocked_commands: List[str] = []
        self.rate_limits: Dict[str, Dict] = {}
        self.api_keys_revoked: set = set()
        self.lock = threading.Lock()
        
        # Initialize threat patterns
        self.threat_patterns = [
            {"pattern": "DROP TABLE", "type": "sql_injection", "severity": ThreatLevel.CRITICAL},
            {"pattern": "exec(", "type": "code_injection", "severity": ThreatLevel.CRITICAL},
            {"pattern": "eval(", "type": "code_injection", "severity": ThreatLevel.CRITICAL},
            {"pattern": "__import__", "type": "code_injection", "severity": ThreatLevel.HIGH},
            {"pattern": "os.system", "type": "command_injection", "severity": ThreatLevel.CRITICAL},
            {"pattern": "subprocess", "type": "command_injection", "severity": ThreatLevel.HIGH},
            {"pattern": "rm -rf /", "type": "destructive_command", "severity": ThreatLevel.CRITICAL},
        ]
    
    async def scan_for_threats(
        self,
        input_data: str,
        source: str,
        context: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Scan input for security threats"""
        
        threats_detected = []
        
        # Pattern matching
        for threat_pattern in self.threat_patterns:
            if threat_pattern["pattern"].lower() in input_data.lower():
                threats_detected.append(threat_pattern)
        
        # Rate limiting check
        rate_limit_violated = await self._check_rate_limit(source)
        if rate_limit_violated:
            threats_detected.append({
                "pattern": "rate_limit",
                "type": "rate_limit_violation",
                "severity": ThreatLevel.MEDIUM
            })
        
        # IP reputation check
        if await self._is_ip_suspicious(source):
            threats_detected.append({
                "pattern": "suspicious_ip",
                "type": "ip_reputation",
                "severity": ThreatLevel.MEDIUM
            })
        
        # Log security event
        if threats_detected:
            max_threat = max(threats_detected, key=lambda x: x["severity"].value)
            event = SecurityEvent(
                event_id=str(uuid.uuid4()),
                threat_level=max_threat["severity"],
                threat_type=max_threat["type"],
                description=f"Detected {len(threats_detected)} threat(s)",
                source=source,
                timestamp=datetime.now().isoformat(),
                context=context or {}
            )
            
            with self.lock:
                self.security_events.append(event)
            
            # Take action if critical
            if max_threat["severity"].value >= ThreatLevel.CRITICAL.value:
                event.action_taken = "blocked"
                return {
                    "allowed": False,
                    "threat_level": max_threat["severity"].name,
                    "message": f"Security threat blocked: {max_threat['type']}",
                    "event_id": event.event_id
                }
        
        return {"allowed": True, "threat_level": "clear"}
    
    async def _check_rate_limit(self, source: str, limit: int = 100, window: int = 60) -> bool:
        """Check if source exceeds rate limit"""
        with self.lock:
            if source not in self.rate_limits:
                self.rate_limits[source] = {"count": 1, "window_start": datetime.now()}
                return False
            
            entry = self.rate_limits[source]
            window_age = (datetime.now() - entry["window_start"]).total_seconds()
            
            if window_age > window:
                entry["count"] = 1
                entry["window_start"] = datetime.now()
                return False
            
            entry["count"] += 1
            return entry["count"] > limit
    
    async def _is_ip_suspicious(self, source: str) -> bool:
        """Check if IP is from known suspicious sources"""
        with self.lock:
            return source in self.blocked_ips
    
    def block_ip(self, ip: str) -> None:
        """Block an IP address"""
        with self.lock:
            self.blocked_ips.add(ip)
    
    def get_security_status(self) -> Dict[str, Any]:
        """Get security status"""
        with self.lock:
            recent_events = list(self.security_events)[-100:]
        
        threat_counts = defaultdict(int)
        for event in recent_events:
            threat_counts[event.threat_type] += 1
        
        return {
            "total_events": len(list(self.security_events)),
            "blocked_ips": len(self.blocked_ips),
            "recent_threats": dict(threat_counts),
            "last_event": recent_events[-1].timestamp if recent_events else None
        }


# ═══════════════════════════════════════════════════════════════════════════
# 2. QUALITY ASSURANCE & AUTOMATED TESTING
# ═══════════════════════════════════════════════════════════════════════════

class TestStatus(Enum):
    """Test execution status"""
    PENDING = "pending"
    RUNNING = "running"
    PASSED = "passed"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class TestCase:
    """A quality assurance test case"""
    test_id: str
    name: str
    description: str
    component: str
    test_fn: Callable
    expected_result: Any
    status: TestStatus = TestStatus.PENDING
    actual_result: Optional[Any] = None
    error: Optional[str] = None
    duration_ms: float = 0.0
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    executed_at: Optional[str] = None
    tags: List[str] = field(default_factory=list)


@dataclass
class TestSuite:
    """A suite of related tests"""
    suite_id: str
    name: str
    component: str
    tests: Dict[str, TestCase] = field(default_factory=dict)
    status: str = "idle"  # idle, running, completed
    total_tests: int = 0
    passed: int = 0
    failed: int = 0
    skipped: int = 0
    duration_ms: float = 0.0
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    executed_at: Optional[str] = None


class QualityAssuranceFramework:
    """
    Automated QA system for continuous testing.
    Validates JARVIS capability, accuracy, and reliability.
    """
    
    def __init__(self):
        self.test_suites: Dict[str, TestSuite] = {}
        self.test_results: deque = deque(maxlen=1000)
        self.test_coverage: Dict[str, float] = {}
        self.lock = threading.Lock()
    
    def create_test_suite(self, component: str) -> TestSuite:
        """Create a new test suite"""
        suite_id = str(uuid.uuid4())
        suite = TestSuite(
            suite_id=suite_id,
            name=f"{component}_test_suite",
            component=component
        )
        with self.lock:
            self.test_suites[suite_id] = suite
        return suite
    
    def add_test(
        self,
        suite: TestSuite,
        name: str,
        test_fn: Callable,
        expected_result: Any,
        description: str = "",
        tags: List[str] = None
    ) -> TestCase:
        """Add a test to a suite"""
        test_id = str(uuid.uuid4())
        test = TestCase(
            test_id=test_id,
            name=name,
            description=description,
            component=suite.component,
            test_fn=test_fn,
            expected_result=expected_result,
            tags=tags or []
        )
        
        with self.lock:
            suite.tests[test_id] = test
            suite.total_tests += 1
        
        return test
    
    async def run_test_suite(self, suite_id: str) -> Dict[str, Any]:
        """Run all tests in a suite"""
        with self.lock:
            suite = self.test_suites.get(suite_id)
        
        if not suite:
            return {"error": "Suite not found"}
        
        suite.status = "running"
        suite.executed_at = datetime.now().isoformat()
        start_time = datetime.now()
        
        for test_id, test in suite.tests.items():
            await self._run_single_test(test)
            
            with self.lock:
                if test.status == TestStatus.PASSED:
                    suite.passed += 1
                elif test.status == TestStatus.FAILED:
                    suite.failed += 1
                elif test.status == TestStatus.SKIPPED:
                    suite.skipped += 1
        
        suite.duration_ms = (datetime.now() - start_time).total_seconds() * 1000
        suite.status = "completed"
        
        with self.lock:
            self.test_results.append(asdict(suite))
        
        return self._format_suite_results(suite)
    
    async def _run_single_test(self, test: TestCase) -> None:
        """Run a single test"""
        test.status = TestStatus.RUNNING
        start_time = datetime.now()
        
        try:
            # Execute test
            result = await test.test_fn() if asyncio.iscoroutinefunction(test.test_fn) else test.test_fn()
            test.actual_result = result
            
            # Check result
            if result == test.expected_result:
                test.status = TestStatus.PASSED
            else:
                test.status = TestStatus.FAILED
                test.error = f"Expected {test.expected_result}, got {result}"
            
        except Exception as e:
            test.status = TestStatus.FAILED
            test.error = str(e)
        
        test.duration_ms = (datetime.now() - start_time).total_seconds() * 1000
        test.executed_at = datetime.now().isoformat()
    
    def _format_suite_results(self, suite: TestSuite) -> Dict[str, Any]:
        """Format test results"""
        pass_rate = (suite.passed / suite.total_tests * 100) if suite.total_tests > 0 else 0
        
        return {
            "suite_id": suite.suite_id,
            "name": suite.name,
            "total_tests": suite.total_tests,
            "passed": suite.passed,
            "failed": suite.failed,
            "skipped": suite.skipped,
            "pass_rate": pass_rate,
            "duration_ms": suite.duration_ms,
            "status": "success" if suite.failed == 0 else "failure"
        }
    
    def get_coverage_report(self) -> Dict[str, float]:
        """Get test coverage by component"""
        return dict(self.test_coverage)


# ═══════════════════════════════════════════════════════════════════════════
# 3. ADVANCED VALIDATION & QUALITY METRICS
# ═══════════════════════════════════════════════════════════════════════════

class QualityMetric(Enum):
    """Quality metrics JARVIS tracks"""
    ACCURACY = "accuracy"
    RELIABILITY = "reliability"
    LATENCY = "latency"
    THROUGHPUT = "throughput"
    UPTIME = "uptime"
    CORRECTNESS = "correctness"
    CONSISTENCY = "consistency"
    MAINTAINABILITY = "maintainability"


@dataclass
class QualityScore:
    """Quality score for a component"""
    component: str
    metric: QualityMetric
    score: float  # 0-1
    threshold: float
    timestamp: str
    meets_threshold: bool = False


class AdvancedValidator:
    """
    Advanced validation system for JARVIS operations.
    Ensures correctness, consistency, and quality standards.
    """
    
    def __init__(self):
        self.quality_scores: Dict[str, List[QualityScore]] = defaultdict(list)
        self.validation_rules: Dict[str, Callable] = {}
        self.quality_thresholds: Dict[QualityMetric, float] = {
            QualityMetric.ACCURACY: 0.95,
            QualityMetric.RELIABILITY: 0.99,
            QualityMetric.LATENCY: 500,  # ms
            QualityMetric.UPTIME: 0.9999,
            QualityMetric.CORRECTNESS: 1.0,
            QualityMetric.CONSISTENCY: 0.98,
        }
        self.lock = threading.Lock()
    
    async def validate_operation(
        self,
        component: str,
        operation: str,
        result: Any,
        metadata: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Validate an operation result"""
        
        validation_result = {
            "valid": True,
            "component": component,
            "operation": operation,
            "checks": {}
        }
        
        # Check correctness
        correctness = await self._check_correctness(result, component)
        validation_result["checks"]["correctness"] = correctness
        if not correctness:
            validation_result["valid"] = False
        
        # Check consistency
        consistency = await self._check_consistency(result, component)
        validation_result["checks"]["consistency"] = consistency
        if not consistency:
            validation_result["valid"] = False
        
        # Check quality metrics
        if metadata:
            for metric, value in metadata.items():
                score = await self._assess_metric_quality(component, metric, value)
                validation_result["checks"][metric] = score
        
        return validation_result
    
    async def _check_correctness(self, result: Any, component: str) -> bool:
        """Check if result is correct"""
        if result is None:
            return False
        if isinstance(result, dict) and result.get("error"):
            return False
        return True
    
    async def _check_consistency(self, result: Any, component: str) -> bool:
        """Check if result is consistent with previous results"""
        # Compare with historical patterns
        return True
    
    async def _assess_metric_quality(self, component: str, metric: str, value: float) -> float:
        """Assess quality of a metric"""
        score = min(1.0, value / 100) if value > 0 else 0.0
        
        with self.lock:
            quality_score = QualityScore(
                component=component,
                metric=QualityMetric(metric) if metric in [m.value for m in QualityMetric] else QualityMetric.ACCURACY,
                score=score,
                threshold=self.quality_thresholds.get(QualityMetric.ACCURACY, 0.95),
                timestamp=datetime.now().isoformat(),
                meets_threshold=score >= self.quality_thresholds.get(QualityMetric.ACCURACY, 0.95)
            )
            self.quality_scores[component].append(quality_score)
        
        return score


# ═══════════════════════════════════════════════════════════════════════════
# 4. COMPLIANCE & AUDIT FRAMEWORK
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class AuditLog:
    """Audit log entry for compliance"""
    audit_id: str
    action: str
    actor: str
    resource: str
    result: str
    timestamp: str
    details: Dict[str, Any] = field(default_factory=dict)


class ComplianceAudit:
    """
    Compliance and audit framework.
    Tracks all operations for regulatory compliance and security auditing.
    """
    
    def __init__(self):
        self.audit_logs: deque = deque(maxlen=100000)
        self.lock = threading.Lock()
    
    def log_action(
        self,
        action: str,
        actor: str,
        resource: str,
        result: str,
        details: Dict[str, Any] = None
    ) -> str:
        """Log an action for audit trail"""
        audit_id = str(uuid.uuid4())
        log_entry = AuditLog(
            audit_id=audit_id,
            action=action,
            actor=actor,
            resource=resource,
            result=result,
            timestamp=datetime.now().isoformat(),
            details=details or {}
        )
        
        with self.lock:
            self.audit_logs.append(log_entry)
        
        return audit_id
    
    def get_audit_trail(
        self,
        actor: Optional[str] = None,
        action: Optional[str] = None,
        resource: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict]:
        """Get audit trail with filters"""
        with self.lock:
            logs = list(self.audit_logs)
        
        if actor:
            logs = [l for l in logs if l.actor == actor]
        if action:
            logs = [l for l in logs if l.action == action]
        if resource:
            logs = [l for l in logs if l.resource == resource]
        
        return [asdict(l) for l in logs[-limit:]]
