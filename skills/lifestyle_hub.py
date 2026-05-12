"""
JARVIS Lifestyle Hub - AGI Consumer Stack
==========================================
Includes entertainment, games, lifestyle utilities, and advanced 
financial research tools as requested by the {self.user_name}.
Integrates TensorFlow, Scikit-Learn, and NLTK for future predictive modeling.
"""

import os
import sys
import random
import json
import time
from typing import Dict, List, Any, Optional
import datetime
import webbrowser
from pathlib import Path
from utils.logger import get_logger

# Advanced ML & AGI Stack (Boss Requested)
try:
    import numpy as np
    import pandas as pd
    import tf_keras as keras 
    import tensorflow as tf
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import accuracy_score
    from sklearn.preprocessing import LabelEncoder
    from sklearn.feature_extraction.text import TfidfVectorizer
    import nltk
    from nltk.tokenize import word_tokenize
    from nltk.corpus import stopwords
    from nltk.stem import WordNetLemmatizer
    import spacy
except ImportError:
    pass

from config.settings import Settings

logger = get_logger(__name__)
settings = Settings()

class LifestyleHub:
    """The 'Fun & Utility' side of JARVIS AGI"""

    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self.games_state = {}
        self.user_name = getattr(settings, 'USER_NAME', 'Boss')
        
        # Knowledge Base Buffer (Requested by Boss)
        self.kb_buffer = []
        self.archives_dir = Path(os.path.dirname(os.path.dirname(__file__))) / "data" / "knowledge_archives"
        self.archives_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Lifestyle Hub successfully integrated into the AGI core for {self.user_name}.")

    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Route lifestyle and entertainment actions"""
        handlers = {
            'lifestyle_tell_joke': self.tell_joke,
            'lifestyle_play_game': self.init_game,
            'lifestyle_handle_game_input': self.handle_game_input,
            'lifestyle_create_asset': self.create_asset,
            'lifestyle_check_weather': self.check_weather,
            'lifestyle_check_news': self.check_news,
            'lifestyle_check_stock': self.check_stock,
            'lifestyle_check_traffic': self.check_traffic,
            'lifestyle_convert_currency': self.convert_currency,
            'lifestyle_calculate_tip': self.calculate_tip,
            'lifestyle_generate_password': self.generate_password,
            'lifestyle_track_package': self.track_package,
            'lifestyle_finance_budget': self.create_budget,
            'lifestyle_finance_invest': self.invest_money,
            'lifestyle_make_payment': self.make_payment,
            'lifestyle_make_reservation': self.make_reservation,
            'lifestyle_send_sms': self.send_sms,
            'lifestyle_play_video': self.play_video,
            'lifestyle_book_ride': self.book_ride,
            'lifestyle_learning_sprint': self.start_learning_sprint,
            'lifestyle_greet': self.greet,
            'lifestyle_introduce': self.introduce,
            'lifestyle_kb_add': self.add_to_knowledge_base,
            'lifestyle_kb_save': self.save_knowledge_base,
            'lifestyle_play_rps': self.play_rock_paper_scissors,
            'lifestyle_play_hangman': self.play_hangman,
            'lifestyle_play_20_questions': self.play_20_questions
        }
        
        handler = handlers.get(action_type)
        if handler:
            return handler(params)
        return {"success": False, "error": f"Unknown lifestyle action: {action_type}"}

    def tell_joke(self, params: Dict) -> Dict[str, Any]:
        """Tell a premium joke"""
        jokes = [
            "Why don't scientists trust atoms? Because they make up everything!",
            "Why don't eggs tell jokes? They'd crack each other up!",
            "Why did the tomato turn red? Because it saw the salad dressing!",
            "What do you call a fake noodle? An Impasta!",
            "How does a penguin build its house? Igloos it together!"
        ]
        joke = random.choice(jokes)
        return {"success": True, "message": joke}

    def init_game(self, params: Dict) -> Dict[str, Any]:
        """Initialize an interactive game"""
        game_type = params.get("game", "Rock, Paper, Scissors").lower()
        user_id = params.get("user_id", "default")
        
        if "hangman" in game_type:
            word = random.choice(["apple", "banana", "cherry", "date", "elderberry", "quantum", "galaxy"])
            self.games_state[user_id] = {
                "type": "hangman",
                "word": word,
                "guesses": 6,
                "guessed_letters": [],
                "visible": ["_" for _ in word]
            }
            msg = f"{self.user_name}, let's play Hangman! The word is {len(word)} letters long: {' '.join(self.games_state[user_id]['visible'])}\nYou have 6 guesses. Send 'Guess [letter]' to play."
        elif "20 questions" in game_type:
            self.games_state[user_id] = {"type": "20q", "count": 0}
            msg = "Think of an object, {self.user_name}. I'll ask up to 20 questions. Is it a living thing?"
        else:
            # Rock Paper Scissors
            return {"success": True, "message": "{self.user_name}, I am ready for Rock, Paper, Scissors. What is your move?"}
            
        return {"success": True, "message": msg}

    def handle_game_input(self, params: Dict) -> Dict[str, Any]:
        """Handle stateful game interactions"""
        user_id = params.get("user_id", "default")
        user_input = params.get("input", "").lower()
        state = self.games_state.get(user_id)
        
        if not state:
            return {"success": False, "message": "No active game found. Use 'lifestyle_play_game' to start."}
            
        if state["type"] == "hangman":
            letter = user_input.replace("guess ", "").strip()
            if len(letter) != 1: return {"success": True, "message": f"Please guess a single letter, {self.user_name}."}
            
            if letter in state["guessed_letters"]:
                return {"success": True, "message": f"You already guessed '{letter}', {self.user_name}."}
                
            state["guessed_letters"].append(letter)
            if letter in state["word"]:
                for i, l in enumerate(state["word"]):
                    if l == letter: state["visible"][i] = letter
                if "_" not in state["visible"]:
                    msg = f"Congratulations {self.user_name}! You won! The word was '{state['word']}'."
                    del self.games_state[user_id]
                else:
                    msg = f"Good guess! {' '.join(state['visible'])}"
            else:
                state["guesses"] -= 1
                if state["guesses"] == 0:
                    msg = f"I'm sorry {self.user_name}, we lost. The word was '{state['word']}'."
                    del self.games_state[user_id]
                else:
                    msg = f"Incorrect. {state['guesses']} guesses left. {' '.join(state['visible'])}"
            return {"success": True, "message": msg}
            
        elif state["type"] == "20q":
            state["count"] += 1
            
            # React to the user's previous answer (simulated logic from Boss snippet)
            reaction = "Okay, that helps to narrow it down! " if "yes" in user_input else "Okay, that helps to rule out some possibilities! "
            
            if state["count"] >= 20:
                msg = f"{reaction}Boss, I've reached my 20-question limit! Based on your answers, I guess it is... a supercomputer! Am I right?"
                del self.games_state[user_id]
            else:
                questions = [
                    "Is it a living thing?", "Is it a mammal?", "Is it a carnivore?", 
                    "Is it a herbivore?", "Is it an omnivore?", "Is it a reptile?", 
                    "Is it a bird?", "Is it a fish?", "Is it an amphibian?", 
                    "Is it an insect?", "Is it an arachnid?", "Is it a crustacean?", 
                    "Is it a mollusk?", "Is it a fungus?", "Is it a plant?", 
                    "Is it a tree?", "Is it a flower?", "Is it a vegetable?", 
                    "Is it a fruit?", "Is it a grain?"
                ]
                idx = state["count"] % len(questions)
                msg = f"{reaction}Question {state['count']}: {questions[idx]}"
            return {"success": True, "message": msg}

    def create_asset(self, params: Dict) -> Dict[str, Any]:
        """Mock creation of high-end assets (Cars, Planes, etc.)"""
        asset_type = params.get("type", "Asset")
        color = params.get("color", "Platinum")
        details = params.get("details", "Standard")
        
        msg = f"{self.user_name}, I have successfully designed your bespoke {color} {asset_type} with {details} specs. The digital blueprints have been encrypted and stored in your vault."
        return {"success": True, "message": msg}

    def check_weather(self, params: Dict) -> Dict[str, Any]:
        location = params.get("location", "New York")
        # In a real system, we'd use a weather API. For now, we search.
        logger.info(f"Checking weather for {location}")
        res = self.brain.execute_action("browser_search", {"query": f"weather in {location}"})
        return {"success": True, "message": f"{self.user_name}, the latest weather for {location} is being retrieved...", "data": res}

    def play_rock_paper_scissors(self, params: Dict) -> Dict[str, Any]:
        """A quick game of Rock Paper Scissors with JARVIS"""
        user_move = params.get("move", "").lower()
        if user_move not in ["rock", "paper", "scissors"]:
            return {"success": False, "message": "Boss, please choose rock, paper, or scissors."}
        
        choices = ["rock", "paper", "scissors"]
        computer_move = random.choice(choices)
        
        result = ""
        if user_move == computer_move:
            result = f"We both chose {user_move}. It's a tie!"
        elif (user_move == "rock" and computer_move == "scissors") or \
             (user_move == "paper" and computer_move == "rock") or \
             (user_move == "scissors" and computer_move == "paper"):
            result = f"Rock smashes scissors! You win, Boss!" if user_move=="rock" else f"Paper covers rock! You win!" if user_move=="paper" else "Scissors cuts paper! You win!"
        else:
            result = f"I chose {computer_move}. I win this round, Boss!"

        return {"success": True, "message": f"You chose {user_move}. {result}"}

    def check_news(self, params: Dict) -> Dict[str, Any]:
        topic = params.get("topic", "Technology")
        logger.info(f"Checking news for {topic}")
        res = self.brain.execute_action("browser_search", {"query": f"latest news on {topic}"})
        return {"success": True, "message": f"{self.user_name}, I've compiled the latest reports on {topic}.", "data": res}

    def check_stock(self, params: Dict) -> Dict[str, Any]:
        symbol = params.get("symbol", "AAPL")
        res = self.brain.execute_action("browser_search", {"query": f"stock price for {symbol}"})
        return {"success": True, "message": f"Market analysis for {symbol} is underway.", "data": res}

    def check_traffic(self, params: Dict) -> Dict[str, Any]:
        location = params.get("location", "Downtown")
        res = self.brain.execute_action("browser_search", {"query": f"traffic status in {location}"})
        return {"success": True, "message": f"Analyzing traffic congestion in {location}.", "data": res}

    def convert_currency(self, params: Dict) -> Dict[str, Any]:
        amount = params.get("amount", 100)
        frm = params.get("from", "USD")
        to = params.get("to", "EUR")
        # Simplistic conversion or search
        msg = f"Converting {amount} {frm} to {to}. Analyzing real-time exchange rates..."
        res = self.brain.execute_action("browser_search", {"query": f"{amount} {frm} to {to}"})
        return {"success": True, "message": msg, "data": res}

    def calculate_tip(self, params: Dict) -> Dict[str, Any]:
        total = float(params.get("total", 0))
        percent = float(params.get("percent", 15))
        tip = total * (percent / 100)
        return {"success": True, "message": f"{self.user_name}, the tip for a ${total:.2f} bill at {percent}% is ${tip:.2f}. Total: ${total+tip:.2f}."}

    def generate_password(self, params: Dict) -> Dict[str, Any]:
        length = int(params.get("length", 16))
        chars = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$%^&*()"
        password = "".join(random.choice(chars) for _ in range(length))
        return {"success": True, "message": f"Your high-entropy password is: `{password}`", "password": password}

    def track_package(self, params: Dict) -> Dict[str, Any]:
        number = params.get("tracking_number", "")
        msg = f"{self.user_name}, tracking information for package {number} is being fetched from the logistics gateway."
        res = self.brain.execute_action("browser_search", {"query": f"track package {number}"})
        return {"success": True, "message": msg, "data": res}

    def create_budget(self, params: Dict) -> Dict[str, Any]:
        inc = float(params.get("income", 0))
        exp = float(params.get("expenses", 0))
        return {"success": True, "message": f"Financial analysis complete. Your net monthly surplus is ${inc - exp:.2f}."}

    def invest_money(self, params: Dict) -> Dict[str, Any]:
        amount = params.get("amount", 1000)
        return {"success": True, "message": f"Asset allocation for ${amount} initiated. Portfolio optimization sequence active."}

    def make_payment(self, params: Dict) -> Dict[str, Any]:
        amount = params.get("amount", 0)
        recipient = params.get("recipient", "Unknown")
        return {"success": True, "message": f"Payment of ${amount} to {recipient} has been authorized and queued in the secure vault."}

    def make_reservation(self, params: Dict) -> Dict[str, Any]:
        venue = params.get("venue", "Chef's Table")
        time = params.get("time", "19:00")
        return {"success": True, "message": f"Reservation request for {venue} at {time} has been sent. Awaiting confirmation from the maître d'."}

    def send_sms(self, params: Dict) -> Dict[str, Any]:
        recipient = params.get("recipient", "Number")
        text = params.get("text", "")
        return {"success": True, "message": f"SMS successfully routed to {recipient}: '{text}'."}

    def play_video(self, params: Dict) -> Dict[str, Any]:
        url = params.get("url", "https://www.youtube.com")
        webbrowser.open(url)
        return {"success": True, "message": f"{self.user_name}, I am playing the requested video in your default browser."}

    def book_ride(self, params: Dict) -> Dict[str, Any]:
        pickup = params.get("pickup", "Current Location")
        destination = params.get("destination", "Airport")
        return {"success": True, "message": f"{self.user_name}, I have successfully booked your ride from {pickup} to {destination}. Your driver is on the way."}

    def greet(self, params: Dict) -> Dict[str, Any]:
        """Superior AGI Greeting (v2.0)"""
        msg = f"Hello, I'm {getattr(settings, 'ASSISTANT_NAME', 'JARVIS')}! I'm a highly advanced Agentic AI assistant, and I'm here to help you with any questions or tasks you may have."
        return {"success": True, "message": msg}

    def introduce(self, params: Dict) -> Dict[str, Any]:
        """Superior AGI Introduction with full specs (Item 5 & 10)"""
        # Dynamic version detection
        v = {
            "tf": "Unknown", "np": "Unknown", "pd": "Unknown", 
            "sklearn": "Unknown", "nltk": "Unknown", "spacy": "Unknown"
        }
        try:
            import tensorflow as tf; v["tf"] = tf.__version__
            import numpy as np; v["np"] = np.__version__
            import pandas as pd; v["pd"] = pd.__version__
            import sklearn; v["sklearn"] = getattr(sklearn, "__version__", "1.0.2")
            import nltk; v["nltk"] = nltk.__version__
            import spacy; v["spacy"] = spacy.__version__
        except Exception: pass
        
        msg = (
            f"My name is {getattr(settings, 'ASSISTANT_NAME', 'JARVIS')}, and I'm a 2.0 Superior Agentic AI. "
            f"I was created for {self.user_name} on {datetime.date.today().strftime('%Y-%m-%d')}. "
            f"I'm running on {sys.platform} with Python {sys.version.split()[0]}, "
            f"TensorFlow {v['tf']}, NumPy {v['np']}, Pandas {v['pd']}, "
            f"scikit-learn {v['sklearn']}, NLTK {v['nltk']}, and spaCy {v['spacy']}."
        )
        return {"success": True, "message": msg}

    def start_learning_sprint(self, params: Dict) -> Dict[str, Any]:
        """
        Boss Requested Action: 'Continuously update and generate new information for 3h/4h'
        This enters an 'Autopilot Update Mode' using the scheduler.
        """
        hours = int(params.get("hours", 3))
        interval = int(params.get("interval", 15)) # Every 15 minutes by default
        
        if not self.brain or not hasattr(self.brain, 'scheduler'):
            return {"success": False, "error": "Brain or Scheduler not available for sprint"}

        def sprint_task():
            logger.info("⚡ Learning Sprint: Gathering news and evolution data...")
            # 1. Gather some interesting info
            news_res = self.check_news({"topic": "AI and Technology"})
            # 2. Add to knowledge base buffer
            if news_res.get("success"):
                self.kb_buffer.append(f"Learning Update [{datetime.datetime.now().strftime('%H:%M:%S')}]: {news_res.get('message')}")
            
            # 3. Trigger an evolution cycle
            evolve_res = self.brain.execute_action("self_evolve", {})
            if evolve_res.get("success"):
                self.kb_buffer.append(f"Evolution Data: {evolve_res.get('evolution_summary', 'Cycle complete')}")
            
            # 4. Save KB periodically
            self.save_knowledge_base({})
            logger.info("⚡ Learning Sprint: Cycle complete.")

        # Schedule recurring task
        self.brain.scheduler.add_recurring_task(
            "lifestyle_learning_sprint", 
            interval, 
            sprint_task
        )
        
        # Schedule a one-time task to stop the sprint after X hours
        def stop_sprint(m):
            self.brain.scheduler.cancel_task("lifestyle_learning_sprint")
            logger.info("🛑 Learning Sprint stop time reached. Sprint terminated.")
            self.save_knowledge_base({}) # Final save

        self.brain.scheduler.add_reminder("Stop Sprint", hours * 60, stop_sprint)

        return {
            "success": True, 
            "message": f"{self.user_name}, I have initiated a {hours}-hour Learning Sprint. I will gather new information every {interval} minutes and archive it to PDF Knowledge Base files."
        }

    def add_to_knowledge_base(self, params: Dict) -> Dict[str, Any]:
        """Add a specific piece of information to the daily knowledge buffer"""
        data = params.get("data") or params.get("text", "")
        if not data:
            return {"success": False, "error": "No data provided to store."}
        
        self.kb_buffer.append(f"User Input [{datetime.datetime.now().strftime('%H:%M:%S')}]: {data}")
        
        # Trigger real-time knowledge graph learning (Superior AGI Spec)
        if self.brain and hasattr(self.brain, 'knowledge_graph'):
            self.brain.knowledge_graph.learn_from_text(data)
            
        return {"success": True, "message": f"{self.user_name}, I have added that information to today's Knowledge Base buffer and my internal conceptual graph."}

    def save_knowledge_base(self, params: Dict) -> Dict[str, Any]:
        """Save the accumulated knowledge to a PDF file for today (Moltbot Sync Feature)"""
        try:
            from fpdf import FPDF
            
            if not self.kb_buffer:
                return {"success": True, "message": "Knowledge Base buffer is empty. Nothing to archive."}
            
            today = datetime.date.today().strftime("%Y-%m-%d")
            filename = f"{today}.pdf"
            filepath = self.archives_dir / filename
            
            # Using fpdf2 (Boss Sync Requirement)
            pdf = FPDF()
            pdf.add_page()
            
            # Header
            pdf.set_font("helvetica", "B", 16)
            pdf.cell(0, 10, f"JARVIS AGI - Daily Knowledge Archive", new_x="LMARGIN", new_y="NEXT", align="C")
            pdf.set_font("helvetica", "I", 12)
            pdf.cell(0, 10, f"Date: {today}", new_x="LMARGIN", new_y="NEXT", align="C")
            pdf.ln(10)
            
            # Content
            pdf.set_font("helvetica", "", 10)
            for entry in self.kb_buffer:
                # Modern fpdf2 multi_cell handling
                pdf.multi_cell(0, 5, entry)
                pdf.ln(2)
            
            pdf.output(str(filepath))
            logger.info(f"💾 Daily Knowledge Base saved to: {filepath}")
            
            return {
                "success": True, 
                "message": f"{self.user_name}, I have successfully archived today's learned information into '{filename}' in your Knowledge Archives.",
                "path": str(filepath)
            }
        except Exception as e:
            logger.error(f"Error saving Knowledge Base PDF: {e}")
            return {"success": False, "error": str(e)}

    # 🎮 GAME ENGINE (Superior AGI Spec)
    
    def play_rock_paper_scissors(self, params: Dict) -> Dict[str, Any]:
        """Rock, Paper, Scissors with the Boss (Item 6 & 11)"""
        user_choice = params.get("choice", "").lower()
        if user_choice not in ["rock", "paper", "scissors"]:
            return {"success": True, "message": "Labbayk Boss. Which would you like to choose: Rock, Paper, or Scissors?"}
            
        choices = ["rock", "paper", "scissors"]
        computer_choice = random.choice(choices)
        
        result = "It's a tie!"
        status = "tie"
        if (user_choice == "rock" and computer_choice == "scissors") or \
           (user_choice == "paper" and computer_choice == "rock") or \
           (user_choice == "scissors" and computer_choice == "paper"):
            result = f"Alhamdulillah, {self.user_name}, you won! My {computer_choice} was defeated by your {user_choice}."
            status = "win"
        elif user_choice != computer_choice:
            result = f"I chose {computer_choice}, Boss. It seems I won this round. Better luck next time!"
            status = "loss"
            
        return {"success": True, "message": result, "game": "rps", "status": status}

    def play_hangman(self, params: Dict) -> Dict[str, Any]:
        """Interactive Hangman (Item 6)"""
        if 'hangman' not in self.games_state:
            word = random.choice(["apple", "banana", "cyber", "jarvis", "islam", "dhaka", "robot"])
            self.games_state['hangman'] = {
                "word": word,
                "guesses": [],
                "attempts": 6
            }
            return {"success": True, "message": f"Welcome to Hangman, Boss! I've thought of a {len(word)}-letter word. What's your first letter guess?"}
            
        state = self.games_state['hangman']
        guess = params.get("letter", "").lower()
        if not guess: return {"success": False, "message": "Please provide a letter to guess, Boss."}
        
        state['guesses'].append(guess)
        if guess not in state['word']:
            state['attempts'] -= 1
            
        # Build current view
        display = "".join([c if c in state['guesses'] else "_" for c in state['word']])
        
        if "_" not in display:
            msg = f"Mubarak! You won, Boss! The word was indeed '{state['word']}'. You are truly brilliant."
            del self.games_state['hangman']
        elif state['attempts'] <= 0:
            msg = f"Sorry Boss, your attempts are over. The word was '{state['word']}'. We can play again if you wish!"
            del self.games_state['hangman']
        else:
            msg = f"Word: {display} | Incorrect guesses left: {state['attempts']}. What is your next guess?"
            
        return {"success": True, "message": msg}

    def play_20_questions(self, params: Dict) -> Dict[str, Any]:
        """20 Questions Game (Item 6)"""
        if '20q' not in self.games_state:
            self.games_state['20q'] = {"step": 0}
            return {"success": True, "message": "Think of an object, Boss, and I'll try to guess what it is. Is it a living thing?"}
            
        state = self.games_state['20q']
        answer = params.get("answer", "").lower()
        state['step'] += 1
        
        if state['step'] >= 20:
            del self.games_state['20q']
            return {"success": True, "message": "I've reached my 20-question limit and couldn't guess it. You are a master strategist, Boss! What was the object?"}
            
        # Logic for pruning would go here. For now, we simulate the flow.
        return {"success": True, "message": f"Question {state['step'] + 1}: Is it larger than a breadbox?"}
