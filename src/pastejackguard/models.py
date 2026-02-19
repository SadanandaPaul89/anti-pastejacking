from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class RiskLevel(str, Enum):
    SAFE = "safe"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class DetectionResult:
    risk_score: int
    risk_level: RiskLevel
    reasons: list[str] = field(default_factory=list)
    action: str = "allow"
    is_absolute_analysis: bool = False  # True if analyzed independently, False if comparison


@dataclass
class ClipboardEvent:
    timestamp: datetime
    original: str
    current: str
    original_hash: str
    current_hash: str
    risk_score: int
    risk_level: str
    reasons: list[str]
    action: str
