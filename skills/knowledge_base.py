"""
JARVIS Knowledge Base Skill
============================
Ingests knowledge from multiple file types:
  - PDF, CSV, JSON, TXT, DOCX, Images
Stores extracted knowledge in the Knowledge Graph and Persistent Memory.
Supports:
  - File upload & processing  
  - System prompt training
  - Querying learned knowledge
  - Exporting knowledge
"""

import os
import json
import time
import re
import hashlib
from typing import Dict, Any, List, Optional
from datetime import datetime
from utils.logger import get_logger
from config.settings import Settings

logger = get_logger(__name__)
settings = Settings()


class KnowledgeBaseSkill:
    """Knowledge ingestion: PDF, CSV, JSON, TXT, DOCX, Images → persistent knowledge"""

    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self.data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
        self.kb_dir = os.path.join(self.data_dir, 'knowledge_base')
        self.training_file = os.path.join(self.data_dir, 'boss_training.txt')
        self.system_prompts_file = os.path.join(self.data_dir, 'system_prompts.json')
        self.ingested_index = os.path.join(self.kb_dir, 'ingested_files.json')

        os.makedirs(self.kb_dir, exist_ok=True)

        # Load ingested file index
        self.ingested: Dict[str, dict] = {}
        if os.path.exists(self.ingested_index):
            try:
                with open(self.ingested_index) as f:
                    self.ingested = json.load(f)
            except Exception:
                self.ingested = {}

        # Load system prompts
        self.system_prompts: List[dict] = []
        if os.path.exists(self.system_prompts_file):
            try:
                with open(self.system_prompts_file) as f:
                    self.system_prompts = json.load(f)
            except Exception:
                self.system_prompts = []

        logger.info(f"✓ Knowledge Base initialized: {len(self.ingested)} files ingested, {len(self.system_prompts)} system prompts")

    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Route knowledge base actions"""
        handlers = {
            'kb_ingest':         self.ingest_file,
            'kb_ingest_folder':  self.ingest_folder,
            'kb_query':          self.query_knowledge,
            'kb_list':           self.list_ingested,
            'kb_train':          self.train_with_prompt,
            'kb_set_prompt':     self.set_system_prompt,
            'kb_get_prompts':    self.get_system_prompts,
            'kb_remove_prompt':  self.remove_system_prompt,
            'kb_status':         self.get_status,
            'kb_export':         self.export_knowledge,
            'remember_fact':     self.train_with_prompt,
        }
        handler = handlers.get(action_type)
        if handler:
            return handler(params)
        return {"success": False, "error": f"Unknown KB action: {action_type}"}

    # ═══════════════════════════════════════════════════════════════════
    #  FILE INGESTION — PDF, CSV, JSON, TXT, DOCX, Images
    # ═══════════════════════════════════════════════════════════════════

    def ingest_file(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Ingest a single file into the knowledge base"""
        file_path = params.get('path', params.get('file', ''))
        if not file_path:
            return {"success": False, "error": "No file path provided. Usage: ingest knowledge from /path/to/file"}

        file_path = os.path.expanduser(file_path)
        if not os.path.exists(file_path):
            return {"success": False, "error": f"File not found: {file_path}"}

        ext = os.path.splitext(file_path)[1].lower()
        
        try:
            # Extract text based on file type
            if ext == '.pdf':
                text = self._extract_pdf(file_path)
            elif ext == '.csv':
                text = self._extract_csv(file_path)
            elif ext == '.json':
                text = self._extract_json(file_path)
            elif ext in ('.txt', '.md', '.log', '.py', '.js', '.html', '.css'):
                text = self._extract_text(file_path)
            elif ext in ('.doc', '.docx'):
                text = self._extract_docx(file_path)
            elif ext in ('.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp'):
                text = self._extract_image(file_path)
            else:
                # Try as text
                text = self._extract_text(file_path)

            if not text or not text.strip():
                return {"success": False, "error": f"Could not extract any content from {os.path.basename(file_path)}"}

            # Store in knowledge graph + persistent memory
            facts_added = self._store_knowledge(file_path, text)

            # Track ingestion
            file_hash = hashlib.md5(text[:5000].encode(errors='replace')).hexdigest()
            self.ingested[file_hash] = {
                'path': file_path,
                'name': os.path.basename(file_path),
                'type': ext,
                'size': os.path.getsize(file_path),
                'facts_added': facts_added,
                'chars_extracted': len(text),
                'ingested_at': datetime.now().isoformat(),
            }
            self._save_index()

            return {
                "success": True,
                "message": f"✓ Knowledge ingested from '{os.path.basename(file_path)}': {facts_added} facts learned, {len(text)} chars extracted.",
                "facts_added": facts_added,
                "chars": len(text),
            }
        except Exception as e:
            logger.error(f"KB ingest error for {file_path}: {e}", exc_info=True)
            return {"success": False, "error": f"Failed to ingest {os.path.basename(file_path)}: {str(e)}"}

    def ingest_folder(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Ingest all supported files in a folder"""
        folder_path = params.get('path', params.get('folder', ''))
        folder_path = os.path.expanduser(folder_path)
        if not os.path.isdir(folder_path):
            return {"success": False, "error": f"Folder not found: {folder_path}"}

        supported = {'.pdf', '.csv', '.json', '.txt', '.md', '.doc', '.docx',
                     '.jpg', '.jpeg', '.png', '.gif', '.webp', '.py', '.js', '.log'}
        total_facts = 0
        files_processed = 0
        errors = []

        for root, _, files in os.walk(folder_path):
            for f in files:
                ext = os.path.splitext(f)[1].lower()
                if ext in supported:
                    fp = os.path.join(root, f)
                    result = self.ingest_file({'path': fp})
                    if result.get('success'):
                        total_facts += result.get('facts_added', 0)
                        files_processed += 1
                    else:
                        errors.append(f"{f}: {result.get('error', '')}")

        return {
            "success": True,
            "message": f"✓ Ingested {files_processed} files from '{os.path.basename(folder_path)}': {total_facts} total facts learned." +
                       (f"\n⚠ {len(errors)} files failed." if errors else ""),
            "files_processed": files_processed,
            "total_facts": total_facts,
            "errors": errors[:5],
        }

    # ═══════════════════════════════════════════════════════════════════
    #  EXTRACTORS — One for each file format
    # ═══════════════════════════════════════════════════════════════════

    def _extract_pdf(self, path: str) -> str:
        """Extract text from PDF"""
        try:
            import PyPDF2
            text = []
            with open(path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text.append(page_text)
            return '\n\n'.join(text)
        except ImportError:
            # Auto-install
            self._auto_install('PyPDF2')
            import PyPDF2
            return self._extract_pdf(path)

    def _extract_csv(self, path: str) -> str:
        """Extract data from CSV"""
        import csv
        rows = []
        with open(path, 'r', encoding='utf-8', errors='replace') as f:
            reader = csv.reader(f)
            headers = next(reader, None)
            if headers:
                rows.append(' | '.join(headers))
                for row in reader:
                    rows.append(' | '.join(row))
        return '\n'.join(rows[:1000])  # Limit to 1000 rows

    def _extract_json(self, path: str) -> str:
        """Extract content from JSON"""
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return json.dumps(data, indent=2, default=str)[:50000]  # Limit size

    def _extract_text(self, path: str) -> str:
        """Extract plain text"""
        with open(path, 'r', encoding='utf-8', errors='replace') as f:
            return f.read()[:100000]  # 100KB limit

    def _extract_docx(self, path: str) -> str:
        """Extract text from DOCX"""
        try:
            from docx import Document
            doc = Document(path)
            return '\n'.join(p.text for p in doc.paragraphs if p.text.strip())
        except ImportError:
            self._auto_install('python-docx')
            from docx import Document
            doc = Document(path)
            return '\n'.join(p.text for p in doc.paragraphs if p.text.strip())

    def _extract_image(self, path: str) -> str:
        """Extract text/knowledge from image using Gemini Vision"""
        try:
            import google.generativeai as genai
            from PIL import Image

            api_key = getattr(settings, 'GEMINI_API_KEY', '')
            if not api_key:
                return ""

            genai.configure(api_key=api_key)
            model = genai.GenerativeModel('gemini-2.0-flash')
            img = Image.open(path)

            response = model.generate_content([
                "Extract ALL text and knowledge from this image. "
                "Include any data, labels, diagrams, charts, text content, "
                "tables, or other information. Be thorough and detailed.",
                img
            ])
            return response.text.strip()
        except Exception as e:
            logger.warning(f"Image extraction failed for {path}: {e}")
            return ""

    # ═══════════════════════════════════════════════════════════════════
    #  KNOWLEDGE STORAGE — Feed into KG + Memory
    # ═══════════════════════════════════════════════════════════════════

    def _store_knowledge(self, source_path: str, text: str) -> int:
        """Store extracted text as knowledge facts"""
        facts_added = 0
        source_name = os.path.basename(source_path)

        # 1. Feed into Knowledge Graph (if brain is available)
        if self.brain and hasattr(self.brain, 'knowledge_graph'):
            try:
                count = self.brain.knowledge_graph.learn_from_text(text, source=source_name)
                facts_added += count
            except Exception as e:
                logger.debug(f"KG learn error: {e}")

        # 2. Feed into Persistent Memory
        if self.brain and hasattr(self.brain, 'persistent_memory'):
            try:
                # Break text into facts (sentences)
                sentences = re.split(r'[.!?\n]', text)
                for sent in sentences[:200]:  # Max 200 facts per file
                    sent = sent.strip()
                    if len(sent) > 20:  # Skip trivially short
                        fact_key = f"kb_{source_name}_{hashlib.md5(sent[:50].encode()).hexdigest()[:8]}"
                        self.brain.persistent_memory.add_fact(fact_key, sent)
                        facts_added += 1
            except Exception as e:
                logger.debug(f"Memory store error: {e}")

        # 3. Also append to training file for prompt context
        try:
            with open(self.training_file, 'a', encoding='utf-8') as f:
                f.write(f"\n\n--- Knowledge from {source_name} ({datetime.now().isoformat()}) ---\n")
                f.write(text[:5000])  # First 5K chars
        except Exception:
            pass

        return facts_added

    # ═══════════════════════════════════════════════════════════════════
    #  TRAINING — System Prompts & Custom Instructions
    # ═══════════════════════════════════════════════════════════════════

    def train_with_prompt(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Train JARVIS with a custom instruction or remember a fact"""
        instruction = params.get('instruction', params.get('value', params.get('fact', params.get('text', params.get('prompt', '')))))
        if not instruction:
            return {"success": False, "error": "No training instruction or fact provided"}

        # Append to training file
        timestamp = datetime.now().isoformat()
        with open(self.training_file, 'a', encoding='utf-8') as f:
            f.write(f"\n[TRAINING {timestamp}] {instruction}\n")

        # Also add to system prompts
        self.system_prompts.append({
            'type': 'training',
            'content': instruction,
            'created_at': timestamp,
            'active': True,
        })
        self._save_prompts()

        # Inject into knowledge graph
        if self.brain and hasattr(self.brain, 'knowledge_graph'):
            self.brain.knowledge_graph.learn_from_text(instruction, source='boss_training')

        return {
            "success": True,
            "message": f"✓ Training ingested: '{instruction[:80]}...'. I will remember and apply this, Boss."
        }

    def set_system_prompt(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Set a system working prompt"""
        prompt = params.get('prompt', params.get('content', params.get('text', '')))
        name = params.get('name', f"prompt_{int(time.time())}")
        priority = params.get('priority', 'normal')

        if not prompt:
            return {"success": False, "error": "No prompt content provided"}

        entry = {
            'name': name,
            'type': 'system_prompt',
            'content': prompt,
            'priority': priority,
            'created_at': datetime.now().isoformat(),
            'active': True,
        }
        self.system_prompts.append(entry)
        self._save_prompts()

        return {
            "success": True,
            "message": f"✓ System prompt '{name}' saved. It will be applied to all future interactions."
        }

    def get_system_prompts(self, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """Get all system prompts"""
        active = [p for p in self.system_prompts if p.get('active', True)]
        return {
            "success": True,
            "prompts": active,
            "message": f"You have {len(active)} active system prompts:\n" +
                       '\n'.join(f"  • [{p.get('name', 'unnamed')}] {p.get('content', '')[:60]}..." for p in active)
        }

    def remove_system_prompt(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Remove a system prompt by name"""
        name = params.get('name', '')
        for p in self.system_prompts:
            if p.get('name') == name:
                p['active'] = False
                self._save_prompts()
                return {"success": True, "message": f"✓ Prompt '{name}' deactivated."}
        return {"success": False, "error": f"Prompt '{name}' not found"}

    def get_active_prompts_for_llm(self) -> str:
        """Get all active system prompts formatted for LLM injection"""
        active = [p for p in self.system_prompts if p.get('active', True)]
        if not active:
            return ""
        parts = []
        for p in active:
            parts.append(f"[SYSTEM INSTRUCTION ({p.get('name', '')})] {p['content']}")
        return '\n'.join(parts)

    # ═══════════════════════════════════════════════════════════════════
    #  QUERY — Ask questions about learned knowledge
    # ═══════════════════════════════════════════════════════════════════

    def query_knowledge(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Query the knowledge base"""
        query = params.get('query', params.get('question', ''))
        if not query:
            return {"success": False, "error": "No query provided"}

        results = []

        # Search knowledge graph
        if self.brain and hasattr(self.brain, 'knowledge_graph'):
            kg_results = self.brain.knowledge_graph.search(query, limit=5)
            for r in kg_results:
                results.append(f"[KG] {r.get('name', '')}: {json.dumps(r.get('properties', {}), default=str)[:200]}")

        # Search persistent memory
        if self.brain and hasattr(self.brain, 'persistent_memory'):
            mem_results = self.brain.persistent_memory.search_facts(query, limit=5)
            for key, val in mem_results:
                results.append(f"[Memory] {val[:200]}")

        if results:
            return {
                "success": True,
                "results": results,
                "message": f"Found {len(results)} relevant knowledge entries:\n" + '\n'.join(results[:10])
            }
        return {"success": True, "results": [], "message": "No matching knowledge found for that query."}

    # ═══════════════════════════════════════════════════════════════════
    #  UTILITIES
    # ═══════════════════════════════════════════════════════════════════

    def list_ingested(self, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """List all ingested files"""
        entries = list(self.ingested.values())
        if not entries:
            return {"success": True, "message": "No files ingested yet. Use 'ingest knowledge from /path/to/file'"}

        lines = []
        for e in entries[-20:]:
            lines.append(f"  • {e['name']} ({e['type']}) — {e['facts_added']} facts, {e['chars_extracted']} chars")
        return {
            "success": True,
            "files": entries,
            "message": f"📚 {len(entries)} files ingested:\n" + '\n'.join(lines)
        }

    def get_status(self, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """Get full knowledge base status"""
        return {
            "success": True,
            "message": (
                f"📚 Knowledge Base Status:\n"
                f"  Files Ingested: {len(self.ingested)}\n"
                f"  System Prompts: {len([p for p in self.system_prompts if p.get('active')])}\n"
                f"  Training File: {os.path.getsize(self.training_file) if os.path.exists(self.training_file) else 0} bytes\n"
            )
        }

    def export_knowledge(self, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """Export all knowledge to a JSON file"""
        export_path = os.path.join(self.kb_dir, f"knowledge_export_{int(time.time())}.json")
        export_data = {
            'ingested_files': self.ingested,
            'system_prompts': self.system_prompts,
            'exported_at': datetime.now().isoformat(),
        }
        with open(export_path, 'w') as f:
            json.dump(export_data, f, indent=2, default=str)
        return {"success": True, "message": f"✓ Knowledge exported to {export_path}"}

    def _save_index(self):
        with open(self.ingested_index, 'w') as f:
            json.dump(self.ingested, f, indent=2, default=str)

    def _save_prompts(self):
        with open(self.system_prompts_file, 'w') as f:
            json.dump(self.system_prompts, f, indent=2, default=str)

    def _auto_install(self, package: str):
        """Auto-install a missing Python package"""
        import subprocess
        import sys
        logger.info(f"📦 Auto-installing package: {package}")
        subprocess.run(
            [sys.executable, '-m', 'pip', 'install', package],
            capture_output=True, timeout=120
        )
