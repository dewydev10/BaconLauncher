"""Download and run Purpur / Spigot Minecraft servers."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Callable

import requests

PURPUR_API = "https://api.purpurmc.org/v2/purpur"
USER_AGENT = "BaconLauncher/1.1"


def server_root(game_directory: str) -> Path:
    path = Path(game_directory) / "bacon-servers"
    path.mkdir(parents=True, exist_ok=True)
    return path


def _headers() -> dict[str, str]:
    return {"User-Agent": USER_AGENT}


def fetch_purpur_versions() -> list[str]:
    r = requests.get(PURPUR_API, headers=_headers(), timeout=30)
    r.raise_for_status()
    data = r.json()
    versions = data.get("versions", [])
    return [v for v in versions if v.replace(".", "").isdigit() or v[0].isdigit()]


def download_purpur(
    mc_version: str,
    game_directory: str,
    on_status: Callable[[str], None] | None = None,
) -> Path:
    if on_status:
        on_status(f"Purpur build keresése ({mc_version})…")
    r = requests.get(f"{PURPUR_API}/{mc_version}", headers=_headers(), timeout=30)
    r.raise_for_status()
    data = r.json()
    builds = data.get("builds", {}).get("all", [])
    if not builds:
        raise RuntimeError(f"Nincs Purpur build ehhez a verzióhoz: {mc_version}")
    build = builds[-1]
    url = f"{PURPUR_API}/{mc_version}/{build}/download"
    dest = server_root(game_directory) / f"purpur-{mc_version}.jar"
    if on_status:
        on_status("Purpur letöltése…")
    resp = requests.get(url, headers=_headers(), timeout=300, stream=True)
    resp.raise_for_status()
    with dest.open("wb") as f:
        for chunk in resp.iter_content(chunk_size=65536):
            f.write(chunk)
    _ensure_eula(server_root(game_directory))
    return dest


def download_spigot(
    mc_version: str,
    game_directory: str,
    on_status: Callable[[str], None] | None = None,
) -> Path:
    """Download Spigot via PaperMC build API mirror (pre-built)."""
    if on_status:
        on_status(f"Spigot/Paper build keresése ({mc_version})…")
    # Paper API provides reliable downloads; Spigot builds are not directly hosted anymore.
    r = requests.get(
        f"https://api.papermc.io/v2/projects/paper/versions/{mc_version}/builds",
        headers=_headers(),
        timeout=30,
    )
    if r.status_code == 404:
        raise RuntimeError(f"Nincs elérhető Spigot/Paper build: {mc_version}")
    r.raise_for_status()
    builds = r.json().get("builds", [])
    if not builds:
        raise RuntimeError(f"Nincs build: {mc_version}")
    build = builds[-1]
    build_num = build["build"]
    dl = requests.get(
        f"https://api.papermc.io/v2/projects/paper/versions/{mc_version}/builds/{build_num}/downloads/paper-{mc_version}-{build_num}.jar",
        headers=_headers(),
        timeout=30,
    )
    dl.raise_for_status()
    url = dl.json()["downloads"]["application"]["url"]
    dest = server_root(game_directory) / f"spigot-{mc_version}.jar"
    if on_status:
        on_status("Spigot (Paper) letöltése…")
    resp = requests.get(url, headers=_headers(), timeout=300, stream=True)
    resp.raise_for_status()
    with dest.open("wb") as f:
        for chunk in resp.iter_content(chunk_size=65536):
            f.write(chunk)
    _ensure_eula(server_root(game_directory))
    return dest


def _ensure_eula(server_dir: Path) -> None:
    eula = server_dir / "eula.txt"
    if not eula.exists():
        eula.write_text("eula=true\n", encoding="utf-8")


def launch_server(
    jar_path: Path,
    ram_mb: int,
    java_path: str,
    server_dir: Path | None = None,
) -> subprocess.Popen:
    work = server_dir or jar_path.parent
    work.mkdir(parents=True, exist_ok=True)
    _ensure_eula(work)
    java = java_path or "java"
    cmd = [
        java,
        f"-Xmx{ram_mb}M",
        f"-Xms{min(512, ram_mb)}M",
        "-jar",
        str(jar_path),
        "nogui",
    ]
    return subprocess.Popen(cmd, cwd=str(work))
