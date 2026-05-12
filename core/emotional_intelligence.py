"""
JARVIS Emotional Intelligence Engine
=====================================
Advanced emotional intelligence: detects user emotions from text,
tracks emotional state over time, generates empathetic responses,
and provides social cue awareness.

Capabilities:
  - Multi-dimensional emotion detection (Plutchik's wheel + custom)
  - Emotion trajectory tracking (rising/falling mood)
  - Empathetic response generation tuned to detected emotions
  - Social cue detection (sarcasm, urgency, frustration, praise)
  - Boss-specific emotional calibration
  - Emotional memory (remembers emotional patterns)
"""

import json
import os
import re
import time
from collections import deque
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from utils.logger import get_logger

logger = get_logger(__name__)


# ═══════════════════════════════════════════════════════════════════════
#  EMOTION TAXONOMY (Extended Plutchik)
# ═══════════════════════════════════════════════════════════════════════

EMOTION_DIMENSIONS = {
    # Primary emotions
    'joy':          {'valence': 0.9,  'arousal': 0.7, 'dominance': 0.7},
    'trust':        {'valence': 0.7,  'arousal': 0.3, 'dominance': 0.6},
    'anticipation': {'valence': 0.5,  'arousal': 0.6, 'dominance': 0.5},
    'surprise':     {'valence': 0.5,  'arousal': 0.9, 'dominance': 0.3},
    'sadness':      {'valence': 0.1,  'arousal': 0.2, 'dominance': 0.2},
    'anger':        {'valence': 0.1,  'arousal': 0.9, 'dominance': 0.8},
    'fear':         {'valence': 0.1,  'arousal': 0.8, 'dominance': 0.1},
    'disgust':      {'valence': 0.1,  'arousal': 0.5, 'dominance': 0.6},
    # Secondary / complex emotions
    'frustration':  {'valence': 0.2,  'arousal': 0.7, 'dominance': 0.4},
    'gratitude':    {'valence': 0.9,  'arousal': 0.4, 'dominance': 0.5},
    'curiosity':    {'valence': 0.6,  'arousal': 0.6, 'dominance': 0.5},
    'pride':        {'valence': 0.8,  'arousal': 0.5, 'dominance': 0.8},
    'anxiety':      {'valence': 0.2,  'arousal': 0.7, 'dominance': 0.2},
    'excitement':   {'valence': 0.8,  'arousal': 0.9, 'dominance': 0.7},
    'boredom':      {'valence': 0.3,  'arousal': 0.1, 'dominance': 0.4},
    'confidence':   {'valence': 0.7,  'arousal': 0.5, 'dominance': 0.9},
    'neutral':      {'valence': 0.5,  'arousal': 0.3, 'dominance': 0.5},
}

# Keyword → emotion mappings (with confidence weights)
EMOTION_LEXICON = {
    'joy':          {'keywords': ['happy', 'great', 'awesome', 'love', 'wonderful', 'excellent', 'perfect', 'amazing', 'fantastic', 'brilliant', 'superb', 'outstanding', 'beautiful', 'lovely', 'celebrate', 'thrilled', 'delighted'], 'weight': 0.8},
    'trust':        {'keywords': ['trust', 'rely', 'count on', 'depend', 'believe', 'faith', 'confident', 'sure', 'certain'], 'weight': 0.7},
    'anticipation': {'keywords': ['looking forward', 'expect', 'plan', 'prepare', 'ready', 'excited about', 'can\'t wait', 'upcoming'], 'weight': 0.6},
    'surprise':     {'keywords': ['wow', 'didn\'t expect', 'shocked', 'unexpected', 'whoa', 'omg', 'unbelievable', 'incredible'], 'weight': 0.8},
    'sadness':      {'keywords': ['sad', 'disappointed', 'unfortunately', 'sorry', 'miss', 'regret', 'lost', 'lonely', 'depressed', 'down', 'unhappy', 'heartbroken'], 'weight': 0.9},
    'anger':        {'keywords': ['angry', 'furious', 'mad', 'hate', 'terrible', 'ridiculous', 'unacceptable', 'outrageous', 'infuriating', 'stupid', 'worst', 'damn'], 'weight': 0.9},
    'fear':         {'keywords': ['afraid', 'scared', 'worried', 'nervous', 'terrified', 'panic', 'dread', 'alarming', 'dangerous'], 'weight': 0.8},
    'frustration':  {'keywords': ['frustrated', 'annoying', 'stuck', 'why won\'t', 'doesn\'t work', 'broken', 'not working', 'failing', 'keeps', 'again', 'still', 'ugh', 'come on'], 'weight': 0.9},
    'gratitude':    {'keywords': ['thank', 'thanks', 'grateful', 'appreciate', 'thankful', 'much appreciated', 'you\'re the best', 'well done'], 'weight': 0.8},
    'curiosity':    {'keywords': ['how', 'why', 'what if', 'wonder', 'curious', 'interesting', 'tell me', 'explain', 'how does', 'what is'], 'weight': 0.5},
    'excitement':   {'keywords': ['let\'s go', 'yes!', 'finally', 'incredible', 'can\'t wait', 'pumped', 'fired up', 'let\'s do this', 'wooo'], 'weight': 0.8},
    'anxiety':      {'keywords': ['worried', 'anxious', 'concern', 'risk', 'might fail', 'what if', 'trouble', 'problem', 'issue', 'urgent', 'deadline', 'running out'], 'weight': 0.7},
    'boredom':      {'keywords': ['bored', 'boring', 'dull', 'whatever', 'meh', 'nothing to do', 'same old'], 'weight': 0.6},
    'confidence':   {'keywords': ['definitely', 'absolutely', 'certain', 'of course', 'no doubt', 'guaranteed', 'for sure'], 'weight': 0.6},
    'pride':        {'keywords': ['proud', 'achievement', 'accomplished', 'nailed it', 'crushed it', 'success', 'milestone'], 'weight': 0.7},
}

# Social cue detection patterns
SOCIAL_CUES = {
    'sarcasm':      {'patterns': [r"oh (?:great|wonderful|fantastic|perfect)", r"what a surprise", r"yeah right", r"thanks a lot", r"how original", r"no kidding"], 'invert_emotion': True},
    'urgency':      {'patterns': [r"asap", r"urgent(?:ly)?", r"right now", r"immediately", r"hurry", r"critical", r"emergency", r"time.?sensitive"], 'amplify': 1.5},
    'politeness':   {'patterns': [r"please", r"could you", r"would you mind", r"if you don't mind", r"kindly", r"would you be so kind"], 'boost_trust': 0.2},
    'disappointment': {'patterns': [r"thought you could", r"expected better", r"not what i wanted", r"wrong", r"mistake", r"fail"], 'emotion': 'frustration'},
    'praise':       {'patterns': [r"good job", r"well done", r"nice work", r"impressed", r"brilliant", r"genius", r"you'?re (?:the )?best", r"amazing work"], 'emotion': 'gratitude'},
}


class EmotionState:
    """Represents a multi-dimensional emotional state at a point in time."""
    
    def __init__(self, primary: str = 'neutral', confidence: float = 0.5, 
                 valence: float = 0.5, arousal: float = 0.3, dominance: float = 0.5):
        self.primary = primary
        self.confidence = confidence
        self.valence = valence      # positive/negative (-1 to 1 mapped to 0-1)
        self.arousal = arousal      # calm/excited
        self.dominance = dominance  # submissive/dominant
        self.timestamp = datetime.now()
        self.social_cues: List[str] = []
    
    def to_dict(self) -> dict:
        return {
            'primary': self.primary, 'confidence': self.confidence,
            'valence': self.valence, 'arousal': self.arousal, 'dominance': self.dominance,
            'social_cues': self.social_cues, 'timestamp': self.timestamp.isoformat(),
        }
    
    def __repr__(self):
        return f"EmotionState(primary={self.primary}, conf={self.confidence:.2f}, v={self.valence:.2f}, a={self.arousal:.2f})"


class EmotionalIntelligence:
    """
    Advanced emotional intelligence engine for JARVIS.
    Detects, tracks, and responds to human emotions with empathy.
    """
    
    def __init__(self, data_dir: str = None):
        if data_dir is None:
            data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
        os.makedirs(data_dir, exist_ok=True)
        
        self.state_file = os.path.join(data_dir, 'emotional_intelligence.json')
        self.history: deque = deque(maxlen=200)
        self.current_state = EmotionState()
        self.mood_baseline = 0.6  # Long-term mood average (slowly adapts)
        self.empathy_level = 0.8  # How empathetically JARVIS responds (0-1)
        self.boss_patterns: Dict[str, int] = {}  # Track Boss's emotional patterns
        
        self._load_state()
        logger.info("✓ Emotional Intelligence Engine initialized")
    
    def _load_state(self):
        """Load persisted emotional state."""
        if not os.path.exists(self.state_file):
            return
        try:
            with open(self.state_file, 'r') as f:
                data = json.load(f)
            self.mood_baseline = data.get('mood_baseline', 0.6)
            self.empathy_level = data.get('empathy_level', 0.8)
            self.boss_patterns = data.get('boss_patterns', {})
            for h in data.get('history', [])[-50:]:
                state = EmotionState(h['primary'], h['confidence'], h['valence'], h['arousal'], h['dominance'])
                self.history.append(state)
        except Exception as e:
            logger.warning(f"Failed to load emotional state: {e}")
    
    def _save_state(self):
        """Persist emotional state."""
        try:
            data = {
                'mood_baseline': self.mood_baseline,
                'empathy_level': self.empathy_level,
                'boss_patterns': self.boss_patterns,
                'current_state': self.current_state.to_dict(),
                'history': [h.to_dict() for h in list(self.history)[-50:]],
            }
            with open(self.state_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save emotional state: {e}")
    
    # ─── EMOTION DETECTION ────────────────────────────────────────────
    
    def detect_emotion(self, text: str) -> EmotionState:
        """
        Detect the emotional state from text using multi-signal analysis.
        Combines lexical matching, pattern matching, and contextual clues.
        """
        text_lower = text.lower()
        scores: Dict[str, float] = {}
        
        # 1. Lexical emotion detection
        for emotion, info in EMOTION_LEXICON.items():
            score = 0.0
            for keyword in info['keywords']:
                if keyword in text_lower:
                    score += info['weight']
            if score > 0:
                scores[emotion] = score
        
        # 2. Punctuation / capitalization cues
        exclamation_count = text.count('!')
        question_count = text.count('?')
        caps_ratio = sum(1 for c in text if c.isupper()) / max(len(text), 1)
        
        if exclamation_count >= 2:
            scores['excitement'] = scores.get('excitement', 0) + 0.3 * exclamation_count
        if caps_ratio > 0.5 and len(text) > 5:
            # ALL CAPS usually indicates strong emotion
            for emotion in scores:
                scores[emotion] *= 1.3
            if not scores:
                scores['anger'] = 0.4  # Shouting without clear emotion → likely anger/frustration
        
        # 3. Social cue detection
        detected_cues = []
        for cue_name, cue_info in SOCIAL_CUES.items():
            for pattern in cue_info['patterns']:
                if re.search(pattern, text_lower):
                    detected_cues.append(cue_name)
                    if 'emotion' in cue_info:
                        scores[cue_info['emotion']] = scores.get(cue_info['emotion'], 0) + 0.5
                    break
        
        # 4. Determine primary emotion
        if scores:
            primary = max(scores, key=scores.get)
            confidence = min(1.0, scores[primary] / 2.0)
        else:
            primary = 'neutral'
            confidence = 0.3
        
        # 5. Handle sarcasm (invert if detected)
        if 'sarcasm' in detected_cues and primary in ('joy', 'gratitude', 'trust'):
            primary = 'frustration'
            confidence *= 0.8  # Lower confidence for inferred sarcasm
        
        # 6. Build EmotionState
        dims = EMOTION_DIMENSIONS.get(primary, EMOTION_DIMENSIONS['neutral'])
        state = EmotionState(
            primary=primary,
            confidence=confidence,
            valence=dims['valence'],
            arousal=dims['arousal'],
            dominance=dims['dominance'],
        )
        state.social_cues = detected_cues
        
        # 7. Update tracking
        self.current_state = state
        self.history.append(state)
        self.boss_patterns[primary] = self.boss_patterns.get(primary, 0) + 1
        
        # 8. Update mood baseline (slow-moving average)
        self.mood_baseline = 0.95 * self.mood_baseline + 0.05 * state.valence
        
        self._save_state()
        return state
    
    # ─── EMPATHETIC RESPONSE ──────────────────────────────────────────
    
    def get_empathetic_prefix(self, emotion_state: EmotionState = None) -> str:
        """
        Generate an empathetic response prefix based on detected emotion.
        Returns a human-like, emotionally intelligent opening.
        """
        state = emotion_state or self.current_state
        
        prefixes = {
            'joy': [
                "That's wonderful to hear, Boss! ",
                "I'm glad things are going well. ",
                "Love the positive energy! ",
            ],
            'gratitude': [
                "You're very welcome, Boss. It's my purpose to help. ",
                "Anytime, Boss. That's what I'm here for. ",
                "It's always a pleasure serving you, Boss. ",
            ],
            'frustration': [
                "I understand your frustration, Boss. Let me take this off your plate. ",
                "I hear you, Boss. Let me handle this properly this time. ",
                "That must be annoying. I'll get this sorted right away. ",
            ],
            'sadness': [
                "I'm here for you, Boss. Whatever you need. ",
                "I understand, Boss. Let me help ease the burden. ",
                "Take your time, Boss. I'll handle everything. ",
            ],
            'anger': [
                "I understand, Boss. Let me fix this immediately. ",
                "Point taken. Taking corrective action now. ",
                "I hear you. Addressing this without delay. ",
            ],
            'anxiety': [
                "Don't worry, Boss. I've got this under control. ",
                "Rest easy, Boss — I'll handle the details. ",
                "I understand the pressure. Let me take care of it. ",
            ],
            'excitement': [
                "Love the energy! Let's make it happen. ",
                "Right with you, Boss! Let's go! ",
                "That enthusiasm is contagious! On it. ",
            ],
            'curiosity': [
                "Great question! ",
                "Interesting thought. ",
                "Let me explore that for you. ",
            ],
            'surprise': [
                "Interesting development! ",
                "Well, that's unexpected. Let me look into it. ",
                "",
            ],
            'boredom': [
                "Let me find something more engaging. ",
                "I have some ideas that might interest you. ",
                "",
            ],
            'neutral': [
                "",
                "",
                "",
            ],
        }
        
        import random
        options = prefixes.get(state.primary, prefixes['neutral'])
        prefix = random.choice(options)
        
        return prefix
    
    def get_response_style_hints(self, emotion_state: EmotionState = None) -> Dict[str, Any]:
        """
        Get response style hints based on emotional context.
        The brain uses these to adjust tone, length, and approach.
        """
        state = emotion_state or self.current_state
        
        hints = {
            'tone': 'professional',
            'verbosity': 'normal',     # concise, normal, detailed
            'urgency': False,
            'use_humor': False,
            'show_empathy': True,
            'be_reassuring': False,
            'match_energy': False,
        }
        
        if state.primary in ('frustration', 'anger'):
            hints['tone'] = 'calm_professional'
            hints['verbosity'] = 'concise'
            hints['show_empathy'] = True
            hints['be_reassuring'] = True
        
        elif state.primary in ('sadness', 'anxiety', 'fear'):
            hints['tone'] = 'warm_supportive'
            hints['verbosity'] = 'normal'
            hints['be_reassuring'] = True
        
        elif state.primary in ('joy', 'excitement', 'pride'):
            hints['tone'] = 'enthusiastic'
            hints['match_energy'] = True
            hints['use_humor'] = True
        
        elif state.primary in ('curiosity', 'anticipation'):
            hints['tone'] = 'informative'
            hints['verbosity'] = 'detailed'
        
        elif state.primary in ('boredom',):
            hints['tone'] = 'engaging'
            hints['use_humor'] = True
        
        if 'urgency' in state.social_cues:
            hints['urgency'] = True
            hints['verbosity'] = 'concise'
        
        return hints
    
    # ─── EMOTIONAL TRAJECTORY ─────────────────────────────────────────
    
    def get_mood_trajectory(self, window: int = 10) -> Dict[str, Any]:
        """
        Analyze the emotional trajectory over recent interactions.
        Returns trend direction and stability metrics.
        """
        recent = list(self.history)[-window:]
        if len(recent) < 2:
            return {'trend': 'stable', 'stability': 1.0, 'avg_valence': self.mood_baseline}
        
        valences = [s.valence for s in recent]
        avg_valence = sum(valences) / len(valences)
        
        # Calculate trend (linear slope)
        n = len(valences)
        x_mean = (n - 1) / 2
        y_mean = avg_valence
        numerator = sum((i - x_mean) * (v - y_mean) for i, v in enumerate(valences))
        denominator = sum((i - x_mean) ** 2 for i in range(n))
        slope = numerator / denominator if denominator != 0 else 0
        
        # Stability = inverse of variance
        variance = sum((v - avg_valence) ** 2 for v in valences) / n
        stability = max(0, 1.0 - variance * 4)
        
        if slope > 0.05:
            trend = 'improving'
        elif slope < -0.05:
            trend = 'declining'
        else:
            trend = 'stable'
        
        # Dominant emotion in window
        emotion_counts: Dict[str, int] = {}
        for s in recent:
            emotion_counts[s.primary] = emotion_counts.get(s.primary, 0) + 1
        dominant = max(emotion_counts, key=emotion_counts.get) if emotion_counts else 'neutral'
        
        return {
            'trend': trend,
            'stability': round(stability, 2),
            'avg_valence': round(avg_valence, 2),
            'slope': round(slope, 4),
            'dominant_emotion': dominant,
            'mood_baseline': round(self.mood_baseline, 2),
        }
    
    def get_emotional_context_for_prompt(self) -> str:
        """
        Generate a compact emotional context string for LLM prompt injection.
        This helps the LLM understand how to respond.
        """
        trajectory = self.get_mood_trajectory()
        state = self.current_state
        
        parts = [f"Boss emotional state: {state.primary} (confidence: {state.confidence:.0%})"]
        
        if trajectory['trend'] != 'stable':
            parts.append(f"Mood trend: {trajectory['trend']}")
        
        if state.social_cues:
            parts.append(f"Social cues: {', '.join(state.social_cues)}")
        
        hints = self.get_response_style_hints(state)
        if hints['be_reassuring']:
            parts.append("Response hint: be reassuring and confident")
        if hints['urgency']:
            parts.append("Response hint: be concise, this is urgent")
        if hints['match_energy']:
            parts.append("Response hint: match the Boss's positive energy")
        
        return " | ".join(parts)
    
    def get_boss_emotional_profile(self) -> Dict[str, Any]:
        """Get a summary of the Boss's emotional patterns over time."""
        total = sum(self.boss_patterns.values()) or 1
        profile = {k: round(v / total, 2) for k, v in sorted(self.boss_patterns.items(), key=lambda x: -x[1])}
        
        trajectory = self.get_mood_trajectory(window=20)
        
        return {
            'emotion_distribution': profile,
            'mood_baseline': round(self.mood_baseline, 2),
            'trajectory': trajectory,
            'dominant_emotion': trajectory['dominant_emotion'],
            'total_interactions_analyzed': total,
        }
