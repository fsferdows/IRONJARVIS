import os
import sys
import time
import requests
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from utils.api_client import api

def text_bold(s): return f"\033[1m{s}\033[0m"
def text_green(s): return f"\033[32m{s}\033[0m"
def text_red(s): return f"\033[31m{s}\033[0m"

def test_health():
    print(text_bold("1. Testing API Gateway Health..."))
    res = api.check_health()
    if res.get("status") == "ok":
        print(text_green("✓ Health OK\n"))
        return True
    print(text_red(f"✗ Health Failed: {res}\n"))
    return False

def test_chat():
    print(text_bold("2. Testing Chat / Voice Gateway Flow..."))
    res = api.process_chat("Who is Iron Man?", user_id="tester", metadata={"source": "test_script"})
    if res.get("success"):
        print(text_green(f"✓ Chat OK. Response: {res['response'][:60]}...\n"))
        return True
    print(text_red(f"✗ Chat Failed: {res}\n"))
    return False

def test_memory():
    print(text_bold("3. Testing Memory / Context Search..."))
    res = api.search_memory("Iron Man", top_k=2)
    if res.get("success"):
        print(text_green(f"✓ Memory OK. Results: {len(res.get('results', []))}\n"))
        return True
    print(text_red(f"✗ Memory Failed: {res}\n"))
    return False

def test_system_status():
    print(text_bold("4. Testing System Diagnostics / HUD Flow..."))
    res = api.get_system_status()
    if res.get("success"):
        print(text_green(f"✓ System Status OK. State: {res.get('status')}\n"))
        return True
    print(text_red(f"✗ System Status Failed: {res}\n"))
    return False

if __name__ == "__main__":
    print(text_bold("=== JARVIS API INTEGRATION TESTS ===\n"))
    
    # Check if API is running
    try:
        requests.get(api.api_url + "/health", timeout=2)
    except requests.exceptions.ConnectionError:
        print(text_red("API Gateway is offline. Start the gateway first:"))
        print(text_bold("PYTHONPATH=. uvicorn jarvis_api.main:app --host 0.0.0.0 --port 8100\n"))
        sys.exit(1)

    all_passed = all([
        test_health(),
        test_chat(),
        test_memory(),
        test_system_status()
    ])
    
    if all_passed:
        print(text_green("\n=== ALL INTEGRATION TESTS PASSED ==="))
    else:
        print(text_red("\n=== SOME TESTS FAILED ==="))
        sys.exit(1)
