from fastapi.testclient import TestClient
from jarvis_api.main import app
from jarvis_api.config import config

client = TestClient(app)
ADMIN_AUTH = {"Authorization": f"Bearer {config.ADMIN_API_KEY}"}
USER_AUTH = {"Authorization": f"Bearer {config.API_KEY}"}

def test_system_status():
    res = client.get("/system/status", headers=USER_AUTH)
    assert res.status_code == 200
    assert "components" in res.json()

def test_system_providers():
    res = client.get("/system/providers", headers=USER_AUTH)
    assert res.status_code == 200
    
def test_system_reload_admin_only(monkeypatch):
    res1 = client.post("/system/reload", headers=USER_AUTH)
    assert res1.status_code == 403
    
    import jarvis_api.services.jarvis_bridge as m_s
    monkeypatch.setattr(m_s, "initialize_brain", lambda: True)
    
    # Bypass lock locally for test
    m_s._jarvis_initialized = True
    m_s._jarvis_brain = object()
    
    res2 = client.post("/system/reload", headers=ADMIN_AUTH)
    assert res2.status_code == 200
