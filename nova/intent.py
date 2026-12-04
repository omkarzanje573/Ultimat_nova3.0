import re
from dataclasses import dataclass
from typing import Literal


IntentName = Literal[
    "system_status",
    "open_application",
    "create_folder",
    "create_file",
    "move_file",
    "search_web",
    "analyze_screen",
    "task_add",
    "task_complete",
    "memory_add",
    "chat",
]


@dataclass(frozen=True)
class Intent:
    name: IntentName
    entities: dict[str, str]


def detect_intent(message: str) -> Intent:
    text = message.strip()
    lower = text.lower()
    if any(term in lower for term in ("system status", "system monitor", "analyze laptop", "analyze my laptop")):
        return Intent("system_status", {})
    if re.search(r"\b(open|launch|start)\b", lower):
        app = re.sub(r"^(please\s+)?(open|launch|start)\s+", "", lower).strip()
        return Intent("open_application", {"application": app})
    if re.search(r"\b(create|make)\b.*\bfolder\b", lower):
        name = re.sub(r"^.*(?:create|make)\b(?:\s+a)?\s*folder(?:\s+named)?\s*", "", lower).strip()
        return Intent("create_folder", {"name": name})
    if re.search(r"\b(create|write)\b.*\bfile\b", lower):
        name = re.sub(r"^.*(?:create|write)\b(?:\s+a)?\s*file(?:\s+named)?\s*", "", lower).strip()
        return Intent("create_file", {"path": name})
    if re.search(r"\b(move|rename)\b.*\b(file|folder)\b", lower):
        return Intent("move_file", {"instruction": text})
    if re.search(r"\b(search|find|latest|news|documentation)\b", lower):
        query = re.sub(r"^(please\s+)?(search|find)\s+(for\s+)?", "", lower).strip()
        return Intent("search_web", {"query": query or text})
    if re.search(r"\b(analyze|check|read)\b.*\b(screen|error|display)\b", lower):
        return Intent("analyze_screen", {})
    if re.search(r"\b(remind|task|todo|pending)\b", lower):
        if re.search(r"\b(complete|done|finish)\b", lower):
            return Intent("task_complete", {"instruction": text})
        return Intent("task_add", {"title": text})
    if re.search(r"\b(remember|my .* is|preference)\b", lower):
        return Intent("memory_add", {"content": text})
    return Intent("chat", {})
