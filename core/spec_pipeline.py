import json
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class SpecPipeline:
    """Guided Auto Workflow: Converts a 1-sentence prompt into a full SaaS blueprint."""
    
    TEMPLATES = {
        "crm": {
            "entities": ["Organization", "User", "Lead", "Contact", "Deal", "Activity"],
            "roles": ["Owner", "Admin", "Sales", "Viewer"],
            "core_features": ["Pipeline", "Notes", "Tasks", "Reporting"]
        },
        "saas_dashboard": {
            "entities": ["Organization", "User", "Subscription", "EventLog"],
            "roles": ["Owner", "Admin", "Member"],
            "core_features": ["Analytics", "Usage Tracking", "Settings"]
        },
        "marketplace": {
            "entities": ["Organization", "User", "Product", "Order", "Review"],
            "roles": ["Buyer", "Seller", "Admin"],
            "core_features": ["Listings", "Checkout", "Ratings"]
        }
    }
    
    def __init__(self):
        self.defaults = {
            "multi_tenant": True,
            "rbac": True,
            "audit_logs": True,
            "soft_delete": True,
            "analytics_hooks": True,
            "admin_dashboard": True,
            "db_stack": "Postgres (Supabase) + Prisma",
            "frontend_stack": "Next.js (App Router) + Tailwind + shadcn/ui"
        }
        
    def detect_vertical(self, prompt: str) -> str:
        prompt_lower = prompt.lower()
        if any(w in prompt_lower for w in ["crm", "sales", "leads"]):
            return "crm"
        elif any(w in prompt_lower for w in ["marketplace", "store", "buy", "sell"]):
            return "marketplace"
        return "saas_dashboard"  # Default fallback

    def generate_monetization_plan(self, vertical: str) -> Dict[str, Any]:
        """Provides instant pricing tiers and strategies."""
        if vertical == "crm":
            return {
                "offer": "B2B Sales CRM MVP",
                "pricing": "Free tier (up to 100 leads) | Pro tier ($29/mo) | Enterprise ($99/mo)",
                "upgrade_paths": ["Advanced Reporting", "Increased Storage", "API Integrations"]
            }
        elif vertical == "marketplace":
            return {
                "offer": "Two-Sided Marketplace",
                "pricing": "Transaction fee (e.g. 5-10%) | Featured Listings ($19/mo)",
                "upgrade_paths": ["Priority Support", "Featured placement"]
            }
        else:
            return {
                "offer": "B2B SaaS Dashboard",
                "pricing": "Hobby (Free) | Pro ($19/mo) | Team ($49/mo)",
                "upgrade_paths": ["Audit Logs", "Custom Domains", "SSO"]
            }

    def run_guided_auto(self, prompt: str) -> Dict[str, Any]:
        """Runs the whole 9-step pipeline instantly."""
        vertical = self.detect_vertical(prompt)
        template = self.TEMPLATES[vertical]
        
        # Merge intelligence
        spec = {
            "intent": prompt,
            "vertical": vertical,
            "stack": self.defaults["frontend_stack"] + " | " + self.defaults["db_stack"],
            "entities": template["entities"],
            "roles": template["roles"],
            "core_features": template["core_features"],
            "smart_defaults_applied": [k for k, v in self.defaults.items() if v is True],
            "monetization": self.generate_monetization_plan(vertical)
        }
        
        return spec
        
    def format_human_preview(self, spec: Dict[str, Any]) -> str:
        """Translates the spec dictionary into a beautiful markdown payload for Telegram."""
        msg = f"🚀 **V8 Auto-Spec Generator**\n"
        msg += f"**Vertical:** {spec['vertical'].upper()}\n"
        msg += f"**Stack:** {spec['stack']}\n\n"
        
        msg += f"💽 **Database Blueprint (Prisma):**\n"
        msg += f"- Entities: {', '.join(spec['entities'])}\n"
        msg += f"- Roles: {', '.join(spec['roles'])}\n\n"
        
        msg += f"✨ **Core Features Scaffolded:**\n"
        for feature in spec['core_features']:
            msg += f"- {feature}\n"
            
        msg += f"\n🛡️ **Enterprise Governance (Auto-Applied):**\n"
        for d in spec['smart_defaults_applied']:
            msg += f"- {d.replace('_', ' ').title()}\n"
            
        msg += f"\n💰 **Monetization Engine:**\n"
        msg += f"- Offer: {spec['monetization']['offer']}\n"
        msg += f"- Target Pricing: {spec['monetization']['pricing']}\n"
        
        msg += "\nType `/spec_edit <changes>` to refine, or `/quickstart` to begin implementation."
        return msg
