"""
JARVIS API Integration Guide
═════════════════════════════════════════════════════════════════════════════

This file shows how to integrate the local JARVIS API with existing code
that currently uses cloud providers (Anthropic, OpenAI, Gemini, etc).

Replace expensive cloud API calls with your local JARVIS instance!
"""

# ═══════════════════════════════════════════════════════════════════════════

# 1. WEBSITE BUILDER INTEGRATION (Primary Use Case)

# ═══════════════════════════════════════════════════════════════════════════

# BEFORE (Using Anthropic - costs money):

# ──────────────────────────────────────

def parse_brief_with_anthropic(brief: str) -> dict:
"""Parse website brief using Anthropic API (COSTS MONEY)"""
try:
import anthropic
client = anthropic.Anthropic(api_key="sk-ant-...")

        response = client.messages.create(
            model="claude-3-sonnet-20240229",
            max_tokens=1024,
            messages=[{
                "role": "user",
                "content": f"Extract website details from: {brief}"
            }]
        )
        return json.loads(response.content[0].text)
    except Exception as e:
        return {"error": str(e)}

# AFTER (Using JARVIS API - FREE!):

# ────────────────────────────────

def parse_brief_with_jarvis(brief: str) -> dict:
"""Parse website brief using local JARVIS API (FREE!)"""
from core.jarvis_api_client import JarvisAPIClient

    client = JarvisAPIClient()  # Connects to localhost:8001

    response = client.messages.create(
        model="jarvis-local",
        max_tokens=1024,
        messages=[{
            "role": "user",
            "content": f"Extract website details from: {brief}"
        }]
    )

    try:
        return json.loads(response.content[0].text)
    except:
        return {"error": response.content[0].text}

# ═══════════════════════════════════════════════════════════════════════════

# 2. CODE GENERATION SKILL INTEGRATION

# ═══════════════════════════════════════════════════════════════════════════

# BEFORE (Using Gemini/OpenAI - costs money):

# ───────────────────────────────────────────

class OldCodeGeneratorSkill:
def generate_code(self, description: str, language: str = "python") -> str:
"""Generate code using cloud API"""
import google.generativeai as genai

        genai.configure(api_key="your-gemini-key")
        model = genai.GenerativeModel("gemini-pro")

        response = model.generate_content(
            f"Generate {language} code for: {description}"
        )
        return response.text

# AFTER (Using JARVIS API - FREE!):

# ──────────────────────────────────

class NewCodeGeneratorSkill:
def **init**(self):
from core.jarvis_api_client import JarvisAPIClient
self.client = JarvisAPIClient()

    def generate_code(self, description: str, language: str = "python") -> str:
        """Generate code using local JARVIS API"""

        response = self.client.messages.create(
            model="jarvis-local",
            max_tokens=2048,
            system=f"You are an expert {language} developer. Generate clean, working code.",
            messages=[{
                "role": "user",
                "content": f"Generate {language} code for: {description}"
            }]
        )

        return response.content[0].text

# ═══════════════════════════════════════════════════════════════════════════

# 3. BRAIN.PY INTEGRATION (Main AI Brain)

# ═══════════════════════════════════════════════════════════════════════════

# In core/brain.py, replace Anthropic calls with JARVIS:

"""

# OLD (in brain.py - lines ~300-350):

def \_query_anthropic_api(self, prompt: str, system_message: str = "") -> str:
try:
import anthropic
client = anthropic.Anthropic(api_key=self.ANTHROPIC_KEY)
response = client.messages.create(
model="claude-3-sonnet-20240229",
max_tokens=1024,
system=system_message,
messages=[{"role": "user", "content": prompt}]
)
return response.content[0].text
except Exception as e:
logger.error(f"Anthropic API error: {e}")
return ""

# NEW (in brain.py - lines ~300-350):

def \_query_jarvis_api(self, prompt: str, system_message: str = "") -> str:
try:
from core.jarvis_api_client import JarvisAPIClient
client = JarvisAPIClient() # Uses local API
response = client.messages.create(
model="jarvis-local",
max_tokens=1024,
system=system_message,
messages=[{"role": "user", "content": prompt}]
)
return response.content[0].text
except Exception as e:
logger.error(f"JARVIS API error: {e}")
return ""

# Then update all calls:

# response_text = self.\_query_anthropic_api(...) # OLD

# response_text = self.\_query_jarvis_api(...) # NEW

"""

# ═══════════════════════════════════════════════════════════════════════════

# 4. GLOBAL REPLACEMENT (Easiest Method)

# ═══════════════════════════════════════════════════════════════════════════

"""
In jarvis.py or launcher.py, add at the very top:

    from core.jarvis_api_client import replace_anthropic_with_jarvis
    replace_anthropic_with_jarvis()

    # Now all "from anthropic import Anthropic" will use JARVIS!
    # No other changes needed!

"""

# ═══════════════════════════════════════════════════════════════════════════

# 5. SKILLS INTEGRATION EXAMPLES

# ═══════════════════════════════════════════════════════════════════════════

# In skills/coding_assistant.py:

class CodingAssistant:
def **init**(self, brain_ref=None):
self.brain = brain_ref
from core.jarvis_api_client import JarvisAPIClient
self.api_client = JarvisAPIClient()

    def debug_code(self, code: str, error: str) -> str:
        """Debug code using local JARVIS API"""
        response = self.api_client.messages.create(
            model="jarvis-local",
            max_tokens=1024,
            system="You are an expert debugger. Analyze the code and error.",
            messages=[{
                "role": "user",
                "content": f"Code:\n{code}\n\nError:\n{error}"
            }]
        )
        return response.content[0].text

    def review_code(self, code: str) -> str:
        """Review code quality"""
        response = self.api_client.messages.create(
            model="jarvis-local",
            max_tokens=2048,
            system="You are a code reviewer. Provide constructive feedback.",
            messages=[{
                "role": "user",
                "content": f"Review this code:\n{code}"
            }]
        )
        return response.content[0].text

# In skills/nlp_engine.py:

class NLPEngine:
def **init**(self):
from core.jarvis_api_client import JarvisAPIClient
self.client = JarvisAPIClient()

    def analyze_sentiment(self, text: str) -> dict:
        """Analyze sentiment of text"""
        response = self.client.messages.create(
            model="jarvis-local",
            max_tokens=256,
            system="Analyze sentiment. Return: {sentiment, score, explanation}",
            messages=[{"role": "user", "content": text}]
        )
        try:
            return json.loads(response.content[0].text)
        except:
            return {"sentiment": "neutral", "score": 0.5}

    def extract_entities(self, text: str) -> dict:
        """Extract named entities"""
        response = self.client.messages.create(
            model="jarvis-local",
            max_tokens=512,
            system="Extract named entities. Return JSON: {persons, places, organizations}",
            messages=[{"role": "user", "content": text}]
        )
        try:
            return json.loads(response.content[0].text)
        except:
            return {"persons": [], "places": [], "organizations": []}

# ═══════════════════════════════════════════════════════════════════════════

# 6. STREAMING INTEGRATION

# ═══════════════════════════════════════════════════════════════════════════

def stream_response_from_jarvis(prompt: str) -> str:
"""Stream response in real-time from JARVIS API"""
from core.jarvis_api_client import JarvisAPIClient

    client = JarvisAPIClient()

    response = client.messages.create(
        model="jarvis-local",
        max_tokens=2048,
        messages=[{"role": "user", "content": prompt}],
        stream=True  # Enable streaming
    )

    # Print response as it streams
    full_text = ""
    for delta in response:
        if hasattr(delta, 'text'):
            print(delta.text, end="", flush=True)
            full_text += delta.text

    print()  # New line
    return full_text

# ═══════════════════════════════════════════════════════════════════════════

# 7. MULTI-TURN CONVERSATION

# ═══════════════════════════════════════════════════════════════════════════

def multi_turn_conversation():
"""Have a multi-turn conversation with JARVIS API"""
from core.jarvis_api_client import JarvisAPIClient

    client = JarvisAPIClient()

    messages = [
        {"role": "user", "content": "What is machine learning?"}
    ]

    # Turn 1
    print("\n🤖 JARVIS:")
    response = client.messages.create(
        model="jarvis-local",
        max_tokens=512,
        messages=messages
    )
    answer = response.content[0].text
    print(answer)

    # Add to conversation
    messages.append({"role": "assistant", "content": answer})

    # Turn 2
    print("\n👤 User:")
    user_input = "How does it differ from deep learning?"
    print(user_input)
    messages.append({"role": "user", "content": user_input})

    print("\n🤖 JARVIS:")
    response = client.messages.create(
        model="jarvis-local",
        max_tokens=512,
        messages=messages
    )
    answer = response.content[0].text
    print(answer)

# ═══════════════════════════════════════════════════════════════════════════

# 8. ERROR HANDLING & FALLBACK

# ═══════════════════════════════════════════════════════════════════════════

def robust_api_call(prompt: str, system: str = "") -> str:
"""Make API call with intelligent fallback"""
from core.jarvis_api_client import JarvisAPIClient

    # Initialize with fallback enabled
    client = JarvisAPIClient(
        fallback_to_anthropic=True,
        fallback_api_key="sk-ant-..."  # Your Anthropic key
    )

    try:
        response = client.messages.create(
            model="jarvis-local",
            max_tokens=1024,
            system=system,
            messages=[{"role": "user", "content": prompt}]
        )

        # Check if JARVIS was used
        if "jarvis" in response.model.lower():
            print("✅ Using JARVIS (FREE)")
        else:
            print("📡 Using fallback provider (may incur costs)")

        return response.content[0].text

    except ConnectionError:
        print("❌ JARVIS API unavailable, using fallback")
        # Falls back to Anthropic automatically
        raise

# ═══════════════════════════════════════════════════════════════════════════

# 9. BATCH PROCESSING

# ═══════════════════════════════════════════════════════════════════════════

def batch_process_texts(texts: list) -> list:
"""Process multiple texts efficiently"""
from core.jarvis_api_client import JarvisAPIClient

    client = JarvisAPIClient()
    results = []

    for i, text in enumerate(texts):
        print(f"Processing {i+1}/{len(texts)}...")

        response = client.messages.create(
            model="jarvis-local",
            max_tokens=512,
            messages=[{"role": "user", "content": text}]
        )

        results.append(response.content[0].text)

    return results

# ═══════════════════════════════════════════════════════════════════════════

# 10. SETUP CHECKLIST

# ═══════════════════════════════════════════════════════════════════════════

"""
✅ INTEGRATION CHECKLIST

1. Start JARVIS API Server:
   □ python3 launcher.py --mode api
   □ Verify: curl http://localhost:8001/health
2. Update your code:
   □ Replace Anthropic imports with JarvisAPIClient
   □ Or use global shim: replace_anthropic_with_jarvis()
3. Test integration:
   □ Run simple test: python3 test_jarvis_api.py
   □ Check logs for errors
   □ Monitor API stats: curl http://localhost:8001/v1/stats
4. Monitor costs:
   □ Track API usage: $0 for JARVIS vs $0.50+ for Anthropic
   □ Monthly savings: Hundreds of dollars!
5. Optional improvements:
   □ Set up remote access for team
   □ Configure rate limiting
   □ Add monitoring dashboard
   □ Set up backups

🎯 IMMEDIATE NEXT STEPS

1. In your code, replace:
   from anthropic import Anthropic

   With:
   from core.jarvis_api_client import JarvisAPIClient

2. Update API calls:
   Old: client = Anthropic(api_key="sk-ant-...")
   New: client = JarvisAPIClient()
3. Everything else stays the same!
   response = client.messages.create(...) # Same interface
   """

if **name** == "**main**":
print(**doc**)
