import secrets
from enum import IntEnum

from fastapi import HTTPException, Request

from config import settings


class PermissionLevel(IntEnum):
    READ = 1
    SAFE_ACTION = 2
    HIGH_IMPACT = 3


APPROVALS: dict[str, PermissionLevel] = {
    "read": PermissionLevel.READ,
    "chat": PermissionLevel.READ,
    "open_application": PermissionLevel.SAFE_ACTION,
    "create_folder": PermissionLevel.SAFE_ACTION,
    "create_file": PermissionLevel.SAFE_ACTION,
    "move_file": PermissionLevel.SAFE_ACTION,
    "delete_file": PermissionLevel.HIGH_IMPACT,
    "shutdown": PermissionLevel.HIGH_IMPACT,
    "restart": PermissionLevel.HIGH_IMPACT,
    "home_assistant_action": PermissionLevel.HIGH_IMPACT,
}


def require_auth(request: Request) -> None:
    supplied = request.headers.get("X-NOVA-Key")
    if not secrets.compare_digest(supplied or "", settings.auth_token):
        raise HTTPException(401, "A valid NOVA API key is required")


def require_permission(request: Request, action: str) -> None:
    require_auth(request)
    level = APPROVALS.get(action, PermissionLevel.HIGH_IMPACT)
    if level == PermissionLevel.HIGH_IMPACT:
        approved = request.headers.get("X-NOVA-Approve") == "confirmed"
        if not approved:
            raise HTTPException(
                403,
                "High-impact actions require X-NOVA-Approve: confirmed",
            )


def create_api_token() -> str:
    return secrets.token_urlsafe(32)
