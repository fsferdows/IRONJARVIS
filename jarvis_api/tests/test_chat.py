from fastapi.testclient import TestClient
from jarvis_api.main import app
from jarvis_api.config import config

client = TestClient(app)
AUTH = {"Authorization": f"Bearer {config.API_KEY}"}

def test_chat_unauthorized():
    res = client.post("/chat", json={"message": "hello"})
    assert res.status_code == 401
    
# We mock out process_chat to avoid actually hitting JARVIS engine in fast tests
def test_chat_authorized(monkeypatch):
    import jarvis_api.routers.chat as chat_rt
    
    def mock_process_chat(*args, **kwargs):
        return {"message": "Mock response", "provider": "mock"}
        
    monkeypatch.setattr(chat_rt, "process_chat", mock_process_chat)
    
    res = client.post("/chat", headers=AUTH, json={"message": "hello"})
    assert res.status_code == 200
    data = res.json()
    assert data["success"] is True
    assert data["response"] == "Mock response"
