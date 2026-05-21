"""Persistent launcher settings."""

from __future__ import annotations

import json
import os
import platform
from pathlib import Path


def config_dir() -> Path:
    if platform.system() == "Windows":
        base = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
    elif platform.system() == "Darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    path = base / "bacon-launcher"
    path.mkdir(parents=True, exist_ok=True)
    return path


def config_path() -> Path:
    return config_dir() / "settings.json"


DEFAULTS = {
    "username": "BaconPlayer",
    "version": "",
    "ram_mb": 4096,
    "java_path": "",
    "game_directory": "",
    "window_width": 1280,
    "window_height": 720,
    "fullscreen": False,
    "edition": "java",
    "use_fabric": True,
    "fps_boost": True,
    "install_fps_mods": True,
    "server_type": "purpur",
    "server_ram_mb": 2048,
    "discord_enabled": True,
    "discord_app_id": "",
}


def load_settings() -> dict:
    path = config_path()
    if not path.exists():
        return DEFAULTS.copy()
    try:
        with path.open(encoding="utf-8") as f:
            data = json.load(f)
        merged = DEFAULTS.copy()
        merged.update(data)
        return merged
    except (json.JSONDecodeError, OSError):
        return DEFAULTS.copy()


def save_settings(data: dict) -> None:
    path = config_path()
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
