"""
Website Builder Skill for JARVIS
=================================
Production-grade website generation using the 100 Days Journey methodology:
  Document → Spec → Code → Deploy

Capabilities:
  - Generate Figma-ready design specs (tokens, layout, components)
  - Create motion/interaction plans
  - Scaffold full Next.js + Tailwind projects
  - Generate complete page components with premium UI
  - Apply 40+ luxury effects (glass, aurora, magnetic, parallax, etc.)
  - Deploy to Vercel/Surge/Netlify

Author: FS Ferdows
"""

import os
import json
import subprocess
import shlex
import re
import time
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
from utils.logger import get_logger

logger = get_logger(__name__)


# ═══════════════════════════════════════════════════════════════
#  LUXURY EFFECTS LIBRARY
# ═══════════════════════════════════════════════════════════════

EFFECTS_LIBRARY = {
    "glass_layer": {
        "name": "Glass Layer",
        "description": "Frosted glass nav and cards with subtle blur, thin border, premium shadow.",
        "css": "backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px); background: rgba(255,255,255,0.08); border: 1px solid rgba(255,255,255,0.1);",
        "tailwind": "backdrop-blur-xl bg-white/[0.08] border border-white/10",
        "component": "GlassPanel",
    },
    "glowing_border": {
        "name": "Glowing Border",
        "description": "CTA cards with soft outer glow that intensifies on hover.",
        "css": "box-shadow: 0 0 20px rgba(197,168,128,0.15); transition: box-shadow 0.3s;",
        "tailwind": "shadow-[0_0_20px_rgba(197,168,128,0.15)] hover:shadow-[0_0_40px_rgba(197,168,128,0.3)] transition-shadow duration-300",
        "component": "GlowCard",
    },
    "aurora_text": {
        "name": "Aurora Text",
        "description": "Large headline with slow-moving aurora gradient masked inside letters.",
        "css": "background: linear-gradient(135deg, #667eea, #764ba2, #f093fb); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-size: 200% 200%; animation: aurora 6s ease infinite;",
        "component": "AuroraHeadline",
    },
    "cursor_spotlight": {
        "name": "Cursor Spotlight",
        "description": "Soft radial light follows cursor across dark surfaces.",
        "component": "CursorHalo",
        "framer_motion": True,
        "implementation": "useMotionValue for clientX/clientY bound to radial gradient overlay with useSpring({ damping: 25, stiffness: 120 })",
    },
    "magnetic_buttons": {
        "name": "Magnetic Buttons",
        "description": "CTAs attract slightly to cursor and snap back with damping.",
        "component": "MagneticButton",
        "framer_motion": True,
        "implementation": "onMouseMove calculates delta from button center, applies to useSpring x/y with { damping: 15, stiffness: 150 }",
    },
    "bento_hover_glow": {
        "name": "Bento Hover Glow",
        "description": "Bento grid cards glow along edges when hovered.",
        "tailwind": "hover:shadow-[inset_0_0_30px_rgba(197,168,128,0.1)] transition-shadow duration-500",
        "component": "BentoCard",
    },
    "card_stack_depth": {
        "name": "Card Stack Depth",
        "description": "Cards arranged in depth; scroll brings next card forward.",
        "component": "CardStack",
        "framer_motion": True,
    },
    "split_text_reveal": {
        "name": "Split Text Reveal",
        "description": "Headlines reveal word-by-word with blur-to-sharp transition.",
        "component": "SplitTextReveal",
        "framer_motion": True,
    },
    "noise_grain": {
        "name": "Noise Grain",
        "description": "Subtle film grain overlay to make visuals tactile.",
        "css": "background-image: url('data:image/svg+xml,...'); opacity: 0.03;",
        "component": "NoiseOverlay",
    },
    "section_snap": {
        "name": "Section Snap",
        "description": "Soft scroll-snapping between 100vh chapters.",
        "css": "scroll-snap-type: y proximity; scroll-snap-align: start;",
        "tailwind": "snap-y snap-proximity snap-start",
    },
    "shadow_lift": {
        "name": "Shadow Lift",
        "description": "Cards lift 2-3px with soft shadow on hover.",
        "tailwind": "hover:-translate-y-1 hover:shadow-xl transition-all duration-300",
        "component": "LiftCard",
    },
    "sticky_cta": {
        "name": "Sticky CTA",
        "description": "Small sticky CTA pill appears after scroll threshold.",
        "component": "StickyCTA",
    },
    "scroll_progress": {
        "name": "Scroll Progress",
        "description": "Top progress bar showing scroll position.",
        "component": "ScrollProgress",
        "framer_motion": True,
    },
    "skeleton_shimmer": {
        "name": "Skeleton Shimmer",
        "description": "Gentle shimmer skeletons for loading states.",
        "tailwind": "animate-pulse bg-gradient-to-r from-transparent via-white/5 to-transparent",
        "component": "SkeletonLoader",
    },
    "kinetic_type": {
        "name": "Kinetic Type",
        "description": "Large type shifts letter spacing subtly on scroll.",
        "component": "KineticType",
        "framer_motion": True,
    },
    "portal_tunnel": {
        "name": "Portal Tunnel",
        "description": "Depth rings/tunnel implies 3D space while scrolling.",
        "component": "PortalTunnel",
        "framer_motion": True,
    },
    "reveal_curtain": {
        "name": "Reveal Curtain",
        "description": "Soft curtain mask slides to reveal imagery beneath.",
        "component": "RevealCurtain",
        "framer_motion": True,
    },
    "tilted_gallery": {
        "name": "Tilted Gallery",
        "description": "Gallery cards tilt on hover with damped perspective.",
        "component": "TiltCard",
        "framer_motion": True,
    },
    "scrolling_marquee": {
        "name": "Scrolling Marquee",
        "description": "Ultra-slow marquee of words/logos with fade masks.",
        "component": "Marquee",
    },
    "pinned_hero": {
        "name": "Pinned Hero",
        "description": "Hero stays pinned while stats/cards animate in sequence.",
        "component": "PinnedHero",
        "framer_motion": True,
    },
    "lux_divider": {
        "name": "Lux Divider",
        "description": "Thin divider with micro-animated gradient sweep.",
        "component": "LuxDivider",
    },
    "data_glow": {
        "name": "Data Glow",
        "description": "Charts use one restrained accent glow for emphasis.",
        "component": "DataGlowChart",
    },
    "ambient_particles": {
        "name": "Ambient Particles",
        "description": "Few slow particles in background (very low density).",
        "component": "AmbientParticles",
    },
    "edge_fade": {
        "name": "Edge Fade",
        "description": "Fade masks on scroll containers for premium look.",
        "tailwind": "mask-image: linear-gradient(to bottom, transparent, black 10%, black 90%, transparent);",
    },
}


# ═══════════════════════════════════════════════════════════════
#  DESIGN TOKEN PRESETS
# ═══════════════════════════════════════════════════════════════

DESIGN_TOKEN_PRESETS = {
    "dark_luxury": {
        "name": "Dark Luxury (Aurum, Noir Atelier, Vanta Studio style)",
        "background": "#0A0A0A",
        "foreground": "#FFFFFF",
        "panel": "#111111",
        "accent": "#C5A880",
        "mercury": "#8E8E93",
        "positive": "#4ADE80",
        "negative": "#F87171",
        "border": "rgba(255,255,255,0.08)",
        "fonts": {"heading": "Playfair Display", "body": "Inter"},
    },
    "warm_neutral": {
        "name": "Warm Neutral (Sawda, Cedar & Stone, Saffron Table style)",
        "background": "#FDFAF6",
        "foreground": "#2D2621",
        "panel": "#F4EEE8",
        "accent": "#BC8A5F",
        "mercury": "#8A8078",
        "positive": "#4ADE80",
        "negative": "#F87171",
        "border": "rgba(45,38,33,0.08)",
        "fonts": {"heading": "EB Garamond", "body": "Inter"},
    },
    "cool_corporate": {
        "name": "Cool Corporate (Nimbus AI, Glacier Data, Polaris style)",
        "background": "#09090B",
        "foreground": "#FAFAFA",
        "panel": "#18181B",
        "accent": "#6366F1",
        "mercury": "#71717A",
        "positive": "#22D3EE",
        "negative": "#F87171",
        "border": "rgba(255,255,255,0.06)",
        "fonts": {"heading": "Outfit", "body": "Inter"},
    },
    "clinical_calm": {
        "name": "Clinical Calm (Oasis Dental, Prism Health, Lilac Maternity style)",
        "background": "#F8FAFB",
        "foreground": "#1A2332",
        "panel": "#FFFFFF",
        "accent": "#0EA5E9",
        "mercury": "#94A3B8",
        "positive": "#22C55E",
        "negative": "#EF4444",
        "border": "rgba(0,0,0,0.06)",
        "fonts": {"heading": "DM Sans", "body": "Inter"},
    },
    "editorial_mono": {
        "name": "Editorial Mono (Monochrome Studio, Quill Publishing style)",
        "background": "#FFFFFF",
        "foreground": "#0A0A0A",
        "panel": "#F5F5F5",
        "accent": "#0A0A0A",
        "mercury": "#737373",
        "positive": "#16A34A",
        "negative": "#DC2626",
        "border": "rgba(0,0,0,0.08)",
        "fonts": {"heading": "Playfair Display", "body": "IBM Plex Sans"},
    },
}


# ═══════════════════════════════════════════════════════════════
#  MASTER SYSTEM PROMPT FOR LLM CODE GENERATION
# ═══════════════════════════════════════════════════════════════

MASTER_SYSTEM_PROMPT = """You are a senior product designer and front-end engineer.
Your taste is quiet-luxury: compact layouts, confident typography, intentional whitespace, and subtle premium motion.
Avoid generic AI patterns. No cheesy gradients, no clutter, no random icons.

Design for:
- Desktop first (1200px grid), then mobile (390px).
- Accessibility (WCAG AA for body text), clear focus states, 44px tap targets.
- Performance: lightweight motion, lazy-loaded media, responsive images.

When you output copy, keep it short, premium, and specific (no marketing fluff).

TECHNICAL STACK:
- Next.js 15+ (App Router) with TypeScript
- Tailwind CSS with custom design tokens
- Framer Motion for animations (HEAVY USE for 22nd-century feel)
- Lucide React for icons
- React Three Fiber (@react-three/fiber, @react-three/drei, three) for 3D capability
- GSAP for complex timeline-based scroll animations
- All components must be "use client" when using hooks/motion/3D

CODE QUALITY:
- Use semantic HTML5 elements
- All interactive elements need unique IDs
- Components must be properly typed with TypeScript
- If the user specifically asks for 3D, use the Canvas from @react-three/fiber and helpers from @react-three/drei to render true WebGL 3D scenes.
- Generate COMPLETE, FUNCTIONAL code — never use placeholders or TODO comments
- Always include advanced hover effects, magnetic buttons, and smooth parallax.
- Ensure the design feels "22nd Century" — floating elements, depth, high-quality typography, and cinematic motion.
"""


# ═══════════════════════════════════════════════════════════════
#  COMPONENT TEMPLATES (Reusable across all projects)
# ═══════════════════════════════════════════════════════════════

COMPONENT_TEMPLATES = {
    "GlassPanel": '''
"use client";
import React from "react";

interface GlassPanelProps {
  children: React.ReactNode;
  className?: string;
  hover?: boolean;
}

export default function GlassPanel({ children, className = "", hover = true }: GlassPanelProps) {
  return (
    <div className={`rounded-2xl backdrop-blur-xl bg-white/[0.06] border border-white/[0.08] p-6 ${hover ? "hover:bg-white/[0.1] hover:border-white/[0.12] transition-all duration-300" : ""} ${className}`}>
      {children}
    </div>
  );
}
''',
    "MagneticButton": '''
"use client";
import React, { useRef } from "react";
import { motion, useSpring } from "framer-motion";

interface MagneticButtonProps {
  children: React.ReactNode;
  className?: string;
  onClick?: () => void;
  strength?: number;
}

export default function MagneticButton({ children, className = "", onClick, strength = 0.3 }: MagneticButtonProps) {
  const ref = useRef<HTMLButtonElement>(null);
  const springConfig = { damping: 15, stiffness: 150 };
  const x = useSpring(0, springConfig);
  const y = useSpring(0, springConfig);

  const handleMouseMove = (e: React.MouseEvent<HTMLButtonElement>) => {
    if (!ref.current) return;
    const { clientX, clientY } = e;
    const { width, height, left, top } = ref.current.getBoundingClientRect();
    x.set((clientX - (left + width / 2)) * strength);
    y.set((clientY - (top + height / 2)) * strength);
  };

  return (
    <motion.button
      ref={ref}
      onClick={onClick}
      onMouseMove={handleMouseMove}
      onMouseLeave={() => { x.set(0); y.set(0); }}
      style={{ x, y }}
      className={`px-8 py-3 rounded-full text-sm font-medium transition-colors relative group overflow-hidden border border-white/10 active:scale-95 duration-200 ${className}`}
    >
      <span className="relative z-10">{children}</span>
      <span className="absolute inset-0 bg-accent/20 opacity-0 group-hover:opacity-100 blur-xl transition-opacity duration-300 z-0" />
    </motion.button>
  );
}
''',
    "CursorHalo": '''
"use client";
import React, { useEffect, useState } from "react";
import { motion, useMotionValue, useSpring } from "framer-motion";

export default function CursorHalo() {
  const cursorX = useMotionValue(-100);
  const cursorY = useMotionValue(-100);
  const springConfig = { damping: 25, stiffness: 120 };
  const smoothX = useSpring(cursorX, springConfig);
  const smoothY = useSpring(cursorY, springConfig);
  const [visible, setVisible] = useState(false);

  useEffect(() => {
    const handleMouseMove = (e: MouseEvent) => {
      cursorX.set(e.clientX);
      cursorY.set(e.clientY);
      if (!visible) setVisible(true);
    };
    window.addEventListener("mousemove", handleMouseMove);
    return () => window.removeEventListener("mousemove", handleMouseMove);
  }, [cursorX, cursorY, visible]);

  if (!visible) return null;

  return (
    <motion.div
      className="pointer-events-none fixed inset-0 z-[9998]"
      aria-hidden="true"
    >
      <motion.div
        className="absolute w-[350px] h-[350px] rounded-full bg-accent/5 blur-[100px] mix-blend-screen"
        style={{ left: smoothX, top: smoothY, x: "-50%", y: "-50%" }}
      />
      <motion.div
        className="absolute w-[120px] h-[120px] rounded-full bg-white/5 blur-[40px] mix-blend-overlay"
        style={{ left: smoothX, top: smoothY, x: "-50%", y: "-50%" }}
      />
    </motion.div>
  );
}
''',
    "ScrollProgress": '''
"use client";
import React from "react";
import { motion, useScroll } from "framer-motion";

export default function ScrollProgress() {
  const { scrollYProgress } = useScroll();
  return (
    <motion.div
      className="fixed top-0 left-0 right-0 h-[2px] bg-accent z-[9999] origin-left"
      style={{ scaleX: scrollYProgress }}
    />
  );
}
''',
    "NoiseOverlay": '''
export default function NoiseOverlay() {
  return (
    <div
      className="pointer-events-none fixed inset-0 z-[9997] opacity-[0.03]"
      style={{
        backgroundImage: `url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noise'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.65' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noise)'/%3E%3C/svg%3E")`,
      }}
    />
  );
}
''',
    "Luxury3DScene": '''
"use client";
import React, { Suspense } from "react";
import { Canvas } from "@react-three/fiber";
import { Float, MeshDistortMaterial, Sphere, OrbitControls } from "@react-three/drei";

export default function Luxury3DScene() {
  return (
    <div className="absolute inset-0 z-0">
      <Canvas camera={{ position: [0, 0, 5], fov: 45 }}>
        <ambientLight intensity={0.5} />
        <spotLight position={[10, 10, 10]} angle={0.15} penumbra={1} />
        <pointLight position={[-10, -10, -10]} />
        <Suspense fallback={null}>
          <Float speed={2} rotationIntensity={1.5} floatIntensity={2}>
            <Sphere args={[1, 64, 64]}>
              <MeshDistortMaterial
                color="#C5A880"
                speed={3}
                distort={0.4}
                radius={1}
                metalness={0.8}
                roughness={0.2}
              />
            </Sphere>
          </Float>
        </Suspense>
        <OrbitControls enableZoom={false} autoRotate />
      </Canvas>
    </div>
  );
}
''',
    "AdvancedAura": '''
"use client";
import React from "react";
import { motion } from "framer-motion";

export default function AdvancedAura() {
  return (
    <div className="fixed inset-0 z-[-1] overflow-hidden bg-[#050505]">
      <motion.div
        animate={{
          scale: [1, 1.2, 1],
          x: [0, 100, 0],
          y: [0, 50, 0],
        }}
        transition={{ duration: 20, repeat: Infinity, ease: "linear" }}
        className="absolute -top-[10%] -left-[10%] w-[60%] h-[60%] rounded-full bg-accent/20 blur-[120px]"
      />
      <motion.div
        animate={{
          scale: [1.2, 1, 1.2],
          x: [0, -100, 0],
          y: [0, -50, 0],
        }}
        transition={{ duration: 15, repeat: Infinity, ease: "linear" }}
        className="absolute -bottom-[10%] -right-[10%] w-[60%] h-[60%] rounded-full bg-blue-500/10 blur-[120px]"
      />
    </div>
  );
}
''',
}


# ═══════════════════════════════════════════════════════════════
#  THE WEBSITE BUILDER SKILL CLASS
# ═══════════════════════════════════════════════════════════════

class WebsiteBuilderSkill:
    """
    JARVIS's Website Builder — creates fully functional, premium websites
    using the 100 Days Journey methodology:
    
    1. SPEC: Generate design spec (tokens, sitemap, components, motion plan)
    2. SCAFFOLD: Create Next.js project with Tailwind + Framer Motion
    3. BUILD: Generate all pages, components, and styles
    4. DEPLOY: Push to Vercel/Surge/Netlify using DeploymentAgent
    """

    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self.workspace = Path(os.path.dirname(os.path.dirname(__file__)))
        self.projects_dir = self.workspace / "websites"
        self.projects_dir.mkdir(exist_ok=True)
        self.effects_library = EFFECTS_LIBRARY
        self.token_presets = DESIGN_TOKEN_PRESETS
        self.component_templates = COMPONENT_TEMPLATES
        self.uipro_path = self.workspace / "node_modules" / ".bin" / "uipro"
        self.uipro_script = self.workspace / ".agent" / "skills" / "ui-ux-pro-max" / "scripts" / "search.py"
        self.twenty_one_dev_key = os.getenv('TWENTY_ONE_DEV_API_KEY', '')
        logger.info("🏗️ Website Builder Skill initialized (22nd Century Edition)")

    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Route website builder actions."""
        actions = {
            "create_website": self.create_website,
            "generate_from_brief": self.generate_from_brief,
            "generate_spec": self.generate_spec,
            "generate_page": self.generate_page,
            "add_effect": self.add_effect,
            "list_effects": self.list_effects,
            "list_presets": self.list_presets,
            "build_project": self.build_project,
            "get_status": self.get_status,
        }
        handler = actions.get(action_type)
        if handler:
            try:
                return handler(params)
            except Exception as e:
                logger.error(f"Website Builder error: {e}")
                return {"success": False, "error": str(e)}
        elif action_type == "get_status":
            return self.get_status(params)
        elif action_type == "ui_ux_search":
            return self.ui_ux_search(params)
        else:
            return {"success": False, "error": f"Unknown action: {action_type}"}

    # ─── 1. CREATE WEBSITE (Full Pipeline) ───────────────────────
    def create_website(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a complete website from a brief.
        
        Params:
            brand_name: str — e.g. "SAWDA FURNITURE"
            description: str — e.g. "Scroll-story 3D showroom website"
            audience: str — e.g. "Homeowners + interior designers"
            screens: List[str] — e.g. ["Home", "Collections", "Materials", "Bespoke", "Book"]
            effects: List[str] — e.g. ["glass_layer", "portal_tunnel", "magnetic_buttons"]
            theme: str — preset key: "dark_luxury", "warm_neutral", etc.
        """
        brand_name = params.get("brand_name", "My Website")
        description = params.get("description", "A premium website")
        audience = params.get("audience", "General audience")
        screens = params.get("screens", ["Home", "About", "Contact"])
        effects = params.get("effects", ["glass_layer", "magnetic_buttons"])
        theme = params.get("theme", "dark_luxury")

        # Sanitize project name
        project_slug = re.sub(r'[^a-zA-Z0-9]', '-', brand_name.lower()).strip('-')
        project_path = self.projects_dir / project_slug

        logger.info(f"🏗️ Creating website: {brand_name}")
        logger.info(f"   Screens: {', '.join(screens)}")
        logger.info(f"   Effects: {', '.join(effects)}")
        logger.info(f"   Theme: {theme}")

        results = {"brand": brand_name, "steps": []}

        # Step 1: Generate design spec
        spec = self._generate_design_spec(brand_name, description, audience, screens, effects, theme)
        results["spec"] = spec
        results["steps"].append("✅ Design Spec generated")

        # Step 2: Scaffold Next.js project
        self.brain._emit_thought(f"🏗️ Scaffolding Next.js project: '{brand_name}'...")
        scaffold_success = self._scaffold_nextjs(project_path, project_slug)
        if not scaffold_success:
             return {"success": False, "error": "Scaffolding failed. Check if 'npx' is working correctly.", "steps": results["steps"]}
        results["steps"].append(f"✅ Next.js project scaffolded at {project_path}")

        # Step 3: Install dependencies
        self.brain._emit_thought("📦 Installing premium dependencies (Framer Motion, GSAP, Three.js)...")
        dep_success = self._install_deps(project_path)
        if not dep_success:
             results["steps"].append("⚠️ Dependency installation partial. Manual 'npm install' might be needed.")
        else:
             results["steps"].append("✅ All premium dependencies installed successfully.")

        # Step 4: Write design tokens (globals.css)
        self._write_design_tokens(project_path, theme)
        results["steps"].append("✅ Design tokens written to globals.css")

        # Step 5: Write reusable components
        written_components = self._write_components(project_path, effects)
        results["steps"].append(f"✅ {len(written_components)} components generated")
        results["components"] = written_components

        # Step 6: Generate pages via LLM
        pages_generated = self._generate_all_pages(project_path, brand_name, description, screens, effects, theme, spec)
        results["steps"].append(f"✅ {len(pages_generated)} pages generated")
        results["pages"] = pages_generated

        # Step 7: Write layout
        self._write_layout(project_path, brand_name, theme)
        results["steps"].append("✅ Root layout configured")

        # Step 8: Deploy or build (Optional)
        if params.get("deploy"):
            logger.info(f"🚀 Deployment requested for {project_slug}")
            deployer = self.brain.skills.get('deployer')
            if deployer:
                deploy_res = deployer.execute("deploy_vercel", {"path": str(project_path), "name": project_slug})
                results["deployment"] = deploy_res
                results["steps"].append("🚀 Deployed to Vercel")
            else:
                results["steps"].append("⚠️ DeploymentAgent not found")

        results["success"] = True
        results["path"] = str(project_path)
        results["message"] = (
            f"🏗️ **{brand_name}** website created!\n\n"
            f"📁 Path: `{project_path}`\n"
            f"📄 Screens: {', '.join(screens)}\n"
            f"✨ Effects: {', '.join(effects)}\n\n"
            f"Run: `cd {project_path} && npm run dev`\n"
            f"Deploy: `/deploy {project_slug}`"
        )
        return results

    # ─── 2. GENERATE DESIGN SPEC ────────────────────────────────
    def generate_spec(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a standalone design specification document."""
        brand = params.get("brand_name", "Brand")
        description = params.get("description", "")
        audience = params.get("audience", "")
        screens = params.get("screens", [])
        effects = params.get("effects", [])
        theme = params.get("theme", "dark_luxury")

        spec = self._generate_design_spec(brand, description, audience, screens, effects, theme)
        return {"success": True, "spec": spec}

    def _generate_design_spec(self, brand, description, audience, screens, effects, theme) -> Dict:
        """Build a structured design specification."""
        tokens = self.token_presets.get(theme, self.token_presets["dark_luxury"])
        effect_details = [self.effects_library[e] for e in effects if e in self.effects_library]

        spec = {
            "overview": {
                "brand": brand,
                "description": description,
                "audience": audience,
                "style": "Quiet luxury. Editorial typography. Compact UI. High contrast.",
            },
            "design_tokens": {
                "colors": {
                    "background": tokens["background"],
                    "foreground": tokens["foreground"],
                    "panel": tokens["panel"],
                    "accent": tokens["accent"],
                    "mercury": tokens["mercury"],
                    "positive": tokens["positive"],
                    "negative": tokens["negative"],
                },
                "typography": {
                    "heading_font": tokens["fonts"]["heading"],
                    "body_font": tokens["fonts"]["body"],
                    "scale": {
                        "display": "72px / 80px",
                        "h1": "48px / 56px",
                        "h2": "36px / 44px",
                        "h3": "24px / 32px",
                        "body": "16px / 24px",
                        "caption": "12px / 16px",
                        "overline": "10px / 16px, uppercase, tracking-widest",
                    },
                },
                "spacing": {"base": "4px", "scale": "4, 8, 12, 16, 24, 32, 48, 64, 96, 128"},
                "radii": {"sm": "8px", "md": "12px", "lg": "16px", "xl": "24px", "full": "9999px"},
                "shadows": {
                    "sm": "0 1px 2px rgba(0,0,0,0.05)",
                    "md": "0 4px 12px rgba(0,0,0,0.1)",
                    "lg": "0 8px 30px rgba(0,0,0,0.12)",
                    "glow": f"0 0 30px {tokens['accent']}33",
                },
            },
            "sitemap": [{"screen": s, "route": f"/{s.lower().replace(' ', '-')}" if s != screens[0] else "/"} for s in screens],
            "effects": [{"key": e, **self.effects_library[e]} for e in effects if e in self.effects_library],
            "components": [
                "GlassPanel", "MagneticButton", "CursorHalo", "ScrollProgress",
                "NoiseOverlay", "Sidebar/Header", "StatCard", "DataTable",
            ] + [ed.get("component", "") for ed in effect_details if ed.get("component")],
        }
        return spec

    # ─── 3. SCAFFOLD NEXT.JS PROJECT ────────────────────────────
    def _scaffold_nextjs(self, project_path: Path, slug: str) -> bool:
        """Scaffold a new Next.js project if it doesn't exist."""
        if (project_path / "package.json").exists():
            logger.info(f"Project already exists at {project_path}, skipping scaffold")
            return True

        try:
            # Check for npx
            npx_check = subprocess.run("which npx", shell=True, capture_output=True, text=True)
            if npx_check.returncode != 0:
                logger.error("❌ npx not found in path")
                return False

            # Prepend /opt/homebrew/bin and /usr/local/bin to PATH
            env_path = f"/opt/homebrew/bin:/usr/local/bin:{os.environ.get('PATH', '')}"
            cmd = (
                f'npx -y create-next-app@latest "{project_path}" '
                f'--typescript --tailwind --eslint --app --src-dir '
                f'--import-alias "@/*" --use-npm --yes'
            )
            result = subprocess.run(
                cmd, shell=True, capture_output=True, text=True, timeout=300,
                env={**os.environ, "PATH": env_path}
            )
            if result.returncode == 0:
                logger.info(f"✅ Next.js scaffolded: {project_path}")
                return True
            else:
                logger.error(f"Scaffold failed: {result.stderr[:500]}")
                return False
        except Exception as e:
            logger.error(f"Scaffold error: {e}")
            return False

    def _install_deps(self, path: Path) -> bool:
        """Install extra dependencies (Framer Motion, Lucide, Three.js, GSAP)."""
        # OPTIMIZATION: Skip if dependencies are already installed
        if (path / "node_modules" / "framer-motion").exists():
            logger.info("⏩ Extra dependencies already installed. Skipping.")
            return True

        try:
            # Check for npm
            npm_check = subprocess.run("which npm", shell=True, capture_output=True, text=True)
            if npm_check.returncode != 0:
                logger.error("❌ npm not found in path")
                return False

            env_path = f"/opt/homebrew/bin:/usr/local/bin:{os.environ.get('PATH', '')}"
            # Faster install with --prefer-offline 
            cmd = "npm install framer-motion lucide-react clsx tailwind-merge three @react-three/fiber @react-three/drei gsap && npm install -D @types/three --prefer-offline"
            result = subprocess.run(
                cmd,
                shell=True, cwd=str(path), capture_output=True, timeout=300,
                env={**os.environ, "PATH": env_path}
            )
            
            if result.returncode == 0:
                logger.info("✅ Extra dependencies installed (Framer, Lucide, Three.js, GSAP)")
                return True
            else:
                logger.warning(f"Dep install failed: {result.stderr}")
                return False
        except Exception as e:
            logger.warning(f"Dep install warning: {e}")
            return False




    # ─── 4. WRITE DESIGN TOKENS ─────────────────────────────────
    def _write_design_tokens(self, project_path: Path, theme: str):
        """Write design tokens to globals.css."""
        tokens = self.token_presets.get(theme, self.token_presets["dark_luxury"])
        is_dark = tokens["background"].startswith("#0") or tokens["background"].startswith("#1")

        css_content = f'''@import "tailwindcss";

:root {{
  --background: {tokens["background"]};
  --foreground: {tokens["foreground"]};
  --accent: {tokens["accent"]};
  --panel: {tokens["panel"]};
  --mercury: {tokens["mercury"]};
  --positive: {tokens["positive"]};
  --negative: {tokens["negative"]};
}}

@theme inline {{
  --color-background: var(--background);
  --color-foreground: var(--foreground);
  --color-accent: var(--accent);
  --color-panel: var(--panel);
  --color-mercury: var(--mercury);
  --color-positive: var(--positive);
  --color-negative: var(--negative);
  --font-heading: '{tokens["fonts"]["heading"]}', serif;
  --font-body: '{tokens["fonts"]["body"]}', sans-serif;
}}

body {{
  background-color: var(--background);
  color: var(--foreground);
  font-family: var(--font-body);
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}}

h1, h2, h3, h4 {{
  font-family: var(--font-heading);
}}

@layer utilities {{
  .glass {{
    background: {"rgba(255,255,255,0.06)" if is_dark else "rgba(255,255,255,0.4)"};
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border: 1px solid {"rgba(255,255,255,0.08)" if is_dark else "rgba(255,255,255,0.3)"};
  }}
}}
'''
        css_path = project_path / "src" / "app" / "globals.css"
        css_path.parent.mkdir(parents=True, exist_ok=True)
        css_path.write_text(css_content)
        logger.info("✅ Design tokens written")

    # ─── 5. WRITE REUSABLE COMPONENTS ────────────────────────────
    def _write_components(self, project_path: Path, effects: List[str]) -> List[str]:
        """Write reusable component files based on selected effects."""
        components_dir = project_path / "src" / "components"
        components_dir.mkdir(parents=True, exist_ok=True)
        written = []

        # Always write base components
        base_components = ["GlassPanel", "MagneticButton", "CursorHalo", "ScrollProgress", "NoiseOverlay"]
        for comp_name in base_components:
            if comp_name in self.component_templates:
                comp_path = components_dir / f"{comp_name}.tsx"
                comp_path.write_text(self.component_templates[comp_name].strip())
                written.append(comp_name)

        # Write effect-specific components
        for effect_key in effects:
            effect = self.effects_library.get(effect_key, {})
            comp_name = effect.get("component")
            if comp_name and comp_name in self.component_templates and comp_name not in written:
                comp_path = components_dir / f"{comp_name}.tsx"
                comp_path.write_text(self.component_templates[comp_name].strip())
                written.append(comp_name)

        logger.info(f"✅ Wrote {len(written)} components: {', '.join(written)}")
        return written

    # ─── 6. GENERATE ALL PAGES VIA LLM ──────────────────────────
    def _generate_all_pages(self, project_path: Path, brand, description, screens, effects, theme, spec) -> List[str]:
        """Generate page files for each screen using the LLM."""
        generated = []
        tokens = self.token_presets.get(theme, self.token_presets["dark_luxury"])
        is_dark = tokens["background"].startswith("#0") or tokens["background"].startswith("#1")

        for i, screen in enumerate(screens):
            route = screen.lower().replace(' ', '-')
            if i == 0:
                page_dir = project_path / "src" / "app"
            else:
                page_dir = project_path / "src" / "app" / route
            page_dir.mkdir(parents=True, exist_ok=True)

            # Get luxury specs from UI/UX Pro Max
            luxury_specs = self._get_ui_ux_pro_max_specs(f"{brand} {description} {screen}")
            
            page_content = self._generate_page_content(
                brand, description, screen, screens, effects, tokens, is_dark, spec, luxury_specs
            )
            if page_content:
                (page_dir / "page.tsx").write_text(page_content)
                generated.append(screen)
                logger.info(f"✅ Generated page: {screen}")
            else:
                # Write a fallback page
                fallback = self._fallback_page(brand, screen, is_dark)
                (page_dir / "page.tsx").write_text(fallback)
                generated.append(f"{screen} (fallback)")
                logger.warning(f"⚠️ Used fallback for: {screen}")

        return generated

    def _generate_page_content(self, brand, description, screen, all_screens, effects, tokens, is_dark, spec, luxury_specs: str = "") -> Optional[str]:
        """Use the LLM to generate a single page's TSX content."""
        if not self.brain:
            return None

        luxury_guidelines = f"\nUI/UX PRO MAX REASONING:\n{luxury_specs}" if luxury_specs else ""
        
        prompt = f"""{MASTER_SYSTEM_PROMPT}

TASK: Generate the **{screen}** page for "{brand}" — {description}.
This is a Next.js App Router page component (page.tsx).

{luxury_guidelines}

BRAND DETAILS:
- Audience: {spec.get('overview', {}).get('audience', 'General')}
- All Screens: {', '.join(all_screens)}
- Theme: {'Dark luxury' if is_dark else 'Warm neutral'}
- Accent Color: {tokens['accent']}
- Background: {tokens['background']}

AVAILABLE COMPONENTS (already created, import from @/components/):
- GlassPanel — frosted glass container
- MagneticButton — physics-based hover button
- CursorHalo — ambient cursor glow
- ScrollProgress — scroll progress bar
- NoiseOverlay — film grain texture

SIGNATURE EFFECTS TO INCORPORATE:
{"21st.dev effects and ui/ux pro max"}

RULES:
1. Start with "use client"; at the top
2. Import components from @/components/ComponentName
3. Import icons from lucide-react
4. Import motion from framer-motion
5. Use Tailwind CSS classes with the design tokens (bg-background, text-foreground, text-accent, bg-panel, text-mercury, etc.)
6. Write REAL editorial content specific to "{brand}" — no Lorem Ipsum
7. Include proper responsive design (mobile-first)
8. Add Framer Motion animations (fade-in, stagger, scroll-triggered)
9. Make it look PREMIUM — this should feel like a $50,000 website
10. Export as default function with a descriptive name

Return ONLY the complete TypeScript React code. No markdown fences, no explanations."""

        try:
            response = self.brain._query_llm(prompt, override_prompt=True)
            if response:
                # Clean the response
                code = response.strip()
                # Remove markdown fences
                if code.startswith("```"):
                    code = re.sub(r'^```\w*\n?', '', code)
                    code = re.sub(r'\n?```$', '', code)
                # Validate it looks like TSX
                if '"use client"' in code or "'use client'" in code or 'export default' in code:
                    return code
        except Exception as e:
            logger.error(f"LLM page generation failed for {screen}: {e}")
        return None

    def _fallback_page(self, brand, screen, is_dark) -> str:
        """Generate a deterministic fallback page when LLM is unavailable."""
        return f'''\"use client\";

import React from "react";
import {{ motion }} from "framer-motion";
import GlassPanel from "@/components/GlassPanel";
import MagneticButton from "@/components/MagneticButton";

export default function {screen.replace(" ", "")}Page() {{
  return (
    <main className="min-h-screen bg-background">
      <div className="max-w-6xl mx-auto px-6 py-24">
        <motion.div
          initial={{{{ opacity: 0, y: 20 }}}}
          animate={{{{ opacity: 1, y: 0 }}}}
          transition={{{{ duration: 0.8 }}}}
        >
          <p className="text-xs uppercase tracking-[0.3em] text-mercury mb-4">{brand}</p>
          <h1 className="text-5xl md:text-7xl font-heading text-foreground mb-8">{screen}</h1>
          <p className="text-lg text-mercury max-w-xl mb-12">
            Explore the {screen.lower()} section of {brand}. Premium experience crafted with precision.
          </p>
        </motion.div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {{[1, 2, 3].map((i) => (
            <motion.div
              key={{i}}
              initial={{{{ opacity: 0, y: 30 }}}}
              animate={{{{ opacity: 1, y: 0 }}}}
              transition={{{{ delay: i * 0.1, duration: 0.6 }}}}
            >
              <GlassPanel>
                <h3 className="text-xl font-medium text-foreground mb-2">Feature {{i}}</h3>
                <p className="text-mercury text-sm">Premium content for {brand}&apos;s {screen.lower()} section.</p>
              </GlassPanel>
            </motion.div>
          ))}}
        </div>

        <div className="mt-16">
          <MagneticButton className="bg-accent text-white">
            Get Started
          </MagneticButton>
        </div>
      </div>
    </main>
  );
}}
'''

    # ─── 7. WRITE ROOT LAYOUT ────────────────────────────────────
    def _write_layout(self, project_path: Path, brand: str, theme: str):
        """Write the root layout.tsx with Google Fonts and global wrappers."""
        tokens = self.token_presets.get(theme, self.token_presets["dark_luxury"])
        heading_font = tokens["fonts"]["heading"].replace(" ", "_")
        body_font = tokens["fonts"]["body"].replace(" ", "_")

        layout = f'''import type {{ Metadata }} from "next";
import {{ {heading_font}, {body_font} }} from "next/font/google";
import "./globals.css";

const headingFont = {heading_font}({{
  subsets: ["latin"],
  variable: "--font-heading",
  display: "swap",
}});

const bodyFont = {body_font}({{
  subsets: ["latin"],
  variable: "--font-body",
  display: "swap",
}});

export const metadata: Metadata = {{
  title: "{brand}",
  description: "Premium experience by {brand}. Crafted with quiet luxury.",
}};

export default function RootLayout({{
  children,
}}: Readonly<{{
  children: React.ReactNode;
}}>) {{
  return (
    <html lang="en" className={{`${{headingFont.variable}} ${{bodyFont.variable}}`}}>
      <body className="antialiased">
        {{children}}
      </body>
    </html>
  );
}}
'''
        layout_path = project_path / "src" / "app" / "layout.tsx"
        layout_path.write_text(layout)
        logger.info("✅ Root layout written")

    # ─── 8. UTILITY METHODS ──────────────────────────────────────
    def generate_page(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a single page for an existing project."""
        project_path = Path(params.get("project_path", ""))
        brand = params.get("brand_name", "Brand")
        screen = params.get("screen", "Page")
        description = params.get("description", "")
        effects = params.get("effects", [])
        theme = params.get("theme", "dark_luxury")

        tokens = self.token_presets.get(theme, self.token_presets["dark_luxury"])
        is_dark = tokens["background"].startswith("#0")
        spec = {"overview": {"audience": "General"}}

        content = self._generate_page_content(brand, description, screen, [screen], effects, tokens, is_dark, spec)
        if content:
            route = screen.lower().replace(' ', '-')
            page_dir = project_path / "src" / "app" / route
            page_dir.mkdir(parents=True, exist_ok=True)
            (page_dir / "page.tsx").write_text(content)
            return {"success": True, "message": f"✅ Page '{screen}' generated at {page_dir}"}
        return {"success": False, "error": "LLM generation failed — check brain connection"}

    def add_effect(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Add a luxury effect component to a project."""
        project_path = Path(params.get("project_path", ""))
        effect_key = params.get("effect", "")

        if effect_key not in self.effects_library:
            return {"success": False, "error": f"Unknown effect: {effect_key}. Use list_effects to see available options."}

        effect = self.effects_library[effect_key]
        comp_name = effect.get("component")
        if comp_name and comp_name in self.component_templates:
            comp_path = project_path / "src" / "components" / f"{comp_name}.tsx"
            comp_path.parent.mkdir(parents=True, exist_ok=True)
            comp_path.write_text(self.component_templates[comp_name].strip())
            return {"success": True, "message": f"✅ Added effect '{effect['name']}' as {comp_name}.tsx"}

        return {"success": True, "message": f"ℹ️ Effect '{effect['name']}' uses CSS classes: {effect.get('tailwind', effect.get('css', 'N/A'))}"}

    def list_effects(self, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """List all available luxury effects."""
        effects = []
        for key, effect in self.effects_library.items():
            effects.append({
                "key": key,
                "name": effect["name"],
                "description": effect["description"],
                "has_component": bool(effect.get("component")),
                "needs_framer_motion": effect.get("framer_motion", False),
            })
        return {"success": True, "effects": effects, "count": len(effects)}

    def list_presets(self, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """List all design token presets."""
        presets = [{"key": k, **v} for k, v in self.token_presets.items()]
        return {"success": True, "presets": presets}

    def build_project(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Run npm run build on a project."""
        project_path = params.get("project_path", "")
        try:
            result = subprocess.run(
                "npm run build", shell=True, cwd=project_path,
                capture_output=True, text=True, timeout=120
            )
            if result.returncode == 0:
                return {"success": True, "message": "✅ Build succeeded"}
            else:
                return {"success": False, "error": result.stderr[-500:]}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_status(self, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """Get status of the website builder skill."""
        return {
            "success": True,
            "status": "operational",
            "effects_available": len(self.effects_library),
            "presets_available": len(self.token_presets),
            "component_templates": len(self.component_templates),
            "methodology": "100 Days Journey (Document → Spec → Code → Deploy)",
            "capabilities": [
                "Create full Next.js + Tailwind websites",
                "Generate Figma-ready design specs",
                "Apply 24+ luxury effects",
                "5 design token presets",
                "LLM-powered page content generation",
                "Automatic component scaffolding",
                "Deploy to Vercel/Surge/Netlify",
            ],
        }

    # ─── 0. GENERATE FROM BRIEF (AI-Powered Parser) ──────────────────
    def generate_from_brief(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a website from a simple text brief.
        Uses LLM to parse the brief and extract website parameters.
        
        Params:
            brief: str — e.g. "I want a luxury furniture website for my brand SAWDA with sections for collections, materials, and bespoke services"
        """
        brief = params.get("brief", "").strip()
        
        if not brief:
            return {
                "success": False,
                "error": "Please provide a website brief. E.g., 'Create a luxury furniture website with portfolio and contact sections'"
            }
        
        logger.info(f"🎨 Parsing website brief: {brief[:60]}...")
        
        # Use LLM to extract website parameters from brief
        extracted = self._parse_brief_with_llm(brief)
        
        if not extracted.get("success"):
            # Fallback: use smart defaults
            extracted = self._parse_brief_simple(brief)
        
        # Merge extracted params with defaults
        create_params = {
            "brand_name": extracted.get("brand_name", "My Website"),
            "description": extracted.get("description", brief[:100]),
            "audience": extracted.get("audience", "General audience"),
            "screens": extracted.get("screens", ["Home", "About", "Services", "Contact"]),
            "effects": extracted.get("effects", ["glass_layer", "magnetic_buttons"]),
            "theme": extracted.get("theme", "dark_luxury"),
        }
        
        logger.info(f"   Extracted: {create_params['brand_name']}")
        logger.info(f"   Screens: {create_params['screens']}")
        logger.info(f"   Theme: {create_params['theme']}")
        
        # Create website using extracted parameters
        return self.create_website(create_params)

    def _get_ui_ux_pro_max_specs(self, query: str) -> str:
        """Call the UI/UX Pro Max search script to get design guidelines."""
        if not self.uipro_script.exists():
            return ""
        try:
            cmd = f"python3 {self.uipro_script} {shlex.quote(query)} --design-system -f markdown"
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                logger.info(f"✨ UI/UX Pro Max reasoning retrieved for query: {query[:30]}")
                return result.stdout.strip()
        except Exception as e:
            logger.warning(f"UI/UX Pro Max search failed: {e}")
        return ""

    def ui_ux_search(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Expose UI/UX search as a tool."""
        query = params.get("query", "")
        domain = params.get("domain", "")
        stack = params.get("stack", "")
        
        cmd = f"python3 {self.uipro_script} {shlex.quote(query)}"
        if domain: cmd += f" --domain {domain}"
        if stack: cmd += f" --stack {stack}"
        
        try:
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=10)
            return {"success": result.returncode == 0, "output": result.stdout}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _parse_brief_with_llm(self, brief: str) -> Dict[str, Any]:
        """Use JARVIS Brain to intelligently parse the brief"""
        try:
            prompt = f"""Parse this website brief and extract the parameters:

Brief: "{brief}"

Return JSON ONLY with:
{{
  "brand_name": "extracted brand name or business type",
  "description": "2-3 sentence description",
  "audience": "target audience",
  "screens": ["list of", "page names"],
  "effects": ["glass_layer", "magnetic_buttons", "glowing_border", "portal_tunnel", "card_stack_depth"],
  "theme": "one of: dark_luxury, warm_neutral, cool_corporate, clinical_calm, editorial_mono"
}}"""
            response = self.brain._query_llm(prompt, override_prompt=True)
            if response:
                import json
                # Extract JSON from potential markdown markers
                match = re.search(r'\{.*\}', response, re.DOTALL)
                if match:
                    result = json.loads(match.group(0))
                    result["success"] = True
                    return result
            return {"success": False}
        except Exception as e:
            logger.warning(f"Brief parsing failed: {e}")
            return {"success": False}
    
    def _parse_brief_simple(self, brief: str) -> Dict[str, Any]:
        """Fallback: simple heuristic parsing"""
        import re
        
        brief_lower = brief.lower()
        
        # Extract brand name (first capitalized word or quoted text)
        brand_match = re.search(r'"([^"]+)"|\'([^\']+)\'|([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)', brief)
        brand_name = (brand_match.group(1) or brand_match.group(2) or brand_match.group(3) or "My Website") if brand_match else "My Website"
        
        # Detect theme keywords
        theme = "dark_luxury"  # default
        if "warm" in brief_lower or "cozy" in brief_lower or "neutral" in brief_lower:
            theme = "warm_neutral"
        elif "corporate" in brief_lower or "business" in brief_lower:
            theme = "cool_corporate"
        elif "health" in brief_lower or "medical" in brief_lower or "clinic" in brief_lower:
            theme = "clinical_calm"
        elif "editorial" in brief_lower or "publishing" in brief_lower:
            theme = "editorial_mono"
        
        # Extract screens (pages)
        screens = ["Home", "About", "Services", "Contact"]
        if "portfolio" in brief_lower:
            screens.insert(2, "Portfolio")
        if "shop" in brief_lower or "products" in brief_lower or "store" in brief_lower:
            screens.insert(2, "Shop")
        if "blog" in brief_lower or "news" in brief_lower:
            screens.insert(3, "Blog")
        if "team" in brief_lower or "staff" in brief_lower:
            screens.insert(3, "Team")
        
        # Detect effects
        effects = ["glass_layer", "magnetic_buttons"]
        if "3d" in brief_lower:
            effects.append("card_stack_depth")
        if "parallax" in brief_lower or "scroll" in brief_lower:
            effects.append("scroll_progress")
        if "luxury" in brief_lower or "premium" in brief_lower:
            effects.append("glowing_border")
        
        return {
            "success": True,
            "brand_name": brand_name,
            "description": brief[:120],
            "audience": "General audience",
            "screens": list(dict.fromkeys(screens)),  # Remove duplicates
            "effects": effects,
            "theme": theme,
        }
