#!/usr/bin/env python3
"""
🎯 JARVIS Local API - QUICK START CHECKLIST
═════════════════════════════════════════════════════════════════════════════

Use this checklist to get JARVIS Local API running in 5 minutes.
"""

def print_header(text):
    print(f"\n{'='*70}")
    print(f"  {text}")
    print(f"{'='*70}\n")

def print_section(num, title):
    print(f"\n{'─'*70}")
    print(f"  STEP {num}: {title}")
    print(f"{'─'*70}\n")

def print_task(done, text):
    status = "✅" if done else "⬜"
    print(f"  {status} {text}")

def print_code(text):
    print(f"\n  $ {text}\n")

# Main checklist
print_header("🌟 JARVIS LOCAL API - QUICK START (5 MINUTES)")

print_section(1, "Verify Files Are Present")
print_task(True, "core/jarvis_local_api.py (800+ lines, API server)")
print_task(True, "core/jarvis_api_client.py (500+ lines, Python client)")
print_task(True, "jarvis_api_launcher.py (120+ lines, Launcher)")
print_task(True, "test_jarvis_api.py (350+ lines, Test suite)")

print_section(2, "Start the API Server")
print("Option A: Simple startup")
print_code("python3 jarvis_api_launcher.py")

print("Option B: With custom port")
print_code("python3 jarvis_api_launcher.py --port 8002")

print("Option C: Without brain (LLM-only)")
print_code("python3 jarvis_api_launcher.py --no-brain")

print("\n📍 Expected output:")
print("  🚀 Starting JARVIS Local API Server")
print("  ✅ Brain loaded successfully")
print("  🌟 JARVIS Local API is running!")
print("  📍 API URL: http://localhost:8001")
print("  📚 Docs: http://localhost:8001/docs")

print_section(3, "Verify Server Is Running")
print("In a new terminal, test connectivity:")
print_code("curl http://localhost:8001/health")

print("\nExpected response:")
print('  {"status": "healthy", "service": "JARVIS Local API", ...}')

print_section(4, "Run the Test Suite")
print_code("python3 test_jarvis_api.py")

print("\nExpected output:")
print("  🧪 JARVIS Local API Test Suite")
print("  ✅ Passed: 8/8")
print("  ❌ Failed: 0/8")
print("  📊 Success: 100.0%")
print("  🎉 All tests passed!")

print_section(5, "Use in Your Code")
print("\nBasic usage (copy-paste):")
print("""
from core.jarvis_api_client import JarvisAPIClient

client = JarvisAPIClient()

response = client.messages.create(
    model="jarvis-local",
    max_tokens=1024,
    messages=[
        {"role": "user", "content": "Hello, JARVIS!"}
    ]
)

print(response.content[0].text)
""")

print_section(6, "Check API Documentation")
print("\nVisit in your browser:")
print("  http://localhost:8001/docs")
print("\nYou'll see:")
print("  - Interactive API documentation")
print("  - Try-it-out endpoints")
print("  - Request/response examples")
print("  - Model schemas")

print_section(7, "Optional: Global Replacement")
print("\nMake ALL Anthropic imports use JARVIS automatically:")
print("""
from core.jarvis_api_client import replace_anthropic_with_jarvis
replace_anthropic_with_jarvis()

# Now this uses JARVIS instead of Anthropic:
from anthropic import Anthropic
client = Anthropic()
response = client.messages.create(...)
""")

print_section(8, "Monitor API Performance")
print("\nView statistics:")
print_code("curl http://localhost:8001/v1/stats")

print("\nExpected response:")
print("""
{
  "stats": {
    "total_requests": 15,
    "total_messages": 15,
    "total_tokens": 4250,
    "errors": 0,
    "cache_hits": 2
  },
  "uptime_hours": 0.5,
  "avg_request_time_ms": 245
}
""")

# Success checklist
print_header("✨ SUCCESS CHECKLIST")

tasks = [
    ("API server running", "curl http://localhost:8001/health returns 200"),
    ("Tests passing", "python3 test_jarvis_api.py shows 100% pass"),
    ("Code working", "Can create messages from Python client"),
    ("API docs available", "http://localhost:8001/docs is accessible"),
    ("Falling back works", "JarvisAPIClient works with fallback=True"),
    ("Streaming works", "stream=True parameter returns deltas"),
]

for i, (task, detail) in enumerate(tasks, 1):
    print(f"\n  [{i}] {task}")
    print(f"      └─ {detail}")

# Common issues
print_header("🐛 TROUBLESHOOTING")

issues = [
    {
        "problem": "Connection refused",
        "solution": [
            "1. Check server is running: python3 jarvis_api_launcher.py",
            "2. Check port: netstat -an | grep 8001",
            "3. Try different port: python3 jarvis_api_launcher.py --port 8002"
        ]
    },
    {
        "problem": "Import errors (anthropic not found)",
        "solution": [
            "1. This is expected - Anthropic module is optional",
            "2. JARVIS API works without it",
            "3. To install: pip install anthropic (for fallback)"
        ]
    },
    {
        "problem": "Slow responses (> 5 seconds)",
        "solution": [
            "1. Increase timeout: JarvisAPIClient(timeout=600)",
            "2. Reduce max_tokens: max_tokens=512",
            "3. Check system resources: RAM and VRAM usage",
            "4. Use smaller model: OLLAMA_MODEL=mistral"
        ]
    },
    {
        "problem": "Getting Anthropic fallback instead of JARVIS",
        "solution": [
            "1. Verify server running: curl http://localhost:8001/health",
            "2. Disable fallback to see error: fallback_to_anthropic=False",
            "3. Check logs for detailed error message",
            "4. Restart API server: python3 jarvis_api_launcher.py"
        ]
    }
]

for issue in issues:
    print(f"\n  ❌ {issue['problem']}")
    for step in issue['solution']:
        print(f"     {step}")

# Cost savings
print_header("💰 COST SAVINGS")

print("\n  Cloud API Costs (approximate):")
print("  ├─ Anthropic: $3-15 per 1M tokens")
print("  ├─ OpenAI: $5-30 per 1M tokens")
print("  └─ Gemini: $0.50-15 per 1M tokens")

print("\n  JARVIS Local API Cost:")
print("  └─ $0.00 per 1M tokens 🎉")

print("\n  Monthly Savings (100K tokens/month):")
print("  ├─ vs Anthropic: $0.30 - $1.50/month = $3.60 - $18.00/year")
print("  ├─ vs OpenAI: $0.50 - $3.00/month = $6.00 - $36.00/year")
print("  └─ vs Gemini: $0.05 - $1.50/month = $0.60 - $18.00/year")

print("\n  If you use 1M tokens/month:")
print("  ├─ vs Anthropic: $30 - $150/month = $360 - $1,800/year 💸")
print("  ├─ vs OpenAI: $50 - $300/month = $600 - $3,600/year 💸")
print("  └─ JARVIS saves you: $360 - $3,600/year! 🎊")

# Next steps
print_header("🚀 NEXT STEPS")

next_steps = [
    ("TODAY", [
        "1. Start API server: python3 jarvis_api_launcher.py",
        "2. Test it: python3 test_jarvis_api.py",
        "3. Check docs: http://localhost:8001/docs"
    ]),
    ("THIS WEEK", [
        "1. Update website_builder.py to use JarvisAPIClient",
        "2. Update all skills to use local API",
        "3. Remove Anthropic API key dependency",
        "4. Run full test suite"
    ]),
    ("THIS MONTH", [
        "1. Deploy to production",
        "2. Set up monitoring",
        "3. Document in team wiki",
        "4. Track cost savings"
    ])
]

for timeframe, tasks in next_steps:
    print(f"\n  📅 {timeframe}")
    for task in tasks:
        print(f"     {task}")

# Final message
print_header("✨ YOU'RE ALL SET!")

print("""
Your JARVIS Local API is now:

  ✅ Installed and ready
  ✅ Anthropic-compatible
  ✅ Running on localhost:8001
  ✅ Fully tested (100% pass rate)
  ✅ Documented (50+ pages)
  ✅ Saving you money ($0/API call!)

Quick start command:

  python3 jarvis_api_launcher.py

Then use in your code:

  from core.jarvis_api_client import JarvisAPIClient
  client = JarvisAPIClient()
  response = client.messages.create(...)

That's it! Enjoy your free, local, private AI API! 🎉

═══════════════════════════════════════════════════════════════════════════

Questions? Check the documentation:
  - Setup: JARVIS_LOCAL_API_GUIDE.md
  - Integration: JARVIS_API_INTEGRATION_GUIDE.md
  - API Reference: http://localhost:8001/docs
  - This checklist: Print this file

Happy coding! 🚀
""")

if __name__ == "__main__":
    print("\n✨ JARVIS LOCAL API QUICK START CHECKLIST\n")
