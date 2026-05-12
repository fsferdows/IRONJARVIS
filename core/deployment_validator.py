import subprocess
import re
import urllib.request
import logging

logger = logging.getLogger(__name__)

class DeployValidator:
    """Verifies URLs mathematically from deploy outputs instead of hallucinating."""
    
    def __init__(self):
        # Matches Vercel, Netlify, Surge, GitHub Pages or custom localhost
        self.url_pattern = re.compile(
            r'https?://(?:www\.)?[-a-zA-Z0-9@:%._\+~#=]{1,256}\.[a-zA-Z0-9()]{1,6}\b(?:[-a-zA-Z0-9()@:%_\+.~#?&//=]*)'
        )

    def extract_url_from_stdout(self, stdout: str) -> str:
        """Scan stdout for deployment URLs."""
        if not stdout:
            return None
        matches = self.url_pattern.findall(stdout)
        if matches:
            # Vercel often outputs `.vercel.app`. Netlify outputs `.netlify.app`. Returns first valid prod URL
            return matches[0] if len(matches) > 0 else None
        return None

    def verify_http_200(self, url: str) -> bool:
        """Real HTTP check against the destination URL. No 404s allowed."""
        if not url:
            return False
            
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=10) as response:
                status = response.getcode()
                if status in (200, 301, 302, 304, 307, 308):
                    logger.info(f"[Validator] SUCCESS: {url} returned HTTP {status}")
                    return True
                else:
                    logger.warning(f"[Validator] FAILURE: {url} returned HTTP {status}")
                    return False
        except Exception as e:
            logger.error(f"[Validator] ERROR verifying URL: {url} | {e}")
            return False

    def validate_deployment(self, provider: str, command: str, working_dir: str) -> dict:
        """Executes a deploy and mathematically ensures it works."""
        logger.info(f"Deploying to {provider} via: `{command}`")
        try:
            result = subprocess.run(
                command,
                shell=True,
                cwd=working_dir,
                capture_output=True,
                text=True,
                timeout=120
            )
            
            output = result.stdout + result.stderr
            url = self.extract_url_from_stdout(output)
            
            if not url:
                return {
                    "deployment_status": "failed",
                    "error": "Could not extract deploy URL from stdout.",
                    "cli_output": output[-500:]
                }
                
            is_verified = self.verify_http_200(url)
            
            if is_verified:
                return {
                    "deployment_status": "success",
                    "url": url,
                    "verification": "HTTP 200 OK verified"
                }
            else:
                return {
                    "deployment_status": "failed",
                    "error": "URL deployed but returned non-200 status code.",
                    "url": url
                }
                
        except subprocess.TimeoutExpired:
            return {
                "deployment_status": "failed",
                "error": "Deployment timed out."
            }
        except Exception as e:
            return {
                "deployment_status": "failed",
                "error": f"Exception thrown during deploy: {str(e)}"
            }
