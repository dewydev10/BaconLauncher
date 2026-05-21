"""Discord Rich Presence — látható státusz a barátoknak."""

from __future__ import annotations

import time
from typing import Callable

# Alapértelmezett App ID — cseréld saját Discord Developer app ID-re.
# https://discord.com/developers/applications → New Application → Application ID
DEFAULT_APP_ID = "1234567890123456789"


class DiscordPresence:
    """Discord státusz kezelő (pypresence)."""

    def __init__(self) -> None:
        self._rpc = None
        self._connected = False
        self._start_time: float | None = None
        self._app_id = DEFAULT_APP_ID

    @property
    def connected(self) -> bool:
        return self._connected

    def connect(self, app_id: str) -> tuple[bool, str]:
        self._app_id = app_id.strip() or DEFAULT_APP_ID
        try:
            from pypresence import Presence
        except ImportError:
            return False, "Telepítsd: pip install pypresence"

        try:
            if self._rpc:
                try:
                    self._rpc.close()
                except Exception:
                    pass
            self._rpc = Presence(self._app_id)
            self._rpc.connect()
            self._connected = True
            self._set_idle()
            return True, "Discord csatlakozva — a státuszod látható."
        except Exception as exc:
            self._connected = False
            self._rpc = None
            return False, (
                f"Discord nem elérhető: {exc}\n"
                "Futtasd a Discord desktop appot, majd próbáld újra."
            )

    def disconnect(self) -> None:
        if self._rpc:
            try:
                self._rpc.clear()
                self._rpc.close()
            except Exception:
                pass
        self._rpc = None
        self._connected = False
        self._start_time = None

    def _set_idle(self) -> None:
        if not self._rpc or not self._connected:
            return
        try:
            self._rpc.update(
                state="A launcheren",
                details="Bacon Launcher",
                large_image="bacon",
                large_text="Bacon Launcher v1.2",
            )
        except Exception:
            pass

    def set_playing(
        self,
        username: str,
        version: str,
        *,
        use_fabric: bool = True,
        fps_boost: bool = True,
    ) -> None:
        if not self._rpc or not self._connected:
            return
        loader = "Fabric + modok" if use_fabric else "Vanilla"
        boost = " · FPS Boost" if fps_boost else ""
        self._start_time = time.time()
        try:
            self._rpc.update(
                state=f"MC {version} · {loader}{boost}",
                details=f"Játékban mint {username}",
                large_image="minecraft",
                large_text="Minecraft",
                small_image="bacon",
                small_text="Bacon Launcher",
                start=int(self._start_time),
            )
        except Exception:
            pass

    def set_server(self, server_type: str, version: str) -> None:
        if not self._rpc or not self._connected:
            return
        self._start_time = time.time()
        try:
            self._rpc.update(
                state=f"{server_type} · {version}",
                details="Szerver futtatása",
                large_image="minecraft",
                large_text="Minecraft Server",
                small_image="bacon",
                small_text="Bacon Launcher",
                start=int(self._start_time),
            )
        except Exception:
            pass

    def clear(self) -> None:
        if self._rpc and self._connected:
            try:
                self._rpc.clear()
            except Exception:
                pass
        self._set_idle()


_presence = DiscordPresence()


def get_presence() -> DiscordPresence:
    return _presence
