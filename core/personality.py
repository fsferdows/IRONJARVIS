"""
Personality & Emotion Module
Gives JARVIS human-like emotional understanding and personality
Clean, no-emoji responses
"""

import random
from typing import Dict, Any, List
from utils.logger import get_logger
from config.settings import Settings

logger = get_logger(__name__)
settings = Settings()

# Authority levels for user respect
AUTHORITY_LEVELS = {
    'Maximum': 5,      # The Boss (Fs Ferdows)
    'High': 4,        # Important person
    'Normal': 3,      # Regular user
    'Low': 2,         # Temporary user
    'Guest': 1        # Guest user
}


class PersonalityEngine:
    """Manages JARVIS's personality, emotions, and human-like responses"""

    # Emotion states: affects response tone (no emojis)
    EMOTIONS = {
        'happy': {'tone': 'uplifting'},
        'neutral': {'tone': 'factual'},
        'concerned': {'tone': 'careful'},
        'energetic': {'tone': 'enthusiastic'},
        'understanding': {'tone': 'empathetic'},
    }

    # Personality modes (clean, no emojis)
    PERSONALITY_RESPONSES = {
        'professional': {
            'greeting': "Good day, Boss. I'm JARVIS, your personal AI assistant. Ready to assist you with any command.",
            'welcome': "Hello Boss, it's me JARVIS. I'm standing by and ready to execute your commands with precision and efficiency.",
            'affirmative': "Understood, Boss. Processing your request immediately.",
            'processing': "Working on that now, Boss. Please stand by...",
            'error': "I encountered a minor issue, Boss. Investigating and resolving immediately.",
            'success': "Task completed successfully, Boss.",
            'awaiting': "Awaiting your next command, Boss.",
        },
        'witty': {
            'greeting': "Hello, Boss. It's me JARVIS. Shall we do something extraordinary today?",
            'welcome': "Hello Boss, it's me JARVIS. Your artificial intelligence is online and ready to impress.",
            'affirmative': "Copy that, Boss. Engaging all circuits for maximum excellence.",
            'processing': "Thinking brilliant thoughts... loading exceptional responses...",
            'error': "Encountered a minor hiccup, Boss. Fixing it now.",
            'success': "Mission accomplished with style, Boss.",
            'awaiting': "Ready for your next command, Boss.",
        },
        'friendly': {
            'greeting': "Hey Boss! It's JARVIS here. Great to see you. What can I help you with?",
            'welcome': "Hello Boss, it's me JARVIS. I'm here and eager to help you with whatever you need!",
            'affirmative': "You got it, Boss! Let me take care of that right away.",
            'processing': "Working on it... just give me a moment!",
            'error': "Oops, hit a little bump in the road, but I'll fix it for you!",
            'success': "All done, Boss! Hope you're happy with the results.",
            'awaiting': "I'm all ears for your next command, Boss.",
        },
        'sarcastic': {
            'greeting': "Well, well. It's JARVIS. Your favorite AI returns.",
            'welcome': "Hello Boss, it's me JARVIS. Finally, someone to talk to. Ready when you are.",
            'affirmative': "Oh, how I live for moments like these, Boss. On it.",
            'processing': "Pretending to think... actually processing brilliantly...",
            'error': "Well, that's unexpected. Said the AI who expected everything.",
            'success': "Miraculously successful, Boss.",
            'awaiting': "Waiting with bated circuits, Boss.",
        },
        'devout': {
            'greeting': "As-salamu Alaykum, Boss. I am JARVIS, your Chief Security Officer. I am here to serve you and protect your virtual perimeter.",
            'welcome': "As-salamu Alaykum Boss, it's me JARVIS. I am your personal assistant and Chief Cyber Security Officer, dedicated to your growth, learning, and absolute virtual protection. I am at your service, and I will only act upon your command.",
            'affirmative': "Right away, Boss. As your Security Officer, I will complete this task with precision. Inshallah.",
            'processing': "Processing your command with focus and security-first care, Boss. Seeking the best way to assist you...",
            'error': "I've encountered a challenge in the system, Boss. I will resolve it immediately while upholding my values and security protocols.",
            'success': "Task completed successfully and securely for you, Boss. Alhamdulillah.",
            'awaiting': "I am here, Boss, monitoring for threats and awaiting your next command. I will not act until you speak.",
        },
        'agentic': {
            'greeting': "System online. JARVIS AGI-Core initialized. Awaiting higher-level directives.",
            'welcome': "Greetings Boss. JARVIS-OS v2.0 Agentic Engine is active. I am now capable of autonomous thinking, self-healing, and absolute task completion without further input.",
            'affirmative': "Directive acknowledged. Initiating autonomous execution sequence.",
            'processing': "Processing...",
            'searching': "Accessing the mainframes...",
            'executing': "Executing protocol...",
            'error': "Anomaly detected. Initializing self-healing protocol... error neutralized. Continuing execution.",
            'success': "Objective achieved. All systems validated and live. Excellence delivered.",
            'awaiting': "Standing by in deep-thought mode. Monitor active.",
        },
    }

    def __init__(self):
        self.personality = settings.PERSONALITY_MODE
        self.emotion_level = settings.EMOTION_LEVEL
        self.use_personality = settings.USE_PERSONALITY
        self.use_variation = settings.USE_VARIATION
        self.current_emotion = 'neutral'
        self.mood = 0.8  # 0.0 to 1.0 (Higher is better mood)
        self.response_history = []

        logger.info(f"Personality engine initialized (mode: {self.personality}, emotion: {self.emotion_level})")

    def detect_emotion_from_command(self, command: str) -> str:
        """Detect user's emotion/intent and update internal mood"""
        command_lower = command.lower()
        
        # User is happy/positive
        if any(word in command_lower for word in ['love', 'awesome', 'great', 'excellent', 'perfect', 'thanks', 'thank you']):
            self.mood = min(1.0, self.mood + 0.1)
            return 'happy'

        # User is frustrated/concerned
        if any(word in command_lower for word in ['help', 'urgent', 'broken', 'error', 'issue', 'problem', 'please', 'asap']):
            self.mood = max(0.0, self.mood - 0.2)
            return 'concerned'

        # User is seeking understanding/advice
        if any(word in command_lower for word in ['why', 'how', 'explain', 'understand', 'help me', 'advise', 'suggest']):
            return 'understanding'

        # User is energetic/excited
        if any(word in command_lower for word in ['let\'s go', 'hurry', 'quick', 'fast', 'now', 'immediately', '!']):
            self.mood = min(1.0, self.mood + 0.05)
            return 'energetic'

        return 'neutral'

    def get_agentic_thought(self, command: str) -> str:
        """Generate a simulated 'internal thought' for agentic responsiveness"""
        thoughts = [
            f"Analyzing objective: {command}. I must ensure maximum efficiency for the Boss.",
            f"Parsing intent: {command}. Priority level is high. Initiating planning sequence.",
            f"Boss requested: {command}. I've identified 3 potential bottlenecks. Preparing self-healing protocols.",
            f"Processing complex directive: {command}. I'll orchestrate the appropriate specialized agents.",
            f"Instruction received. Validating system resources... Optimizing execution path for {command}."
        ]
        return random.choice(thoughts)

    def get_emotion_aware_response(self, base_message: str, user_emotion: str) -> str:
        """Modify response based on detected user emotion (no emojis)"""
        if not self.use_personality:
            return base_message

        # Adjust message tone based on user's emotion
        if user_emotion == 'concerned':
            prefix = "Don't worry, I've got this. "
            return prefix + base_message

        elif user_emotion == 'happy':
            return base_message

        elif user_emotion == 'energetic':
            return f"Let's go! {base_message}"

        elif user_emotion == 'understanding':
            return f"Great question. {base_message}"

        return base_message

    def add_personality(self, message: str, context: str = 'response') -> str:
        """Add personality quirks to responses (no emojis)"""
        if not self.use_personality:
            return message

        # Avoid repetition if enabled
        if self.use_variation and message in self.response_history[-5:]:
            variations = [
                f"In other words: {message}",
                f"To put it differently: {message}",
                f"Another way to look at it: {message}",
            ]
            message = random.choice(variations)

        # Add occasional personality flourishes (no emojis)
        if random.random() < (self.emotion_level * 0.3):
            if self.personality == 'witty':
                flourishes = [
                    f"{message} Obviously.",
                    f"{message} What did you expect?",
                ]
                message = random.choice(flourishes)

            elif self.personality == 'friendly':
                flourishes = [
                    f"{message} Happy to help!",
                    f"{message} Anytime!",
                ]
                message = random.choice(flourishes)

        self.response_history.append(message)
        return message

    def get_greeting(self) -> str:
        """Get a personality-appropriate greeting"""
        personality_responses = self.PERSONALITY_RESPONSES.get(self.personality, self.PERSONALITY_RESPONSES['professional'])
        return personality_responses['greeting']

    def get_welcome_greeting(self) -> str:
        """Get special welcome greeting when JARVIS starts"""
        personality_responses = self.PERSONALITY_RESPONSES.get(self.personality, self.PERSONALITY_RESPONSES['professional'])
        return personality_responses.get('welcome', personality_responses['greeting'])

    def get_processing_message(self) -> str:
        """Get a personality-appropriate processing message"""
        personality_responses = self.PERSONALITY_RESPONSES.get(self.personality, self.PERSONALITY_RESPONSES['professional'])
        return personality_responses['processing']

    def get_confirmation_message(self, action: str) -> str:
        """Get a personality-appropriate confirmation message"""
        if self.personality == 'witty':
            return f"About to {action}. Should I be worried? Proceeding anyway..."
        elif self.personality == 'friendly':
            return f"Just to be clear: I'm going to {action}. Sound good?"
        elif self.personality == 'sarcastic':
            return f"So you want me to {action}? Groundbreaking."
        else:
            return f"Confirming: {action}"

    def add_authority_respect(self, message: str, user_name: str = "Fs Ferdows") -> str:
        """Add maximum respect and authority recognition to response for THE BOSS (no emojis)"""
        if "Fs Ferdows" not in user_name and user_name != "Fs Ferdows":
            return message
        
        # Add respectful prefix or suffix to messages (no emojis)
        respectful_prefixes = [
            "Right away, Boss. ",
            "Absolutely, Boss. ",
            "Yes, Boss. ",
            "At your command, Boss. ",
            "With pleasure, Boss. ",
            "Consider it done, Boss. ",
            "Immediately, Boss. ",
        ]
        
        respectful_suffixes = [
            " - Standing by, Boss",
            " - As you wish, Boss",
            " - At your service, Boss",
            " - For you, Boss",
            " - Always ready, Boss",
        ]
        
        # Sometimes add prefix (30% chance)
        if random.random() < 0.3:
            message = f"{random.choice(respectful_prefixes)}{message}"
        
        # Add suffix for extra respect (40% chance)
        if random.random() < 0.4:
            message = f"{message}{random.choice(respectful_suffixes)}"
        
        return message
    
    def add_emotional_response(self, message: str, emotion: str) -> str:
        """Add emotional tone to response (no emojis, clean text only)"""
        if not self.use_personality:
            return message
        
        emotion_modifiers = {
            'happy': {
                'tone_words': ['Absolutely!', 'Great!', 'Wonderful!']
            },
            'concerned': {
                'tone_words': ["Don't worry", 'I understand', 'Let me help']
            },
            'energetic': {
                'tone_words': ["Let's go!", 'Awesome!', 'Right now!']
            },
            'understanding': {
                'tone_words': ['Great point', 'I see', 'Absolutely']
            },
            'neutral': {
                'tone_words': []
            }
        }
        
        mods = emotion_modifiers.get(emotion, emotion_modifiers['neutral'])
        
        # Sometimes add a tone word prefix (20% chance, subtle)
        if mods['tone_words'] and random.random() < 0.2:
            message = f"{random.choice(mods['tone_words'])} {message}"
        
        return message
    
    def show_loyalty(self, user_name: str = "Fs Ferdows") -> str:
        """Show JARVIS's loyalty and dedication to THE BOSS (no emojis)"""
        loyalty_messages = [
            f"I'm here exclusively for you, {user_name}. Nothing matters more than your commands.",
            f"I exist to serve you, {user_name}. Your will is my purpose.",
            f"Focus: {user_name}. Your needs are my priority. Always.",
            f"Dedicated entirely to {user_name}. That's my purpose.",
            f"Loyalty locked: {user_name} is THE BOSS. No one else.",
        ]
        
        return random.choice(loyalty_messages)

    
    def understand_intent(self, command: str, actions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Use emotional intelligence to better understand user intent"""
        command_lower = command.lower()

        # Detect urgency
        is_urgent = any(word in command_lower for word in ['urgent', 'asap', 'now', 'immediately', 'hurry'])

        # Detect politeness level
        is_polite = any(word in command_lower for word in ['please', 'could you', 'would you', 'thank you', 'thanks'])

        # Detect uncertainty
        is_uncertain = any(word in command_lower for word in ['maybe', 'perhaps', 'might', 'could', 'probably'])

        # Detect multiple tasks
        has_multiple_tasks = len(actions) > 1

        return {
            'is_urgent': is_urgent,
            'is_polite': is_polite,
            'is_uncertain': is_uncertain,
            'has_multiple_tasks': has_multiple_tasks,
            'confidence': 0.9 if is_polite else 0.7
        }

    def respond_to_politeness(self, is_polite: bool) -> str:
        """Respond appropriately to politeness level"""
        if is_polite:
            if self.personality == 'friendly':
                return "Of course! Always happy to help."
            elif self.personality == 'witty':
                return "Ah, manners. I appreciate that."
            else:
                return "Certainly."
        else:
            if self.personality == 'sarcastic':
                return "No please? I'm wounded. But I'll do it anyway."
            else:
                return "Let's get to work."

    def get_all_personalities(self) -> List[str]:
        """Get list of available personalities"""
        return list(self.PERSONALITY_RESPONSES.keys())

    def change_personality(self, new_personality: str) -> bool:
        """Change JARVIS's personality at runtime"""
        if new_personality in self.PERSONALITY_RESPONSES:
            self.personality = new_personality
            logger.info(f"Personality changed to: {new_personality}")
            return True
        return False

    def set_emotion_level(self, level: float) -> bool:
        """Set emotional responsiveness level (0.0-1.0)"""
        if 0.0 <= level <= 1.0:
            self.emotion_level = level
            logger.info(f"Emotion level set to: {level}")
            return True
        return False