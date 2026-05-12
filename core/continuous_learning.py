"""
JARVIS Continuous Learning Engine v2 — Self-Improvement Through Experience
===========================================================================
Analyzes every interaction, extracts patterns, updates the knowledge graph,
optimizes prompts, and continuously improves JARVIS performance.

Capabilities:
  - Analyze conversations for patterns and insights
  - Extract knowledge and update the knowledge graph
  - Improve prompt templates based on feedback
  - Track skill effectiveness and suggest improvements
  - Reinforcement learning from success/failure signals
"""

import os
import json
import time
import re
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from collections import Counter, defaultdict
import logging

WORKSPACE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

logger = logging.getLogger("ContinuousLearning")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  INTERACTION RECORD
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class Interaction:
    """A single interaction recorded for learning."""
    def __init__(self, command: str, response: str, success: bool = True,
                 emotion: str = "neutral", duration_ms: float = 0,
                 domain: str = "general", feedback: str = ""):
        self.command = command
        self.response = response[:1000]
        self.success = success
        self.emotion = emotion
        self.duration_ms = duration_ms
        self.domain = domain
        self.feedback = feedback
        self.timestamp = datetime.now()

    def to_dict(self) -> Dict:
        return {
            "command": self.command[:200],
            "response_preview": self.response[:200],
            "success": self.success,
            "emotion": self.emotion,
            "duration_ms": self.duration_ms,
            "domain": self.domain,
            "feedback": self.feedback,
            "timestamp": self.timestamp.isoformat(),
        }


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  CONTINUOUS LEARNING ENGINE v2
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class ContinuousLearningEngine:
    """
    Advanced continuous learning engine.
    Learns from every interaction to make JARVIS smarter over time.
    """

    MAX_RECORDS = 3000
    ANALYSIS_INTERVAL = 25  # Analyze every N interactions

    def __init__(self, brain_ref=None, data_dir: str = None):
        self.brain = brain_ref
        self.data_dir = data_dir or os.path.join(WORKSPACE, "data", "learning")
        self.interactions: List[Interaction] = []
        self.patterns: Dict[str, Any] = {}
        self.prompt_optimizations: Dict[str, str] = {}
        self.skill_scores: Dict[str, float] = {}
        self.domain_insights: Dict[str, Dict] = {}
        self.interaction_count = 0

        os.makedirs(self.data_dir, exist_ok=True)
        self._load_state()

    # ── Core Functions ───────────────────────────────────────────────

    def learn_from_interaction(self, command: str, response: str,
                               success: bool = True, emotion: str = "neutral",
                               duration_ms: float = 0, domain: str = "general",
                               feedback: str = ""):
        """
        Record and learn from a single interaction.
        This is the main entry point — called after every command.
        """
        interaction = Interaction(command, response, success, emotion,
                                  duration_ms, domain, feedback)
        self.interactions.append(interaction)
        self.interaction_count += 1

        # Update domain insights
        self._update_domain_insights(interaction)

        # Update skill scores
        self._update_skill_scores(interaction)

        # Trim old interactions
        if len(self.interactions) > self.MAX_RECORDS:
            self.interactions = self.interactions[-self.MAX_RECORDS:]

        # Periodic deep analysis
        if self.interaction_count % self.ANALYSIS_INTERVAL == 0:
            self.periodic_analysis()

        # Save state periodically
        if self.interaction_count % 50 == 0:
            self._save_state()

    def learn_from_interactions(self) -> Dict[str, Any]:
        """Alias: analyze all interactions and extract patterns."""
        return self.analyze_and_improve()

    def update_memory_embeddings(self):
        """Update vector memory with learned patterns."""
        try:
            from core.vector_memory import get_vector_memory
            vm = get_vector_memory()

            # Store learned patterns as searchable memories
            for pattern_id, pattern in self.patterns.items():
                vm.store(
                    text=f"Learned pattern: {pattern.get('description', pattern_id)}",
                    metadata={
                        "type": "learned_pattern",
                        "pattern_id": pattern_id,
                        "confidence": pattern.get("confidence", 0.5),
                    },
                )
            logger.info(f"[Learning] Updated {len(self.patterns)} pattern embeddings")
        except ImportError:
            logger.debug("[Learning] Vector memory not available for embedding update")

    def optimize_prompt_templates(self) -> Dict[str, Any]:
        """
        Analyze interaction patterns and suggest prompt optimizations.
        Learns which prompt styles produce better results.
        """
        optimizations = {}

        # Analyze success rates by command type
        type_stats = defaultdict(lambda: {"success": 0, "fail": 0, "total": 0})
        for interaction in self.interactions[-500:]:
            cmd_type = self._classify_command(interaction.command)
            type_stats[cmd_type]["total"] += 1
            if interaction.success:
                type_stats[cmd_type]["success"] += 1
            else:
                type_stats[cmd_type]["fail"] += 1

        # Identify weak areas and generate optimization suggestions
        for cmd_type, stats in type_stats.items():
            if stats["total"] >= 5:
                rate = stats["success"] / stats["total"]
                if rate < 0.7:
                    optimizations[cmd_type] = {
                        "current_success_rate": f"{rate*100:.0f}%",
                        "suggestion": f"Improve prompt clarity for '{cmd_type}' commands — {stats['fail']} failures out of {stats['total']}",
                        "priority": "high" if rate < 0.5 else "medium",
                    }

        self.prompt_optimizations = optimizations
        return optimizations

    # ── Deep Analysis ────────────────────────────────────────────────

    def periodic_analysis(self):
        """Run periodic deep analysis of interaction patterns."""
        try:
            self._analyze_command_patterns()
            self._analyze_error_patterns()
            self._analyze_timing_patterns()
            self._analyze_conversation_flow()
            self._save_state()
        except Exception as e:
            logger.error(f"[Learning] Periodic analysis error: {e}")

    def analyze_and_improve(self) -> Dict[str, Any]:
        """Full analysis cycle: extract patterns, update KG, optimize prompts."""
        results = {
            "timestamp": datetime.now().isoformat(),
            "interactions_analyzed": len(self.interactions),
            "patterns_found": 0,
            "kg_updates": 0,
            "prompt_optimizations": 0,
        }

        # Pattern analysis
        self._analyze_command_patterns()
        self._analyze_error_patterns()
        results["patterns_found"] = len(self.patterns)

        # Knowledge graph updates
        kg_updates = self._update_knowledge_graph()
        results["kg_updates"] = kg_updates

        # Prompt optimization
        optimizations = self.optimize_prompt_templates()
        results["prompt_optimizations"] = len(optimizations)

        # Memory embedding updates
        self.update_memory_embeddings()

        self._save_state()
        return results

    # ── Pattern Analysis ─────────────────────────────────────────────

    def _analyze_command_patterns(self):
        """Identify frequently repeated commands → suggest shortcuts."""
        cmd_counter = Counter()
        for interaction in self.interactions[-500:]:
            # Normalize command
            normalized = self._normalize_command(interaction.command)
            cmd_counter[normalized] += 1

        # Find patterns (commands used > 3 times)
        for cmd, count in cmd_counter.most_common(20):
            if count >= 3:
                self.patterns[f"frequent_cmd_{hash(cmd) % 10000}"] = {
                    "type": "frequent_command",
                    "description": f"Frequently used: '{cmd}' ({count} times)",
                    "command": cmd,
                    "count": count,
                    "confidence": min(1.0, count / 10),
                    "suggestion": f"Consider creating a shortcut for: {cmd}",
                }

    def _analyze_error_patterns(self):
        """Identify recurring errors → suggest preventive measures."""
        error_commands = [i for i in self.interactions[-500:] if not i.success]

        if len(error_commands) < 3:
            return

        # Group errors by domain
        domain_errors = defaultdict(int)
        for interaction in error_commands:
            domain_errors[interaction.domain] += 1

        for domain, count in domain_errors.items():
            if count >= 3:
                self.patterns[f"error_domain_{domain}"] = {
                    "type": "error_pattern",
                    "description": f"Recurring failures in '{domain}' domain ({count} errors)",
                    "domain": domain,
                    "count": count,
                    "confidence": min(1.0, count / 10),
                    "suggestion": f"Investigate reliability issues in {domain} subsystem",
                }

    def _analyze_timing_patterns(self):
        """Identify when the user is most active and what they do at specific times."""
        if not self.interactions:
            return

        hour_cmds = defaultdict(list)
        for interaction in self.interactions[-200:]:
            hour = interaction.timestamp.hour
            hour_cmds[hour].append(interaction.command)

        peak_hours = sorted(hour_cmds.keys(), key=lambda h: len(hour_cmds[h]), reverse=True)[:3]
        if peak_hours:
            self.patterns["usage_timing"] = {
                "type": "timing_pattern",
                "description": f"Peak usage hours: {peak_hours}",
                "peak_hours": peak_hours,
                "confidence": 0.7,
            }

    def _analyze_conversation_flow(self):
        """Analyze how conversations flow — identify common sequences."""
        if len(self.interactions) < 10:
            return

        # Track command sequences (bigrams)
        sequences = []
        for i in range(len(self.interactions) - 1):
            cmd1 = self._classify_command(self.interactions[i].command)
            cmd2 = self._classify_command(self.interactions[i + 1].command)
            sequences.append(f"{cmd1}→{cmd2}")

        sequence_counts = Counter(sequences)
        for seq, count in sequence_counts.most_common(5):
            if count >= 3:
                self.patterns[f"flow_{hash(seq) % 10000}"] = {
                    "type": "conversation_flow",
                    "description": f"Common flow: {seq} ({count} times)",
                    "sequence": seq,
                    "count": count,
                    "confidence": min(1.0, count / 10),
                }

    # ── Knowledge Graph Integration ──────────────────────────────────

    def _update_knowledge_graph(self) -> int:
        """Extract facts from interactions and update the knowledge graph."""
        updates = 0
        try:
            from core.knowledge_graph import KnowledgeGraph
            kg = KnowledgeGraph()

            # Extract entities and relationships from recent interactions
            for interaction in self.interactions[-50:]:
                facts = self._extract_facts(interaction)
                for fact in facts:
                    kg.add_entity(
                        name=fact["entity"],
                        entity_type=fact.get("type", "concept"),
                        domain=interaction.domain,
                        properties={"source": "continuous_learning"},
                    )
                    updates += 1

            if updates > 0:
                logger.info(f"[Learning] Updated knowledge graph with {updates} entities")
        except ImportError:
            logger.debug("[Learning] Knowledge graph not available")
        except Exception as e:
            logger.error(f"[Learning] KG update error: {e}")

        return updates

    def _extract_facts(self, interaction: Interaction) -> List[Dict]:
        """Extract factual entities from an interaction."""
        facts = []
        text = f"{interaction.command} {interaction.response}"

        # Simple entity extraction patterns
        # Names (Boss's name, contacts)
        name_patterns = re.findall(r"(?:my name is|i am|call me)\s+(\w+)", text, re.IGNORECASE)
        for name in name_patterns:
            facts.append({"entity": name, "type": "person", "relation": "user_identity"})

        # Preferences
        pref_patterns = re.findall(r"(?:i (?:like|prefer|love|want|use))\s+(.+?)(?:\.|,|!|\?|$)", text, re.IGNORECASE)
        for pref in pref_patterns:
            facts.append({"entity": pref.strip()[:50], "type": "preference"})

        # Technologies
        tech_keywords = ["python", "javascript", "react", "flask", "django", "docker",
                        "kubernetes", "aws", "vercel", "netlify", "ollama", "telegram"]
        for tech in tech_keywords:
            if tech.lower() in text.lower():
                facts.append({"entity": tech, "type": "technology"})

        return facts

    # ── Utility ──────────────────────────────────────────────────────

    def _update_domain_insights(self, interaction: Interaction):
        """Update domain-specific insights."""
        domain = interaction.domain
        if domain not in self.domain_insights:
            self.domain_insights[domain] = {
                "total": 0, "success": 0, "avg_duration": 0,
                "first_seen": interaction.timestamp.isoformat(),
            }

        stats = self.domain_insights[domain]
        stats["total"] += 1
        if interaction.success:
            stats["success"] += 1
        if interaction.duration_ms > 0:
            stats["avg_duration"] = (
                (stats["avg_duration"] * (stats["total"] - 1) + interaction.duration_ms) / stats["total"]
            )
        stats["last_seen"] = interaction.timestamp.isoformat()

    def _update_skill_scores(self, interaction: Interaction):
        """Update skill effectiveness scores."""
        skill = self._classify_command(interaction.command)
        if skill not in self.skill_scores:
            self.skill_scores[skill] = 0.5

        # Simple exponential moving average
        alpha = 0.1
        reward = 1.0 if interaction.success else 0.0
        self.skill_scores[skill] = (1 - alpha) * self.skill_scores[skill] + alpha * reward

    def _normalize_command(self, command: str) -> str:
        """Normalize a command for pattern matching."""
        cmd = command.lower().strip()
        # Remove numbers, URLs, paths
        cmd = re.sub(r'https?://\S+', '<URL>', cmd)
        cmd = re.sub(r'/[\w/.-]+', '<PATH>', cmd)
        cmd = re.sub(r'\b\d+\b', '<NUM>', cmd)
        return cmd[:100]

    def _classify_command(self, command: str) -> str:
        """Classify a command into a high-level type."""
        cmd = command.lower()
        if any(w in cmd for w in ["search", "find", "look up", "google"]):
            return "search"
        if any(w in cmd for w in ["build", "create", "make", "generate"]):
            return "create"
        if any(w in cmd for w in ["fix", "debug", "repair", "error"]):
            return "fix"
        if any(w in cmd for w in ["open", "launch", "run", "start"]):
            return "execute"
        if any(w in cmd for w in ["tell", "explain", "what", "how", "why"]):
            return "query"
        if any(w in cmd for w in ["send", "message", "email", "notify"]):
            return "communicate"
        if any(w in cmd for w in ["remember", "save", "store", "note"]):
            return "memory"
        return "general"

    # ── Stats ────────────────────────────────────────────────────────

    def get_stats(self) -> Dict[str, Any]:
        total = len(self.interactions)
        successes = sum(1 for i in self.interactions if i.success)
        return {
            "total_interactions": total,
            "success_rate": f"{(successes / total * 100):.1f}%" if total else "N/A",
            "patterns_discovered": len(self.patterns),
            "domains_tracked": len(self.domain_insights),
            "skills_scored": len(self.skill_scores),
            "prompt_optimizations": len(self.prompt_optimizations),
        }

    def get_improvement_suggestions(self, limit: int = 5) -> List[Dict]:
        """Get top improvement suggestions."""
        suggestions = []
        for pid, pattern in self.patterns.items():
            if pattern.get("suggestion"):
                suggestions.append({
                    "pattern": pid,
                    "suggestion": pattern["suggestion"],
                    "confidence": pattern.get("confidence", 0.5),
                    "type": pattern.get("type", "unknown"),
                })
        suggestions.sort(key=lambda x: x["confidence"], reverse=True)
        return suggestions[:limit]

    # ── Persistence ──────────────────────────────────────────────────

    def _save_state(self):
        """Save learning state to disk."""
        try:
            state = {
                "interaction_count": self.interaction_count,
                "patterns": self.patterns,
                "skill_scores": self.skill_scores,
                "domain_insights": self.domain_insights,
                "prompt_optimizations": self.prompt_optimizations,
                "recent_interactions": [i.to_dict() for i in self.interactions[-200:]],
                "saved_at": datetime.now().isoformat(),
            }
            path = os.path.join(self.data_dir, "learning_state.json")
            with open(path, "w") as f:
                json.dump(state, f, indent=2)
        except Exception as e:
            logger.error(f"[Learning] Save error: {e}")

    def _load_state(self):
        """Load learning state from disk."""
        try:
            path = os.path.join(self.data_dir, "learning_state.json")
            if os.path.exists(path):
                with open(path, "r") as f:
                    state = json.load(f)
                self.interaction_count = state.get("interaction_count", 0)
                self.patterns = state.get("patterns", {})
                self.skill_scores = state.get("skill_scores", {})
                self.domain_insights = state.get("domain_insights", {})
                self.prompt_optimizations = state.get("prompt_optimizations", {})
                logger.info(f"[Learning] Loaded state: {self.interaction_count} interactions, {len(self.patterns)} patterns")
        except Exception as e:
            logger.warning(f"[Learning] Load error (starting fresh): {e}")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  SINGLETON
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

_learning: Optional[ContinuousLearningEngine] = None

def get_learning_engine(brain_ref=None) -> ContinuousLearningEngine:
    global _learning
    if _learning is None:
        _learning = ContinuousLearningEngine(brain_ref=brain_ref)
    elif brain_ref and not _learning.brain:
        _learning.brain = brain_ref
    return _learning
