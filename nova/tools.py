import os
import shutil
import subprocess
from pathlib import Path

import psutil
import pygetwindow as gw
import pyautogui

from config import settings
from nova.database import database


DESTRUCTIVE_WORDS = ("delete", "remove", "shutdown", "restart", "format")


def audit(action: str, details: str, approved: bool = False) -> None:
    database.execute(
        "INSERT INTO audit_log(action, details, approved) VALUES (?, ?, ?)",
        (action, details, int(approved)),
    )


def _approved_directory() -> Path:
    root = Path(settings.approved_directory).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    return root


def system_status() -> dict:
    virtual_memory = psutil.virtual_memory()
    disk = shutil.disk_usage(str(_approved_directory().anchor or "/"))
    return {
        "cpu_percent": psutil.cpu_percent(interval=0.2),
        "cpu_count": psutil.cpu_count(),
        "memory": {
            "used_gb": round(virtual_memory.used / (1024**3), 1),
            "total_gb": round(virtual_memory.total / (1024**3), 1),
            "percent": virtual_memory.percent,
        },
        "disk": {
            "used_gb": round(disk.used / (1024**3), 1),
            "total_gb": round(disk.total / (1024**3), 1),
            "percent": round(disk.used / disk.total * 100, 1),
        },
        "process_count": len(psutil.pids()),
    }


def _safe_application(app_name: str) -> str | None:
    allowed = {
        "calculator": "calc.exe",
        "notepad": "notepad.exe",
        "file explorer": "explorer.exe",
        "terminal": "wt.exe",
        "chrome": "chrome.exe",
        "edge": "msedge.exe",
        "vscode": "code",
        "visual studio code": "code",
    }
    return allowed.get(app_name.lower())


def open_application(app_name: str) -> dict:
    executable = _safe_application(app_name)
    if not executable:
        raise ValueError("Application is not on the approved allowlist")
    subprocess.Popen([executable], shell=False)
    audit("open_application", app_name, approved=True)
    return {"ok": True, "application": app_name}


def create_folder(name: str) -> dict:
    root = _approved_directory()
    if not name.strip() or any(separator in name for separator in ('/', '\\')):
        raise ValueError("Use a simple folder name without path separators")
    target = (root / name.strip()).resolve()
    if target == root or root not in target.parents:
        raise PermissionError("Folder must be inside the approved directory")
    target.mkdir(parents=False, exist_ok=False)
    audit("create_folder", str(target), approved=True)
    return {"ok": True, "path": str(target)}


def list_windows() -> list[str]:
    return [title for title in gw.getAllTitles() if title.strip()]
