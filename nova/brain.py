import httpx

from config import settings
from nova.database import database


SYSTEM_PROMPT = (
    "You are NOVA, a concise, capable personal AI operating system. "
    "Be honest, practical, and security-conscious. Never claim a desktop action "
    "occurred unless the tool result confirms it."
)


async def generate_response(message: str) -> str:
    rows = database.execute(
        "SELECT role, content FROM messages ORDER BY id DESC LIMIT 10"
    )
    history = list(reversed(rows))
    payload = {
        "model": settings.ollama_model,
        "stream": False,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            *({"role": row["role"], "content": row["content"]} for row in history),
            {"role": "user", "content": message},
        ],
    }
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                f"{settings.ollama_url.rstrip('/')}/api/chat",
                json=payload,
            )
            response.raise_for_status()
            return response.json()["message"]["content"].strip()
    except (httpx.HTTPError, KeyError, ValueError) as exc:
        raise RuntimeError(
            "The local AI service is unavailable. Start Ollama and ensure "
            f"'{settings.ollama_model}' is installed."
        ) from exc
