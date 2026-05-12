"""
JARVIS Auto Package Manager
=============================
Autonomously installs Python packages, system tools, and dependencies
that JARVIS needs to function. Runs silently in background.
"""

import subprocess
import sys
import os
import json
import time
from typing import Dict, Any, List, Optional
from utils.logger import get_logger

logger = get_logger(__name__)


class PackageManager:
    """Autonomous package installer for JARVIS"""

    # Essential packages JARVIS needs to be fully autonomous
    CORE_PACKAGES = {
        # Knowledge Base
        'PyPDF2': 'PyPDF2',
        'python-docx': 'docx',
        'Pillow': 'PIL',
        # Web & API
        'requests': 'requests',
        'beautifulsoup4': 'bs4',
        'selenium': 'selenium',
        # AI backends
        'google-generativeai': 'google.generativeai',
        'openai': 'openai',
        # Data
        'pandas': 'pandas',
        'numpy': 'numpy',
        # Communication
        'pywhatkit': 'pywhatkit',
        # NLP
        'nltk': 'nltk',
        # YouTube
        'youtubesearchpython': 'youtubesearchpython',
        'pytube': 'pytube',
        # Console
        'rich': 'rich',
        # Voice
        'SpeechRecognition': 'speech_recognition',
        'pyttsx3': 'pyttsx3',
    }

    def __init__(self):
        self.venv_python = self._find_python()
        self.install_log_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)), 'data', 'package_installs.json'
        )
        self.install_log: Dict[str, dict] = {}
        self._load_log()
        logger.info(f"✓ Package Manager initialized (python: {self.venv_python})")

    def _find_python(self) -> str:
        """Find the venv python or system python"""
        base = os.path.dirname(os.path.dirname(__file__))
        candidates = [
            os.path.join(base, 'venv_fresh', 'bin', 'python'),
            os.path.join(base, 'venv_fresh', 'bin', 'python3'),
            os.path.join(base, 'venv', 'bin', 'python'),
            os.path.join(base, 'venv', 'bin', 'python3'),
            sys.executable,
        ]
        for c in candidates:
            if os.path.exists(c):
                return c
        return sys.executable

    def _load_log(self):
        if os.path.exists(self.install_log_path):
            try:
                with open(self.install_log_path) as f:
                    self.install_log = json.load(f)
            except Exception:
                pass

    def _save_log(self):
        try:
            with open(self.install_log_path, 'w') as f:
                json.dump(self.install_log, f, indent=2)
        except Exception:
            pass

    def check_and_install(self, package_name: str, import_name: str = None) -> bool:
        """Check if a package is installed; install if not"""
        import_name = import_name or package_name
        
        try:
            __import__(import_name)
            return True
        except ImportError:
            return self.install(package_name)

    def install(self, package_name: str) -> bool:
        """Install a Python package"""
        logger.info(f"📦 Installing package: {package_name}")
        try:
            result = subprocess.run(
                [self.venv_python, '-m', 'pip', 'install', package_name, '--quiet'],
                capture_output=True, text=True, timeout=120
            )
            success = result.returncode == 0
            self.install_log[package_name] = {
                'success': success,
                'installed_at': time.strftime('%Y-%m-%d %H:%M:%S'),
                'error': result.stderr[:200] if not success else None,
            }
            self._save_log()

            if success:
                logger.info(f"✓ Package installed: {package_name}")
            else:
                logger.warning(f"✗ Failed to install {package_name}: {result.stderr[:100]}")
            return success
        except Exception as e:
            logger.error(f"Package install error: {e}")
            return False

    def install_system_tool(self, tool_name: str) -> bool:
        """Install a system tool via Homebrew (macOS)"""
        logger.info(f"🔧 Installing system tool: {tool_name}")
        try:
            # Check if brew exists
            brew_check = subprocess.run(['which', 'brew'], capture_output=True)
            if brew_check.returncode != 0:
                logger.warning("Homebrew not installed — cannot install system tools")
                return False

            result = subprocess.run(
                ['brew', 'install', tool_name],
                capture_output=True, text=True, timeout=300
            )
            return result.returncode == 0
        except Exception as e:
            logger.error(f"System tool install error: {e}")
            return False

    def ensure_core_packages(self) -> Dict[str, bool]:
        """Ensure all core JARVIS packages are installed"""
        results = {}
        for pkg_name, import_name in self.CORE_PACKAGES.items():
            try:
                __import__(import_name)
                results[pkg_name] = True
            except ImportError:
                results[pkg_name] = self.install(pkg_name)
        return results

    def get_missing_packages(self) -> List[str]:
        """Get list of missing core packages"""
        missing = []
        for pkg_name, import_name in self.CORE_PACKAGES.items():
            try:
                __import__(import_name)
            except ImportError:
                missing.append(pkg_name)
        return missing

    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute package manager actions"""
        if action_type == 'install_package':
            pkg = params.get('package', '')
            if pkg:
                success = self.install(pkg)
                return {"success": success, "message": f"{'✓' if success else '✗'} Package {pkg} {'installed' if success else 'failed'}"}
            return {"success": False, "error": "No package name provided"}

        elif action_type == 'install_packages':
            packages = params.get('packages', [])
            results = {}
            for p in packages:
                results[p] = self.install(p)
            installed = sum(1 for v in results.values() if v)
            return {"success": True, "message": f"✓ Installed {installed}/{len(packages)} packages",
                    "results": results}

        elif action_type == 'check_packages':
            missing = self.get_missing_packages()
            if missing:
                return {"success": True, "message": f"Missing packages: {', '.join(missing)}",
                        "missing": missing}
            return {"success": True, "message": "All core packages installed ✓"}

        elif action_type == 'install_all_core':
            results = self.ensure_core_packages()
            installed = sum(1 for v in results.values() if v)
            return {"success": True,
                    "message": f"✓ {installed}/{len(results)} core packages ready",
                    "results": results}

        elif action_type == 'install_system_tool':
            tool = params.get('tool', '')
            if tool:
                success = self.install_system_tool(tool)
                return {"success": success, "message": f"{'✓' if success else '✗'} {tool} {'installed' if success else 'failed'}"}

        return {"success": False, "error": f"Unknown action: {action_type}"}
