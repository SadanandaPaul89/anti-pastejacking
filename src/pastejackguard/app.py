from __future__ import annotations

from datetime import datetime
from pathlib import Path

from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import QApplication

from .clipboard_monitor import ClipboardMonitor, ClipboardSnapshot
from .detector import PastejackingDetector
from .logging_utils import EventLogger
from .models import DetectionResult, RiskLevel
from .ui.alert_dialog import AlertDialog
from .ui.main_window import MainWindow
from .ui.tray import TrayController


class PastejackGuardApp:
    def __init__(self) -> None:
        self.qt_app = QApplication([])
        self.qt_app.setApplicationName("PastejackGuard")

        self.window = MainWindow()
        self.protection_enabled = True

        self.detector = PastejackingDetector()
        self.logger = EventLogger(Path("persist"))

        self.monitor = ClipboardMonitor(
            clipboard=self.qt_app.clipboard(),
            detector=self.detector,
            on_detection=self._on_detection,
            on_history_update=self.window.update_history,
        )

        self.window.toggle_button.clicked.connect(self._toggle_protection)
        self.window.restore_button.clicked.connect(self._restore_selected)
        self.window.check_button.clicked.connect(self._check_clipboard_now)

        tray_icon = QIcon.fromTheme("security-high")
        if tray_icon.isNull():
            tray_icon = QIcon.fromTheme("shield")
        if tray_icon.isNull():
            tray_icon = QIcon()
        self.tray = TrayController(
            icon=tray_icon,
            on_open=self._show_window,
            on_toggle=self._toggle_protection,
            on_quit=self.qt_app.quit,
        )
        self.tray.show()

    def _show_window(self) -> None:
        self.window.show()
        self.window.raise_()
        self.window.activateWindow()

    def _toggle_protection(self) -> None:
        self.protection_enabled = not self.protection_enabled
        self.window.set_protection_enabled(self.protection_enabled)

    def _restore_selected(self) -> None:
        snapshot = self.window.selected_snapshot()
        if snapshot:
            self.monitor.restore(snapshot)
            self.window.update_last_event("Restored clipboard content")

    def _check_clipboard_now(self) -> None:
        # Read current clipboard content directly using Windows API
        current_content = self.monitor.get_current_content()
        
        if not current_content:
            self.window.update_last_event("Clipboard is empty")
            return
        
        # Create a snapshot for the current content
        now = datetime.utcnow()
        current_snapshot = ClipboardSnapshot(timestamp=now, content=current_content)
        
        # Analyze current clipboard content absolutely (not relative to history)
        # This checks for threats in the current content itself
        result = self.detector.analyze_absolute(current_content)
        
        # For absolute analysis, pass the same snapshot twice (no comparison)
        original_snapshot = ClipboardSnapshot(timestamp=now, content=current_content)
        
        if result.risk_level != RiskLevel.SAFE:
            # Show alert for any detected threats
            self._handle_detection_result(result, original_snapshot, current_snapshot, allow_restore=False)
        else:
            self.window.update_last_event("Clipboard content is safe")

    def _on_detection(self, result, original_snapshot, current_snapshot) -> None:
        if not self.protection_enabled:
            return
        self._handle_detection_result(
            result,
            original_snapshot,
            current_snapshot,
            allow_restore=True,
        )

    def _handle_detection_result(
        self,
        result: DetectionResult,
        original_snapshot,
        current_snapshot,
        allow_restore: bool,
    ) -> None:
        dialog = AlertDialog(
            result,
            original_snapshot.content,
            current_snapshot.content,
            parent=self.window,
        )
        dialog.exec()

        action = dialog.action
        if action == "block" and allow_restore:
            self.monitor.restore(original_snapshot)
            self.window.update_last_event("Blocked and restored clipboard content")
        elif action == "allow":
            self.window.update_last_event("Allowed clipboard content")
        else:
            self.window.update_last_event("Dismissed alert")

        event = self.monitor.to_event(
            original_snapshot,
            current_snapshot,
            result,
            action=action,
        )
        self.logger.log_event(event)

        self.window.update_details(
            self.window.format_event_details(
                result.risk_level.value,
                result.risk_score,
                result.reasons,
                original_snapshot.content,
                current_snapshot.content,
            )
        )

    def run(self) -> int:
        self.window.show()
        return self.qt_app.exec()
