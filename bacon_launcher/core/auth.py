"""Offline (cracked) authentication — no Microsoft login."""

from __future__ import annotations

import hashlib
import uuid


def offline_uuid(username: str) -> str:
    """Minecraft-compatible offline UUID from username."""
    digest = hashlib.md5(f"OfflinePlayer:{username}".encode("utf-8")).digest()
    return str(uuid.UUID(bytes=bytes(digest[:16]), version=3))


def offline_credentials(username: str) -> dict[str, str]:
    name = username.strip()
    if not name:
        raise ValueError("A felhasználónév nem lehet üres.")
    if len(name) > 16:
        raise ValueError("Maximum 16 karakter lehet a név.")
    return {
        "username": name,
        "uuid": offline_uuid(name),
        "token": "",
    }
