"""`## Declared text decoding`: a runtime subprocess call that reads text names its encoding.

The scope is the doctrine's: the package and the hooks, not the tests.
"""
from __future__ import annotations

import ast
from pathlib import Path

_PLUGIN = Path(__file__).resolve().parents[1]
_RUNTIME = (_PLUGIN / "python", _PLUGIN / "hooks")
_TEXT_FLAGS = {"text", "universal_newlines"}


def undeclared_text_calls(source: str) -> list[int]:
    """Lines of calls that ask for text (``text=`` / ``universal_newlines=``) without ``encoding=``."""
    lines: list[int] = []
    for node in ast.walk(ast.parse(source)):
        if not isinstance(node, ast.Call):
            continue
        names = {kw.arg for kw in node.keywords}
        if names & _TEXT_FLAGS and "encoding" not in names:
            lines.append(node.lineno)
    return lines


def test_predicate_flags_text_without_encoding() -> None:
    assert undeclared_text_calls("subprocess.run(cmd, capture_output=True, text=True)\n") == [1]
    assert undeclared_text_calls("subprocess.run(cmd, text=True, encoding='utf-8')\n") == []
    assert undeclared_text_calls("subprocess.run(cmd, encoding='utf-8')\n") == []


def test_runtime_subprocess_calls_declare_their_encoding() -> None:
    offenders = [
        f"{path.relative_to(_PLUGIN).as_posix()}:{line}"
        for root in _RUNTIME
        for path in sorted(root.rglob("*.py"))
        for line in undeclared_text_calls(path.read_text(encoding="utf-8"))
    ]
    assert offenders == []
