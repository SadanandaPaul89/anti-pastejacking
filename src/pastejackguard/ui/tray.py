from __future__ import annotations

from PyQt6.QtGui import QAction, QIcon
from PyQt6.QtWidgets import QMenu, QSystemTrayIcon


class TrayController:
    def __init__(self, icon: QIcon, on_open, on_toggle, on_quit) -> None:
        self.tray = QSystemTrayIcon(icon)
        menu = QMenu()

        open_action = QAction("Open Dashboard")
        toggle_action = QAction("Enable/Disable Protection")
        quit_action = QAction("Quit")

        open_action.triggered.connect(on_open)
        toggle_action.triggered.connect(on_toggle)
        quit_action.triggered.connect(on_quit)

        menu.addAction(open_action)
        menu.addAction(toggle_action)
        menu.addSeparator()
        menu.addAction(quit_action)

        self.tray.setContextMenu(menu)

    def show(self) -> None:
        self.tray.show()
