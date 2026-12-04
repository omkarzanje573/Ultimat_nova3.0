import requests

from config import settings


def home_assistant_status() -> dict:
    if not settings.home_assistant_url or not settings.home_assistant_token:
        raise RuntimeError("Home Assistant is not configured")
    response = requests.get(
        f"{settings.home_assistant_url.rstrip('/')}/api/",
        headers={"Authorization": f"Bearer {settings.home_assistant_token}"},
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


def home_assistant_call(service: str, entity_id: str) -> dict:
    if not settings.home_assistant_url or not settings.home_assistant_token:
        raise RuntimeError("Home Assistant is not configured")
    domain, action = service.split(".", 1)
    response = requests.post(
        f"{settings.home_assistant_url.rstrip('/')}/api/services/{domain}/{action}",
        headers={"Authorization": f"Bearer {settings.home_assistant_token}"},
        json={"entity_id": entity_id},
        timeout=10,
    )
    response.raise_for_status()
    return {"ok": True, "states_changed": len(response.json())}
