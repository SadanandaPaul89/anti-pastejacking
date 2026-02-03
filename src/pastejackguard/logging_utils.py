from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from .models import ClipboardEvent


class EventLogger:
    def __init__(self, log_dir: Path) -> None:
        self.log_dir = log_dir
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.log_path = self.log_dir / "events.jsonl"

    def log_event(self, event: ClipboardEvent) -> None:
        payload = {
            "timestamp": event.timestamp.isoformat(),
            "original_hash": event.original_hash,
            "current_hash": event.current_hash,
            "risk_score": event.risk_score,
            "risk_level": event.risk_level,
            "reasons": event.reasons,
            "action": event.action,
        }
        with self.log_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(payload) + "\n")
