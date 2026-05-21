"""Theme: respects system dark/light when possible, bacon accent colors."""

from __future__ import annotations

from PyQt6.QtGui import QPalette
from PyQt6.QtWidgets import QApplication


def is_dark_mode(app: QApplication) -> bool:
    window = app.palette().color(QPalette.ColorRole.Window)
    return window.lightness() < 128


def build_stylesheet(app: QApplication) -> str:
    dark = is_dark_mode(app)
    if dark:
        bg = "#1a1a1e"
        surface = "#25252b"
        surface2 = "#2f2f38"
        text = "#f0f0f2"
        muted = "#9a9aa8"
        border = "#3d3d48"
    else:
        bg = "#f4f2ef"
        surface = "#ffffff"
        surface2 = "#ebe8e4"
        text = "#1c1c22"
        muted = "#5c5c6a"
        border = "#d4d0ca"

    accent = "#e85d04"
    accent_hover = "#f48c06"
    accent_soft = "rgba(232, 93, 4, 0.18)"

    return f"""
    QWidget {{
        font-family: system-ui, "Segoe UI", "Ubuntu", "Cantarell", sans-serif;
        font-size: 13px;
        color: {text};
    }}
    QMainWindow, #centralRoot {{
        background-color: {bg};
    }}
    #sidebar {{
        background-color: {surface};
        border-right: 1px solid {border};
    }}
    #card {{
        background-color: {surface};
        border: 1px solid {border};
        border-radius: 12px;
    }}
    #cardInner {{
        background-color: {surface2};
        border-radius: 10px;
    }}
    QLabel#title {{
        font-size: 22px;
        font-weight: 700;
        color: {text};
    }}
    QLabel#subtitle {{
        font-size: 12px;
        color: {muted};
    }}
    QLabel#badge {{
        background-color: {accent_soft};
        color: {accent};
        padding: 4px 10px;
        border-radius: 6px;
        font-weight: 600;
        font-size: 11px;
    }}
    QLabel#profileName {{
        font-size: 15px;
        font-weight: 600;
    }}
    QLineEdit, QComboBox, QSpinBox {{
        background-color: {surface2};
        border: 1px solid {border};
        border-radius: 8px;
        padding: 8px 12px;
        color: {text};
        min-height: 20px;
    }}
    QLineEdit:focus, QComboBox:focus, QSpinBox:focus {{
        border-color: {accent};
    }}
    QComboBox::drop-down {{
        border: none;
        width: 24px;
    }}
    QComboBox QAbstractItemView {{
        background-color: {surface};
        border: 1px solid {border};
        selection-background-color: {accent};
    }}
    QPushButton#primary {{
        background-color: {accent};
        color: white;
        border: none;
        border-radius: 10px;
        padding: 14px 28px;
        font-size: 15px;
        font-weight: 700;
    }}
    QPushButton#primary:hover {{
        background-color: {accent_hover};
    }}
    QPushButton#primary:disabled {{
        background-color: {border};
        color: {muted};
    }}
    QPushButton#ghost {{
        background-color: transparent;
        color: {muted};
        border: 1px solid {border};
        border-radius: 8px;
        padding: 8px 14px;
    }}
    QPushButton#ghost:hover {{
        border-color: {accent};
        color: {accent};
    }}
    QSlider::groove:horizontal {{
        height: 6px;
        background: {surface2};
        border-radius: 3px;
    }}
    QSlider::handle:horizontal {{
        width: 18px;
        margin: -6px 0;
        background: {accent};
        border-radius: 9px;
    }}
    QSlider::sub-page:horizontal {{
        background: {accent};
        border-radius: 3px;
    }}
    QProgressBar {{
        background-color: {surface2};
        border: none;
        border-radius: 4px;
        height: 8px;
        text-align: center;
        color: {muted};
        font-size: 10px;
    }}
    QProgressBar::chunk {{
        background-color: {accent};
        border-radius: 4px;
    }}
    QTextEdit#log {{
        background-color: {surface2};
        border: 1px solid {border};
        border-radius: 8px;
        color: {muted};
        font-family: "JetBrains Mono", "Fira Code", monospace;
        font-size: 11px;
    }}
    QCheckBox {{
        spacing: 8px;
    }}
    QCheckBox::indicator {{
        width: 18px;
        height: 18px;
        border-radius: 4px;
        border: 1px solid {border};
        background: {surface2};
    }}
    QCheckBox::indicator:checked {{
        background: {accent};
        border-color: {accent};
    }}
    QTabWidget::pane {{
        border: 1px solid {border};
        border-radius: 8px;
        background: {surface};
    }}
    QTabBar::tab {{
        background: {surface2};
        color: {muted};
        padding: 8px 16px;
        margin-right: 2px;
        border-top-left-radius: 6px;
        border-top-right-radius: 6px;
    }}
    QTabBar::tab:selected {{
        background: {surface};
        color: {accent};
        font-weight: 600;
    }}
    QScrollBar:vertical {{
        width: 8px;
        background: transparent;
    }}
    QScrollBar::handle:vertical {{
        background: {border};
        border-radius: 4px;
        min-height: 24px;
    }}
    QListWidget {{
        background-color: {surface2};
        border: 1px solid {border};
        border-radius: 8px;
        padding: 6px;
        color: {text};
    }}
    QListWidget::item {{
        padding: 6px 8px;
        border-radius: 4px;
    }}
    QListWidget::item:selected {{
        background-color: {accent_soft};
        color: {accent};
    }}
    """
