#!/usr/bin/env python3
"""Cursor hooks: deny agent-side ACF approval acts.

Returns Cursor permission JSON with ``permission: "deny"`` for
``beforeShellExecution`` / ``preToolUse`` subjects that mention approval
(``acf-allow``, ``acf.cli_allow``, or ``approvals.json``). Never emits ``ask``.
Typed terminal confirmation in ``acf-allow`` remains the approval path.

Runs in every repository whatever ``.acf/enabled`` says. Imports only the
standard library and ``acf.repo``. After a needle is seen, parse failures exit 2
(Cursor deny). Hook registration sets ``failClosed: true``.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Iterable
from pathlib import Path

_HOOKS_DIR = Path(__file__).resolve().parent
_PLUGIN_ROOT = _HOOKS_DIR.parent
_PYTHON_ROOT = _PLUGIN_ROOT / "python"
if str(_PYTHON_ROOT) not in sys.path:
    sys.path.insert(0, str(_PYTHON_ROOT))

from acf.repo import APPROVAL_NEEDLES, STORE_REL

_SHELL_TOOLS = frozenset({"Shell", "Bash", "PowerShell"})
_WRITE_TOOLS = frozenset({"Write", "Edit", "MultiEdit", "NotebookEdit"})

_DENY_MESSAGE = (
    "ACF approval: Cursor blocks agent-side approval acts. "
    "Run acf-allow --fingerprint <hex> in your own terminal and type the "
    "8-character fingerprint prefix. Do not pipe confirmation, set "
    "CLAUDE_CODE_CHILD_SESSION, or edit ~/.acf/approvals.json from the agent."
)


def _string_values(value: object) -> Iterable[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for nested in value.values():
            yield from _string_values(nested)
    elif isinstance(value, list):
        for nested in value:
            yield from _string_values(nested)


def _contains_needle(subject: str, needles: tuple[str, ...]) -> bool:
    lowered = subject.lower()
    return any(needle.lower() in lowered for needle in needles)


def _is_approval_subject(payload: object) -> bool:
    if not isinstance(payload, dict):
        raise TypeError(f"hook input is {type(payload).__name__}, not an object")

    command = payload.get("command")
    if isinstance(command, str) and "tool_name" not in payload:
        return _contains_needle(command, APPROVAL_NEEDLES)

    tool = payload.get("tool_name")
    tool_input = payload.get("tool_input")
    if tool in _SHELL_TOOLS:
        if not isinstance(tool_input, dict):
            raise TypeError("tool_input is not an object")
        subject = tool_input.get("command", "")
        if not isinstance(subject, str):
            raise TypeError(f"command is {type(subject).__name__}, not a string")
        return _contains_needle(subject, APPROVAL_NEEDLES)
    if tool in _WRITE_TOOLS:
        if not isinstance(tool_input, dict):
            raise TypeError("tool_input is not an object")
        return any(
            _contains_needle(text, (STORE_REL.name,)) for text in _string_values(tool_input)
        )
    return False


def _allow_json() -> str:
    return json.dumps({"permission": "allow"})


def _deny_json() -> str:
    return json.dumps(
        {
            "permission": "deny",
            "user_message": _DENY_MESSAGE,
            "agent_message": _DENY_MESSAGE,
        }
    )


def main() -> int:
    raw = sys.stdin.buffer.read()
    if not any(needle.encode().lower() in raw.lower() for needle in APPROVAL_NEEDLES):
        print(_allow_json())
        return 0
    try:
        payload = json.loads(raw.decode("utf-8"))
        if not _is_approval_subject(payload):
            print(_allow_json())
            return 0
        print(_deny_json())
        return 0
    except Exception as exc:  # fail-loud.bare-except-ok: needle seen; exit 2 so Cursor denies
        print(f"acf: cursor approval deny hook failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
