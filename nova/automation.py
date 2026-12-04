import asyncio
from collections.abc import Callable, Awaitable
from typing import Any

from nova.database import database


async def run_workflow(actions: list[tuple[str, Callable[..., Any | Awaitable[Any]]]]) -> dict:
    results = []
    for name, action in actions:
        try:
            value = action()
            if asyncio.iscoroutine(value):
                value = await value
            results.append({"step": name, "ok": True, "result": value})
            database.execute(
                "INSERT INTO audit_log(action, details, approved) VALUES (?, ?, ?)",
                ("workflow_step", name, 1),
            )
        except Exception as exc:
            results.append({"step": name, "ok": False, "error": str(exc)})
            break
    return {"ok": all(result["ok"] for result in results), "results": results}
