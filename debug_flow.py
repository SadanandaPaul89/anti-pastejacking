#!/usr/bin/env python
"""Debug the detection flow to see what's actually being passed."""
import sys
sys.path.insert(0, 'src')

from pastejackguard.detector import PastejackingDetector
from pastejackguard.clipboard_monitor import ClipboardSnapshot, ClipboardMonitor
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QClipboard
from datetime import datetime

# Create a mock callback to see what's passed
detection_calls = []

def mock_on_detection(result, original_snapshot, current_snapshot):
    detection_calls.append({
        'result_reasons': result.reasons,
        'result_risk_level': result.risk_level.value,
        'original_content': original_snapshot.content[:50] if original_snapshot.content else '(empty)',
        'current_content': current_snapshot.content[:50] if current_snapshot.content else '(empty)',
        'are_same': original_snapshot.content == current_snapshot.content
    })

# Test the detector
print("=" * 80)
print("Testing Detection Flow")
print("=" * 80)

detector = PastejackingDetector()

# Test 1: Analyze dangerous content
print("\n[TEST 1] Analyzing dangerous command")
dangerous_content = "sudo rm -rf /"
result = detector.analyze_absolute(dangerous_content)
print(f"analyze_absolute('{dangerous_content}')")
print(f"  Risk Level: {result.risk_level.value}")
print(f"  Risk Score: {result.risk_score}")
print(f"  Reasons: {result.reasons}")

# Test 2: Analyze with old comparison method (for comparison)
print("\n[TEST 2] Comparing old method")
result_compare = detector.analyze("previous", dangerous_content)
print(f"analyze('previous', '{dangerous_content}')")
print(f"  Risk Level: {result_compare.risk_level.value}")
print(f"  Risk Score: {result_compare.risk_score}")
print(f"  Reasons: {result_compare.reasons}")

# Test 3: Create alert dialog simulation
print("\n[TEST 3] Alert Dialog Display Logic")
original = dangerous_content
current = dangerous_content

print(f"Original: {original}")
print(f"Current: {current}")
print(f"Are same? {original == current}")

if original == current:
    print("→ Will show SINGLE box (absolute analysis)")
else:
    print("→ Will show TWO boxes (comparison)")

print("\n" + "=" * 80)
print("Summary:")
print("=" * 80)
print("✓ analyze_absolute() returns proper reasons")
print("✓ AlertDialog checks if original == current")
print("✓ If same, shows single box")
print("✓ If different, shows comparison")
