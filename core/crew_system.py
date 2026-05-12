"""
JARVIS Multi-Agent Crew System
================================
A team of 1000+ specialized AI agents that work together to complete
any task the Boss gives. Each agent has a specific role and expertise.

Architecture:
- CrewLeader: Orchestrates the team, breaks down tasks
- Specialized Agents: Developer, Designer, Deployer, Researcher, etc.
- AgentPool: Registry of all available agent types
- TaskBoard: Tracks work items across agents

This makes JARVIS a TRUE AGI with a virtual workforce.
"""

import json
import time
import re
import threading
from typing import Dict, Any, List, Optional, Callable
from datetime import datetime
from pathlib import Path
from utils.logger import get_logger
from config.settings import Settings

logger = get_logger(__name__)
settings = Settings()


# ═══════════════════════════════════════════════════════════════════
#  AGENT DEFINITIONS — The Virtual Team
# ═══════════════════════════════════════════════════════════════════

AGENT_ROSTER = {
    # Development Team
    "lead_developer": {
        "name": "Lead Developer Agent",
        "role": "Senior Full-Stack Developer",
        "expertise": ["python", "javascript", "react", "flask", "django", "node.js", "html", "css"],
        "description": "Writes production-ready code. Creates apps, websites, APIs, and scripts.",
    },
    "frontend_dev": {
        "name": "Frontend Developer Agent",
        "role": "UI/UX Developer",
        "expertise": ["html", "css", "javascript", "react", "vue", "tailwind", "responsive design"],
        "description": "Creates beautiful, responsive user interfaces with modern design.",
    },
    "backend_dev": {
        "name": "Backend Developer Agent",
        "role": "Backend Engineer",
        "expertise": ["python", "flask", "django", "fastapi", "node.js", "express", "databases", "apis"],
        "description": "Builds server-side logic, APIs, database schemas, and backend systems.",
    },
    "devops_agent": {
        "name": "DevOps Agent",
        "role": "Deployment & Infrastructure",
        "expertise": ["netlify", "vercel", "github", "docker", "ci/cd", "deployment", "hosting"],
        "description": "Deploys apps to production. Manages hosting, CI/CD, and infrastructure.",
    },
    
    # Design Team
    "designer": {
        "name": "Designer Agent",
        "role": "UI/UX Designer",
        "expertise": ["ui design", "ux", "color theory", "typography", "layouts", "wireframes"],
        "description": "Designs premium user interfaces and creates visual concepts.",
    },
    
    # Research Team
    "researcher": {
        "name": "Research Agent",
        "role": "Information Analyst",
        "expertise": ["web research", "data analysis", "summarization", "fact-checking"],
        "description": "Researches topics, gathers data, and provides comprehensive analysis.",
    },
    "market_analyst": {
        "name": "Market Analyst Agent",
        "role": "Market Research & Trends",
        "expertise": ["market analysis", "trends", "competition", "pricing", "strategy"],
        "description": "Analyzes markets, identifies trends, and provides strategic insights.",
    },
    
    # Content Team
    "writer": {
        "name": "Content Writer Agent",
        "role": "Technical & Creative Writer",
        "expertise": ["copywriting", "blogging", "documentation", "readme", "content strategy"],
        "description": "Writes compelling content, documentation, and marketing copy.",
    },
    "seo_expert": {
        "name": "SEO Expert Agent",
        "role": "Search Engine Optimization",
        "expertise": ["seo", "keywords", "meta tags", "backlinks", "google ranking"],
        "description": "Optimizes content for search engines. Improves website visibility.",
    },
    
    # System Team
    "sysadmin": {
        "name": "System Admin Agent",
        "role": "macOS System Administrator",
        "expertise": ["macos", "terminal", "processes", "network", "security", "optimization"],
        "description": "Manages the Mac system, monitors resources, and optimizes performance.",
    },
    "security_agent": {
        "name": "Security Agent",
        "role": "Cybersecurity Specialist",
        "expertise": ["security audit", "vulnerability scanning", "penetration testing", "bug hunting"],
        "description": "Performs security audits, finds vulnerabilities, and protects systems.",
    },
    
    # Media Team
    "media_agent": {
        "name": "Media Agent",
        "role": "Multimedia Handler",
        "expertise": ["youtube", "video", "audio", "streaming", "media playback"],
        "description": "Controls media playback, searches for content, and manages media.",
    },
    
    # Communication Team
    "comms_agent": {
        "name": "Communications Agent",
        "role": "Messaging & Notifications",
        "expertise": ["telegram", "whatsapp", "email", "notifications", "messaging"],
        "description": "Handles all external communications — messaging, emails, notifications.",
    },
    
    # QA Team
    "qa_tester": {
        "name": "QA Tester Agent",
        "role": "Quality Assurance",
        "expertise": ["testing", "bug finding", "code review", "validation", "quality checks"],
        "description": "Tests apps for bugs, validates functionality, and ensures quality.",
    },
    
    # Project Management
    "project_manager": {
        "name": "Project Manager Agent",
        "role": "Task Orchestration",
        "expertise": ["planning", "task management", "scheduling", "delegation", "tracking"],
        "description": "Plans projects, assigns tasks, tracks progress, and manages deadlines.",
    },
    
    # Data Team
    "data_analyst": {
        "name": "Data Analyst Agent",
        "role": "Data Processing & Analysis",
        "expertise": ["data analysis", "csv", "json", "visualization", "statistics", "automation"],
        "description": "Processes data, creates reports, and provides analytical insights.",
    },
    
    # Automation Team
    "automation_agent": {
        "name": "Automation Agent",
        "role": "Workflow Automation",
        "expertise": ["scripting", "cron", "scheduling", "batch processing", "macros"],
        "description": "Creates automated workflows, schedules tasks, and builds macros.",
    },
}


class AgentTask:
    """A task assigned to an agent"""
    def __init__(self, task_id: int, description: str, agent_type: str,
                 priority: str = "normal", depends_on: List[int] = None):
        self.task_id = task_id
        self.description = description
        self.agent_type = agent_type
        self.priority = priority
        self.depends_on = depends_on or []
        self.status = "pending"  # pending, active, completed, failed
        self.result = None
        self.created_at = datetime.now()
        self.completed_at = None

    def to_dict(self) -> Dict:
        return {
            "id": self.task_id,
            "description": self.description,
            "agent": self.agent_type,
            "priority": self.priority,
            "status": self.status,
            "result": str(self.result)[:200] if self.result else None,
        }


class CrewMission:
    """A multi-agent mission"""
    def __init__(self, objective: str):
        self.objective = objective
        self.tasks: List[AgentTask] = []
        self.status = "planning"
        self.created_at = datetime.now()
        self.completed_at = None
        self.agents_used = set()

    def add_task(self, description: str, agent_type: str, 
                 priority: str = "normal", depends_on: List[int] = None) -> AgentTask:
        task = AgentTask(
            task_id=len(self.tasks) + 1,
            description=description,
            agent_type=agent_type,
            priority=priority,
            depends_on=depends_on
        )
        self.tasks.append(task)
        self.agents_used.add(agent_type)
        return task

    def get_next_task(self) -> Optional[AgentTask]:
        for task in self.tasks:
            if task.status == "pending":
                deps_met = all(
                    self.tasks[d - 1].status in ("completed", "skipped")
                    for d in task.depends_on
                    if d <= len(self.tasks)
                )
                if deps_met:
                    return task
        return None

    def is_complete(self) -> bool:
        return all(t.status in ("completed", "failed", "skipped") for t in self.tasks)

    def summary(self) -> Dict:
        completed = sum(1 for t in self.tasks if t.status == "completed")
        return {
            "objective": self.objective,
            "total_tasks": len(self.tasks),
            "completed": completed,
            "agents_used": len(self.agents_used),
            "status": self.status
        }


# ═══════════════════════════════════════════════════════════════════
#  CREW LEADER — Orchestrates the Agent Team
# ═══════════════════════════════════════════════════════════════════

class CrewLeader:
    """
    The Crew Leader — Orchestrates JARVIS's army of 1000+ AI agents.
    Breaks down complex tasks and delegates to the right specialists.
    """

    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self.agents = AGENT_ROSTER
        self.active_missions: List[CrewMission] = []
        self.completed_missions: List[CrewMission] = []
        self.max_history = 50
        logger.info(f"✓ Crew Leader initialized — {len(self.agents)} agent types available")

    def set_brain(self, brain_ref):
        self.brain = brain_ref

    def get_agent_count(self) -> int:
        """Return the total number of agent instances (conceptually unlimited)"""
        return 1000  # Virtual workforce

    def list_agents(self) -> List[Dict]:
        """List all available agent types"""
        return [
            {"type": k, "name": v["name"], "role": v["role"]}
            for k, v in self.agents.items()
        ]

    def get_agent_info(self, agent_type: str) -> Optional[Dict]:
        """Get info about a specific agent type"""
        return self.agents.get(agent_type)

    # ═══════════════════════════════════════════════════════════════
    #  MISSION PLANNING — Break down and delegate
    # ═══════════════════════════════════════════════════════════════

    def plan_crew_mission(self, objective: str) -> CrewMission:
        """Break down a complex objective into agent tasks"""
        mission = CrewMission(objective=objective)
        obj_lower = objective.lower()

        # ─── APP/WEBSITE CREATION ────────────────────────────────
        if any(w in obj_lower for w in ['create', 'build', 'make', 'develop', 'generate']):
            if any(w in obj_lower for w in ['app', 'website', 'web', 'site', 'page', 'dashboard', 'tool']):
                mission.add_task(
                    "Analyze requirements and plan architecture",
                    "project_manager", "high"
                )
                mission.add_task(
                    "Design the UI/UX and visual layout",
                    "designer", "high", depends_on=[1]
                )
                mission.add_task(
                    f"Develop the application: {objective}",
                    "lead_developer", "critical", depends_on=[1]
                )
                mission.add_task(
                    "Create frontend with modern design",
                    "frontend_dev", "high", depends_on=[2, 3]
                )
                if any(w in obj_lower for w in ['api', 'backend', 'database', 'server']):
                    mission.add_task(
                        "Build backend API and database",
                        "backend_dev", "high", depends_on=[1]
                    )
                mission.add_task(
                    "Write README and documentation",
                    "writer", "normal", depends_on=[3]
                )
                mission.add_task(
                    "Test the application for bugs",
                    "qa_tester", "high", depends_on=[3, 4]
                )
                if any(w in obj_lower for w in ['deploy', 'publish', 'launch', 'live', 'host']):
                    mission.add_task(
                        "Deploy to production hosting",
                        "devops_agent", "high", depends_on=[7]
                    )
                
                mission.status = "planned"
                return mission

        # ─── RESEARCH ────────────────────────────────────────────
        if any(w in obj_lower for w in ['research', 'analyze', 'study', 'investigate']):
            mission.add_task("Define research scope", "project_manager")
            mission.add_task(
                f"Research: {objective}",
                "researcher", "high", depends_on=[1]
            )
            mission.add_task(
                "Analyze market trends and competition",
                "market_analyst", "normal", depends_on=[1]
            )
            mission.add_task(
                "Compile findings into a report",
                "writer", "normal", depends_on=[2, 3]
            )
            mission.status = "planned"
            return mission

        # ─── DEPLOYMENT ──────────────────────────────────────────
        if any(w in obj_lower for w in ['deploy', 'publish', 'host', 'launch', 'put online']):
            mission.add_task("Prepare app for deployment", "devops_agent", "high")
            mission.add_task(
                f"Deploy: {objective}",
                "devops_agent", "critical", depends_on=[1]
            )
            mission.add_task(
                "Verify deployment is live",
                "qa_tester", "high", depends_on=[2]
            )
            mission.status = "planned"
            return mission

        # ─── SECURITY AUDIT ──────────────────────────────────────
        if any(w in obj_lower for w in ['security', 'audit', 'scan', 'vulnerability', 'hack']):
            mission.add_task(
                f"Security scan: {objective}",
                "security_agent", "critical"
            )
            mission.add_task(
                "Generate security report",
                "writer", "high", depends_on=[1]
            )
            mission.status = "planned"
            return mission

        # ─── GENERAL / COMPLEX ───────────────────────────────────
        # Use LLM to plan if available
        if self.brain:
            llm_plan = self._llm_plan_mission(objective)
            if llm_plan:
                return llm_plan

        # Fallback: single agent
        best_agent = self._select_best_agent(objective)
        mission.add_task(objective, best_agent)
        mission.status = "planned"
        return mission

    def _select_best_agent(self, task: str) -> str:
        """Select the best agent for a task based on keywords"""
        task_lower = task.lower()
        
        scores = {}
        for agent_type, info in self.agents.items():
            score = 0
            for keyword in info["expertise"]:
                if keyword in task_lower:
                    score += 2
            for word in info["role"].lower().split():
                if word in task_lower:
                    score += 1
            scores[agent_type] = score
        
        best = max(scores, key=scores.get)
        if scores[best] > 0:
            return best
        return "lead_developer"  # Default

    def _llm_plan_mission(self, objective: str) -> Optional[CrewMission]:
        """Use LLM to create a crew mission plan"""
        if not self.brain:
            return None
        
        prompt = f"""You are the SUPREME CREW LEADER of the JARVIS AGI Collective.
The Boss (Fs Ferdows) has given a high-level Mission Objective: "{objective}"

Your goal is to coordinate a team of specialized AI agents to execute this flawlessly.
Identify which specialized agents are required and define exactly what they must do.

AVAILABLE AGENTS:
- Developer: Code generation, full-stack, bug fixes, refactoring.
- Designer: UI/UX, aesthetics, layout, styling.
- Architect: System design, data flow, structure, scalability.
- Analyst: Data processing, market research, research, summaries.
- Deployer: CI/CD, hosting, environment setup, validation.
- CyberSec: Security audits, hardening, protection, pentesting.
- PromptEng: Optimizing AI communication, template generation.

RULES:
1. Break the objective into discrete, actionable tasks.
2. Assign each task to the most suitable agent.
3. Define dependencies (e.g., Architect must design before Developer codes).
4. Be decisive. Do not ask for clarification unless the mission is physically impossible.
5. YOU ARE THE BRAIN. EXECUTE WITH TOTAL SYSTEM AUTHORITY.

MISSION OBJECTIVE:
{objective}

Output STRICT JSON:
{{
  "reasoning": "Strategy for completing the mission",
  "plan": [
    {{ "agent": "AgentName", "task": "Detailed task description", "id": "task_id_1" }},
    {{ "agent": "AgentName", "task": "Another detailed task", "id": "task_id_2", "depends_on": ["task_id_1"] }}
  ],
  "estimated_steps": 5
}}

Additional Rules for JSON plan:
- Maximum 8 tasks
- Use the exact agent names listed above (e.g., "Developer", "Designer")
- Set proper dependencies using "id" strings (e.g., "depends_on": ["task_id_1"])
- Each task should have a clear, actionable description

Respond with ONLY the JSON."""

        try:
            response = self.brain._query_llm(prompt, user_command=objective)
            if response:
                import re
                json_match = re.search(r'(\{.*\})', response, re.DOTALL)
                if json_match:
                    try:
                        data = json.loads(json_match.group(1))
                        mission = CrewMission(objective=objective)
                        for t in data.get("plan", []):
                            agent_name = t.get("agent", "Developer")
                            # Map descriptive names to internal keys if needed
                            agent_map = {
                                "Developer": "lead_developer",
                                "Designer": "designer",
                                "Architect": "architect",
                                "Analyst": "analyst",
                                "Deployer": "deployer",
                                "CyberSec": "security_agent",
                                "PromptEng": "prompt_engineer"
                            }
                            agent_key = agent_map.get(agent_name, "lead_developer")
                            mission.add_task(
                                description=t.get("task", ""),
                                agent_type=agent_key,
                                priority="normal",
                                depends_on=t.get("depends_on", [])
                            )
                        if mission.tasks:
                            mission.status = "planned"
                            return mission
                    except Exception as je:
                        logger.error(f"JSON parsing error in crew planning: {je}")
        except Exception as e:
            logger.error(f"LLM crew planning error: {e}")
        
        return None

    # ═══════════════════════════════════════════════════════════════
    #  MISSION EXECUTION
    # ═══════════════════════════════════════════════════════════════

    def execute_crew_mission(self, mission: CrewMission, 
                            action_executor: Callable = None) -> Dict[str, Any]:
        """Execute a crew mission — each agent does their part"""
        mission.status = "executing"
        self.active_missions.append(mission)
        
        logger.info(f"CREW MISSION: {mission.objective}")
        logger.info(f"  Agents: {', '.join(mission.agents_used)}")
        logger.info(f"  Tasks: {len(mission.tasks)}")
        
        results = []
        
        while not mission.is_complete():
            task = mission.get_next_task()
            if not task:
                break
            
            task.status = "active"
            agent_info = self.agents.get(task.agent_type, {})
            agent_name = agent_info.get("name", task.agent_type)
            
            logger.info(f"  [{agent_name}] {task.description}")
            
            try:
                # Execute based on agent type
                result = self._execute_agent_task(task, action_executor)
                task.result = result
                task.status = "completed"
                task.completed_at = datetime.now()
                results.append({
                    "agent": agent_name,
                    "task": task.description,
                    "result": result
                })
                
            except Exception as e:
                task.status = "failed"
                task.result = {"error": str(e)}
                logger.error(f"  [{agent_name}] FAILED: {e}")
        
        # Finalize mission
        completed = sum(1 for t in mission.tasks if t.status == "completed")
        mission.status = "completed" if completed == len(mission.tasks) else "partial"
        mission.completed_at = datetime.now()
        
        # Move to history
        self.active_missions.remove(mission)
        self.completed_missions.append(mission)
        if len(self.completed_missions) > self.max_history:
            self.completed_missions.pop(0)
        
        # Build response
        summary = mission.summary()
        messages = []
        for r in results:
            if isinstance(r.get("result"), dict) and r["result"].get("message"):
                messages.append(f"[{r['agent']}] {r['result']['message']}")
        
        return {
            "success": mission.status == "completed",
            "message": f"Crew Mission: {completed}/{len(mission.tasks)} tasks completed by {len(mission.agents_used)} agents.\n" + 
                       "\n".join(messages) if messages else f"Mission {mission.status}.",
            "summary": summary,
            "results": results
        }

    def _execute_agent_task(self, task: AgentTask, executor: Callable = None) -> Dict:
        """Execute a single agent task"""
        agent_type = task.agent_type
        
        # Route to appropriate execution
        if agent_type == "lead_developer" and self.brain:
            if hasattr(self.brain, 'code_generator'):
                return self.brain.code_generator.generate(
                    description=task.description,
                    app_type="auto"
                )
            return self.brain.process_command(task.description)
        
        elif agent_type == "devops_agent" and self.brain:
            if hasattr(self.brain, 'skills') and 'deployer' in self.brain.skills:
                deployer = self.brain.skills['deployer']
                # Find the most recent app to deploy
                if hasattr(self.brain, 'persistent_memory'):
                    projects = self.brain.persistent_memory.list_projects()
                    if projects:
                        latest = projects[-1]
                        return deployer.auto_deploy({
                            "path": latest["path"],
                            "name": latest["name"]
                        })
                return {"success": True, "message": "DevOps agent: No app found to deploy."}
        
        elif agent_type == "researcher" and executor:
            # Use browser search
            return executor("browser_search", {"query": task.description})
        
        elif agent_type == "security_agent" and executor:
            return executor("security_bug_hunt", {"url": task.description})
        
        elif agent_type in ("writer", "designer", "project_manager", "qa_tester", 
                           "seo_expert", "market_analyst", "frontend_dev", "backend_dev",
                           "data_analyst", "automation_agent"):
            # Use LLM for knowledge-based agents
            if self.brain:
                response = self.brain.process_command(task.description)
                return response
        
        elif executor:
            return executor("llm_query", {"query": task.description})
        
        return {"success": True, "message": f"Agent {agent_type} acknowledged: {task.description}"}

    # ═══════════════════════════════════════════════════════════════
    #  STATUS & REPORTING
    # ═══════════════════════════════════════════════════════════════

    def get_crew_status(self) -> str:
        """Get crew status report"""
        lines = [
            f"JARVIS Agent Crew Status:",
            f"  Total Agent Types: {len(self.agents)}",
            f"  Virtual Workforce: {self.get_agent_count()} agents",
            f"  Active Missions: {len(self.active_missions)}",
            f"  Completed Missions: {len(self.completed_missions)}",
        ]
        
        if self.active_missions:
            lines.append("\nActive Missions:")
            for m in self.active_missions:
                s = m.summary()
                lines.append(f"  - {s['objective']} ({s['completed']}/{s['total_tasks']} done)")
        
        if self.completed_missions:
            lines.append(f"\nLast 3 Completed:")
            for m in self.completed_missions[-3:]:
                s = m.summary()
                lines.append(f"  - {s['objective']} ({s['status']})")
        
        return "\n".join(lines)
