from nova.database import database


def complete_task(task_id: int) -> dict:
    database.execute(
        "UPDATE tasks SET status='completed' WHERE id=?",
        (task_id,),
    )
    return {"ok": True, "task_id": task_id, "status": "completed"}
