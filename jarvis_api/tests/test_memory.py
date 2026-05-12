# Mock tests for Memory
from fastapi.testclient import TestClient
from jarvis_api.main import app
from jarvis_api.config import config

client = TestClient(app)
AUTH = {"Authorization": f"Bearer {config.API_KEY}"}

def test_memory_search(monkeypatch):
    import jarvis_api.routers.memory as mem_rt
    monkeypatch.setattr(mem_rt, "search_memory", lambda q, top_k: {"query": q, "results": [{"content": "fact 1"}]})
    
    res = client.post("/memory/search", headers=AUTH, json={"query": "test"})
    assert res.status_code == 200
    assert len(res.json()["results"]) == 1
