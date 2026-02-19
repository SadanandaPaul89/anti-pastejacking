from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from ..models import DetectionResult, RiskLevel


class AlertDialog(QDialog):
    def __init__(self, result: DetectionResult, original: str, current: str, parent=None) -> None:
        super().__init__(parent)
        self.result = result
        self.original = original
        self.current = current
        self.action = "allow"

        self.setWindowTitle("Pastejacking Alert")
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, True)
        self.setMinimumSize(700, 400)

        layout = QVBoxLayout()

        title = QLabel(self._title_for(result.risk_level))
        title.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(title)

        subtitle = QLabel(f"Reasons: {', '.join(result.reasons) if result.reasons else 'Unknown'}")
        layout.addWidget(subtitle)

        body = QHBoxLayout()

        # Use explicit flag from result to determine display mode
        is_absolute_analysis = result.is_absolute_analysis
        
        if is_absolute_analysis:
            # Show single box for absolute analysis
            content_box = QTextEdit()
            content_box.setReadOnly(True)
            content_box.setPlainText(current)
            content_box.setPlaceholderText("Clipboard content")
            body.addWidget(self._wrap_box("Clipboard Content", content_box))
        else:
            # Show comparison for relative analysis
            original_box = QTextEdit()
            original_box.setReadOnly(True)
            original_box.setPlainText(original)
            original_box.setPlaceholderText("Original clipboard content")

            current_box = QTextEdit()
            current_box.setReadOnly(True)
            current_box.setPlainText(current)
            current_box.setPlaceholderText("Current clipboard content")

            body.addWidget(self._wrap_box("What You Copied", original_box))
            body.addWidget(self._wrap_box("What Would Be Pasted", current_box))
        
        layout.addLayout(body)

        buttons = QHBoxLayout()
        block = QPushButton("Block & Restore")
        allow_once = QPushButton("Allow Once")
        ignore = QPushButton("Dismiss")

        block.clicked.connect(self._on_block)
        allow_once.clicked.connect(self._on_allow_once)
        ignore.clicked.connect(self._on_dismiss)

        if result.risk_level == RiskLevel.CRITICAL:
            block.setStyleSheet("background-color: #c62828; color: white; font-weight: bold;")
        else:
            block.setStyleSheet("background-color: #f9a825; color: black; font-weight: bold;")

        buttons.addWidget(block)
        buttons.addWidget(allow_once)
        buttons.addWidget(ignore)
        layout.addLayout(buttons)

        self.setLayout(layout)

    def _title_for(self, level: RiskLevel) -> str:
        if level == RiskLevel.CRITICAL:
            return "Dangerous Clipboard Modification Detected"
        if level == RiskLevel.HIGH:
            return "High-Risk Clipboard Change Detected"
        if level == RiskLevel.MEDIUM:
            return "Suspicious Clipboard Change Detected"
        return "Clipboard Change Detected"

    def _wrap_box(self, label_text: str, widget: QTextEdit) -> QWidget:
        container = QVBoxLayout()
        label = QLabel(label_text)
        label.setStyleSheet("font-weight: bold;")
        container.addWidget(label)
        container.addWidget(widget)
        wrapper = QWidget(self)
        wrapper.setLayout(container)
        return wrapper

    def _on_block(self) -> None:
        self.action = "block"
        self.accept()

    def _on_allow_once(self) -> None:
        self.action = "allow"
        self.accept()

    def _on_dismiss(self) -> None:
        self.action = "dismiss"
        self.reject()
