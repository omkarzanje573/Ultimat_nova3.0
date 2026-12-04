from fastapi.testclient import TestClient

from main import app


client = TestClient(app)


def test_private_endpoint_requires_key():
    response = client.get("/api/tasks")
    assert response.status_code == 401


def test_private_endpoint_accepts_key():
    from config import settings
    response = client.get(
        "/api/tasks",
        headers={"X-NOVA-Key": settings.auth_token},
    )
    assert response.status_code == 200
