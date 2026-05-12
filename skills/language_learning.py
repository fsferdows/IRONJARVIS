"""
Language Skill
Allows JARVIS to teach languages, translate text, and explain linguistic concepts.
"""

from typing import Dict, Any, List
from utils.logger import get_logger

logger = get_logger(__name__)

class LanguageSkill:
    """Handle language learning, translation, and linguistic explanations"""

    def __init__(self):
        self.supported_languages = [
            "English", "Arabic", "Bengali", "Urdu", "Hindi", 
            "French", "German", "Spanish", "Japanese", "Chinese"
        ]

    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a language-related action"""
        try:
            if action_type == "language_translate":
                return self.translate(params.get("text", ""), params.get("target_lang", "English"))
            elif action_type == "language_teach":
                return self.teach(params.get("language", ""), params.get("topic", "basics"))
            elif action_type == "language_explain":
                return self.explain_phrase(params.get("phrase", ""), params.get("language", ""))
            elif action_type == "language_processing":
                return self.process_ui_language(params.get("context", ""), params.get("goal", "understand"))
            else:
                return {"success": False, "error": f"Unknown language action: {action_type}"}
        except Exception as e:
            logger.error(f"Language skill error: {e}")
            return {"success": False, "error": str(e)}

    def translate(self, text: str, target_lang: str) -> Dict[str, Any]:
        """Translate text (simulated, usually handled by LLM)"""
        # In this implementation, we mostly return guidance for the LLM 
        # as the Brain's LLM (Minimax/Gemini) is better at active translation.
        return {
            "success": True,
            "message": f"I will translate '{text}' to {target_lang} for you, Boss.",
            "actions": [{"type": "llm_enhanced_translation", "params": {"text": text, "target": target_lang}}]
        }

    def teach(self, language: str, topic: str) -> Dict[str, Any]:
        """Provide a lesson for a specific language topic"""
        intro = f"Labbayk Boss. Let's learn some {language} together. "
        if topic == "basics":
            return {
                "success": True,
                "message": f"{intro} I'll start with common greetings and essential phrases. Shall we begin with 'Hello' and 'Thank you'?",
                "data": {"language": language, "topic": topic}
            }
        return {
            "success": True,
            "message": f"{intro} I am preparing a lesson on {topic}. What level are you currently at?",
            "data": {"language": language, "topic": topic}
        }

    def explain_phrase(self, phrase: str, language: str) -> Dict[str, Any]:
        """Explain the meaning and usage of a phrase"""
        return {
            "success": True,
            "message": f"Analyzing the phrase '{phrase}' in {language}. I'll break down the grammar and cultural context for you, Boss.",
            "data": {"phrase": phrase, "language": language}
        }

    def process_ui_language(self, context: str, goal: str) -> Dict[str, Any]:
        """Process and explain the language used in a UI/interface context"""
        logger.info(f"Processing UI language for goal: {goal}")
        
        # This method is designed to be called when the Boss asks "what does this mean?" 
        # or when JARVIS encounters a non-English interface.
        
        # If context is empty, we suggest using vision to capture the screen first
        if not context:
            return {
                "success": True,
                "message": "Boss, I am ready to process the interface language. Please allow me to capture a fresh look at your screen so I can see exactly what you see.",
                "actions": [{"type": "vision_capture", "params": {}}]
            }
            
        return {
            "success": True,
            "message": f"I am analyzing the linguistic structure of this interface to {goal} it for you, Boss. Alhamdulillah, I can now navigate this regardless of the language barrier.",
            "data": {"context": context, "goal": goal}
        }
