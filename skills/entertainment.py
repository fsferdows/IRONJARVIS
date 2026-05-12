"""
JARVIS Entertainment & Games Skill
===================================
Provides interactive games and recreation for the Boss.
Features: Hangman, 20 Questions, Rock Paper Scissors.
"""

import random
from typing import Dict, List, Any
from utils.logger import get_logger

logger = get_logger(__name__)

class EntertainmentSkill:
    """The 'Amusement' module of JARVIS."""

    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        logger.info("🎮 Entertainment Skill initialized. Fun mode online.")

    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Route entertainment actions"""
        handlers = {
            'game_hangman': self.play_hangman,
            'game_20_questions': self.play_20_questions,
            'game_rps': self.play_rock_paper_scissors,
            'tell_joke': self.tell_joke
        }
        
        handler = handlers.get(action_type)
        if handler:
            return handler(params)
        return {"success": False, "error": f"Unknown entertainment action: {action_type}"}

    def tell_joke(self, params: Dict = None) -> Dict[str, Any]:
        """Deliver a high-quality joke to the Boss."""
        jokes = [
            "Why don't scientists trust atoms? Because they make up everything!",
            "Why don't eggs tell jokes? They'd crack each other up!",
            "Why did the tomato turn red? Because it saw the salad dressing!",
            "A SQL query walks into a bar, walks up to two tables, and asks, 'Can I join you?'",
            "How many programmers does it take to change a light bulb? None, that's a hardware problem."
        ]
        joke = random.choice(jokes)
        return {"success": True, "message": joke, "joke": joke}

    def play_hangman(self, params: Dict = None) -> Dict[str, Any]:
        """Interface for Hangman game logic (Items are handled via stateful interaction in Brain)"""
        # Note: In a real interactive bot, we'd start a session. 
        # For now, we return a greeting and first instructions.
        word = random.choice(["apple", "banana", "cherry", "date", "elderberry", "quantum", "neural", "galaxy"])
        # We store game state in persistent memory or current session
        if self.brain:
            self.brain.persistent_memory.current_session['game_state'] = {
                'game': 'hangman',
                'word': word,
                'guesses': 6,
                'revealed': "_" * len(word),
                'tried': []
            }
        
        return {
            "success": True,
            "message": f"Let's play Hangman, Boss! I've picked a word: {' '.join('_' * len(word))}. Guess your first letter.",
            "prompt_for_input": True
        }

    def play_20_questions(self, params: Dict = None) -> Dict[str, Any]:
        """Initiate 20 Questions logic."""
        return {
            "success": True,
            "message": "Think of an object, Boss, and I'll try to guess what it is. Is the object a living thing?",
            "prompt_for_input": True
        }

    def play_rock_paper_scissors(self, params: Dict) -> Dict[str, Any]:
        """Execute a round of Rock, Paper, Scissors."""
        user_choice = params.get("choice", "").lower()
        if user_choice not in ["rock", "paper", "scissors"]:
            return {"success": False, "message": "Please choose rock, paper, or scissors, Boss."}
            
        choices = ["rock", "paper", "scissors"]
        comp = random.choice(choices)
        
        result = "It's a tie!"
        if user_choice == comp:
            result = f"We both chose {user_choice}. It's a tie, Boss!"
        elif (user_choice == "rock" and comp == "scissors") or \
             (user_choice == "paper" and comp == "rock") or \
             (user_choice == "scissors" and comp == "paper"):
            result = f"I chose {comp}. {user_choice.capitalize()} beats {comp}! You win, Boss!"
        else:
            result = f"I chose {comp}. {comp.capitalize()} beats {user_choice}! I win this round, Boss."
            
        return {"success": True, "message": result, "computer_choice": comp}
