from nova.database import database


def add_notification(title: str, message: str, severity: str = "info") -> dict:
    database.execute(
        "INSERT INTO notifications(title, message, severity) VALUES (?, ?, ?)",
        (title, message, severity),
    )
    return {"ok": True}


def list_notifications(limit: int = 50) -> list[dict]:
    rows = database.execute(
        "SELECT * FROM notifications ORDER BY id DESC LIMIT ?",
        (min(limit, 200),),
    )
    return [dict(row) for row in rows]


def mark_read(notification_id: int) -> dict:
    database.execute(
        "UPDATE notifications SET read=1 WHERE id=?",
        (notification_id,),
    )
    return {"ok": True}
