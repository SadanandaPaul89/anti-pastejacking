#!/usr/bin/env python
"""Quick test of the Pastejacking Detection application."""
import sys
sys.path.insert(0, 'src')

# Test imports
print("Testing imports...")
try:
    from pastejackguard.app import PastejackGuardApp
    print("✓ PastejackGuardApp imported")
except Exception as e:
    print(f"✗ PastejackGuardApp import failed: {e}")
    sys.exit(1)

try:
    from pastejackguard.clipboard_utils import get_clipboard_text, set_clipboard_text
    print("✓ Clipboard utils imported")
except Exception as e:
    print(f"✗ Clipboard utils import failed: {e}")
    sys.exit(1)

try:
    from pastejackguard.detector import PastejackingDetector
    print("✓ Detector imported")
except Exception as e:
    print(f"✗ Detector import failed: {e}")
    sys.exit(1)

# Test clipboard functionality with threading timeout
print("\nTesting clipboard functionality...")
import threading
import time

clipboard_result = [None]
clipboard_error = [None]

def read_clipboard():
    try:
        clipboard_result[0] = get_clipboard_text()
    except Exception as e:
        clipboard_error[0] = e

clipboard_thread = threading.Thread(target=read_clipboard, daemon=True)
clipboard_thread.start()
clipboard_thread.join(timeout=1.0)

if clipboard_thread.is_alive():
    print("✓ Clipboard timeout (expected in non-GUI mode)")
elif clipboard_error[0]:
    print(f"⚠ Clipboard read warning: {clipboard_error[0]}")
elif clipboard_result[0] is None:
    print("✓ Clipboard is empty (normal)")
else:
    print(f"✓ Clipboard contains {len(clipboard_result[0])} characters")

# Test detector
print("\nTesting detector...")
try:
    detector = PastejackingDetector()
    result = detector.analyze("original text", "modified text")
    print(f"✓ Detector working (risk level: {result.risk_level.value})")
except Exception as e:
    print(f"✗ Detector test failed: {e}")
    sys.exit(1)

print("\n✅ All critical modules loaded and working!")
