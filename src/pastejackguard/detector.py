from __future__ import annotations

import base64
import hashlib
import re
import math
from typing import Iterable

from .models import DetectionResult, RiskLevel


CRYPTO_PATTERNS = {
    "btc": re.compile(r"^(bc1|[13])[a-zA-HJ-NP-Z0-9]{25,62}$"),
    "eth": re.compile(r"^0x[a-fA-F0-9]{40}$"),
    "ltc": re.compile(r"^[LM3][a-km-zA-HJ-NP-Z1-9]{26,33}$"),
    "xrp": re.compile(r"^r[0-9a-zA-Z]{24,34}$"),
    "sol": re.compile(r"^[1-9A-HJ-NP-Za-km-z]{32,44}$"),
}

URL_PATTERN = re.compile(r"^https?://[^\s/$.?#].[^\s]*$", re.IGNORECASE)

DANGEROUS_COMMAND_PATTERNS = [
    re.compile(r"\brm\s+(-[rRf]+|--recursive|--force)\b"),
    re.compile(r"\bdel\s+/[fsq]+\b", re.IGNORECASE),
    re.compile(r"\bcurl\b.+\|\s*(sh|bash)\b"),
    re.compile(r"\bwget\b.+\|\s*(sh|bash)\b"),
    re.compile(r":\(\)\s*\{\s*:\|\:&\s*\};:"),
    re.compile(r"\bdd\s+if=/dev/zero\s+of=/dev/sd[a-z]\b"),
    re.compile(r"\bmkfs\.(ext[234]|xfs)\s+/dev/sd[a-z]\b"),
    re.compile(r"\bchmod\s+-R\s+777\b"),
    re.compile(r"\bnc\b.+-e\s+.*\b"),
    re.compile(r"\bbash\s+-i\b"),
]


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8", errors="ignore")).hexdigest()


def _looks_like_base64(value: str) -> bool:
    if len(value) < 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9+/=\s]+", value):
        return False
    try:
        base64.b64decode(value, validate=True)
        return True
    except Exception:
        return False


def _looks_like_hex(value: str) -> bool:
    if len(value) < 40:
        return False
    return re.fullmatch(r"[0-9a-fA-F\s]+", value) is not None


def _entropy_score(value: str) -> float:
    if not value:
        return 0.0
    freq = {}
    for ch in value:
        freq[ch] = freq.get(ch, 0) + 1
    entropy = 0.0
    length = len(value)
    for count in freq.values():
        p = count / length
        if p > 0:
            entropy -= p * math.log2(p)
    return entropy


def is_crypto_address(value: str) -> bool:
    return any(pattern.match(value.strip()) for pattern in CRYPTO_PATTERNS.values())


def is_url(value: str) -> bool:
    return URL_PATTERN.match(value.strip()) is not None


def get_domain(url: str) -> str:
    try:
        return re.sub(r"^https?://", "", url.strip(), flags=re.IGNORECASE).split("/")[0].lower()
    except Exception:
        return ""


def contains_dangerous_command(value: str) -> Iterable[str]:
    matches = []
    for pattern in DANGEROUS_COMMAND_PATTERNS:
        if pattern.search(value):
            matches.append(pattern.pattern)
    return matches


class PastejackingDetector:
    def analyze_absolute(self, content: str) -> DetectionResult:
        """
        Analyze clipboard content for absolute threats (not relative to history).
        
        This checks the current clipboard content against safety rules:
        - Dangerous commands
        - Cryptocurrency addresses
        - Encoded payloads
        - Suspicious patterns
        
        Args:
            content: Clipboard content to analyze
            
        Returns:
            DetectionResult with risk assessment
        """
        if not content or not content.strip():
            return DetectionResult(0, RiskLevel.SAFE, [], "allow", is_absolute_analysis=True)
        
        risk_score = 0
        reasons: list[str] = []
        
        # Check for dangerous commands
        command_matches = list(contains_dangerous_command(content))
        if command_matches:
            risk_score = max(risk_score, 95)
            reasons.append("DANGEROUS_COMMAND")
        
        # Check for cryptocurrency addresses (standalone)
        if is_crypto_address(content):
            risk_score = max(risk_score, 50)  # Lower risk for just having an address
            reasons.append("CRYPTO_ADDRESS_DETECTED")
        
        # Check for URLs with suspicious patterns
        if is_url(content):
            # URLs themselves are not threats, but we'll note them
            pass
        
        # Check for encoded payloads
        if _looks_like_base64(content) or _looks_like_hex(content):
            entropy = _entropy_score(content)
            if entropy > 2.5:
                risk_score = max(risk_score, 60)
                reasons.append("ENCODED_PAYLOAD")
        
        # Check for suspicious patterns (multiple spaces, control chars, etc.)
        if len(content) > 500 and content.count('\x00') > 0:
            risk_score = max(risk_score, 70)
            reasons.append("SUSPICIOUS_BINARY_CONTENT")
        
        # Determine risk level
        risk_level = RiskLevel.SAFE
        action = "allow"
        if risk_score >= 95:
            risk_level = RiskLevel.CRITICAL
            action = "block"
        elif risk_score >= 85:
            risk_level = RiskLevel.HIGH
            action = "warn"
        elif risk_score >= 70:
            risk_level = RiskLevel.MEDIUM
            action = "warn"
        elif risk_score >= 50:
            risk_level = RiskLevel.MEDIUM
            action = "allow"
        
        return DetectionResult(risk_score, risk_level, reasons, action, is_absolute_analysis=True)

    def analyze(self, original: str, current: str) -> DetectionResult:
        if not original or not current:
            return DetectionResult(0, RiskLevel.SAFE, [], "allow", is_absolute_analysis=False)

        if sha256_text(original) == sha256_text(current):
            return DetectionResult(0, RiskLevel.SAFE, [], "allow", is_absolute_analysis=False)

        risk_score = 0
        reasons: list[str] = []

        if is_crypto_address(original) and is_crypto_address(current) and original != current:
            risk_score = max(risk_score, 100)
            reasons.append("CRYPTO_ADDRESS_SWAP")

        command_matches = list(contains_dangerous_command(current))
        if command_matches:
            risk_score = max(risk_score, 95)
            reasons.append("DANGEROUS_COMMAND")

        if is_url(original) and is_url(current):
            if get_domain(original) != get_domain(current):
                risk_score = max(risk_score, 85)
                reasons.append("URL_DOMAIN_MISMATCH")

        if _looks_like_base64(current) or _looks_like_hex(current):
            entropy = _entropy_score(current)
            if entropy > 2.5:
                risk_score = max(risk_score, 75)
                reasons.append("ENCODED_PAYLOAD")

        risk_level = RiskLevel.SAFE
        action = "allow"
        if risk_score >= 95:
            risk_level = RiskLevel.CRITICAL
            action = "block"
        elif risk_score >= 85:
            risk_level = RiskLevel.HIGH
            action = "warn"
        elif risk_score >= 70:
            risk_level = RiskLevel.MEDIUM
            action = "warn"

        return DetectionResult(risk_score, risk_level, reasons, action, is_absolute_analysis=False)
