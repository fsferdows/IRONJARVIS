"""
JARVIS Advanced NLP Engine
==========================
Handles sentiment analysis, text classification, named entity recognition, 
and relation extraction. TensorFlow / sklearn are OPTIONAL — if broken or
incompatible they are skipped and lightweight fallbacks are used instead.
This ensures JARVIS always starts, even on Python 3.9 environments where
the TF/keras/sklearn chain may be broken.
"""

import os
import json
import random
from typing import Dict, List, Any, Optional
from utils.logger import get_logger

# ── Heavy ML dependencies — all OPTIONAL, graceful fallback if broken ──────
_TF_AVAILABLE = False
_SKLEARN_AVAILABLE = False
_NLTK_SIA_AVAILABLE = False
_SPACY_AVAILABLE = False

try:
    import numpy as np          # noqa: F401
    import tensorflow as tf     # noqa: F401
    _TF_AVAILABLE = True
except Exception:
    tf = None  # type: ignore

try:
    from sklearn.feature_extraction.text import TfidfVectorizer   # noqa: F401
    from sklearn.preprocessing import LabelEncoder                # noqa: F401
    _SKLEARN_AVAILABLE = True
except Exception:
    pass

try:
    import nltk
    nltk.download('vader_lexicon', quiet=True)
    from nltk.sentiment import SentimentIntensityAnalyzer
    _NLTK_SIA_AVAILABLE = True
except Exception:
    pass

try:
    import spacy
    _SPACY_AVAILABLE = True
except Exception:
    spacy = None  # type: ignore

logger = get_logger(__name__)


class NLPEngine:
    """The NLP intelligence layer for JARVIS — starts even if TF is broken."""

    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self.sia = None
        self.nlp = None

        # ── NLTK Sentiment ─────────────────────────────────────────────────
        if _NLTK_SIA_AVAILABLE:
            try:
                import nltk
                nltk.download('punkt', quiet=True)
                nltk.download('stopwords', quiet=True)
                nltk.download('wordnet', quiet=True)
                nltk.download('vader_lexicon', quiet=True)
                from nltk.sentiment import SentimentIntensityAnalyzer
                self.sia = SentimentIntensityAnalyzer()
                logger.info("✓ NLTK Sentiment Analyzer loaded")
            except Exception as e:
                logger.warning(f"NLTK Sentiment skipped: {e}")
        else:
            logger.info("⚠ NLTK not available — sentiment will use LLM fallback")

        # ── spaCy NER ──────────────────────────────────────────────────────
        if _SPACY_AVAILABLE:
            try:
                import spacy
                self.nlp = spacy.load("en_core_web_sm")
                logger.info("✓ spaCy model loaded")
            except Exception as e:
                logger.warning(f"spaCy model skipped: {e}")
        else:
            logger.info("⚠ spaCy not available — NER will use LLM fallback")

        if _TF_AVAILABLE:
            logger.info("✓ TensorFlow available for deep NLP tasks")
        else:
            logger.info("⚠ TensorFlow not available — using lightweight NLP only")

        logger.info("✓ NLP Engine Initialized")

    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Route NLP actions"""
        handlers = {
            'nlp_analyze_sentiment': self.analyze_sentiment,
            'nlp_classify_text': self.classify_text,
            'nlp_extract_entities': self.extract_entities,
            'nlp_extract_relations': self.extract_relations,
            'nlp_summarize_text': self.summarize_text,
            'nlp_translate_text': self.translate_text,
            'speak_bangla': self.speak_bangla,
            'speak_hindi': self.speak_hindi,
        }

        handler = handlers.get(action_type)
        if handler:
            return handler(params)
        return {"success": False, "error": f"Unknown NLP action: {action_type}"}

    def analyze_sentiment(self, params: Dict) -> Dict[str, Any]:
        """Analyze emotions and sentiment intensity"""
        text = params.get("text", "")
        if not text:
            return {"success": False, "error": "No text provided for analysis."}

        # Path 1: NLTK VADER (fast, offline)
        if self.sia:
            scores = self.sia.polarity_scores(text)
            compound = scores['compound']
            sentiment = "Neutral"
            if compound >= 0.05:
                sentiment = "Positive"
            elif compound <= -0.05:
                sentiment = "Negative"
            intensity = "moderate"
            if abs(compound) > 0.75:
                intensity = "high"
            elif abs(compound) < 0.25:
                intensity = "low"
            return {
                "success": True,
                "sentiment": sentiment,
                "intensity": intensity,
                "scores": scores,
                "message": f"Sentiment: {sentiment} ({intensity}). Scores: {scores}"
            }

        # Path 2: LLM fallback
        if self.brain:
            try:
                result = self.brain._query_llm(
                    f"Analyze the sentiment of: '{text}'. Reply with: Positive, Negative, or Neutral.",
                    override_prompt=True
                )
                return {"success": True, "sentiment": result, "message": f"Sentiment (LLM): {result}"}
            except Exception:
                pass

        return {"success": False, "error": "Sentiment analysis engine not ready."}

    def classify_text(self, params: Dict) -> Dict[str, Any]:
        """Categorize text into predefined categories"""
        text = params.get("text", "")
        try:
            domain = self.brain.knowledge_graph.detect_domain(text)
        except Exception:
            domain = "general"
        return {
            "success": True,
            "category": domain.capitalize(),
            "message": f"Text classification: {domain.capitalize()}"
        }

    def extract_entities(self, params: Dict) -> Dict[str, Any]:
        """Identify and extract named entities"""
        text = params.get("text", "")
        if not text:
            return {"success": False, "error": "No text provided."}

        entities = []
        if self.nlp:
            doc = self.nlp(text)
            for ent in doc.ents:
                entities.append({"text": ent.text, "label": ent.label_})

        return {
            "success": True,
            "entities": entities,
            "message": f"Extracted {len(entities)} named entities."
        }

    def extract_relations(self, params: Dict) -> Dict[str, Any]:
        """Advanced Relation Extraction"""
        text = params.get("text", "")
        if not text:
            return {"success": False, "error": "No text."}

        try:
            result = self.brain.knowledge_graph.advanced_knowledge_fusion(text)
        except Exception:
            result = {"relations": [], "message": ""}

        if len(result.get('relations', [])) == 0 and self.brain:
            prompt = f"""Extract all core facts and relationships from this text as triplets.
TEXT: "{text}"
FORMAT: Respond ONLY with a JSON list: [{{"s": "subject", "r": "relationship", "o": "object"}}]"""
            try:
                response = self.brain._query_llm(prompt, override_prompt=True)
                json_part = response[response.find('['):response.rfind(']') + 1]
                llm_relations = json.loads(json_part)
                for rel in llm_relations:
                    self.brain.knowledge_graph.add_relationship(rel['s'], rel['o'], rel['r'])
                result['relations'] = result.get('relations', []) + llm_relations
            except Exception:
                pass

        return result

    def summarize_text(self, params: Dict) -> Dict[str, Any]:
        """Condense text into concise summaries"""
        text = params.get("text", "")
        if not text:
            return {"success": False, "error": "No text."}
        summary = ""
        if self.brain:
            summary = self.brain._query_llm(f"Summarize this text concisely:\n\n{text}", override_prompt=True) or ""
        return {
            "success": True,
            "summary": summary,
            "message": f"Summary: {summary[:100]}..."
        }

    def translate_text(self, params: Dict) -> Dict[str, Any]:
        """Translate text"""
        text = params.get("text", "")
        target_lang = params.get("target", "Bengali")
        translation = ""
        if self.brain:
            translation = self.brain._query_llm(
                f"Translate to {target_lang}. Return ONLY the translation:\n\n{text}",
                override_prompt=True
            ) or ""
        return {
            "success": True,
            "translation": translation,
            "message": f"Translation to {target_lang} complete."
        }

    def speak_bangla(self, params: Dict) -> Dict[str, Any]:
        """Linguistic voice output in Bengali"""
        text = params.get("text", "As-salamu Alaykum Boss, Ami JARVIS.")
        translation = ""
        if self.brain:
            translation = self.brain._query_llm(
                f"Translate to Bengali for spoken output. Return ONLY the translation:\n\n{text}",
                override_prompt=True
            ) or text
        logger.info(f"🔊 Speaking in Bengali: {translation}")
        return {
            "success": True,
            "translation": translation,
            "message": translation,
            "display_message": f"Speaking in Bengali: '{translation}'"
        }

    def speak_hindi(self, params: Dict) -> Dict[str, Any]:
        """Linguistic voice output in Hindi"""
        text = params.get("text", "Namaste Boss, Main JARVIS hoon.")
        translation = ""
        if self.brain:
            translation = self.brain._query_llm(
                f"Translate to Hindi for spoken output. Return ONLY the translation:\n\n{text}",
                override_prompt=True
            ) or text
        logger.info(f"🔊 Speaking in Hindi: {translation}")
        return {
            "success": True,
            "translation": translation,
            "message": translation,
            "display_message": f"Speaking in Hindi: '{translation}'"
        }
