from fastapi.testclient import TestClient
from jarvis_api.main import app
from jarvis_api.config import config

client = TestClient(app)
AUTH = {"Authorization": f"Bearer {config.API_KEY}"}

def test_health_ping():
    response = client.get("/health")
    # Health should be 200 even without auth
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "healthy" in data
