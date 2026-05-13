"""API endpoint tests."""
import pytest
from fastapi.testclient import TestClient


def test_root_endpoint():
    """Test root endpoint."""
    from backend.main import app
    client = TestClient(app)
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Instagram AI SaaS Platform"
    assert "version" in data


def test_health_check():
    """Test health check endpoint."""
    from backend.main import app
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "database" in data
    assert "redis" in data
    assert "timestamp" in data


def test_list_users():
    """Test list users endpoint."""
    from backend.main import app
    client = TestClient(app)
    response = client.get("/api/v1/users/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_list_conversations():
    """Test list conversations endpoint."""
    from backend.main import app
    client = TestClient(app)
    response = client.get("/api/v1/conversations/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_list_automations():
    """Test list automations endpoint."""
    from backend.main import app
    client = TestClient(app)
    response = client.get("/api/v1/automations/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_list_ai_prompts():
    """Test list AI prompts endpoint."""
    from backend.main import app
    client = TestClient(app)
    response = client.get("/api/v1/ai-prompts/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_webhook_verify():
    """Test webhook verification endpoint."""
    from backend.main import app
    from backend.config import settings
    client = TestClient(app)
    response = client.get(
        "/api/v1/webhook/instagram",
        params={
            "hub.mode": "subscribe",
            "hub.verify_token": settings.webhook_verify_token,
            "hub.challenge": "test_challenge"
        }
    )
    assert response.status_code == 200
    assert response.text == "test_challenge"