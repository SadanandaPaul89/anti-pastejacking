from __future__ import annotations

from collections import deque
from datetime import datetime

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from ..clipboard_monitor import ClipboardSnapshot


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("PastejackGuard")
        self.setMinimumSize(900, 600)

        self.status_label = QLabel("Protection: ON")
        self.status_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #2e7d32;")

        self.last_event = QLabel("Last event: None")

        self.toggle_button = QPushButton("Disable Protection")
        self.toggle_button.setCheckable(True)

        self.history_list = QListWidget()
        self.history_list.setMinimumHeight(180)

        self.details_box = QTextEdit()
        self.details_box.setReadOnly(True)

        self.restore_button = QPushButton("Restore Selected")
        self.check_button = QPushButton("Check Clipboard Now")

        layout = QVBoxLayout()
        layout.addWidget(self.status_label)
        layout.addWidget(self.last_event)
        layout.addWidget(self.toggle_button)
        layout.addWidget(QLabel("Clipboard History"))
        layout.addWidget(self.history_list)
        layout.addWidget(QLabel("Event Details"))
        layout.addWidget(self.details_box)
        layout.addWidget(self.restore_button)
        layout.addWidget(self.check_button)

        root = QWidget()
        root.setLayout(layout)
        self.setCentralWidget(root)

    def set_protection_enabled(self, enabled: bool) -> None:
        if enabled:
            self.status_label.setText("Protection: ON")
            self.status_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #2e7d32;")
            self.toggle_button.setText("Disable Protection")
            self.toggle_button.setChecked(False)
        else:
            self.status_label.setText("Protection: OFF")
            self.status_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #c62828;")
            self.toggle_button.setText("Enable Protection")
            self.toggle_button.setChecked(True)

    def update_last_event(self, message: str) -> None:
        self.last_event.setText(f"Last event: {message}")

    def update_details(self, details: str) -> None:
        self.details_box.setPlainText(details)

    def update_history(self, history: deque[ClipboardSnapshot]) -> None:
        self.history_list.clear()
        for item in history:
            ts = item.timestamp.strftime("%H:%M:%S")
            preview = item.content.replace("\n", " ")
            if len(preview) > 80:
                preview = preview[:77] + "..."
            list_item = QListWidgetItem(f"{ts}  {preview}")
            list_item.setData(Qt.ItemDataRole.UserRole, item)
            self.history_list.addItem(list_item)

    def selected_snapshot(self) -> ClipboardSnapshot | None:
        item = self.history_list.currentItem()
        if not item:
            return None
        return item.data(Qt.ItemDataRole.UserRole)

    def format_event_details(
        self,
        risk_level: str,
        risk_score: int,
        reasons: list[str],
        original: str,
        current: str,
    ) -> str:
        timestamp = datetime.utcnow().isoformat()
        return (
            f"Timestamp: {timestamp}\n"
            f"Risk Level: {risk_level}\n"
            f"Risk Score: {risk_score}\n"
            f"Reasons: {', '.join(reasons)}\n\n"
            f"Original:\n{original}\n\n"
            f"Current:\n{current}\n"
        )
