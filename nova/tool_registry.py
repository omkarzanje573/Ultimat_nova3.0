from dataclasses import dataclass
from typing import Callable, Any

from nova.security import PermissionLevel


@dataclass(frozen=True)
class Tool:
    name: str
    description: str
    level: PermissionLevel
    function: Callable[..., Any]


TOOLS: dict[str, Tool] = {}


def register_tool(name: str, description: str, level: PermissionLevel):
    def decorator(function: Callable[..., Any]):
        TOOLS[name] = Tool(name, description, level, function)
        return function
    return decorator


def get_tool(name: str) -> Tool:
    tool = TOOLS.get(name)
    if tool is None:
        raise KeyError(f"Unknown tool: {name}")
    return tool
