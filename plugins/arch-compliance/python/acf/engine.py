"""Shared path/scope helpers for ACF detectors.

Inline exemptions live only in ``acf.enforcement`` (registry-driven).
"""

from __future__ import annotations

import ast
import re
from collections.abc import Iterable
from pathlib import Path

_ABSOLUTE_RE = re.compile(r"^([A-Za-z]:|/|\\\\)")


def posix_path(path: str | Path) -> str:
    if isinstance(path, Path):
        return path.as_posix()
    return path.replace("\\", "/")


def contains_backslash(value: str) -> bool:
    """True if ``value`` carries a platform-native separator.

    The refusing counterpart to ``posix_path``: this detects, that normalizes.
    Persisted paths are refused rather than silently fixed, so a producer
    writing a Windows path learns about it.
    """
    return "\\" in value


def looks_absolute(path: str) -> bool:
    """True for a drive-prefixed (``C:`` or ``C:/``), root-anchored or UNC path."""
    return bool(_ABSOLUTE_RE.match(path))


def validate_posix_rel_path(value: str) -> str:
    """Refuse anything but a normalized, relative POSIX path."""
    if not value or value != value.strip():
        raise ValueError(f"path must be a non-empty relative POSIX path: {value!r}")
    if contains_backslash(value):
        raise ValueError(f"path must be POSIX (no backslashes): {value!r}")
    if looks_absolute(value) or value.endswith("/"):
        raise ValueError(f"path must be relative with no trailing '/': {value!r}")
    if any(part in ("", ".", "..") for part in value.split("/")):
        raise ValueError(f"path must not contain empty, '.' or '..' segments: {value!r}")
    return value


def validate_hit_fields(line: object, message: object) -> tuple[int, str]:
    """Refuse a detector hit's line and message unless exactly an int >= 1 and a non-empty str."""
    if type(line) is not int or line < 1:
        raise ValueError(f"hit line must be an int >= 1: {line!r}")
    if type(message) is not str or not message:
        raise ValueError(f"hit message must be a non-empty str: {message!r}")
    return line, message


def parse_python(text: str) -> ast.Module | None:
    """Parse Python source; None when it does not parse (the scanners' skip convention).

    A leading UTF-8 BOM is ignored: ``ast.parse`` rejects it, which would otherwise
    skip BOM-saved files silently.
    """
    try:
        return ast.parse(text.removeprefix("﻿"))
    except SyntaxError:
        return None


def source_lines(raw: str, *, python: bool) -> list[str]:
    """Split untranslated source text as its scanner numbers lines.

    ``str.splitlines`` also breaks at form feeds and Unicode separators, which number
    no line here. Python ends a line at ``\\r\\n``, ``\\r`` or ``\\n``; the TypeScript
    scanner, like git, at ``\\n`` alone.
    """
    return (universal_newlines(raw) if python else raw).split("\n")


def universal_newlines(raw: str) -> str:
    """``raw`` as a text-mode read returns it: each ``\\r\\n`` and lone ``\\r`` is ``\\n``."""
    return raw.replace("\r\n", "\n").replace("\r", "\n")


def python_added_lines(raw: str, git_lines: Iterable[int]) -> frozenset[int]:
    """Python's line numbers for git's: Python also ends a line at a lone ``\\r``."""
    added = frozenset(git_lines)
    if "\r" not in raw.replace("\r\n", "\n"):
        return added
    mapped: set[int] = set()
    first = 1
    for number, line in enumerate(raw.split("\n"), 1):
        after = first + 1 + line.removesuffix("\r").count("\r")
        if number in added:
            mapped.update(range(first, after))
        first = after
    return frozenset(mapped)


def is_in_scope(line: int, added_lines: frozenset[int] | None) -> bool:
    """Diff-scope: None means whole file; else only listed lines, so empty means none.

    A change that only deletes lines has an empty set: it touched no line still there.
    """
    if added_lines is None:
        return True
    return line in added_lines
