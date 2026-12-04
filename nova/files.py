from pathlib import Path
import shutil

from config import settings
from nova.database import database
from nova.tools import audit


def approved_root() -> Path:
    root = Path(settings.approved_directory).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    return root


def _safe_target(relative: str) -> Path:
    root = approved_root()
    target = (root / relative).resolve()
    if root != target and root not in target.parents:
        raise PermissionError("Path is outside the approved directory")
    return target


def create_file(relative: str, content: str = "") -> dict:
    target = _safe_target(relative)
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        raise FileExistsError("Refusing to overwrite an existing file")
    target.write_text(content, encoding="utf-8")
    audit("create_file", str(target), approved=True)
    return {"ok": True, "path": str(target)}


def list_files(relative: str = "") -> list[dict]:
    target = _safe_target(relative)
    if not target.exists():
        raise FileNotFoundError("Path does not exist")
    items = target.iterdir() if target.is_dir() else [target]
    return [
        {
            "name": item.name,
            "path": str(item),
            "is_dir": item.is_dir(),
            "size": item.stat().st_size,
        }
        for item in items
    ]


def move_file(relative_source: str, relative_destination: str) -> dict:
    source = _safe_target(relative_source)
    destination = _safe_target(relative_destination)
    if not source.exists():
        raise FileNotFoundError("Source does not exist")
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        raise FileExistsError("Refusing to overwrite an existing destination")
    shutil.move(str(source), str(destination))
    audit("move_file", f"{source} -> {destination}", approved=True)
    return {"ok": True, "path": str(destination)}


def copy_file(relative_source: str, relative_destination: str) -> dict:
    source = _safe_target(relative_source)
    destination = _safe_target(relative_destination)
    if not source.is_file():
        raise FileNotFoundError("Source file does not exist")
    if destination.exists():
        raise FileExistsError("Refusing to overwrite an existing destination")
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)
    audit("copy_file", f"{source} -> {destination}", approved=True)
    return {"ok": True, "path": str(destination)}


def delete_file(relative: str) -> dict:
    target = _safe_target(relative)
    if not target.exists():
        raise FileNotFoundError("Path does not exist")
    if target.is_dir():
        shutil.rmtree(target)
    else:
        target.unlink()
    audit("delete_file", str(target), approved=True)
    return {"ok": True, "deleted": str(target)}


def read_file(relative: str) -> dict:
    target = _safe_target(relative)
    if not target.is_file():
        raise FileNotFoundError("File does not exist")
    size = target.stat().st_size
    if size > 5 * 1024 * 1024:
        raise ValueError("File exceeds the 5 MB read limit")
    return {"path": str(target), "content": target.read_text(encoding="utf-8", errors="replace")}


def search_files(pattern: str, relative: str = "") -> list[dict]:
    root = _safe_target(relative)
    if not root.exists():
        raise FileNotFoundError("Search root does not exist")
    matches = []
    for target in root.rglob(pattern):
        if len(matches) >= 200:
            break
        matches.append({
            "name": target.name,
            "path": str(target),
            "is_dir": target.is_dir(),
        })
    return matches
