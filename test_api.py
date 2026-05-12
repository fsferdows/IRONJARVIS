#!/usr/bin/env python3
"""
JARVIS API Testing Script
=========================
Test all API endpoints and verify functionality.
"""

import sys
import json
import requests
from typing import Dict, Any, Optional

# Configuration
API_BASE_URL = "http://localhost:8000"
API_KEY = "test-key-12345"  # Change to your API key
TIMEOUT = 30

class APITester:
    def __init__(self, base_url: str, api_key: str):
        self.base_url = base_url
        self.api_key = api_key
        self.session = requests.Session()
        self.results = []
        
    def headers(self, include_auth: bool = True) -> Dict[str, str]:
        """Get request headers."""
        headers = {"Content-Type": "application/json"}
        if include_auth:
            headers["X-API-Key"] = self.api_key
        return headers
    
    def test(self, method: str, endpoint: str, data: Optional[Dict] = None, 
             auth: bool = True, expect_status: int = 200) -> bool:
        """Test a single endpoint."""
        url = f"{self.base_url}{endpoint}"
        test_name = f"{method} {endpoint}"
        
        try:
            if method == "GET":
                resp = self.session.get(url, headers=self.headers(auth), timeout=TIMEOUT)
            elif method == "POST":
                resp = self.session.post(url, headers=self.headers(auth), json=data, timeout=TIMEOUT)
            else:
                return False
                
            success = resp.status_code == expect_status
            status_text = "✅" if success else "❌"
            
            print(f"{status_text} {test_name}")
            if not success:
                print(f"   Expected {expect_status}, got {resp.status_code}")
                try:
                    print(f"   Response: {resp.json()}")
                except:
                    print(f"   Response: {resp.text[:200]}")
            
            self.results.append((test_name, success))
            return success
            
        except Exception as e:
            print(f"❌ {test_name}")
            print(f"   Error: {str(e)}")
            self.results.append((test_name, False))
            return False
    
    def print_summary(self):
        """Print test summary."""
        total = len(self.results)
        passed = sum(1 for _, result in self.results if result)
        
        print("\n" + "="*60)
        print(f"RESULTS: {passed}/{total} tests passed")
        print("="*60)
        
        if passed == total:
            print("✅ All tests passed!")
        else:
            print("\nFailed tests:")
            for name, result in self.results:
                if not result:
                    print(f"  - {name}")

def main():
    print("╔════════════════════════════════════════════════════════════╗")
    print("║               JARVIS API TEST SUITE                         ║")
    print("╚════════════════════════════════════════════════════════════╝\n")
    
    # Check if server is running
    try:
        resp = requests.get(f"{API_BASE_URL}/health", timeout=5)
        print(f"✅ API server found at {API_BASE_URL}\n")
    except:
        print(f"❌ Cannot connect to API server at {API_BASE_URL}")
        print("Start the server with: PYTHONPATH=. uvicorn jarvis_api.main:app --host 0.0.0.0 --port 8000")
        return 1
    
    tester = APITester(API_BASE_URL, API_KEY)
    
    print("Testing endpoints...\n")
    
    # Health (no auth required)
    print("📋 Health & System:")
    tester.test("GET", "/health", auth=False, expect_status=200)
    tester.test("GET", "/system/status", auth=True, expect_status=200)
    tester.test("GET", "/system/config-safe", auth=True, expect_status=200)
    tester.test("GET", "/system/providers", auth=True, expect_status=200)
    
    # Chat
    print("\n💬 Chat:")
    tester.test("POST", "/chat", data={
        "message": "Hello JARVIS!",
        "user_id": "test-user",
        "session_id": "test-session-001",
        "metadata": {}
    }, auth=True, expect_status=200)
    
    # Agent Tasks
    print("\n🤖 Agent Tasks:")
    tester.test("GET", "/agent/tasks", auth=True, expect_status=200)
    
    # Run agent task
    task_response = tester.session.post(
        f"{API_BASE_URL}/agent/run",
        headers=tester.headers(True),
        json={"goal": "Test task", "user_id": "test-user", "context": {}},
        timeout=TIMEOUT
    )
    if task_response.status_code == 200:
        task_id = task_response.json().get("task_id")
        print(f"✅ POST /agent/run (created task: {task_id})")
        tester.results.append(("POST /agent/run", True))
        
        # Check task status
        if task_id:
            tester.test("GET", f"/agent/task/{task_id}", auth=True, expect_status=200)
    else:
        print(f"❌ POST /agent/run (status {task_response.status_code})")
        tester.results.append(("POST /agent/run", False))
    
    # Memory
    print("\n🧠 Memory:")
    tester.test("GET", "/memory/search?query=test&limit=5", auth=True, expect_status=200)
    tester.test("POST", "/memory/save", data={
        "fact": "Test fact",
        "category": "test",
        "ttl_hours": 24
    }, auth=True, expect_status=200)
    
    # Tools
    print("\n🔧 Tools:")
    tester.test("GET", "/tools/list", auth=True, expect_status=200)
    
    # Monitoring
    print("\n📊 Monitoring:")
    tester.test("GET", "/monitor/logs?lines=10", auth=True, expect_status=200)
    tester.test("GET", "/monitor/metrics", auth=True, expect_status=200)
    
    # Auth test
    print("\n🔐 Authentication:")
    tester.test("GET", "/system/status", auth=False, expect_status=401)
    
    tester.print_summary()
    
    return 0 if all(result for _, result in tester.results) else 1

if __name__ == "__main__":
    sys.exit(main())
