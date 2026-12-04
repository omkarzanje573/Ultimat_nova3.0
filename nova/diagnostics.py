import shutil
import sys

import psutil

from config import settings
from nova.database import database


def complete_diagnostic() -> dict:
    ollama = "not checked"
    try:
        import httpx
        import asyncio
        async def check() -> str:
            async with httpx.AsyncClient(timeout=3) as client:
                response = await client.get(f"{settings.ollama_url.rstrip('/')}/api/tags")
                response.raise_for_status()
                return "available"
        ollama = asyncio.run(check())
    except (httpx.HTTPError, OSError) as exc:
        ollama = f"unavailable: {exc}"

    try:
        database.execute("SELECT 1")
        database_status = "connected"
    except Exception:
        database_status = "unavailable"

    memory = psutil.virtual_memory()
    return {
        "python": sys.version,
        "database": database_status,
        "ollama": ollama,
        "cpu_percent": psutil.cpu_percent(interval=0.2),
        "memory_percent": memory.percent,
        "disk_free_gb": round(shutil.disk_usage(".").free / (1024**3), 1),
        "approved_directory": settings.approved_directory,
    }
