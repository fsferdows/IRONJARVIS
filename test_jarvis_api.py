#!/usr/bin/env python3
"""
JARVIS Local API - Test Suite
═════════════════════════════════════════════════════════════════════════════

Test your JARVIS API server implementation.

Run with: python3 test_jarvis_api.py
"""

import requests
import json
import time
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

logger = print  # Simple logging


class JarvisAPITester:
    """Test JARVIS API implementation"""
    
    def __init__(self, api_url: str = "http://localhost:8001", api_key: str = "local-jarvis-key"):
        self.api_url = api_url.rstrip("/")
        self.api_key = api_key
        self.headers = {"Authorization": f"Bearer {api_key}"}
        self.results = []
        self.passed = 0
        self.failed = 0
    
    def test_health(self):
        """Test health endpoint"""
        print("\n🏥 Testing health endpoint...")
        try:
            response = requests.get(f"{self.api_url}/health", timeout=5)
            if response.status_code == 200:
                data = response.json()
                print(f"   ✅ Status: {data.get('status')}")
                self.passed += 1
            else:
                print(f"   ❌ Status code: {response.status_code}")
                self.failed += 1
        except Exception as e:
            print(f"   ❌ Error: {e}")
            self.failed += 1
    
    def test_simple_message(self):
        """Test simple message creation"""
        print("\n💬 Testing simple message...")
        try:
            payload = {
                "model": "jarvis-local",
                "max_tokens": 100,
                "messages": [
                    {"role": "user", "content": "Say 'Hello!' and nothing else."}
                ]
            }
            
            response = requests.post(
                f"{self.api_url}/v1/messages",
                json=payload,
                headers=self.headers,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                content = data.get("content", [])
                if content and content[0].get("text"):
                    print(f"   ✅ Response: {content[0]['text'][:50]}...")
                    print(f"   ✅ Tokens: {data['usage'].get('output_tokens')}")
                    self.passed += 1
                else:
                    print(f"   ❌ Invalid content format")
                    self.failed += 1
            else:
                print(f"   ❌ Status: {response.status_code}")
                print(f"      {response.text[:200]}")
                self.failed += 1
        except Exception as e:
            print(f"   ❌ Error: {e}")
            self.failed += 1
    
    def test_system_message(self):
        """Test with system message"""
        print("\n🎭 Testing system message...")
        try:
            payload = {
                "model": "jarvis-local",
                "max_tokens": 100,
                "system": "You are a helpful assistant named JARVIS.",
                "messages": [
                    {"role": "user", "content": "What's your name?"}
                ]
            }
            
            response = requests.post(
                f"{self.api_url}/v1/messages",
                json=payload,
                headers=self.headers,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get("content"):
                    print(f"   ✅ Response received")
                    self.passed += 1
                else:
                    print(f"   ❌ No content")
                    self.failed += 1
            else:
                print(f"   ❌ Status: {response.status_code}")
                self.failed += 1
        except Exception as e:
            print(f"   ❌ Error: {e}")
            self.failed += 1
    
    def test_multi_turn(self):
        """Test multi-turn conversation"""
        print("\n🔄 Testing multi-turn conversation...")
        try:
            messages = []
            
            # Turn 1
            messages.append({"role": "user", "content": "What is 2+2?"})
            response = requests.post(
                f"{self.api_url}/v1/messages",
                json={
                    "model": "jarvis-local",
                    "max_tokens": 50,
                    "messages": messages
                },
                headers=self.headers,
                timeout=30
            )
            
            if response.status_code != 200:
                print(f"   ❌ First turn failed: {response.status_code}")
                self.failed += 1
                return
            
            data = response.json()
            assistant_response = data["content"][0]["text"]
            messages.append({"role": "assistant", "content": assistant_response})
            
            # Turn 2
            messages.append({"role": "user", "content": "What about 5+3?"})
            response = requests.post(
                f"{self.api_url}/v1/messages",
                json={
                    "model": "jarvis-local",
                    "max_tokens": 50,
                    "messages": messages
                },
                headers=self.headers,
                timeout=30
            )
            
            if response.status_code == 200:
                print(f"   ✅ Multi-turn conversation working")
                self.passed += 1
            else:
                print(f"   ❌ Second turn failed")
                self.failed += 1
        except Exception as e:
            print(f"   ❌ Error: {e}")
            self.failed += 1
    
    def test_token_counting(self):
        """Test token counting"""
        print("\n🧮 Testing token counting...")
        try:
            payload = {
                "messages": [
                    {"role": "user", "content": "Hello, how are you?"}
                ]
            }
            
            response = requests.post(
                f"{self.api_url}/v1/tokens/count",
                json=payload,
                headers=self.headers,
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                tokens = data.get("tokens", 0)
                print(f"   ✅ Tokens counted: {tokens}")
                self.passed += 1
            else:
                print(f"   ❌ Status: {response.status_code}")
                self.failed += 1
        except Exception as e:
            print(f"   ❌ Error: {e}")
            self.failed += 1
    
    def test_models_endpoint(self):
        """Test models listing"""
        print("\n🤖 Testing models endpoint...")
        try:
            response = requests.get(
                f"{self.api_url}/v1/models",
                headers=self.headers,
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                models = data.get("data", [])
                if models:
                    print(f"   ✅ Found {len(models)} model(s)")
                    for model in models:
                        print(f"      - {model.get('id')}")
                    self.passed += 1
                else:
                    print(f"   ⚠️  No models found")
                    self.failed += 1
            else:
                print(f"   ❌ Status: {response.status_code}")
                self.failed += 1
        except Exception as e:
            print(f"   ❌ Error: {e}")
            self.failed += 1
    
    def test_stats_endpoint(self):
        """Test stats endpoint"""
        print("\n📊 Testing stats endpoint...")
        try:
            response = requests.get(
                f"{self.api_url}/v1/stats",
                headers=self.headers,
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                stats = data.get("stats", {})
                print(f"   ✅ Stats retrieved")
                print(f"      - Total requests: {stats.get('total_requests', 0)}")
                print(f"      - Total messages: {stats.get('total_messages', 0)}")
                print(f"      - Errors: {stats.get('errors', 0)}")
                self.passed += 1
            else:
                print(f"   ❌ Status: {response.status_code}")
                self.failed += 1
        except Exception as e:
            print(f"   ❌ Error: {e}")
            self.failed += 1
    
    def test_client_api(self):
        """Test JarvisAPIClient"""
        print("\n🐍 Testing JarvisAPIClient...")
        try:
            from core.jarvis_api_client import JarvisAPIClient
            
            client = JarvisAPIClient(api_url=self.api_url)
            
            response = client.messages.create(
                model="jarvis-local",
                max_tokens=100,
                messages=[
                    {"role": "user", "content": "Hello!"}
                ]
            )
            
            if response and response.content:
                print(f"   ✅ Client working")
                print(f"      - Model: {response.model}")
                print(f"      - Stop reason: {response.stop_reason}")
                print(f"      - Content: {response.content[0].text[:50]}...")
                self.passed += 1
            else:
                print(f"   ❌ No response")
                self.failed += 1
        except Exception as e:
            print(f"   ❌ Error: {e}")
            self.failed += 1
    
    def run_all_tests(self):
        """Run all tests"""
        print("=" * 70)
        print("🧪 JARVIS Local API Test Suite")
        print("=" * 70)
        
        # Test connectivity first
        print("\n⏳ Connecting to API server...")
        try:
            requests.get(f"{self.api_url}/health", timeout=2)
        except:
            print("❌ Cannot connect to API server!")
            print(f"   Make sure it's running: python3 jarvis_api_launcher.py")
            sys.exit(1)
        
        print("✅ Connected!")
        
        # Run tests
        self.test_health()
        self.test_models_endpoint()
        self.test_token_counting()
        self.test_simple_message()
        self.test_system_message()
        self.test_multi_turn()
        self.test_stats_endpoint()
        self.test_client_api()
        
        # Results
        print("\n" + "=" * 70)
        print("📋 Test Results")
        print("=" * 70)
        total = self.passed + self.failed
        percentage = (self.passed / total * 100) if total > 0 else 0
        
        print(f"\n✅ Passed:  {self.passed}/{total}")
        print(f"❌ Failed:  {self.failed}/{total}")
        print(f"📊 Success: {percentage:.1f}%")
        
        if self.failed == 0:
            print("\n🎉 All tests passed!")
            return 0
        else:
            print(f"\n⚠️  {self.failed} test(s) failed")
            return 1


def main():
    """Main"""
    tester = JarvisAPITester()
    exit_code = tester.run_all_tests()
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
