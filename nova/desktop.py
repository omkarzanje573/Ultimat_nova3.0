import os
import ctypes
import subprocess

import pyautogui
import pygetwindow as gw

from nova.tools import audit


def get_windows() -> list[dict]:
    return [
        {"title": title, "active": window.isActive}
        for title in gw.getAllTitles()
        if title.strip()
        for window in [gw.getWindowsWithTitle(title)[0]]
    ]


def activate_window(title: str) -> dict:
    matches = gw.getWindowsWithTitle(title)
    if not matches:
        raise LookupError("No matching window was found")
    window = matches[0]
    window.activate()
    audit("activate_window", title, approved=True)
    return {"ok": True, "title": window.title}


def close_window(title: str) -> dict:
    matches = gw.getWindowsWithTitle(title)
    if not matches:
        raise LookupError("No matching window was found")
    matches[0].close()
    audit("close_window", title, approved=True)
    return {"ok": True, "title": title}


def type_text(text: str) -> dict:
    pyautogui.typewrite(text, interval=0.02)
    audit("type_text", f"{len(text)} characters", approved=True)
    return {"ok": True}


def press_keys(keys: list[str]) -> dict:
    allowed = {
        "ctrl", "alt", "shift", "tab", "enter", "escape",
        "left", "right", "up", "down", "home", "end",
        "backspace", "delete", "win", "c", "v", "a", "l",
    }
    normalized = [key.lower() for key in keys]
    if any(key not in allowed for key in normalized):
        raise ValueError("Keyboard combination is not allowlisted")
    pyautogui.hotkey(*normalized)
    audit("keyboard_shortcut", "+".join(normalized), approved=True)
    return {"ok": True, "keys": normalized}


def mouse_action(action: str, x: int, y: int) -> dict:
    if action not in {"move", "click", "double_click", "right_click"}:
        raise ValueError("Unsupported mouse action")
    if action == "move":
        pyautogui.moveTo(x, y)
    elif action == "double_click":
        pyautogui.doubleClick(x, y)
    elif action == "right_click":
        pyautogui.rightClick(x, y)
    else:
        pyautogui.click(x, y)
    audit("mouse_action", f"{action}:{x},{y}", approved=True)
    return {"ok": True, "action": action}


def lock_computer() -> dict:
    ctypes.windll.user32.LockWorkStation()
    audit("lock_computer", "Windows workstation locked", approved=True)
    return {"ok": True}
