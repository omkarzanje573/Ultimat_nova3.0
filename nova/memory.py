import re
from nova.database import database


def add_memory(content: str, category: str = "personal", importance: int = 5) -> dict:
    content = content.strip()
    if not content:
        raise ValueError("Memory content cannot be empty")
    database.execute(
        "INSERT INTO memories(category, content, importance) VALUES (?, ?, ?)",
        (category, content, max(1, min(importance, 10))),
    )
    return {"ok": True, "content": content}


def search_memories(query: str, limit: int = 10) -> list[dict]:
    if query:
        rows = database.execute(
            "SELECT * FROM memories WHERE content LIKE ? "
            "ORDER BY importance DESC, id DESC LIMIT ?",
            (f"%{query}%", limit),
        )
    else:
        rows = database.execute(
            "SELECT * FROM memories ORDER BY importance DESC, id DESC LIMIT ?",
            (limit,),
        )
    return [dict(row) for row in rows]


def extract_memory(message: str) -> dict | None:
    patterns = (
        r"my (.+?) is (.+)",
        r"i prefer (.+)",
        r"remember (?:that )?(.+)",
    )
    for pattern in patterns:
        match = re.search(pattern, message.strip(), re.I)
        if match:
            content = " ".join(match.groups())
            return add_memory(content)
    return None
