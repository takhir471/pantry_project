# backend/tests/test_api.py — Pytest Integration & Security Suite
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_endpoint():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"

def test_unauthorized_ai_access_blocked():
    res = client.post("/api/v1/ai/chat", json={"message": "What can I cook?"})
    assert res.status_code == 401