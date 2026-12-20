"""UTF-8 standard streams for the hooks. Standard library only: the hooks import it
before they know whether ACF is enabled, so it must not pull in a third-party package.

A harness writes its hook payload to stdin as UTF-8 and reads the hook's stdout and
stderr as UTF-8. On Windows a pipe otherwise takes the console code page (cp1252), so a
hook's em dash reaches the harness as byte 0x97, which is not UTF-8.
"""
from __future__ import annotations

import io
import sys


def use_utf8_streams() -> None:
    """Reconfigure stdin, stdout and stderr to UTF-8 where they are text wrappers."""
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper):
            stream.reconfigure(encoding="utf-8")
