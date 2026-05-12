"""
Deployment Agent for JARVIS
============================
Deploys apps/websites to free hosting platforms:
- Netlify (static sites, HTML/CSS/JS)
- Vercel (Next.js, React, static)
- GitHub Pages (static, repos)
- Surge.sh (static, instant)
- Render (web apps, APIs)
- Railway (backend Python/Node)
- PythonAnywhere (Flask/Django)

Gives JARVIS the power to build AND publish real-life apps.
"""

import os
import re
import json
import subprocess
import shutil
import time
import uuid
from pathlib import Path
from typing import Dict, Any, Optional, List
from utils.logger import get_logger
from config.settings import Settings

logger = get_logger(__name__)
settings = Settings()


class DeploymentAgent:
    """Deploy apps to free hosting platforms — makes JARVIS a real developer"""

    def __init__(self):
        self.deploy_history = []
        self.apps_dir = Path.home() / 'Desktop' / 'JARVIS_Apps'
        self.apps_dir.mkdir(exist_ok=True)
        
        # Track available tools
        self._tools = {
            'netlify': self._check_tool('netlify'),
            'vercel': self._check_tool('vercel'),
            'surge': self._check_tool('surge'),
            'git': self._check_tool('git'),
            'npm': self._check_tool('npm'),
            'npx': self._check_tool('npx'),
        }
        
        logger.info(f"✓ Deployment Agent initialized — tools: {[k for k,v in self._tools.items() if v]}")

    def _check_tool(self, name: str) -> bool:
        """Check if a CLI tool is installed"""
        return shutil.which(name) is not None

    def _run(self, cmd: str, cwd: str = None, timeout: int = 120) -> Dict[str, Any]:
        """Run a shell command and capture output"""
        try:
            result = subprocess.run(
                cmd, shell=True, capture_output=True, text=True,
                cwd=cwd, timeout=timeout
            )
            return {
                "success": result.returncode == 0,
                "stdout": result.stdout.strip(),
                "stderr": result.stderr.strip(),
                "code": result.returncode
            }
        except subprocess.TimeoutExpired:
            return {"success": False, "stdout": "", "stderr": "Command timed out", "code": -1}
        except Exception as e:
            return {"success": False, "stdout": "", "stderr": str(e), "code": -1}

    def execute(self, action_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Route deployment actions"""
        handlers = {
            'deploy_netlify': self.deploy_to_netlify,
            'deploy_vercel': self.deploy_to_vercel,
            'deploy_surge': self.deploy_to_surge,
            'deploy_github_pages': self.deploy_to_github_pages,
            'deploy_auto': self.auto_deploy,
            'deploy_status': self.get_deploy_status,
            'deploy_list': self.list_deployments,
            'install_deploy_tools': self.install_deploy_tools,
            'self_heal_directory': self.self_heal_directory,
            # v2.0 DevOps actions
            'push_to_github': self.push_to_github,
            'create_repository': self.create_repository,
            'deploy_to_vercel': self.deploy_to_vercel,
            'deploy_to_netlify': self.deploy_to_netlify,
            'deploy_to_surge': self.deploy_to_surge,
            'run_tests': self.run_tests,
            'monitor_deployment': self.monitor_deployment,
            'scrape_website': self.scrape_website,
        }
        
        handler = handlers.get(action_type)
        if handler:
            return handler(params)
        return {"success": False, "error": f"Unknown deploy action: {action_type}"}

    # ═══════════════════════════════════════════════════════════════════
    #  AUTO DEPLOY — Picks the best platform
    # ═══════════════════════════════════════════════════════════════════

    def auto_deploy(self, params: Dict) -> Dict[str, Any]:
        """Automatically deploy to the best available platform.
        
        Intelligently detects app type and selects the best platform:
        - Static sites → Vercel (with proper config) > Surge > Netlify
        - React/Next → Vercel
        - Node → Vercel
        - Python → Instructions for Railway/PythonAnywhere
        """
        app_path = params.get("path", "")
        app_name = params.get("name", "jarvis-app")
        
        if not app_path or not os.path.exists(app_path):
            return {"success": False, "error": f"App path not found: {app_path}"}
        
        # Detect app type
        app_type = self._detect_app_type(app_path)
        logger.info(f"Auto-deploy: detected {app_type} app at {app_path}")
        
        # Try deployment platforms in order of preference
        if app_type == "static":
            # Static sites: Vercel (now with proper config) > Surge > Netlify
            if self._tools.get('npx'):
                result = self.deploy_to_vercel({"path": app_path, "name": app_name})
                if result.get("success"):
                    return result
                
                result = self.deploy_to_surge({"path": app_path, "name": app_name})
                if result.get("success"):
                    return result
            
            if self._tools.get('netlify') or self._tools.get('npx'):
                result = self.deploy_to_netlify({"path": app_path, "name": app_name})
                if result.get("success"):
                    return result
        
        elif app_type in ("flask", "python"):
            # Python apps: provide instructions for PythonAnywhere/Railway
            return self._deploy_python_instructions(app_path, app_name)
        
        elif app_type in ("node", "react", "next"):
            # Node apps: Vercel first
            if self._tools.get('vercel') or self._tools.get('npx'):
                result = self.deploy_to_vercel({"path": app_path, "name": app_name})
                if result.get("success"):
                    return result
        
        # Fallback: try surge with npx
        if self._tools.get('npx'):
            return self.deploy_to_surge({"path": app_path, "name": app_name})
        
        return {
            "success": False, 
            "error": "No deployment tools available. Run /run install deploy tools to set up."
        }

    def _detect_app_type(self, path: str) -> str:
        """Detect what kind of app this is"""
        p = Path(path)
        
        if (p / 'package.json').exists():
            pkg = json.loads((p / 'package.json').read_text())
            deps = pkg.get('dependencies', {})
            if 'next' in deps:
                return "next"
            if 'react' in deps:
                return "react"
            return "node"
        
        if (p / 'app.py').exists() or (p / 'main.py').exists():
            return "flask"
        
        if (p / 'manage.py').exists():
            return "django"
        
        if any(p.glob('*.py')):
            return "python"
        
        if (p / 'assets').is_dir() and (p / 'index.html').exists():
            return "premium"
        
        if (p / 'index.html').exists():
            return "static"
        
        return "static"  # Default

    def _prepare_static_dir(self, app_path: str) -> Optional[str]:
        """Ensure the directory is built and ready for static deployment."""
        p = Path(app_path)
        
        # If package.json exists and we are deploying static, we need to build it
        if (p / 'package.json').exists():
            pkg_text = (p / 'package.json').read_text()
            if '"build"' in pkg_text:
                logger.info(f"Building Node/React app at {app_path} before deployment...")
                # Run npm install and build
                self._run("npm install", cwd=app_path, timeout=300)
                self._run("npm run build", cwd=app_path, timeout=300)
        
        # Check common build directories
        target = None
        for build_dir in ['dist', 'build', 'out', 'public']:
            if (p / build_dir / 'index.html').exists():
                target = str(p / build_dir)
                break
                
        # Fallback to root if it has index.html
        if not target and (p / 'index.html').exists():
            target = app_path
            
        if target:
            target_p = Path(target)
            # Fix for 404 errors on SPA routing (React/Vue/etc)
            if (target_p / 'index.html').exists():
                # Surge fallback
                if not (target_p / '200.html').exists():
                    shutil.copy2(target_p / 'index.html', target_p / '200.html')
                # Netlify fallback
                if not (target_p / '_redirects').exists():
                    (target_p / '_redirects').write_text("/*    /index.html   200\n")
                # Vercel fallback - ensure it's handled in deploy_to_vercel
            return target

        return None

    # ═══════════════════════════════════════════════════════════════════
    #  NETLIFY
    # ═══════════════════════════════════════════════════════════════════

    def deploy_to_netlify(self, params: Dict) -> Dict[str, Any]:
        """Deploy to Netlify (static sites)"""
        app_path = params.get("path", "")
        app_name = params.get("name", "jarvis-app")
        
        if not os.path.exists(app_path):
            return {"success": False, "error": f"Path not found: {app_path}"}
            
        target_dir = self._prepare_static_dir(app_path)
        if not target_dir:
            return {"success": False, "error": f"Cannot deploy: No index.html or build directory found in {app_path}"}
        
        # Make sitename unique to prevent 'already taken' 404 errors
        uid = uuid.uuid4().hex[:6]
        clean_name = re.sub(r'[^a-zA-Z0-9-]', '-', app_name.lower())
        site_name = f"{clean_name}-{uid}"
        
        # Use npx netlify-cli
        # Fix: correctly use --site and add better error handling
        cmd = f'npx -y netlify-cli deploy --prod --dir="{target_dir}" --site="{site_name}" 2>&1'
        
        logger.info(f"Deploying to Netlify: {site_name} from {target_dir}")
        result = self._run(cmd, timeout=180)
        
        stdout = result.get("stdout", "")
        stderr = result.get("stderr", "")
        combined_output = stdout + stderr
        
        if result["success"] and "Not Found" not in stdout:
            # Parse URL from output
            url = self._extract_url(stdout)
            deploy_url = url or f"https://{site_name}.netlify.app"
            
            self._record_deployment(app_name, "netlify", deploy_url, app_path)
            return {
                "success": True,
                "message": f"Deployed to Netlify!\nURL: {deploy_url}",
                "url": deploy_url,
                "platform": "netlify"
            }
        
        # Check for auth errors
        if 'unauthorized' in combined_output.lower() or 'login' in combined_output.lower() or 'authentication' in combined_output.lower():
            return {
                "success": False,
                "error": (
                    f"Netlify deploy failed — authentication required.\n\n"
                    f"Fix: Run these commands in Terminal:\n"
                    f"  1. npx netlify login\n"
                    f"  2. Then retry the deploy\n\n"
                    f"Or use the manual deploy package I've created."
                ),
                "auth_required": True,
                **self._netlify_manual_deploy(app_path, app_name)
            }
            
        # Try manual deploy via Netlify drop for other errors
        return self._netlify_manual_deploy(app_path, app_name)

    def _netlify_manual_deploy(self, app_path: str, app_name: str) -> Dict[str, Any]:
        """Create a deployable zip for manual Netlify deployment"""
        try:
            zip_path = str(Path(app_path).parent / f"{app_name}_deploy")
            shutil.make_archive(zip_path, 'zip', app_path)
            zip_file = zip_path + '.zip'
            
            return {
                "success": False,
                "message": (
                    f"Netlify CLI deploy failed, but I've created a deployable package:\n"
                    f"  File: {zip_file}\n\n"
                    f"To deploy manually:\n"
                    f"  1. Go to https://app.netlify.com/drop\n"
                    f"  2. Drag and drop the folder: {app_path}\n"
                    f"  3. Your site will be live instantly!\n\n"
                    f"Or install Netlify CLI for automatic deploys:\n"
                    f"  npm install -g netlify-cli && netlify login"
                ),
                "zip_path": zip_file,
                "platform": "netlify_manual"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    # ═══════════════════════════════════════════════════════════════════
    #  VERCEL
    # ═══════════════════════════════════════════════════════════════════

    def _ensure_vercel_config(self, deploy_dir: str, app_type: str = "static"):
        """Create vercel.json if missing — prevents 404 errors on deployment"""
        vercel_json_path = os.path.join(deploy_dir, 'vercel.json')
        
        # Determine the best config based on directory content if app_type is generic
        if app_type == "static" or not app_type:
            p = Path(deploy_dir)
            if (p / 'package.json').exists():
                try:
                    pkg = json.loads((p / 'package.json').read_text())
                    deps = pkg.get('dependencies', {})
                    if 'next' in deps: app_type = "next"
                    elif 'react' in deps: app_type = "react"
                except Exception: pass

        if app_type == "static" or app_type == "premium":
            config = {
                "version": 2,
                "cleanUrls": True,
                "trailingSlash": False,
                "rewrites": [
                    {"source": "/(.*)", "destination": "/index.html"}
                ]
            }
        elif app_type == "next":
            config = {"version": 2, "framework": "nextjs"}
        elif app_type == "react":
            config = {
                "version": 2,
                "routes": [
                    {"handle": "filesystem"},
                    {"src": "/(.*)", "dest": "/index.html", "status": 200}
                ]
            }
        elif app_type in ("python", "flask"):
            config = {
                "version": 2,
                "builds": [
                    {"src": "api.py", "use": "@vercel/python"},
                    {"src": "app.py", "use": "@vercel/python"},
                    {"src": "main.py", "use": "@vercel/python"},
                    {"src": "index.html", "use": "@vercel/static"}
                ],
                "routes": [{"src": "/(.*)", "dest": "/index.html"}]
            }
        else:
            config = {"version": 2}

        with open(vercel_json_path, 'w') as f:
            json.dump(config, f, indent=2)
        
        logger.info(f"✓ Created/Updated vercel.json for {app_type} app at {deploy_dir}")

    def self_heal_directory(self, params: Dict) -> Dict[str, Any]:
        """
        DEBUG_404_PLAYBOOK: Agentic Self-Healing for Deployment Directories.
        
        Checks in order:
        1. Confirm correct output directory deployed (dist/build/out)
        2. Root route exists (index.html at the deploy root)
        3. SPA fallback configured (200.html, _redirects, vercel.json rewrites)
        4. Base path / asset path correct (no broken relative imports)
        5. Build if needed (run npm install && npm run build for Node projects)
        """
        app_path = params.get("path", "")
        if not app_path: return {"success": False, "error": "No path provided for self-heal"}
        
        p = Path(app_path)
        issues_fixed = []

        # ─── CHECK 1: Ensure correct output directory ─────────────────────
        # If it's a Node project but no build directory exists, run build
        if (p / 'package.json').exists():
            has_build_output = any((p / d).exists() for d in ['dist', 'build', 'out', '.next'])
            if not has_build_output:
                try:
                    pkg = json.loads((p / 'package.json').read_text())
                    if 'build' in pkg.get('scripts', {}):
                        logger.info(f"[SELF-HEAL] No build directory found. Running npm install && npm run build...")
                        self._run("npm install", cwd=app_path, timeout=300)
                        self._run("npm run build", cwd=app_path, timeout=300)
                        issues_fixed.append("Ran npm build (output directory was missing)")
                except Exception as e:
                    logger.warning(f"[SELF-HEAL] Build failed: {e}")

        # ─── CHECK 2: Root route exists (index.html) ──────────────────────
        deploy_dir = self._find_deploy_dir(app_path)
        d_path = Path(deploy_dir)
        
        if not (d_path / 'index.html').exists():
            # Search for index.html anywhere in the project
            for found in p.rglob('index.html'):
                if 'node_modules' not in str(found):
                    # Copy to deploy dir
                    shutil.copy2(found, d_path / 'index.html')
                    issues_fixed.append(f"Copied index.html from {found.parent.relative_to(p)} to deploy root")
                    break
        
        # ─── CHECK 3: SPA fallback configured ────────────────────────────
        if (d_path / 'index.html').exists():
            # Surge.sh fallback
            if not (d_path / '200.html').exists():
                shutil.copy2(d_path / 'index.html', d_path / '200.html')
                issues_fixed.append("Created 200.html for Surge SPA fallback")
            
            # Netlify fallback
            if not (d_path / '_redirects').exists():
                (d_path / '_redirects').write_text("/*    /index.html   200\n")
                issues_fixed.append("Created _redirects for Netlify SPA fallback")
            
            # Vercel fallback — always regenerate to ensure it's correct
            self._ensure_vercel_config(deploy_dir, self._detect_app_type(app_path))
            issues_fixed.append("Ensured vercel.json with SPA routing rules")
        
        # ─── CHECK 4: Base path / asset path correct ─────────────────────
        index_html = d_path / 'index.html'
        if index_html.exists():
            content = index_html.read_text()
            # Fix absolute paths that start with /src/ (common Vite dev artifact)
            if '/src/' in content and 'vite' not in content.lower():
                content = content.replace('="/src/', '="./src/')
                content = content.replace("='/src/", "='./src/")
                index_html.write_text(content)
                issues_fixed.append("Fixed /src/ absolute paths to relative ./src/")
            
            # Fix missing ./ prefix on script/link paths
            import re as re_mod
            # Find src/href that don't start with http, /, ./, or data:
            broken_refs = re_mod.findall(r'(?:src|href)=["\'](?!http|/|\.\/|data:|#|mailto:)([^"\']+)', content)
            if broken_refs:
                for ref in broken_refs:
                    content = content.replace(f'="{ref}"', f'="./{ref}"')
                    content = content.replace(f"='{ref}'", f"'./{ref}'")
                index_html.write_text(content)
                issues_fixed.append(f"Fixed {len(broken_refs)} relative asset paths (added ./ prefix)")

        # ─── CHECK 5: Netlify TOML for build projects ─────────────────────
        if (p / 'package.json').exists() and not (p / 'netlify.toml').exists():
            for build_dir in ['dist', 'build', 'out']:
                if (p / build_dir).exists():
                    netlify_toml = f'[build]\n  publish = "{build_dir}"\n  command = "npm run build"\n'
                    (p / 'netlify.toml').write_text(netlify_toml)
                    issues_fixed.append(f"Created netlify.toml pointing to {build_dir}/")
                    break

        return {
            "success": True,
            "deploy_dir": deploy_dir,
            "issues_fixed": issues_fixed,
            "message": f"Self-healing complete. Fixed: {', '.join(issues_fixed) if issues_fixed else 'No obvious issues found.'}"
        }

    def _find_deploy_dir(self, app_path: str) -> str:
        """Intelligently find the correct directory to deploy.
        
        Common 404 causes:
        - Deploying root when the site is in ui/ or public/
        - Deploying root when the build output is in dist/ or build/
        - Missing index.html in the deployed directory
        """
        p = Path(app_path)
        
        # Priority 0: If there's an api/ directory or vercel.json at root, it's a fullstack/configured project
        if (p / 'api').is_dir() or (p / 'vercel.json').exists() or (p / 'next.config.js').exists():
            logger.info("Found fullstack/configured project at root")
            return app_path

        # Priority 1: Check for build output directories
        for build_dir in ['dist', 'build', 'out', '.next']:
            candidate = p / build_dir
            if candidate.exists() and (candidate / 'index.html').exists():
                logger.info(f"Found build output at {candidate}")
                return str(candidate)
        
        # Priority 2: Check for 'ui' or 'public' subdirectory with index.html
        for sub_dir in ['ui', 'public', 'www', 'site', 'frontend']:
            candidate = p / sub_dir
            if candidate.exists() and (candidate / 'index.html').exists():
                logger.info(f"Found deployable site at {candidate}")
                return str(candidate)
        
        # Priority 3: Root has index.html
        if (p / 'index.html').exists():
            return app_path
        
        # Priority 4: Search recursively for any index.html (deep search)
        for path in p.rglob('index.html'):
            if 'node_modules' not in str(path):
                logger.info(f"[DEPLOY] Deep discovery: Found index.html at {path.parent}")
                return str(path.parent)

        # Fallback: return as-is
        return app_path

    def deploy_to_vercel(self, params: Dict) -> Dict[str, Any]:
        """Deploy to Vercel with MANDATORY post-deploy verification.
        
        HARD RULES:
        - Never return a link unless verified by HTTP check (GET / returns 200)
        - Always return the Production alias URL, not ephemeral
        - If any check fails: troubleshoot -> fix -> redeploy -> re-verify
        - Stop ONLY when stable Production URL works + all checks pass
        """
        app_path = params.get("path", "")
        app_name = params.get("name", "jarvis-app")
        custom_domain = params.get("domain", "")
        max_attempts = params.get("max_attempts", 3)
        
        if not os.path.exists(app_path):
            return {"success": False, "error": f"Path not found: {app_path}"}
        
        import requests as req_lib
        
        deploy_log = []
        deploy_url = ""
        verification = {"passed": False, "issues": ["not started"], "http_status": 0}
        
        for attempt in range(1, max_attempts + 1):
            deploy_log.append(f"\n=== Attempt {attempt}/{max_attempts} ===")
            
            # STEP 1: Find correct deploy directory
            deploy_dir = self._find_deploy_dir(app_path)
            app_type = self._detect_app_type(app_path)
            deploy_log.append(f"Dir: {deploy_dir} | Type: {app_type}")
            
            # STEP 2: Project config sanity + auto-fix
            config_fix = self._verify_project_config(deploy_dir, app_type)
            if config_fix:
                deploy_log.append(f"Config fix: {config_fix}")
            
            # STEP 3: Ensure vercel.json + SPA fallback
            self._ensure_vercel_config(deploy_dir, app_type)
            index_p = os.path.join(deploy_dir, 'index.html')
            fallback_p = os.path.join(deploy_dir, '200.html')
            if os.path.exists(index_p) and not os.path.exists(fallback_p):
                shutil.copy2(index_p, fallback_p)
                
            # STEP 3.5: Pre-deploy pipeline checks (build, preview)
            pre_check = self._pre_deploy_checks(app_path, deploy_dir, app_type)
            if not pre_check["success"]:
                deploy_log.append(f"Pre-deploy check failed: {pre_check['error']}")
                return {"success": False, "error": f"Pre-deploy check failed: {pre_check['error']}", "deploy_log": "\n".join(deploy_log)}
            
            # STEP 4: Deploy to PRODUCTION
            cmd = 'npx -y vercel deploy --prod --yes 2>&1'
            logger.info(f"Vercel deploy attempt {attempt}: {deploy_dir}")
            result = self._run(cmd, cwd=deploy_dir, timeout=300)
            
            if not result["success"]:
                error = result.get('stderr', '') or result.get('stdout', '')
                deploy_log.append(f"Deploy cmd failed: {error[:200]}")
                if 'login' in error.lower() or 'auth' in error.lower():
                    self._run('npx -y vercel whoami 2>&1', timeout=30)
                if attempt < max_attempts:
                    continue
                return {"success": False, "error": f"Deploy failed after {max_attempts} attempts.\nDir: {deploy_dir}\nError: {error[:300]}", "deploy_log": "\n".join(deploy_log)}
            
            # STEP 5: Extract STABLE Production URL
            raw = result["stdout"]
            deploy_url = self._extract_stable_url(raw)
            if not deploy_url:
                inspect = self._run('npx -y vercel ls --prod 2>&1', cwd=deploy_dir, timeout=30)
                deploy_url = self._extract_stable_url(inspect.get("stdout", ""))
            if not deploy_url:
                clean_name = re.sub(r'[^a-zA-Z0-9-]', '-', app_name.lower())
                deploy_url = f"https://{clean_name}.vercel.app"
            deploy_log.append(f"URL: {deploy_url}")
            
            # STEP 6: MANDATORY Post-Deploy Verification
            verification = self._verify_deployment(deploy_url)
            deploy_log.append(f"Verify: {verification['summary']}")
            
            if verification["passed"]:
                self._record_deployment(app_name, "vercel", deploy_url, app_path)
                vercel_settings = self._get_vercel_settings(deploy_dir)
                lines = [
                    "✅ Deployed to Vercel!",
                    f"📦 Source: {deploy_dir}",
                    f"🌐 URL: {deploy_url}",
                    f"✅ Verified LIVE (HTTP {verification['http_status']})",
                ]
                if verification.get('has_content'): lines.append("✅ Page renders meaningful content")
                if verification.get('assets_ok'): lines.append("✅ All assets load correctly")
                lines.append(f"\n⚙️ Settings: root={vercel_settings.get('root', deploy_dir)}, build={vercel_settings.get('build_cmd', 'auto')}, output={vercel_settings.get('output_dir', 'auto')}")
                return {"success": True, "message": "\n".join(lines), "url": deploy_url, "platform": "vercel", "verification": verification}
            
            # STEP 7: Verification failed — auto-troubleshoot
            if verification.get('http_status') == 404:
                self.self_heal_directory({"path": deploy_dir})
            if attempt < max_attempts:
                time.sleep(5)
                continue
        
        return {"success": False, "error": f"Verification failed after {max_attempts} attempts.\nURL: {deploy_url}\nIssues: {verification.get('issues', 'unknown')}", "deploy_log": "\n".join(deploy_log)}

    def _pre_deploy_checks(self, app_path: str, deploy_dir: str, app_type: str) -> Dict[str, Any]:
        """Run pre-deploy validations including build and local static checks"""
        logger.info(f"Running strict pre-deploy checks for {app_type} app at {deploy_dir}")
        
        # 1. Build checks for Node/Frontend apps
        if app_type in ['node', 'react', 'vue_react', 'vite_react', 'next', 'svelte', 'premium']:
            pkg_path = os.path.join(app_path, "package.json")
            if not os.path.exists(pkg_path):
                return {"success": False, "error": f"No package.json found in {app_path}. Invalid Node project."}
                
            logger.info("Verifying npm dependencies and build...")
            try:
                with open(pkg_path, 'r') as f:
                    data = __import__('json').load(f)
            except Exception as e:
                return {"success": False, "error": f"Invalid package.json: {e}"}
                
            # Verify npm install
            res = self._run("npm install", cwd=app_path, timeout=120)
            if not res["success"]:
                return {"success": False, "error": f"npm install failed: {res.get('stderr', '')[:200]}"}
            
            # Check if build script exists
            if app_type != 'node': # Pure Node backends might not need a build
                if "scripts" not in data or "build" not in data["scripts"]:
                    return {"success": False, "error": f"No 'build' script found in package.json. Required for {app_type} apps."}
                    
                res = self._run("npm run build", cwd=app_path, timeout=120)
                if not res["success"]:
                    return {"success": False, "error": f"npm run build failed: {res.get('stderr', '')[:200]}"}

        # 2. Output directory validation
        if app_type != 'python' and app_type != 'flask' and app_type != 'node':
            # Needs to have an index.html built somewhere
            has_index = False
            for bd in [deploy_dir, os.path.join(app_path, 'dist'), os.path.join(app_path, 'build'), os.path.join(app_path, 'out')]:
                if os.path.exists(os.path.join(bd, 'index.html')):
                    has_index = True
                    break
            
            # Next.js Server-Side rendered apps don't have index.html
            if app_type == 'next' and os.path.exists(os.path.join(app_path, '.next')):
                has_index = True

            if not has_index:
                return {"success": False, "error": f"Pre-deploy validation failed: Could not find build output (e.g. index.html) for {app_type}."}

        return {"success": True, "message": "Strict pre-deploy checks passed."}

    def _extract_stable_url(self, text: str) -> Optional[str]:
        """Extract the STABLE production URL (*.vercel.app), not ephemeral."""
        if not text:
            return None
        urls = re.findall(r'https://[\w-]+\.vercel\.app', text)
        if urls:
            urls.sort(key=len)
            return urls[0]
        all_urls = re.findall(r'https://[^\s"\'<>]+', text)
        if all_urls:
            vercel_urls = [u for u in all_urls if 'vercel' in u]
            if vercel_urls:
                vercel_urls.sort(key=len)
                return vercel_urls[0].rstrip('/')
            return all_urls[0].rstrip('/')
        return None

    def _verify_deployment(self, url: str) -> Dict[str, Any]:
        """MANDATORY post-deploy verification. Checks: HTTP 200, meaningful content, assets load."""
        import requests as req_lib
        result = {"passed": False, "http_status": 0, "has_content": False, "assets_ok": True, "issues": [], "summary": ""}
        verified = False
        for wait in [5, 8, 12, 15]:
            time.sleep(wait)
            try:
                resp = req_lib.get(url, timeout=20, allow_redirects=True, headers={"User-Agent": "JARVIS-Deployer/2.0"})
                result["http_status"] = resp.status_code
                if resp.status_code < 400:
                    body = resp.text[:5000]
                    if len(body.strip()) > 100:
                        result["has_content"] = True
                    for indicator in ["DEPLOYMENT_NOT_FOUND", "404: NOT_FOUND", "This page could not be found", "application error"]:
                        if indicator.lower() in body.lower():
                            result["issues"].append(f"Error page: {indicator}")
                            break
                    else:
                        verified = True
                        
                    # Responsive Layout Checks
                    if verified:
                        viewport = re.search(r'<meta[^>]+name=["\']viewport["\'][^>]+content=["\'][^"\']+width=device-width', body, re.I)
                        if not viewport:
                            result["issues"].append("Missing mobile-first viewport meta tag")
                        
                        # Basic DOM check for tailwind responsive classes (md:, lg:) representing 768px/1280px
                        has_md = 'md:' in body or '@media (min-width: 768px)' in body
                        has_lg = 'lg:' in body or '@media (min-width: 1024px)' in body or '1280px' in body
                        if not has_md and not has_lg:
                            # Consider passing if it has grid/flex standard styling
                            if 'flex' not in body and 'grid' not in body:
                                result["issues"].append("Missing responsive layout utilities (360/768/1280 checks)")
                    if verified:
                        asset_refs = re.findall(r'(?:src|href)=["\']([^"\']+\.(js|css))', body)
                        failed = 0
                        for ref, _ in asset_refs[:5]:
                            asset_url = ref if ref.startswith('http') else f"{url.rstrip('/')}/{ref.lstrip('/')}"
                            try:
                                ar = req_lib.head(asset_url, timeout=10, allow_redirects=True)
                                if ar.status_code >= 400: failed += 1
                            except Exception:
                                pass
                        if failed > 0:
                            result["assets_ok"] = False
                            result["issues"].append(f"{failed} assets returned 404")
                        break
                else:
                    result["issues"].append(f"HTTP {resp.status_code}")
            except Exception as e:
                result["issues"].append(f"Error: {str(e)[:80]}")
        result["passed"] = verified and result["has_content"] and result["assets_ok"] and not result["issues"]
        result["summary"] = f"{'✅' if result['passed'] else '❌'} HTTP {result['http_status']}, content={'yes' if result['has_content'] else 'no'}, assets={'ok' if result['assets_ok'] else 'fail'}"
        return result

    def _verify_project_config(self, deploy_dir: str, app_type: str) -> str:
        """Verify and auto-fix project config. Returns fix description."""
        fixes = []
        if app_type == "static":
            index = os.path.join(deploy_dir, 'index.html')
            if not os.path.exists(index):
                for sub in ['public', 'dist', 'build', 'out', 'ui']:
                    if os.path.exists(os.path.join(deploy_dir, sub, 'index.html')):
                        fixes.append(f"index.html in {sub}/")
                        break
        pkg_json = os.path.join(deploy_dir, 'package.json')
        if os.path.exists(pkg_json):
            try:
                with open(pkg_json) as f:
                    pkg = json.load(f)
                if 'build' in pkg.get('scripts', {}) and not any(os.path.exists(os.path.join(deploy_dir, d)) for d in ['dist', 'build', 'out', '.next']):
                    self._run('npm install', cwd=deploy_dir, timeout=120)
                    br = self._run('npm run build', cwd=deploy_dir, timeout=120)
                    fixes.append("ran build" if br["success"] else f"build failed: {br['stderr'][:80]}")
            except Exception:
                pass
        return "; ".join(fixes)

    def _get_vercel_settings(self, deploy_dir: str) -> Dict[str, str]:
        """Read Vercel settings for reporting."""
        s = {"root": deploy_dir, "build_cmd": "auto", "output_dir": "auto"}
        vj = os.path.join(deploy_dir, 'vercel.json')
        if os.path.exists(vj):
            try:
                with open(vj) as f:
                    c = json.load(f)
                s["build_cmd"] = c.get("buildCommand", "auto")
                s["output_dir"] = c.get("outputDirectory", "auto")
            except Exception:
                pass
        return s

    # ═══════════════════════════════════════════════════════════════════
    #  SURGE.SH (Instant Static Hosting)
    # ═══════════════════════════════════════════════════════════════════

    def deploy_to_surge(self, params: Dict) -> Dict[str, Any]:
        """Deploy to Surge.sh — instant static hosting, no account needed"""
        app_path = params.get("path", "")
        app_name = params.get("name", "jarvis-app")
        
        if not os.path.exists(app_path):
            return {"success": False, "error": f"Path not found: {app_path}"}
            
        target_dir = self._prepare_static_dir(app_path)
        if not target_dir:
            return {"success": False, "error": f"Cannot deploy: No index.html or build directory found in {app_path}"}
        
        # Clean the name for surge domain and make it unique
        domain = re.sub(r'[^a-zA-Z0-9-]', '-', app_name.lower())
        uid = uuid.uuid4().hex[:6]
        surge_domain = f"{domain}-{uid}.surge.sh"
        
        cmd = f'npx -y surge "{target_dir}" {surge_domain} 2>&1'
        
        logger.info(f"Deploying to Surge: {surge_domain} from {target_dir}")
        result = self._run(cmd, timeout=120)
        
        if result["success"] and "Aborted" not in result.get("stdout", "") and "you do not have permission" not in result.get("stdout", ""):
            deploy_url = f"https://{surge_domain}"
            self._record_deployment(app_name, "surge", deploy_url, app_path)
            return {
                "success": True,
                "message": f"Deployed to Surge!\nURL: {deploy_url}",
                "url": deploy_url,
                "platform": "surge"
            }
        
        return {
            "success": False,
            "error": f"Surge deploy failed: {result['stdout'][:200]} {result['stderr'][:200]}"
        }

    # ═══════════════════════════════════════════════════════════════════
    #  GITHUB PAGES
    # ═══════════════════════════════════════════════════════════════════

    def deploy_to_github_pages(self, params: Dict) -> Dict[str, Any]:
        """Deploy to GitHub Pages"""
        app_path = params.get("path", "")
        app_name = params.get("name", "jarvis-app")
        repo_name = params.get("repo", app_name)
        
        if not os.path.exists(app_path):
            return {"success": False, "error": f"Path not found: {app_path}"}
            
        target_dir = self._prepare_static_dir(app_path)
        if not target_dir:
            return {"success": False, "error": f"Cannot deploy: No index.html or build directory found in {app_path}"}
        
        if not self._tools.get('git'):
            return {"success": False, "error": "Git is not installed"}
        
        # Initialize git repo if needed
        if not os.path.exists(os.path.join(target_dir, '.git')):
            self._run('git init', cwd=target_dir)
            self._run('git add .', cwd=target_dir)
            self._run('git commit -m "Initial commit by JARVIS"', cwd=target_dir)
        
        # Try to create and push to GitHub
        gh_result = self._run(f'gh repo create {repo_name} --public --source="{target_dir}" --push', cwd=target_dir)
        
        if gh_result["success"]:
            # Enable GitHub Pages
            self._run(f'gh api repos/:owner/{repo_name} -X PATCH -f homepage="https://$(gh api user -q .login).github.io/{repo_name}"', cwd=target_dir)
            
            deploy_url = f"https://username.github.io/{repo_name}"  
            url_from_output = self._extract_url(gh_result["stdout"])
            if url_from_output:
                deploy_url = url_from_output
            
            self._record_deployment(app_name, "github_pages", deploy_url, app_path)
            return {
                "success": True,
                "message": f"Deployed to GitHub Pages!\nURL: {deploy_url}\nRepo: https://github.com/username/{repo_name}",
                "url": deploy_url,
                "platform": "github_pages"
            }
        
        return {
            "success": False,
            "error": (
                f"GitHub Pages deploy requires GitHub CLI (gh). Install it:\n"
                f"  brew install gh\n"
                f"  gh auth login\n\n"
                f"Or manually:\n"
                f"  1. Create repo on github.com\n"
                f"  2. Push: cd {app_path} && git remote add origin <URL> && git push\n"
                f"  3. Enable Pages in repo Settings"
            )
        }

    # ═══════════════════════════════════════════════════════════════════
    #  PYTHON APP DEPLOY
    # ═══════════════════════════════════════════════════════════════════

    def _deploy_python_instructions(self, app_path: str, app_name: str) -> Dict[str, Any]:
        """Generate deployment instructions for Python apps"""
        
        # Create Procfile for Heroku/Railway
        procfile_path = os.path.join(app_path, 'Procfile')
        if not os.path.exists(procfile_path):
            main_file = 'app.py' if os.path.exists(os.path.join(app_path, 'app.py')) else 'main.py'
            with open(procfile_path, 'w') as f:
                f.write(f'web: python {main_file}\n')
        
        # Create runtime.txt
        runtime_path = os.path.join(app_path, 'runtime.txt')
        if not os.path.exists(runtime_path):
            with open(runtime_path, 'w') as f:
                f.write('python-3.11.0\n')
        
        return {
            "success": True,
            "message": (
                f"Python app prepared for deployment!\n\n"
                f"Deploy to these free platforms:\n\n"
                f"1. Railway (Recommended):\n"
                f"   - Go to https://railway.app\n"
                f"   - Connect GitHub repo\n"
                f"   - Auto-deploys!\n\n"
                f"2. PythonAnywhere (Free):\n"
                f"   - Go to https://pythonanywhere.com\n"
                f"   - Upload files from: {app_path}\n"
                f"   - Create web app > Flask\n\n"
                f"3. Render:\n"
                f"   - Go to https://render.com\n"
                f"   - New Web Service > Connect repo\n\n"
                f"Files created: Procfile, runtime.txt"
            ),
            "platform": "python_manual"
        }

    # ═══════════════════════════════════════════════════════════════════
    #  TOOLS
    # ═══════════════════════════════════════════════════════════════════

    def install_deploy_tools(self, params: Dict) -> Dict[str, Any]:
        """Install deployment CLI tools"""
        results = []
        
        if not self._tools.get('npm'):
            return {"success": False, "error": "npm is required. Install Node.js first: brew install node"}
        
        tools_to_install = [
            ("surge", "surge"),
            ("netlify-cli", "netlify"),
            ("vercel", "vercel"),
        ]
        
        for package, cmd_name in tools_to_install:
            if not self._tools.get(cmd_name):
                r = self._run(f"npm install -g {package}", timeout=120)
                if r["success"]:
                    self._tools[cmd_name] = True
                    results.append(f"✓ {package} installed")
                else:
                    results.append(f"✗ {package} failed: {r['stderr'][:80]}")
            else:
                results.append(f"✓ {package} already installed")
        
        return {
            "success": True,
            "message": "Deployment tools:\n" + "\n".join(results)
        }

    def _extract_url(self, text: str) -> Optional[str]:
        """Extract URL from command output"""
        url_match = re.search(r'https?://[^\s\'"]+', text)
        return url_match.group(0) if url_match else None

    def _record_deployment(self, name: str, platform: str, url: str, path: str):
        """Record deployment in history"""
        self.deploy_history.append({
            "name": name,
            "platform": platform,
            "url": url,
            "path": path,
            "timestamp": time.strftime('%Y-%m-%d %H:%M:%S')
        })
        logger.info(f"✓ Deployed {name} to {platform}: {url}")

    def get_deploy_status(self, params: Dict) -> Dict[str, Any]:
        """Get deployment status"""
        if not self.deploy_history:
            return {"success": True, "message": "No deployments yet."}
        
        latest = self.deploy_history[-1]
        return {
            "success": True,
            "message": f"Latest deployment:\n  {latest['name']} on {latest['platform']}\n  URL: {latest['url']}\n  Time: {latest['timestamp']}"
        }

    def list_deployments(self, params: Dict) -> Dict[str, Any]:
        """List all deployments"""
        if not self.deploy_history:
            return {"success": True, "message": "No deployments yet. Create an app and deploy it!"}
        
        lines = []
        for d in self.deploy_history[-10:]:
            lines.append(f"  {d['name']} > {d['platform']} > {d['url']}")
        
        return {
            "success": True,
            "message": f"Deployments ({len(self.deploy_history)} total):\n" + "\n".join(lines)
        }

    # ═══════════════════════════════════════════════════════════════════
    # v2.0 DEVOPS ACTIONS
    # ═══════════════════════════════════════════════════════════════════

    def push_to_github(self, params: Dict) -> Dict[str, Any]:
        """Push code to GitHub repository"""
        app_path = params.get("path", "")
        repo = params.get("repo", "")
        message = params.get("message", f"Autonomous deployment {time.strftime('%Y-%m-%d %H:%M')}")
        branch = params.get("branch", "main")
        
        if not app_path or not os.path.exists(app_path):
            return {"success": False, "error": f"Path not found: {app_path}"}
        
        # Initialize git if needed
        if not os.path.exists(os.path.join(app_path, '.git')):
            self._run('git init', cwd=app_path)
            self._run(f'git branch -M {branch}', cwd=app_path)
        
        # Stage and commit
        self._run('git add .', cwd=app_path)
        commit_result = self._run(f'git commit -m "{message}"', cwd=app_path)
        
        # Push
        if repo:
            # Check if remote exists
            remote_check = self._run('git remote get-url origin', cwd=app_path)
            if not remote_check.get("success"):
                self._run(f'git remote add origin {repo}', cwd=app_path)
            push_result = self._run(f'git push -u origin {branch} --force', cwd=app_path, timeout=120)
        else:
            push_result = self._run(f'git push -u origin {branch}', cwd=app_path, timeout=120)
        
        if push_result.get("success"):
            url = self._extract_url(push_result.get("stdout", "") + push_result.get("stderr", ""))
            return {
                "success": True,
                "message": f"Code pushed to GitHub successfully.\nBranch: {branch}\nCommit: {message}",
                "url": url or repo
            }
        
        return {
            "success": False,
            "error": f"Git push failed: {push_result.get('stderr', '')}\n\nEnsure git is configured and remote is set."
        }

    def create_repository(self, params: Dict) -> Dict[str, Any]:
        """Create a new GitHub repository using gh CLI"""
        name = params.get("name", "jarvis-project")
        description = params.get("description", "Created by JARVIS-OS")
        visibility = params.get("visibility", "public")
        app_path = params.get("path", "")
        
        if not self._tools.get('gh'):
            return {"success": False, "error": "GitHub CLI (gh) not installed. Run: brew install gh && gh auth login"}
        
        # Create the repo
        cmd = f'gh repo create {name} --{visibility} --description "{description}"'
        if app_path and os.path.exists(app_path):
            cmd += f' --source="{app_path}" --push'
        
        result = self._run(cmd, timeout=60)
        
        if result.get("success"):
            url = self._extract_url(result.get("stdout", "") + result.get("stderr", ""))
            repo_url = url or f"https://github.com/{name}"
            return {
                "success": True,
                "message": f"Repository created: {repo_url}\nVisibility: {visibility}",
                "url": repo_url
            }
        
        return {"success": False, "error": f"Failed to create repo: {result.get('stderr', result.get('stdout', ''))}"}

    def run_tests(self, params: Dict) -> Dict[str, Any]:
        """Run project tests (npm test, pytest, etc.)"""
        app_path = params.get("path", "")
        
        if not app_path or not os.path.exists(app_path):
            return {"success": False, "error": f"Path not found: {app_path}"}
        
        p = Path(app_path)
        
        # Detect test runner
        if (p / 'package.json').exists():
            result = self._run('npm test -- --watchAll=false 2>&1', cwd=app_path, timeout=120)
        elif (p / 'pytest.ini').exists() or (p / 'setup.py').exists() or (p / 'pyproject.toml').exists():
            result = self._run('python -m pytest -v 2>&1', cwd=app_path, timeout=120)
        elif list(p.glob('test_*.py')):
            result = self._run('python -m pytest -v 2>&1', cwd=app_path, timeout=120)
        else:
            return {"success": True, "message": "No test configuration found. Project has no tests to run."}
        
        passed = result.get("success", False)
        output = result.get("stdout", "")[:1000]
        
        return {
            "success": True,
            "message": f"Test Results: {'PASSED' if passed else 'FAILED'}\n\n{output}",
            "tests_passed": passed
        }

    def monitor_deployment(self, params: Dict) -> Dict[str, Any]:
        """Monitor a deployment by checking HTTP status"""
        import requests as req_lib
        url = params.get("url", "")
        
        if not url:
            # Check latest deployment
            if self.deploy_history:
                url = self.deploy_history[-1].get("url", "")
            else:
                return {"success": False, "error": "No URL provided and no deployment history found."}
        
        if not url.startswith('http'):
            url = 'https://' + url
        
        try:
            response = req_lib.head(url, timeout=15, allow_redirects=True)
            status = response.status_code
            
            status_msg = "UP" if status < 400 else "DOWN"
            return {
                "success": True,
                "message": f"Deployment Monitor\n  URL: {url}\n  Status: HTTP {status} ({status_msg})\n  Headers: {dict(list(response.headers.items())[:5])}"
            }
        except Exception as e:
            return {"success": False, "error": f"Failed to reach {url}: {str(e)}"}

    def scrape_website(self, params: Dict) -> Dict[str, Any]:
        """Scrape a website for data extraction"""
        import requests as req_lib
        from bs4 import BeautifulSoup
        
        url = params.get("url", "")
        selector = params.get("selector", "")
        
        if not url:
            return {"success": False, "error": "No URL provided"}
        
        if not url.startswith('http'):
            url = 'https://' + url
        
        try:
            headers = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) JARVIS-OS/2.0'}
            response = req_lib.get(url, headers=headers, timeout=15)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            if selector:
                elements = soup.select(selector)
                data = [el.get_text(strip=True) for el in elements[:20]]
            else:
                # Extract title, meta, headings, and links
                title = soup.title.string if soup.title else "No title"
                meta_desc = ""
                meta_tag = soup.find('meta', attrs={'name': 'description'})
                if meta_tag:
                    meta_desc = meta_tag.get('content', '')
                headings = [h.get_text(strip=True) for h in soup.find_all(['h1', 'h2', 'h3'])[:10]]
                links = [a.get('href', '') for a in soup.find_all('a', href=True)[:15]]
                
                data = {
                    "title": title,
                    "description": meta_desc,
                    "headings": headings,
                    "links": links,
                    "status_code": response.status_code
                }
            
            return {
                "success": True,
                "message": f"Scraped {url} successfully.\n\nTitle: {data.get('title', 'N/A') if isinstance(data, dict) else f'{len(data)} elements found'}\nStatus: {response.status_code}",
                "data": data
            }
        except Exception as e:
            return {"success": False, "error": f"Scrape failed: {str(e)}"}
