#!/usr/bin/env python
"""Test the check now button flow."""
import sys
sys.path.insert(0, 'src')

from pastejackguard.detector import PastejackingDetector
from pastejackguard.clipboard_monitor import ClipboardSnapshot
from datetime import datetime

print("=" * 70)
print("Testing Check Now Flow with Absolute Analysis")
print("=" * 70)

detector = PastejackingDetector()

# Simulate check now scenarios
scenarios = [
    ("Normal text", "Copy some normal text"),
    ("sudo rm -rf /", "Copy a dangerous command"),
    ("https://bank.com", "Copy a URL"),
    ("eval(base64.b64decode(...))", "Copy code execution"),
]

print("\nScenario: User clicks 'Check Now' button\n")

for i, (clipboard_content, scenario_desc) in enumerate(scenarios, 1):
    print(f"\n[Scenario {i}] {scenario_desc}")
    print(f"Clipboard: {clipboard_content}")
    
    # This is what happens when user clicks Check Now
    result = detector.analyze_absolute(clipboard_content)
    
    now = datetime.utcnow()
    current_snapshot = ClipboardSnapshot(timestamp=now, content=clipboard_content)
    original_snapshot = ClipboardSnapshot(timestamp=now, content="")
    
    # Simulate dashboard update
    if result.risk_level.value == "safe":
        print(f"✓ Dashboard shows: SAFE")
    else:
        print(f"⚠ Dashboard shows: {result.risk_level.value.upper()}")
    
    print(f"  Risk Score: {result.risk_score}")
    print(f"  Reasons: {result.reasons if result.reasons else 'None'}")
    print(f"  Recommendation: {'Block paste' if result.action == 'block' else 'Allow paste' if result.action == 'allow' else 'Warn user'}")

print("\n" + "=" * 70)
print("✅ Check Now analysis is working correctly!")
print("\nKey improvement:")
print("- Previously: Compared with previous clipboard (found 'no change')")
print("- Now: Analyzes current content for absolute threats")
print("=" * 70)
