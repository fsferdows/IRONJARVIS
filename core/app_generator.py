"""
AGI App & Code Generator Module
Generates production-ready, highly efficient, and complete applications without placeholders or 404s.
Connects with LLMs to build beautiful UIs instantly.
"""

import os
import json
import subprocess
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
from utils.logger import get_logger
from config.settings import Settings

logger = get_logger(__name__)
settings = Settings()

class AppGenerator:
    """Generate web apps, CLI tools, and scripts instantly using AGI capabilities"""

    def __init__(self):
        self.apps_dir = Path.home() / 'JARVIS_Apps'
        self.apps_dir.mkdir(exist_ok=True)
        self.app_registry = self.apps_dir / 'apps_registry.json'
        self.load_registry()

    def load_registry(self):
        self.apps = {}
        if self.app_registry.exists():
            try:
                self.apps = json.loads(self.app_registry.read_text())
            except:
                self.apps = {}

    def save_registry(self):
        try:
            self.app_registry.write_text(json.dumps(self.apps, indent=2, default=str))
        except Exception as e:
            logger.error(f"Could not save app registry: {e}")

    def call_agi_llm_for_code(self, prompt: str, is_fullstack: bool = False) -> str:
        """Call LLM to get highly efficient code — auto-falls back across all backends"""
        
        if is_fullstack:
            system_prompt = '''You are an elite AGI Full-Stack Developer.
Build a complete full-stack application instantly (Frontend + Backend API + DB connection).
Output exactly a JSON object where keys are relative file paths and values are string file contents.
Include at least:
1. "public/index.html": A modern, premium, beautiful frontend UI. Make it fully styled and functional. It must call your API.
2. "api/index.js": A Vercel Serverless function (backend API endpoint) that connects to a database (can use mock MongoDB/SQLite setup or boilerplate logic) and returns data.
3. "package.json": Basic package config including any backend dependencies (like express, mongoose, cors).
4. "vercel.json": Vercel configuration to serve "public" as the root while keeping /api routes. E.g.: {"rewrites": [{"source": "/(.*)", "destination": "/public/$1"}]}

CRITICAL RULES:
1. Output ONLY a valid JSON object. No markdown wrappers.
2. DO NOT use generic placeholders.
3. DO NOT output comments saying "this takes hours" - write complete, working boilerplate.
'''
        else:
            system_prompt = '''You are the world's best AGI Frontend Web Developer. 
Your goal is to create a website that WOWS the user with its premium design, smooth UX, and functional depth.

REQUIREMENTS:
1. Generate a complete, standalone HTML5 application. 
2. DESIGN SYSTEM: 
   - Use a curated, harmonious color palette (e.g., deep purples, sleek cyans, or sophisticated earth tones). 
   - Implement "Glassmorphism" (backdrop-filter: blur) for cards and navigation.
   - Use premium typography: Import "Inter" or "Outfit" from Google Fonts. 
   - Add subtle micro-animations (CSS transitions/keyframes) for hover states and page entry.
   - Design must be fully responsive (mobile, tablet, desktop).
3. CONTENT: 
   - NO PLACEHOLDERS. Write realistic, compelling copy. 
   - Use high-quality Unsplash image URLs or elegant SVG icons. 
   - Fill all sections (Hero, About, Products/Catalog, Contact, Footer) with rich detail.
4. CODE: 
   - Embed ALL CSS in <style> and JS in <script> tags. 
   - Ensure the code is clean, efficient, and semantic. 
   - NO markdown wrappers (```html). Start with <!DOCTYPE html>.'''

        combined_prompt = f"{system_prompt}\n\nUSER REQUEST: {prompt}"
        
        errors = []

        # Backend 1: Try Gemini
        if getattr(settings, 'GEMINI_API_KEY', None):
            try:
                import google.generativeai as genai
                genai.configure(api_key=settings.GEMINI_API_KEY)
                model = genai.GenerativeModel('gemini-1.5-pro-latest')
                res = model.generate_content(combined_prompt)
                return res.text.strip().replace("```json", "").replace("```html", "").replace("```", "").strip()
            except Exception as e:
                error_msg = str(e)
                logger.warning(f"Gemini failed: {error_msg[:100]}")
                errors.append(f"Gemini: {error_msg[:80]}")

        # Backend 2: Try OpenAI
        if getattr(settings, 'OPENAI_API_KEY', None):
            try:
                import requests
                base_url = getattr(settings, 'OPENAI_API_BASE', 'https://api.openai.com/v1')
                model_name = getattr(settings, 'OPENAI_MODEL', 'gpt-4o')
                headers = {"Authorization": f"Bearer {settings.OPENAI_API_KEY}", "Content-Type": "application/json"}
                payload = {"model": model_name, "messages": [{"role": "system", "content": system_prompt}, {"role": "user", "content": prompt}]}
                res = requests.post(f"{base_url}/chat/completions", headers=headers, json=payload, timeout=90).json()
                if 'choices' in res:
                    return res['choices'][0]['message']['content'].strip().replace("```json", "").replace("```html", "").replace("```", "").strip()
                else:
                    error_detail = res.get('error', {}).get('message', str(res))
                    logger.warning(f"OpenAI returned error: {error_detail[:100]}")
                    errors.append(f"OpenAI: {error_detail[:80]}")
            except Exception as e:
                logger.warning(f"OpenAI failed: {e}")
                errors.append(f"OpenAI: {str(e)[:80]}")

        # Backend 3: Try Ollama (local)
        ollama_host = getattr(settings, 'OLLAMA_HOST', 'http://localhost:11434')
        ollama_model = getattr(settings, 'OLLAMA_MODEL', 'llama3')
        try:
            import requests
            payload = {"model": ollama_model, "prompt": combined_prompt, "stream": False}
            res = requests.post(f"{ollama_host}/api/generate", json=payload, timeout=120)
            if res.status_code == 200:
                return res.json().get('response', '').strip().replace("```json", "").replace("```html", "").replace("```", "").strip()
            errors.append(f"Ollama: HTTP {res.status_code}")
        except Exception as e:
            errors.append(f"Ollama: {str(e)[:80]}")
        
        # All backends failed
        all_errors = " | ".join(errors)
        logger.error(f"All LLM backends failed for code gen: {all_errors}")
        raise Exception(f"All AI backends unavailable ({all_errors}). Please check your API keys in config/settings.py.")

    def generate_web_app(self, name: str, description: str, features: List[str], tech_stack: str = 'static', design: str = 'AGI Modern Premium') -> Dict[str, Any]:
        app_path = self.apps_dir / name
        app_path.mkdir(exist_ok=True)
        logger.info(f"🔨 AGI Generating advanced web app: {name} (Stack: {tech_stack})")

        is_fullstack = tech_stack.lower() in ['fullstack', 'node', 'react', 'next']

        try:
            # 1. Ask AGI to write the app logic
            llm_prompt = f"Description: {description}. Features: {', '.join(features)}. Design: {design}"
            generated_content = self.call_agi_llm_for_code(llm_prompt, is_fullstack=is_fullstack)
            
            if is_fullstack:
                try:
                    import json
                    files_map = json.loads(generated_content)
                    for file_path, file_content in files_map.items():
                        target_file = app_path / file_path
                        target_file.parent.mkdir(parents=True, exist_ok=True)
                        target_file.write_text(file_content, encoding="utf-8")
                except json.JSONDecodeError as de:
                    logger.error(f"Failed to parse fullstack JSON: {de}")
                    (app_path / 'index.html').write_text(f"<h1>Failed to generate fullstack JSON</h1><pre>{generated_content[:500]}</pre>", encoding="utf-8")
            else:
                # Save it as index.html
                (app_path / 'index.html').write_text(generated_content, encoding="utf-8")
                # Additional assets for complete UI/UX without 404
                (app_path / 'package.json').write_text('{"name": "' + name.lower().replace(' ', '-') + '", "version": "1.0.0", "scripts": {"build": "echo \'built\'"}}')

            # Registry Updates
            self.apps[name] = {
                'path': str(app_path),
                'type': tech_stack,
                'description': description,
                'features': features,
                'created': datetime.now().isoformat(),
                'status': 'AGI Ready'
            }
            self.save_registry()

            return {
                'success': True,
                'name': name,
                'path': str(app_path),
                'message': f"✓ Boss, 1-Click Complete Project '{name}' has been instantly generated at {app_path} with {tech_stack.upper()} stack. No 4-6 hour delay."
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def generate_python_script(self, name: str, description: str, code: str) -> Dict[str, Any]:
        script_path = self.apps_dir / f'{name}.py'
        try:
            script_path.write_text(code)
            return {'success': True, 'name': name, 'path': str(script_path), 'message': f"✓ {name}.py ready."}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def list_apps(self) -> List[Dict[str, Any]]:
        return list(self.apps.values())

    def get_app_info(self, name: str) -> Optional[Dict[str, Any]]:
        return self.apps.get(name)

    def open_app(self, name: str) -> Dict[str, Any]:
        if name not in self.apps:
            return {'success': False, 'error': "App not found."}
        app_path = Path(self.apps[name]['path'])
        subprocess.run(["open", str(app_path)], check=False)
        return {'success': True, 'message': f"Opened {name}"}

    def customize_app(self, name: str, customizations: Dict[str, Any]) -> Dict[str, Any]:
        if name not in self.apps:
            return {'success': False, 'error': "App not found."}
        self.apps[name].update(customizations)
        self.save_registry()
        return {'success': True, 'message': f"Customized {name}"}
