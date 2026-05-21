"""Minecraft + Fabric installation helpers."""

from __future__ import annotations

from pathlib import Path

from minecraft_launcher_lib import install, mod_loader


def get_fabric_version_id(mc_version: str, minecraft_directory: str) -> str | None:
    versions_dir = Path(minecraft_directory) / "versions"
    if not versions_dir.exists():
        return None
    prefix = "fabric-loader-"
    suffix = f"-{mc_version}"
    matches = []
    for p in versions_dir.iterdir():
        if p.is_dir() and p.name.startswith(prefix) and p.name.endswith(suffix):
            matches.append(p.name)
    if not matches:
        return None
    matches.sort(reverse=True)
    return matches[0]


def install_fabric(mc_version: str, minecraft_directory: str) -> str:
    fabric = mod_loader.get_mod_loader("fabric")
    version_id = fabric.install(mc_version, minecraft_directory)
    if not version_id:
        version_id = get_fabric_version_id(mc_version, minecraft_directory) or mc_version
    install.install_minecraft_version(version_id, minecraft_directory)
    return version_id


def resolve_launch_version(
    mc_version: str,
    minecraft_directory: str,
    use_fabric: bool,
) -> str:
    if use_fabric:
        vid = get_fabric_version_id(mc_version, minecraft_directory)
        if vid:
            return vid
        return install_fabric(mc_version, minecraft_directory)
    return mc_version
