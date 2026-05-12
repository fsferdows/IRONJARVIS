"""
ENTERPRISE JARVIS MONITORING DASHBOARD & ANALYTICS
═════════════════════════════════════════════════════════════════════════════

📊 Real-Time Enterprise Monitoring

Provides comprehensive visibility into JARVIS autonomy, skills, decisions,
resources, risks, and operational health.

Creator: Fs Ferdows
"""

from dataclasses import dataclass, asdict
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from collections import defaultdict, deque
import asyncio
import json

# ═════════════════════════════════════════════════════════════════════════════
# MONITORING & ANALYTICS
# ═════════════════════════════════════════════════════════════════════════════

class EnterpriseMonitoringDashboard:
    """
    Real-time monitoring dashboard for enterprise JARVIS operations.
    Tracks autonomy, decisions, risks, resources, and performance.
    """
    
    def __init__(self, trainer, autonomous_agent, enterprise_system):
        self.trainer = trainer
        self.autonomous_agent = autonomous_agent
        self.enterprise_system = enterprise_system
        
        self.metrics_history: deque = deque(maxlen=10000)
        self.alerts: deque = deque(maxlen=1000)
        self.lock = __import__('threading').Lock()
    
    async def generate_dashboard(self) -> Dict[str, Any]:
        """Generate comprehensive enterprise dashboard"""
        
        with self.lock:
            timestamp = datetime.now().isoformat()
        
        # Collect all metrics
        dashboard = {
            "timestamp": timestamp,
            "autonomy_section": await self._get_autonomy_metrics(),
            "skills_section": await self._get_skills_metrics(),
            "decisions_section": await self._get_decisions_metrics(),
            "operations_section": await self._get_operations_metrics(),
            "resources_section": await self._get_resources_metrics(),
            "risks_section": await self._get_risks_metrics(),
            "health_section": await self._get_health_metrics(),
            "summary": await self._get_summary()
        }
        
        return dashboard
    
    async def _get_autonomy_metrics(self) -> Dict[str, Any]:
        """Autonomy metrics section"""
        status = self.trainer.get_training_status()
        
        return {
            "title": "🤖 AUTONOMY METRICS",
            "autonomy_readiness": f"{status['autonomy_readiness']:.1%}",
            "training_duration_hours": f"{status['training_duration']:.1f}h",
            "status": "🟢 READY" if status['autonomy_readiness'] >= 0.75 else "🟡 TRAINING",
            "current_level": "AUTONOMOUS" if status['autonomy_readiness'] >= 0.75 else "SEMI-AUTONOMOUS",
            "can_deploy": status['ready_for_enterprise_deployment'],
            
            "readiness_breakdown": {
                "skill_mastery": status['autonomy_readiness'] * 0.6,
                "decision_quality": status['autonomy_readiness'] * 0.4
            }
        }
    
    async def _get_skills_metrics(self) -> Dict[str, Any]:
        """Skills mastery metrics"""
        domain_mastery = self.trainer.skill_acquisition.get_domain_mastery()
        
        skills_by_level = defaultdict(int)
        total_skills = 0
        
        for skill_id, skill in self.trainer.skill_acquisition.skills.items():
            skills_by_level[skill.level.name] += 1
            total_skills += 1
        
        return {
            "title": "📚 SKILL MASTERY",
            "total_skills": total_skills,
            "by_level": dict(skills_by_level),
            "domains": {
                domain: {
                    "mastery": f"{mastery['progress']:.0%}",
                    "skills": mastery['skills_count'],
                    "experts": mastery['expert_count']
                }
                for domain, mastery in domain_mastery.items()
            },
            "bottlenecks": [
                domain for domain, mastery in domain_mastery.items()
                if mastery['progress'] < 0.70
            ]
        }
    
    async def _get_decisions_metrics(self) -> Dict[str, Any]:
        """Autonomous decision metrics"""
        quality = self.trainer.decision_engine.get_decision_quality_metrics()
        
        return {
            "title": "🎯 DECISION QUALITY",
            "total_decisions": quality.get('total_decisions', 0),
            "average_confidence": f"{quality.get('average_confidence', 0):.1%}",
            "outcome_quality": f"{quality.get('average_outcome_quality', 0):.1%}",
            "decision_accuracy": "🟢 EXCELLENT" if quality.get('average_outcome_quality', 0) >= 0.90 else "🟡 GOOD",
            "by_context": quality.get('by_context', {})
        }
    
    async def _get_operations_metrics(self) -> Dict[str, Any]:
        """Operational metrics"""
        performance = self.enterprise_system.performance_monitor.get_system_health()
        
        return {
            "title": "⚙️ OPERATIONS",
            "uptime_minutes": f"{performance['uptime_minutes']:.1f}",
            "total_operations": performance['total_operations'],
            "error_rate": f"{performance['error_rate_percent']:.2f}%",
            "operational_health": "🟢 EXCELLENT" if performance['error_rate_percent'] < 1.0 else "🟡 GOOD",
            "tasks_in_queue": len(self.autonomous_agent.execution_engine.pending_tasks),
            "concurrent_tasks": len(self.autonomous_agent.execution_engine.executing_tasks)
        }
    
    async def _get_resources_metrics(self) -> Dict[str, Any]:
        """Resource utilization metrics"""
        performance = self.enterprise_system.performance_monitor.get_system_health()
        
        return {
            "title": "💻 RESOURCES",
            "cpu_percent": f"{performance['cpu_percent']:.1f}%",
            "memory_percent": f"{performance['memory_percent']:.1f}%",
            "cpu_health": "🟢 OK" if performance['cpu_percent'] < 80 else "🟡 HIGH",
            "memory_health": "🟢 OK" if performance['memory_percent'] < 85 else "🟡 HIGH",
            "resource_efficiency": "OPTIMAL" if performance['cpu_percent'] < 70 else "ADEQUATE"
        }
    
    async def _get_risks_metrics(self) -> Dict[str, Any]:
        """Risk management metrics"""
        risk_status = self.trainer.risk_manager.get_risk_status()
        
        return {
            "title": "🛡️ RISKS",
            "active_risks": risk_status['active_risks'],
            "critical_risks": risk_status.get('by_level', {}).get('CRITICAL', 0),
            "high_risks": risk_status.get('by_level', {}).get('HIGH', 0),
            "security_status": "🟢 SECURE" if risk_status['critical_risks'] == 0 else "🔴 CRITICAL",
            "highest_exposure": f"{risk_status['highest_exposure']:.2f}",
            "risk_level": "SAFE" if risk_status['active_risks'] == 0 else "AT RISK"
        }
    
    async def _get_health_metrics(self) -> Dict[str, Any]:
        """System health metrics"""
        quality_gates = self.enterprise_system.check_quality_gates()
        error_summary = self.enterprise_system.error_recovery.get_error_summary()
        
        return {
            "title": "🏥 SYSTEM HEALTH",
            "quality_gates": "🟢 PASS" if quality_gates['all_gates_pass'] else "🔴 FAIL",
            "violations": quality_gates.get('violations', []),
            "recovery_rate": f"{error_summary.get('recovery_rate', 0):.1%}",
            "most_common_error": error_summary.get('most_common_error', 'None'),
            "system_stability": "🟢 STABLE" if quality_gates['all_gates_pass'] else "🟡 DEGRADED"
        }
    
    async def _get_summary(self) -> Dict[str, Any]:
        """Executive summary"""
        status = self.trainer.get_training_status()
        quality = self.trainer.decision_engine.get_decision_quality_metrics()
        risk = self.trainer.risk_manager.get_risk_status()
        
        # Calculate overall score
        autonomy_score = status['autonomy_readiness'] * 100
        decision_score = quality.get('average_outcome_quality', 0.5) * 100
        risk_score = max(0, 100 - (risk.get('active_risks', 0) * 10))
        
        overall_score = (autonomy_score * 0.4 + decision_score * 0.4 + risk_score * 0.2) / 100
        
        return {
            "overall_health_score": f"{overall_score:.1%}",
            "recommendation": self._get_recommendation(overall_score, status, quality, risk),
            "next_actions": self._get_next_actions(status, quality, risk),
            "last_updated": datetime.now().isoformat()
        }
    
    def _get_recommendation(self, score, status, quality, risk) -> str:
        """Get recommendation based on metrics"""
        if score >= 0.90 and status['ready_for_enterprise_deployment']:
            return "✅ READY FOR PRODUCTION - Deploy with SUPER-AUTONOMOUS mode"
        elif score >= 0.80:
            return "🟢 GOOD STATE - Deploy with AUTONOMOUS mode"
        elif score >= 0.70:
            return "🟡 ACCEPTABLE - Deploy with SEMI-AUTONOMOUS mode"
        else:
            return "🔴 NEEDS TRAINING - Run training before deployment"
    
    def _get_next_actions(self, status, quality, risk) -> List[str]:
        """Get recommended next actions"""
        actions = []
        
        if status['autonomy_readiness'] < 0.80:
            actions.append("📚 Run skill training to improve autonomy readiness")
        
        if quality.get('average_outcome_quality', 0) < 0.85:
            actions.append("🎯 Train autonomous decision making")
        
        if risk.get('active_risks', 0) > 3:
            actions.append("🛡️ Address active risks")
        
        if not actions:
            actions.append("✅ All systems optimal - Continue monitoring")
        
        return actions
    
    def print_dashboard(self, dashboard: Dict[str, Any]) -> None:
        """Pretty-print the dashboard"""
        print("\n" + "═" * 80)
        print("ENTERPRISE JARVIS MONITORING DASHBOARD".center(80))
        print("═" * 80)
        
        # Autonomy Section
        autonomy = dashboard['autonomy_section']
        print(f"\n{autonomy['title']}")
        print(f"  Autonomy Readiness: {autonomy['autonomy_readiness']}")
        print(f"  Status: {autonomy['status']}")
        print(f"  Current Level: {autonomy['current_level']}")
        print(f"  Ready for Deployment: {autonomy['can_deploy']}")
        
        # Skills Section
        skills = dashboard['skills_section']
        print(f"\n{skills['title']}")
        print(f"  Total Skills: {skills['total_skills']}")
        print(f"  By Level: {skills['by_level']}")
        if skills['bottlenecks']:
            print(f"  Bottlenecks: {', '.join(skills['bottlenecks'])}")
        
        # Decisions Section
        decisions = dashboard['decisions_section']
        print(f"\n{decisions['title']}")
        print(f"  Total Decisions: {decisions['total_decisions']}")
        print(f"  Confidence: {decisions['average_confidence']}")
        print(f"  Outcome Quality: {decisions['outcome_quality']}")
        print(f"  Status: {decisions['decision_accuracy']}")
        
        # Operations Section
        ops = dashboard['operations_section']
        print(f"\n{ops['title']}")
        print(f"  Uptime: {ops['uptime_minutes']} minutes")
        print(f"  Total Operations: {ops['total_operations']}")
        print(f"  Error Rate: {ops['error_rate']}")
        print(f"  Health: {ops['operational_health']}")
        print(f"  Concurrent Tasks: {ops['concurrent_tasks']}")
        
        # Resources Section
        resources = dashboard['resources_section']
        print(f"\n{resources['title']}")
        print(f"  CPU: {resources['cpu_percent']} {resources['cpu_health']}")
        print(f"  Memory: {resources['memory_percent']} {resources['memory_health']}")
        print(f"  Efficiency: {resources['resource_efficiency']}")
        
        # Risks Section
        risks = dashboard['risks_section']
        print(f"\n{risks['title']}")
        print(f"  Active Risks: {risks['active_risks']}")
        print(f"  Critical: {risks['critical_risks']}")
        print(f"  Status: {risks['security_status']}")
        
        # Health Section
        health = dashboard['health_section']
        print(f"\n{health['title']}")
        print(f"  Quality Gates: {health['quality_gates']}")
        print(f"  Recovery Rate: {health['recovery_rate']}")
        print(f"  System Stability: {health['system_stability']}")
        
        # Summary
        summary = dashboard['summary']
        print(f"\n{'SUMMARY'.center(80)}")
        print(f"  Overall Health Score: {summary['overall_health_score']}")
        print(f"  Recommendation: {summary['recommendation']}")
        print(f"  Next Actions:")
        for action in summary['next_actions']:
            print(f"    • {action}")
        
        print("\n" + "═" * 80 + "\n")


# ═════════════════════════════════════════════════════════════════════════════
# ALERTING SYSTEM
# ═════════════════════════════════════════════════════════════════════════════

class AlertLevel:
    INFO = "ℹ️  INFO"
    WARNING = "⚠️  WARNING"
    CRITICAL = "🚨 CRITICAL"


class EnterpriseAlertingSystem:
    """
    Detects anomalies and sends alerts for enterprise JARVIS operations.
    """
    
    def __init__(self, dashboard: EnterpriseMonitoringDashboard):
        self.dashboard = dashboard
        self.alerts: deque = deque(maxlen=1000)
        self.thresholds = {
            "autonomy_readiness_low": 0.60,
            "decision_quality_low": 0.75,
            "error_rate_high": 2.0,
            "cpu_high": 85.0,
            "memory_high": 90.0,
            "risk_critical": 1,
            "recovery_rate_low": 0.70
        }
    
    async def check_and_alert(self, dashboard: Dict[str, Any]) -> List[Dict[str, str]]:
        """Check for anomalies and generate alerts"""
        alerts = []
        
        # Check autonomy readiness
        autonomy_val = float(dashboard['autonomy_section']['autonomy_readiness'].strip('%')) / 100
        if autonomy_val < self.thresholds['autonomy_readiness_low']:
            alerts.append({
                "level": AlertLevel.WARNING,
                "message": f"Autonomy readiness low: {autonomy_val:.1%}",
                "action": "Run training to improve readiness"
            })
        
        # Check decision quality
        decision_val = float(dashboard['decisions_section']['outcome_quality'].strip('%')) / 100
        if decision_val < self.thresholds['decision_quality_low']:
            alerts.append({
                "level": AlertLevel.WARNING,
                "message": f"Decision quality declining: {decision_val:.1%}",
                "action": "Review and improve decision logic"
            })
        
        # Check error rate
        error_rate = float(dashboard['operations_section']['error_rate'].rstrip('%'))
        if error_rate > self.thresholds['error_rate_high']:
            alerts.append({
                "level": AlertLevel.CRITICAL,
                "message": f"Error rate elevated: {error_rate:.2f}%",
                "action": "Investigate errors and apply fixes"
            })
        
        # Check CPU
        cpu_val = float(dashboard['resources_section']['cpu_percent'].rstrip('%'))
        if cpu_val > self.thresholds['cpu_high']:
            alerts.append({
                "level": AlertLevel.WARNING,
                "message": f"CPU usage high: {cpu_val:.1f}%",
                "action": "Optimize task distribution"
            })
        
        # Check risks
        critical_risks = dashboard['risks_section']['critical_risks']
        if critical_risks > self.thresholds['risk_critical']:
            alerts.append({
                "level": AlertLevel.CRITICAL,
                "message": f"Critical risks detected: {critical_risks}",
                "action": "Activate risk mitigation immediately"
            })
        
        self.alerts.extend(alerts)
        return alerts
    
    def get_recent_alerts(self, limit: int = 10) -> List[Dict[str, str]]:
        """Get recent alerts"""
        return list(self.alerts)[-limit:]


# ═════════════════════════════════════════════════════════════════════════════
# PERIODIC MONITORING
# ═════════════════════════════════════════════════════════════════════════════

class PeriodicMonitoring:
    """
    Periodic monitoring and reporting of enterprise JARVIS.
    """
    
    def __init__(self, dashboard: EnterpriseMonitoringDashboard, interval_seconds: int = 60):
        self.dashboard = dashboard
        self.interval = interval_seconds
        self.is_running = False
        self.monitoring_task = None
    
    async def start_monitoring(self) -> None:
        """Start periodic monitoring"""
        self.is_running = True
        self.monitoring_task = asyncio.create_task(self._monitor_loop())
    
    async def stop_monitoring(self) -> None:
        """Stop periodic monitoring"""
        self.is_running = False
        if self.monitoring_task:
            await self.monitoring_task
    
    async def _monitor_loop(self) -> None:
        """Continuous monitoring loop"""
        while self.is_running:
            try:
                # Generate dashboard
                dashboard = await self.dashboard.generate_dashboard()
                
                # Check for alerts
                alerting = EnterpriseAlertingSystem(self.dashboard)
                alerts = await alerting.check_and_alert(dashboard)
                
                if alerts:
                    print("\n⚠️  ALERTS DETECTED:")
                    for alert in alerts:
                        print(f"  {alert['level']}: {alert['message']}")
                        print(f"           → {alert['action']}")
                
                # Wait for next check
                await asyncio.sleep(self.interval)
                
            except Exception as e:
                print(f"❌ Monitoring error: {e}")
                await asyncio.sleep(self.interval)
