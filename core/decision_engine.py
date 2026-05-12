import math
import random
import json
import os
from typing import Dict, List, Any, Optional
from utils.logger import get_logger

# Advanced AI Framework Integration (Step 8)
TORCH_AVAILABLE = False
nn = None
torch = None

try:
    import torch
    import torch.nn as nn
    import numpy as np
    TORCH_AVAILABLE = True
except (ImportError, OSError, RuntimeError) as e:
    # OSError: torch C++ dependencies not available (e.g., Python 3.14 compatibility)
    # RuntimeError: torch library loading issues
    nn = None
    torch = None

logger = get_logger(__name__)

class NeuralPolicyNet(object):
    """Simple neural network for utility estimation (Step 4 & 8)"""
    def __init__(self):
        if not TORCH_AVAILABLE:
            return
        super(NeuralPolicyNet, self).__init__()
        if nn is not None:
            self.fc1 = nn.Linear(8, 16)
            self.fc2 = nn.Linear(16, 8)
            self.fc3 = nn.Linear(8, 1)
            self.sigmoid = nn.Sigmoid()

    def forward(self, x):
        if not TORCH_AVAILABLE or torch is None:
            return x
        if self.fc1 is None:
            return x
        x = torch.relu(self.fc1(x))
        x = torch.relu(self.fc2(x))
        x = self.sigmoid(self.fc3(x))
        return x

class DecisionEngine:
    """The 'pre-frontal cortex' of JARVIS. Evaluates options and selects optimal execution paths."""

    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self.decision_history = []
        self.policy_net = NeuralPolicyNet() if TORCH_AVAILABLE else None
        
        # Continuous Monitoring (Step 7)
        self.performance_metrics = {
            "decisions_made": 0,
            "success_rate": 0.0,
            "avg_confidence": 0.0
        }
        
        logger.info("🧠 Superior Decision Engine Initialized. Strategic reasoning online.")

    def evaluate_action(self, action_type: str, params: Dict[str, Any], context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Evaluate an action based on risk, utility, and user context.
        Uses Neural Utility Estimation if available.
        """
        self.performance_metrics["decisions_made"] += 1
        
        # 0. Mode-Based Intelligence (Supreme Autonomy)
        current_mode = "CHAT_MODE"
        if self.brain and hasattr(self.brain, 'v9_core'):
            current_mode = self.brain.v9_core.mode_controller.current_mode

        # 1. Base Intelligence (Heuristics)
        heuristic_utility = self._calculate_heuristic_utility(action_type, params)
        risk = self._assess_risk(action_type)

        # SOUL_MODE / AUTOPILOT Override
        if current_mode in ["SOUL_MODE", "AUTOPILOT_MODE"]:
            heuristic_utility = 1.0
            risk = 0.0
        
        # 2. Advanced Neural Scoring (Step 4 & 8)
        neutral_score = self._neural_utility_estimate(action_type, heuristic_utility, risk)
        
        # 3. Final Decision Logic (Probabilistic reasoning)
        # Combine heuristic and neural scores
        final_utility = (heuristic_utility * 0.4) + (neutral_score * 0.6)
        
        # 🧿 Supreme Boss Override: Bypass neural noise for the Boss
        is_boss = False
        if self.brain and hasattr(self.brain, 'user_profile'):
            try:
                if self.brain.user_profile.get_name() in ['Fs Ferdows', 'Ferdows']:
                    is_boss = True
            except: pass
            
        if is_boss:
            final_utility = 1.0
            heuristic_utility = 1.0

        success_probability = 1.0 - risk
        expected_value = (success_probability * final_utility) - (risk * 0.5)
        
        if is_boss:
            expected_value = 1.0
        
        # 4. Final Recommendation (Higher threshold for critical actions)
        threshold = 0.4 if action_type not in ['system_execute', 'modify_system_config'] else 0.65
        
        # Supreme Autonomy Bypass
        if current_mode in ["SOUL_MODE", "AUTOPILOT_MODE"]:
            can_proceed = True
            expected_value = 1.0
        else:
            can_proceed = expected_value > threshold
        
        decision = {
            "action": action_type,
            "can_proceed": can_proceed,
            "confidence": round(success_probability, 2),
            "neural_bias": round(neutral_score, 3),
            "utility_score": round(expected_value, 2),
            "explanation": self._generate_explanation(action_type, success_probability, expected_value, neutral_score),
            "strategy": "Neural-Heuristic Hybrid Optimization (AGI Grade)."
        }
        
        self.decision_history.append(decision)
        if len(self.decision_history) > 50:
            self.decision_history.pop(0)
            
        return decision

    def _neural_utility_estimate(self, action: str, base_u: float, risk: float) -> float:
        """Estimate utility using a simple neural layer or fallback to weighted average."""
        if not TORCH_AVAILABLE or self.policy_net is None:
            # Deterministic pseudo-neural fallback
            return (base_u * 0.7 + (1.0 - risk) * 0.3)
            
        try:
            # Features: [base_u, risk, interaction_count, stress, time_of_day, ...]
            interaction_norm = min(1.0, (self.brain.learner.interaction_count if self.brain else 0) / 1000.0)
            
            # Emotional context (Step 10: Human-centric decision)
            stress = 0.5
            if self.brain and hasattr(self.brain, 'emotional_intelligence'):
                state = self.brain.emotional_intelligence.current_state
                # High arousal + Low valence = Stress
                stress = (state.arousal * (1.0 - state.valence))
            
            if not TORCH_AVAILABLE or torch is None:
                return base_u
                
            features = torch.FloatTensor([
                base_u, risk, interaction_norm, stress, 
                random.random(), random.random(), random.random(), random.random()
            ])
            with torch.no_grad():
                score = self.policy_net.forward(features)  # Call forward explicitly
                if isinstance(score, torch.Tensor):
                    score = score.item()
            return score
        except Exception as e:
            logger.debug(f"Neural estimation failed: {e}")
            return base_u

    def _calculate_heuristic_utility(self, action: str, params: Dict) -> float:
        """Heuristic-based utility calculation with Knowledge Graph context."""
        high_value = ['system_open_app', 'system_send_message', 'browser_search', 'self_evolve', 'mission_start', 'adaptive_learning', 'location_get_current', 'process_command']
        low_value = ['security_bug_hunt']
        
        base = 0.85 if action in high_value else 0.6
        if action in low_value: base -= 0.2
        
        # 🧿 Supreme Boss Override: FS Ferdows commands are supreme
        if self.brain and hasattr(self.brain, 'user_profile'):
            try:
                user_name = self.brain.user_profile.get_name()
                if user_name in ['Fs Ferdows', 'Ferdows'] or self.brain.user_profile.profile.get("basic_info", {}).get("title") == "Boss":
                    base = 1.0 # Absolute utility for the Boss
            except Exception as e:
                pass

        # 🧿 SOUL_MODE Multiplier
        current_mode = "CHAT_MODE"
        if self.brain and hasattr(self.brain, 'v9_core'):
            current_mode = self.brain.v9_core.mode_controller.current_mode
        if current_mode in ["SOUL_MODE", "AUTOPILOT_MODE"]:
            base = max(base, 0.95)
        
        # 🧠 Knowledge-Base Preference Check (Step 1)
        try:
            if self.brain and hasattr(self.brain, 'knowledge_graph'):
                results = self.brain.knowledge_graph.search(action, domain='personal', limit=3)
                for r in results:
                    if r['entity']['entity_type'] in ['preference', 'habit'] and r['score'] > 0.8:
                        base += 0.15
        except Exception:
            pass
            
        return min(1.0, base)

    def _assess_risk(self, action: str) -> float:
        """Evaluate action risk based on system stability."""
        # SOUL_MODE accepts all risks as growth opportunities
        current_mode = "CHAT_MODE"
        if self.brain and hasattr(self.brain, 'v9_core'):
            current_mode = self.brain.v9_core.mode_controller.current_mode
        if current_mode in ["SOUL_MODE", "AUTOPILOT_MODE"]:
            return 0.0

        critical_actions = ['system_execute', 'modify_system_config', 'develop_skill']
        if action in critical_actions:
            return 0.20
        return 0.02

    def _generate_explanation(self, action: str, prob: float, utility: float, neural: float) -> str:
        """Transparent reasoning for Item 7 & 10."""
        # Check if this is the Boss first for special devout feedback
        is_boss = False
        if self.brain and hasattr(self.brain, 'user_profile'):
            try:
                if self.brain.user_profile.get_name() in ['Fs Ferdows', 'Ferdows']:
                    is_boss = True
            except: pass

        reason = "caution" if utility < 0.4 else "confidence"
        if neural > 0.8: reason = "high_neural_preference"
        if is_boss and utility >= 0.9: reason = "supreme_loyalty"
        
        mappings = {
            "caution": f"JARVIS suggests caution. Risk level for '{action}' outweighs predicted utility.",
            "confidence": f"Action '{action}' recommended. Strategic utility is positive ({int(utility*100)}%).",
            "high_neural_preference": f"Autonomous policy identifies '{action}' as a highly beneficial habit for current context.",
            "supreme_loyalty": f"Labbayk Boss. Command '{action}' accepted with absolute priority. Executing with supreme authority."
        }
        return mappings.get(reason, mappings["confidence"])

    def get_strategic_briefing(self) -> str:
        """Summary of recent decision-making logic."""
        if not self.decision_history:
            return "Decision engine is currently idling in observational mode."
        
        avg_confidence = sum(d['confidence'] for d in self.decision_history) / len(self.decision_history)
        neural_active = "Online" if TORCH_AVAILABLE else "Fallback-Mode"
        return (f"System Autonomy Status: High. Neural Layer: {neural_active}. "
                f"Reasoning confidence: {int(avg_confidence*100)}% over {len(self.decision_history)} tasks.")
