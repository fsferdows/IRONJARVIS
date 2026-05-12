"""
LLM-Powered Code Generator for JARVIS
=======================================
Uses LLM to generate actual working applications with:
- Real code generation (not templates)
- Multiple frameworks (React, Flask, HTML/CSS/JS, Python)
- Auto file creation and structuring
- Development server startup
- Iterative refinement capability
"""

import os
import json
import subprocess
import re
import time
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
from utils.logger import get_logger
from config.settings import Settings

logger = get_logger(__name__)
settings = Settings()


class CodeGenerator:
    """
    LLM-powered code generation — creates real, working applications.
    Upgrades the basic AppGenerator with actual AI code generation.
    """

    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self.output_dir = Path.home() / 'Desktop' / 'JARVIS_Apps'
        self.output_dir.mkdir(exist_ok=True)
        self.registry_path = self.output_dir / 'apps_registry.json'
        self.registry = self._load_registry()
        # Prepare NLTK resources
        try:
            import nltk
            nltk.download('punkt', quiet=True)
            nltk.download('stopwords', quiet=True)
            nltk.download('wordnet', quiet=True)
        except Exception:
            pass
            
        logger.info(f"✓ Code Generator initialized → {self.output_dir}")

    def set_brain(self, brain_ref):
        """Set brain reference for LLM access"""
        self.brain = brain_ref

    def _load_registry(self) -> Dict:
        if self.registry_path.exists():
            try:
                return json.loads(self.registry_path.read_text())
            except Exception:
                pass
        return {}

    def _save_registry(self):
        try:
            self.registry_path.write_text(json.dumps(self.registry, indent=2, default=str))
        except Exception as e:
            logger.error(f"Registry save error: {e}")

    def generate(self, description: str, app_type: str = "auto", name: str = "") -> Dict[str, Any]:
        """
        Generate a complete application from a description.
        
        Args:
            description: What the app should do
            app_type: "web", "python", "api", "html", or "auto" (detected)
            name: Optional name for the app
        """
        # Auto-detect app type
        if app_type == "auto":
            app_type = self._detect_app_type(description)

        # Generate name if not provided
        if not name:
            name = self._generate_name(description)
        
        name = re.sub(r'[^\w\-]', '_', name.strip())
        app_path = self.output_dir / name
        
        logger.info(f"🔨 Generating {app_type} app: {name}")
        logger.info(f"   Description: {description}")

        try:
            if app_type == "html":
                result = self._generate_html_app(name, app_path, description)
            elif app_type == "premium":
                result = self._generate_premium_app(name, app_path, description)
            elif app_type == "fullstack":
                result = self._generate_fullstack(name, app_path, description)
            elif app_type == "web":
                result = self._generate_web_app(name, app_path, description)
            elif app_type == "python":
                result = self._generate_python_app(name, app_path, description)
            elif app_type == "api":
                result = self._generate_api(name, app_path, description)
            else:
                result = self._generate_html_app(name, app_path, description)

            if result.get("success"):
                self.registry[name] = {
                    "path": str(app_path),
                    "type": app_type,
                    "description": description,
                    "created": datetime.now().isoformat(),
                    "status": "ready"
                }
                self._save_registry()

            return result

        except Exception as e:
            logger.error(f"Code generation error: {e}")
            return {"success": False, "error": str(e)}

    def update_app(self, app_path: str, instruction: str) -> Dict[str, Any]:
        """Update an existing website/app based on user instructions with full project context."""
        path = Path(app_path)
        if not path.exists():
            return {"success": False, "error": f"App directory not found: {app_path}"}

        # ─── GATHER CONTEXT: Read Docs & Existing Code ───
        docs_context = ""
        docs_dir = path / "docs"
        if not docs_dir.exists():
            # Fallback to parent docs if it's a subfolder project
            docs_dir = path.parent / "docs"
            
        if docs_dir.exists():
            for doc_file in ["SPEC.md", "UI_STYLE.md", "SITEMAP.md"]:
                if (docs_dir / doc_file).exists():
                    docs_context += f"\n--- {doc_file} ---\n"
                    docs_context += (docs_dir / doc_file).read_text()

        # Try to find the main file(s)
        main_files = {}
        for f in ['index.html', 'assets/css/style.css', 'assets/js/main.js', 'assets/js/animations.js']:
            if (path / f).exists():
                main_files[f] = (path / f).read_text()
        
        if not main_files:
            return {"success": False, "error": "No source files found to update"}

        logger.info(f"🔄 Updating Project: {path.name} with Instruction: {instruction}")
        
        prompt = f"""You are an elite Full-Stack developer updating a premium website.

PROJECT CONTEXT (SPEC/UI):
{docs_context}

CURRENT SOURCE CODE:
{json.dumps(main_files, indent=2)}

CHANGE REQUEST: "{instruction}"

INSTRUCTIONS:
1. Maintain the 'Quiet Luxury' aesthetic and existing design tokens.
2. DO NOT delete existing functional code unless requested.
3. Update ONLY the necessary files.
4. Return the COMPLETE content of the updated files in a strict JSON format.

Respond with ONLY a JSON object where keys are filenames and values are the NEW content.
Format: {{"index.html": "...", "assets/css/style.css": "...", ...}}"""
        try:
            response = self.brain._query_llm(prompt, user_command=f"Update app: {instruction}", override_prompt=True)
            if not response:
                return {"success": False, "error": "LLM failed to respond. Try again."}

            code = self._clean_code(response, lang)
            if code and len(code) > 100:
                # Backup original
                backup_path = target_file.with_suffix(f'.backup_{int(time.time())}{target_file.suffix}')
                backup_path.write_text(current_code)
                
                # Write updated code
                target_file.write_text(code)
                
                # Also update 200.html if it exists (for SPA deployment)
                if lang == "html" and (path / '200.html').exists():
                    import shutil
                    shutil.copy2(target_file, path / '200.html')
                
                logger.info(f"✓ Updated {target_file.name}: {instruction}")
                return {
                    "success": True,
                    "message": f"✅ Website updated!\n\n"
                               f"Applied: {instruction}\n"
                               f"📁 Path: {path}\n"
                               f"🔄 Backup saved\n\n"
                               f"Use /deploy {path.name} to publish changes.",
                    "path": str(path),
                    "name": path.name
                }
            return {"success": False, "error": "Could not extract valid updated code. Try rephrasing."}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def find_project(self, name_or_path: str) -> Optional[str]:
        """Find a project by name or path — used by /edit and /deploy commands"""
        # Direct path
        if os.path.isdir(name_or_path):
            return name_or_path
        
        # Check registry by name
        if name_or_path in self.registry:
            return self.registry[name_or_path].get('path', '')
        
        # Search in JARVIS_Apps directory
        for d in self.output_dir.iterdir():
            if d.is_dir() and name_or_path.lower() in d.name.lower():
                return str(d)
        
        # Search by partial match in registry
        for rname, rdata in self.registry.items():
            if name_or_path.lower() in rname.lower():
                return rdata.get('path', '')
        
        return None

    def update_jarvis_system(self, instruction: str) -> Dict[str, Any]:
        """AGI self-modification protocol: Write a patch script to update its own core files."""
        try:
            workspace_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            
            prompt = f"""You are JARVIS's advanced self-modification engine. 
The Boss wants you to update your own source code (the JARVIS system) with this instruction: "{instruction}"

Your codebase is located at {workspace_dir}.
Important files:
- core/brain.py: The main engine mapping commands to skills.
- core/telegram_bot.py: The Telegram interface.
- skills/: Directory with available skills.

Write a clean, flawless Python script that, when executed, will safely modify your source code to implement the requested feature.
CRITICAL RULES:
1. The script should use `pathlib` and `re` to patch the files directly.
2. Ensure you handle imports cleanly.
3. Your output must be ONLY the raw Python script enclosed in a single ```python block.
4. No text outside the block. Do not destroy existing code, only patch correctly using regex or string replace!"""

            response = self.brain._query_llm(prompt, user_command=f"System Update: {instruction}", override_prompt=True)
            if not response:
                return {"success": False, "error": "LLM failed to respond"}

            patch_code = self._clean_code(response, "python")
            if patch_code:
                patch_file = os.path.join(workspace_dir, "temp_system_patch.py")
                with open(patch_file, "w") as f:
                    f.write(patch_code)
                
                # Execute the patch
                logger.info(f"Executing self-modification patch for: {instruction}")
                result = subprocess.run(['python3', 'temp_system_patch.py'], cwd=workspace_dir, capture_output=True, text=True)
                
                if result.returncode == 0:
                    return {
                        "success": True,
                        "message": f"System updated successfully! Boss, the feature is now live.\n\nChanges applied for: '{instruction}'"
                    }
                else:
                    return {"success": False, "error": f"Patch execution failed: {result.stderr}"}
                
            return {"success": False, "error": "Could not extract patch script"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _detect_app_type(self, description: str) -> str:
        """Detect what type of app to generate"""
        desc_lower = description.lower()
        
        if any(w in desc_lower for w in ['api', 'rest', 'endpoint', 'backend', 'server']):
            return "api"
        if any(w in desc_lower for w in ['luxurious', 'premium', 'professional', 'source code', 'full source']):
            return "premium"
        if any(w in desc_lower for w in ['website', 'web app', 'web page', 'landing page', 'html']):
            return "html"
        if any(w in desc_lower for w in ['fullstack', 'full stack', 'database', 'mongodb', 'sql', 'next.js', 'auth']):
            return "fullstack"
        if any(w in desc_lower for w in ['flask', 'django', 'react']):
            return "web"
        if any(w in desc_lower for w in ['script', 'automation', 'tool', 'cli', 'python']):
            return "python"
        
        # Default to HTML for visual apps
        return "html"

    def _generate_name(self, description: str) -> str:
        """Generate a name from the description"""
        words = re.findall(r'\w+', description.lower())
        # Remove common words
        stopwords = {'a', 'an', 'the', 'for', 'to', 'with', 'that', 'can', 'will', 'app',
                     'create', 'build', 'make', 'generate', 'i', 'want', 'need', 'me', 'my'}
        meaningful = [w for w in words[:6] if w not in stopwords]
        name = '_'.join(meaningful[:3]) if meaningful else f"jarvis_app_{int(time.time())}"
        return name

    def _generate_html_app(self, name: str, app_path: Path, description: str) -> Dict[str, Any]:
        """Generate a professional, deploy-ready HTML/CSS/JS website with real images"""
        app_path.mkdir(parents=True, exist_ok=True)

        prompt = f"""You are an elite, world-class frontend engineer and UI/UX designer. Your task is to generate a STUNNING, HYPER-MODERN, WORLD-CLASS website. 

PROJECT REF: {description}

CRITICAL DIRECTIVES:
1. **NO MORE STANDARD TEMPLATES**. Do not output a generic "navbar -> hero -> cards" layout. You must innovate! 
2. **Modern Aesthetics**: Design like the best templates from '21st.dev', 'Aceternity UI', or 'MagicUI'. Think Apple-level polish, beautiful glowing borders, glassmorphism, darkmode-first aesthetics, bento grids, and fluid layouts.
3. **Tailwind CSS Mandatory**: You MUST use Tailwind CSS via CDN (`<script src="https://cdn.tailwindcss.com"></script>`). Do NOT write custom vanilla CSS for layouts. Configure the Tailwind config script block in the head to define custom premium colors, animations, and fonts.
4. **Micro-interactions & UX**: Implement breathtaking entrance animations (fade-up, scale-in) using Tailwind arbitrary values or simple intersection observers in JS. Add hover states to everything (scale up, glow, border color change).
5. **Modern Components**: 
   - Instead of standard cards, use a Bento Grid layout.
   - Use dynamic background effects (e.g., radial glowing blurs in the background, grid patterns, or subtle noise).
   - Use Lucide icons or SVG vectors.
6. **Images**: Use unsplash source URLs dynamically matching the project: `https://source.unsplash.com/random/800x600/?keyword`
7. **Copy & Content**: NO 'Lorem Ipsum'. Write highly convincing, incredibly professional, and contextual copy.

TECHNICAL REQUIREMENTS:
- Output ONLY the complete HTML code. 
- Ensure all Tailwind classes, config, and vanilla JS are embedded in a single file suitable for immediate deployment to Vercel.
- Start with <!DOCTYPE html> and end with </html>.
- NO markdown code blocks, NO JSON, NO explanation text."""

        code = self._query_for_code(prompt)
        
        if not code:
            code = self._fallback_html(name, description)

        # Clean up the response
        code = self._clean_code(code, "html")

        # Write the file
        (app_path / 'index.html').write_text(code)
        
        # Create 200.html for SPA fallback (Vercel/Netlify)
        import shutil
        shutil.copy2(app_path / 'index.html', app_path / '200.html')
        
        # Create _redirects for Netlify SPA support
        (app_path / '_redirects').write_text('/* /index.html 200\n')
        
        # Create vercel.json for Vercel deployment
        vercel_config = {
            "version": 2,
            "builds": [{"src": "*.html", "use": "@vercel/static"}],
            "rewrites": [{"source": "/(.*)", "destination": "/index.html"}]
        }
        (app_path / 'vercel.json').write_text(json.dumps(vercel_config, indent=2))

        # Create a README
        readme = f"""# {name}

{description}

## How to Run
Open `index.html` in your browser.

## Deploy
- **Vercel**: `cd {app_path} && vercel --prod`
- **Netlify**: Drag & drop the folder to netlify.com/drop
- **Surge**: `cd {app_path} && surge .`

Generated by JARVIS Agentic AI — {datetime.now().strftime('%Y-%m-%d %H:%M')}
"""
        (app_path / 'README.md').write_text(readme)

        return {
            "success": True,
            "name": name,
            "path": str(app_path),
            "type": "html",
            "message": f"✅ Professional website '{name}' generated!\n"
                       f"   📁 Path: {app_path}\n"
                       f"   🌐 Open: {app_path}/index.html\n"
                       f"   🚀 Deploy: /deploy {name}\n"
                       f"   ✏️ Edit: /edit {name} <changes>"
        }

    def _generate_premium_app(self, name: str, app_path: Path, description: str) -> Dict[str, Any]:
        """Generate a high-end, multi-file premium website/app."""
        app_path.mkdir(parents=True, exist_ok=True)
        (app_path / 'assets' / 'css').mkdir(parents=True, exist_ok=True)
        (app_path / 'assets' / 'js').mkdir(parents=True, exist_ok=True)
        (app_path / 'assets' / 'img').mkdir(parents=True, exist_ok=True)

        prompt = f"""You are an elite Full-Stack UI/UX Architect & Motion Engineer.
Generate a WORLD-CLASS, LUXURIOUS, PRODUCTION-READY premium application that feels like it was built in Webflow or Framer with custom hand-coding.

PROJECT: {description}

DESIGN PHILOSOPHY:
- **Quiet Luxury**: Subtle but expensive feel, high-contrast, beautiful editorial typography (Playfair, Inter).
- **Advanced Motion**: BUTTERY SMOOTH interactions. Absolutely NO janky transitions.

TECHNICAL SPECIFICATIONS:
1. **Tech Stack**: HTML5, Tailwind CSS, Vanilla JS + [GSAP, Lottie-web, Framer Motion (if React)].
2. **Animation Suite**:
   - Implement **Parallax Scrolling** and **Scroll-Triggered Reveals** (GSAP ScrollTrigger).
   - Use **Lottie Animations** for complex vector motion (inject real JSON URL or placeholders).
   - Add **Magnetic Buttons** and **Cursor Halo** effects.
   - Use **SVG Morphing** for background transitions.
3. **UI Patterns**:
   - **Glassmorphism**: Advanced backdrop-blurs with silk-thin borders.
   - **Neomorphism/Soft UI**: Subtle shadows for depth.
   - **Bento Grids**: Sophisticated information architecture.
4. **Content & Media**:
   - Brilliantly written editorial copy. NO placeholder 'Lorem Ipsum'.
   - **Real Assets**: Use high-quality Unsplash URLs (e.g., https://images.unsplash.com/photo-...) specifically matched to the project context.
5. **Architecture**: Clean, modular code separated into logical files.

FILES TO GENERATE:
- index.html
- assets/css/style.css
- assets/js/main.js
- assets/js/animations.js (Dedicated GSAP logic)
- README.md

Respond with ONLY a strict JSON object where keys are filenames and values are the code content.
Format: {{"index.html": "...", "assets/css/style.css": "...", ...}}"""

        custom_system_msg = (
            "You are an elite full-stack web developer. "
            "You generate complete, functional websites in strict JSON format. "
            "CRITICAL: Return ONLY a valid JSON object. No markdown, no explanations."
        )
        from core.socket_server import socket_manager
        socket_manager.emit('mission_status', {"status": "generating", "description": "Generating premium UI/UX architecture..."})
        response = self._query_for_code(prompt, custom_system_msg=custom_system_msg)
        try:
            # Try to parse as JSON first
            if '{' in response and '}' in response:
                json_str = response[response.find('{'):response.rfind('}')+1]
                files = json.loads(json_str)
                for file_path, content in files.items():
                    f_path = app_path / file_path
                    f_path.parent.mkdir(parents=True, exist_ok=True)
                    f_path.write_text(content)
            else:
                # Fallback if LLM failed JSON format
                self._generate_html_app(name, app_path, description)
                return {"success": True, "message": "Standard HTML generated (Premium format failed)", "path": str(app_path)}
        except Exception as e:
            logger.error(f"Premium app parsing failed: {e}")
            self._generate_html_app(name, app_path, description)

        return {
            "success": True,
            "name": name,
            "path": str(app_path),
            "type": "premium",
            "message": f"💎 **PREMIUM {name.upper()} GENERATED** 💎\n\n"
                       f"✅ High-End Multi-File Architecture\n"
                       f"✅ Luxurious Design System Applied\n"
                       f"✅ Optimized for Production\n\n"
                       f"📁 Path: {app_path}\n"
                       f"🌐 Launch: open {app_path}/index.html\n"
                       f"🚀 Deploy: /deploy {name}"
        }

    def _generate_web_app(self, name: str, app_path: Path, description: str) -> Dict[str, Any]:
        """Generate a Flask web application with real code"""
        app_path.mkdir(parents=True, exist_ok=True)
        (app_path / 'templates').mkdir(exist_ok=True)
        (app_path / 'static' / 'css').mkdir(parents=True, exist_ok=True)
        (app_path / 'static' / 'js').mkdir(parents=True, exist_ok=True)

        # Generate the Flask app
        prompt = f"""Generate a Flask web application Python code.

REQUIREMENTS: {description}

RULES:
1. Use Flask with proper routing
2. Include at least one template (render_template)
3. Include proper error handling
4. Add API endpoints if relevant
5. Use jsonify for JSON responses
6. Include a main block to run the app
7. Port: 5000

Respond with ONLY the Python code. No markdown blocks."""

        app_code = self._query_for_code(prompt)
        if not app_code:
            app_code = self._fallback_flask(name, description)
        app_code = self._clean_code(app_code, "python")
        (app_path / 'app.py').write_text(app_code)

        # Generate the HTML template
        html_prompt = f"""Generate a world-class, modern HTML template for a Flask app.

APP PURPOSE: {description}

RULES:
1. Use Jinja2 template syntax.
2. MUST follow JARVIS_AGENTIC_OS specs: Mobile-first responsive, 8px grid, 16px base font size, accessible semantics.
3. Use Google Fonts (Inter, Outfit, or Poppins), gradients, shadows, and subtle micro-animations.
4. Blueprint required: Navbar -> Hero (headline, subtext, CTA) -> Social proof -> Feature grid -> Secondary info -> CTA -> Footer.
5. Include CSS inline in <style> tags, or use standard semantic structure.
6. NO PLACEHOLDERS OR LOREM IPSUM. Write real, meaningful copy.
7. Respond with ONLY the exact HTML code, nothing else. Do not wrap in markdown."""

        html_code = self._query_for_code(html_prompt)
        if not html_code:
            html_code = self._fallback_html(name, description)
        html_code = self._clean_code(html_code, "html")
        (app_path / 'templates' / 'index.html').write_text(html_code)

        # Requirements
        (app_path / 'requirements.txt').write_text("Flask==3.0.0\nWerkzeug>=3.0.0\n")

        return {
            "success": True,
            "name": name,
            "path": str(app_path),
            "type": "web",
            "message": f"✅ Flask app '{name}' generated at {app_path}\n"
                       f"   Run: cd {app_path} && pip install -r requirements.txt && python app.py"
        }

    def _generate_python_app(self, name: str, app_path: Path, description: str) -> Dict[str, Any]:
        """Generate a Python script/tool"""
        app_path.mkdir(parents=True, exist_ok=True)

        prompt = f"""Generate a Python script/tool.

REQUIREMENTS: {description}

RULES:
1. Clean, well-commented Python code
2. Include error handling
3. Include a main block (if __name__ == '__main__')
4. Use appropriate imports
5. Include docstrings
6. Make it production-ready

Respond with ONLY the Python code."""

        code = self._query_for_code(prompt)
        if not code:
            code = f'''"""
{name} - {description}
Generated by JARVIS
"""

import os
import sys
import json

def main():
    """Main function"""
    print(f"🚀 {name} is running...")
    print(f"Description: {description}")
    # TODO: Implement the actual functionality
    print("✅ Done!")

if __name__ == "__main__":
    main()
'''
        code = self._clean_code(code, "python")
        (app_path / f'{name}.py').write_text(code)

        return {
            "success": True,
            "name": name,
            "path": str(app_path),
            "type": "python",
            "message": f"✅ Python script '{name}' generated at {app_path}\n"
                       f"   Run: python {app_path}/{name}.py"
        }

    def _generate_api(self, name: str, app_path: Path, description: str) -> Dict[str, Any]:
        """Generate a REST API"""
        app_path.mkdir(parents=True, exist_ok=True)

        prompt = f"""Generate a Flask REST API.

REQUIREMENTS: {description}

RULES:
1. Use Flask with flask-cors
2. Proper RESTful endpoints (GET, POST, PUT, DELETE)
3. JSON responses everywhere
4. Include proper error handling
5. Include CORS support
6. Add a health check endpoint at /api/health
7. Port: 8000

Respond with ONLY the Python code."""

        code = self._query_for_code(prompt)
        if not code:
            code = f'''"""
{name} REST API - {description}
Generated by JARVIS
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime

app = Flask(__name__)
CORS(app)

# In-memory storage
data_store = {{}}

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({{"status": "healthy", "timestamp": datetime.now().isoformat()}})

@app.route('/api/items', methods=['GET'])
def get_items():
    return jsonify({{"items": list(data_store.values())}})

@app.route('/api/items', methods=['POST'])
def create_item():
    item = request.json
    item_id = str(len(data_store) + 1)
    item['id'] = item_id
    item['created_at'] = datetime.now().isoformat()
    data_store[item_id] = item
    return jsonify(item), 201

@app.errorhandler(404)
def not_found(e):
    return jsonify({{"error": "Not found"}}), 404

@app.errorhandler(500)
def server_error(e):
    return jsonify({{"error": "Internal server error"}}), 500

if __name__ == '__main__':
    print(f"🚀 {name} API running at http://localhost:8000")
    app.run(host='0.0.0.0', port=8000, debug=True)
'''
        code = self._clean_code(code, "python")
        (app_path / 'api.py').write_text(code)
        (app_path / 'requirements.txt').write_text("Flask==3.0.0\nflask-cors==4.0.0\n")

        return {
            "success": True,
            "name": name,
            "path": str(app_path),
            "type": "api",
            "message": f"✅ REST API '{name}' generated at {app_path}\n"
                       f"   Run: cd {app_path} && pip install -r requirements.txt && python api.py"
        }

    def _generate_fullstack(self, name: str, app_path: Path, description: str) -> Dict[str, Any]:
        """Generate a production-ready Full-stack application for Vercel (Frontend + Serverless API)"""
        app_path.mkdir(parents=True, exist_ok=True)
        (app_path / "public").mkdir(exist_ok=True)
        (app_path / "api").mkdir(exist_ok=True)

        prompt = f"""You are an elite Full-stack Engineer. Build a premium website with a Serverless Backend.
PROJECT: {description}

STRUCTURE:
1. "public/index.html": Sophisticated UI mapped to modern trends. 
   - MUST use Tailwind CSS via CDN.
   - Design aesthetics similar to '21st.dev', 'Aceternity UI', or 'MagicUI'. Implement glassmorphism, glowing accents, bento grids, and fluid smooth animations. 
   - NO PLACEHOLDERS OR LOREM IPSUM. Write real, meaningful copy.
   - Must fetch from/post to /api.
2. "api/index.js": Node.js Serverless function (Express-like) that handles logic, mock database operations, and returns JSON.
3. "vercel.json": Perfect routing to serve /public for static and /api for backend.

Respond with ONLY a strict JSON object where keys are file paths (e.g., "public/index.html") and values are contents. NO markdown."""

        response = self.brain._query_llm(prompt, user_command="fullstack generation")
        if not response:
            return self._fallback_vite_react(name, app_path, description)
            
        try:
            # Clean response
            clean_res = response.replace('```json', '').replace('```', '').strip()
            files = json.loads(clean_res)
            for file_path, content in files.items():
                target = app_path / file_path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(content)
        except Exception as e:
            logger.error(f"Fullstack JSON parse failed: {e}. Falling back to deterministic react.")
            return self._fallback_vite_react(name, app_path, description)

        # Ensure vercel.json exists for routing
        v_json = {
            "version": 2,
            "rewrites": [
                {"source": "/api/(.*)", "destination": "/api/$1"},
                {"source": "/(.*)", "destination": "/public/$1"}
            ]
        }
        (app_path / "vercel.json").write_text(json.dumps(v_json, indent=2))

        return {
            "success": True,
            "name": name,
            "path": str(app_path),
            "type": "fullstack",
            "message": f"✅ Full-stack project '{name}' generated with AGI precision.\n   Stack: Static Frontend + Node.js Serverless API\n   Path: {app_path}"
        }

    def _query_for_code(self, prompt: str, max_retries: int = 2, custom_system_msg: str = None) -> Optional[str]:
        """Query the LLM for code generation — DIRECT API call, bypasses JSON system prompt.
        
        This method calls the NVIDIA API directly instead of going through brain._query_llm,
        because _query_llm forces a JSON response format which breaks HTML/code generation.
        Uses a code-specific system prompt, higher token limit, and longer timeout.
        """
        import requests
        from config.settings import Settings
        settings = Settings()
        
        api_key = getattr(settings, 'KIMI_API_KEY', '')
        base_url = getattr(settings, 'KIMI_BASE_URL', 'https://integrate.api.nvidia.com/v1')
        model = getattr(settings, 'KIMI_MODEL', 'meta/llama-3.3-70b-instruct')
        
        system_msg = (
            "You are an elite full-stack web developer and UI/UX designer. "
            "You generate stunning, production-ready websites with beautiful 21st.dev/Aceternity-style modern components. "
            "Use Tailwind CSS aggressively via CDN. "
            "CRITICAL RULES: "
            "1. Return ONLY raw source code — no markdown, no ```blocks, no JSON, no explanations. "
            "2. For HTML websites: start with <!DOCTYPE html> and end with </html>. "
            "3. For Python: start with imports or docstring. "
            "4. NEVER wrap output in ```html or ```python blocks. "
            "5. NEVER add any text before or after the code. "
            "6. Generate COMPLETE, WORKING, PRODUCTION-READY code — not a skeleton or placeholder."
        )
        
        for attempt in range(max_retries + 1):
            # Try NVIDIA API first
            if api_key:
                try:
                    payload = {
                        "model": model,
                        "messages": [
                            {"role": "system", "content": custom_system_msg or system_msg},
                            {"role": "user", "content": prompt}
                        ],
                        "temperature": 0.7,
                        "top_p": 0.95,
                        "max_tokens": 16384
                    }
                    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
                    
                    logger.info(f"🔨 Code generation: NVIDIA API call (attempt {attempt + 1}/{max_retries + 1})")
                    response = requests.post(
                        f"{base_url}/chat/completions",
                        headers=headers,
                        json=payload,
                        timeout=90  # Code generation needs more time
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        content = data.get('choices', [{}])[0].get('message', {}).get('content', '').strip()
                        if content and len(content) > 200:
                            logger.info(f"✅ Code generated: {len(content)} chars")
                            return content
                        logger.warning(f"NVIDIA returned short content ({len(content) if content else 0} chars)")
                    else:
                        logger.warning(f"NVIDIA API error {response.status_code}: {response.text[:200]}")
                        
                except requests.exceptions.Timeout:
                    logger.warning(f"NVIDIA API timeout on attempt {attempt + 1}")
                except Exception as e:
                    logger.error(f"NVIDIA code gen error: {e}")
            
            # Try Ollama as fallback
            if attempt == max_retries:
                try:
                    ollama_host = getattr(settings, 'OLLAMA_HOST', 'http://127.0.0.1:11434')
                    ollama_model = getattr(settings, 'OLLAMA_MODEL', 'llama3:latest')
                    
                    logger.info("🔨 Code generation: Falling back to Ollama")
                    full_prompt = f"{system_msg}\n\n{prompt}"
                    response = requests.post(
                        f"{ollama_host}/api/generate",
                        json={"model": ollama_model, "prompt": full_prompt, "stream": False},
                        timeout=120
                    )
                    if response.status_code == 200:
                        content = response.json().get("response", "").strip()
                        if content and len(content) > 200:
                            logger.info(f"✅ Code generated via Ollama: {len(content)} chars")
                            return content
                except Exception as e:
                    logger.error(f"Ollama code gen fallback error: {e}")
        
        logger.error("❌ All code generation attempts failed — using built-in template")
        return None

    def _clean_code(self, code: str, language: str) -> str:
        """Clean up LLM-generated code — strips markdown, JSON garbage, and ensures valid output"""
        if not code:
            return ""
        
        # Remove markdown code blocks
        code = re.sub(r'^```(?:html|python|javascript|css|json)?\s*\n?', '', code, flags=re.MULTILINE)
        code = re.sub(r'\n?```\s*$', '', code, flags=re.MULTILINE)
        
        # Remove leading/trailing whitespace
        code = code.strip()
        
        # For HTML: ensure proper start and end
        if language == "html":
            # Find DOCTYPE start
            if not code.lower().startswith('<!doctype'):
                match = re.search(r'<!DOCTYPE', code, re.IGNORECASE)
                if match:
                    code = code[match.start():]
            
            # CRITICAL: Strip everything AFTER </html> (LLM often appends JSON/text)
            html_end = code.lower().rfind('</html>')
            if html_end != -1:
                code = code[:html_end + 7]  # Keep up to and including </html>
            
            # Remove any JSON objects that might be embedded in the response
            code = re.sub(r'\{"type":\s*".*?".*?\}\s*$', '', code, flags=re.DOTALL)
        
        return code

    def _fallback_vite_react(self, name: str, app_path: Path, description: str) -> Dict[str, Any]:
        """Generate a deterministic Vite React+TS scaffolding with premium UI"""
        logger.info(f"Falling back to deterministic Vite React+TS scaffold for {name}")
        
        # Scaffolding Vite React+TS requires npm
        import subprocess
        try:
            cmd = f"npm create vite@latest {name} -- --template react-ts"
            subprocess.run(cmd, cwd=app_path.parent, shell=True, check=True, capture_output=True, timeout=60)
            
            # Write a premium deterministic UI to App.tsx
            app_tsx = app_path / name / "src" / "App.tsx" # Adjusted path for vite output
            if app_tsx.exists():
                ui_content = f"""import React from 'react';
import './App.css';

function App() {{
  return (
    <div className="min-h-screen bg-gray-900 text-white flex flex-col items-center justify-center p-8">
      <header className="text-center">
        <h1 className="text-5xl font-extrabold tracking-tight mb-4 text-transparent bg-clip-text bg-gradient-to-r from-blue-400 to-purple-600">
          {name}
        </h1>
        <p className="text-xl text-gray-400 max-w-2xl mx-auto mb-8">
          {description}
        </p>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 max-w-4xl mx-auto">
          {{[1,2,3].map(i => (
            <div key={{i}} className="bg-gray-800 p-6 rounded-xl border border-gray-700 hover:scale-105 transition-transform">
              <h3 className="text-lg font-bold mb-2">Feature {{i}}</h3>
              <p className="text-sm text-gray-400">Deterministic fallback UI component with responsive design.</p>
            </div>
          ))}}
        </div>
      </header>
    </div>
  );
}}
export default App;
"""
                app_tsx.write_text(ui_content)
            
            # Write Tailwind style CSS
            app_css = app_path / name / "src" / "App.css" # Adjusted path for vite output
            if app_css.exists():
                css_content = """@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
:root { --font: 'Inter', sans-serif; }
body { font-family: var(--font); background: #111827; color: #f9fafb; margin: 0; padding: 0; box-sizing: border-box; }
.min-h-screen { min-height: 100vh; }
.bg-gray-900 { background-color: #111827; }
.text-white { color: #fff; }
.flex { display: flex; }
.flex-col { flex-direction: column; }
.items-center { align-items: center; }
.justify-center { justify-content: center; }
.p-8 { padding: 2rem; }
.text-center { text-align: center; }
.text-5xl { font-size: 3rem; line-height: 1; }
.font-extrabold { font-weight: 800; }
.tracking-tight { letter-spacing: -0.025em; }
.mb-4 { margin-bottom: 1rem; }
.text-transparent { color: transparent; }
.bg-clip-text { -webkit-background-clip: text; background-clip: text; }
.bg-gradient-to-r { background-image: linear-gradient(to right, var(--tw-gradient-stops)); }
.from-blue-400 { --tw-gradient-from: #60a5fa; --tw-gradient-stops: var(--tw-gradient-from), var(--tw-gradient-to, rgba(96, 165, 250, 0)); }
.to-purple-600 { --tw-gradient-to: #9333ea; }
.text-xl { font-size: 1.25rem; line-height: 1.75; }
.text-gray-400 { color: #9ca3af; }
.max-w-2xl { max-width: 42rem; }
.mx-auto { margin-left: auto; margin-right: auto; }
.mb-8 { margin-bottom: 2rem; }
.grid { display: grid; }
.gap-6 { gap: 1.5rem; }
.bg-gray-800 { background-color: #1f2937; }
.p-6 { padding: 1.5rem; }
.rounded-xl { border-radius: 0.75rem; }
.border { border-width: 1px; }
.border-gray-700 { border-color: #374151; }
.transition-transform { transition-property: transform; transition-timing-function: cubic-bezier(0.4, 0, 0.2, 1); transition-duration: 150ms; }
.hover\\:scale-105:hover { transform: scale(1.05); }
.text-lg { font-size: 1.125rem; line-height: 1.75; }
.font-bold { font-weight: 700; }
.mb-2 { margin-bottom: 0.5rem; }
.text-sm { font-size: 0.875rem; line-height: 1.25; }
@media (min-width: 768px) {
  .md\\:grid-cols-3 { grid-template-columns: repeat(3, minmax(0, 1fr)); }
}
"""
                app_css.write_text(css_content)

            return {
                "success": True,
                "name": name,
                "path": str(app_path / name), # Return the path to the newly created project directory
                "type": "vite_react",
                "message": f"✅ Vite React+TS project '{name}' successfully scaffolded.\n   Path: {app_path / name}\n   Run: cd {app_path / name} && npm install && npm run dev"
            }
        except Exception as e:
            logger.error(f"Failed to generate deterministic fallback: {e}")
            # If Vite scaffolding fails, fall back to the simplest HTML
            return self._fallback_html_dict(name, description) # Changed to return dict

    def _fallback_html_dict(self, name: str, description: str) -> Dict[str, Any]:
        """Generate a professional website as fallback, returning a dict for consistency"""
        from core.website_template import generate_professional_website
        html_content = generate_professional_website(name, description)
        app_path = self.output_dir / name
        app_path.mkdir(parents=True, exist_ok=True)
        (app_path / 'index.html').write_text(html_content)
        return {
            "success": True,
            "name": name,
            "path": str(app_path),
            "type": "html",
            "message": f"✅ Website '{name}' generated at {app_path}\n"
                       f"   Open: {app_path}/index.html"
        }

    def _fallback_html(self, name: str, description: str) -> str:
        """Generate a full professional website as fallback (returns HTML string)"""
        from core.website_template import generate_professional_website
        return generate_professional_website(name, description)

    def _fallback_flask(self, name: str, description: str) -> str:
        """Generate a basic Flask app as fallback"""
        return f'''"""
{name} - {description}
Generated by JARVIS
"""

from flask import Flask, render_template, jsonify
from datetime import datetime

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/status')
def status():
    return jsonify({{
        'status': 'running',
        'app': '{name}',
        'description': '{description}',
        'timestamp': datetime.now().isoformat()
    }})

if __name__ == '__main__':
    print(f"🚀 {name} running at http://localhost:5000")
    app.run(debug=True, port=5000)
'''

    def launch_app(self, name: str) -> Dict[str, Any]:
        """Launch a generated app"""
        if name not in self.registry:
            return {"success": False, "error": f"App '{name}' not found"}

        info = self.registry[name]
        path = Path(info["path"])
        app_type = info.get("type", "html")

        try:
            if app_type == "html":
                index_path = path / 'index.html'
                if index_path.exists():
                    subprocess.Popen(['open', str(index_path)])
                    return {"success": True, "message": f"Opened {name} in browser"}
            elif app_type in ("web", "api"):
                py_file = path / ('app.py' if app_type == 'web' else 'api.py')
                if py_file.exists():
                    subprocess.Popen(['python3', str(py_file)], cwd=str(path))
                    return {"success": True, "message": f"Started {name} server"}
            elif app_type == "python":
                py_file = path / f'{name}.py'
                if py_file.exists():
                    subprocess.Popen(['python3', str(py_file)], cwd=str(path))
                    return {"success": True, "message": f"Running {name}"}

            return {"success": False, "error": "Could not find the main file"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def list_apps(self) -> List[Dict]:
        """List all generated apps"""
        return [
            {"name": name, **info}
            for name, info in self.registry.items()
        ]
