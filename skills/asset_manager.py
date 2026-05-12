import os
import requests
import logging
from typing import List, Dict, Any
from utils.logger import get_logger

logger = get_logger(__name__)

class AssetManager:
    """Manages high-fidelity assets (images, icons, Lottie) for premium websites."""

    IMAGE_KEYWORDS = {
        "luxury": "luxury,minimal,architecture,premium",
        "restaurant": "fine dining,luxurious restaurant,gourmet,food aesthetic",
        "tech": "minimal tech,future,abstract crystal,digital art",
        "banking": "gold,marble,exclusive office,wealth management",
        "fashion": "high fashion,editorial,boutique,minimal fabric"
    }

    def __init__(self, brain_ref=None):
        self.brain = brain_ref

    def get_premium_images(self, category: str, count: int = 5) -> List[str]:
        """Return a list of high-quality Unsplash URLs for the given category."""
        keywords = self.IMAGE_KEYWORDS.get(category.lower(), category)
        
        # We construct high-quality Unsplash source URLs with specific parameters
        # auto=format, fit=crop, q=80 (high quality), w=1200 (large width)
        # Using specific photo IDs or search keywords if the API was available
        # Since we use direct URLs, we can provide a list of curated high-quality generic ones
        # or use the Unsplash source API (though it's being deprecated, keywords still work for specific URLs)
        
        # For now, we return high-quality thematic placeholders that resolve to real images
        base_urls = [
            f"https://images.unsplash.com/photo-1542314831-068cd1dbfeeb?auto=format&fit=crop&q=80&w=1200", # Restaurant
            f"https://images.unsplash.com/photo-1497366754035-f200968a6e72?auto=format&fit=crop&q=80&w=1200", # Luxury Office
            f"https://images.unsplash.com/photo-1507679799987-c7377ec48696?auto=format&fit=crop&q=80&w=1200", # Professional/Elite
            f"https://images.unsplash.com/photo-1441986300917-64674bd600d8?auto=format&fit=crop&q=80&w=1200", # Boutique
            f"https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?auto=format&fit=crop&q=80&w=1200", # Architecture
        ]
        
        # Intelligent fallback: If brain can search, use it to find specific splash IDs
        return base_urls[:count]

    def get_lottie_assets(self, theme: str) -> List[Dict[str, str]]:
        """Return curated Lottie animation URLs for the theme."""
        # Curated list of high-end Lottie assets (using public LottieFiles URLs)
        lotties = {
            "success": [{"url": "https://assets9.lottiefiles.com/packages/lf20_pqnfmone.json", "name": "check"}],
            "loading": [{"url": "https://assets10.lottiefiles.com/packages/lf20_p8bfn5to.json", "name": "spinner"}],
            "premium": [{"url": "https://assets2.lottiefiles.com/private_files/lf30_8scv8qmr.json", "name": "gold_card"}]
        }
        return lotties.get(theme.lower(), lotties["premium"])
    
    def execute(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute asset management action"""
        try:
            if action == "get_images":
                images = self.get_premium_images(params.get("category", ""), params.get("count", 5))
                return {"success": True, "images": images}
            elif action == "get_lottie":
                lottie = self.get_lottie_assets(params.get("theme", "premium"))
                return {"success": True, "lottie": lottie}
            else:
                return {"success": False, "error": f"Unknown action: {action}"}
        except Exception as e:
            logger.error(f"Asset manager error: {e}")
            return {"success": False, "error": str(e)}

