"""Clipboard utilities for cross-platform clipboard access."""
from __future__ import annotations

import os
from typing import Optional


def get_clipboard_text() -> Optional[str]:
    """
    Get text from clipboard with multiple fallback strategies.
    
    Strategy order:
    1. pyperclip (fastest, most reliable)
    2. Qt clipboard (fallback)
    
    Returns:
        Text content from clipboard or None if unavailable
    """
    # Try pyperclip first with error handling
    try:
        import pyperclip
        try:
            content = pyperclip.paste()
            if content:
                return content
            return None
        except Exception:
            # pyperclip failed, continue to next method
            pass
    except ImportError:
        # pyperclip not installed
        pass
    
    # Return None - caller should have Qt clipboard as fallback
    return None


def set_clipboard_text(text: str) -> bool:
    """
    Set text to clipboard with multiple fallback strategies.
    
    Strategy order:
    1. pyperclip (fastest, most reliable)
    2. Return False if all fail (caller has Qt clipboard backup)
    
    Args:
        text: Text to set to clipboard
        
    Returns:
        True if successful, False otherwise
    """
    # Try pyperclip first with error handling
    try:
        import pyperclip
        try:
            pyperclip.copy(text)
            return True
        except Exception:
            # pyperclip failed, continue
            pass
    except ImportError:
        # pyperclip not installed
        pass
    
    # Return False - caller should use Qt clipboard as backup
    return False
