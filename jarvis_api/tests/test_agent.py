from fastapi.testclient import TestClient
from jarvis_api.main import app
from jarvis_api.config import config

client = TestClient(app)
ADMIN_AUTH = {"Authorization": f"Bearer {config.ADMIN_API_KEY}"}
USER_AUTH = {"Authorization": f"Bearer {config.API_KEY}"}

def test_agent_run_requires_admin():
    res = client.post("/agent/run", headers=USER_AUTH, json={"goal": "test"})
    # Only operators/admins can run agents
    assert res.status_code == 403

def test_agent_run_valid(monkeypatch):
    import jarvis_api.services.task_service as t_s
    
    # Block background task from actually running in tests
    monkeypatch.setattr(t_s, "background_task_runner", lambda *args: None)
    
    res = client.post("/agent/run", headers=ADMIN_AUTH, json={"goal": "Find me SEO tools"})
    assert res.status_code == 200
    assert "task_id" in res.json()
    assert res.json()["status"] == "queued"
