"""Main launcher window."""

from __future__ import annotations

from pathlib import Path

from PyQt6.QtCore import Qt, QThread, pyqtSlot
from PyQt6.QtGui import QIcon, QPixmap
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QSlider,
    QSpinBox,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

import minecraft_launcher_lib

from bacon_launcher.core import config
from bacon_launcher.core.mods import FPS_BOOST_MODS, import_mod_jar, list_installed_mods, remove_mod
from bacon_launcher.core.discord_rpc import DEFAULT_APP_ID, get_presence
from bacon_launcher.core.launcher import (
    LaunchWorker,
    ModInstallWorker,
    ServerWorker,
    assets_root,
    default_java,
    list_versions,
)
from bacon_launcher.ui.styles import build_stylesheet


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Bacon Launcher")
        self.setMinimumSize(980, 640)
        self.resize(1060, 700)

        self.settings = config.load_settings()
        self._thread: QThread | None = None
        self._worker: LaunchWorker | ServerWorker | None = None
        self._discord = get_presence()

        icon_path = assets_root() / "bacon.png"
        if icon_path.exists():
            self.setWindowIcon(QIcon(str(icon_path)))

        self._build_ui()
        self._load_settings_into_ui()
        self._init_discord()

    def _build_ui(self) -> None:
        root = QWidget()
        root.setObjectName("centralRoot")
        self.setCentralWidget(root)

        layout = QHBoxLayout(root)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self._build_sidebar())

        main = QWidget()
        main_layout = QVBoxLayout(main)
        main_layout.setContentsMargins(28, 24, 28, 20)
        main_layout.setSpacing(16)

        header = QHBoxLayout()
        title = QLabel("Bacon Launcher")
        title.setObjectName("title")
        self.subtitle_label = QLabel("Java · Fabric · FPS Boost · Discord")
        self.subtitle_label.setObjectName("subtitle")
        title_col = QVBoxLayout()
        title_col.addWidget(title)
        title_col.addWidget(self.subtitle_label)
        header.addLayout(title_col)
        header.addStretch()
        badge = QLabel("CRACKED / OFFLINE")
        badge.setObjectName("badge")
        header.addWidget(badge, alignment=Qt.AlignmentFlag.AlignTop)
        main_layout.addLayout(header)

        tabs = QTabWidget()
        tabs.addTab(self._build_play_tab(), "Játék")
        tabs.addTab(self._build_mods_tab(), "Modok")
        tabs.addTab(self._build_server_tab(), "Szerver")
        tabs.addTab(self._build_discord_tab(), "Discord")
        tabs.addTab(self._build_settings_tab(), "Beállítások")
        main_layout.addWidget(tabs)

        self.status_label = QLabel("Kész az indításra.")
        self.status_label.setObjectName("subtitle")
        main_layout.addWidget(self.status_label)

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.setVisible(False)
        main_layout.addWidget(self.progress)

        self.log = QTextEdit()
        self.log.setObjectName("log")
        self.log.setReadOnly(True)
        self.log.setMaximumHeight(110)
        self.log.setPlaceholderText("Napló…")
        main_layout.addWidget(self.log)

        layout.addWidget(main, stretch=1)

    def _build_sidebar(self) -> QFrame:
        side = QFrame()
        side.setObjectName("sidebar")
        side.setFixedWidth(260)
        lay = QVBoxLayout(side)
        lay.setContentsMargins(20, 28, 20, 20)
        lay.setSpacing(16)

        avatar_path = assets_root() / "bacon.png"
        avatar = QLabel()
        avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        if avatar_path.exists():
            pix = QPixmap(str(avatar_path))
            avatar.setPixmap(
                pix.scaled(120, 120, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            )
        lay.addWidget(avatar)

        self.profile_name = QLabel(self.settings.get("username", "BaconPlayer"))
        self.profile_name.setObjectName("profileName")
        self.profile_name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(self.profile_name)

        offline_lbl = QLabel("Offline profil")
        offline_lbl.setObjectName("subtitle")
        offline_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(offline_lbl)

        lay.addSpacing(8)
        lay.addWidget(QLabel("Felhasználónév"))
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("pl. BaconKing")
        self.username_input.setMaxLength(16)
        self.username_input.textChanged.connect(self._on_username_changed)
        lay.addWidget(self.username_input)

        hint = QLabel("Ezzel a névvel lépsz be — egyjátékos és cracked szervereken.")
        hint.setObjectName("subtitle")
        hint.setWordWrap(True)
        lay.addWidget(hint)

        lay.addStretch()
        ver_lbl = QLabel("Bacon Launcher v1.2")
        ver_lbl.setObjectName("subtitle")
        ver_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(ver_lbl)
        return side

    def _build_play_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setSpacing(14)

        card = QFrame()
        card.setObjectName("card")
        card_lay = QVBoxLayout(card)
        card_lay.setContentsMargins(20, 18, 20, 18)
        form = QFormLayout()
        form.setSpacing(12)

        self.version_combo = QComboBox()
        self.version_combo.setMinimumWidth(280)
        self.version_combo.addItems(list_versions())
        form.addRow("Minecraft verzió", self.version_combo)

        self.loader_combo = QComboBox()
        self.loader_combo.addItems(["Fabric (modok)", "Vanilla"])
        form.addRow("Kliens típus", self.loader_combo)

        ram_row = QHBoxLayout()
        self.ram_slider = QSlider(Qt.Orientation.Horizontal)
        self.ram_slider.setRange(1024, 16384)
        self.ram_slider.setSingleStep(512)
        self.ram_slider.valueChanged.connect(self._on_ram_slider)
        self.ram_label = QLabel("4096 MB")
        self.ram_label.setMinimumWidth(72)
        ram_row.addWidget(self.ram_slider)
        ram_row.addWidget(self.ram_label)
        ram_w = QWidget()
        ram_w.setLayout(ram_row)
        form.addRow("RAM (Max)", ram_w)

        self.fps_boost_check = QCheckBox("FPS Boost JVM flag-ek")
        self.fps_boost_check.setChecked(True)
        form.addRow("Teljesítmény", self.fps_boost_check)

        self.install_mods_check = QCheckBox("FPS boost modok telepítése indításkor")
        self.install_mods_check.setChecked(True)
        form.addRow("Modok", self.install_mods_check)

        card_lay.addLayout(form)
        lay.addWidget(card)

        info = QLabel(
            "Fabric + Sodium/Lithium FPS mod csomag.\n"
            "Discord fülön bekapcsolhatod a Rich Presence-t — barátaid látják mit csinálsz."
        )
        info.setObjectName("subtitle")
        info.setWordWrap(True)
        lay.addWidget(info)

        btn_row = QHBoxLayout()
        self.play_btn = QPushButton("  JÁTÉK INDÍTÁSA  ")
        self.play_btn.setObjectName("primary")
        self.play_btn.clicked.connect(self._on_play)
        btn_row.addWidget(self.play_btn)
        btn_row.addStretch()
        refresh_btn = QPushButton("Verziók frissítése")
        refresh_btn.setObjectName("ghost")
        refresh_btn.clicked.connect(self._refresh_versions)
        btn_row.addWidget(refresh_btn)
        lay.addLayout(btn_row)
        lay.addStretch()
        return w

    def _build_mods_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)

        card = QFrame()
        card.setObjectName("card")
        inner = QVBoxLayout(card)
        inner.setContentsMargins(20, 18, 20, 18)

        inner.addWidget(QLabel("FPS Boost csomag (Fabric / Modrinth)"))
        desc = QLabel("Sodium, Lithium, FerriteCore és több — automatikus letöltés.")
        desc.setObjectName("subtitle")
        inner.addWidget(desc)

        for _slug, name, tip in FPS_BOOST_MODS[:6]:
            row = QLabel(f"• {name} — {tip}")
            row.setObjectName("subtitle")
            inner.addWidget(row)
        more = QLabel(f"… és még {len(FPS_BOOST_MODS) - 6} mod")
        more.setObjectName("subtitle")
        inner.addWidget(more)

        btn_row = QHBoxLayout()
        dl_btn = QPushButton("FPS modok letöltése")
        dl_btn.setObjectName("ghost")
        dl_btn.clicked.connect(self._download_fps_mods)
        btn_row.addWidget(dl_btn)
        add_btn = QPushButton("Saját .jar hozzáadása")
        add_btn.setObjectName("ghost")
        add_btn.clicked.connect(self._add_custom_mod)
        btn_row.addWidget(add_btn)
        rm_btn = QPushButton("Kijelölt törlése")
        rm_btn.setObjectName("ghost")
        rm_btn.clicked.connect(self._remove_selected_mod)
        btn_row.addWidget(rm_btn)
        inner.addLayout(btn_row)

        self.mods_list = QListWidget()
        self.mods_list.setMinimumHeight(160)
        inner.addWidget(self.mods_list)

        lay.addWidget(card)
        lay.addStretch()
        return w

    def _build_server_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)

        card = QFrame()
        card.setObjectName("card")
        inner = QVBoxLayout(card)
        inner.setContentsMargins(20, 18, 20, 18)
        form = QFormLayout()

        self.server_type_combo = QComboBox()
        self.server_type_combo.addItems(["Purpur", "Spigot (Paper build)"])
        form.addRow("Szerver típus", self.server_type_combo)

        self.server_version_combo = QComboBox()
        self.server_version_combo.addItems(
            ["1.21.4", "1.21.1", "1.20.6", "1.20.4", "1.19.4", "1.18.2", "1.16.5"]
        )
        form.addRow("Verzió", self.server_version_combo)

        self.server_ram_spin = QSpinBox()
        self.server_ram_spin.setRange(1024, 16384)
        self.server_ram_spin.setSingleStep(512)
        self.server_ram_spin.setSuffix(" MB")
        form.addRow("Szerver RAM", self.server_ram_spin)

        inner.addLayout(form)

        hint = QLabel(
            "Purpur: optimalizált Paper fork.\n"
            "Spigot: Paper API-n keresztül (megbízható letöltés).\n"
            "EULA automatikusan elfogadva a bacon-servers mappában."
        )
        hint.setObjectName("subtitle")
        hint.setWordWrap(True)
        inner.addWidget(hint)

        srow = QHBoxLayout()
        dl_srv = QPushButton("Szerver letöltése")
        dl_srv.setObjectName("ghost")
        dl_srv.clicked.connect(lambda: self._on_server(download_only=True))
        srow.addWidget(dl_srv)
        run_srv = QPushButton("Szerver indítása")
        run_srv.setObjectName("primary")
        run_srv.clicked.connect(lambda: self._on_server(download_only=False))
        srow.addWidget(run_srv)
        inner.addLayout(srow)

        lay.addWidget(card)
        lay.addStretch()
        return w

    def _build_discord_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)

        card = QFrame()
        card.setObjectName("card")
        inner = QVBoxLayout(card)
        inner.setContentsMargins(20, 18, 20, 18)

        title = QLabel("Discord Rich Presence")
        title.setObjectName("title")
        inner.addWidget(title)

        desc = QLabel(
            "A Discord profilodon látszik mit csinálsz:\n"
            "• Játék indításakor: felhasználónév, verzió, Fabric/Vanilla\n"
            "• Szerver indításakor: Purpur/Spigot + verzió\n"
            "• Időzítő — mióta játszol\n\n"
            "Kell: Discord desktop app fut + saját Application ID.\n"
            "Létrehozás: discord.com/developers → New Application → Application ID"
        )
        desc.setObjectName("subtitle")
        desc.setWordWrap(True)
        inner.addWidget(desc)

        self.discord_check = QCheckBox("Discord státusz engedélyezése")
        self.discord_check.setChecked(True)
        inner.addWidget(self.discord_check)

        form = QFormLayout()
        self.discord_app_id = QLineEdit()
        self.discord_app_id.setPlaceholderText(f"pl. {DEFAULT_APP_ID}")
        form.addRow("Application ID", self.discord_app_id)
        inner.addLayout(form)

        row = QHBoxLayout()
        connect_btn = QPushButton("Discord csatlakozás")
        connect_btn.setObjectName("primary")
        connect_btn.clicked.connect(self._discord_connect)
        row.addWidget(connect_btn)
        test_btn = QPushButton("Teszt státusz")
        test_btn.setObjectName("ghost")
        test_btn.clicked.connect(self._discord_test)
        row.addWidget(test_btn)
        inner.addLayout(row)

        self.discord_status = QLabel("Discord: nincs csatlakozva")
        self.discord_status.setObjectName("subtitle")
        self.discord_status.setWordWrap(True)
        inner.addWidget(self.discord_status)

        lay.addWidget(card)
        lay.addStretch()
        return w

    def _build_settings_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)

        card = QFrame()
        card.setObjectName("card")
        inner = QVBoxLayout(card)
        inner.setContentsMargins(20, 18, 20, 18)
        form = QFormLayout()

        self.java_input = QLineEdit()
        self.java_input.setPlaceholderText("Üres = automatikus felismerés")
        browse_java = QPushButton("…")
        browse_java.setObjectName("ghost")
        browse_java.setFixedWidth(36)
        browse_java.clicked.connect(self._browse_java)
        java_row = QHBoxLayout()
        java_row.addWidget(self.java_input)
        java_row.addWidget(browse_java)
        java_w = QWidget()
        java_w.setLayout(java_row)
        form.addRow("Java útvonal", java_w)

        self.game_dir_input = QLineEdit()
        self.game_dir_input.setPlaceholderText(str(minecraft_launcher_lib.utils.get_minecraft_directory()))
        form.addRow(".minecraft mappa", self.game_dir_input)

        res_row = QHBoxLayout()
        self.width_spin = QSpinBox()
        self.width_spin.setRange(640, 3840)
        self.height_spin = QSpinBox()
        self.height_spin.setRange(480, 2160)
        res_row.addWidget(self.width_spin)
        res_row.addWidget(QLabel("×"))
        res_row.addWidget(self.height_spin)
        res_w = QWidget()
        res_w.setLayout(res_row)
        form.addRow("Felbontás", res_w)

        self.fullscreen_check = QCheckBox("Teljes képernyő indításkor")
        form.addRow("", self.fullscreen_check)

        inner.addLayout(form)
        lay.addWidget(card)

        web_btn = QPushButton("Weboldal megnyitása")
        web_btn.setObjectName("ghost")
        web_btn.clicked.connect(self._open_website)
        lay.addWidget(web_btn, alignment=Qt.AlignmentFlag.AlignLeft)

        save_btn = QPushButton("Beállítások mentése")
        save_btn.setObjectName("ghost")
        save_btn.clicked.connect(self._save_settings)
        lay.addWidget(save_btn, alignment=Qt.AlignmentFlag.AlignLeft)
        lay.addStretch()
        return w

    def _game_dir(self) -> str:
        return self.game_dir_input.text().strip() or minecraft_launcher_lib.utils.get_minecraft_directory()

    def _refresh_mod_list(self) -> None:
        self.mods_list.clear()
        self.mods_list.addItems(list_installed_mods(self._game_dir()))

    def _load_settings_into_ui(self) -> None:
        s = self.settings
        self.username_input.setText(s.get("username", "BaconPlayer"))
        self.profile_name.setText(s.get("username", "BaconPlayer"))
        ram = int(s.get("ram_mb", 4096))
        self.ram_slider.setValue(ram)
        self.ram_label.setText(f"{ram} MB")
        self.java_input.setText(s.get("java_path", "") or default_java())
        self.game_dir_input.setText(s.get("game_directory", ""))
        self.width_spin.setValue(int(s.get("window_width", 1280)))
        self.height_spin.setValue(int(s.get("window_height", 720)))
        self.fullscreen_check.setChecked(bool(s.get("fullscreen", False)))
        self.fps_boost_check.setChecked(bool(s.get("fps_boost", True)))
        self.install_mods_check.setChecked(bool(s.get("install_fps_mods", True)))
        self.loader_combo.setCurrentIndex(0 if s.get("use_fabric", True) else 1)
        self.server_type_combo.setCurrentIndex(0 if s.get("server_type", "purpur") == "purpur" else 1)
        self.server_ram_spin.setValue(int(s.get("server_ram_mb", 2048)))
        self.discord_check.setChecked(bool(s.get("discord_enabled", True)))
        app_id = s.get("discord_app_id", "") or DEFAULT_APP_ID
        self.discord_app_id.setText(app_id)

        ver = s.get("version", "")
        if ver:
            idx = self.version_combo.findText(ver)
            if idx >= 0:
                self.version_combo.setCurrentIndex(idx)
            else:
                self.version_combo.insertItem(0, ver)
                self.version_combo.setCurrentIndex(0)
        else:
            idx = self.version_combo.findText(self._pick_default_version())
            if idx >= 0:
                self.version_combo.setCurrentIndex(idx)

        srv_ver = s.get("server_version", "")
        if srv_ver:
            idx = self.server_version_combo.findText(srv_ver)
            if idx >= 0:
                self.server_version_combo.setCurrentIndex(idx)

        self._refresh_mod_list()

    def _pick_default_version(self) -> str:
        try:
            return minecraft_launcher_lib.utils.get_latest_version()["release"]
        except Exception:
            return "1.21.4"

    @pyqtSlot(str)
    def _on_username_changed(self, text: str) -> None:
        self.profile_name.setText(text or "…")

    @pyqtSlot(int)
    def _on_ram_slider(self, value: int) -> None:
        self.ram_label.setText(f"{value} MB")

    def _init_discord(self) -> None:
        if self.settings.get("discord_enabled", True):
            app_id = self.settings.get("discord_app_id", "") or DEFAULT_APP_ID
            ok, msg = self._discord.connect(app_id)
            self.discord_status.setText(f"Discord: {msg}")
            if ok:
                self._append_log(msg)

    def _discord_connect(self) -> None:
        app_id = self.discord_app_id.text().strip() or DEFAULT_APP_ID
        if self._discord.connected:
            self._discord.disconnect()
        ok, msg = self._discord.connect(app_id)
        self.discord_status.setText(f"Discord: {msg}")
        self._append_log(msg)
        if not ok:
            QMessageBox.warning(self, "Discord", msg)

    def _discord_test(self) -> None:
        if not self._discord.connected:
            self._discord_connect()
        if self._discord.connected:
            self._discord.set_playing(
                self.username_input.text().strip() or "BaconPlayer",
                self.version_combo.currentText() or "1.21.4",
                use_fabric=self.loader_combo.currentIndex() == 0,
                fps_boost=self.fps_boost_check.isChecked(),
            )
            self.discord_status.setText("Discord: teszt státusz beállítva — nézd a profilodat!")
            self._append_log("Discord teszt státusz aktív.")

    def _open_website(self) -> None:
        import webbrowser

        site = assets_root() / "WEBSITE" / "index.html"
        if site.exists():
            webbrowser.open(site.as_uri())
        else:
            QMessageBox.information(self, "Weboldal", "A WEBSITE/index.html nem található.")

    def _append_log(self, msg: str) -> None:
        self.log.append(msg)

    def _refresh_versions(self) -> None:
        current = self.version_combo.currentText()
        self.version_combo.clear()
        self.version_combo.addItems(list_versions())
        idx = self.version_combo.findText(current)
        if idx >= 0:
            self.version_combo.setCurrentIndex(idx)
        self._append_log("Verziólista frissítve.")

    def _browse_java(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Java választása", "", "Java (java*)")
        if path:
            self.java_input.setText(path)

    def _collect_settings(self) -> dict:
        return {
            "username": self.username_input.text().strip() or "BaconPlayer",
            "version": self.version_combo.currentText(),
            "ram_mb": self.ram_slider.value(),
            "java_path": self.java_input.text().strip(),
            "game_directory": self.game_dir_input.text().strip(),
            "window_width": self.width_spin.value(),
            "window_height": self.height_spin.value(),
            "fullscreen": self.fullscreen_check.isChecked(),
            "use_fabric": self.loader_combo.currentIndex() == 0,
            "fps_boost": self.fps_boost_check.isChecked(),
            "install_fps_mods": self.install_mods_check.isChecked(),
            "server_type": "purpur" if self.server_type_combo.currentIndex() == 0 else "spigot",
            "server_version": self.server_version_combo.currentText(),
            "server_ram_mb": self.server_ram_spin.value(),
            "discord_enabled": self.discord_check.isChecked(),
            "discord_app_id": self.discord_app_id.text().strip(),
        }

    def _save_settings(self) -> None:
        self.settings = self._collect_settings()
        config.save_settings(self.settings)
        self._append_log("Beállítások mentve.")
        QMessageBox.information(self, "Mentve", "A beállítások el lettek mentve.")

    def _download_fps_mods(self) -> None:
        if self._thread and self._thread.isRunning():
            return
        data = self._collect_settings()
        if not data["use_fabric"]:
            QMessageBox.information(self, "Fabric kell", "A modok Fabricet igényelnek. Válaszd a Fabric klienst!")
            return

        self._start_worker(
            ModInstallWorker(self._game_dir(), data["version"]),
            busy_play=False,
        )

    def _add_custom_mod(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Mod .jar", "", "JAR (*.jar)")
        if not path:
            return
        try:
            name = import_mod_jar(path, self._game_dir())
            self._refresh_mod_list()
            self._append_log(f"Mod hozzáadva: {name}")
        except Exception as exc:
            QMessageBox.warning(self, "Hiba", str(exc))

    def _remove_selected_mod(self) -> None:
        item = self.mods_list.currentItem()
        if not item:
            return
        remove_mod(item.text(), self._game_dir())
        self._refresh_mod_list()

    def _on_server(self, download_only: bool) -> None:
        if self._thread and self._thread.isRunning():
            return
        data = self._collect_settings()
        config.save_settings(data)
        stype = "purpur" if self.server_type_combo.currentIndex() == 0 else "spigot"
        self._start_worker(
            ServerWorker(
                server_type=stype,
                version=self.server_version_combo.currentText(),
                ram_mb=self.server_ram_spin.value(),
                java_path=data["java_path"],
                game_directory=data["game_directory"],
                download_only=download_only,
            ),
            busy_play=False,
        )

    def _on_play(self) -> None:
        if self._thread and self._thread.isRunning():
            return

        data = self._collect_settings()
        if not data["username"]:
            QMessageBox.warning(self, "Hiányzó név", "Adj meg egy felhasználónevet!")
            return

        config.save_settings(data)
        self.settings = data

        if not data["version"]:
            QMessageBox.warning(self, "Hiányzó verzió", "Válassz Minecraft verziót!")
            return

        self._start_worker(
            LaunchWorker(
                username=data["username"],
                version=data["version"],
                ram_mb=data["ram_mb"],
                java_path=data["java_path"],
                game_directory=data["game_directory"],
                window_width=data["window_width"],
                window_height=data["window_height"],
                fullscreen=data["fullscreen"],
                use_fabric=data["use_fabric"],
                fps_boost=data["fps_boost"],
                install_fps_mods_flag=data["install_fps_mods"],
            )
        )

    def _start_worker(self, worker: LaunchWorker | ServerWorker, busy_play: bool = True) -> None:
        self._thread = QThread()
        self._worker = worker
        self._worker.moveToThread(self._thread)
        self._thread.started.connect(self._worker.run)
        self._worker.status.connect(self._on_status)
        if hasattr(self._worker, "progress"):
            self._worker.progress.connect(self._on_progress)
        self._worker.finished.connect(self._on_finished)
        self._worker.finished.connect(self._thread.quit)
        self._worker.finished.connect(self._worker.deleteLater)
        self._thread.finished.connect(self._thread.deleteLater)
        if busy_play:
            self.play_btn.setEnabled(False)
        self.progress.setVisible(True)
        self.progress.setValue(0)
        self._thread.start()

    @pyqtSlot(str)
    def _on_status(self, text: str) -> None:
        self.status_label.setText(text)
        self._append_log(text)

    @pyqtSlot(int, int)
    def _on_progress(self, current: int, maximum: int) -> None:
        if maximum > 0:
            pct = int((current / maximum) * 100)
            self.progress.setValue(min(pct, 100))

    @pyqtSlot(bool, str)
    def _on_finished(self, ok: bool, message: str) -> None:
        self.play_btn.setEnabled(True)
        self.progress.setVisible(False)
        self.status_label.setText(message)
        self._append_log(message)
        if ok and self.discord_check.isChecked() and self._discord.connected:
            data = self._collect_settings()
            if isinstance(self._worker, LaunchWorker):
                self._discord.set_playing(
                    data["username"],
                    data["version"],
                    use_fabric=data["use_fabric"],
                    fps_boost=data["fps_boost"],
                )
            elif isinstance(self._worker, ServerWorker):
                stype = "Purpur" if data["server_type"] == "purpur" else "Spigot"
                self._discord.set_server(stype, data["server_version"])
        if hasattr(self, "mods_list"):
            self._refresh_mod_list()
        if not ok:
            QMessageBox.critical(self, "Hiba", message)
        self._thread = None
        self._worker = None

    def closeEvent(self, event) -> None:
        self._discord.disconnect()
        super().closeEvent(event)


def run_app() -> int:
    import os
    import sys

    if sys.platform.startswith("linux") and "QT_QPA_PLATFORMTHEME" not in os.environ:
        os.environ["QT_QPA_PLATFORMTHEME"] = "gtk3"

    app = QApplication(sys.argv)
    app.setApplicationName("Bacon Launcher")
    app.setOrganizationName("BaconLauncher")
    app.setStyle("Fusion")
    app.setStyleSheet(build_stylesheet(app))

    icon = assets_root() / "bacon.png"
    if icon.exists():
        app.setWindowIcon(QIcon(str(icon)))

    window = MainWindow()
    window.show()
    return app.exec()
