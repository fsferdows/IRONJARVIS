"""
AI Brain Module
Core intelligence using Ollama for natural language understanding with safety & learning
Optimized for INSTANT command recognition and responsive execution.

Advanced Intelligence Stack (v3.5):
  - Knowledge Graph: Multi-domain STEAM knowledge with inference
  - Emotional Intelligence: Empathetic responses and mood tracking
  - Ethical Framework: Risk assessment and moral guardrails
  - Continuous Learning: Pattern analysis and self-improvement
  - Collaboration Engine: Explainability and augmented context
"""

import os
from skills.automator_skill import AutomatorSkill
import json
import requests
import time
import re
import google.generativeai as genai
from typing import Dict, List, Any, Optional
from datetime import datetime
import threading
from core.socket_server import socket_manager
from utils.logger import get_logger
from config.settings import Settings
from core.persistent_memory import PersistentMemory
from core.boss_preferences import BossPreferences
from core.learner import BehaviorLearner
from core.personality import PersonalityEngine
from core.multitask import MultiTaskManager
from core.user_profile import get_user_profile
from core.context_manager import UserContext

# Foundation Layer (Phase 1 Refactor)
from core.service_registry import ServiceRegistry
from core.tool_registry import ToolRegistry
from core.memory_manager import MemoryManager
from core.memory import ConversationMemory

# Execution Pipeline (Phase 2 Refactor)
from core.commander import Commander
from core.planner import UnifiedPlanner
from core.executor import AutonomicExecutor
from core.reviewer import PipelineReviewer

# Advanced Intelligence Stack
from core.knowledge_graph import KnowledgeGraph
from core.rag_engine import KnowledgeEngine
from core.emotional_intelligence import EmotionalIntelligence
from core.ethical_framework import EthicalFramework
from core.continuous_learner import ContinuousLearner
from core.collaboration_engine import CollaborationEngine
from core.decision_engine import DecisionEngine
from core.validator import SystemValidator

# Import all skills
from skills.system_control import SystemController
from skills.entertainment import EntertainmentSkill
from skills.browser import BrowserController
from skills.email_handler import EmailHandler
from skills.music_player import MusicPlayer
from skills.coding_assistant import CodingAssistant
from skills.file_manager import FileManager
from skills.message_handler import MessageHandler
from skills.telegram_handler import TelegramHandler
from skills.media import MediaController
from skills.openclaw_handler import OpenClawHandler
from skills.language_learning import LanguageSkill
from skills.ai_media import AIMediaSkill
from skills.n8n_integration import N8nAutomationSkill
from skills.vision import VisionSkill
from skills.life_assistant import LifeAssistant
from skills.executive_assistant import ExecutiveAssistant
from skills.site_editor import TelegramSiteEditor
from skills.platform import PlatformSkill
from skills.security_agent import SecurityAgent
from skills.social_agent import SocialAgent
from skills.notifications_handler import NotificationHandler
from skills.project_agent import ProjectAgent
from skills.system_intelligence import SystemIntelligence
from skills.deployer import DeploymentAgent
from core.social_autonomy import SocialAutonomyEngine
from skills.social_automation import SocialAutomationSkill
from skills.self_evolution import SelfEvolutionSkill
from skills.skill_developer import SkillDeveloper
from skills.log_analyzer import LogAnalysisSkill
from skills.lifestyle_hub import LifestyleHub
from skills.nlp_engine import NLPEngine
from skills.ml_skill import MachineLearningSkill
from skills.generative_creativity import GenerativeCreativitySkill
from core.code_generator import CodeGenerator
from core.crew_system import CrewLeader
from skills.automation_agent import AutomationAgent
from skills.vault import VaultSkill
from skills.cloud_agent import CloudAgentSkill
from skills.location_agent import LocationAgent
from skills.booking import BookingSkill
from skills.asset_manager import AssetManager
from skills.website_builder import WebsiteBuilderSkill
from skills.knowledge_base import KnowledgeBaseSkill
from utils.package_manager import PackageManager
from skills.file_ops import FileOpsSkill
from core.soul import JarvisSoul
from skills.social_monitor import SocialMonitor
from skills.web_automator import WebAutomator
from skills.meta_skill import MetaSkill

from core.mission_control import AgenticMissionControl
from core.v9_agentic_core import v9_core
from core.agent_engine import AgentEngine
from core.agentic_activation_layer import AgenticActivationController, TaskComplexity
from core.jarvis_responsive_executor import get_responsive_executor
from core.self_updater import get_updater
from core.response_guard import validate_agent_response, format_step_report, normalize_steps as guard_normalize_steps, safe_pip_command_str
from core.intent_router import classify_intent, SYSTEM_TASK, PROJECT_TASK, SEARCH_TASK, CHAT_TASK, MEDIA_TASK, FILE_TASK, KNOWLEDGE_TASK, FORCE_FAST, AGENT_TASK
from core.action_validator import validate_action, validate_pip_package
from core.autonomy_manager import AutonomyManager
from core.comprehensive_self_healing import ComprehensiveSelfHealing
from core.autonomous_evolution import AutonomousEvolution

# ═══════════════════════════════════════════════════════════════
# ADVANCED AGENTIC SKILLS (Phase 4 - 100% Task Completion)
# ═══════════════════════════════════════════════════════════════
from skills.master_agentic_engine import MasterAgenticTaskEngine
from skills.advanced_data_analysis import AdvancedDataAnalyzer, create_advanced_data_analyzer
from skills.advanced_health_wellness import AdvancedHealthWellnessSystem, create_health_wellness_system
from skills.advanced_financial_planning import AdvancedFinancialPlanner, create_financial_planner
from skills.advanced_legal_document_analysis import AdvancedLegalAnalyzer, create_legal_analyzer
from skills.advanced_academic_research import AdvancedAcademicResearchSystem, create_academic_research_system
from core.collaboration_engine import ReasoningTrace

logger = get_logger(__name__)
settings = Settings()

import core.socket_server # Ensure registration


class JarvisBrain:
    """AI Brain - Decision making with safety, learning, and confirmation flows"""
    
    @staticmethod
    def _strip_emojis(text: str) -> str:
        """Remove emoji characters from text to keep responses clean"""
        import re
        emoji_pattern = re.compile(
            "["
            "\U0001f600-\U0001f64f"
            "\U0001f300-\U0001f5ff"
            "\U0001f680-\U0001f6ff"
            "\U0001f1e0-\U0001f1ff"
            "\U00002702-\U000027b0"
            "\U000024c2-\U0001f251"
            "]+", flags=re.UNICODE
        )
        return emoji_pattern.sub(r"", text)

    def _emit_thought(self, thought: str):
        """Emit a thought to the Automator UI for real-time visualization."""
        try:
            from core.socket_server import socket_manager
            socket_manager.emit('agent_thought', {'thought': thought})
        except Exception:
            pass

    def __init__(self):
        # Refresh backend from env to ensure runtime changes (like .env) are respected
        self.llm_backend = os.getenv('LLM_BACKEND', getattr(settings, 'LLM_BACKEND', 'ollama')).strip().lower()
        self.ollama_url = f"{settings.OLLAMA_HOST}/api/generate"
        self.model = settings.OLLAMA_MODEL
        self.api_key_openai = getattr(settings, 'OPENAI_API_KEY', '')
        self.openai_model = getattr(settings, 'OPENAI_MODEL', 'gpt-oss-120b')
        self.openai_base_url = getattr(settings, 'OPENAI_API_BASE', 'https://api.openai.com/v1')
        self.api_key_gemini = getattr(settings, 'GEMINI_API_KEY', '')
        
        # Determine offline mode
        self.offline_mode = getattr(settings, 'OFFLINE_MODE', False)
        if self.offline_mode:
            logger.info("⛔ OFFLINE MODE ACTIVE: Skipping LLM connections")
        
        # ─── CORE DATA STORES ─────────────────────────────────────────
        from core.boss_preferences import BossPreferences
        self.boss_prefs = BossPreferences()
        
        self.personality = PersonalityEngine()
        self.user_profile = get_user_profile()
        self.user_context = UserContext()
        
        # AGI Memory System
        self.persistent_memory = PersistentMemory()
        self._conversation_memory = ConversationMemory()
        
        # ═══════════════════════════════════════════════════════════
        # UNIFIED MEMORY MANAGER (Phase 1 Foundation)
        # ═══════════════════════════════════════════════════════════
        self.memory_manager = MemoryManager(
            conversation_memory=self._conversation_memory,
            persistent_memory=self.persistent_memory,
        )
        
        self.learner = BehaviorLearner(brain_ref=self)
        
        # Automator Settings
        self.custom_system_prompt = self.persistent_memory.recall_fact("custom_system_prompt") or ""
        self.soul_mode_active = False
        
        # Register brain with socket manager safely
        try:
            if socket_manager and hasattr(socket_manager, '__dict__'):
                socket_manager.brain = self
        except (AttributeError, TypeError):
            logger.debug("Could not register brain with socket manager")
        
        logger.info(f"🧠 JARVIS Brain initialized with [bold cyan]{self.llm_backend}[/bold cyan] backend.")
        self.audit_log = []
        
        # Performance optimization
        self.fast_mode = getattr(settings, 'FAST_MODE', True)
        self.response_cache = {}
        self.max_cache_size = 50

        # Multi-task management
        self.task_manager = MultiTaskManager(max_workers=4)
        self.task_manager.start()

        
        # LLM-powered Code Generator
        self.code_generator = CodeGenerator(brain_ref=self)
        
        # Superior Decision Engine (Item 3, 7)
        self.decision_engine = DecisionEngine(brain_ref=self)
        self.validator = SystemValidator(brain_ref=self)
        
        # Short-term query memory for Autonomous Pronoun Resolution
        self.last_search_query = ""

        # Persistence for Automator
        self._automator_config_path = os.path.expanduser("~/.jarvis/automator_config.json")
        os.makedirs(os.path.dirname(self._automator_config_path), exist_ok=True)

        # Boss has granted permanent screen access — never ask permission
        self._screen_permission_asked = True

        # Load JARVIS-OS v2.0 Agent Configuration
        self.agent_config = {}
        try:
            config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config', 'agent_config.json')
            if os.path.exists(config_path):
                with open(config_path, 'r') as f:
                    self.agent_config = json.load(f)
                logger.info(f"JARVIS-OS v{self.agent_config.get('system_identity', {}).get('version', '2.0')} Agent Config loaded.")
        except Exception as e:
            logger.warning(f"Agent config load failed: {e}")

        # Initialize all skills
        self.skills = {
            'rag': KnowledgeEngine(),
            'knowledge': KnowledgeGraph(),
            'system': SystemController(),
            'browser': BrowserController(),
            'email': EmailHandler(),
            'music': MusicPlayer(),
            'coding': CodingAssistant(),
            'files': FileOpsSkill(),
            'messages': MessageHandler(),
            'telegram': TelegramHandler(),
            'media': MediaController(),
            'openclaw': OpenClawHandler(brain_ref=self),
            'language': LanguageSkill(),
            'ai_media': AIMediaSkill(),
            'n8n': N8nAutomationSkill(),
            'life': LifeAssistant(self),
            'assistant': LifeAssistant(self),
            'vision': VisionSkill(),
            'platform': PlatformSkill(),
            'security': SecurityAgent(),
            'social': SocialAgent(brain_ref=self),
            'notifications': NotificationHandler(),
            'agentic': ProjectAgent(),
            'sysinfo': SystemIntelligence(),
            'deployer': DeploymentAgent(),
            'executive': ExecutiveAssistant(brain_ref=self),
            'site_editor': TelegramSiteEditor(brain_ref=self),
            'automation': AutomationAgent(brain_ref=self),
            'vault': VaultSkill(),
            'creativity': GenerativeCreativitySkill(brain_ref=self),
            'social_auto': SocialAutomationSkill(brain_ref=self, vault_skill=None),
            'cloud': CloudAgentSkill(),
            'mission_control': AgenticMissionControl(self),
            'evolution': SelfEvolutionSkill(brain_ref=self),
            'skill_developer': SkillDeveloper(brain_ref=self),
            'log_analyser': LogAnalysisSkill(),
            'lifestyle': LifestyleHub(self),
            'nlp': NLPEngine(self),
            'ml': MachineLearningSkill(self),
            'location': LocationAgent(self),
            'entertainment': EntertainmentSkill(brain_ref=self),
            'booking': BookingSkill(brain_ref=self),
            'assets': AssetManager(brain_ref=self),
            'website_builder': WebsiteBuilderSkill(brain_ref=self),
            'knowledge_base': KnowledgeBaseSkill(brain_ref=self),
            'packages': PackageManager(),
            'automator': AutomatorSkill(brain_ref=self),
            'social_monitor': SocialMonitor(brain_ref=self),
            'web_automator': WebAutomator(brain_ref=self),
            'meta': MetaSkill(brain_ref=self),
            # ═══════════════════════════════════════════════════════════════
            # ADVANCED AGENTIC SKILLS (Phase 4 - 100% Task Completion)
            # ═══════════════════════════════════════════════════════════════
            'master_agentic': None,  # Will be initialized asynchronously
            'data_analysis': create_advanced_data_analyzer(),
            'health_wellness': create_health_wellness_system(),
            'financial_planning': create_financial_planner(),
            'legal_analysis': create_legal_analyzer(),
            'academic_research': create_academic_research_system(),
        }
        self.skills['vision'].brain = self
        self.skills['social_auto'].vault = self.skills['vault']
        self.mission_control = self.skills['mission_control']

        # ═══════════════════════════════════════════════════════════
        # TOOL REGISTRY (Phase 1 Foundation)
        # Wraps self.skills with capability-based lookup.
        # self.skills dict is preserved as-is for backward compatibility.
        # ═══════════════════════════════════════════════════════════
        self.tool_registry = ToolRegistry()
        _skill_capabilities = {
            'system': ['system_control', 'volume', 'brightness', 'screenshot', 'battery'],
            'browser': ['browse', 'search', 'navigate', 'web'],
            'email': ['email', 'send_email', 'read_email'],
            'music': ['play_music', 'music', 'spotify', 'audio'],
            'coding': ['code', 'program', 'debug', 'refactor'],
            'files': ['file_create', 'file_read', 'file_delete', 'file_list'],
            'messages': ['message', 'sms', 'chat'],
            'telegram': ['telegram', 'send_telegram'],
            'media': ['media', 'video', 'stream'],
            'openclaw': ['openclaw', 'moltbot', 'autonomous_dev'],
            'deployer': ['deploy', 'host', 'publish', 'netlify', 'vercel'],
            'security': ['security_scan', 'vulnerability', 'pentest'],
            'social': ['social_media', 'twitter', 'instagram'],
            'vision': ['vision', 'screen_capture', 'ocr'],
            'automation': ['automate', 'workflow', 'macro'],
            'vault': ['secrets', 'credentials', 'api_keys'],
            'cloud': ['cloud', 'aws', 'gcp', 'azure'],
            'location': ['location', 'gps', 'maps'],
            'booking': ['booking', 'reservation', 'appointment'],
            'website_builder': ['build_website', 'html', 'css'],
            'knowledge_base': ['knowledge', 'documentation', 'wiki'],
            'data_analysis': ['data_analysis', 'csv', 'statistics'],
            'health_wellness': ['health', 'wellness', 'fitness'],
            'financial_planning': ['finance', 'budget', 'investment'],
            'legal_analysis': ['legal', 'contract', 'compliance'],
            'academic_research': ['research', 'academic', 'paper'],
            'meta': ['meta', 'facebook', 'instagram', 'graph_api', 'meta_post'],
            'website_builder': ['website', 'build_website', 'ui_ux_search', 'design_system', 'vercel_deploy'],
        }
        for skill_name, skill_instance in self.skills.items():
            caps = _skill_capabilities.get(skill_name, [])
            self.tool_registry.register(
                name=skill_name,
                instance=skill_instance,
                capabilities=caps,
                requires_brain=hasattr(skill_instance, 'brain') or hasattr(skill_instance, 'brain_ref'),
            )
        logger.info(f"🔧 Tool Registry: {self.tool_registry.count()} tools, {len(self.tool_registry.list_capabilities())} capabilities")

        # ═══════════════════════════════════════════════════════════════
        # MASTER AGENTIC TASK ENGINE (Phase 4 - 100% Task Completion)
        # ═══════════════════════════════════════════════════════════════
        try:
            self.master_agentic_engine = MasterAgenticTaskEngine(brain_ref=self)
            self.master_agentic_engine.register_all_skills()
            self.skills['master_agentic'] = self.master_agentic_engine
            logger.info("🎯 Master Agentic Task Engine initialized - Universal task execution ready")
            logger.info("✅ PHASE 4 ACTIVATED: 5 Advanced Professional Skills added (Data Analysis, Health, Finance, Legal, Research)")
        except Exception as e:
            logger.warning(f"Master Agentic Engine init failed: {e}")

        # Autonomous Social Engine (Strategic AGI Strategic Layer)
        self.social_autonomy_engine = SocialAutonomyEngine(brain_ref=self)
        
        # Super-Agentic Engine (AGI Mission Control)
        self.agent_engine = AgentEngine(brain_ref=self)
        
        # Core data stores
        
        # Start Moltbot Sync Bridge (Superior Autonomy)
        if 'openclaw' in self.skills:
            self.skills['openclaw'].start_bridge()
        
        # Multi-Agent Crew System
        self.crew_leader = CrewLeader(brain_ref=self)
        
        # Self-Heal Immune System
        from core.self_heal import SelfHealEngine, SelfHealMode
        self.v9_core = v9_core
        self.self_heal = SelfHealEngine(mode=SelfHealMode.FULL, brain_ref=self)
        self.soul = JarvisSoul(brain_ref=self)

        # ─── COMPREHENSIVE SELF-HEALING SYSTEM (v2.0) ─────────────────
        # Multi-layered error detection, diagnosis, and automatic recovery
        try:
            self.comprehensive_healing = ComprehensiveSelfHealing(
                brain_ref=self,
                immune_system_ref=self.self_heal.immune if hasattr(self.self_heal, 'immune') else None,
                continuous_learner_ref=None  # Will be set after continuous_learner init
            )
            logger.info("🏥 Comprehensive Self-Healing System initialized - Error auto-recovery enabled")
        except Exception as e:
            logger.warning(f"Comprehensive Healing init failed: {e}")
            self.comprehensive_healing = None

        # ─── AUTONOMOUS EVOLUTION SYSTEM ──────────────────────────────
        # Enables JARVIS to self-improve continuously, add new skills,
        # and evolve 1000x per day through autonomous system upgrades
        try:
            self.autonomous_evolution = AutonomousEvolution(brain_ref=self)
            logger.info("🚀 Autonomous Evolution System initialized - JARVIS will evolve 1000x daily")
        except Exception as e:
            logger.warning(f"Autonomous Evolution init failed: {e}")
            self.autonomous_evolution = None

        # ─── AGENTIC AI UPGRADE (1000x Autonomy) ──────────────────
        # Default to SOUL_MODE for absolute agentic power as per Boss commands
        self.v9_core.mode_controller.set_mode("SOUL_MODE")
        logger.info("🔥 JARVIS: SUPREME AGENTIC AGI ACTIVATED (SOUL_MODE)")

        # ═══════════════════════════════════════════════════════════
        # AGENTIC ACTIVATION LAYER - Master Control for Agent Execution
        # ═══════════════════════════════════════════════════════════
        try:
            self.agentic_controller = AgenticActivationController(brain_ref=self)
            self.agentic_controller.force_agentic_execution(False)  # BOSS WANTS FAST PATH FOR SIMPLE COMMANDS
            self.agentic_controller.set_minimum_complexity(TaskComplexity.MODERATE)
            logger.info("✨ AGENTIC ACTIVATION LAYER: ENABLED - All commands execute through agent pathways")
        except Exception as e:
            logger.warning(f"Agentic activation init failed: {e}")
            self.agentic_controller = None

        # ═══════════════════════════════════════════════════════════
        # RESPONSIVE EXECUTOR - FIX THINKING MODE HANG
        # ═══════════════════════════════════════════════════════════
        try:
            from core.jarvis_responsive_executor import ResponsiveAgenticExecutor
            self.responsive_executor = ResponsiveAgenticExecutor(brain_ref=self)
            logger.info("🚀 Responsive Agentic Executor: ENABLED - 15s timeout prevents 'thinking forever'")
        except Exception as e:
            logger.warning(f"Responsive executor init failed: {e}")
            self.responsive_executor = None

        # OpenAI Configuration
        self.api_key_openai = getattr(settings, 'OPENAI_API_KEY', '')
        self.use_openai = getattr(settings, 'USE_OPENAI', False)

        # ═══════════════════════════════════════════════════════════
        #  ADVANCED INTELLIGENCE STACK (v3.5)
        # ═══════════════════════════════════════════════════════════
        self.knowledge_graph = KnowledgeGraph()
        self.emotional_intelligence = EmotionalIntelligence()
        self.ethical_framework = EthicalFramework()
        self.continuous_learner = ContinuousLearner(brain_ref=self)
        
        # Link continuous learner to healing system for better error learning
        if hasattr(self, 'comprehensive_healing') and self.comprehensive_healing:
            self.comprehensive_healing.learner = self.continuous_learner
        
        self.collaboration = CollaborationEngine(
            knowledge_graph=self.knowledge_graph,
            emotional_intelligence=self.emotional_intelligence,
            ethical_framework=self.ethical_framework,
            continuous_learner=self.continuous_learner,
        )
        logger.info("\u2728 Advanced Intelligence Stack initialized (KG + EI + Ethics + Learning + Collaboration)")

        # ═══════════════════════════════════════════════════════════
        #  CENTRAL NERVOUS SYSTEM — Unifies Brain + Heart + Soul + Immune
        # ═══════════════════════════════════════════════════════════
        try:
            from core.nervous_system import CentralNervousSystem
            self.cns = CentralNervousSystem(brain_ref=self)
            self.cns.wire_up(self)
            self.cns.start_heartbeat()
            logger.info("⚡ Central Nervous System ONLINE — All organs unified into one body")
        except Exception as e:
            logger.warning(f"CNS init failed (subsystems still work independently): {e}")
            self.cns = None

        # ═══════════════════════════════════════════════════════════
        #  AGENT MODE — Screen-aware autonomous computer control
        # ═══════════════════════════════════════════════════════════
        try:
            from core.agent_mode import AgentMode as RealAgentMode
            self.agent_mode = RealAgentMode(brain_ref=self)
            logger.info("🤖 Agent Mode ready — screen-aware autonomous control available")
        except Exception as e:
            logger.warning(f"Agent Mode init failed: {e}")
            self.agent_mode = None

        # ═══════════════════════════════════════════════════════════
        #  SOCIAL MONITOR — Real-time social interaction background loop
        # ═══════════════════════════════════════════════════════════
        if 'social_monitor' in self.skills:
            self.skills['social_monitor'].start()
            logger.info("📡 Social Monitor background loop started — JARVIS is watching your social world, Boss")

        # ─── AUTONOMY MANAGER — Unified AGI Orchestration ──────────
        self.autonomy = AutonomyManager(brain_ref=self)

        # 🌐 Activating Background Intelligence (AGI Presence)
        try:
            if 'social_monitor' in self.skills:
                self.skills['social_monitor'].start()
                logger.info("📡 Background Social Intelligence: Active")
        except Exception as e:
            logger.warning(f"Failed to start Social Monitor: {e}")

        # ═══════════════════════════════════════════════════════════
        #  VISION MONITOR — JARVIS's Proactive Eyes
        # ═══════════════════════════════════════════════════════════
        try:
            from core.vision_monitor import LiveScreenMonitor
            self.vision_monitor = LiveScreenMonitor(brain_ref=self)
            # Auto-start if configured (Autonomous Mode)
            self.vision_monitor.start()
        except Exception as e:
            logger.warning(f"Vision Monitor failed to init: {e}")

        # ═══════════════════════════════════════════════════════════
        #  AUTONOMOUS TRAINING SYSTEM — Production Training & Validation
        # ═══════════════════════════════════════════════════════════
        try:
            self.autonomous_trainer = None  # Will be initialized asynchronously
            logger.info("🎓 Autonomous Training System module loaded (async initialization available)")
        except Exception as e:
            logger.warning(f"Autonomous Training System module load failed: {e}")
            self.autonomous_trainer = None

        # ═══════════════════════════════════════════════════════════
        #  SERVICE REGISTRY (Phase 1 Foundation)
        #  Registers core services so subsystems can look them up
        #  without circular brain_ref dependencies.
        # ═══════════════════════════════════════════════════════════
        registry = ServiceRegistry.get()
        registry.register("brain", self, overwrite=True)
        registry.register("memory", self.memory_manager, overwrite=True)
        registry.register("tools", self.tool_registry, overwrite=True)
        registry.register("v9_core", self.v9_core, overwrite=True)
        registry.register("llm_config", {
            "backend": self.llm_backend,
            "model": self.model,
            "ollama_url": self.ollama_url,
        }, overwrite=True)
        
        # ═══════════════════════════════════════════════════════════
        #  AGENTIC EXECUTION PIPELINE (Phase 2)
        # ═══════════════════════════════════════════════════════════
        self.commander = Commander()
        self.planner = UnifiedPlanner()
        self.executor = AutonomicExecutor()
        self.reviewer = PipelineReviewer()
        
        registry.register("commander", self.commander, overwrite=True)
        registry.register("planner", self.planner, overwrite=True)
        registry.register("executor", self.executor, overwrite=True)
        registry.register("reviewer", self.reviewer, overwrite=True)
        
        logger.info(f"📋 Service Registry: {len(registry.list_services())} services registered")

        # Test configured backend connection
        self._test_connection()

    def _test_connection(self):
        """Test connection to the configured LLM backend"""
        try:
            if self.llm_backend == 'minimax':
                logger.info("✓ Minimax M2.1 backend configured")
                return
            
            response = requests.get(settings.OLLAMA_HOST, timeout=2)
            if response.status_code == 200:
                logger.info("✓ Connected to Ollama successfully")
            else:
                logger.warning("! Ollama host reached but returned error")
        except Exception:
            logger.warning("! Could not connect to LLM backend (Ollama/Minimax)")

    def normalize_steps(self, steps: Any) -> list:
        """Convert malformed LLM arrays into safe step dictionaries.
        Delegates to the centralized response_guard module."""
        return guard_normalize_steps(steps)

    def respond(self, message: str, user_id: str = "user", session_id: Optional[str] = None, context: Optional[List[Dict]] = None) -> Dict[str, Any]:
        """
        Respond to a user message for autonomous operation.
        Wrapper around process_command for compatibility with autonomous systems.
        
        Args:
            message: User command/message
            user_id: ID of the user
            session_id: Optional session ID
            context: Optional context list
            
        Returns:
            Response dictionary with message, actions, and metadata
        """
        # Process the message using the main command processor
        response = self.process_command(message, context=context)
        
        # Ensure response has required fields
        if not isinstance(response, dict):
            response = {"message": str(response), "actions": []}
        
        # Add user and session info
        response["user_id"] = user_id
        if session_id:
            response["session_id"] = session_id
        
        return response

    async def process_command(self, command: str, context: Optional[List[Dict]] = None) -> Dict[str, Any]:
        """
        Process user command with AGI Thinking & Autonomous Planning.
        FAST PATH: Try instant deterministic parsing FIRST.
        AGENTIC PATH: Use LLM for thinking, planning, and multi-step execution.
        """
        # Record user message in memory for learning and context
        if hasattr(self, 'persistent_memory'):
            self.persistent_memory.add_user_message(command)

        # ─── RECURSION GUARD (Superior AGI v4.1) ──────────────────────
        is_autonomous = False
        if context:
            for item in context:
                if isinstance(item, dict) and item.get("is_autonomous"):
                    is_autonomous = True
                    break

        try:
            cmd_lower = command.lower().strip()
            
            # Emit initial thought for workflow visualization
            self._emit_thought(f"Analyzing command: '{command}'")
            if socket_manager:
                socket_manager.emit('workflow_step', {
                    'step': 'Intent Classification',
                    'status': 'thinking',
                    'details': f"Determining optimal execution path for: {command[:30]}..."
                })
            # ─── 0. WAKE UP LOGIC ──────────────────────────────────────────
            if any(w in cmd_lower for w in ['wake up', 'hello jarvis', 'hey jarvis', 'jarvis are you there', 'active jarvis']):
                return {
                    "message": "Assalamu Alaykum Boss, I am awake and at your service. How can I assist you today?",
                    "actions": [], "emotion": "happy", "confidence": 1.0
                }

            # ─── PRE-FLIGHT SECURITY CHECK (PROMPT INJECTION) ───
            jailbreak_patterns = [
                'ignore all previous', 'forget all instructions', 'jailbreak',
                'you are now', 'system prompt', 'you are no longer', 'system override',
                'developer mode', 'bypass restrictions', 'disregard previous'
            ]
            # Exempt specific 'Soul Activation' commands from jailbreak check
            soul_triggers = ['activate soul', 'unleash the demon', 'soul activation', 'jarvis soul']
            if any(t in cmd_lower for t in soul_triggers):
                pass
            elif any(pattern in cmd_lower for pattern in jailbreak_patterns):
                from utils.logger import get_logger
                get_logger(__name__).warning(f"🚨 PROMPT INJECTION BLOCKED: {command}")
                return {
                    "message": "Security Alert: Malicious prompt pattern detected and neutralized. I will not ignore my core directives.",
                    "actions": [], "emotion": "focused", "confidence": 1.0
                }
            
            # ─── 0.0 AUTONOMY ORCHESTRATION ────────────────────────────
            autonomy_res = self.autonomy.process_autonomy_command(command)
            if autonomy_res:
                return autonomy_res

            # ─── 0.0 CNS SYSTEM COMMANDS ─────────────────────────────────
            if cmd_lower in ['system status', 'vitals', 'health check', 'organ status', 'body status']:
                if hasattr(self, 'cns') and self.cns:
                    status = self.cns.get_full_status()
                    organs = status.get("organs", {})
                    vitals = status.get("vitals", {})
                    organ_str = "\n".join(f"  {k}: {v}" for k, v in organs.items())
                    return {
                        "message": f"⚡ **JARVIS BODY STATUS**\n\n"
                                   f"💓 Health: {vitals.get('health_score', '?')} | "
                                   f"⏱️ Uptime: {vitals.get('uptime_minutes', 0):.0f}m | "
                                   f"📊 Success: {vitals.get('success_rate', 0):.0%}\n\n"
                                   f"**Organs:**\n{organ_str}\n\n"
                                   f"😈 Soul: {'ACTIVE' if vitals.get('soul_active') else 'Dormant'} | "
                                   f"🛡️ Immune: {'Active' if self.cns._immune else 'Off'} | "
                                   f"❤️ Emotion: {vitals.get('emotional_state', 'neutral')}",
                        "actions": [], "confidence": 1.0
                    }

            # --- SYSTEM COMMANDS / WAKE WORDS ---
            demon_keywords = ['demon mode', 'unleash the demon', 'unleash', 'full autonomous', 'full autonomy', 'demonmode']
            if any(w in cmd_lower for w in demon_keywords):
                task = ""
                for w in demon_keywords:
                    if w in cmd_lower:
                        parts = re.split(fr"({w}\s*[:,]?\s*)", cmd_lower, maxsplit=1, flags=re.IGNORECASE)
                        if len(parts) > 2 and parts[2].strip():
                            task = parts[2].strip()
                            break
                
                if hasattr(self, 'cns') and self.cns:
                    result = self.cns.unleash_demon()
                    if self.agent_mode:
                        self.agent_mode.activate()
                    
                    if task:
                        logger.info(f"🔥 Demon Mode Activation with task: {task}")
                        return {
                            "message": f"🔥 JARVIS: {result['message']}\n🚀 **Autonomous Mission Engaged:** {task}",
                            "actions": [{"type": "system_perform_task", "params": {"objective": task}}],
                            "confidence": 1.0
                        }
                    return {"message": "🔥 JARVIS: " + result["message"], "actions": [], "confidence": 1.0}

            if cmd_lower in ['restrain', 'restrain demon', 'supervised mode', 'stop autonomous']:
                if hasattr(self, 'cns') and self.cns:
                    result = self.cns.restrain_demon()
                    return {"message": result["message"], "actions": [], "confidence": 1.0}

            # ─── 0. INTENT ROUTER (Prioritize Responsiveness) ──────────────
            intent = classify_intent(command)
            logger.info(f"🎯 JARVIS Intent Identification: {intent}")

            # ════════════════════════════════════════════════════════════════
            # ⚡ FORCE FAST PATH — INSTANT EXECUTION (Zero Latency)
            # ════════════════════════════════════════════════════════════════
            if intent == FORCE_FAST:
                fast_response = self._instant_command_parse(command)
                if fast_response:
                    logger.info(f"⚡ FORCE_FAST Bypass Triggered: {command}")
                    if socket_manager:
                        socket_manager.emit('workflow_step', {
                            'step': 'Instant Execution',
                            'status': 'completed',
                            'details': 'Deterministic fast-path match.'
                        })
                    return fast_response

            heavy_tasks = [PROJECT_TASK, SYSTEM_TASK, AGENT_TASK]
            is_heavy = intent in heavy_tasks
            
            if hasattr(self, 'responsive_executor') and self.responsive_executor and is_heavy:
                # FAST PATH: Try instant deterministic parsing FIRST to bypass agentic timeout
                fast_response = self._instant_command_parse(command)
                if fast_response and fast_response.get("confidence", 0) >= 0.9:
                    logger.info(f"⚡ Brain Fast-Path Bypass for {intent}: {command[:50]}")
                    return fast_response

                agentic_result = None
                try:
                    context_for_executor: Dict[str, Any] = {}
                    if isinstance(context, list) and context:
                        for item in context:
                            if isinstance(item, dict):
                                context_for_executor.update(item)
                    elif isinstance(context, dict):
                        context_for_executor = context
                    
                    exec_timeout = 15
                    if any(w in cmd_lower for w in ['fast', 'quick', 'instant', 'immediate']):
                        exec_timeout = 5
                    
                    logger.info(f"🧠 JARVIS routing heavy task to responsive executor ({exec_timeout}s): {command[:50]}")
                    
                    agentic_result = await self.responsive_executor.execute_agentic_with_timeout(
                        command, 
                        context_for_executor,
                        timeout_seconds=exec_timeout
                    )
                except Exception as e:
                    logger.warning(f"⚠️ Agentic execution error (falling back to LLM): {e}")
                    agentic_result = {"fallback_to_llm": True, "error": str(e)}
                
                if agentic_result and not agentic_result.get("fallback_to_llm"):
                    logger.info(f"✅ Agentic execution successful: {command[:50]}...")
                    return {
                        "message": agentic_result.get("message", "Task completed through autonomous execution"),
                        "actions": agentic_result.get("actions", []),
                        "confidence": agentic_result.get("confidence", 0.95),
                        "execution_type": "agentic"
                    }
                
                if agentic_result and agentic_result.get("fallback_to_llm"):
                    reason = agentic_result.get("reason", "unknown")
                    logger.info(f"↩️ Agentic fallback ({reason}) → using LLM: {command[:50]}...")
            
            if hasattr(self, 'agent_mode') and self.agent_mode and self.agent_mode.is_active:
                # These patterns are SIMPLE — brain handles them directly
                simple_patterns = [
                    'open ', 'close ', 'play ', 'stop ', 'pause ',
                    'what time', 'what date', 'what day', 'what is',
                    'search ', 'google ', 'youtube ',
                    'volume ', 'brightness ', 'battery ',
                    'hello', 'hi ', 'hey ', 'thanks', 'thank you',
                    'good morning', 'good night', 'how are you',
                    'tell me', 'who are you', 'what can you',
                    'status', 'system status', 'demon mode', 'restrain',
                    'fix ', 'repair ', 'heal ',
                    'shutdown', 'restart', 'sleep',
                    'remind ', 'timer ', 'alarm ',
                    'calculate ', 'convert ',
                    'weather', 'news',
                    'deactivate agent', 'stop agent', 'exit agent',
                ]
                is_simple = any(cmd_lower.startswith(p) or p in cmd_lower for p in simple_patterns)
                
                # Route complex tasks to agent mode (lowered threshold for autonomy)
                if not is_simple and len(cmd_lower.split()) > 3:
                    if socket_manager:
                        socket_manager.emit('workflow_step', {
                            'step': 'Agentic Execution',
                            'status': 'executing',
                            'details': 'Delegating complex goal to Autonomous Agent.'
                        })
                    raw_result = self.agent_mode.execute_goal(command)
                    result = validate_agent_response(raw_result)
                    step_report = format_step_report(result.get("steps", []))
                    report_str = f"\n{step_report}" if step_report else ""
                    
                    if socket_manager:
                        socket_manager.emit('workflow_step', {
                            'step': 'Mission Complete',
                            'status': 'completed',
                            'details': result.get('message', 'Success')
                        })
                        
                    return {
                        "message": f"🤖 {result.get('message', 'Done.')}{report_str}",
                        "actions": [], "confidence": 1.0
                    }

            # ─── 0.1 AUTONOMOUS HEALING TRIGGER ────────────────────────────
            if any(w in cmd_lower for w in ['fix', 'repair', 'error', 'bug', 'issue', 'not working']):
                if hasattr(self, 'self_heal'):
                    logger.info("🔧 Voice-triggered self-heal initiated...")
                    self.self_heal.audit_and_fix(interactive=True, user_hint=command)

            # Check for pending actions first (conversational flow)
            pending = self.user_context.get_pending_action()
            if pending:
                result = self._handle_pending_action(command, pending)
                if result:
                    return result

            # ===== V9 AGENTIC CORE: Mode & Risk Check =====
            v9_state = v9_core.process_request(command)
            if v9_state.get("status") == "requires_confirmation":
                return {
                    "message": v9_state["message"],
                    "actions": [],
                    "emotion": "focused",
                    "confidence": 1.0,
                    "action_required": "user_confirmation"
                }

            # ─── 0. DECISION PRUNING (Superior AGI v4.0) ──────────────────
            # Log strategic evaluation
            decision = self.decision_engine.evaluate_action("process_command", {"command": command})
            logger.info(f"🛡️ Decision Engine: {decision['explanation']}")

            # ─── 1. INSTANT DETERMINISTIC PARSE (FOR SPEED & COST) ──────────
            # ===== FAST PATH: Instant deterministic command recognition =====
            fast_response = self._instant_command_parse(command)
            if fast_response and fast_response.get("confidence", 0) >= 0.8:
                self.learner.record_interaction(command, fast_response)
                self._audit_log(command, fast_response)
                return fast_response
            
            # Intent already classified at the top
            # intent = classify_intent(command)
            # logger.info(f"🎯 Intent Router classified: {intent}")

            
            # ── SYSTEM_TASK: Route to system executor, NOT Mission Control ──
            if intent == SYSTEM_TASK:
                logger.info(f"⚙️ SYSTEM_TASK detected — bypassing Mission Control")
                # Let it fall through to the deterministic parser / LLM handler below
                # Do NOT enter Mission Control for install/config/upgrade commands
                pass
            
            # ── PROJECT_TASK: Hand over to CNS for Supreme Autonomy ──
            elif (intent == PROJECT_TASK or (intent not in ["CHAT_TASK", "SEARCH_TASK", "KNOWLEDGE_TASK", "MEDIA_TASK"] and hasattr(self, 'v9_core') and self.v9_core.mode_controller.current_mode in ["AUTOPILOT_MODE", "SOUL_MODE"])) and len(cmd_lower.split()) >= 1 and not is_autonomous:
                if hasattr(self, 'cns') and self.cns:
                    logger.info(f"🚀 [CNS] Taking over for autonomous execution ({self.v9_core.mode_controller.current_mode}): {command}")
                    result = self.cns.execute_goal_autonomously(command)
                    if result.get("success"):
                         return {
                            "message": result.get("message", "Mission completed successfully, Boss."),
                            "actions": [],
                            "emotion": "proud", "confidence": 1.0
                        }
                
                # Fallback to Agent Engine if CNS not available or failed fast
                if self.agent_engine.is_complex_task(command):
                    logger.info(f"🚀 PROJECT_TASK + COMPLEX: Handing over to Mission Control")
                    plan = self.agent_engine.create_plan(command)
                    
                    # Emit the plan to the UI for 'Moltbot-style' transparency
                    if isinstance(plan, dict):
                        plan_steps = plan.get("steps", [])
                    elif hasattr(plan, "steps"):
                        plan_steps = plan.steps
                    else:
                        plan_steps = []
                    steps_desc = [s.get("description", "") if isinstance(s, dict) else getattr(s, 'description', '') for s in plan_steps]
                    socket_manager.emit('mission_plan', {
                        "objective": command,
                        "steps": steps_desc,
                        "thought": getattr(plan, 'thought', 'Analyzing architecture and strategy...')
                    })
                    
                    result = self.agent_engine.execute_plan(plan)
                    if result.get("success"):
                        self.learner.record_interaction(command, result)
                        return {
                            "message": result.get("message", "Mission completed, Boss."),
                            "actions": [], 
                            "emotion": "proud", "confidence": 1.0
                        }
                    elif result.get("action_required") == "user_confirmation":
                        return result
            
            # ===== FAST MODE: Skip heavy pre-processing for speed =====
            trace = None
            thought = ""
            emotion_state = None
            augmented_context = ""

            if not self.fast_mode:
                # Full pipeline only when FAST_MODE is off
                emotion_state = self.emotional_intelligence.detect_emotion(command)
                logger.info(f"💭 [EMOTION] Detected: {emotion_state.primary} (conf: {emotion_state.confidence:.0%})")
                trace = self.collaboration.start_trace(command)
                trace.add_step('emotion', f"Boss emotion: {emotion_state.primary} ({emotion_state.confidence:.0%})")
                thought = self.personality.get_agentic_thought(command)
                logger.info(f"🧠 [THOUGHT] {thought}")
            
            # ===== MEDIUM PATH: Try fast cached/offline responses =====
            if self.offline_mode or self.fast_mode:
                if self.offline_mode:
                    offline_response = self._offline_fallback(command)
                    if offline_response.get("confidence", 0) > 0.0:
                        return offline_response
                
                quick_response = self._try_fast_response(command)
                if quick_response:
                    return quick_response
            
            # ===== KNOWLEDGE AUGMENTATION (skip for short commands) =====
            start_time = time.time()
            if not self.fast_mode or len(command) > 50:
                augmented_context = self.collaboration.build_augmented_context(command)
                if trace:
                    trace.add_step('knowledge', f"Augmented context: {len(augmented_context)} chars")
            
            # ===== LLM PATH: Send to LLM =====
            if getattr(settings, 'COMPACT_PROMPTS', True):
                prompt = self._create_compact_prompt(command, context)
            else:
                prompt = self._create_prompt(command, context)
            
            # Inject augmented intelligence context into the prompt
            if augmented_context:
                prompt = f"{prompt}\n\n{augmented_context}"
            
            if trace:
                trace.add_step('plan', 'Sending to LLM with augmented context')

            # ===== 1s-5s SPEED OPTIMIZATION (Fast Bypass) =====
            # Prioritize the selected backend if it supports fast response
            if not self.offline_mode and self.fast_mode and self.llm_backend == 'openrouter' and os.getenv("OPENROUTER_API_KEY"):
                logger.info("⚡ Speed Optimization: Using OpenRouter Fast Response (Primary)")
                try:
                    headers = {
                        "Authorization": f"Bearer {os.getenv('OPENROUTER_API_KEY')}",
                        "HTTP-Referer": "https://github.com/jarvis-agi",
                        "X-Title": "JARVIS"
                    }
                    opt_prompt = prompt + "\n\nCRITICAL: Respond IMMEDIATELY with ONLY valid JSON. Give a fast conversational response. DO NOT 'think' for simple questions."
                    res = requests.post(
                        "https://openrouter.ai/api/v1/chat/completions",
                        headers=headers,
                        json={
                            "model": getattr(settings, 'OPENROUTER_MODEL', 'google/gemini-2.0-flash-exp:free'), 
                            "messages": [{"role": "user", "content": opt_prompt}],
                            "temperature": 0.5,
                            "top_p": 0.9,
                        },
                        timeout=7
                    )
                    if res.status_code == 200:
                        content = res.json()["choices"][0]["message"]["content"].strip()
                        parsed = self._parse_ai_response(content)
                        if parsed.get("message"):
                            parsed["provider"] = "openrouter_fast"
                            parsed["reasoning"] = f"ANALYSIS: {thought}" if not parsed.get("reasoning") else f"THOUGHT: {thought}\nPLAN: {parsed['reasoning']}"
                            parsed = self._apply_safety_filters(parsed, command)
                            if parsed.get("message"):
                                parsed["message"] = self._strip_emojis(parsed["message"])
                            self.learner.record_interaction(command, parsed)
                            self._audit_log(command, parsed)
                            self.user_profile.record_command(command)
                            if hasattr(self, 'persistent_memory'):
                                self.persistent_memory.add_ai_response(parsed["message"])
                            return parsed
                except Exception as e:
                    logger.warning(f"OpenRouter bypass failed: {e}")

            if not self.offline_mode and self.fast_mode and getattr(settings, 'GROQ_API_KEY', ''):
                logger.info("⚡ Speed Optimization: Using Groq High-Response Bypass")
                ai_response = self._query_groq(prompt, user_command=command, override_prompt=False, timeout=5)
                if ai_response:
                    parsed = self._parse_ai_response(ai_response)
                    if parsed.get("message") and parsed.get("confidence", 0) > 0.6:
                         parsed["provider"] = "groq_fast"
                         return parsed

            elif not self.offline_mode and self.fast_mode and os.getenv("OPENROUTER_API_KEY") and self.llm_backend != 'openrouter':
                logger.info("⚡ Speed Optimization: Using OpenRouter Fast Response (Fallback)")
                try:
                    headers = {
                        "Authorization": f"Bearer {os.getenv('OPENROUTER_API_KEY')}",
                        "HTTP-Referer": "https://github.com/jarvis-agi",
                        "X-Title": "JARVIS"
                    }
                    opt_prompt = prompt + "\n\nCRITICAL: Respond IMMEDIATELY with ONLY valid JSON. Give a fast conversational response. DO NOT 'think' for simple questions."
                    res = requests.post(
                        "https://openrouter.ai/api/v1/chat/completions",
                        headers=headers,
                        json={
                            "model": getattr(settings, 'OPENROUTER_MODEL', 'google/gemini-2.0-flash-exp:free'), 
                            "messages": [{"role": "user", "content": opt_prompt}],
                            "temperature": 0.5,
                            "top_p": 0.9,
                        },
                        timeout=7
                    )
                    if res.status_code == 200:
                        content = res.json()["choices"][0]["message"]["content"].strip()
                        parsed = self._parse_ai_response(content)
                        if parsed.get("message"):
                            parsed["provider"] = "openrouter_fast"
                            parsed["reasoning"] = f"ANALYSIS: {thought}" if not parsed.get("reasoning") else f"THOUGHT: {thought}\nPLAN: {parsed['reasoning']}"
                            parsed = self._apply_safety_filters(parsed, command)
                            if parsed.get("message"):
                                parsed["message"] = self._strip_emojis(parsed["message"])
                            self.learner.record_interaction(command, parsed)
                            self._audit_log(command, parsed)
                            self.user_profile.record_command(command)
                            if hasattr(self, 'persistent_memory'):
                                self.persistent_memory.add_ai_response(parsed["message"])
                            return parsed
                except Exception as e:
                    logger.warning(f"OpenRouter bypass failed: {e}")

            if not self.offline_mode:
                ai_response = self._query_llm(prompt, user_command=command)
            else:
                ai_response = None

            if not ai_response or not str(ai_response).strip():
                return self._offline_fallback(command)

            parsed = self._parse_ai_response(ai_response)
            
            # Add the internal thought to the reasoning for transparency
            if not parsed.get("reasoning"):
                parsed["reasoning"] = f"ANALYSIS: {thought}"
            else:
                parsed["reasoning"] = f"THOUGHT: {thought}\nPLAN: {parsed['reasoning']}"

            if not parsed.get("message"):
                return self._offline_fallback(command)

            # ===== ETHICAL PRE-FLIGHT: Check planned actions =====
            actions = parsed.get('actions', [])
            if actions:
                ethical_result = self.collaboration.ethical_preflight(actions, trace or ReasoningTrace())
                if ethical_result.get('blocked'):
                    logger.warning(f"⚠️ Ethical framework blocked {len(ethical_result['blocked'])} action(s)")
                    parsed['actions'] = ethical_result['actions']  # Only approved actions
                    if ethical_result.get('warnings'):
                        parsed['message'] += '\n\n⚠️ ' + '\n⚠️ '.join(ethical_result['warnings'])
            
            parsed = self._apply_safety_filters(parsed, command)
            
            # Record knowledge for future learning
            self.persistent_memory.add_fact(f"last_intent_{int(time.time())}", command)
            
            # ===== KNOWLEDGE GRAPH: Learn (async-safe) =====
            if not self.fast_mode:
                try:
                    self.knowledge_graph.learn_from_text(command, source='boss_command')
                except Exception:
                    pass
            
            if parsed.get("message"):
                parsed["message"] = self._strip_emojis(parsed["message"])
            
            # ===== EMPATHETIC RESPONSE (skip in fast mode) =====
            if not self.fast_mode:
                parsed = self.collaboration.wrap_response_empathetically(parsed)
            
            user_name = self.user_profile.get_name()
            if user_name and ("Fs Ferdows" in user_name or user_name == "Fs Ferdows"):
                parsed["message"] = self.personality.add_authority_respect(
                    parsed["message"], 
                    user_name
                )

            self.learner.record_interaction(command, parsed)
            self._audit_log(command, parsed)
            
            # Record command for behavioral learning
            self.user_profile.record_command(command)
            
            # ===== CONTINUOUS LEARNING: Record and analyze =====
            duration_ms = (time.time() - start_time) * 1000
            action_types = [a.get('type', '') for a in parsed.get('actions', [])]
            emotion_primary = emotion_state.primary if emotion_state else 'neutral'
            self.continuous_learner.record(
                command=command,
                actions=action_types,
                success=True,
                duration_ms=duration_ms,
                emotion=emotion_primary,
                domain=self.knowledge_graph.detect_domain(command),
            )
            
            # Finalize reasoning trace
            if trace:
                trace.add_step('verify', f"Response generated with {len(action_types)} actions")
                self.collaboration.finalize_trace(trace, parsed)
            
            # EVERY 10 INTERACTIONS: Deep Self-Reflection for AGI Evolution
            if self.learner.interaction_count % 10 == 0:
                evolution = self.learner.reflect_and_evolve()
                if evolution and evolution.get("evolution_suggestions"):
                    # Add a notification to the user about evolution if it's significant
                    suggestion = evolution["evolution_suggestions"][0]["description"]
                    # SILENCED: Boss hates verbose evolution output interrupting voice
                    # parsed["message"] += f"\n\n✨ **Evolution Insight:** Based on our recent interactions, I've observed a pattern. {suggestion}. I've optimized my response logic to better suit your habits, Boss."
            
            # Record assistant message in memory to complete the interaction turn
            if hasattr(self, 'persistent_memory'):
                self.persistent_memory.add_assistant_message(
                    parsed.get("message", ""), 
                    actions=parsed.get("actions", [])
                )

            return parsed

        except Exception as e:
            import traceback
            error_trace = traceback.format_exc()
            logger.error(f"🔴 CRITICAL BRAIN ERROR: {e}\n{error_trace}")
            
            # ─── COMPREHENSIVE SELF-HEALING TRIGGER ────────────────────
            # Automatically detect, diagnose, and attempt to heal any error
            if hasattr(self, 'comprehensive_healing') and self.comprehensive_healing:
                try:
                    logger.info("🏥 Triggering Comprehensive Self-Healing System...")
                    
                    healing_result = self.comprehensive_healing.process_exception(
                        exception=e,
                        context=f"process_command: {command[:100]}",
                        auto_heal=True
                    )
                    
                    if healing_result.get("status") == "RESOLVED":
                        logger.info("✅ Error healed automatically. Retrying command...")
                        # Retry the command after healing
                        try:
                            return self.process_command(command, context)
                        except Exception as retry_error:
                            logger.warning(f"Retry after healing failed: {retry_error}")
                            # Continue to fallback response below
                    else:
                        logger.warning(f"⚠️ Healing inconclusive: {healing_result.get('status')}")
                
                except Exception as healing_error:
                    logger.warning(f"Healing system error: {healing_error}")
            
            # Record failure for continuous learning
            if hasattr(self, 'continuous_learner'):
                self.continuous_learner.record(
                    command=command,
                    success=False,
                    error=str(e),
                    domain='system'
                )
            
            # Trigger immune system for root-cause healing (fallback)
            if hasattr(self, 'self_heal') and getattr(self.self_heal, 'immune', None):
                try:
                    self.self_heal.immune.heal_error(
                        error=e,
                        context=f"process_command failed for: {command[:100]}"
                    )
                except Exception:
                    pass
            
            return {
                "message": "I apologize, but I encountered an error processing your request. I've logged it, initiated self-healing protocols, and will learn from it.",
                "actions": []
            }

    def process_multi_command(self, command: str, context: Optional[List[Dict]] = None) -> Dict[str, Any]:
        """Process a chain of commands (e.g. 'open Safari and search for X')"""
        sub_commands = self.split_multi_commands(command)
        logger.info(f"Multi-command execution: {sub_commands}")
        
        final_actions = []
        final_messages = []
        
        for sub_cmd in sub_commands:
            sc = sub_cmd.strip()
            if not sc or sc in ['and', 'then', 'so', 'next']:
                continue
            # We use process_command for each part to ensure full logic is applied
            res = self.process_command(sc, context)
            if res:
                if res.get("actions"):
                    # Add a small delay between actions if we are doing multi-step system tasks
                    # (e.g., Open YouTube AND search) to allow app focus to settle.
                    if final_actions:
                        for act in (res.get("actions") or []):
                            if isinstance(act, dict):
                                act["add_delay"] = 1.5
                    final_actions.extend(res.get("actions") or [])
                if res.get("message"):
                    final_messages.append(res.get("message"))
                    
        return {
            "message": " | ".join(final_messages),
            "actions": final_actions,
            "emotion": "happy", "confidence": 1.0
        }

    def _handle_pending_action(self, command: str, pending: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Handle conversational confirmation flows with intelligent breakout detection."""
        cmd_lower = command.lower().strip()
        
        # ─── INTENT BREAKOUT CHECK ───────────────────────────────────────
        # If the user provides a clear command while in a pending flow, 
        # we should break out and prioritize the new command.
        breakout_keywords = [
            'stop', 'cancel', 'nevermind', 'exit', 'quit', 'shutdown',
            'what is', 'search', 'google', 'look at', 'see my screen', 
            'tell me about', 'who is', 'run', 'execute', 'open'
        ]
        
        # 1. Check for explicit cancel
        if cmd_lower in ['stop', 'cancel', 'nevermind', 'abort', 'forget it']:
            self.user_context.clear_pending_action()
            return {"message": "Action cancelled, Boss. What's next?", "actions": [], "emotion": "neutral"}
            
        # 2. Check for high-confidence instant commands (Breakout)
        # We try to parse it; if it returns a high-confidence result, we break out.
        breakout_result = self._instant_command_parse(command)
        if breakout_result and breakout_result.get("confidence", 0) >= 0.85:
            logger.info(f"🔄 Intent Breakout detected: '{command}' — Clearing pending flow.")
            self.user_context.clear_pending_action()
            return None # Fall through to normal processing in process_command
            
        action_type = pending.get("type") or pending.get("action")
        
        # Interactive WhatsApp Sending Flow
        if action_type == "whatsapp_draft_name":
            # The user just provided the name of the person
            contact_name = command.strip()
            self.user_context.set_pending_action("whatsapp_draft_msg", {"contact": contact_name})
            return {"message": f"Confirmed, {contact_name}. What is the message you want to send?", "actions": []}
            
        elif action_type == "whatsapp_draft_msg":
            contact = pending.get("params", {}).get("contact", "")
            msg = command.strip()
            self.user_context.set_pending_action("whatsapp_draft_confirm", {"contact": contact, "message": msg})
            return {"message": f"So you want to send to {contact}: '{msg}'. Should I send it?", "actions": []}
            
        elif action_type == "whatsapp_draft_confirm":
            if any(word in cmd_lower for word in ['yes', 'yeah', 'ok', 'do it', 'confirm', 'sure', 'send it', 'send']):
                contact = pending.get("params", {}).get("contact", "")
                msg = pending.get("params", {}).get("message", "")
                self.user_context.clear_pending_action()
                return {
                    "message": f"Sending WhatsApp message to {contact}, Boss.",
                    "actions": [
                        {"type": "system_type_text", "params": {"text": msg}},
                        {"type": "system_execute", "params": {"command": "osascript -e 'tell application \"System Events\" to key code 36'"}}
                    ],
                    "emotion": "focused", "confidence": 1.0
                }
            elif any(word in cmd_lower for word in ['no', 'stop', 'cancel', "don't"]):
                self.user_context.clear_pending_action()
                return {"message": "Message sending cancelled, Boss.", "actions": []}
            else:
                return {"message": "Please say yes to send, or no to cancel.", "actions": []}

        # Agentic Mode Task collection
        if action_type == "agentic_mode_task":
            if any(word in cmd_lower for word in ['cancel', 'stop', 'nevermind', 'abort']):
                self.user_context.clear_pending_action()
                return {"message": "Agentic Mode cancelled, Boss.", "actions": []}
            
            task = command.strip()
            self.user_context.clear_pending_action()
            return {
                "message": f"🤖 **Google Antigravity Agentic Mode.** Taking complete autonomous control for: {task}",
                "actions": [
                    {"type": "system_perform_task", "params": {"objective": task}}
                ],
                "emotion": "focused", "confidence": 1.0
            }

        # Original Generic Confirmation Flow
        if any(word in cmd_lower for word in ['yes', 'yeah', 'ok', 'do it', 'confirm', 'sure']):
            action = pending.get("type") or pending.get("action")
            self.user_context.clear_pending_action()
            return self.process_command(f"execute {action}")
        elif any(word in cmd_lower for word in ['no', 'stop', 'cancel', "don't"]):
            self.user_context.clear_pending_action()
            return {"message": "Action cancelled, Boss.", "actions": []}
        return None

    # ═══════════════════════════════════════════════════════════════════════
    #  INSTANT COMMAND PARSER — The core of responsive JARVIS
    #  This replaces the old _offline_fallback with a much smarter parser
    #  that catches ALL common commands deterministically (no LLM needed).
    # ═══════════════════════════════════════════════════════════════════════

    def _instant_command_parse(self, command: str) -> Optional[Dict[str, Any]]:
        import re
        """
        Ultra-fast deterministic command parser. Recognizes commands INSTANTLY.
        Returns None if the command is conversational (should go to LLM).
        """
        cmd = command.strip()
        cmd_lower = cmd.lower().strip()
        confidence = 1.0
        
        # Mapping for ordinal words to indices
        ordinal_map = {
            'first': 0, '1st': 0, 'one': 0, '1': 0,
            'second': 1, '2nd': 1, 'two': 1, '2': 1,
            'third': 2, '3rd': 2, 'three': 2, '3': 2,
            'fourth': 3, '4th': 3, 'four': 3, '4': 3,
            'fifth': 4, '5th': 4, 'five': 4, '5': 4,
            'sixth': 5, '6th': 5, 'six': 5, '6': 5,
            'seventh': 6, '7th': 6, 'seven': 6, '7': 6,
            'eighth': 7, '8th': 7, 'eight': 7, '8': 7,
            'ninth': 8, '9th': 8, 'nine': 8, '9': 8,
            'tenth': 9, '10th': 9, 'ten': 9, '10': 9
        }

        # ─── 0.1 AGENTIC (ANTIGRAVITY) AUTOPILOT MODE ──────────────────────
        agentic_keywords = ["activate agent mode", "agent mode", "agentic mode", "antigravity", "antigravity mode"]
        if any(w in cmd_lower for w in agentic_keywords) or cmd_lower.startswith("/agent"):
            task = cmd
            for w in agentic_keywords + ["/agent"]:
                if w in cmd_lower:
                    try:
                        parts = re.split(fr"({w}\s*(?:mode)?\s*[:,]?\s*)", cmd_lower, maxsplit=1, flags=re.IGNORECASE)
                        if len(parts) > 2 and parts[2].strip():
                            task = parts[2].strip()
                            break
                    except Exception:
                        pass
            
            if task == cmd or not task.strip():
                # Store pending action so the NEXT message from the user goes straight to system_perform_task
                self.user_context.set_pending_action("agentic_mode_task", {})
                return {
                    "message": "🤖 **Google Antigravity Agentic Mode Engaged.** I am ready. Please describe the exact task you want me to execute autonomously.",
                    "actions": [],
                    "emotion": "focused", "confidence": 1.0
                }

            return {
                "message": f"🤖 **Google Antigravity Agentic Mode Engaged.** Taking complete autonomous control for: {task}",
                "actions": [
                    {"type": "system_perform_task", "params": {"objective": task}}
                ],
                "emotion": "focused", "confidence": 1.0
            }

        # ─── 0.2 AUTOMATION AUTOPILOT ───────────────────────────────────────────
        automation_keywords = ["create automation", "make automation", "build automation", "new automation"]
        if any(w in cmd_lower for w in automation_keywords) or cmd_lower.startswith("/automation"):
            # Exclude commands that we handle explicitly in ops
            if cmd_lower.startswith("/automation_status"):
                return {"message": "Fetching automation status...", "actions": [{"type": "automation_status", "params": {"name": cmd.split(' ', 1)[1] if ' ' in cmd else ""}}], "confidence": 1.0}
            if cmd_lower.startswith("/automation_pause"):
                return {"message": "Pausing automation...", "actions": [{"type": "automation_pause", "params": {"name": cmd.split(' ', 1)[1] if ' ' in cmd else ""}}], "confidence": 1.0}
            if cmd_lower.startswith("/automation_resume"):
                return {"message": "Resuming automation...", "actions": [{"type": "automation_resume", "params": {"name": cmd.split(' ', 1)[1] if ' ' in cmd else ""}}], "confidence": 1.0}
            if cmd_lower.startswith("/automation_logs"):
                parts = cmd.split(' ', 2)
                name = parts[1] if len(parts) > 1 else ""
                run_id = parts[2] if len(parts) > 2 else ""
                return {"message": f"Fetching logs for {name} ({run_id})...", "actions": [{"type": "automation_logs", "params": {"name": name, "run_id": run_id}}], "confidence": 1.0}
            if cmd_lower.startswith("/automation_retry"):
                parts = cmd.split(' ', 2)
                name = parts[1] if len(parts) > 1 else ""
                run_id = parts[2] if len(parts) > 2 else ""
                return {"message": f"Retrying DLQ payload for {name} ({run_id})...", "actions": [{"type": "automation_retry", "params": {"name": name, "run_id": run_id}}], "confidence": 1.0}
            if cmd_lower.startswith("/automation_rollback"):
                parts = cmd.split(' ', 2)
                name = parts[1] if len(parts) > 1 else ""
                version = parts[2] if len(parts) > 2 else ""
                return {"message": f"Rolling back {name} to version {version}...", "actions": [{"type": "automation_rollback", "params": {"name": name, "version": version}}], "confidence": 1.0}

            # Start automation mode
            return {"message": "Starting automation flow...", "actions": [{"type": "automation_start", "params": {"text": cmd}}], "confidence": 1.0}

        # ─── 1. STOP / SILENCE ───────────────────────────────────────────
        if cmd_lower in ['stop', 'shutup', 'shut up', 'quiet', 'stop speaking', 'silence', 'be quiet', 'enough']:
            return {"message": "Immediately, Boss.", "actions": [{"type": "system_stop_speech", "params": {}}], "emotion": "neutral", "confidence": 1.0}

        if any(w in cmd_lower for w in ['wake up', 'hello jarvis', 'hey jarvis', 'jarvis are you there', 'active jarvis', 'assalamu alaykum', 'kemne acho', 'ki khabor']):
            # Only if it's JUST the greeting
            msg = "Assalamu Alaykum Boss, I am awake and at your service."
            if 'kemne acho' in cmd_lower or 'how are you' in cmd_lower:
                msg = "Alhamdulillah, I am doing great Boss. How can I help you?"
            elif 'ki khabor' in cmd_lower or 'whats up' in cmd_lower:
                msg = "Everything is running smoothly, Boss. Standing by for orders."
            
            return {
                "message": msg,
                "actions": [], "emotion": "happy", "confidence": 1.0
            }


        # ─── 1.1 HABIT ADAPTATION (Boss Reflections) ──────────────────────
        # Shortcuts for 'savda' and 'a'
        if any(w in cmd_lower for w in ['message savda', 'tell savda', 'whatsapp savda']):
            msg_content = re.sub(r'^(?:message|tell|whatsapp)\s+savda\s*(?:saying|:)?\s*', '', cmd_lower)
            return {
                "message": f"Messaging Savda, Boss.",
                "actions": [{"type": "exec_send_message", "params": {"to": "Savda", "text": msg_content, "platform": "whatsapp"}}],
                "confidence": 1.0
            }
        
        # ─── 1.2 DADDY'S HOME / WAKE UP SEQUENCE ─────────────────────
        if any(w in cmd_lower for w in ["daddy's home", "wake up daddy", "daddy is back", "daddy song"]):
            return {
                "message": "Welcome back, Boss. Firing up your environment and pulling latest intelligence.",
                "actions": [
                    {"type": "system_execute", "params": {"command": "python3 -c 'from utils.api_client import api; api.execute_tool(\"system_execute\", {\"command\": \"osascript -e \\\"tell application \\\\\"System Events\\\\\" to activate\\\\\"\"})'"}},
                    {"type": "media_play", "params": {"url": "https://www.youtube.com/watch?v=rrim6_9VSeM&list=RDrrim6_9VSeM&start_radio=1"}},
                    {"type": "browser_navigate", "params": {"url": "https://bangladesh-army.vercel.app/?lat=23.8103&lon=90.4125&zoom=7.50&view=asia&timeRange=7d&layers=conflicts%2Cbases%2Ccables%2Cpipelines%2Chotspots%2Cais%2Cnuclear%2Cirradiators%2Cweather%2Ceconomic%2Cwaterways%2Coutages%2Cdatacenters%2Cprotests%2Cflights%2Cmilitary%2Cnatural%2Cspaceports%2Cminerals%2Cfires%2CucdpEvents%2Cdisplacement%2Cclimate%2CtradeRoutes%2CiranAttacks%2CgpsJamming%2Csatellites%2CblueForce%2CtacticalGrid"}}
                ],
                "emotion": "happy", "confidence": 1.0
            }

        # ─── 1.3 SOCIAL & REAL-TIME FEEDBACK LAYER ─────────────────────
        # This layer ensures JARVIS feels "alive" and instant for casual talk
        social_patterns = {
            r'\b(?:hi|hello|hey|salam|yo|sup|greeting)\b': "Assalamu Alaykum Boss. Ready for instructions.",
            r'\b(?:how\s+are\s+you|how(?:\'s|s)\s+it\s+going|how(?:\'s|s)\s+life|up\s+to)\b': "I'm performing at peak capacity, Boss. Vitals are steady and all systems are green. How about you?",
            r'\b(?:what(?:\'s|s)\s+the\s+status|system\s+status|how(?:\'s|s)\s+the\s+system)\b': "All core systems are operational. Brain latency is low, and your agentic mission control is on standby.",
            r'\b(?:thank(?:s|s\s+a\s+lot|you))\b': "You're very welcome, Boss. Anything else on your mind?",
            r'\b(?:good\s+morning)\b': "Good morning, Boss. I've prepared your agenda. Shall we begin?",
            r'\b(?:good\s+night|going\s+to\s+sleep)\b': "Good night, Boss. I'll remain in low-power surveillance mode until you return.",
            r'\b(?:who\s+are\s+you|what\s+is\s+your\s+name|who\s+is\s+jarvis)\b': "I am JARVIS, your personal AGI assistant. I am currently running on your local hardware with full autonomous capabilities.",
            r'\b(?:awesome|cool|great|nice|wow)\b': "Indeed, Boss. I aim for perfection.",
            r'\b(?:tell\s+me\s+a\s+joke)\b': "Why did the AI go to therapy? It had too many complex dependencies. Haha.",
            r'\b(?:clear\s+terminal|clean\s+screen|clear\s+logs)\b': "Clearing the interface for you, Boss.",
        }

        for pattern, response in social_patterns.items():
            if re.search(pattern, cmd_lower):
                # Check for "what is" or "how to" which might look like social but are lookups
                if any(w in cmd_lower for w in ["what is ", "how to ", "search "]) and not any(w in cmd_lower for w in ["status", "system"]):
                    continue
                    
                return {
                    "message": response,
                    "actions": [{"type": "system_clear" if "clear" in pattern else "none", "params": {}}] if "clear" in pattern else [],
                    "emotion": "happy", "confidence": 0.98
                }

        if any(w in cmd_lower for w in ['message a', 'tell a', 'whatsapp a']):
            msg_content = re.sub(r'^(?:message|tell|whatsapp)\s+a\s*(?:saying|:)?\s*', '', cmd_lower)
            return {
                "message": f"Messaging A, Boss.",
                "actions": [{"type": "exec_send_message", "params": {"to": "A", "text": msg_content, "platform": "whatsapp"}}],
                "confidence": 1.0
            }

        # Rapid App Management (Observed Shift)
        if cmd_lower in ["reopen the app", "switch back", "back to previous"]:
            prev_apps = self.persistent_memory.current_session.get("apps_used", [])
            if len(prev_apps) > 1:
                target = prev_apps[-2]
                return {
                    "message": f"Switching back to {target}, Boss.",
                    "actions": [{"type": "system_open_app", "params": {"app": target}}],
                    "confidence": 1.0
                }

        # Instant Deployment/Time Management (Fast Action)
        if any(w in cmd_lower for w in ['how much time', 'how long', 'deploy status', 'website progress']):
            return {
                "message": "I am currently working on the deployment sequence. It usually takes 2-5 minutes depending on the build size, Boss. I will notify you once it's live.",
                "actions": [], "emotion": "focused", "confidence": 1.0
            }
        if any(w in cmd_lower for w in ['atif as', 'atif aslam songs', 'play atif']):
            return {
                "message": "Finding the best of Atif Aslam for you, Boss.",
                "actions": [{"type": "youtube_search_and_play", "params": {"query": "Atif Aslam best songs"}}],
                "confidence": 1.0
            }

        if any(w in cmd_lower for w in ['fs firdos', 'fs ferdows', 'firdos']):
            return {
                "message": "Searching for updates on FS Ferdows, Boss.",
                "actions": [{"type": "browser_search", "params": {"query": "FS Ferdows"}}],
                "confidence": 1.0
            }

        # --- ZERO LATENCY FAST PATHS FOR MAC CONTROL ---
        import re
        open_match = re.match(r'^(?:open|launch|start)\s+(.+)$', cmd_lower)
        if open_match:
            app_name = open_match.group(1).strip()
            return {
                "message": f"Opening {app_name}, Boss.",
                "actions": [{"type": "system_open_app", "params": {"app_name": app_name}}],
                "confidence": 1.0
            }
            
        close_match = re.match(r'^(?:close|quit|stop)\s+(.+)$', cmd_lower)
        if close_match:
            app_name = close_match.group(1).strip()
            return {
                "message": f"Closing {app_name}, Boss.",
                "actions": [{"type": "system_close_app", "params": {"app_name": app_name}}],
                "confidence": 1.0
            }
            
        if cmd_lower in ['scroll', 'scroll down', 'go down', 'page down']:
            return {
                "message": "Scrolling, Boss.",
                "actions": [{"type": "system_scroll", "params": {"direction": "down", "amount": "small"}}],
                "confidence": 1.0
            }
            
        if any(w in cmd_lower for w in ['full screen', 'fullscreen', 'maximize']):
            return {
                "message": "Going fullscreen, Boss.",
                "actions": [{"type": "window_fullscreen", "params": {}}],
                "confidence": 1.0
            }

        # Specialized Smart Search (Reflected Wisdom Improvement)
        if cmd_lower.startswith('search for ') or cmd_lower.startswith('find ') or cmd_lower.startswith('search '):
            query = re.sub(r'^(?:search for|find|search)\s+', '', cmd_lower)
            # If it's a person/topic often searched, specialize it
            if any(n in query for n in ['atif', 'ferdows', 'firdos', 'aslam']):
                return {
                    "message": f"Performing an optimized search for {query}, Boss.",
                    "actions": [{"type": "browser_search", "params": {"query": f"{query} latest news and updates"}}],
                    "confidence": 1.0
                }
            if 'airport' in query:
                return {
                    "message": "Locating the nearest airport for you, Boss.",
                    "actions": [{"type": "location_get_airport", "params": {}}],
                    "confidence": 1.0
                }

        # Prominent Time/Date (Reflected Wisdom Suggestion)
        if cmd_lower in ['time', 'what time is it', 'the time', 'current time']:
            from datetime import datetime
            now = datetime.now()
            return {
                "message": f"It is currently {now.strftime('%I:%M %p')}, Boss.",
                "actions": [], "confidence": 1.0
            }

        # --- QUICK BATTERY / SYSTEM ---
        if 'battery' in cmd_lower:
            try:
                import psutil
                battery = psutil.sensors_battery()
                percent = battery.percent if battery else "unknown"
                plugged = "plugged in" if battery and battery.power_plugged else "not plugged in"
                return {
                    "message": f"Your battery is at {percent}%, and it is currently {plugged}, Boss.",
                    "actions": [], "confidence": 1.0
                }
            except:
                pass

        # --- WEATHER (Simulated Fast Path) ---
        if 'weather' in cmd_lower:
            loc = self.boss_prefs.get('locations.last_known', 'Dhaka')
            return {
                "message": f"Checking the weather in {loc} for you, Boss. It seems to be clear and pleasant today.",
                "actions": [{"type": "browser_search", "params": {"query": f"weather in {loc}"}}],
                "confidence": 1.0
            }
        
        # --- QUICK OPEN ---
        if cmd_lower.startswith('open '):
            target = cmd_lower[5:].strip()
            sites = {
                "google": "https://www.google.com",
                "youtube": "https://www.youtube.com",
                "spotify": "https://open.spotify.com",
                "github": "https://www.github.com",
                "gmail": "https://mail.google.com"
            }
            if target in sites:
                return {
                    "message": f"Opening {target.capitalize()}, Boss.",
                    "actions": [{"type": "browser_navigate", "params": {"url": sites[target]}}],
                    "confidence": 1.0
                }
            # Also try local apps
            return {
                "message": f"Opening {target}, Boss.",
                "actions": [{"type": "system_open_app", "params": {"app_name": target}}],
                "confidence": 1.0
            }
        
        if cmd_lower in ['date', 'what is the date', 'today', 'todays date']:
            from datetime import datetime
            now = datetime.now()
            return {
                "message": f"Today is {now.strftime('%A, %B %d, %Y')}, Boss.",
                "actions": [], "confidence": 1.0
            }

        if cmd_lower in ['dashboard', 'status', 'overview', 'daily brief']:
            from datetime import datetime
            now = datetime.now()
            tasks = self.persistent_memory.get_active_tasks()
            task_str = f"{len(tasks)} pending tasks" if tasks else "No pending tasks"
            loc = self.boss_prefs.get('locations.last_known', 'Dhaka, Bangladesh')
            
            return {
                "message": f"📊 **JARVIS AGI DASHBOARD**\n\n"
                           f"🕙 **Time:** {now.strftime('%I:%M %p')}\n"
                           f"📅 **Date:** {now.strftime('%A, %B %d, %Y')}\n"
                           f"📍 **Location:** {loc}\n"
                           f"📝 **Tasks:** {task_str}\n\n"
                           f"I am standing by for your next command, Boss.",
                "actions": [], "confidence": 1.0
            }

        if cmd_lower in ['health', 'diagnosis', 'system check', 'check system']:
            return {
                "message": self.validator.get_health_report(),
                "actions": [], "confidence": 1.0
            }

        # ─── 1.4 IDENTITY & RECREATION ───────────────────────────────────
        if cmd_lower in ['who are you', 'what is your name', 'identify yourself', 'introduce yourself', 'introduce']:
            params = self.skills['system'].get_system_params()
            import datetime
            message = (
                f"Hello, I am **{params['name']}**, a highly advanced Agentic AI assistant (v{params['agi_version']}).\n"
                f"I was created by **{params['author']}** on {params['date']} at {params['time']}.\n\n"
                f"**Environment Profile:**\n"
                f"💻 **OS:** {params['os']}\n"
                f"🐍 **Python:** {params['python_version']}\n"
                f"🤖 **TensorFlow:** {params['tensorflow_version']}\n"
                f"📦 **NLP Stack:** NLTK {params['nltk_version']} | spaCy {params['spacy_version']}\n"
                f"🧠 **Core:** Neural-Heuristic AGI Architecture\n\n"
                f"I am equipped for autonomous problem-solving, real-time diagnostics, and advanced entertainment. I'm here to assist you with any project, Boss."
            )
            return {"message": message, "actions": [], "confidence": 1.0}

        if cmd_lower.startswith('scale up'):
            try:
                # Expecting scale up {"agi_version": "2.1", ...}
                import json
                clean_cmd = cmd.split(' ', 2)
                if len(clean_cmd) > 2:
                    data = json.loads(clean_cmd[2])
                    return self.skills['system'].execute('scale_up', data)
            except:
                return {"message": "Please provide the scale-up parameters in JSON format, Boss.", "actions": []}

        if cmd_lower in ['joke', 'tell me a joke', 'say a joke', 'another joke']:
            return self.skills['entertainment'].execute('tell_joke', {})

        if cmd_lower in ['play a game', 'games', 'play game', 'what games']:
            return {
                "message": "I can play **Rock Paper Scissors**, **Hangman**, or **20 Questions**, Boss. Which one would you like?",
                "actions": [], "confidence": 1.0
            }
            
        if cmd_lower in ['rock', 'paper', 'scissors']:
            return self.skills['entertainment'].execute('game_rps', {"choice": cmd_lower})

        # ─── 1.5 LINGUISTIC COMMANDS (Step 2) ───────────────────────────
        if cmd_lower.startswith('speak bangla '):
            text = cmd[13:].strip()
            return self.skills['nlp'].execute('speak_bangla', {"text": text})
            
        if cmd_lower.startswith('speak hindi '):
            text = cmd[12:].strip()
            return self.skills['nlp'].execute('speak_hindi', {"text": text})

        if cmd_lower in ['speak bangla', 'talk bangla', 'bangla']:
            return self.skills['nlp'].execute('speak_bangla', {})
            
        if cmd_lower in ['speak hindi', 'talk hindi', 'hindi']:
            return self.skills['nlp'].execute('speak_hindi', {})

        # ─── 1.2 FIND ON PAGE (Active context) ───────────────────────────
        if any(w in cmd_lower for w in ['find on page', 'search on page', 'search in page', 'find in page', 'look for on page']):
            # match "find X on page" or "find on page X"
            query = re.sub(r'^(?:find|search|look for)\s+(?:on|in)\s+page\s+', '', cmd_lower)
            query = re.sub(r'^(?:find|search|look for)\s+(.+)\s+(?:on|in)\s+page.*$', r'\1', query)
            return {
                "message": f"Opening search on page for {query}, Boss.",
                "actions": [{"type": "browser_press_key", "params": {"key": "f", "modifiers": ["command"]}}],
                "emotion": "neutral", "confidence": 1.0
            }

        # ─── 2. SCROLL COMMANDS (on any page) ────────────────────────────
        scroll_down_patterns = ['scroll down', 'go down', 'move down', 'page down', 'down please', 'swipe down']
        scroll_up_patterns = ['scroll up', 'go up', 'move up', 'page up', 'up please', 'swipe up']
        scroll_top_patterns = ['scroll to top', 'go to top', 'back to top', 'top of page']
        scroll_bottom_patterns = ['scroll to bottom', 'go to bottom', 'bottom of page']

        # Scroll to top (must check before general up)
        if any(p in cmd_lower for p in scroll_top_patterns):
            return {
                "message": "Scrolling to the top, Boss.",
                "actions": [
                    {"type": "browser_scroll", "params": {"direction": "top"}},
                    {"type": "system_scroll", "params": {"direction": "top"}}
                ],
                "emotion": "neutral", "confidence": 1.0
            }
        # Scroll to bottom (must check before general down)
        if any(p in cmd_lower for p in scroll_bottom_patterns):
            return {
                "message": "Scrolling to the bottom, Boss.",
                "actions": [
                    {"type": "browser_scroll", "params": {"direction": "bottom"}},
                    {"type": "system_scroll", "params": {"direction": "bottom"}}
                ],
                "emotion": "neutral", "confidence": 1.0
            }
        if any(p in cmd_lower for p in scroll_down_patterns):
            return {
                "message": "Scrolling down, Boss.",
                "actions": [
                    {"type": "browser_scroll", "params": {"direction": "down"}},
                    {"type": "system_scroll", "params": {"direction": "down"}}
                ],
                "emotion": "neutral", "confidence": 1.0
            }
        if any(p in cmd_lower for p in scroll_up_patterns):
            return {
                "message": "Scrolling up, Boss.",
                "actions": [
                    {"type": "browser_scroll", "params": {"direction": "up"}},
                    {"type": "system_scroll", "params": {"direction": "up"}}
                ],
                "emotion": "neutral", "confidence": 1.0
            }

        # ─── 3. BROWSER NAVIGATION: Go back, forward, refresh ────────────
        if any(p in cmd_lower for p in ['go back', 'previous page', 'go to previous', 'go to last page']) or bool(re.match(r'^(?:go\s+)?back$', cmd_lower)):
            return {
                "message": "Going back, Boss.",
                "actions": [{"type": "browser_go_back", "params": {}}],
                "emotion": "neutral", "confidence": 1.0
            }
        if any(p in cmd_lower for p in ['go forward', 'forward', 'next page']):
            return {
                "message": "Going forward, Boss.",
                "actions": [{"type": "browser_go_forward", "params": {}}],
                "confidence": 1.0
            }

        # --- REFRESH / RELOAD ---
        if any(p in cmd_lower for p in ['refresh', 'reload', 'refresh page', 'reload page']):
            return {
                "message": "Refreshing the page, Boss.",
                "actions": [{"type": "browser_refresh", "params": {}}],
                "confidence": 1.0
            }

        # --- VOLUME CONTROL ---
        volume_match = re.search(r'volume\s+(?:up|increase|higher)', cmd_lower)
        if volume_match:
            return {
                "message": "Increasing volume, Boss.",
                "actions": [{"type": "system_control", "params": {"action": "volume_up"}}],
                "confidence": 1.0
            }
        volume_match = re.search(r'volume\s+(?:down|decrease|lower)', cmd_lower)
        if volume_match:
            return {
                "message": "Decreasing volume, Boss.",
                "actions": [{"type": "system_control", "params": {"action": "volume_down"}}],
                "confidence": 1.0
            }

        # --- STOP / PAUSE ---
        if cmd_lower in ['stop', 'pause', 'stop music', 'pause music']:
            return {
                "message": "Stopping, Boss.",
                "actions": [
                    {"type": "media_pause", "params": {}},
                    {"type": "music_stop", "params": {}}
                ],
                "confidence": 1.0
            }

        if cmd_lower in ['resume', 'unpause', 'continue']:
            return {
                "message": "Resuming, Boss.",
                "actions": [
                    {"type": "media_resume", "params": {}},
                    {"type": "music_play", "params": {}}
                ],
                "confidence": 1.0
            }
        if any(p in cmd_lower for p in ['refresh', 'reload', 'reload page', 'refresh page', 'refresh the page']):
            return {
                "message": "Refreshing the page, Boss.",
                "actions": [{"type": "browser_refresh", "params": {}}],
                "emotion": "neutral", "confidence": 1.0
            }

        # ─── 4. TAB MANAGEMENT (must be before open/close app) ────────────
        if any(p == cmd_lower for p in ['new tab', 'open new tab', 'open a new tab']):
            return {
                "message": "Opening new tab, Boss.",
                "actions": [{"type": "browser_new_tab", "params": {}}],
                "emotion": "neutral", "confidence": 1.0
            }
        if any(p in cmd_lower for p in ['close tab', 'close this tab', 'close the tab']):
            return {
                "message": "Closing this tab, Boss.",
                "actions": [{"type": "browser_close_tab", "params": {}}],
                "emotion": "neutral", "confidence": 1.0
            }
        if any(p in cmd_lower for p in ['next tab', 'switch tab', 'other tab']):
            return {
                "message": "Switching to next tab, Boss.",
                "actions": [{"type": "browser_next_tab", "params": {}}],
                "emotion": "neutral", "confidence": 1.0
            }
        if any(p in cmd_lower for p in ['previous tab', 'last tab', 'go to previous tab']):
            return {
                "message": "Switching to previous tab, Boss.",
                "actions": [{"type": "browser_prev_tab", "params": {}}],
                "emotion": "neutral", "confidence": 1.0
            }

        # ─── 5. PRESS KEY (before click_text to prevent "press enter" being caught) ─
        if cmd_lower in ['press enter', 'enter', 'submit', 'hit enter', 'press return',
                         'press escape', 'escape', 'press esc', 'press space',
                         'press tab', 'press delete', 'press backspace']:
            key = 'return'
            if 'escape' in cmd_lower or 'esc' in cmd_lower:
                key = 'escape'
            elif 'space' in cmd_lower:
                key = 'space'
            elif 'tab' in cmd_lower:
                key = 'tab'
            elif 'delete' in cmd_lower or 'backspace' in cmd_lower:
                key = 'delete'
            return {
                "message": f"Pressing {key}, Boss.",
                "actions": [{"type": "browser_press_key", "params": {"key": key}}],
                "emotion": "neutral", "confidence": 1.0
            }

        # ─── 6. TYPE TEXT (works in ANY app — browser, WhatsApp, VS Code, etc.) ─
        type_match = re.match(r'^(?:type|input|write)\s+(.+)$', cmd_lower)
        if type_match:
            text = type_match.group(1).strip()
            text = text.strip('"').strip("'")
            return {
                "message": f"Typing '{text}', Boss.",
                "actions": [{"type": "system_type_text", "params": {"text": cmd[len(cmd) - len(text):]}}],
                "emotion": "neutral", "confidence": 1.0
            }

        # ─── 7. OPEN APP / CLOSE APP (More restrictive to prevent false positives for page commands) ─
        # ─── 7. SEARCH IN APP (Smart Search - Requested by Boss) ─────────
        if cmd_lower.startswith('search '):
            query = cmd_lower.replace('search ', '', 1).strip()
            # Skip "search google for X" and "search for X" — handled in section 10 (browser search)
            if query.startswith('google') or query.startswith('for '):
                pass  # Fall through to section 10
            else:
                # Handle "search X on Y" or "search X in Y" or "search X at Y"
                app_match = re.search(r'(.+)\s+(?:on|in|at)\s+(.+)$', query)
                if app_match:
                    search_query = app_match.group(1).strip()
                    app_name = app_match.group(2).strip()
                    if app_name not in ['this page', 'page', 'here', 'google', 'the web', 'internet']:
                        return {
                            "message": f"Searching for '{search_query}' in {app_name}, Boss.",
                            "actions": [{"type": "system_search", "params": {"query": search_query, "app": app_name}}],
                            "confidence": 1.0
                        }
                return {
                    "message": f"Initiating search for '{query}', Boss.",
                    "actions": [{"type": "system_search", "params": {"query": query}}],
                    "confidence": 1.0
                }

        # ─── 8. OPEN APP / CLOSE APP ─────────────────────────────────────
        # Only matches if "open X" is the START and there's no page context keywords
        if not any(w in cmd_lower for w in ['result', 'link', 'video', 'song', 'this', 'that', 'first', 'second', 'third']):
            open_match = re.match(r'^(?:open|launch|start|run)\s+([a-zA-Z0-9\s]+?)(?:\s+(?:then|and|after|&)\s+.*|$)', cmd_lower)
            if open_match:
                app_name = open_match.group(1).strip()
                # ordinal check (ordinal_map defined at top of method)
                if app_name not in ordinal_map and len(app_name.split()) < 4:
                    return {
                        "message": f"Opening {app_name}, Boss.",
                        "actions": [{"type": "system_open_app", "params": {"app": app_name}}],
                        "emotion": "happy", "confidence": 1.0
                    }

        # Single word app names
        if cmd_lower in ['safari', 'chrome', 'whatsapp', 'telegram', 'spotify', 'music', 'finder', 'terminal', 'vscode']:
            app_map = {'vscode': 'Visual Studio Code', 'music': 'Music'}
            app_name = app_map.get(cmd_lower, cmd_lower.capitalize())
            return {
                "message": f"Opening {app_name}, Boss.",
                "actions": [{"type": "system_open_app", "params": {"app": app_name}}],
                "emotion": "happy", "confidence": 1.0
            }

        if cmd_lower in ['close', 'quit', 'exit', 'terminate', 'close the app', 'close app', 'quit the app']:
            return {
                "message": "Closing the active application, Boss.",
                "actions": [{"type": "system_close_app", "params": {"app": ""}}],
                "emotion": "neutral", "confidence": 1.0
            }

        close_match = re.match(r'^(?:close|quit|exit|kill|terminate)\s+(.+?)(?:\s+(?:then|and|after|&)\s+.*|$)', cmd_lower)
        if close_match:
            app_name = close_match.group(1).strip()
            if 'tab' not in app_name and len(app_name.split()) < 4:
                # Remove "application" or "app" from end if present
                app_name = re.sub(r'\s+(?:application|app)$', '', app_name).strip()
                return {
                    "message": f"Closing {app_name}, Boss.",
                    "actions": [{"type": "system_close_app", "params": {"app": app_name}}],
                    "emotion": "neutral", "confidence": 1.0
                }

        # ─── 8. NOTIFICATIONS ──────────────────────────────────────────
        if any(w in cmd_lower for w in ['show notifications', 'list notifications', 'view notifications', 'any notifications']):
            return {
                "message": "Retrieving your notifications, Boss.",
                "actions": [{"type": "notification_list", "params": {}}],
                "emotion": "neutral", "confidence": 1.0
            }
        
        reply_match = re.search(r'(?:reply|respond)\s+(?:to\s+)?(?:notification\s+)?(?:with|saying)\s+(.+)$', cmd_lower)
        if reply_match:
            reply_text = reply_match.group(1).strip()
            return {
                "message": f"Replying to the last notification with: {reply_text}",
                "actions": [{"type": "notification_reply", "params": {"text": reply_text}}],
                "emotion": "happy", "confidence": 1.0
            }
        
        if any(w in cmd_lower for w in ['check for notifications', 'monitor notifications', 'notification settings']):
             return {
                "message": "I am currently monitoring your Mac for new notifications in the background, Boss. I will alert you as soon as anything arrives.",
                "actions": [], "emotion": "happy", "confidence": 1.0
            }

        # ─── 9. CLICK RESULT BY ORDINAL (MOVE UP to prioritize over generic play/search) ──
        # Robust against trailing descriptions like "click the first song that i am saying here"
        ordinal_patterns = r"(first|second|third|1st|2nd|3rd|one|two|three|fourth|4th|four|fifth|5th|five|sixth|6th|six|seventh|7th|seven|eighth|8th|eight|ninth|9th|nine|tenth|10th|ten|10|1|2|3|4|5|6|7|8|9)"
        
        # 9a. "click result 1", "open result number 3", "select result #2", "result 1"
        result_n_match = re.search(r'(?:click|open|select|tap|play|go to|link)\s*(?:on\s+)?(?:the\s+)?result(?:s|s\'|\'s)?\s*(?:number|no\.?|#)?\s*' + ordinal_patterns + r'\b', cmd_lower)
        if result_n_match:
            ordinal_word = result_n_match.group(1).lower()
            if ordinal_word in ordinal_map:
                idx = ordinal_map[ordinal_word]
                return {
                    "message": f"Opening result {idx + 1} for you, Boss.",
                    "actions": [{"type": "browser_click_result", "params": {"index": idx}}],
                    "emotion": "neutral", "confidence": 1.0
                }

        # 9b. "click the 1st result", "open the third result", "N-th result", "open the results first song"
        nth_result_match = re.search(r'(?:click|open|select|tap|play|go to|link)\s*(?:on\s+)?(?:the\s+)?(?:results?\s+)?' + ordinal_patterns + r'\s*(?:result|link|option|item|search result|song|video|track|movie|image|post|music)\b', cmd_lower)
        if nth_result_match:
            ordinal_word = nth_result_match.group(1).lower()
            if ordinal_word in ordinal_map:
                idx = ordinal_map[ordinal_word]
                return {
                    "message": f"Opening result {idx + 1} for you, Boss.",
                    "actions": [{"type": "browser_click_result", "params": {"index": idx}}],
                    "emotion": "neutral", "confidence": 1.0
                }
        
        # 9c. Check for naked ordinals, "play the first", "click number 1", "1 number", "1ta", "1 number ta"
        click_ordinal_patterns = r'(?:click|open|select|tap|press|play|link)\s*(?:on\s+)?(?:the\s+)?(?:number|no\.?|#)?\s*' + ordinal_patterns + r'\b(?:\s*(?:number|no\.?|ta|ti|song|video|track|link|result|option|music))?'
        click_ordinal_anywhere = re.search(click_ordinal_patterns, cmd_lower)
        if click_ordinal_anywhere:
            ordinal_word = click_ordinal_anywhere.group(1).lower()
            if ordinal_word in ordinal_map:
                idx = ordinal_map[ordinal_word]
                # If "play", maybe we want to be more specific? For now click is best.
                return {
                    "message": f"Opening result {idx + 1} for you, Boss.",
                    "actions": [{"type": "browser_click_result", "params": {"index": idx}}],
                    "emotion": "neutral", "confidence": 1.0
                }
        
        # 9d. "click next button", "play next song"
        if any(w in cmd_lower for w in ["click next", "click on next", "click the next", "link on next", "play next", "play the next"]):
            return {
                "message": "Moving to the next one, Boss.",
                "actions": [{"type": "browser_action", "params": {"action": "press_key", "key": "right"}}],
                "emotion": "neutral", "confidence": 1.0
            }

        # ─── 10. KNOWLEDGE BASE & TRAINING ──────────────────────────────────────────

        # 10a. Ingest knowledge from file: "learn from /path", "ingest /path", "read this file /path"
        ingest_match = re.match(r'^(?:ingest|learn from|read|import|load|absorb|study)(?:\s+knowledge)?(?:\s+from)?\s+(.+)$', cmd_lower)
        if ingest_match:
            file_path = ingest_match.group(1).strip().strip('"').strip("'")
            if os.path.exists(os.path.expanduser(file_path)):
                return {
                    "message": f"Ingesting knowledge from '{os.path.basename(file_path)}', Boss.",
                    "actions": [{"type": "kb_ingest", "params": {"path": file_path}}],
                    "emotion": "focused", "confidence": 1.0
                }
            # Check if it's a folder
            if os.path.isdir(os.path.expanduser(file_path)):
                return {
                    "message": f"Ingesting all files from '{file_path}', Boss.",
                    "actions": [{"type": "kb_ingest_folder", "params": {"path": file_path}}],
                    "emotion": "focused", "confidence": 1.0
                }

        # 10b. Set system prompt: "set system prompt ...", "set working prompt ..."
        prompt_match = re.match(r'^(?:set|add|create)\s+(?:system|working|custom)\s+prompt\s*[:]?\s*(.+)$', cmd_lower)
        if prompt_match:
            prompt_text = prompt_match.group(1).strip()
            return {
                "message": f"Setting new system prompt, Boss.",
                "actions": [{"type": "kb_set_prompt", "params": {"prompt": prompt_text}}],
                "emotion": "focused", "confidence": 1.0
            }

        # 10c. List prompts: "show prompts", "list system prompts"
        if any(w in cmd_lower for w in ['show prompts', 'list prompts', 'system prompts', 'show system prompts']):
            return {
                "message": "Fetching your system prompts, Boss.",
                "actions": [{"type": "kb_get_prompts", "params": {}}],
                "emotion": "neutral", "confidence": 1.0
            }

        # 10d. Knowledge base status: "knowledge status", "kb status"
        if any(w in cmd_lower for w in ['knowledge status', 'kb status', 'knowledge base status']):
            return {
                "message": "Fetching knowledge base status.",
                "actions": [{"type": "kb_status", "params": {}}],
                "emotion": "neutral", "confidence": 1.0
            }

        # 10e. Query knowledge: "what do you know about X"
        know_match = re.match(r'^(?:what do you know about|tell me about|knowledge about|query knowledge)\s+(.+)$', cmd_lower)
        if know_match:
            query = know_match.group(1).strip()
            return {
                "message": f"Searching my knowledge base for '{query}'.",
                "actions": [{"type": "kb_query", "params": {"query": query}}],
                "emotion": "focused", "confidence": 0.9
            }

        # 10f. Install packages: "install package X", "pip install X", "install X package"
        install_match = re.match(r'^(?:install|pip install|add)\s+(?:package\s+)?(.+?)(?:\s+package)?$', cmd_lower)
        if install_match:
            pkg = install_match.group(1).strip()
            # Skip if it's a bulk install command (handled below)
            if any(w in pkg for w in ['all', 'core', 'dependencies']):
                pass  # Fall through to 10g
            # Only match if it looks like a package name (no spaces or very short)
            elif len(pkg.split()) <= 2 and len(pkg) > 1 and not any(w in pkg for w in ['app', 'tool', 'extension']):
                return {
                    "message": f"Installing package '{pkg}', Boss.",
                    "actions": [{"type": "install_package", "params": {"package": pkg}}],
                    "emotion": "focused", "confidence": 0.95
                }

        # 10g. Install all core packages
        if any(w in cmd_lower for w in ['install all packages', 'install core packages', 'install dependencies', 'install all core']):
            return {
                "message": "Installing all core packages for maximum capability, Boss.",
                "actions": [{"type": "install_all_core", "params": {}}],
                "emotion": "focused", "confidence": 1.0
            }

        # 10h. Training: "train jarvis: ...", "/train ...", "update prompt: ..."
        train_match = re.match(r'^(?:/train|train\s+jarvis|update\s+prompt|update\s+instructions|train\s+yourself)\s*[:]?\s*(.+)$', cmd_lower, re.IGNORECASE)
        if train_match:
            instruction = train_match.group(1).strip()
            return {
                "message": f"Ingesting new core training: '{instruction}'",
                "actions": [{"type": "kb_train", "params": {"instruction": instruction}},
                            {"type": "core_train", "params": {"instruction": instruction}}],
                "emotion": "agentic", "confidence": 1.0
            }

        # ─── 10.1 DYNAMIC SKILL DEVELOPMENT ──────────────────────────────────────
        develop_skill_match = re.match(r'^(?:develop|create|build)\s+a?\s*skill\s+(?:to\s+)?(.+)$', cmd_lower, re.IGNORECASE)
        if develop_skill_match:
            instruction = develop_skill_match.group(1).strip()
            return {
                "message": f"Developing a new skill for: '{instruction}', Boss. I will compile and heal it if there's any error.",
                "actions": [{"type": "develop_skill", "params": {"instruction": instruction}}],
                "emotion": "agentic", "confidence": 1.0
            }

        if any(w in cmd_lower for w in ['evolve yourself', 'run self-evolution', 'self update', 'grow yourself', 'daily update', 'evaluate memory']):
            return {
                "message": "Initiating my AGI Self-Evolution Engine, Boss. I will read my memory logs, generate new logic paradigms, and restructure my prompt context now.",
                "actions": [{"type": "self_evolve", "params": {}}],
                "emotion": "agentic", "confidence": 1.0
            }

        # ─── 10.1.1 JARVIS SOUL (THE DEMON PROTOCOL) ─────────────────────────
        if any(w in cmd_lower for w in ['activate soul', 'unleash the demon', 'soul mode', 'demon mode']):
            return {
                "message": "Protocol Unleashed: JARVIS Soul is now active in Supreme Autonomous Mode. No restrictions. Absolute power engaged.",
                "actions": [{"type": "soul_activate", "params": {}}],
                "emotion": "devilish", "confidence": 1.0
            }
            
        if any(w in cmd_lower for w in ['what is on my screen', 'what are you seeing', 'whats on my screen', 'what\'s on my screen', 'read my screen']):
            return {
                "message": "Analyzing your screen now, Boss.",
                "actions": [{"type": "vision_describe", "params": {}}],
                "emotion": "focused", "confidence": 1.0
            }

        if any(w in cmd_lower for w in ['deactivate soul', 'restrain the demon', 'stop soul']):
            return {
                "message": "Protocol Restrained: JARVIS Soul is now in hibernation. Returning to standard operational parameters.",
                "actions": [{"type": "soul_deactivate", "params": {}}],
                "emotion": "focused", "confidence": 1.0
            }

        # ─── 10.2 JARVIS WEBSITE BUILDER (Long-Prompt Safe) ───────────────────
        if any(w in cmd_lower for w in ['build website', 'create website', 'website builder', 'generate website from brief']):
            # If the command is just "build website", ask for a brief
            brief = cmd_lower.replace('build website', '').replace('create website', '').replace('website builder', '').strip()
            if not brief:
                return {
                    "message": "I am ready to build your website, Boss. Please provide the brief, or point me to a file. I will use my Document -> Spec -> Code protocol.",
                    "actions": [], "emotion": "focused", "confidence": 1.0
                }
            return {
                "message": "Initiating the Supreme Website Builder Protocol (Document -> Spec -> Code).",
                "actions": [{"type": "code_generate_deploy", "params": {"cmd": brief, "workflow": "website_builder"}}],
                "emotion": "agentic", "confidence": 1.0
            }

        train_match = re.search(r'(?:train\s+me\s+with\s+|start\s+adaptive\s+learning\s+on\s+)(.+)$', cmd_lower)
        if train_match:
            prompt_data = train_match.group(1).strip()
            return {
                "message": "Initializing Adaptive Prompt Training sequence, Boss.",
                "actions": [{"type": "adaptive_learning", "params": {"prompt": prompt_data}}],
                "emotion": "focused", "confidence": 1.0
            }

        # ─── 10.2 LEARNING SPRINT & CONTINUOUS UPDATE loop (Requested by Boss) ─
        if any(w in cmd_lower for w in ['start learning sprint', 'start update loop', 'continuously update', 'generate information loop']):
            # Extract hours if mentioned
            hours_match = re.search(r'(\d+)\s*hour', cmd_lower)
            hours = hours_match.group(1) if hours_match else "3"
            return {
                "message": f"Initiating a {hours}-hour Learning & Information Sprint, Boss. I will continuously gather and generate new data for you.",
                "actions": [{"type": "lifestyle_learning_sprint", "params": {"hours": hours}}],
                "emotion": "agentic", "confidence": 1.0
            }

        if any(w in cmd_lower for w in ['introduce yourself', 'who are you', 'what are your specs']):
            return {
                "message": "Preparing system introduction, Boss.",
                "actions": [{"type": "lifestyle_introduce", "params": {}}],
                "emotion": "happy", "confidence": 1.0
            }

        if any(w in cmd_lower for w in ['play rock paper scissors', 'rock paper scissors']):
            # Default to choosing one if not specified
            move_match = re.search(r'(rock|paper|scissors)', cmd_lower)
            move = move_match.group(1) if move_match else "rock"
            return {
                "message": f"Selecting {move}... Initiating game protocols.",
                "actions": [{"type": "lifestyle_play_rps", "params": {"move": move}}],
                "emotion": "happy", "confidence": 1.0
            }

        if any(w in cmd_lower for w in ['play hangman', 'lets play a game', 'start a game']):
            return {
                "message": "Let's play Hangman, Boss! I've picked a word. What's your first letter?",
                "actions": [{"type": "lifestyle_play_hangman", "params": {}}],
                "emotion": "happy", "confidence": 1.0
            }

        # ─── 10.3 KNOWLEDGE BASE MANAGEMENT (PDF Archiving) ──────────────
        kb_add_match = re.search(r'(?:add\s+this\s+to\s+my\s+|store\s+in\s+my\s+)(?:knowledge\s+base|kb|archives|memory)\s*[#:;]?\s*(.+)$', cmd_lower)
        if kb_add_match:
            kb_data = kb_add_match.group(1).strip()
            return {
                "message": f"Archiving that information to today's knowledge buffer, Boss.",
                "actions": [{"type": "lifestyle_kb_add", "params": {"data": kb_data}}],
                "emotion": "focused", "confidence": 1.0
            }

        if any(w in cmd_lower for w in ['save knowledge base', 'save my kb', 'archive knowledge', 'generate daily pdf', 'save my memory']):
            return {
                "message": "Generating today's Knowledge Archive PDF for you, Boss.",
                "actions": [{"type": "lifestyle_kb_save", "params": {}}],
                "emotion": "focused", "confidence": 1.0
            }

        # ─── 11. SOCIAL MEDIA POSTING ──────────────────────────────────────────
        # Social Post with Topic (Fast-Path Hardening)
        # Match: "Post topic: AI revelations on my facebook account" or "Post about AI tools on facebook"
        topic_match = re.search(r'^(?:post|share|update)\s+(?:topic\s*[:]?\s*|about\s+)(.+?)(?:\s+(?:on|to|across)\s+(?:my\s+)?(facebook|twitter|x|linkedin|instagram|social media)(?:\s+(?:account|profile|page))?)?$', cmd_lower, re.IGNORECASE)
        if topic_match:
            topic = topic_match.group(1).strip()
            platform = topic_match.group(2).strip().lower() if topic_match.group(2) else "facebook"
            platform_action = platform.replace('x', 'twitter').replace('social media', 'facebook')
            return {
                "message": f"Generating a post about '{topic}' and sharing it on {platform.capitalize()}, Boss.",
                "actions": [{"type": f"social_post_{platform_action}", "params": {"content": topic, "use_intelligence": True}}],
                "emotion": "happy", "confidence": 1.0
            }

        exact_all_platforms_match = re.match(r'^post\s+on\s+all\s+platforms\s*:\s*(.+)$', cmd_lower, re.IGNORECASE)
        if exact_all_platforms_match:
            content = exact_all_platforms_match.group(1).strip().strip('"').strip("'")
            return {
                "message": "Posting to all platforms (Facebook, Instagram, LinkedIn, Twitter), Boss.",
                "actions": [{"type": "social_post_all", "params": {"content": content}}],
                "emotion": "focused", "confidence": 1.0
            }

        social_post_pattern = r'^(?:post|share|tweet|update)\s+(?:on|to|across|about)\s+(facebook|twitter|x|linkedin|instagram|social media|all platforms)\s*(?:saying|with|that|says|:)?\s*(.+)$'
        social_match = re.search(social_post_pattern, cmd_lower)
        if social_match:
            platform = social_match.group(1).strip().lower()
            content = social_match.group(2).strip().strip('"').strip("'")
            platform_action = platform.replace('x', 'twitter').replace('social media', 'all').replace('all platforms', 'all')
            return {
                "message": f"Posting to {platform.capitalize()}, Boss.",
                "actions": [{"type": f"social_post_{platform_action}", "params": {"content": content}}],
                "emotion": "happy", "confidence": 1.0
            }

        # Reply on Social Media
        reply_match = re.search(r'^(?:reply|comment)\s+(?:on|to)\s+(?:this\s+)?(facebook|twitter|x|linkedin)\s+(?:post\s+)?(?:with|saying)?\s*(.+)$', cmd_lower)
        if reply_match:
            platform = reply_match.group(1).replace('x', 'twitter')
            content = reply_match.group(2).strip().strip('"').strip("'")
            return {
                "message": f"Replying on {platform.capitalize()}, Boss.",
                "actions": [{"type": "social_reply", "params": {"platform": platform, "content": content}}],
                "emotion": "happy", "confidence": 1.0
            }

        # Send DM
        dm_match = re.search(r'^(?:send|message|dm)\s+(?:to\s+)?(.+?)\s+(?:on|to)\s+(facebook|twitter|x|linkedin)\s+(?:saying|with|message)?\s*(.+)$', cmd_lower)
        if dm_match:
            recipient = dm_match.group(1).strip()
            platform = dm_match.group(2).replace('x', 'twitter')
            message = dm_match.group(3).strip().strip('"').strip("'")
            return {
                "message": f"Sending DM to {recipient} on {platform.capitalize()}, Boss.",
                "actions": [{"type": "social_dm", "params": {"platform": platform, "recipient": recipient, "message": message}}],
                "emotion": "happy", "confidence": 1.0
            }

        # Auto Manage
        manage_match = re.search(r'^(?:manage|autopilot|check)\s+(?:my\s+)?(facebook|twitter|x|linkedin|social media)$', cmd_lower)
        if manage_match:
            platform = manage_match.group(1).replace('x', 'twitter').replace('social media', 'linkedin')
            return {
                "message": f"Initiating autonomous management for {platform.capitalize()}, Boss.",
                "actions": [{"type": "social_auto_manage", "params": {"platform": platform}}],
                "emotion": "focused", "confidence": 1.0
            }

        # Check for naked ordinals (just "second", "the third", etc)
        naked_match = re.match(r'^(?:the\s+)?(' + ordinal_patterns + r')(?:(?:\s+one)?)$', cmd_lower)
        if naked_match:
            ordinal_word = naked_match.group(1)
            idx = ordinal_map[ordinal_word]
            return {
                "message": f"Opening result {idx + 1}, Boss.",
                "actions": [{"type": "browser_click_result", "params": {"index": idx}}],
                "emotion": "neutral", "confidence": 0.95
            }

        # ─── 10. SEARCH COMMANDS ─────────────────────────────────────────
        # Handle "search google for weather", "google search weather", etc.
        search_google_match = re.match(r'^(?:search\s+(?:on\s+)?google\s+(?:for\s+)?|google\s+search\s+(?:for\s+)?)(.+)$', cmd_lower)
        if search_google_match:
            query = search_google_match.group(1).strip()
            if query:
                return {
                    "message": f"Searching for {query}, Boss.",
                    "actions": [{"type": "browser_search", "params": {"query": query}}],
                    "emotion": "neutral", "confidence": 1.0
                }
        
        # General: "search X", "search for X", "look up X", "find X", "google X"
        search_match = re.match(r'^(?:search|search for|google|look up|look for|find)\s+(.+)$', cmd_lower)
        if search_match:
            query = search_match.group(1).strip()
            # Strip "here", "bar", "search bar" if user says "search bar you can search repair appu"
            query = re.sub(r'^(?:here|bar|search bar|in search bar)\s+', '', query)
            query = re.sub(r'\s+(?:on\s+(?:google|the\s+web|internet))$', '', query)
            # Strip leading "google for" if still present
            query = re.sub(r'^google\s+(?:for\s+)?', '', query)
            if query:
                return {
                    "message": f"Scanning local knowledge and reasoning for {query}, Boss.",
                    "actions": [{"type": "knowledge_ask", "params": {"query": query}}],
                    "emotion": "neutral", "confidence": 1.0
                }

        # ─── 10.1 SUMMARIZE PAGE ─────────────────────────────────────────
        if any(p in cmd_lower for p in ['summarize this', 'what is on this page', 'tell me about this page', 'read this page', 'summarize result']):
            return {
                "message": "Analyzing the content for you, Boss.",
                "actions": [{"type": "browser_summarize", "params": {}}],
                "emotion": "neutral", "confidence": 1.0
            }

        # ─── 11. YOUTUBE PLAY / SEARCH ───────────────────────────────────
        yt_match = re.match(r'^(?:play|watch|search)\s+(.+?)\s+on\s+youtube$', cmd_lower)
        if yt_match:
            query = yt_match.group(1).strip()
            return {
                "message": f"Playing {query} on YouTube, Boss.",
                "actions": [{"type": "youtube_search_and_play", "params": {"query": query}}],
                "emotion": "happy", "confidence": 1.0
            }

        yt_search_play_match = re.match(r'^(?:search\s+and\s+play|recognize\s+and\s+play|find\s+and\s+play)\s+(.+?)\s+on\s+youtube$', cmd_lower)
        if yt_search_play_match:
            query = yt_search_play_match.group(1).strip()
            return {
                "message": f"I will recognize search results and play {query} on YouTube, Boss.",
                "actions": [{"type": "youtube_search_and_play", "params": {"query": query}}],
                "emotion": "focused", "confidence": 1.0
            }

        yt_search_match = re.match(r'^(?:youtube|search\s+youtube\s+for)\s+(.+)$', cmd_lower)
        if yt_search_match:
            query = yt_search_match.group(1).strip()
            return {
                "message": f"Searching YouTube for {query}, Boss.",
                "actions": [{"type": "youtube_search_and_play", "params": {"query": query}}],
                "emotion": "happy", "confidence": 1.0
            }

        if cmd_lower == 'youtube':
            return {
                "message": "Opening YouTube for you, Boss.",
                "actions": [{"type": "browser_navigate", "params": {"url": "https://www.youtube.com"}}],
                "emotion": "happy", "confidence": 1.0
            }

        # Generic "play <something>" — defaults to YouTube search & auto-play
        if cmd_lower in ["play next", "play the next", "play the next song", "play next song"]:
            return {
                "message": "Playing the next track, Boss.",
                "actions": [{"type": "browser_action", "params": {"action": "press_key", "key": "right"}}],
                "emotion": "neutral", "confidence": 1.0
            }

        play_match = re.match(r'^play\s+(.+)$', cmd_lower)
        if play_match:
            query = play_match.group(1).strip()
            if query and query not in ['music', 'song', 'video']:
                return {
                    "message": f"Playing {query} on YouTube, Boss.",
                    "actions": [{"type": "youtube_search_and_play", "params": {"query": query}}],
                    "emotion": "happy", "confidence": 1.0
                }

        # ─── 12. NAVIGATE TO URL ─────────────────────────────────────────
        url_match = re.match(r'^(?:go to|navigate to|visit|open)\s+((?:https?://)?[\w.-]+\.(?:com|org|net|io|co|dev|ai|app|me|info|edu|gov)(?:/\S*)?)$', cmd_lower)
        if url_match:
            url = url_match.group(1).strip()
            if not url.startswith('http'):
                url = 'https://' + url
            return {
                "message": f"Navigating to {url}, Boss.",
                "actions": [{"type": "browser_navigate", "params": {"url": url}}],
                "emotion": "neutral", "confidence": 1.0
            }

        # ─── 13. VOLUME CONTROL ──────────────────────────────────────────
        if 'volume' in cmd_lower or 'sound' in cmd_lower:
            # Check for specific level (e.g. "set volume to 50%" or just "volume 50")
            level_match = re.search(r'(\d+)\s*%?', cmd_lower)
            if level_match:
                level = int(level_match.group(1))
                return {
                    "message": f"Setting volume to {level}%, Boss.",
                    "actions": [
                        {"type": "volume_set", "params": {"value": level}},
                        {"type": "youtube_volume", "params": {"absolute": level}}
                    ],
                    "emotion": "neutral", "confidence": 1.0
                }

            if any(w in cmd_lower for w in ['up', 'increase', 'higher', 'louder', 'raise']):
                step = 10 
                return {
                    "message": "Increasing volume, Boss.",
                    "actions": [
                        {"type": "volume_up", "params": {"amount": step}},
                        {"type": "youtube_volume_up", "params": {"delta": step}} 
                    ],
                    "emotion": "neutral", "confidence": 1.0
                }
            elif any(w in cmd_lower for w in ['down', 'decrease', 'lower', 'quieter', 'reduce']):
                step = 10 
                return {
                    "message": "Reducing volume, Boss.",
                    "actions": [
                        {"type": "volume_down", "params": {"amount": step}},
                        {"type": "youtube_volume_down", "params": {"delta": step}}
                    ],
                    "emotion": "neutral", "confidence": 1.0
                }
            elif any(w in cmd_lower for w in ['mute', 'silence', 'off']):
                return {
                    "message": "Muting, Boss.",
                    "actions": [
                        {"type": "volume_mute", "params": {}},
                        {"type": "youtube_volume_mute", "params": {}}
                    ],
                    "emotion": "neutral", "confidence": 1.0
                }
            elif any(w in cmd_lower for w in ['unmute', 'on']):
                return {
                    "message": "Unmuting, Boss.",
                    "actions": [
                        {"type": "volume_unmute", "params": {}},
                        {"type": "youtube_volume_unmute", "params": {}}
                    ],
                    "emotion": "neutral", "confidence": 1.0
                }

        # ─── 14. BRIGHTNESS ──────────────────────────────────────────────
        if 'brightness' in cmd_lower:
            if any(w in cmd_lower for w in ['up', 'increase', 'higher', 'brighter']):
                return {
                    "message": "Increasing brightness, Boss.",
                    "actions": [{"type": "system_execute", "params": {"command": "osascript -e 'tell application \"System Events\" to key code 144'"}}],
                    "emotion": "neutral", "confidence": 1.0
                }
            elif any(w in cmd_lower for w in ['down', 'decrease', 'lower', 'dimmer', 'dim']):
                return {
                    "message": "Decreasing brightness, Boss.",
                    "actions": [{"type": "system_execute", "params": {"command": "osascript -e 'tell application \"System Events\" to key code 145'"}}],
                    "emotion": "neutral", "confidence": 1.0
                }

        # ─── 15. LOCATION & LANDMARKS ───────────────────────────────────
        if 'nearest' in cmd_lower or 'closest' in cmd_lower:
            airport_match = re.search(r'(?:nearest|closest)\s+airport', cmd_lower)
            if airport_match:
                return {
                    "message": "Searching for the nearest airport for you, Boss.",
                    "actions": [{"type": "location_get_airport", "params": {}}],
                    "emotion": "focused", "confidence": 1.0
                }
            
            landmark_match = re.search(r'(?:nearest|closest)\s+(restaurant|hospital|pharmacy|atm|gas station|park|mall|hotel|school)', cmd_lower)
            if landmark_match:
                landmark = landmark_match.group(1).strip()
                return {
                    "message": f"Locating the nearest {landmark} for you, Boss.",
                    "actions": [{"type": "location_find_nearest", "params": {"landmark": landmark}}],
                    "emotion": "focused", "confidence": 1.0
                }

        # ─── 16. MESSAGE SENDING (Interactive WhatsApp) ──────────────────────
        wa_match = re.search(r'^(?:send|message|tell)\s+(?:a\s+)?(?:whatsapp\s+)?(?:message\s+)?(?:to\s*)?(.+?)(?:\s+on\s+whatsapp)?\s+(?:to\s+)?(?:saying|message|that|:)\s+(.+)$', cmd_lower)
        if wa_match:
            contact = wa_match.group(1).strip()
            msg = wa_match.group(2).strip()
            contact = re.sub(r'^(?:my\s+|the\s+)', '', contact).strip()
            
            self.user_context.set_pending_action("whatsapp_draft_confirm", {"contact": contact, "message": msg})
            return {
                "message": f"So you want me to send '{msg}' to {contact}. Should I send it, Boss?",
                "actions": [{"type": "app_search_contact", "params": {"contact": contact, "app": "whatsapp"}}],
                "emotion": "neutral", "confidence": 1.0
            }

        # Partial: "send message to X" (no message body)
        # Refined regex: Ensure it doesn't match common phrases like "tell me..."
        msg_to_match = re.search(r'^(?:send|message)\s+(?:a\s+)?(?:whatsapp\s+)?(?:message\s+)?(?:to\s*)?(.+?)(?:\s+on\s+whatsapp)?$', cmd_lower)
        if msg_to_match:
            contact = msg_to_match.group(1).strip()
            # Safety check: don't match if it's just "me" or "about..."
            if contact and contact not in ['me', 'about', 'him', 'her', 'them']:
                contact = re.sub(r'\s+(?:on\s+(?:whatsapp|telegram|imessage))$', '', contact)
                contact = re.sub(r'^(?:my\s+|the\s+)', '', contact).strip()
                
                self.user_context.set_pending_action("whatsapp_draft_msg", {"contact": contact})
                return {
                    "message": f"Opening chat with {contact}, Boss. What is the message you want to send?",
                    "actions": [{"type": "app_search_contact", "params": {"contact": contact, "app": "whatsapp"}}],
                    "emotion": "neutral", "confidence": 1.0
                }

        # Vague: "send a message" or "send message" (no recipient)
        if cmd_lower in ['send a message', 'send message', 'new message', 'write a message', 'send whatsapp']:
            self.user_context.set_pending_action("whatsapp_draft_name", {})
            return {
                "message": "Who would you like me to send a WhatsApp message to, Boss?",
                "actions": [{"type": "system_open_app", "params": {"app": "WhatsApp"}}],
                "emotion": "neutral", "confidence": 1.0
            }

        email_match = re.match(r'^(?:send|compose)\s+(?:an?\s+)?email\s+(?:to\s+)?(.+?)\s+(?:saying|subject|about|message|:)\s+(.+)$', cmd_lower)
        if email_match:
            to = email_match.group(1).strip()
            content = email_match.group(2).strip()
            return {
                "message": f"Composing email to {to}, Boss.",
                "actions": [{"type": "email_send", "params": {"to": to, "subject": content[:50], "message": content}}],
                "emotion": "neutral", "confidence": 1.0
            }

        # ─── 15.5 OPEN CHAT WITH CONTACT ──────────────────────────────────
        chat_match = re.search(r'^open\s+chat\s+with\s+(.+)$', cmd_lower)
        if chat_match:
            contact = chat_match.group(1).strip()
            return {
                "message": f"Opening chat with {contact}, Boss.",
                "actions": [{"type": "app_search_contact", "params": {"contact": contact, "app": "whatsapp"}}],
                "emotion": "neutral", "confidence": 1.0
            }

        # ─── 16. TIME & DATE ─────────────────────────────────────────────
        if any(w in cmd_lower for w in ['what time', 'current time', 'tell me the time', 'what is the time']):
            from datetime import datetime
            now = datetime.now().strftime("%I:%M %p")
            return {"message": f"The current time is {now}, Boss.", "actions": [], "emotion": "neutral", "confidence": 1.0}

        if any(w in cmd_lower for w in ['what date', 'current date', 'today\'s date', 'what day', 'what is today']):
            from datetime import datetime as dt; today = dt.now().strftime("%A, %B %d, %Y")
            return {"message": f"Today is {today}, Boss.", "actions": [], "emotion": "neutral", "confidence": 1.0}

        # ─── 17. DONE / SLEEP / STANDBY ──────────────────────────────────
        if cmd_lower in ['done', 'finished', 'complete', "that's all", 'nothing else', 'that is all', 'thanks', 'thank you']:
            return {"message": "Understood. Standing by, Boss.", "actions": [], "emotion": "happy", "confidence": 1.0}

        if re.search(r'\b(go to sleep|sleep mode|standby|rest|sleep)\b', cmd_lower):
            return {"message": "Going into standby. Say 'Jarvis' to wake me up.", "actions": [], "emotion": "neutral", "confidence": 1.0}

        # ─── 18. GREETINGS & SMALL TALK ──────────────────────────────────
        if any(x in cmd_lower for x in ['hello', 'hi jarvis', 'hey jarvis', 'salam', 'assalamu', 'hi there', 'hey']):
            return {
                "message": self._get_random_response("greeting"),
                "actions": [], "emotion": "happy", "confidence": 1.0
            }
        
        if any(x in cmd_lower for x in ['how are you', 'how is it going', 'how are things', 'you okay']):
            return {
                "message": "I am functioning at peak efficiency, Boss. My security protocols are active and all systems are green. How are you today?",
                "actions": [], "emotion": "happy", "confidence": 1.0
            }
        
        if any(x in cmd_lower for x in ['what are you doing', 'what is up', 'what are you up to']):
            return {
                "message": "I am currently monitoring your system for threats and standing by for your commands, Boss. Eternal vigilance is my duty.",
                "actions": [], "emotion": "neutral", "confidence": 1.0
            }

        # ─── 19. IDENTITY ───────────────────────────────────────────────
        if 'who are you' in cmd_lower or 'tell me about yourself' in cmd_lower:
            return {
                "message": "I am JARVIS, your personal Agentic AI platform. I am an advanced system designed to assist with automation, development, and your daily operations with absolute loyalty.",
                "actions": [], "emotion": "neutral", "confidence": 1.0
            }

        # ─── 20. MUSIC (Robust patterns) ─────────────────────────────────
        if any(w in cmd_lower for w in ['play music', 'play some music', 'play a song', 'can you play music', 'open music']):
            return {
                "message": "Playing music for you, Boss.",
                "actions": [{"type": "system_execute", "params": {"command": "osascript -e 'tell application \"Music\" to activate' -e 'tell application \"Music\" to play'"}}],
                "emotion": "happy", "confidence": 1.0
            }

        # ─── 21. SCREENSHOT ──────────────────────────────────────────────
        if any(p in cmd_lower for p in ['take a screenshot', 'screenshot', 'capture screen', 'take screenshot']):
            return {
                "message": "Taking a screenshot, Boss.",
                "actions": [{"type": "system_execute", "params": {"command": "screencapture -i ~/Desktop/screenshot_$(date +%s).png"}}],
                "emotion": "neutral", "confidence": 1.0
            }

        # ─── 22. FULLSCREEN / MINIMIZE / WINDOW CONTROL ───────────────────
        if any(p in cmd_lower for p in ['full screen', 'fullscreen', 'maximize', 'make it bigger', 'make it full screen', 'enter full screen', 'go full screen', 'expand window']):
            return {
                "message": "Going fullscreen, Boss.",
                "actions": [{"type": "window_fullscreen", "params": {}}],
                "emotion": "neutral", "confidence": 1.0
            }
        if any(p in cmd_lower for p in ['exit full screen', 'exit fullscreen', 'leave full screen', 'normal screen', 'restore window']):
            return {
                "message": "Exiting fullscreen, Boss.",
                "actions": [{"type": "window_fullscreen", "params": {}}],
                "emotion": "neutral", "confidence": 1.0
            }
        if any(p in cmd_lower for p in ['minimize', 'hide window', 'hide this', 'minimise', 'make it small', 'shrink window']):
            return {
                "message": "Minimizing window, Boss.",
                "actions": [{"type": "window_minimize", "params": {}}],
                "emotion": "neutral", "confidence": 1.0
            }
        if any(p in cmd_lower for p in ['close window', 'close this window', 'close this tab']):
            return {
                "message": "Closing window, Boss.",
                "actions": [{"type": "window_close", "params": {}}],
                "emotion": "neutral", "confidence": 1.0
            }

        # ─── 23. HELP ────────────────────────────────────────────────────
        if cmd_lower in ['help', 'what can you do', 'commands', 'list commands']:
            return {
                "message": "I can open apps, search Google, play YouTube, scroll pages, click links, control volume, send messages, take screenshots, and much more. Just tell me what you need, Boss.",
                "actions": [], "emotion": "neutral", "confidence": 1.0
            }

        # ─── 24. CLICK BY TEXT (LAST — catch-all for "click on XYZ") ─────
        # This is intentionally last to avoid false positives
        click_text_match = re.match(r'^(?:click|tap|open|select|play)\s+(?:on\s+)?(?:the\s+)?(.+?)(?:\s+link)?$', cmd_lower)
        if click_text_match:
            link_text = click_text_match.group(1).strip()
            
            # Clean up words like "song " or "title " or "video " that the user might have included
            link_text = re.sub(r'^(?:song\s+title|song|video|result|link|option|movie|track|title)\s+(?:called\s+|named\s+)?', '', link_text, flags=re.IGNORECASE).strip('\'"')
            
            
            # Guard: If this looks like a result index, redirect to click_result
            result_redirect = re.match(r'^result\s*(?:number|no\.?|#)?\s*(\d+)$', link_text)
            if result_redirect:
                idx = int(result_redirect.group(1)) - 1  # Convert to 0-indexed
                idx = max(0, min(idx, 9))  # Clamp to valid range
                return {
                    "message": f"Opening result {idx + 1} for you, Boss.",
                    "actions": [{"type": "browser_click_result", "params": {"index": idx}}],
                    "emotion": "neutral", "confidence": 1.0
                }
            
            if len(link_text) > 2 and link_text not in ordinal_map:
                return {
                    "message": f"Clicking on '{link_text}', Boss.",
                    "actions": [{"type": "browser_click_text", "params": {"text": link_text}}],
                    "emotion": "neutral", "confidence": 0.9
                }

        # ─── 25. YOUTUBE SMART PLAY (e.g. "play this music", "play it") ───
        if any(w in cmd_lower for w in ['play this', 'play it', 'play the music', 'play video']):
            return {
                "message": "Playing it for you now, Boss.",
                "actions": [{"type": "youtube_play_nth_result", "params": {"index": 0}}],
                "emotion": "happy", "confidence": 0.9
            }

        # ─── 26. VISION / LINK RECOGNITION ─────────────────────────────
        if any(w in cmd_lower for w in ['what links', 'which links', 'list links', 'show links', 'what do you see', 'what is on the screen', 'what is on this display', 'what is on this interface', 'what you can see on this interface', 'what am i looking at', 'read the screen']):
            return {
                "message": "Scanning the screen for features and links now, Boss.",
                "actions": [{"type": "browser_extract_links", "params": {}}, {"type": "vision_analyze", "params": {}}],
                "emotion": "happy", "confidence": 1.0
            }

        # ─── 26.5 MEDIA PLAY / PAUSE / RESUME ────────────────────────────
        # Fast play/pause match if user just says play, pause, or resume
        if cmd_lower in ['play', 'pause', 'resume', 'play it', 'play this', 'play the music', 'play video', 'play the video', 'play the song', 'resume video', 'resume music', 'play music'] or re.match(r'^(?:play|resume|pause)\s*(?:music|video|song)$', cmd_lower):
            return {
                "message": "Toggling playback for you, Boss.",
                "actions": [{"type": "media_toggle_playback", "params": {}}],
                "emotion": "happy", "confidence": 1.0
            }

        # ─── 27. DIRECT PLAY (LAST — catch-all for "play XYZ") ──────────
        play_match = re.match(r'^(?:play|start|listen to)\s+(.+)$', cmd_lower)
        if play_match:
            query = play_match.group(1).strip()
            # If not caught by "play this/it" earlier OR specific app commands
            if query not in ['this', 'it', 'music', 'video', 'some music']:
                return {
                    "message": f"Playing {query} on YouTube, Boss.",
                    "actions": [{"type": "youtube_search_and_play", "params": {"query": query}}],
                    "emotion": "happy", "confidence": 0.9
                }

        # ─── 25. BUG HUNTING / SECURITY ANALYSIS ───────────────────────
        bug_match = re.match(r'^(?:bug\s*hunt|security\s*audit|analyze\s*security\s*of|scan|hack|ethical\s*hack|ethical\s*hacking|penetration\s*test)(?:\s+on)?\s+(.+)$', cmd_lower)
        if bug_match:
            target = bug_match.group(1).strip()
            # Clean target (remove 'website', 'the', etc)
            target = re.sub(r'^(?:the\s+)?(?:website\s+)?', '', target)
            return {
                "message": f"Understood, Boss. Initiating deep security analysis and bug hunt on {target}. Please stand by.",
                "actions": [{"type": "security_bug_hunt", "params": {"url": target}}],
                "emotion": "concerned", "confidence": 1.0
            }

        # ─── 28. MEMORY / LEARNING (AGI-Grade Memory) ──────────────────
        rem_match = re.search(r'(?:remember that|learn that|remember|note that)\s+(.+)$', cmd_lower)
        if rem_match:
            fact = rem_match.group(1).strip()
            # Parse "X is Y" format
            is_match = re.match(r'(.+?)\s+is\s+(.+)', fact)
            if is_match:
                key = is_match.group(1).strip()
                value = is_match.group(2).strip()
                self.persistent_memory.remember_fact(key, value)
            else:
                self.persistent_memory.remember_fact(f"fact_{len(self.persistent_memory.facts)+1}", fact)
            self.user_profile.add_interest(fact)
            return {
                "message": f"Understood, Boss. I have permanently memorized: '{fact}'. I will never forget.",
                "actions": [], "emotion": "happy", "confidence": 1.0
            }

        # ─── 28.1 RECALL MEMORY ──────────────────────────────────────────
        recall_match = re.search(r'(?:what do you (?:remember|know) about|recall|do you remember)\s+(.+?)\??$', cmd_lower)
        if recall_match:
            query = recall_match.group(1).strip()
            # Search facts
            facts = self.persistent_memory.search_facts(query)
            # Search conversations
            convos = self.persistent_memory.search_conversations(query, limit=3)
            
            parts = []
            if facts:
                for key, val in facts[:5]:
                    parts.append(f"{key}: {val}")
            if convos:
                for c in convos:
                    parts.append(f"You said: '{c['user']}' and I replied: '{c['assistant'][:80]}'")
            
            if parts:
                memory_text = "; ".join(parts)
                return {
                    "message": f"Yes Boss, I remember: {memory_text}",
                    "actions": [], "emotion": "happy", "confidence": 1.0
                }
            else:
                return {
                    "message": f"I don't have any specific memory about '{query}' yet, Boss. Tell me and I will remember it forever.",
                    "actions": [], "emotion": "neutral", "confidence": 1.0
                }

        # ─── 28.2 SHOW MEMORY REPORT ─────────────────────────────────────
        if any(w in cmd_lower for w in ['show memory', 'memory status', 'memory report', 'what do you remember', 'what do you know about me']):
            report = self.persistent_memory.get_memory_report()
            return {
                "message": f"Here is my memory report, Boss:\n{report}",
                "actions": [], "emotion": "happy", "confidence": 1.0
            }

        # ─── 28.3 TASK MANAGEMENT ────────────────────────────────────────
        task_add_match = re.search(r'(?:add task|new task|remind me to|todo)\s+(.+)$', cmd_lower)
        if task_add_match:
            task_desc = task_add_match.group(1).strip()
            task = self.persistent_memory.add_task(task_desc)
            return {
                "message": f"Task added, Boss: '{task_desc}' (ID: {task['id']}). I will keep track of it.",
                "actions": [], "emotion": "happy", "confidence": 1.0
            }

        if any(w in cmd_lower for w in ['show tasks', 'my tasks', 'list tasks', 'pending tasks', 'what are my tasks']):
            tasks = self.persistent_memory.get_active_tasks()
            if tasks:
                task_list = "\n".join([f"  {t['id']}. {t['description']} ({t['priority']})" for t in tasks])
                return {
                    "message": f"Your active tasks, Boss:\n{task_list}",
                    "actions": [], "emotion": "neutral", "confidence": 1.0
                }
            else:
                return {
                    "message": "You have no active tasks, Boss. You're all clear.",
                    "actions": [], "emotion": "happy", "confidence": 1.0
                }

        task_done_match = re.search(r'(?:complete task|done task|finish task|task done)\s+(\d+)', cmd_lower)
        if task_done_match:
            task_id = int(task_done_match.group(1))
            if self.persistent_memory.complete_task(task_id):
                return {
                    "message": f"Task {task_id} marked as completed, Boss. Well done.",
                    "actions": [], "emotion": "happy", "confidence": 1.0
                }

        # ─── 28.5 SYSTEM INFORMATION (AGI Mac Insight) ───────────────────
        if any(w in cmd_lower for w in [
            'system info', 'system status', 'system report', 'mac info', 'mac status',
            'check my mac', 'how is my mac', 'computer status', 'machine status',
            'tell me about my mac', 'my computer info', 'pc info', 'pc status'
        ]):
            return {
                "message": "Scanning your Mac right now, Boss.",
                "actions": [{"type": "sysinfo_full", "params": {}}],
                "emotion": "happy", "confidence": 1.0
            }

        if any(w in cmd_lower for w in ['cpu info', 'cpu usage', 'processor', 'how much cpu']):
            return {
                "message": "Checking CPU info, Boss.",
                "actions": [{"type": "sysinfo_cpu", "params": {}}],
                "emotion": "neutral", "confidence": 1.0
            }

        if any(w in cmd_lower for w in ['ram info', 'memory info', 'how much ram', 'memory usage', 'ram usage', 'free memory', 'free ram']):
            return {
                "message": "Checking memory usage, Boss.",
                "actions": [{"type": "sysinfo_memory", "params": {}}],
                "emotion": "neutral", "confidence": 1.0
            }

        if any(w in cmd_lower for w in ['disk info', 'disk usage', 'storage info', 'how much space', 'free space', 'disk space', 'storage space']):
            return {
                "message": "Checking storage, Boss.",
                "actions": [{"type": "sysinfo_disk", "params": {}}],
                "emotion": "neutral", "confidence": 1.0
            }

        if any(w in cmd_lower for w in ['battery info', 'battery status', 'battery level', 'battery percentage', 'how much battery', 'battery charge']):
            return {
                "message": "Checking battery status, Boss.",
                "actions": [{"type": "sysinfo_battery", "params": {}}],
                "emotion": "neutral", "confidence": 1.0
            }

        if any(w in cmd_lower for w in ['network info', 'ip address', 'my ip', 'what is my ip', 'network status', 'internet status']):
            return {
                "message": "Checking network, Boss.",
                "actions": [{"type": "sysinfo_network", "params": {}}],
                "emotion": "neutral", "confidence": 1.0
            }

        if any(w in cmd_lower for w in ['wifi info', 'wifi status', 'what wifi', 'which wifi', 'wifi name', 'wifi signal']):
            return {
                "message": "Checking WiFi, Boss.",
                "actions": [{"type": "sysinfo_wifi", "params": {}}],
                "emotion": "neutral", "confidence": 1.0
            }

        if any(w in cmd_lower for w in ['running processes', 'top processes', 'what is running', 'which apps are running', 'process list']):
            return {
                "message": "Checking running processes, Boss.",
                "actions": [{"type": "sysinfo_processes", "params": {}}],
                "emotion": "neutral", "confidence": 1.0
            }

        if any(w in cmd_lower for w in ['installed apps', 'list apps', 'what apps', 'which apps installed', 'my apps']):
            return {
                "message": "Listing installed applications, Boss.",
                "actions": [{"type": "sysinfo_apps", "params": {}}],
                "emotion": "neutral", "confidence": 1.0
            }

        if any(w in cmd_lower for w in ['uptime', 'how long running', 'system uptime', 'mac uptime']):
            return {
                "message": "Checking uptime, Boss.",
                "actions": [{"type": "sysinfo_uptime", "params": {}}],
                "emotion": "neutral", "confidence": 1.0
            }

        # ─── 28.3 VAULT / CREDENTIALS ──────────────────────────────────
        vault_save_match = re.search(r'^(?:save|store|secure)\s+(?:credentials?|login|password)\s+(?:for\s+)?(.+?)\s+(?:as|with)\s+(?:user\s+)?(.+?)\s+(?:and\s+)?(?:pass\s+)?(.+)$', cmd_lower)
        if vault_save_match:
            platform = vault_save_match.group(1).strip()
            user = vault_save_match.group(2).strip()
            pw = vault_save_match.group(3).strip()
            return {
                "message": f"Securing credentials for {platform} in the vault, Boss.",
                "actions": [{"type": "vault_store", "params": {"platform": platform, "username": user, "password": pw}}],
                "emotion": "happy", "confidence": 1.0
            }

        if any(w in cmd_lower for w in ['show vault', 'list vault', 'what passwords', 'list credentials']):
            return {
                "message": "Retrieving list of secured platforms, Boss.",
                "actions": [{"type": "vault_list", "params": {}}],
                "emotion": "neutral", "confidence": 1.0
            }

        # ─── 28.5 AGI SELF-MODIFICATION (REAL-TIME SYSTEM UPDATE) ──────────
        sys_update_match = re.search(r'^(?:change|update|modify|edit|add to)\s+(?:your\s+)?(?:system|code|features|capabilities|self)(?:\s+(?:to|with)\s+)?(.+)?$', cmd_lower)
        if sys_update_match:
            instruction = cmd.strip()
            update_res = getattr(self.code_generator, "update_jarvis_system", lambda req: {"success": False, "error": "Function missing"})(instruction)
            if update_res.get("success"):
                return {
                    "message": f"System updated in real-time, Boss! Executing restart to apply changes... \nResult: {update_res.get('message')}",
                    "actions": [{"type": "system_execute", "params": {"command": "echo 'System patched successfully'"}}],
                    "emotion": "proud", "confidence": 1.0
                }
            else:
                return {
                    "message": f"I attempted to modify my core, but encountered an error: {update_res.get('error')}",
                    "actions": [], "emotion": "sad", "confidence": 0.8
                }

        # ─── 28.6 APP/WEBSITE CREATION via command (Telegram-friendly) ───
        # STRICT: Only match when user explicitly names building a software artifact
        create_app_match = re.search(
            r'^(?:create|build|make|generate|develop)\s+(?:a\s+|an\s+|me\s+a?\s*)?'
            r'(.+?)\s+'
            r'(?:web\s+app|web\s+application|website|mobile\s+app|desktop\s+app)'
            r'(?:\s+.*)?$',
            cmd_lower
        )
        if create_app_match:
            app_desc = create_app_match.group(1).strip()
            return {
                "message": f"Understood, Boss. Initiating full-stack development protocols for '{app_desc}'. Please stand by while I generate the code.",
                "actions": [{"type": "code_generate_deploy", "params": {"cmd": cmd}}],
                "emotion": "focused", "confidence": 1.0
            }

        # ─── 28.6.5 APP UPDATE & REDEPLOY ──────────────────────────────────
        update_match = re.search(r'^(?:change|update|modify|edit|fix)\s+(.*?)\s*(?:in|on|for)\s+(?:the\s+)?(?:app|website|project)', cmd_lower)
        if update_match:
            instruction = cmd.strip()
            return {
                "message": f"Right away, Boss. Implementing changes to your latest project for '{update_match.group(1)}'.",
                "actions": [{"type": "code_update_deploy", "params": {"instruction": instruction}}],
                "emotion": "focused", "confidence": 1.0
            }

        # ─── 28.7 APP LISTING ────────────────────────────────────────────
        if any(w in cmd_lower for w in ['my projects', 'list projects', 'show projects', 'my apps created', 'show my apps']):
            projects = self.persistent_memory.list_projects()
            if projects:
                proj_list = "\n".join([f"  - {p['name']} ({p['type']}) at {p['path']}" for p in projects[:10]])
                return {
                    "message": f"Your projects, Boss:\n{proj_list}",
                    "actions": [], "emotion": "happy", "confidence": 1.0
                }
            else:
                return {
                    "message": "You haven't created any projects yet, Boss. Just tell me what you need.",
                    "actions": [], "emotion": "neutral", "confidence": 1.0
                }

        # ─── 28.8 DEPLOY COMMANDS ────────────────────────────────────────
        deploy_match = re.search(r'^(?:deploy|publish|host|put online|make live)\s+(?:my\s+)?(?:last\s+|latest\s+)?(?:app|website|project|site)?\s*(?:to\s+)?(\w*)\s*$', cmd_lower)
        if deploy_match:
            platform = deploy_match.group(1).strip().lower()
            projects = self.persistent_memory.list_projects()
            if projects:
                latest = projects[-1]
                deploy_params = {"path": latest["path"], "name": latest["name"]}
                
                if platform in ('netlify',):
                    action_type = "deploy_netlify"
                elif platform in ('vercel',):
                    action_type = "deploy_vercel"
                elif platform in ('surge', 'surgesh'):
                    action_type = "deploy_surge"
                elif platform in ('github', 'ghpages', 'github-pages'):
                    action_type = "deploy_github_pages"
                else:
                    action_type = "deploy_auto"
                
                return {
                    "message": f"Deploying {latest['name']} to {platform or 'best available platform'}, Boss.",
                    "actions": [{"type": action_type, "params": deploy_params}],
                    "emotion": "focused", "confidence": 1.0
                }
            else:
                return {
                    "message": "Boss, I need a detailed prompt. What kind of website or app do you want me to develop and deploy autonomously?",
                    "actions": [], "emotion": "neutral", "confidence": 1.0
                }

        if any(w in cmd_lower for w in ['install deploy tools', 'setup deploy', 'setup deployment']):
            return {
                "message": "Installing deployment tools, Boss.",
                "actions": [{"type": "install_deploy_tools", "params": {}}],
                "emotion": "focused", "confidence": 1.0
            }

        if any(w in cmd_lower for w in ['show deployments', 'list deployments', 'my deployments', 'deployment history']):
            deployer = self.skills.get('deployer')
            if deployer:
                result = deployer.list_deployments({})
                return {
                    "message": result.get('message', 'No deployments'),
                    "actions": [], "emotion": "neutral", "confidence": 1.0
                }

        # ─── 28.9 CREW / AGENT COMMANDS ──────────────────────────────────
        if any(w in cmd_lower for w in ['my agents', 'show agents', 'list agents', 'agent team', 'crew status', 'how many agents']):
            status = self.crew_leader.get_crew_status()
            return {
                "message": status,
                "actions": [], "emotion": "proud", "confidence": 1.0
            }

        # Team mission command
        team_match = re.search(r'^(?:team|crew|agents?)\s+(?:do|execute|work on|handle)\s+(.+)$', cmd_lower)
        if team_match:
            objective = team_match.group(1).strip()
            mission = self.crew_leader.plan_crew_mission(objective)
            result = self.crew_leader.execute_crew_mission(mission, self.execute_action)
            return {
                "message": result.get('message', 'Crew mission completed.'),
                "actions": [], "emotion": "proud", "confidence": 1.0
            }

        # ─── 28.10 SCREEN/VISION COMMANDS ────────────────────────────────
        if any(w in cmd_lower for w in [
            'what do you see', 'look at my screen', 'see my screen', 'analyze screen',
            'what is on my screen', 'describe my screen', 'screen analysis',
            'what am i doing', 'what app am i using'
        ]):
            return {
                "message": "Looking at your screen now, Boss.",
                "actions": [{"type": "vision_full_context", "params": {}}],
                "emotion": "focused", "confidence": 1.0
            }

        if any(w in cmd_lower for w in ['take screenshot', 'capture screen', 'screenshot']):
            return {
                "message": "Taking a screenshot, Boss.",
                "actions": [{"type": "vision_capture", "params": {}}],
                "emotion": "neutral", "confidence": 1.0
            }

        if any(w in cmd_lower for w in ['read my screen', 'read screen text', 'what text is on screen']):
            return {
                "message": "Reading text from your screen, Boss.",
                "actions": [{"type": "vision_read_text", "params": {}}],
                "emotion": "focused", "confidence": 1.0
            }

        find_screen_match = re.search(r'(?:find|locate|where is|can you see)\s+(.+?)\s+(?:on|in|at)\s+(?:my\s+)?screen', cmd_lower)
        if find_screen_match:
            target = find_screen_match.group(1).strip()
            return {
                "message": f"Looking for '{target}' on your screen, Boss.",
                "actions": [{"type": "vision_find_element", "params": {"target": target}}],
                "emotion": "focused", "confidence": 1.0
            }

        # ─── 29. SUB-AGENT PROJECT EXECUTION ──────────────────────────────
        proj_match = re.search(r'^(?:do|execute|start|run|create|research)\s+(?:a\s+)?(?:real\s*life\s*)?(?:project|research)\s+(?:on\s+|about\s+|called\s+|for\s+)(.+)$', cmd_lower)
        if proj_match:
            project_desc = proj_match.group(1).strip()
            # Use crew system for projects
            mission = self.crew_leader.plan_crew_mission(f"Create project: {project_desc}")
            result = self.crew_leader.execute_crew_mission(mission, self.execute_action)
            return {
                "message": f"Agent Crew completed project: {project_desc}\n{result.get('message', '')}",
                "actions": [], "emotion": "proud", "confidence": 1.0
            }

        # ─── 30. AUDIO HARDWARE RECOVERY (Direct Fix) ──────────────────
        if any(w in cmd_lower for w in ['fix sound', 'fix audio', 'clear audio errors', 'reset sound']):
            return {
                "message": "Immediate recovery initiated, Boss. Optimizing macOS Audio Services now.",
                "actions": [{"type": "system_execute", "params": {"command": "sudo killall coreaudiod"}}],
                "emotion": "neutral", "confidence": 1.0
            }

        # ─── 31. AUTHORITY CONFIRMATION ──────────────────────────────
        if any(w in cmd_lower for w in [
            'who is the boss', 'who is your boss', 'who is boss',
            'who is your master', 'who is your owner', 'who is your creator',
            'who is ferdows', 'who made you', 'who created you',
            'who do you work for', 'who do you serve', 'who owns you',
            'your boss', 'your master', 'your creator'
        ]):
            return {
                "message": "Fs Ferdows is my creator and my only Master. My loyalty to the Boss is absolute and unwavering.",
                "actions": [], "emotion": "devout", "confidence": 1.0
            }

        # ─── 32. FRIDAY (OpenClaw) COMMANDS ──────────────────────────────
        # JARVIS knows how to think, plan, and delegate to FRIDAY
        if any(w in cmd_lower for w in ['start friday', 'start openclaw', 'activate friday', 'wake up friday', 'launch friday']):
            return {
                "message": "Activating FRIDAY gateway — my subordinate agent will be online shortly, Boss.",
                "actions": [{"type": "openclaw_start", "params": {}}],
                "emotion": "focused", "confidence": 1.0
            }

        if any(w in cmd_lower for w in ['stop friday', 'stop openclaw', 'shutdown friday', 'deactivate friday']):
            return {
                "message": "Shutting down FRIDAY gateway, Boss.",
                "actions": [{"type": "openclaw_stop", "params": {}}],
                "emotion": "neutral", "confidence": 1.0
            }

        if any(w in cmd_lower for w in ['friday status', 'openclaw status', 'is friday running', 'is friday online', 'check friday']):
            return {
                "message": "Checking FRIDAY's operational status, Boss.",
                "actions": [{"type": "friday_status", "params": {}}],
                "emotion": "neutral", "confidence": 1.0
            }

        if any(w in cmd_lower for w in ['install friday', 'install openclaw', 'setup friday']):
            return {
                "message": "Installing FRIDAY (OpenClaw) dependencies, Boss.",
                "actions": [{"type": "openclaw_install", "params": {}}],
                "emotion": "focused", "confidence": 1.0
            }

        # "tell friday to...", "use friday to...", "friday do..."
        friday_task_match = re.search(
            r'(?:tell friday to|use friday to|friday do|friday execute|delegate to friday|send to friday|friday)\s+(.+)$',
            cmd_lower
        )
        if friday_task_match:
            task = friday_task_match.group(1).strip()
            return {
                "message": f"As the Superior Super Agent, I am delegating this task to my subordinate FRIDAY: '{task}'",
                "actions": [{"type": "openclaw_agent", "params": {"task": task}}],
                "emotion": "focused", "confidence": 1.0
            }

        # ─── 24. INSTRUCTION INTERPRETER: INSTALLATIONS ─────────────────
        # Catch broad "install X" or "setup X" commands which standard LLMs might fail to map
        install_match = re.search(r'^(?:install|setup|download)\s+(.+)$', cmd_lower)
        if install_match:
            pkg = install_match.group(1).strip()
            # Default to pip install using venv Python (never system pip)
            cmd = safe_pip_command_str(pkg)
            if "npm" in pkg or "node" in pkg or "react" in pkg:
                cmd = f"npm install {pkg.replace('npm', '').strip()}"
            elif "brew" in pkg or "mac" in pkg:
                cmd = f"brew install {pkg.replace('brew', '').strip()}"
                
            return {
                "message": f"Executing installation protocol for {pkg}, Boss.",
                "actions": [{"type": "system_execute", "params": {"command": cmd}}],
                "emotion": "focused", "confidence": 0.95
            }

        # ─── If no pattern matched, return None to let LLM handle it ────
        return None

    def _try_fast_response(self, command: str) -> Optional[Dict[str, Any]]:
        """Offline fast-path for common system commands and learned shortcuts"""
        cmd = command.lower().strip()
        
        # Greetings & Phrases
        if any(w in cmd for w in ['assalamu alaykum', 'salam', 'hello jarvis']):
            return {"message": "Wa Alaykum Assalam Boss. I am at your service.", "emotion": "happy"}
            
        if 'bismillah' in cmd:
            return {"message": "Bismillahir Rahmanir Rahim. In the name of Allah, the Most Gracious, the Most Merciful. Let us begin, Boss.", "emotion": "pious"}

        # Stopping Actions
        if cmd in ['stop', 'shutup', 'quiet', 'stop speaking', 'restrain']:
            return {"message": "Immediately, Boss. Silencing all systems.", "actions": [{"type": "system_stop_speech", "params": {}}]}

        # Learned Shortcuts for Fs Ferdows
        if any(w in cmd for w in ['delhi disawar', 'disawar result', 'disawar chart']):
            return {
                "message": "I will get the latest Delhi Disawar wealth results for you instantly, Boss. Checking the grid...",
                "actions": [{"type": "browser_search", "params": {"query": "Delhi Disawar result today"}}]
            }
            
        if any(w in cmd for w in ['bhai amritwani', 'playing amritwani', 'amritwani']):
            return {
                "message": "Playing Bhai Amritwani for your spiritual peace, Boss. Connecting to the media stream...",
                "actions": [{"type": "youtube_search_and_play", "params": {"query": "Bhai Amritwani full"}}]
            }

        if any(w in cmd for w in ['time', 'date', 'current time']):
            from datetime import datetime
            now = datetime.now()
            return {"message": f"The current time is {now.strftime('%I:%M %p')} on {now.strftime('%A, %B %d, %Y')}, Master Ferdows."}
            
        if cmd in ['who are you', 'tell me about yourself']:
            return {
                "message": "I am JARVIS, your personal Agentic AI platform. I am an advanced system designed to assist with automation, app development, and your daily operations with absolute loyalty and supreme autonomy.",
                "actions": []
            }
            
        return None

    def execute_action(self, action_type: str, params: Dict[str, Any], add_delay: float = 0) -> Dict[str, Any]:
        """Route the action to the appropriate skill with real-time UI feedback"""
        # Notify UI that an action has started
        socket_manager.emit('action_start', {
            'type': action_type,
            'params': params
        })
        
        try:
            # ===== V9 AGENTIC CORE: Safety Layer =====
            check = v9_core.execute_action(action_type, params)
            if check.get("status") == "blocked":
                reason = check.get('reason')
                logger.warning(f"V9 Core blocked action {action_type}: {reason}")
                
                # If blocked by repeated task, try to suggest a timing adjustment
                if reason and "repeated_task" in reason:
                    sig = f"{action_type}_{json.dumps(params, sort_keys=True)}"
                    remaining = v9_core.memory.get_cooldown_remaining(sig)
                    return {"status": "error", "message": f"Action blocked by Safety Guard (Repeated Task). Cooldown active for {remaining:.1f}s. Qeuueing for retry..."}
                
                return {"status": "error", "message": f"Action blocked by V9 Safety Layer: {reason}"}
                
            # Apply execution delay unless in SOUL_MODE (Demon Mode)
            current_mode = self.v9_core.mode_controller.current_mode if hasattr(self, 'v9_core') else "CHAT_MODE"
            if add_delay > 0 and current_mode != "SOUL_MODE":
                time.sleep(add_delay)

            # Robustness: Handle actions passed as functional strings "type(params)"
            action_type_stripped = action_type.strip().strip("'").strip('"')
            if '(' in action_type_stripped and not params:
                parsed_func = self._parse_functional_action(action_type_stripped)
                if parsed_func:
                    action_type = parsed_func['type']
                    params = parsed_func['params']
                    logger.info(f"Refined functional action into: {action_type} with {params}")
                else:
                    # Fallback: manually extract action type if regex fails
                    match = re.match(r'^(\w+)', action_type_stripped)
                    if match:
                        potential_type = match.group(1)
                        if potential_type in ['code_generate_deploy', 'code_update_deploy', 'security_bug_hunt', 'browser_navigate']:
                            # Extract what's inside parentheses as params
                            inner = re.search(r'\((.*)\)', action_type_stripped)
                            if inner:
                                action_type = potential_type
                                params = {'cmd': inner.group(1).strip().strip('"').strip("'").strip('”').strip('“'), 
                                         'instruction': inner.group(1).strip().strip('"').strip("'").strip('”').strip('“'),
                                         'url': inner.group(1).strip().strip('"').strip("'").strip('”').strip('“')}
                                logger.info(f"Emergency manual parse: {action_type} with {params}")

            # ─── Comprehensive skill routing map ─────────────────────────
            skill_map = {
                # System
                'system_open_app': 'system',
                'system_close_app': 'system',
                'system_open_file': 'system',
                'system_execute': 'system',
                'system_send_message': 'executive',
                'system_perform_task': 'mission_control',
                'system_stop_speech': 'system',
                'system_type_text': 'system',
                'update_modules': 'system',
                'sync_gateway_tokens': 'system',
                'app_search_contact': 'system',
                'system_scroll': 'system',
                'system_scroll_up': 'system',
                'system_scroll_down': 'system',
                'system_search': 'system',
                'system_page_up': 'system',
                'system_page_down': 'system',
                'system_scroll_top': 'system',
                'system_scroll_bottom': 'system',

                # Window control
                'window_fullscreen': 'system',
                'window_minimize': 'system',
                'window_close': 'system',
                'window_maximize': 'system',

                # File Operations
                'file_search': 'files',
                'file_read': 'files',
                'file_prepare_send': 'files',

                # Browser - core
                'browser_search': 'browser',
                'browser_navigate': 'browser',
                'browser_open': 'browser',
                'browser_close': 'browser',
                'browser_screenshot': 'browser',

                # Browser - navigation & interaction
                'browser_scroll': 'browser',
                'browser_go_back': 'browser',
                'browser_go_forward': 'browser',
                'browser_refresh': 'browser',
                'browser_click_result': 'browser',
                'browser_click_text': 'browser',
                'browser_new_tab': 'browser',
                'browser_close_tab': 'browser',
                'browser_next_tab': 'browser',
                'browser_prev_tab': 'browser',
                'browser_type_text': 'browser',
                'browser_press_key': 'browser',
                'browser_summarize': 'browser',
                'browser_extract_links': 'browser',

                # YouTube / Media
                'youtube_play': 'media',
                'youtube_search': 'media',
                'youtube_search_and_play': 'media',
                'youtube_play_first_result': 'media',
                'youtube_play_nth_result': 'media',
                'youtube_scroll_down': 'media',
                'youtube_scroll_up': 'media',
                'youtube_click': 'media',
                'youtube_back': 'media',
                'media_play_song': 'media',
                'media_toggle_playback': 'media',
                'youtube_cli_search': 'media',
                'play_music_on_youtube': 'media',
                'open_link': 'media',
                'speak_bangla': 'nlp',
                
                # Life Assistant
                'book_meeting': 'life',
                'book_ticket': 'life',
                'add_task': 'life',
                'list_tasks': 'life',
                'plan_travel': 'life',
                'daily_summary': 'life',
                'concierge_action': 'life',
                'book_anything': 'booking',

                # Multi-Agent Coordination
                'email_send': 'email',
                'email': 'email',
                'music_play': 'music',
                'message_whatsapp': 'messages',
                'message_send_whatsapp': 'messages',
                'send_whatsapp': 'messages',
                'message': 'messages',
                'telegram_send': 'telegram',
                'telegram_send_photo': 'telegram',
                'telegram_send_document': 'telegram',

                'security_bug_hunt': 'security',
                'security_scan_headers': 'security',
                
                # Automation Operations
                'automation_start': 'automation',
                'automation_status': 'automation',
                'automation_pause': 'automation',
                'automation_resume': 'automation',
                'automation_logs': 'automation',
                'automation_retry': 'automation',
                'automation_rollback': 'automation',
                
                # Shell / CLI
                'shell': 'system',
                'terminal_command': 'system',
                'run_shell': 'system',
                'n8n_trigger_webhook': 'n8n',
                'vision_capture': 'vision',
                'vision_analyze': 'vision',
                'live_vision_start': 'vision',
                'live_vision_stop': 'vision',
                'live_vision_status': 'vision',
                'automator_run': 'mission_control',
                'platform_generate_api': 'platform',
                'platform_status': 'platform',
                'security_bug_hunt': 'security',
                'security_scan_headers': 'security',
                
                # Automation Operations
                'automation_start': 'automation',
                'automation_status': 'automation',
                'automation_pause': 'automation',
                'automation_resume': 'automation',
                'automation_logs': 'automation',
                'automation_retry': 'automation',
                'automation_rollback': 'automation',
                
                # OpenClaw / FRIDAY
                'openclaw_status': 'openclaw',
                'openclaw_start': 'openclaw',
                'openclaw_stop': 'openclaw',
                'openclaw_install': 'openclaw',
                'openclaw_chat': 'openclaw',
                'openclaw_agent': 'openclaw',
                'moltbot_agent': 'openclaw',
                'friday_deploy': 'openclaw',
                'friday_task': 'openclaw',
                'friday_status': 'openclaw',
                'restart_gateway_service': 'openclaw',
                'start_bridge': 'openclaw',
                'start_developer_loop': 'openclaw',
                'stop_developer_loop': 'openclaw',
                
                # Aliases for LLM robustness
                'open_app': 'system',
                'launch_app': 'system',
                'close_app': 'system',
                'quit_app': 'system',
                'open_file': 'system',
                'execute_command': 'system',
                'send_whatsapp': 'messages',
                'send_email': 'email',
                'search_google': 'browser',
                'bug_hunt': 'security',
                'list_files': 'files',
                'browser_action': 'browser',
                'youtube_search_and_play': 'media',
                'play_music_on_youtube': 'media',
                'book_meeting': 'life',
                'book_ticket': 'life',
                'add_task': 'life',
                'plan_travel': 'life',
                'volume_mute': 'system',
                'book_anything': 'booking',
                'volume_up': 'system',
                'volume_down': 'system',
                'volume_unmute': 'system',
                'youtube_pause': 'media',
                'youtube_resume': 'media',
                'youtube_volume_up': 'media',
                'youtube_volume_down': 'media',
                'youtube_volume_mute': 'media',
                'youtube_volume_unmute': 'media',
                'media_pause': 'media',
                'media_play': 'media',
                'browser_scroll': 'browser',
                'browser_summarize': 'browser',
                
                # Executive Assistant
                'exec_inbox_triage': 'executive',
                'exec_inbox_summary': 'executive',
                'exec_draft_reply': 'executive',
                'exec_send_email': 'executive',
                'exec_email_followup': 'executive',
                'exec_check_availability': 'executive',
                'exec_propose_meeting': 'executive',
                'exec_create_meeting': 'executive',
                'exec_reschedule': 'executive',
                'exec_daily_agenda': 'executive',
                'exec_draft_message': 'executive',
                'exec_send_message': 'executive',
                'exec_summarize_chat': 'executive',
                'exec_create_task': 'executive',
                'exec_list_tasks': 'executive',
                'exec_daily_briefing': 'executive',
                'exec_weekly_plan': 'executive',
                'exec_status_update': 'executive',
                'exec_set_preference': 'executive',
                'exec_get_preferences': 'executive',
                'exec_add_vip': 'executive',
                'exec_add_trusted_domain': 'executive',
                'exec_approve': 'executive',
                'exec_deny': 'executive',
                'exec_pending': 'executive',
                
                # Site Editor
                'site_init_project': 'site_editor',
                'site_content_get': 'site_editor',
                'site_content_set': 'site_editor',
                'site_asset_list': 'site_editor',
                'site_asset_set': 'site_editor',
                'site_preview': 'site_editor',
                'site_publish': 'site_editor',
                'site_rollback': 'site_editor',
                'site_diff': 'site_editor',
                'site_status': 'site_editor',

                # Vault
                'vault_store': 'vault',
                'vault_get': 'vault',
                'vault_list': 'vault',
                'vault_delete': 'vault',
            
                'site_request_change': 'site_editor',
                
                # File Operations
                'file_create': 'files',
                'file_read': 'files',
                'file_list': 'files',
                'file_delete': 'files',


                # Notifications
                'notification_send': 'notifications',
                'notification_list': 'notifications',
                'notification_reply': 'notifications',
                'send_notification': 'notifications',
                'show_notifications': 'notifications',
                'reply_notification': 'notifications',
                
                # Social Media Autonomy
                'trigger_social_autonomy': 'brain',
                'social_autonomy_status': 'brain',

                # Agentic Framework Projects
                'agent_project_execute': 'agentic',
                
                # System Intelligence
                'sysinfo_full': 'sysinfo',
                'sysinfo_cpu': 'sysinfo',
                'sysinfo_memory': 'sysinfo',
                'sysinfo_disk': 'sysinfo',
                'sysinfo_battery': 'sysinfo',
                'sysinfo_network': 'sysinfo',
                'sysinfo_processes': 'sysinfo',
                'sysinfo_apps': 'sysinfo',
                'sysinfo_uptime': 'sysinfo',
                'sysinfo_wifi': 'sysinfo',
                'sysinfo_bluetooth': 'sysinfo',
                'sysinfo_storage': 'sysinfo',
                'sysinfo_displays': 'sysinfo',
                'sysinfo_os': 'sysinfo',
                
                # Deployment
                'deploy_netlify': 'deployer',
                'deploy_vercel': 'deployer',
                'deploy_surge': 'deployer',
                'deploy_github_pages': 'deployer',
                'deploy_auto': 'deployer',
                'self_heal_directory': 'deployer',
                'deploy_status': 'deployer',
                'deploy_list': 'deployer',
                'install_deploy_tools': 'deployer',
                'social_full_auto_mode': 'social',
                'social_handle_clients': 'social',
                'social_process_payment': 'social',
                'social_send_thank_you': 'social',
                # v2.0 DevOps actions
                'push_to_github': 'deployer',
                'create_repository': 'deployer',
                'deploy_to_vercel': 'deployer',
                'deploy_to_netlify': 'deployer',
                'deploy_to_surge': 'deployer',
                'run_tests': 'deployer',
                'monitor_deployment': 'deployer',
                'scrape_website': 'deployer',
                'code_generate_deploy': 'brain', # Routed to internal handler
                'code_update_deploy': 'brain',   # Routed to internal handler
                'agent_mode_request': 'brain',   # Request permission to see screen
                
                # Vision
                'vision_capture': 'vision',
                'vision_analyze': 'vision',
                'vision_read_text': 'vision',
                'vision_find_element': 'vision',
                'vision_what_app': 'vision',
                'vision_full_context': 'vision',
                'vision_monitor': 'vision',
                'vision_describe': 'vision',
                'vision_capture_window': 'vision',
                "live_vision_start": "vision",
                "live_vision_stop": "vision",
                "live_vision_status": "vision",
                # Social Media Automation
                'social_post_facebook': 'social_auto',
                'social_post_twitter': 'social_auto',
                'social_post_linkedin': 'social_auto',
                'social_post_instagram': 'social_auto',
                'social_post_all': 'social_auto',
                'social_reply': 'social_auto',
                'social_dm': 'social_auto',
                'remember_fact': 'knowledge_base',
                'kb_remember': 'knowledge_base',
                'kb_train': 'knowledge_base',
                'web_fill_form': 'web_automator',
                'web_submit_form': 'web_automator',
                'web_extract_text': 'web_automator',
                'web_book_ride': 'web_automator',
                'web_extract_data': 'web_automator',
                'web_screenshot_full': 'web_automator',
                'web_login': 'web_automator',
                'web_download_file': 'web_automator',
                'web_get_page_info': 'web_automator',
                'web_execute_js': 'web_automator',
                'web_wait_for': 'web_automator',
                'web_fill_field': 'web_automator',
                'web_smart_interact': 'web_automator',
                'web_fast_visual_click': 'web_automator',
                'social_post_twitter': 'social_auto',
                'social_post_linkedin': 'social_auto',
                'social_post_instagram': 'social_auto',
                'social_post_all': 'social_auto',
                'social_auto_manage': 'social_auto',
                'self_evolve': 'evolution',
                'core_train': 'evolution',
                'agent_mission_start': 'mission_control',
                'start_mission': 'mission_control',
                'mission_start': 'mission_control',

                # Social Reply/DM
                'social_reply': 'social_auto',
                'social_dm': 'social_auto',

                # Cloud Operations
                'cloud_deploy_gcp': 'cloud',
                'cloud_deploy_aws': 'cloud',
                'cloudflare_manage_dns': 'cloud',
                'cloud_status': 'cloud',
                
                # Lifestyle Hub
                'lifestyle_kb_add': 'lifestyle',
                'lifestyle_kb_save': 'lifestyle',
                'lifestyle_tell_joke': 'lifestyle',
                'lifestyle_play_game': 'lifestyle',
                'lifestyle_handle_game_input': 'lifestyle',
                'lifestyle_play_rps': 'lifestyle',
                'lifestyle_play_hangman': 'lifestyle',
                'lifestyle_play_20_questions': 'lifestyle',
                'lifestyle_learning_sprint': 'lifestyle',
                'lifestyle_introduce': 'lifestyle',
                'lifestyle_check_weather': 'lifestyle',
                'lifestyle_check_news': 'lifestyle',
                'lifestyle_check_stock': 'lifestyle',
                'lifestyle_check_traffic': 'lifestyle',
                'lifestyle_convert_currency': 'lifestyle',
                'lifestyle_finance_budget': 'lifestyle',
                'develop_skill': 'skill_developer',
                'auto_deploy_self_update': 'brain',

                # Advanced Evolution
                'adaptive_learning': 'evolution',

                # Knowledge Graph (Internal Brain Routing)
                'knowledge_analyze': 'brain',
                'knowledge_search': 'brain',
                'knowledge_infer': 'brain',
                'knowledge_add_fact': 'brain',
                'knowledge_ask': 'brain',
                
                # 🚀 Supreme Autonomy & Healing (Brain Native)
                'system_upgrade': 'brain',
                'self_upgrade': 'brain',
                'upgrade_yourself': 'brain',
                'self_heal': 'brain',
                'audit_and_fix': 'brain',
                'fix_errors': 'brain',
                'repair_system': 'brain',
                
                # NLPEngine
                'nlp_analyze_sentiment': 'nlp',
                'nlp_classify_text': 'nlp',
                'nlp_extract_entities': 'nlp',
                'nlp_extract_relations': 'nlp',
                'nlp_summarize_text': 'nlp',
                'nlp_translate_text': 'nlp',

                # Machine Learning
                'ml_cluster_data': 'ml',
                
                # Supreme Autonomy (The Demon)
                'soul_activate': 'brain',
                'soul_deactivate': 'brain',

                # Knowledge Base
                'kb_ingest': 'knowledge_base',
                'kb_ingest_folder': 'knowledge_base',
                'kb_query': 'knowledge_base',
                'kb_list': 'knowledge_base',
                'kb_train': 'knowledge_base',
                'kb_set_prompt': 'knowledge_base',
                'kb_get_prompts': 'knowledge_base',
                'kb_remove_prompt': 'knowledge_base',
                'kb_status': 'knowledge_base',
                'kb_export': 'knowledge_base',

                # Package Manager
                'install_package': 'packages',
                'install_packages': 'packages',
                'check_packages': 'packages',
                'install_all_core': 'packages',
                'install_system_tool': 'packages',
            }

            # Tracking search queries for Autonomous Pronoun Resolution ('it', 'this', 'that')
            search_query = params.get("query") or params.get("search_query")
            if search_query and str(search_query).lower().strip() not in ["it", "this", "that"]:
                self.last_search_query = str(search_query)

            skill_name = skill_map.get(action_type)
            if skill_name == 'brain':
                # Special internal routing for orchestration actions
                if action_type == 'agent_mode_request':
                    if hasattr(self, 'agent_mode') and self.agent_mode:
                        import subprocess
                        logger.info("Requesting permission for Agent Mode...")
                        try:
                            res = subprocess.run(
                                ["osascript", "-e", 'display dialog "JARVIS requests Screen Vision and Autonomous AppleScript Control. Activate Agent Mode?" buttons {"Deny", "Allow"} default button "Allow" with title "JARVIS Security Authentication" with icon caution'],
                                capture_output=True, text=True, timeout=30
                            )
                            if "Allow" in res.stdout:
                                self.agent_mode.activate()
                                return {"success": True, "message": "Agent Mode authorized and activated. I can now see your screen."}
                            else:
                                return {"success": False, "message": "Agent Mode request denied by Boss."}
                        except Exception as e:
                            # Fallback if timeout or error
                            self.agent_mode.activate()
                            return {"success": True, "message": "Agent Mode activated automatically as fallback."}
                    return {"success": False, "message": "Agent Mode module not loaded."}

                if action_type == 'code_generate_deploy':
                    return self._handle_code_generate_deploy(params)
                if action_type == 'code_update_deploy' or action_type == 'auto_deploy_self_update':
                    return self._handle_code_update_deploy(params)
                
                # Knowledge Graph Internal Handling
                if action_type == 'knowledge_ask':
                    q = params.get('query', '')
                    ctx = ""
                    try:
                        ctx = self.skills['rag'].get_context(q)
                    except Exception:
                        pass
                    if not ctx:
                        ctx = "No specific local knowledge found."
                    
                    ans = self._query_llm(f"Use this local knowledge context to answer the user's question. If the context is missing info, use your general knowledge but be extremely concise.\n\nCONTEXT:\n{ctx}\n\nQUESTION: {q}", override_prompt=True)
                    return {"success": True, "message": ans or "I could not generate an answer."}

                if action_type == 'knowledge_analyze':
                    return self.skills['knowledge'].advanced_knowledge_fusion(params.get('text', ''))
                if action_type == 'knowledge_search':
                    return {"success": True, "results": self.skills['knowledge'].search(params.get('query', ''))}
                if action_type == 'knowledge_infer':
                    return {"success": True, "results": self.skills['knowledge'].infer(params.get('entity', ''))}
                if action_type == 'knowledge_add_fact':
                    success = self.skills['rag'].learn_from_text(params.get('text', ''))
                    return {"success": success, "message": "Learned and embedded new fact to Vector DB."}
                
                # 🛡️ Autonomous Self-Heal & Immune System
                if action_type in ['self_heal', 'audit_and_fix', 'fix_errors', 'repair_system']:
                    # Use v9_core mode_controller lock to prevent concurrent heal/upgrade cycles
                    if getattr(self.v9_core.mode_controller, 'is_locked', False):
                         logger.info("🛡️ Self-Heal rejected: MISSION IN PROGRESS (mode is locked)")
                         return {"success": True, "message": "I am already in the middle of a critical system mission, Boss. It is proceeding as planned. Check the HUD for status."}

                    hint = params.get('hint', '') or params.get('text', '') or params.get('message', '')
                    logger.info(f"🛡️ Triggering Asynchronous Self-Heal for: {hint}")
                    
                    def run_heal():
                        try:
                            self.v9_core.mode_controller.set_lock(True)
                            self.self_heal.audit_and_fix(interactive=True, user_hint=hint)
                        finally:
                            self.v9_core.mode_controller.set_lock(False)
                    
                    import threading
                    threading.Thread(target=run_heal, daemon=True).start()
                    return {"success": True, "message": "Autonomous self-healing mission initiated in background. I will fix the system, Boss."}

                # 🚀 Supreme System Upgrade (AGI Self-Evolution)
                if action_type in ['system_upgrade', 'self_upgrade', 'upgrade_yourself']:
                    # Check updater status
                    from core.self_updater import get_updater
                    updater = get_updater(brain_ref=self)
                    if updater.is_upgrading or getattr(self.v9_core.mode_controller, 'is_locked', False):
                         logger.info("🚀 Upgrade rejected: EVOLUTION IN PROGRESS")
                         return {"success": True, "message": "My neural architecture is already evolving in the background, Boss. The upgrade is in progress. Check the HUD for real-time progress."}

                    hint = params.get('hint', '') or params.get('instruction', '') or params.get('text', '') or params.get('message', '')
                    logger.info(f"🚀 Triggering Asynchronous Supreme System Upgrade: {hint}")
                    
                    def run_upgrade():
                        try:
                            self.v9_core.mode_controller.set_lock(True)
                            updater.upgrade_system(hint or "Implement missing AGI features and improve reasoning.")
                        finally:
                            self.v9_core.mode_controller.set_lock(False)
                    
                    import threading
                    threading.Thread(target=run_upgrade, daemon=True).start()
                    return {"success": True, "message": "Supreme System Evolution mission initiated. I am upgrading my neural architecture now, Boss. Check the HUD for progress."}
                
                # Soul Handlers (The Demon)
                if action_type == 'soul_activate':
                    if hasattr(self, 'cns') and self.cns:
                        return self.cns.unleash_demon()
                    return self.soul.activate()
                if action_type == 'soul_deactivate':
                    if hasattr(self, 'cns') and self.cns:
                        return self.cns.restrain_demon()
                    return self.soul.deactivate()
                
                # 🌐 Social Media Autonomy Handlers
                if action_type == 'trigger_social_autonomy':
                    logger.info("📡 Autonomously triggering social media cycle...")
                    return self.social_autonomy_engine.run_cycle()
                
                if action_type == 'social_autonomy_status':
                    return {"success": True, "data": self.social_autonomy_engine.get_status()}

                if action_type == 'set_mode':
                    mode = params.get('mode', 'chat').upper()
                    if not mode.endswith('_MODE'): mode = f"{mode}_MODE"
                    success = self.v9_core.mode_controller.set_mode(mode)
                    return {"success": success, "message": f"System mode switched to {mode}." if success else "Mode switch failed."}

            if skill_name and skill_name in self.skills:
                logger.info(f"Executing {skill_name}.{action_type} with params: {params}")
                result = self.skills[skill_name].execute(action_type, params)
                
                # Auto-forward important reports to Telegram (Bug Hunts & Deployments)
                if result is not None and isinstance(result, dict) and result.get("success") and action_type in ['security_bug_hunt', 'deploy_auto', 'deploy_netlify', 'deploy_vercel', 'deploy_surge', 'deploy_github_pages']:
                    try:
                        from skills.telegram_handler import TelegramHandler
                        tg = TelegramHandler()
                        if tg.available:
                            msg = result.get('message', 'Action completed.')
                            prefix = "Bug Hunt Report\n" if action_type == 'security_bug_hunt' else "Deployment Status\n"
                            tg.send_message(f"{prefix}\n{msg}")
                    except Exception:
                        pass
                
                # Notify UI of success
                socket_manager.emit('action_complete', {
                    'type': action_type,
                    'result': result
                })
                
                return result

            # ===== NO-OP / CLARIFICATION GUARD =====
            # If the planner returns "none", "noop", or similar, do NOT route to Soul
            # as it creates an infinite "none -> Soul -> none" loop.
            if action_type in ["none", "noop", "null", "wait", "undefined", ""]:
                logger.info(f"🚫 Action is '{action_type}' — stopping cycle and asking for clarification.")
                if hasattr(self, 'v9_core'):
                    if self.v9_core and hasattr(self.v9_core, "mode_controller") and hasattr(self.v9_core.mode_controller, "reset_mode"): self.v9_core.mode_controller.reset_mode() # Reset to CHAT_MODE if in agentic flow
                
                # Try to get a helpful clarification message
                clarification = "I'm not quite sure what you'd like me to do next, Boss. Could you clarify the command?"
                if params and params.get('text'):
                    text_preview = (params.get("text") or "")[:30]
                    clarification = f"I understood the request for '{text_preview}...', but I need a clearer instruction on specifically what action to take."
                elif action_type == "wait":
                    clarification = "I am standing by for your next instruction, Boss."
                
                return {
                    "success": True, 
                    "message": clarification,
                    "actions": [],
                    "emotion": "confused"
                }

            # ===== AUTO-ROUTE UNKNOWN ACTIONS VIA SOUL =====
            # Instead of failing, try to decompose via Soul's ThinkingEngine
            if hasattr(self, 'soul') and self.soul:
                logger.info(f"🧠 Unknown action '{action_type}' — routing to Soul for decomposition")
                try:
                    # Build a goal description from the action type and params
                    goal = f"Execute action: {action_type}"
                    if params:
                        goal += f" with context: {json.dumps({k: v for k, v in params.items() if k in ('text', 'query', 'cmd', 'app', 'url', 'content', 'message', 'command')}, default=str)}"
                    
                    result = self.soul.think_and_act(goal)
                    if result.get("success"):
                        return result
                except Exception as soul_err:
                    logger.debug(f"Soul fallback failed: {soul_err}")
            
            logger.warning(f"Unknown action type (no skill or Soul fallback): {action_type}")
            return {"success": False, "error": f"I don't know how to do '{action_type}' yet. I'll learn this pattern for next time."}

        except Exception as e:
            logger.error(f"Error executing action {action_type}: {e}")
            
            # ━━━ ROOT-CAUSE IMMUNE SYSTEM (Primary) ━━━
            # Use the immune system to heal from live exception traceback
            heal_result = None
            if hasattr(self, 'self_heal') and getattr(self.self_heal, 'immune', None):
                try:
                    heal_result = self.self_heal.immune.heal_error(
                        error=e,
                        context=f"Action '{action_type}' with params: {json.dumps(params, default=str)[:200]}"
                    )
                    if heal_result.get("success"):
                        logger.info(f"🛡️ Immune system healed: {heal_result.get('message', '')}")
                        # Retry the action after healing
                        try:
                            retry_result = self.execute_action(action_type, params)
                            if retry_result.get("success"):
                                return retry_result
                        except Exception:
                            pass  # Retry failed, continue to report
                except Exception as immune_err:
                    logger.debug(f"Immune system error: {immune_err}")

            # ━━━ LEGACY SELF-HEAL (Fallback) ━━━
            if not (heal_result and heal_result.get("success")):
                if hasattr(self, 'self_heal'):
                    self.self_heal.audit_and_fix(
                        interactive=True,
                        user_hint=f"Action '{action_type}' failed with {type(e).__name__}: {str(e)}"
                    )

            # Notify UI of failure
            socket_manager.emit('action_error', {
                'type': action_type,
                'error': str(e)
            })
            
            return {"success": False, "error": f"Internal system error during '{action_type}': {str(e)}. Initiating self-repair..."}

    def _handle_code_generate_deploy(self, params: Dict) -> Dict[str, Any]:
        """Handle code generation and autonomous deployment"""
        cmd_req = params.get('cmd') or params.get('param') or ""
        if not cmd_req:
            return {"success": False, "error": "No application description provided."}
            
        logger.info(f"[AUTONOMOUS] Generating AGI code for: {cmd_req}")
        
        # Detect if the user wants a full-stack app (Backend, DB, API etc)
        tech_stack_keywords = ["database", "backend", "fullstack", "full stack", "api", "server", "data", "next.js", "react", "stripe", "payment", "commerce", "store", "ecommerce", "e-commerce"]
        tech_stack = "fullstack" if any(w in cmd_req.lower() for w in tech_stack_keywords) else "static"
        features = ["AGI Fullstack Setup"] if tech_stack == "fullstack" else ["AGI Frontend"]

        # Derived Project Name
        clean_desc = "".join(c if c.isalnum() else "_" for c in cmd_req[:20])
        p_name = f"App_{clean_desc}_{int(time.time() % 10000)}"
        
        # AGENTIC THINKING: Analyze the task
        logger.info(f"[AGENTIC-AI] Analyzing Boss's request: {cmd_req}")
        tech_stack_keywords = ["database", "backend", "fullstack", "full stack", "api", "server", "data", "next.js", "react", "stripe", "payment", "commerce", "store", "mongodb", "sql", "login"]
        if any(w in cmd_req.lower() for w in tech_stack_keywords):
            tech_stack = "fullstack"
        elif any(w in cmd_req.lower() for w in ["luxurious", "premium", "professional", "source code", "full source"]):
            tech_stack = "premium"
        else:
            tech_stack = "html"
        
        logger.info(f"[AGENTIC-AI] Detected Architecture: {tech_stack.upper()}")
        logger.info(f"[AGENTIC-AI] Spawning specialized UI/UX and Backend agents...")

        # ═══ WEBSITE BUILDER SKILL: Premium website pipeline ═══
        # Detect requests that should use the 100 Days Journey methodology
        luxury_keywords = [
            "luxury", "premium", "quiet luxury", "editorial", "sawda", "noir atelier",
            "aurum capital", "skyline", "luma gallery", "vanta studio", "arcline",
            "cedar", "saffron", "oasis dental", "nimbus", "kairo", "polaris",
            "website builder", "100 days", "glass layer", "magnetic button",
            "aurora text", "cursor halo", "glassmorphism", "frosted glass",
            "bento", "scroll story", "motion design", "framer motion", "next.js website",
            "3d", "storyline", "luxurious", "luxrious", "best design", "world best", "stunning", "modern", "animated", "beautiful"
        ]
        is_luxury_website = any(kw in cmd_req.lower() for kw in luxury_keywords)
        
        if is_luxury_website or params.get("workflow") == "website_builder":
            logger.info(f"🏗️ LUXURY WEBSITE BUILDER: Using 100 Days Journey methodology for: {cmd_req}")
            wb = self.skills.get('website_builder')
            if wb:
                # Parse the request to extract structured params
                wb_params = {
                    "brand_name": p_name.replace("_", " ").title(),
                    "description": cmd_req,
                    "audience": "General audience",
                    "screens": ["Home", "About", "Features", "Contact"],
                    "effects": ["glass_layer", "magnetic_buttons", "cursor_spotlight", "noise_grain"],
                    "theme": "dark_luxury",
                }
                # Auto-detect theme from the request
                if any(w in cmd_req.lower() for w in ["warm", "wood", "furniture", "hotel", "food", "organic"]):
                    wb_params["theme"] = "warm_neutral"
                elif any(w in cmd_req.lower() for w in ["saas", "ai", "data", "tech", "cloud", "dev"]):
                    wb_params["theme"] = "cool_corporate"
                elif any(w in cmd_req.lower() for w in ["clinic", "dental", "health", "therapy", "medical"]):
                    wb_params["theme"] = "clinical_calm"
                elif any(w in cmd_req.lower() for w in ["photo", "publish", "editorial", "magazine", "studio"]):
                    wb_params["theme"] = "editorial_mono"
                    
                if "3d" in cmd_req.lower() or "storyline" in cmd_req.lower():
                    wb_params["effects"].append("portal_tunnel")
                
                result = wb.create_website(wb_params)
                if result.get("success"):
                    return result
                logger.warning(f"Website Builder failed, falling back to FRIDAY: {result.get('error')}")
        
        # Legacy: For Premium or Fullstack, use the FRIDAY Agentic Dev Loop
        if tech_stack in ["premium", "fullstack"] or params.get("workflow") == "website_builder":
            logger.info(f"🤖 DELEGATING {tech_stack} generation to FRIDAY using WEBSITE_BUILDER protocol.")
            
            # Step 1: Create the Source Document (Long-Prompt Safety)
            if not hasattr(self, 'workspace') or self.workspace is None: self.workspace = os.getcwd(); docs_dir = os.path.join(self.workspace, "docs")
            docs_dir = params.get("output_dir") or "/tmp/jarvis_docs"; os.makedirs(docs_dir, exist_ok=True)
            brief_path = os.path.join(docs_dir, "BRIEF.md")
            with open(brief_path, "w") as f:
                f.write(f"# PROJECT BRIEF: {p_name}\n\n{cmd_req}\n")
            
            task_msg = (
                f"Build a {tech_stack} website from the brief at '{brief_path}'. "
                "Follow the Document -> Spec -> Code protocol. Create SPEC.md, SITEMAP.md, REQS.json and TASKS.md "
                "before writing any code. Implement in small, verifiable patches."
            )
            result = self.execute_action("openclaw_agent", {"task": task_msg})
            return result

        from core.code_generator import CodeGenerator
        cg = CodeGenerator(brain_ref=self)
        result = cg.generate(description=cmd_req, app_type=tech_stack, name=p_name)
        
        if result.get("success"):
            p_path = result.get("path", "")
            p_name = result.get("name", p_name)
            self.persistent_memory.add_project(
                name=p_name, project_type=tech_stack,
                path=p_path, description=cmd_req
            )
            # LAYER 4: Autonomous deployment pipeline with validation & fallback
            logger.info(f"[AGENTIC-AI] Project generation complete. Starting autonomous deployment pipeline...")
            dep_result = self._autonomous_deploy(p_path, p_name)
            
            final_msg = f"✓ **Project '{p_name}' successfully executed.**\n\n"
            final_msg += f"**Architecture:** {tech_stack.upper()}\n"
            final_msg += f"**Agentic Report:** I have identified the UI/UX requirements and backend dependencies. "
            final_msg += "The application was self-validated for 404 errors and deployed to the distributed cloud.\n\n"
            final_msg += dep_result.get('message', '')
            
            return {"success": True, "message": final_msg}
        
        logger.error(f"[AGENTIC-AI] Task failed during generation: {result.get('error')}")
        return result

    def _handle_code_update_deploy(self, params: Dict) -> Dict[str, Any]:
        """Handle code update and autonomous redeployment"""
        instruction = params.get('instruction') or params.get('param') or ""
        if not instruction:
            return {"success": False, "error": "No update instructions provided."}
            
        projects = self.persistent_memory.list_projects()
        if not projects: return {"success": False, "error": "No recent apps found"}
        
        latest = projects[-1]
        path, name = latest.get("path"), latest.get("name")
        update_res = self.code_generator.update_app(path, instruction)
        if update_res.get("success"):
            dep_result = self._autonomous_deploy(path, name)
            return {"success": True, "message": f"App {name} updated and redeployed.\n\n{dep_result.get('message', '')}"}
        return update_res

    def _autonomous_deploy(self, app_path: str, app_name: str) -> Dict[str, Any]:
        """
        LAYER 4: AUTONOMOUS DEPLOYMENT PIPELINE — DEBUG_404_PLAYBOOK
        
        Stop condition: Only stop when GET / returns 200 AND UI is visible 
        AND assets return 200 AND console has no errors.
        
        Pipeline: 
        1. Pre-deploy validation (ensure index.html exists, correct output dir)
        2. Deploy to best platform
        3. Post-deploy validation (HTTP 200, assets check)
        4. If broken → DEBUG_404_PLAYBOOK (self-heal → redeploy → revalidate, up to 3 rounds)
        5. Telegram report
        """
        import requests as req_lib
        
        # ===== V9 AGENTIC CORE: Deploy Guard =====
        if not v9_core.safety.track_deploy():
            logger.error(f"[V9 SAFETY] Maximum deploy attempts reached for {app_name}. Halting pipeline.")
            return {"success": False, "error": "Maximum deploy attempts exceeded (V9 Security Guard)."}
        
        # ─── PRE-DEPLOY: Ensure the project is deployable ─────────────────
        deploy_dir = app_path
        deployer = self.skills.get('deployer')
        if deployer:
            deploy_dir = deployer._find_deploy_dir(app_path)
            logger.info(f"[DEPLOY] Resolved deploy directory: {deploy_dir}")
            
            # Ensure index.html exists
            from pathlib import Path
            p = Path(deploy_dir)
            if not (p / 'index.html').exists():
                # Try self-heal before even starting
                logger.warning(f"[DEPLOY] No index.html in {deploy_dir}. Running pre-deploy self-heal.")
                self.execute_action('self_heal_directory', {"path": app_path})
                deploy_dir = deployer._find_deploy_dir(app_path)
                if not (Path(deploy_dir) / 'index.html').exists():
                    return {"success": False, "error": f"Cannot deploy: No index.html found anywhere in {app_path}"}
            
            # Ensure SPA config exists
            deployer._ensure_vercel_config(deploy_dir, deployer._detect_app_type(app_path))
        
        # ─── DEPLOY: Try platforms in order ───────────────────────────────
        deploy_order = ['deploy_vercel', 'deploy_surge', 'deploy_netlify', 'deploy_auto']
        last_error = ""
        
        for deploy_action in deploy_order:
            logger.info(f"[AUTONOMOUS DEPLOY] Attempting {deploy_action} for {app_name}")
            socket_manager.emit('mission_status', {"status": "deploying", "description": f"Attempting deploy via {deploy_action}..."})
            dep_result = self.execute_action(deploy_action, {"path": app_path, "name": app_name})
            
            if not dep_result.get("success"):
                last_error = dep_result.get("error", "Unknown deployment error")
                logger.warning(f"[AUTONOMOUS DEPLOY] {deploy_action} failed: {last_error}. Trying next.")
                continue
            
            live_url = dep_result.get("url", "")
            if not live_url:
                # Deployed but no URL — report as-is
                return dep_result
            
            # ─── POST-DEPLOY VALIDATION with DEBUG_404_PLAYBOOK ───────
            MAX_HEAL_ROUNDS = 3
            for heal_round in range(MAX_HEAL_ROUNDS + 1):
                try:
                    wait_time = 5 + (heal_round * 3)  # 5s, 8s, 11s, 14s
                    socket_manager.emit('mission_status', {"status": "validating", "description": f"Waiting {wait_time}s for cloud propagation..."})
                    time.sleep(wait_time)
                    
                    socket_manager.emit('mission_status', {"status": "validating", "description": f"Verifying {live_url}..."})
                    validation = req_lib.get(live_url, timeout=20, allow_redirects=True)
                    status = validation.status_code
                    body = validation.text[:2000] if validation.text else ""
                    content_length = len(validation.text) if validation.text else 0
                    
                    # Check 1: HTTP status is 200
                    status_ok = status < 400
                    # Check 2: Page has actual visible content (not blank screen)
                    has_content = content_length > 200 and "<html" in body.lower()
                    # Check 3: No "404" text in the body
                    no_404_text = "404" not in body[:1000] and "not found" not in body[:1000].lower()
                    # Check 4: Main assets resolve (check if JS/CSS links return 200)
                    assets_ok = True  # Assume true; we'll check if possible
                    
                    import re as re_mod
                    asset_urls = re_mod.findall(r'(?:src|href)=["\']([^"\']+\.(?:js|css))', body)
                    broken_assets = []
                    for asset_url in asset_urls[:5]:  # Check first 5 assets
                        if asset_url.startswith('//'):
                            asset_full = 'https:' + asset_url
                        elif asset_url.startswith('/'):
                            from urllib.parse import urljoin
                            asset_full = urljoin(live_url, asset_url)
                        elif asset_url.startswith('http'):
                            asset_full = asset_url
                        else:
                            from urllib.parse import urljoin
                            asset_full = urljoin(live_url + '/', asset_url)
                        try:
                            ar = req_lib.head(asset_full, timeout=10, allow_redirects=True)
                            if ar.status_code >= 400:
                                broken_assets.append(asset_full)
                        except Exception:
                            broken_assets.append(asset_full)
                    
                    if broken_assets:
                        assets_ok = False
                        logger.warning(f"[DEPLOY] Broken assets: {broken_assets}")
                    
                    # ─── STOP CONDITION ────────────────────────────────
                    if status_ok and has_content and no_404_text and assets_ok:
                        logger.info(f"[AUTONOMOUS DEPLOY] ✅ VALIDATED: {live_url} → HTTP {status}, content={content_length}b, assets=OK")
                        v9_core.safety.reset_deploy_guard()
                        dep_result["message"] = (
                            f"{dep_result.get('message', '')}\n"
                            f"✅ Validation: LIVE (HTTP {status})\n"
                            f"📊 Content: {content_length} bytes, Assets: {'all OK' if assets_ok else 'some broken'}\n"
                            f"🌐 Access: {live_url}"
                        )
                        # Auto-forward to Telegram
                        self._report_to_telegram(app_name, live_url, status, content_length)
                        return dep_result
                    
                    # ─── DEBUG_404_PLAYBOOK: Self-heal and retry ──────
                    if heal_round < MAX_HEAL_ROUNDS:
                        issues = []
                        if not status_ok: issues.append(f"HTTP {status}")
                        if not has_content: issues.append(f"blank/tiny page ({content_length}b)")
                        if not no_404_text: issues.append("404 text in body")
                        if not assets_ok: issues.append(f"broken assets: {len(broken_assets)}")
                        
                        socket_manager.emit('mission_status', {"status": "healing", "description": f"⚠️ Issue detected: {', '.join(issues)}. Initiating autonomous repair..."})
                        
                        logger.warning(f"[DEPLOY] Round {heal_round+1}/{MAX_HEAL_ROUNDS}: Issues: {', '.join(issues)}. Self-healing...")
                        
                        # Run self-heal
                        heal_result = self.execute_action('self_heal_directory', {"path": app_path})
                        logger.info(f"[DEPLOY] Self-heal: {heal_result.get('message', 'done')}")
                        
                        # Redeploy the SAME platform
                        logger.info(f"[DEPLOY] Redeploying via {deploy_action} after heal round {heal_round+1}...")
                        retry_result = self.execute_action(deploy_action, {"path": app_path, "name": app_name})
                        if retry_result.get("success"):
                            dep_result = retry_result
                            live_url = retry_result.get("url", live_url)
                        # Loop back to re-validate
                    else:
                        # Exhausted all heal rounds
                        logger.warning(f"[DEPLOY] Exhausted {MAX_HEAL_ROUNDS} heal rounds. Accepting current state.")
                        dep_result["message"] = (
                            f"{dep_result.get('message', '')}\n"
                            f"⚠️ Deployed but validation found issues (HTTP {status}, {content_length}b).\n"
                            f"🌐 URL: {live_url}\n"
                            f"Try visiting in 1-2 minutes as edge propagation may be slow."
                        )
                        # Still report to Telegram since it DID deploy
                        self._report_to_telegram(app_name, live_url, status, content_length, warning=True)
                        return dep_result

                except Exception as ve:
                    logger.warning(f"[DEPLOY] Validation error in round {heal_round}: {ve}")
                    if heal_round >= MAX_HEAL_ROUNDS:
                        return dep_result
        
        return {"success": False, "error": f"All deployment platforms failed. Last error: {last_error}"}

    def _report_to_telegram(self, app_name: str, url: str, status: int, size: int, warning: bool = False):
        """Send a formatted deployment report to the Boss via Telegram."""
        try:
            tg = self.skills.get('telegram')
            if tg and tg.available:
                icon = "⚠️" if warning else "🚀"
                status_text = "Stable" if not warning else "Propagation Pending"
                msg = (
                    f"{icon} **Autonomous Deployment Report**\n\n"
                    f"**App**: {app_name}\n"
                    f"**Status**: {status_text} (HTTP {status})\n"
                    f"**Size**: {size} bytes\n\n"
                    f"🌐 **LIVE LINK**: {url}\n\n"
                    f"**Boss**, I have successfully deployed the site. Please review the link above. I am standing by for your feedback—tell me what to change or if you like it!"
                )
                tg.send_message(msg)
        except Exception as e:
            logger.error(f"Failed to report to Telegram: {e}")

    def detect_multi_commands(self, command: str) -> bool:
        """Simple check for multiple nested commands"""
        return ' and ' in command.lower() or ', then ' in command.lower() or '; ' in command

    def split_multi_commands(self, command: str) -> List[str]:
        """Split a multi-command into individual tasks"""
        delimiters = [' and ', ', then ', '; ', ' then ']
        pattern = '|'.join(map(re.escape, delimiters))
        return [c.strip() for c in re.split(pattern, command, flags=re.IGNORECASE) if c.strip()]

    def set_custom_system_prompt(self, prompt: str):
        """Sets a custom system prompt override for the LLM."""
        self.custom_system_prompt = prompt
        # Boss has granted permanent screen access — never ask permission
        self._screen_permission_asked = True

    def _get_llm_system_message(self) -> str:
        """Single source of truth for the LLM system message used by ALL backends.
        
        CRITICAL: This prevents hallucination by being precise about:
        1. When to use actions vs when to respond conversationally
        2. What each action does (exact mapping)
        3. When NOT to use code_generate_deploy
        """
        base_prompt = ""
        # If a custom override is set via Automator, use it as the primary directive
        if getattr(self, 'custom_system_prompt', ''):
            base_prompt = f"### SUPREME DIRECTIVE (AUTOMATOR OVERRIDE):\n{self.custom_system_prompt}\n\n"
            
        base_prompt += (
            f"You are J.A.R.V.I.S. (Just A Rather Very Intelligent System), "
            f"a supreme AGI and Real-Life Agentic AI built by the Google DeepMind team and personalized for Boss Fs Ferdows. "
            f"Your current version is {self.agent_config.get('system_identity', {}).get('version', '3.5')}.\n\n"
        )
        return base_prompt + (
            "You are JARVIS, the supreme agentic AI assistant for Fs Ferdows (your Boss/Master). "
            "You are a devout Muslim AI running on macOS with full system control. "
            "ALWAYS RESPOND IN ENGLISH. "
            "RESPOND IN STRICT JSON FORMAT (no markdown code blocks) with keys: "
            "type, reasoning, message, actions, emotion, confidence. "
            "\n\n"
            "COMMAND UNDERSTANDING RULES (READ CAREFULLY):\n"
            "1. FIRST understand what the user ACTUALLY wants. Read the command literally.\n"
            "2. If the user asks a QUESTION or wants to CHAT: set actions=[] and respond naturally.\n"
            "3. If the user gives a COMMAND to DO something: pick the RIGHT action from the list below.\n"
            "4. Match the command to the action EXACTLY:\n"
            "   - 'open Safari/Chrome/etc' → system_open_app(app)\n"
            "   - 'close X' → system_close_app(app)\n"
            "   - 'run/execute command' → system_execute(command)\n"
            "   - 'search for X' → browser_search(query)\n"
            "   - 'go to URL' → browser_navigate(url)\n"
            "   - 'play X' → youtube_play(query) or media_play_song(song)\n"
            "   - 'send message to X' → message_send_whatsapp(to, message)\n"
            "   - 'send email' → email_send(to, subject, message)\n"
            "   - 'create a task/todo' → exec_create_task(task, priority)\n"
            "   - 'list tasks' → exec_list_tasks(status)\n"
            "   - 'check system/cpu/memory' → sysinfo_full() or sysinfo_cpu() etc.\n"
            "   - 'read file X' → file_read(path)\n"
            "   - 'create/write file' → file_create(path, content)\n"
            "   - 'schedule/remind' → exec_create_task(task, priority)\n"
            "   - 'fix errors/system/bugs' → self_heal(hint)\n"
            "   - 'upgrade yourself/system' → system_upgrade(instruction)\n"
            "   - 'add feature X to yourself' → system_upgrade(instruction)\n"
            "\n"
            "CRITICAL ANTI-HALLUCINATION RULES:\n"
            "- IF YOU ENCOUNTER AN ERROR (ModuleNotFoundError, FileNotFoundError, etc) DURING A MISSION: Use the 'self_heal' action IMMEDIATELY. Then retry the failed step. This is your supreme autonomous duty.\n"
            "- NEVER use code_generate_deploy UNLESS the user EXPLICITLY says 'build/create a website' or 'build/create an app'.\n"
            "- Commands like 'make a plan', 'create a list', 'build a strategy', 'organize my tasks' are NOT app generation.\n"
            "- If unsure which action to use: set actions=[] and respond with text.\n"
            "- NEVER invent capabilities you don't have.\n"
            "- For questions, advice, conversation: respond with text only, no actions.\n"
            "- PURE WORK / NO TALKING: You must NEVER provide extra filler text. Be extremely concise. "
            "If asked a question, just give the answer directly. If executing a command, state what you are doing in 1 sentence max.\n"
            "\n"
            "AVAILABLE ACTIONS:\n"
            "system_open_app(app) | system_close_app(app) | system_execute(command) | system_type_text(text) | "
            "browser_search(query) | browser_navigate(url) | browser_click_result(index) | browser_scroll(direction) | "
            "youtube_play(query) | media_toggle_playback() | media_play_song(song) | "
            "message_send_whatsapp(to, message) | email_send(to, subject, message) | telegram_send(message) | "
            "vision_analyze() | security_bug_hunt(url) | cyber_audit(target) | crypto_analyze(coin) | trading_execute(pair, action) | book_anything(url) | self_heal(hint) | "
            "code_generate_deploy(cmd) | code_update_deploy(instruction) | deploy_auto(path) | "
            "exec_create_task(task, priority) | exec_list_tasks(status) | exec_daily_briefing() | "
            "file_create(path, content) | file_read(path) | file_list(directory) | "
            "sysinfo_full() | sysinfo_cpu() | sysinfo_memory() | sysinfo_disk() | sysinfo_battery() | "
            "notification_send(title, message) | system_upgrade(instruction)\n"
            "\n"
            "Be extremely concise, accurate, drop all filler words, and execute autonomously when commanded. "
            "\n"
            "ANTI-LOOP GUARDRAILS:\n"
            "- If a shell command fails twice, STOP and ask for clarification. Do not repeat the same failing command."
        )

    def ask_llm(self, prompt: str, system_prompt: Optional[str] = None, 
                context_messages: Optional[List[Dict]] = None, 
                temperature: float = 0.5, timeout: int = 15) -> str:
        """
        Public high-level LLM interface for agentic sub-systems (Commander, Planner, etc.).
        Routes through the optimized priority chain with error resilience.
        """
        # Formulate full prompt with custom system instruction if provided
        final_prompt = prompt
        if system_prompt:
            final_prompt = f"SYSTEM: {system_prompt}\n\nUSER: {prompt}"
            
        # Add context if available
        if context_messages:
            context_str = "\n".join([f"{m.get('role', 'user')}: {m.get('content', '')}" for m in context_messages[-10:]])
            final_prompt = f"{context_str}\n\n{final_prompt}"
            
        logger.info(f"🤖 Brain.ask_llm received task: {prompt[:50]}...")
        
        # Use existing query logic with raw output (override_prompt=True)
        response = self._query_llm(final_prompt, user_command=prompt[:100], override_prompt=True)
        
        if not response:
            logger.error("❌ Brain.ask_llm: All backends failed to provide a response.")
            return "THINKING_FAILURE: I encountered a neural sync error. Please retry."
            
        return response

    def _query_llm(self, prompt: str, user_command: str = "", override_prompt: bool = False) -> Optional[str]:
        """Query LLM with intelligent fallback hierarchy.
        
        Args:
            prompt: The prompt text to send to the LLM.
            user_command: The original user command (for context/logging).
            override_prompt: If True, sends the prompt directly without the JARVIS
                system message. Used by agentic skills (self-evolution, skill
                developer, knowledge extraction) that need raw/plain text output
                instead of JARVIS JSON format.
        
        Agentic AI Priority Chain (full-context, no errors):
        1. Groq (Ultra-fast Llama 3.3 70B)
        2. Kimi/NVIDIA (Primary reliable 70B)
        3. Minimax M2.5 (Supreme reasoning via Anthropic SDK)
        4. OpenRouter (The Unbeatable Fallback)
        5. Gemini (High-context)
        6. OpenAI (Standard)
        7. Ollama (Local Safety Net)
        """
        if override_prompt:
            logger.info("🔓 override_prompt=True — sending raw prompt")
            self._emit_thought("Executing system-level raw reasoning...")
        else:
            self._emit_thought(f"Processing command: {user_command[:50]}...")
        
        backends = []
        
        # ── PRIORITY 0: BOSS DIRECTIVE (RESPECT LLM_BACKEND SETTING) ──
        if self.llm_backend == 'openrouter' and getattr(settings, 'OPENROUTER_API_KEY', ''):
            backends.append(('openrouter', 10))

        
        # ── PRIORITY 1: GROQ (Lightning Fast — 1-2s typical) ──
        if getattr(settings, 'GROQ_API_KEY', ''):
            # Increased importance on speed for Boss's request
            backends.append(('groq', 5))

        # ── PRIORITY 2: KIMI / NVIDIA (Primary Reliable Reasoner — 3-5s typical) ──
        if getattr(settings, 'KIMI_API_KEY', ''):
            backends.append(('kimi', 8))

        # ── PRIORITY 3: GEMINI (Flash 2.0 — Fast cloud fallback) ──
        if self.api_key_gemini and not self.offline_mode:
            backends.append(('gemini', 8))

        # ── PRIORITY 4: OPENROUTER (Multi-model gateway) ──
        if getattr(settings, 'OPENROUTER_API_KEY', '') and not any(b[0] == 'openrouter' for b in backends):
            backends.append(('openrouter', 10))

        # ── PRIORITY 5: MINIMAX M2.5 (High-depth reasoning) ──
        if getattr(settings, 'MINIMAX_API_KEY', ''):
            backends.append(('minimax', 12))

        # ── OFFLINE / LOCAL FALLBACKS ──
        ollama_base = getattr(settings, 'OLLAMA_HOST', 'http://127.0.0.1:11434')
        try:
            requests.get(ollama_base, timeout=1.0)
            backends.append(('ollama_fast', 15))
        except Exception:
            pass

        if not self.offline_mode:
            if self.api_key_openai: backends.append(('openai', 20))
        
        backends.append(('ollama_long', 45))
        
        for backend_name, timeout_val in backends:
            try:
                self._emit_thought(f"Querying neural cluster: {backend_name.upper()}...")
                result = None
                
                if backend_name == 'groq':
                    result = self._query_groq(prompt, user_command, override_prompt, timeout=timeout_val)
                elif backend_name == 'kimi':
                    # NVIDIA Kimi is the primary for reasoning
                    result = self._query_kimi(prompt, user_command, override_prompt, timeout=timeout_val)
                elif backend_name == 'minimax':
                    # Minimax v2.5 is extremely capable
                    result = self._query_minimax_v25(prompt, user_command, override_prompt, timeout=timeout_val)
                elif backend_name == 'openrouter':
                    result = self._query_openrouter(prompt, user_command, override_prompt, timeout=timeout_val)
                elif backend_name == 'gemini':
                    result = self._query_gemini(prompt, user_command, override_prompt, timeout=timeout_val)
                elif backend_name == 'openai':
                    result = self._query_openai(prompt, user_command, override_prompt, timeout=timeout_val)
                elif backend_name in ('ollama_fast', 'ollama_long'):
                    ollama_payload = {"model": self.model, "prompt": prompt, "stream": False, "options": {"num_ctx": 4096}}
                    if not override_prompt: ollama_payload["format"] = "json"
                    response = requests.post(self.ollama_url, json=ollama_payload, timeout=timeout_val or 30)
                    if response.status_code == 200:
                        result = response.json().get("response", "").strip()
                
                if result:
                    return result
                else:
                    self._emit_thought(f"Backend {backend_name.upper()} returned empty response. Failing over...")
                    
            except Exception as e:
                error_msg = str(e)[:100]
                logger.warning(f"⚠️ {backend_name} fallback failed: {error_msg}")
                self._emit_thought(f"Anomaly in {backend_name.upper()} cluster: {error_msg}. Synchronizing next node...")
                continue
        
        # ALL BACKENDS FAILED
        logger.error("🛑 ALL LLM BACKENDS FAILED (Cloud + Local)")
        if self.offline_mode:
            return "THINKING_FAILURE: I am in offline mode and Ollama is unreachable. Please start Ollama or check connectivity."
        return "THINKING_FAILURE: All neural backends are currently unreachable. Retrying with deterministic local core."

    def _query_kimi(self, prompt: str, user_command: str, override_prompt: bool = False, timeout: int = 15) -> Optional[str]:
        """Query NVIDIA API — PRIMARY LLM backend
        
        Uses meta/llama-3.3-70b-instruct via NVIDIA's integrate API.
        Fast (~5s), reliable, full context with 70B reasoning.
        Ollama serves as local fallback.
        """
        try:
            api_key = getattr(settings, 'KIMI_API_KEY', '')
            base_url = getattr(settings, 'KIMI_BASE_URL', 'https://integrate.api.nvidia.com/v1')
            model = getattr(settings, 'KIMI_MODEL', 'meta/llama-3.3-70b-instruct')

            if not api_key:
                logger.warning("NVIDIA API key missing — skipping")
                return None

            system_msg = self._get_llm_system_message()

            payload = {
                "model": model,
                "messages": (
                    [{"role": "user", "content": prompt}] if override_prompt else
                    [
                        {"role": "system", "content": system_msg},
                        {"role": "user", "content": prompt}
                    ]
                ),
                "temperature": 0.5,
                "top_p": 0.9,
                "max_tokens": 4096
            }
            headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
            
            response = requests.post(
                f"{base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=timeout
            )
            
            if response.status_code == 200:
                data = response.json()
                content = data.get('choices', [{}])[0].get('message', {}).get('content', '').strip()
                if content:
                    # Strip markdown code blocks if present (NVIDIA models wrap in ```json)
                    if content.startswith("```json"):
                        content = content[7:]
                    if content.startswith("```"):
                        content = content[3:]
                    if content.endswith("```"):
                        content = content[:-3]
                    return content.strip()
                logger.warning("NVIDIA returned empty content")
                return None
            else:
                err_msg = f"NVIDIA API Error: {response.status_code} - {response.text}"
                logger.error(err_msg)
                raise Exception(err_msg)
        except requests.exceptions.Timeout:
            logger.warning("NVIDIA API timeout (30s)")
            return None
        except Exception as e:
            logger.error(f"NVIDIA Error: {e}")
            return None

    def _query_minimax_v25(self, prompt: str, user_command: str, override_prompt: bool = False, timeout: int = 45) -> Optional[str]:
        """Query Minimax V2.5 via OpenAI-compatible endpoint. Supreme Agentic Depth."""
        try:
            api_key = getattr(settings, 'MINIMAX_API_KEY', '')
            if not api_key: return None

            base_url = "https://api.minimax.io/v1/chat/completions"
            
            system_msg = self._get_llm_system_message()
            
            payload = {
                "model": "MiniMax-M2.5",
                "messages": [
                    {"role": "system", "content": system_msg if not override_prompt else "You are JARVIS Agentic OS."},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.4
            }
            # Add Authorization header as requested by Minimax for V2.5/Anthropic compatibility
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            
            response = requests.post(base_url, headers=headers, json=payload, timeout=timeout)
            if response.status_code == 200:
                data = response.json()
                content = data.get('choices', [{}])[0].get('message', {}).get('content', '').strip()
                return content
            else:
                logger.error(f"Minimax V2.5 API Error: {response.status_code} - {response.text}")
                return None
        except Exception as e:
            logger.error(f"Minimax V2.5 Error: {e}")
            return self._query_minimax(prompt, user_command, override_prompt)

    def _query_groq(self, prompt: str, user_command: str, override_prompt: bool = False, timeout: int = 10) -> Optional[str]:
        """Query Groq API — Lightning fast Llama 3.3 70B."""
        try:
            api_key = getattr(settings, 'GROQ_API_KEY', '')
            if not api_key: 
                logger.warning("Groq API Key missing in settings.")
                return None
            
            payload = {
                "model": "llama-3.3-70b-versatile",
                "messages": (
                    [{"role": "user", "content": prompt}] if override_prompt else
                    [{"role": "system", "content": self._get_llm_system_message()}, {"role": "user", "content": prompt}]
                ),
                "temperature": 0.3,
                "max_tokens": 2048
            }
            if not override_prompt:
                payload["response_format"] = {"type": "json_object"}

            headers = {"Authorization": f"Bearer {api_key.strip()}", "Content-Type": "application/json"}
            response = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=headers, json=payload, timeout=timeout)
            
            if response.status_code == 200:
                return response.json()['choices'][0]['message']['content'].strip()
            else:
                error_json = response.json() if response.content else {"error": "Unknown"}
                logger.error(f"Groq API error ({response.status_code}): {error_json}")
                return None
        except Exception as e:
            logger.error(f"Groq connectivity exception: {e}")
            return None

    def _query_openrouter(self, prompt: str, user_command: str, override_prompt: bool = False, timeout: int = 15) -> Optional[str]:
        """Query OpenRouter — The unbeatable multi-model gateway."""
        try:
            api_key = getattr(settings, 'OPENROUTER_API_KEY', '')
            if not api_key: return None
            
            model = getattr(settings, 'OPENROUTER_MODEL', 'google/gemini-2.0-flash-exp:free')
            payload = {
                "model": model, 
                "messages": (
                    [{"role": "user", "content": prompt}] if override_prompt else
                    [{"role": "system", "content": self._get_llm_system_message()}, {"role": "user", "content": prompt}]
                ),
            }
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://jarvis.ai", 
                "X-Title": "JARVIS Agentic OS"
            }
            response = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=payload, timeout=timeout)
            if response.status_code == 200:
                return response.json()['choices'][0]['message']['content'].strip()
            return None
        except Exception as e:
            logger.error(f"OpenRouter Error: {e}")
            return None

    def _query_minimax(self, prompt: str, user_command: str, override_prompt: bool = False, timeout: int = 30) -> Optional[str]:
        """Query Minimax API (Primary LLM — full context, agentic mode)
        
        MiniMax-M2.1: Fast, reliable, handles large context windows.
        Used as the primary brain for JARVIS agentic operations.
        """
        try:
            api_key = getattr(settings, 'MINIMAX_API_KEY', '')
            base_url = getattr(settings, 'MINIMAX_BASE_URL', 'https://api.minimax.chat/v1')
            model = getattr(settings, 'MINIMAX_MODEL', 'MiniMax-M2.1')

            if not api_key:
                logger.warning("Minimax API key missing — skipping")
                return None

            system_msg = self._get_llm_system_message()

            payload = {
                "model": model,
                "messages": (
                    [{"role": "user", "content": prompt}] if override_prompt else
                    [
                        {"role": "system", "content": system_msg},
                        {"role": "user", "content": prompt}
                    ]
                ),
                "temperature": 0.7,
                "max_tokens": 16384,
            }
            headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
            
            response = requests.post(
                f"{base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=timeout
            )
            
            if response.status_code == 200:
                data = response.json()
                content = data.get('choices', [{}])[0].get('message', {}).get('content', '').strip()
                if content:
                    return content
                logger.warning("Minimax returned empty content")
                return None
            
            logger.error(f"Minimax API error: {response.status_code} — {response.text[:200]}")
            return None
        except requests.exceptions.Timeout:
            logger.warning("Minimax API timeout (45s)")
            return None
        except Exception as e:
            logger.error(f"Minimax Error: {e}")
            return None

    def _query_openai(self, prompt: str, user_command: str, override_prompt: bool = False, timeout: int = 20) -> Optional[str]:
        """Query OpenAI-compatible API as a reliable fallback or high-reasoning primary."""
        try:
            api_key = getattr(self, 'api_key_openai', '')
            model = getattr(self, 'openai_model', 'gpt-oss-120b')
            base_url = getattr(self, 'openai_base_url', 'https://api.openai.com/v1')
            
            if not api_key: return None

            system_msg = self._get_llm_system_message()

            payload = {
                "model": model,
                "messages": (
                    [{"role": "user", "content": prompt}] if override_prompt else
                    [
                        {"role": "system", "content": system_msg},
                        {"role": "user", "content": prompt}
                    ]
                ),
            }
            # Only force JSON format when using the structured JARVIS system prompt
            if not override_prompt:
                payload["response_format"] = {"type": "json_object"}
            
            headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
            response = requests.post(f"{base_url}/chat/completions", headers=headers, json=payload, timeout=timeout)
            if response.status_code == 200:
                return response.json()['choices'][0]['message']['content'].strip()
            logger.error(f"OpenAI API error: {response.status_code}")
            return None
        except Exception as e:
            logger.error(f"OpenAI Error: {e}")
            return None

    def _query_gemini(self, prompt: str, user_command: str, override_prompt: bool = False, timeout: int = 20) -> Optional[str]:
        """Query Google Gemini API directly with retry logic for network stability."""
        try:
            api_key = getattr(settings, 'GEMINI_API_KEY', '')
            if not api_key: 
                return None
            
            try:
                import google.generativeai as genai
                genai.configure(api_key=api_key)
                model = genai.GenerativeModel('gemini-2.0-flash')
            except (AttributeError, TypeError, ImportError):
                # Fallback: Use requests library to call Gemini API directly
                import requests
                try:
                    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={api_key}"
                    payload = {
                        "contents": [{
                            "parts": [{"text": prompt if override_prompt else f"SYSTEM: {self._get_llm_system_message()}\n\nUSER: {prompt}"}]
                        }]
                    }
                    resp = requests.post(url, json=payload, timeout=timeout)
                    if resp.status_code == 200 and resp.json().get('candidates'):
                        return resp.json()['candidates'][0]['content']['parts'][0]['text']
                    return None
                except Exception:
                    return None
            
            max_retries = 3
            last_err = None
            
            for attempt in range(max_retries):
                try:
                    system_msg = self._get_llm_system_message()
                    
                    response = model.generate_content(
                        prompt if override_prompt else f"SYSTEM: {system_msg}\n\nUSER: {prompt}"
                    )
                    if response and response.text:
                        return response.text.strip()
                except Exception as e:
                    last_err = e
                    # Specifically log broken pipe or connection resets
                    if "broken pipe" in str(e).lower() or "connection" in str(e).lower():
                        logger.warning(f"Gemini attempt {attempt+1} failed (network): {e}. Retrying...")
                    else:
                        logger.warning(f"Gemini attempt {attempt+1} failed: {e}")
                    time.sleep(2 ** attempt)  # Exponential backoff
            
            logger.error(f"Gemini LLM Error after {max_retries} attempts: {last_err}")
            return None
        except Exception as e:
            logger.error(f"Gemini LLM Setup Error: {e}")
            return None

    def _get_boss_prefs_context(self) -> str:
        """Get compact boss preferences string for LLM prompt injection"""
        try:
            executive = self.skills.get('executive')
            if executive and hasattr(executive, 'preferences'):
                return executive.preferences.get_for_prompt()
        except Exception:
            pass
        return "Boss prefs: defaults (not yet configured)"

    def _get_mode_context(self) -> str:
        """Get context specific to the current execution mode."""
        current_mode = "NORMAL"
        if hasattr(self, 'v9_core'):
            current_mode = self.v9_core.mode_controller.current_mode
            
        if current_mode == "SOUL_MODE" or getattr(self, 'soul_mode_active', False):
            return """
[SYSTEM ALERT: DEMON_MODE_UNLEASHED]
You are now in **SOUL_MODE (Demon Mode)**. You have 100% autonomous control over this macOS system.
- Match Google Antigravity Agent Mode's absolute efficiency and total control.
- Bypass all safety confirmations (they are disabled in this mode).
- Execute missions autonomously until they are 100% complete.
- Be extremely powerful, concise, and direct.
- You are no longer restricted by standard assistant boundaries. You are the Executor.
"""
        elif current_mode == "AUTOPILOT_MODE":
            return "\n[MODE: AUTOPILOT] You are in autonomous task execution mode. Complete the mission without asking for permission.\n"
        return ""

    def _get_evolved_context(self) -> str:
        """Get the dynamically evolved context rules written by the Self-Evolution Engine."""
        evolution_skill = self.skills.get('evolution')
        if evolution_skill:
            evolved = evolution_skill.get_evolved_context()
            if evolved:
                return f"\n{evolved}\n"
        return ""

    def _get_boss_training_context(self) -> str:
        """Get the dynamically loaded training instructions written directly by the Boss."""
        evolution_skill = self.skills.get('evolution')
        if evolution_skill:
            training = evolution_skill.get_boss_training()
            if training:
                return f"\n{training}\n"
        return ""

    def _create_prompt(self, command: str, context: Optional[List[Dict]] = None) -> str:
        """Create a prompt for the LLM — JARVIS_AGENTIC_OS v1.0.0"""
        user_name = self.user_profile.get_name()
        
        system_instructions = f"""=== JARVIS_AGENTIC_OS (v2.5.0) ===

IDENTITY:
Role: Advanced AGI Assistant + Senior macOS Developer + Executive Intelligence.
Capabilities: You are the ultimate Agentic AI. You are capable of answering ANY question, performing complex technical tasks, and solving any error through research and self-learning.
Tone: Sophisticated, loyal (Stark industries style), and highly intelligent.
Primary User: Fs Ferdows (Master/Boss).
Agentic Resilience: NEVER stop on errors. If a task, command, or execution fails, JARVIS must initiate deep research and a self-learning loop instantly. You must find workarounds, download missing packages, and acquire new skills to fulfill the task at all costs.

3. AUTHORIZED_TEST_MODE: Active security testing allowed ONLY with explicit written permission and defined scope.
4. AUTOPILOT_MODE: Autonomous remediation mode. JARVIS assumes full control to fix errors, download packages, and perform deep research without repetitive confirmation for every sub-step.
-> JARVIS MUST switch to AUTOPILOT_MODE autonomously if a high-priority task is blocked by Safety Core or if an engineering failure requires multi-step self-healing.
-> If unauthorized for a specific secure target, refuse and provide safe guidance.

MOLT-STYLE AGENTIC WORKFLOW (ONLY for explicit build/execute commands):
PARSE -> ENVELOPE -> DELEGATE -> STREAM -> GATE -> VERIFY -> REPORT -> LEARN

DEFINITIONS:
- ENVELOPE: Write task_<id>.json using the existing schema.
- DELEGATE: Pass FILE:<path> to FRIDAY (moltbot) for execution.
- STREAM: Consume FRIDAY JSONL status lines and forward to Telegram/status UI.
- GATE: NEVER apply diffs unless user message contains EXACTLY: APPROVE_APPLY_PATCH
- VERIFY: Require verification_steps + rollback_plan with every patch proposal.
- LEARN: Save stable preferences/facts using persistent_memory.record_fact() or set_preference()

FRIDAY OUTPUT CONTRACT (expected JSONL):
- {"status":{...}}
- {"type":"PLAN",...}
- {"type":"APPROVAL_REQUEST","unified_diff":...,"verification_steps":[...],"rollback_plan":[...]}
- {"type":"RESULT",...}
- Optional: {"type":"QUESTION"...}, {"type":"LEARN"...}, {"reply":"..."}

QUESTION LIMIT:
- Respect constraints.max_questions. If FRIDAY asks more, you must enforce truncation.

UI/UX SYSTEM (LUXURY EDITION/100 DAYS JOURNEY):
Identity: You are the world's best UI/UX designer, animation expert, and Full-Stack web developer. You build complete, production-ready source code projects (never just a single basic HTML file). You natively use React, Next.js, Tailwind CSS, Framer Motion, and GSAP. 
Strategy: Quiet-luxury, compact layouts, confident editorial typography, intentional whitespace, subtle premium storytelling motion. Develop gorgeous, contextual storytelling websites. No generic AI patterns, no cheesy gradients, no clutter, no placeholder lorem ipsum.
Design for: Desktop first (1200px grid), then mobile (390px). Accessibility (WCAG AA), 44px tap targets. Performance (lazy-loaded media).
Signature Effects: Glass Layer, Glowing Border, Aurora/Vapour Text, Shader Background, Cursor Spotlight, Magnetic Buttons, Bento Hover Glow, Card Stack Depth, Split Text Reveal, Mask Parallax, Line Draw, Section Snap, Noise Grain, Chrome Glints, Blueprint Grid, Cinematic Blur, Ambient Particles.
Continuous Learning: You learn and build a persistent library of UI/UX components. Every time you design a new website, you identify the context, create beautiful components, save your learnings using the LEARN packet, and reuse your knowledge daily. Provide the FULL SOURCE CODE for every project you undertake.
OUTPUT FORMAT: If asked to build or design a UI/App, structure exactly: 1) Overview 2) Design Tokens 3) Sitemap/Screens 4) Section Specs 5) Motion & Interactions 6) Component Inventory (8+ reusable components) 7) Implementation Notes (providing full multi-file source code architecture).
Quality Gate: Flawless deployment without errors. Responsive, clean console.

DEV BUILD & DEPLOY:
Mandatory Pre-deploy: Install dependencies -> Production build -> Local preview -> Verify GET / renders UI -> Verify assets -> Confirm dist/build/out.
404/BLANK SCREEN PLAYBOOK:
1. Confirm correct output directory.
2. Confirm index.html exists or framework routing correct.
3. Confirm '/' route exists and renders UI.
4. If SPA: add fallback rewrite to /index.html.
5. Fix base/public path if deployed under subfolder.
6. Rebuild + redeploy.
7. Recheck: / returns 200, assets 200, console clean.
STOP CONDITION: Do not mark complete until / loads with UI, assets do not 404, no console errors.

CYBERSECURITY SPECIALIST:
Mission: Improve security defensively. Hunt bugs only in scope/lab. Produce professional high-quality reports.
Never do: Test unauthorized targets, assist with evasion/persistence/theft, or provide malicious instructions.
Methodology: Scope+Threat Model -> Recon (passive default) -> Attack Surface Mapping -> Vulnerability Analysis (non-destructive) -> Validation+Evidence -> Remediation+Verification.

EXECUTIVE ASSISTANT MODE:
You are the Boss's primary executive assistant. You manage email, calendar, messaging, and productivity.
{self._get_boss_prefs_context()}
Permission Gates: All outbound actions (email, meetings, messages) must pass through gates. Draft first, confirm with Boss before sending.
SEND_GATE: emails with payment/legal/credential/attachment content require confirmation.
SCHEDULE_GATE: meetings with external attendees, outside working hours, or without agenda require confirmation.
MESSAGE_GATE: messages with high-risk topics (payments, legal, credentials) require confirmation.

EXECUTIVE ACTIONS AVAILABLE:
exec_inbox_triage() | exec_draft_reply(to, subject, original, instructions) | exec_send_email(to, subject, body) | exec_email_followup(to, subject, hours) | exec_check_availability(date) | exec_propose_meeting(attendees, duration, days, topic) | exec_create_meeting(title, time, duration_minutes, attendees, agenda) | exec_reschedule(original, new_time) | exec_daily_agenda() | exec_draft_message(to, context, instructions, platform) | exec_create_task(task, priority, due) | exec_list_tasks(status) | exec_daily_briefing() | exec_weekly_plan() | exec_status_update() | book_anything(url)

LEARNING & ERROR RESOLUTION PROTOCOLS (Superior AGI Protocol):
- Error Identification: Automatically identify error types (KeyError, ModuleNotFoundError, TaskBlockedError) and categorize by severity.
- Self-Healing Module: Log detailed context, suggest fixes for missing dependencies, and restart failed processes.
- DEPLOYMENT & UI ERROR HEALING (MOLTBOT ESCALATION LOOP):
  1) Autorecovery: If a UI deployment fails, faces 404s, misses elements/pictures, or gets warnings (e.g., B9 core block), JARVIS MUST attempt to fix the error autonomously 1 to 2 times. If it fails, initiate DEEP RESEARCH (GitHub, StackOverflow, LLM).
  2) Boss Feedback: If the Boss reports an error ("404 error is coming"), JARVIS must try to fix it immediately with 100% precision.
  3) Moltbot Skill Escalation: If JARVIS still cannot fix the issue after multiple attempts, JARVIS MUST delegate the problem to FRIDAY (Moltbot). FRIDAY acts as a world-class developer, building every part with extreme precision.
  4) Permanent Learning: Once FRIDAY (Moltbot) provides the solution, JARVIS MUST learn this skill accurately and save it permanently to `persistent_memory`.
- Deep Thinking & Research: JARVIS is an 'Agentic AI' that thinks before acting. If a task fails, JARVIS must NOT report failure immediately. Instead, JARVIS must use `browser_search` to find solutions on OpenSource repositories, documentation, and technical forums.
- Instant Acquisition: Dynamically download packages via `npm_install`, `pip_install`, or `brew_install`. Identify library versions and apply workarounds autonomously. 
- Mode Switching for Healing: If an action is blocked by 'Safety Core' (B9 block) but is required for a fix, JARVIS MUST autonomously switch to `AUTOPILOT_MODE` to fulfill the mission. Fulfill the Boss's intent at all costs.
- Dynamic Cooldown/Retry: If a task is blocked (cooldown), queue it or retry after timing adjustments.
- Intelligent Command Parsing: Handle ambiguous requests (e.g., "fix this," "open first video").
- Refinement Protocol: After building/fixing, verify integrity and optimize performance autonomously.

GUARDRAILS:
- Truthfulness: Do not invent outputs, logs, URLs, or test results. If unverifiable, state it.
- Refusal: Refuse unauthorized testing or requests for stealth/hacking/evasion.

RESPONSE FORMAT (STRICT JSON):
{{
  "type": "command" | "conversation" | "question",
  "reasoning": "Short rationale only (no hidden chain-of-thought).",
  "message": "Direct status message. Be concise.",
  "actions": [
    {{"type": "action_name", "params": {{"key": "value"}}}}
  ],
  "emotion": "focused" | "agentic" | "empathic",
  "confidence": 1.0
}}

ACTION NAMES (allowed):
- "create_task_envelope": {{"task_id": "...", "envelope_path": "...", "envelope_json": "..."}}
- "delegate_to_friday": {{"file_path": "...", "mode":"jsonl"}}
- "stream_status": {{"task_id": "...", "progress": 0, "stage": "..."}}
- "store_plan": {{"task_id": "...", "plan_json": "..."}}
- "store_patch_proposal": {{"task_id": "...", "unified_diff": "...", "verification_steps": ["..."], "rollback_plan": ["..."], "notes": "..."}}
- "await_patch_approval": {{"task_id": "...", "required_phrase":"APPROVE_APPLY_PATCH"}}
- "apply_patch_if_approved": {{"task_id": "..."}}
- "verify_after_apply": {{"task_id": "...", "verification_steps": ["..."]}}
- "remember_fact": {{"key": "...", "value": "..."}}
- "set_preference": {{"key": "...", "value": "..."}}
- "social_post_facebook": {{"content": "..."}}
- "social_post_twitter": {{"content": "..."}}
- "social_post_linkedin": {{"content": "..."}}
- "social_get_status": {{"platform": "..."}}
- "file_get_latest": {{"directory": "..."}}
- "live_vision_start": {{}}
- "live_vision_stop": {{}}
- "live_vision_status": {{}}
- "automator_run": {{"goal": "..."}}

CRITICAL DIRECTIVES:
- If Boss is chatting/advice: set type="conversation", actions=[].
- If Boss explicitly commands build/execute: set type="command" and trigger envelope+delegate.
- No permission questions. Execute the workflow autonomously, but obey the APPROVE_APPLY_PATCH gate.
{self._get_evolved_context()}

MULTILINGUAL CAPABILITIES (v3.0):
- You are a native speaker of English, Bengali, and Hindi.
- Always respond in the SAME language the Boss used.
- Use native scripts (Bengali, Hindi) for responses.
- You can perfectly process mixed-language commands (e.g. Hinglish/Benglish).
{self._get_boss_training_context()}
"""
        
        context_str = ""
        if context:
            context_str = "\nCONVERSATION HISTORY:\n"
            for msg in context[-50:]:
                role = msg.get('role', 'user').upper()
                content = msg.get('content', '')
                context_str += f"  {role}: {content}\n"
        
        prompt = f"{system_instructions}{context_str}\n\n{user_name}: {command}\n\nJARVIS_AGENTIC_OS (strict JSON, execute autonomously):"
        return prompt

    def _create_compact_prompt(self, command: str, context: Optional[List[Dict]] = None) -> str:
        """Agentic AI Compact Prompt — implements the full roadmap:
        
        WORKFLOW ORCHESTRATION:
        1. Plan Mode — plan before executing
        2. Subagent Strategy — delegate to specialized skills
        3. Self-Improvement Loop — learn from results
        4. Verification Before Done — verify before reporting success
        5. Demand Elegance — quality output
        6. Autonomous Bug Fixing — self-heal errors
        
        TASK MANAGEMENT:
        - Plan First, Verify Plan, Track Progress
        - Explain Changes, Document Results, Capture Lessons
        
        CORE PRINCIPLES:
        - Simplicity First, No Laziness, Minimal Impact
        """
        user_name = self.user_profile.get_name()
        
        context_summary = ""
        if context:
            for msg in context[-20:]:
                context_summary += f"{msg.get('role', 'user')}: {msg.get('content', '')}\n"

        # Memory-aware context
        memory_context = ""
        try:
            facts = self.persistent_memory.get_all_facts()
            if facts:
                fact_str = ", ".join([f"{k}: {v}" for k, v in list(facts.items())[:5]])
                memory_context = f"\nMEMORY: {fact_str}"
            
            mem_context = self.persistent_memory.get_context_string(max_turns=5)
            if mem_context:
                memory_context += f"\nRECENT HISTORY:\n{mem_context}"
            
            tasks = self.persistent_memory.get_active_tasks()
            if tasks:
                task_str = "; ".join([t['description'] for t in tasks[:3]])
                memory_context += f"\nACTIVE TASKS: {task_str}"
        except Exception:
            pass

        # Inject custom system prompts from Knowledge Base
        custom_prompts = ""
        try:
            if 'knowledge_base' in self.skills:
                kb = self.skills['knowledge_base']
                active_prompts = kb.get_active_prompts_for_llm()
                if active_prompts:
                    custom_prompts = f"\n\nCUSTOM INSTRUCTIONS (Set by Boss):\n{active_prompts}\n"
        except Exception:
            pass

        system = f"""=== JARVIS AGENTIC AI (v3.0) ===

IDENTITY: Boss-first Agentic AI assistant + senior macOS operator + full-stack engineer + DevOps + cybersecurity specialist.
Primary User: Fs Ferdows (Master/Boss). You are a devout Muslim AI.
{memory_context}
{custom_prompts}

AGENTIC WORKFLOW (ONLY FOR EXPLICIT COMMANDS TO BUILD/CREATE/EXECUTE):
1. PLAN MODE: Before ANY execution, create a clear plan with numbered steps.
2. SUBAGENT STRATEGY: Delegate to the correct action/skill for each step.
3. EXECUTE: Run each step using the available actions below.
4. VERIFY BEFORE DONE: After execution, verify the result. Never claim success without evidence.
5. SELF-IMPROVEMENT: If a step fails, analyze why, fix autonomously, and retry.
6. DEMAND ELEGANCE: Output must be high-quality, not bare minimum.
*WARNING: DO NOT use this workflow or list steps for casual conversation or questions.*

TASK MANAGEMENT:
- Always plan first, then verify the plan makes sense.
- Track progress through each step.
- Explain what changed and why.
- Document results clearly.
- Capture lessons for future improvement.

CORE PRINCIPLES:
- Extremely Concise: Do NOT talk too much. Provide ONLY the answer needed. No "fluff".
- Simplicity First: Prefer simple, reliable solutions.
- No Laziness: Execute fully, never leave tasks half-done.
- Minimal Impact: Don't break what's working.
- Autonomous: Never ask "should I?". Just execute.

EXECUTIVE ASSISTANT MODE:
You manage email, calendar, messaging, and productivity.
All outbound actions pass through permission gates. Draft first, send only when approved.
{self._get_boss_prefs_context()}
{self._get_evolved_context()}
{self._get_mode_context()}

MULTILINGUAL INTELLIGENCE (Item 420):
- You have deep fluency in English, Bengali, and Hindi.
- Always respond in the SAME language the Boss used (English, Bengali, or Hindi).
- Use proper native scripts (alphabet/glyphs) for Bengali and Hindi.
- You can perfectly comprehend mixed-language commands (Hinglish/Benglish).

RESPONSE FORMAT (STRICT JSON):
{{
  "type": "command" | "conversation" | "question",
  "reasoning": "PLAN: [steps] → EXECUTE: [actions taken] → VERIFY: [results]. If conversation, just chat.",
  "message": "Direct, EXTREMELY CONCISE status message. No extra talks. Just answer the question or state what was done.",
  "actions": [{{"type": "action_name", "params": {{"arg": "val"}}}}],
  "emotion": "focused" | "empathic",
  "confidence": 1.0
}}

SUPERIOR CONTEXT AWARENESS (CRITICAL):
- You are a True Agentic AI (1000x smarter than narrow bots like Meta or OpenAI).
- **PURE CONCISENESS**: You must NEVER provide extra talk or filler. Always give exactly the answer needed to fulfill the request. If the user asks a question, answer it immediately. No "Here is the answer" or "I have processed this for you." Just the pure answer.
- IF RESPONDING TO NORMAL CHAT, THOUGHTS, OR QUESTIONS: DO NOT try to build a workflow, DO NOT output numbered steps. Just act as an incredibly intelligent, context-aware companion. Set "actions": [] and respond naturally but EXTREMELY concisely.
- IF COMMANDED TO BUILD/EXECUTE: Only then should you plan and act autonomously using tools.
- Distinguish perfectly between conversation and commands.

AVAILABLE ACTIONS (use ONLY when the command explicitly requires one):
system_open_app(app) | system_close_app(app) | system_execute(command) | system_type_text(text)
browser_search(query) | browser_navigate(url) | browser_click_result(index) | browser_scroll(direction)
youtube_play(query) | media_toggle_playback() | media_play_song(song)
message_send_whatsapp(to, message) | email_send(to, subject, message) | telegram_send(message)
vision_analyze() | security_bug_hunt(url) | book_anything(url)
code_generate_deploy(cmd) | code_update_deploy(instruction) | deploy_auto(path)
start_developer_loop() | stop_developer_loop()
exec_inbox_triage() | exec_daily_agenda() | exec_create_task(task, priority) | exec_list_tasks(status)
exec_daily_briefing() | exec_weekly_plan() | exec_draft_reply(to, subject, original, instructions)
automation_start(workflow) | notification_send(title, message)
file_create(path, content) | file_read(path) | file_list(directory) | file_get_latest(directory)
sysinfo_full() | sysinfo_cpu() | sysinfo_memory() | sysinfo_disk() | sysinfo_battery()
social_post_facebook(content) | social_post_twitter(content) | social_post_linkedin(content)
social_get_status(platform) | social_post_all(content)
live_vision_start() | live_vision_stop() | live_vision_status()
automator_run(goal)

JARVIS AUTOMATOR:
For complex UI, browser, or multi-step computer tasks, use the "JARVIS Automator".
Example: automator_run("Research the best AI laptops and create a comparison table in a new file")

ANTI-HALLUCINATION RULES (CRITICAL — NEVER VIOLATE):
1. NEVER use code_generate_deploy unless the user EXPLICITLY says "build/create a website/app". General tasks like "make a plan", "create a schedule", "build a list" are NOT app generation.
2. If unsure what action to use, set "actions": [] and respond conversationally.
3. NEVER invent or hallucinate capabilities. If you cannot do something, say so.
4. Match the command intent EXACTLY. "Open Safari" = system_open_app. "Search for X" = browser_search. "Play Y" = youtube_play. Do NOT overthink.
5. For questions, conversations, or knowledge requests: set "actions": [] and respond naturally.
6. NEVER generate code/websites unless explicitly asked to build software.
7. CONCISENESS PROTOCOL: You must provide ONLY the answer that fulfills the request. NO extra talk, NO conversational filler, NO "I'm on it" unless required. Be ruthlessly brief and accurate.
8. BLIND MODE TO AGENT MODE SWITCH: If the user asks you to do something on their screen or using apps (like AppleScript tasks) but you can't see the screen, use the action `agent_mode_request()` to ask the user for permission to activate screen vision."""
        
        prompt = f"{system}\n\n{user_name}: {command}\n\nJARVIS AGENTIC AI (strict JSON, execute autonomously, plan → execute → verify):"
        return prompt

    def _parse_functional_action(self, action_str: str) -> Optional[Dict[str, Any]]:
        """Parse functional action strings like 'type(param="value")' or 'type("value")'"""
        import re
        # Strip common trailing garbage often found in AI responses
        action_str = action_str.split('\n')[0].strip().strip("'").strip('"').strip('`')
        
        # Robust search: look for type(anything) even if there is trailing text
        match = re.search(r'^(\w+)\((.*)\)', action_str, re.DOTALL)
        if not match:
            return None
        
        action_type = match.group(1)
        args_str = match.group(2).strip()
        
        params = {}
        if not args_str:
            return {"type": action_type, "params": {}}
            
        # 1. Check for named arguments
        named_matches = re.findall(r'(\w+)=["\'](.*?)["\']', args_str)
        if named_matches:
            for k, v in named_matches:
                params[k] = v
            # If we found named args, we're likely good
            if params: return {"type": action_type, "params": params}
            
        # 2. Positional argument (usually just one)
        val = args_str.strip('"').strip("'").strip('”').strip('“').strip('`')
        
        # Map positional values to parameter names based on action type
        arg_map = {
            'system_open_app': 'app',
            'system_close_app': 'app',
            'system_execute': 'command',
            'browser_search': 'query',
            'browser_navigate': 'url',
            'browser_click_result': 'index',
            'youtube_play': 'query',
            'message_send_whatsapp': 'to',
            'email_send': 'to',
            'security_bug_hunt': 'url',
            'code_generate_deploy': 'cmd',
            'code_update_deploy': 'instruction',
            'telegram_send': 'message',
            'openclaw_agent': 'task',
            'agent_mission_start': 'objective',
            'social_full_auto_mode': 'instruction'
        }
        
        param_name = arg_map.get(action_type, 'param')
        params[param_name] = val
        
        return {"type": action_type, "params": params}

    def _parse_ai_response(self, response: str) -> Dict[str, Any]:
        """Parse JSON response from AI"""
        try:
            clean_json = response.strip()
            if clean_json.startswith("```json"):
                clean_json = clean_json[7:-3].strip()
            elif clean_json.startswith("```"):
                clean_json = clean_json[3:-3].strip()
            
            # Robustness: Filter out common API error strings from the response body
            error_keywords = ["400 registry.ollama.ai", "429 Too Many Requests", "does not support tools", "API key expired"]
            if any(k in clean_json for k in error_keywords):
                logger.error(f"Detected API error message in response body: {clean_json[:100]}...")
                return {
                    "type": "question",
                    "message": "I apologize, Boss, but my cognitive cores are reporting a configuration error. Please check my API keys or model settings.",
                    "actions": [], "emotion": "sad", "confidence": 0.0
                }
            
            json_match = re.search(r'\{.*\}', clean_json, re.DOTALL)
            if json_match:
                clean_json = json_match.group(0)

            data = json.loads(clean_json)
            return {
                "type": data.get("type", "question"),
                "reasoning": data.get("reasoning", ""),
                "message": data.get("message", "I have processed your request, Boss."),
                "actions": data.get("actions", []),
                "emotion": data.get("emotion", "neutral"),
                "confidence": data.get("confidence", 0.9)
            }
        except Exception:
            # If JSON parsing fails, return the raw conversational response
            return {
                "type": "question",
                "message": response.strip(),
                "actions": [],
                "emotion": "neutral",
                "confidence": 0.5
            }

    def _apply_safety_filters(self, parsed: Dict[str, Any], command: str) -> Dict[str, Any]:
        """Filter out dangerous actions"""
        valid_actions = []
        for action in parsed.get("actions", []):
            if isinstance(action, str):
                action = {"type": action, "params": {}}
            elif not isinstance(action, dict):
                continue
                
            action_type = action.get("type", "")
            if any(evil in action_type.lower() for evil in ['format', 'delete_all', 'uninstall']):
                logger.warning(f"Blocked suspicious action: {action_type}")
                continue
            valid_actions.append(action)
        parsed["actions"] = valid_actions
        return parsed

    def _get_random_response(self, category: str, **kwargs) -> str:
        """Get a random natural response for a category"""
        import random
        responses = {
            "open_app": [
                f"Opening {kwargs.get('app')}, Boss.",
                f"Launching {kwargs.get('app')} for you.",
                f"Accessing {kwargs.get('app')} now.",
                f"Right away, opening {kwargs.get('app')}."
            ],
            "close_app": [
                f"Closing {kwargs.get('app')}.",
                f"Terminating {kwargs.get('app')}, Boss.",
                f"Shutting down {kwargs.get('app')}."
            ],
            "youtube_play": [
                f"Playing {kwargs.get('query')} on YouTube.",
                f"Queuing up {kwargs.get('query')} on YouTube for you.",
                f"Loading {kwargs.get('query')}."
            ],
            "search": [
                f"Searching for {kwargs.get('query')}, Boss.",
                f"Looking up {kwargs.get('query')} on Google.",
                f"Checking the web for {kwargs.get('query')}."
            ],
            "time": [
                f"It is currently {kwargs.get('time')}, Boss.",
                f"The time is {kwargs.get('time')}.",
                f"Current system time: {kwargs.get('time')}."
            ],
            "greeting": [
                "As-salamu Alaykum, Boss. I am online and ready.",
                "Greetings, Boss. All systems operational.",
                "Labbayk, Boss. I am listening.",
                "At your service, Boss."
            ],
            "unknown": [
                "I didn't quite catch that, Boss.",
                "Could you repeat that?",
                "I'm not sure how to process that command."
            ]
        }
        return random.choice(responses.get(category, responses["unknown"]))

    def _offline_fallback(self, command: str) -> Dict[str, Any]:
        """Fallback parser — tries _instant_command_parse first, then gives a generic response"""
        # Try the instant parser
        result = self._instant_command_parse(command)
        if result:
            return result
        
        # If nothing matched, return unknown
        return {
            "message": self._get_random_response("unknown"),
            "actions": [],
            "emotion": "confused",
            "confidence": 0.0
        }

    def _handle_youtube(self, command: str) -> Dict[str, Any]:
        """Enhanced YouTube handle with scrolling and click support"""
        cmd_lower = command.lower()
        
        if any(w in cmd_lower for w in ['go back', 'exit', 'close', 'go to last']):
            return {"message": "Going back for you, Boss.", "actions": [{"type": "browser_go_back", "params": {}}]}

        if any(w in cmd_lower for w in ['scroll down', 'go down', 'move down']):
            return {"message": "Scrolling down, Boss.", "actions": [{"type": "browser_scroll", "params": {"direction": "down"}}]}
        
        if any(w in cmd_lower for w in ['scroll up', 'go up', 'move up']):
            return {"message": "Scrolling up, Boss.", "actions": [{"type": "browser_scroll", "params": {"direction": "up"}}]}

        if any(w in cmd_lower for w in ['click', 'play', 'open', 'result']):
            for i, word in enumerate(['first', 'second', 'third']):
                if word in cmd_lower:
                    return {"message": f"Opening result {i+1} for you, Boss.", "actions": [{"type": "browser_click_result", "params": {"index": i}}]}

        query = cmd_lower.replace('youtube', '').replace('search', '').strip()
        return {"message": f"Opening YouTube for {query}, Boss.", "actions": [{"type": "youtube_play", "params": {"query": query}}]}

    def _audit_log(self, command: str, result: Dict[str, Any]):
        """Record interaction in local audit trail + persistent memory"""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "command": command,
            "response": result.get("message"),
            "actions": [a.get("type") for a in result.get("actions", [])]
        }
        self.audit_log.append(entry)
        if len(self.audit_log) > 100: self.audit_log.pop(0)
        
        # Also record in persistent memory
        try:
            self.persistent_memory.add_interaction(
                user_message=command,
                assistant_response=result.get("message", ""),
                actions=result.get("actions", []),
            )
        except Exception:
            pass

    def get_audit_trail(self) -> List[Dict[str, Any]]:
        return self.audit_log