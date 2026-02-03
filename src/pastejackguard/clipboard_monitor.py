from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Callable, Deque, Optional

from PyQt6.QtGui import QClipboard

from .detector import PastejackingDetector, sha256_text
from .models import ClipboardEvent, DetectionResult, RiskLevel


@dataclass
class ClipboardSnapshot:
    timestamp: datetime
    content: str


class ClipboardMonitor:
    def __init__(
        self,
        clipboard: QClipboard,
        detector: PastejackingDetector,
        on_detection: Callable[[DetectionResult, ClipboardSnapshot, ClipboardSnapshot], None],
        on_history_update: Optional[Callable[[Deque[ClipboardSnapshot]], None]] = None,
    ) -> None:
        self.clipboard = clipboard
        self.detector = detector
        self.on_detection = on_detection
        self.on_history_update = on_history_update
        self.history: Deque[ClipboardSnapshot] = deque(maxlen=10)
        self.last_snapshot: Optional[ClipboardSnapshot] = None
        self.mutation_window = timedelta(seconds=1)

        self.clipboard.dataChanged.connect(self._on_clipboard_changed)

    def _on_clipboard_changed(self) -> None:
        content = self.clipboard.text()
        if not content:
            return

        now = datetime.utcnow()
        snapshot = ClipboardSnapshot(timestamp=now, content=content)
        self.history.appendleft(snapshot)
        if self.on_history_update:
            self.on_history_update(self.history)

        if self.last_snapshot:
            delta = now - self.last_snapshot.timestamp
            if delta <= self.mutation_window:
                result = self.detector.analyze(self.last_snapshot.content, content)
                if result.risk_level != RiskLevel.SAFE:
                    self.on_detection(result, self.last_snapshot, snapshot)

        self.last_snapshot = snapshot

    def restore(self, snapshot: ClipboardSnapshot) -> None:
        self.clipboard.setText(snapshot.content)

    def to_event(
        self,
        original: ClipboardSnapshot,
        current: ClipboardSnapshot,
        result: DetectionResult,
        action: str,
    ) -> ClipboardEvent:
        return ClipboardEvent(
            timestamp=datetime.utcnow(),
            original=original.content,
            current=current.content,
            original_hash=sha256_text(original.content),
            current_hash=sha256_text(current.content),
            risk_score=result.risk_score,
            risk_level=result.risk_level.value,
            reasons=result.reasons,
            action=action,
        )
