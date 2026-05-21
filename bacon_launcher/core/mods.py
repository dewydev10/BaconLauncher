"""Modrinth FPS boost pack and custom mod import."""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Callable

import requests

MODRINTH_API = "https://api.modrinth.com/v2"
USER_AGENT = "BaconLauncher/1.1 (FPS boost pack)"

FPS_BOOST_MODS = [
    ("sodium", "Sodium", "GPU renderelés — nagy FPS"),
    ("lithium", "Lithium", "Játéklogika optimalizálás"),
    ("ferrite-core", "FerriteCore", "Kevesebb RAM"),
    ("entityculling", "Entity Culling", "Rejtett entitások kihagyása"),
    ("immediatelyfast", "ImmediatelyFast", "Gyorsabb rajzolás"),
    ("modernfix", "ModernFix", "Betöltés és memória"),
    ("dynamic-fps", "Dynamic FPS", "Háttérben kevesebb GPU"),
    ("reeses-sodium-options", "Reese's Sodium Options", "Sodium beállítások"),
    ("sodium-extra", "Sodium Extra", "Extra Sodium opciók"),
]


def _headers() -> dict[str, str]:
    return {"User-Agent": USER_AGENT}


def mods_directory(game_directory: str) -> Path:
    return Path(game_directory) / "mods"


def list_installed_mods(game_directory: str) -> list[str]:
    folder = mods_directory(game_directory)
    if not folder.exists():
        return []
    return sorted(p.name for p in folder.glob("*.jar"))


def import_mod_jar(source_path: str, game_directory: str) -> str:
    src = Path(source_path)
    if not src.exists() or src.suffix.lower() != ".jar":
        raise ValueError("Csak létező .jar mod fájl adható hozzá.")
    dest_dir = mods_directory(game_directory)
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / src.name
    shutil.copy2(src, dest)
    return dest.name


def remove_mod(filename: str, game_directory: str) -> None:
    path = mods_directory(game_directory) / filename
    if path.exists():
        path.unlink()


def fetch_mod_download_url(slug: str, game_version: str, loader: str = "fabric") -> tuple[str, str] | None:
    params = {
        "game_versions": json.dumps([game_version]),
        "loaders": json.dumps([loader]),
    }
    r = requests.get(
        f"{MODRINTH_API}/project/{slug}/version",
        params=params,
        headers=_headers(),
        timeout=30,
    )
    r.raise_for_status()
    versions = r.json()
    if not versions:
        return None
    for ver in versions:
        files = ver.get("files") or []
        primary = next((f for f in files if f.get("primary")), files[0] if files else None)
        if primary:
            return primary["url"], primary["filename"]
    return None


def install_fps_mods(
    game_directory: str,
    game_version: str,
    on_status: Callable[[str], None] | None = None,
    selected_slugs: list[str] | None = None,
) -> list[str]:
    dest_dir = mods_directory(game_directory)
    dest_dir.mkdir(parents=True, exist_ok=True)
    slugs = selected_slugs or [m[0] for m in FPS_BOOST_MODS]
    installed: list[str] = []

    for slug in slugs:
        label = next((n for s, n, _ in FPS_BOOST_MODS if s == slug), slug)
        if on_status:
            on_status(f"Mod letöltése: {label}…")
        try:
            info = fetch_mod_download_url(slug, game_version)
            if not info:
                continue
            url, filename = info
            dest = dest_dir / filename
            if dest.exists():
                installed.append(filename)
                continue
            resp = requests.get(url, headers=_headers(), timeout=120, stream=True)
            resp.raise_for_status()
            with dest.open("wb") as f:
                for chunk in resp.iter_content(chunk_size=65536):
                    f.write(chunk)
            installed.append(filename)
        except Exception:
            continue
    return installed
