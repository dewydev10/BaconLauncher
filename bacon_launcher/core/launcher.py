"""Download and launch Minecraft in a background thread."""

from __future__ import annotations

import subprocess
from pathlib import Path

import minecraft_launcher_lib
from PyQt6.QtCore import QObject, pyqtSignal

from bacon_launcher.core.auth import offline_credentials
from bacon_launcher.core.installer import resolve_launch_version
from bacon_launcher.core.jvm_boost import build_jvm_args
from bacon_launcher.core.mods import install_fps_mods


class LaunchWorker(QObject):
    status = pyqtSignal(str)
    progress = pyqtSignal(int, int)
    finished = pyqtSignal(bool, str)

    def __init__(
        self,
        username: str,
        version: str,
        ram_mb: int,
        java_path: str,
        game_directory: str,
        window_width: int,
        window_height: int,
        fullscreen: bool,
        use_fabric: bool = True,
        fps_boost: bool = True,
        install_fps_mods_flag: bool = True,
    ) -> None:
        super().__init__()
        self.username = username
        self.version = version
        self.ram_mb = ram_mb
        self.java_path = java_path.strip()
        self.game_directory = game_directory.strip()
        self.window_width = window_width
        self.window_height = window_height
        self.fullscreen = fullscreen
        self.use_fabric = use_fabric
        self.fps_boost = fps_boost
        self.install_fps_mods_flag = install_fps_mods_flag

    def run(self) -> None:
        try:
            creds = offline_credentials(self.username)
            mc_dir = self.game_directory or minecraft_launcher_lib.utils.get_minecraft_directory()

            callback: minecraft_launcher_lib.types.CallbackDict = {
                "setStatus": lambda s: self.status.emit(s),
                "setProgress": lambda p: self._emit_progress(p),
                "setMax": lambda m: self._max_progress(m),
            }
            self._max_val = 100

            self.status.emit(f"Verzió telepítése: {self.version}…")
            minecraft_launcher_lib.install.install_minecraft_version(
                self.version, mc_dir, callback=callback
            )

            launch_version = self.version
            if self.use_fabric:
                self.status.emit("Fabric telepítése…")
                launch_version = resolve_launch_version(self.version, mc_dir, use_fabric=True)

            if self.install_fps_mods_flag and self.use_fabric:
                self.status.emit("FPS boost modok telepítése…")
                install_fps_mods(
                    mc_dir,
                    self.version,
                    on_status=lambda s: self.status.emit(s),
                )

            self.status.emit("Indítási parancs összeállítása…")
            options: minecraft_launcher_lib.types.MinecraftOptions = {
                **creds,
                "launcherName": "Bacon Launcher",
                "launcherVersion": "1.1.0",
                "gameDirectory": mc_dir,
                "jvmArguments": build_jvm_args(self.ram_mb, self.fps_boost),
            }
            if self.java_path:
                options["executablePath"] = self.java_path
            if self.fullscreen:
                options["customResolution"] = True
                options["resolutionWidth"] = str(self.window_width)
                options["resolutionHeight"] = str(self.window_height)

            command = minecraft_launcher_lib.command.get_minecraft_command(
                launch_version, mc_dir, options
            )

            self.status.emit("Minecraft indítása…")
            subprocess.Popen(command, cwd=mc_dir)
            self.finished.emit(True, "A játék elindult. Jó szórakozást!")
        except Exception as exc:
            self.finished.emit(False, str(exc))

    _max_val = 100
    _current = 0

    def _max_progress(self, maximum: int) -> None:
        self._max_val = max(maximum, 1)
        self.progress.emit(self._current, self._max_val)

    def _emit_progress(self, value: int) -> None:
        self._current = value
        self.progress.emit(value, self._max_val)


class ModInstallWorker(QObject):
    status = pyqtSignal(str)
    finished = pyqtSignal(bool, str)

    def __init__(self, game_directory: str, game_version: str) -> None:
        super().__init__()
        self.game_directory = game_directory
        self.game_version = game_version

    def run(self) -> None:
        try:
            result = install_fps_mods(
                self.game_directory,
                self.game_version,
                on_status=lambda s: self.status.emit(s),
            )
            self.finished.emit(True, f"{len(result)} FPS mod telepítve.")
        except Exception as exc:
            self.finished.emit(False, str(exc))


class ServerWorker(QObject):
    status = pyqtSignal(str)
    finished = pyqtSignal(bool, str)

    def __init__(
        self,
        server_type: str,
        version: str,
        ram_mb: int,
        java_path: str,
        game_directory: str,
        download_only: bool = False,
    ) -> None:
        super().__init__()
        self.server_type = server_type
        self.version = version
        self.ram_mb = ram_mb
        self.java_path = java_path.strip()
        self.game_directory = game_directory.strip()
        self.download_only = download_only

    def run(self) -> None:
        try:
            from bacon_launcher.core.server import download_purpur, download_spigot, launch_server

            mc_dir = self.game_directory or minecraft_launcher_lib.utils.get_minecraft_directory()
            on_status = lambda s: self.status.emit(s)

            if self.server_type == "purpur":
                jar = download_purpur(self.version, mc_dir, on_status=on_status)
            else:
                jar = download_spigot(self.version, mc_dir, on_status=on_status)

            if self.download_only:
                self.finished.emit(True, f"Szerver letöltve: {jar.name}")
                return

            self.status.emit("Szerver indítása…")
            launch_server(jar, self.ram_mb, self.java_path, jar.parent)
            self.finished.emit(True, f"Szerver fut: {jar.name}")
        except Exception as exc:
            self.finished.emit(False, str(exc))


def list_versions() -> list[str]:
    try:
        versions = minecraft_launcher_lib.utils.get_version_list()
        return [v["id"] for v in versions if v["type"] in ("release", "snapshot")]
    except Exception:
        return ["1.21.4", "1.21.1", "1.20.6", "1.20.4", "1.19.4", "1.18.2", "1.16.5", "1.12.2"]


def default_java() -> str:
    try:
        return minecraft_launcher_lib.utils.get_java_executable()
    except Exception:
        return "java"


def assets_root() -> Path:
    return Path(__file__).resolve().parents[2]
