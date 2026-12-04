import sqlite3

from fastapi import APIRouter, HTTPException, Request
import requests
import pytesseract

from nova.brain import generate_response
from nova.database import database
from nova.models import (
    ChatRequest,
    MemoryRequest,
    TaskRequest,
    FileRequest,
    MoveRequest,
    HomeAssistantRequest,
)
from nova.orchestrator import handle_message
from nova.tools import audit, system_status
from nova.vision import read_screen
from nova.files import (
    create_file,
    list_files,
    move_file,
    copy_file,
    delete_file,
    read_file,
    search_files,
)
from nova.documents import read_pdf
from nova.productivity import complete_task
from nova.internet import search_web
from nova.integrations import home_assistant_status, home_assistant_call
from nova.security import require_auth
from nova.security import require_permission
from nova.desktop import get_windows, activate_window, close_window, type_text, press_keys, mouse_action, lock_computer
from nova.voice import voice_manager
from nova.notifications import add_notification, list_notifications, mark_read
from nova.diagnostics import complete_diagnostic
from nova.memory import search_memories, extract_memory
from nova.agents import agents
from nova.models import DesktopActionRequest, NotificationRequest
from nova.models import ScheduleRequest
from nova.models import WorkflowRequest
from nova.models import ProjectRequest, EmailRequest, CalendarCreateRequest
from nova.coding import create_project
from nova.email_calendar import gmail_messages, calendar_events
from nova.email_calendar import gmail_send, calendar_create
from nova.scheduler import schedule_notification

router = APIRouter(tags=["NOVA"])

agents.register("main", "Overall intelligence and response coordination", handle_message)
agents.register("research", "Internet research and source collection", search_web)
agents.register("system", "System telemetry and diagnostics", complete_diagnostic)
agents.register("pc", "Windows application and desktop control", get_windows)
agents.register("vision", "Screen capture and visual text analysis", read_screen)
agents.register("memory", "Personal memory retrieval", search_memories)
agents.register("file", "Approved file and document operations", list_files)


@router.get("/health")
async def health():
    try:
        database.execute("SELECT 1")
        return {"status": "healthy", "database": "connected"}
    except (RuntimeError, sqlite3.Error) as exc:
        raise HTTPException(503, "Database unavailable") from exc


@router.get("/system")
async def system(request: Request):
    require_auth(request)
    return system_status()


@router.post("/chat")
async def chat(payload: ChatRequest, request: Request):
    require_auth(request)
    try:
        return await handle_message(payload.message)
    except RuntimeError as exc:
        raise HTTPException(503, str(exc)) from exc


@router.get("/messages")
async def messages(request: Request, limit: int = 50):
    require_auth(request)
    rows = database.execute(
        "SELECT role, content, created_at FROM messages ORDER BY id DESC LIMIT ?",
        (min(max(limit, 1), 200),),
    )
    return [dict(row) for row in reversed(rows)]


@router.post("/memory")
async def add_memory(payload: MemoryRequest, request: Request):
    require_auth(request)
    database.execute(
        "INSERT INTO memories(category, content, importance) VALUES (?, ?, ?)",
        (payload.category, payload.content, payload.importance),
    )
    return {"ok": True}


@router.get("/memory")
async def memory(request: Request, query: str = ""):
    require_auth(request)
    if query:
        rows = database.execute(
            "SELECT * FROM memories WHERE content LIKE ? ORDER BY id DESC",
            (f"%{query}%",),
        )
    else:
        rows = database.execute("SELECT * FROM memories ORDER BY id DESC")
    return [dict(row) for row in rows]


@router.delete("/memory/{memory_id}")
async def delete_memory(memory_id: int, request: Request):
    require_auth(request)
    database.execute("DELETE FROM memories WHERE id = ?", (memory_id,))
    audit("delete_memory", str(memory_id), approved=True)
    return {"ok": True}


@router.post("/tasks")
async def add_task(payload: TaskRequest, request: Request):
    require_auth(request)
    database.execute(
        "INSERT INTO tasks(title, due_at) VALUES (?, ?)",
        (payload.title, payload.due_at),
    )
    return {"ok": True}


@router.get("/tasks")
async def tasks(request: Request):
    require_auth(request)
    rows = database.execute("SELECT * FROM tasks ORDER BY id DESC")
    return [dict(row) for row in rows]


@router.post("/tasks/{task_id}/complete")
async def complete_task_route(task_id: int, request: Request):
    require_auth(request)
    return complete_task(task_id)


@router.post("/files")
async def create_approved_file(payload: FileRequest, request: Request):
    require_auth(request)
    try:
        return create_file(payload.path, payload.content)
    except (PermissionError, FileExistsError, OSError) as exc:
        raise HTTPException(400, str(exc)) from exc


@router.get("/files")
async def approved_files(request: Request, path: str = ""):
    require_auth(request)
    try:
        return list_files(path)
    except (PermissionError, FileNotFoundError) as exc:
        raise HTTPException(400, str(exc)) from exc


@router.post("/files/move")
async def move_approved_file(payload: MoveRequest, request: Request):
    require_auth(request)
    try:
        return move_file(payload.source, payload.destination)
    except (PermissionError, FileNotFoundError, FileExistsError, OSError) as exc:
        raise HTTPException(400, str(exc)) from exc


@router.post("/documents/pdf")
async def summarize_pdf(payload: FileRequest, request: Request):
    require_auth(request)
    try:
        return read_pdf(payload.path)
    except (PermissionError, FileNotFoundError, ValueError) as exc:
        raise HTTPException(400, str(exc)) from exc


@router.post("/search")
async def internet_search(payload: ChatRequest, request: Request):
    require_auth(request)
    try:
        return {"query": payload.message, "results": search_web(payload.message)}
    except requests.RequestException as exc:
        raise HTTPException(502, f"Internet search failed: {exc}") from exc


@router.post("/vision/screen")
async def analyze_screen(request: Request):
    require_auth(request)
    try:
        return read_screen()
    except (RuntimeError, OSError, pytesseract.pytesseract.TesseractNotFoundError) as exc:
        raise HTTPException(503, f"Screen analysis unavailable: {exc}") from exc


@router.get("/integrations/home-assistant")
async def home_assistant_status_route(request: Request):
    require_auth(request)
    try:
        return home_assistant_status()
    except (RuntimeError, requests.RequestException) as exc:
        raise HTTPException(503, str(exc)) from exc


@router.post("/integrations/home-assistant")
async def home_assistant_action(payload: HomeAssistantRequest, request: Request):
    require_auth(request)
    try:
        return home_assistant_call(payload.service, payload.entity_id)
    except (RuntimeError, requests.RequestException, ValueError) as exc:
        raise HTTPException(400, str(exc)) from exc


@router.get("/desktop/windows")
async def desktop_windows(request: Request):
    require_auth(request)
    return get_windows()


@router.post("/desktop/activate")
async def desktop_activate(payload: DesktopActionRequest, request: Request):
    require_permission(request, "open_application")
    try:
        return activate_window(payload.title)
    except LookupError as exc:
        raise HTTPException(404, str(exc)) from exc


@router.post("/desktop/close")
async def desktop_close(payload: DesktopActionRequest, request: Request):
    require_permission(request, "close_window")
    try:
        return close_window(payload.title)
    except LookupError as exc:
        raise HTTPException(404, str(exc)) from exc


@router.post("/desktop/type")
async def desktop_type(payload: DesktopActionRequest, request: Request):
    require_permission(request, "type_text")
    return type_text(payload.text)


@router.post("/desktop/keys")
async def desktop_keys(payload: DesktopActionRequest, request: Request):
    require_permission(request, "keyboard")
    try:
        return press_keys(payload.keys)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@router.post("/desktop/mouse")
async def desktop_mouse(payload: DesktopActionRequest, request: Request):
    require_permission(request, "mouse")
    try:
        return mouse_action(payload.action, payload.x, payload.y)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@router.post("/desktop/lock")
async def desktop_lock(request: Request):
    require_permission(request, "lock_computer")
    return lock_computer()


@router.post("/voice/start")
async def voice_start(request: Request):
    require_permission(request, "voice")
    return voice_manager.start()


@router.post("/voice/stop")
async def voice_stop(request: Request):
    require_auth(request)
    return voice_manager.stop()


@router.get("/voice/status")
async def voice_status(request: Request):
    require_auth(request)
    return voice_manager.status()


@router.get("/notifications")
async def notifications(request: Request, limit: int = 50):
    require_auth(request)
    return list_notifications(limit)


@router.post("/notifications")
async def notifications_add(payload: NotificationRequest, request: Request):
    require_auth(request)
    return add_notification(payload.title, payload.message, payload.severity)


@router.post("/notifications/{notification_id}/read")
async def notifications_read(notification_id: int, request: Request):
    require_auth(request)
    return mark_read(notification_id)


@router.get("/diagnostics")
async def diagnostics(request: Request):
    require_auth(request)
    return complete_diagnostic()


@router.post("/memory/extract")
async def memory_extract(payload: ChatRequest, request: Request):
    require_auth(request)
    extracted = extract_memory(payload.message)
    return {"ok": True, "memory": extracted}


@router.get("/agents")
async def agent_list(request: Request):
    require_auth(request)
    return agents.list()


@router.post("/files/copy")
async def copy_approved_file(payload: MoveRequest, request: Request):
    require_permission(request, "copy_file")
    try:
        return copy_file(payload.source, payload.destination)
    except (PermissionError, FileNotFoundError, FileExistsError, OSError) as exc:
        raise HTTPException(400, str(exc)) from exc


@router.post("/files/delete")
async def delete_approved_file(payload: FileRequest, request: Request):
    require_permission(request, "delete_file")
    try:
        return delete_file(payload.path)
    except (PermissionError, FileNotFoundError, OSError) as exc:
        raise HTTPException(400, str(exc)) from exc


@router.get("/files/read")
async def read_approved_file(request: Request, path: str):
    require_auth(request)
    try:
        return read_file(path)
    except (PermissionError, FileNotFoundError, ValueError) as exc:
        raise HTTPException(400, str(exc)) from exc


@router.get("/files/search")
async def search_approved_files(request: Request, pattern: str = "*", path: str = ""):
    require_auth(request)
    try:
        return search_files(pattern, path)
    except (PermissionError, FileNotFoundError) as exc:
        raise HTTPException(400, str(exc)) from exc


@router.get("/integrations/gmail")
async def gmail_route(request: Request, limit: int = 10):
    require_auth(request)
    try:
        return gmail_messages(limit)
    except (RuntimeError, requests.RequestException) as exc:
        raise HTTPException(503, str(exc)) from exc


@router.get("/integrations/calendar")
async def calendar_route(request: Request, limit: int = 10):
    require_auth(request)
    try:
        return calendar_events(limit)
    except (RuntimeError, requests.RequestException) as exc:
        raise HTTPException(503, str(exc)) from exc


@router.post("/schedule")
async def schedule_route(payload: ScheduleRequest, request: Request):
    require_permission(request, "schedule")
    from datetime import datetime
    try:
        run_at = datetime.fromisoformat(payload.run_at)
        return schedule_notification(payload.title, payload.message, run_at)
    except ValueError as exc:
        raise HTTPException(400, f"Invalid ISO-8601 date: {exc}") from exc


@router.post("/workflows")
async def create_workflow(payload: WorkflowRequest, request: Request):
    require_permission(request, "workflow")
    import json
    objective_lower = payload.objective.lower()
    steps = ["understand objective", "check permissions", "execute approved tools", "verify result"]
    if "research" in objective_lower:
        steps.insert(1, "research sources")
    if "report" in objective_lower:
        steps.insert(-1, "generate report")
    if "folder" in objective_lower or "file" in objective_lower:
        steps.insert(-1, "create approved file output")
    database.execute(
        "INSERT INTO workflows(name, status, steps) VALUES (?, 'planned', ?)",
        (payload.name, json.dumps(steps)),
    )
    row = database.execute("SELECT * FROM workflows ORDER BY id DESC LIMIT 1")[0]
    return dict(row)


@router.get("/workflows")
async def list_workflows(request: Request):
    require_auth(request)
    rows = database.execute("SELECT * FROM workflows ORDER BY id DESC")
    return [dict(row) for row in rows]


@router.post("/agents/{agent_name}/execute")
async def execute_agent(agent_name: str, payload: ChatRequest, request: Request):
    require_permission(request, "agent")
    try:
        return {"result": await agents.execute(agent_name, payload.message)}
    except (KeyError, RuntimeError, ValueError) as exc:
        raise HTTPException(400, str(exc)) from exc


@router.post("/projects")
async def coding_project(payload: ProjectRequest, request: Request):
    require_permission(request, "create_project")
    try:
        return create_project(payload.name, payload.language)
    except (PermissionError, FileExistsError, ValueError, OSError) as exc:
        raise HTTPException(400, str(exc)) from exc


@router.post("/integrations/gmail/send")
async def gmail_send_route(payload: EmailRequest, request: Request):
    require_permission(request, "gmail_send")
    try:
        return gmail_send(payload.to, payload.subject, payload.body)
    except (RuntimeError, requests.RequestException) as exc:
        raise HTTPException(503, str(exc)) from exc


@router.post("/integrations/calendar")
async def calendar_create_route(payload: CalendarCreateRequest, request: Request):
    require_permission(request, "calendar_create")
    try:
        return calendar_create(payload.subject, payload.start, payload.end)
    except (RuntimeError, requests.RequestException) as exc:
        raise HTTPException(503, str(exc)) from exc


@router.get("/mobile/status")
async def mobile_status(request: Request):
    require_auth(request)
    from config import settings
    return {
        "remote_enabled": settings.mobile_remote_enabled,
        "server": "secure local API",
        "recommendation": "Use a private VPN; do not expose this server publicly",
        "system": system_status(),
    }
