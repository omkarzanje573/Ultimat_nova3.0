from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.date import DateTrigger

from nova.database import database


scheduler = BackgroundScheduler()


def start() -> None:
    if not scheduler.running:
        scheduler.start()


def stop() -> None:
    if scheduler.running:
        scheduler.shutdown()


def schedule_notification(title: str, message: str, run_at) -> dict:
    def job() -> None:
        database.execute(
            "INSERT INTO notifications(title, message, severity) VALUES (?, ?, ?)",
            (title, message, "reminder"),
        )

    scheduled = scheduler.add_job(
        job,
        trigger=DateTrigger(run_date=run_at),
        id=f"nova-{title}-{run_at.timestamp()}",
        replace_existing=False,
    )
    return {"ok": True, "job_id": scheduled.id}
