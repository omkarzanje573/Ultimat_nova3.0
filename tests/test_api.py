from fastapi.testclient import TestClient

from main import app
from config import settings


client = TestClient(app)


def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_dashboard():
    response = client.get("/")
    assert response.status_code == 200
    assert "NOVA" in response.text


def test_system_status():
    response = client.get(
        "/api/system",
        headers={"X-NOVA-Key": settings.auth_token},
    )
    assert response.status_code == 200
    assert "cpu_percent" in response.json()


def test_search_route_accepts_query():
    response = client.post(
        "/api/search",
        json={"message": "NOVA"},
        headers={"X-NOVA-Key": settings.auth_token},
    )
    assert response.status_code in {200, 502}


def test_home_assistant_requires_configuration():
    response = client.get(
        "/api/integrations/home-assistant",
        headers={"X-NOVA-Key": settings.auth_token},
    )
    assert response.status_code == 503
