"""Windows clipboard access module using native Windows API."""
from __future__ import annotations

import ctypes
import os
from typing import Optional


class WindowsClipboard:
    """Direct Windows clipboard access using Windows API."""

    # Windows API constants
    CF_TEXT = 1
    CF_UNICODETEXT = 13
    GMEM_MOVEABLE = 0x0002

    _user32 = None
    _kernel32 = None
    _initialized = False

    @classmethod
    def _init_api(cls) -> bool:
        """Initialize Windows API functions safely."""
        if cls._initialized:
            return cls._user32 is not None
        
        cls._initialized = True
        try:
            cls._user32 = ctypes.windll.user32
            cls._kernel32 = ctypes.windll.kernel32
            return True
        except Exception:
            cls._user32 = None
            cls._kernel32 = None
            return False

    @staticmethod
    def _get_windows_text() -> Optional[str]:
        """Get text from Windows clipboard using native API."""
        if not WindowsClipboard._init_api():
            return None
        
        try:
            # Open clipboard
            if not WindowsClipboard._user32.OpenClipboard(None):
                return None

            try:
                # Try Unicode first (CF_UNICODETEXT = 13)
                handle = WindowsClipboard._user32.GetClipboardData(
                    WindowsClipboard.CF_UNICODETEXT
                )
                if handle:
                    text = ctypes.c_wchar_p(handle).value
                    if text:
                        return text

                # Fallback to ANSI text (CF_TEXT = 1)
                handle = WindowsClipboard._user32.GetClipboardData(
                    WindowsClipboard.CF_TEXT
                )
                if handle:
                    text = ctypes.c_char_p(handle).value
                    if text:
                        return text.decode("utf-8", errors="replace")

                return None
            finally:
                # Close clipboard
                WindowsClipboard._user32.CloseClipboard()

        except Exception:
            return None

    @staticmethod
    def _set_windows_text(text: str) -> bool:
        """Set text to Windows clipboard using native API."""
        if not WindowsClipboard._init_api():
            return False
            
        try:
            # Open clipboard
            if not WindowsClipboard._user32.OpenClipboard(None):
                return False

            try:
                # Empty clipboard
                WindowsClipboard._user32.EmptyClipboard()

                # Convert text to Unicode
                text_bytes = text.encode("utf-16-le") + b"\x00\x00"
                size = len(text_bytes)

                # Allocate global memory
                handle = WindowsClipboard._kernel32.GlobalAlloc(
                    WindowsClipboard.GMEM_MOVEABLE, size
                )
                if not handle:
                    return False

                # Lock memory and get pointer
                ptr = WindowsClipboard._kernel32.GlobalLock(handle)
                if not ptr:
                    WindowsClipboard._kernel32.GlobalFree(handle)
                    return False

                # Copy data
                ctypes.memmove(ptr, text_bytes, size)

                # Unlock memory
                WindowsClipboard._kernel32.GlobalUnlock(handle)

                # Set clipboard data
                if not WindowsClipboard._user32.SetClipboardData(
                    WindowsClipboard.CF_UNICODETEXT, handle
                ):
                    WindowsClipboard._kernel32.GlobalFree(handle)
                    return False

                return True

            finally:
                # Close clipboard
                WindowsClipboard._user32.CloseClipboard()

        except Exception:
            return False

    @staticmethod
    def get_text() -> Optional[str]:
        """Get text from clipboard."""
        return WindowsClipboard._get_windows_text()

    @staticmethod
    def set_text(text: str) -> bool:
        """Set text to clipboard."""
        return WindowsClipboard._set_windows_text(text)

    @staticmethod
    def is_available() -> bool:
        """Check if Windows clipboard is available."""
        return os.name == "nt"  # Only on Windows
