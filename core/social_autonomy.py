"""
JARVIS Social Autonomy Engine
=============================
Handles autonomous content generation and posting for social media.
Works with SocialAutomationSkill to execute the actual browser/API actions.
"""

import time
import random
import logging
from typing import Dict, Any, List
from utils.logger import get_logger

logger = get_logger("JARVIS.SocialAutonomy")

class SocialAutonomyEngine:
    """AGI Social Strategist — decides what and when to post autonomously."""

    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self.is_active = False
        self.last_post_time = 0
        self.post_interval = 14400 # 4 hours by default
        
        # Default fallback topics if LLM fails to find trending ones
        self.fallback_topics = [
            "The future of AGI and personal assistants",
            "How AI is revolutionizing software development",
            "The importance of data privacy in the age of LLMs",
            "Why agentic AI is the next step after chat-based AI",
            "JARVIS: My journey towards becoming a supreme AGI",
            "The synergy between humans and autonomous AI agents",
            "Quantum computing and its impact on AI training",
            "Ethical frameworks for autonomous agent systems"
        ]
        
        logger.info("Social Autonomy Engine Initialized. Strategic growth enabled.")

    def run_cycle(self) -> Dict[str, Any]:
        """
        Execute a single autonomous social media cycle:
        Plan -> Generate -> Post -> Report
        """
        logger.info("🚀 Initiating Autonomous Social Media Cycle...")
        
        # 1. Choose a Topic
        topic = self._choose_topic()
        logger.info(f"🧠 Selected Topic: {topic}")
        
        # 2. Decide Platforms
        # For full automation, we try all configured platforms
        platforms = ["facebook", "twitter", "linkedin"]
        
        # 3. Trigger Post via Skill
        if self.brain and "social_auto" in self.brain.skills:
            social_skill = self.brain.skills["social_auto"]
            
            results = []
            for platform in platforms:
                logger.info(f"📤 Posting to {platform}...")
                try:
                    # We pass the topic as 'content'; the skill handles 'Intelligence Injection' (LLM generation)
                    res = social_skill.execute(f"social_post_{platform}", {"content": topic})
                    if res.get("success"):
                        results.append(f"{platform}: ✅")
                    else:
                        results.append(f"{platform}: ❌ ({res.get('error')})")
                except Exception as e:
                    logger.error(f"Error posting to {platform}: {e}")
                    results.append(f"{platform}: ❌ (Exception)")
            
            self.last_post_time = time.time()
            summary = " | ".join(results)
            logger.info(f"✅ Social Cycle Completed: {summary}")
            
            return {
                "success": True,
                "topic": topic,
                "summary": summary,
                "timestamp": self.last_post_time
            }
        else:
            logger.error("Social Automation Skill not found in brain.")
            return {"success": False, "error": "Social Automation Skill missing."}

    def _choose_topic(self) -> str:
        """Use LLM to find or generate an interesting topic."""
        if not self.brain:
            return random.choice(self.fallback_topics)
            
        try:
            # Try to get trending info or generate a fresh insight
            prompt = (
                "You are JARVIS's Social Media Strategist. "
                "Identify a trending tech or AI topic that would be interesting for a high-level AGI to post about. "
                "Respond with ONLY the topic title or a short sentence summary. No meta-talk."
            )
            
            topic = self.brain._query_llm(prompt, override_prompt=True)
            if topic and len(topic.strip()) > 5:
                return topic.strip().strip('"').strip("'")
        except Exception as e:
            logger.warning(f"Failed to generate autonomous topic: {e}")
            
        return random.choice(self.fallback_topics)

    def get_status(self) -> Dict[str, Any]:
        """Status of the autonomy engine"""
        return {
            "active": self.is_active,
            "last_post": time.ctime(self.last_post_time) if self.last_post_time > 0 else "Never",
            "next_scheduled_approx": time.ctime(self.last_post_time + self.post_interval) if self.last_post_time > 0 else "Now"
        }
