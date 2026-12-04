import requests

from config import settings


def gmail_messages(limit: int = 10) -> dict:
    if not settings.gmail_access_token:
        raise RuntimeError("Gmail OAuth access token is not configured")
    headers = {"Authorization": f"Bearer {settings.gmail_access_token}"}
    response = requests.get(
        "https://gmail.googleapis.com/gmail/v1/users/me/messages",
        headers=headers,
        params={"maxResults": min(limit, 100)},
        timeout=15,
    )
    response.raise_for_status()
    return response.json()


def calendar_events(limit: int = 10) -> dict:
    if not settings.microsoft_access_token:
        raise RuntimeError("Microsoft Calendar OAuth access token is not configured")
    headers = {"Authorization": f"Bearer {settings.microsoft_access_token}"}
    response = requests.get(
        "https://graph.microsoft.com/v1.0/me/calendarView",
        headers=headers,
        params={
            "$top": min(limit, 100),
            "startDateTime": "1970-01-01T00:00:00Z",
            "endDateTime": "2100-12-31T23:59:59Z",
        },
        timeout=15,
    )
    response.raise_for_status()
    return response.json()


def gmail_send(to: str, subject: str, body: str) -> dict:
    if not settings.gmail_access_token:
        raise RuntimeError("Gmail OAuth access token is not configured")
    import base64
    from email.message import EmailMessage
    message = EmailMessage()
    message["To"] = to
    message["Subject"] = subject
    message.set_content(body)
    encoded = base64.urlsafe_b64encode(message.as_bytes()).decode()
    response = requests.post(
        "https://gmail.googleapis.com/gmail/v1/users/me/messages/send",
        headers={"Authorization": f"Bearer {settings.gmail_access_token}"},
        json={"raw": encoded},
        timeout=15,
    )
    response.raise_for_status()
    return {"ok": True, "message": response.json()}


def calendar_create(subject: str, start: str, end: str) -> dict:
    if not settings.microsoft_access_token:
        raise RuntimeError("Microsoft Calendar OAuth access token is not configured")
    response = requests.post(
        "https://graph.microsoft.com/v1.0/me/events",
        headers={
            "Authorization": f"Bearer {settings.microsoft_access_token}",
            "Content-Type": "application/json",
        },
        json={
            "subject": subject,
            "start": {"dateTime": start, "timeZone": "UTC"},
            "end": {"dateTime": end, "timeZone": "UTC"},
        },
        timeout=15,
    )
    response.raise_for_status()
    return {"ok": True, "event": response.json()}
