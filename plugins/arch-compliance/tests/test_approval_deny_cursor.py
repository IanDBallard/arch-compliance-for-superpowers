"""Cursor approval deny hook: deny JSON, silent passes, fail-closed, registration."""
from __future__ import annotations

import ast
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
HOOK = PLUGIN_ROOT / "hooks" / "approval_deny_cursor.py"
HOOKS_CURSOR = PLUGIN_ROOT / "hooks" / "hooks-cursor.json"

DENY_MESSAGE = (
    "ACF approval: Cursor blocks agent-side approval acts. "
    "Run acf-allow --fingerprint <hex> in your own terminal and type the "
    "8-character fingerprint prefix. Do not pipe confirmation, set "
    "CLAUDE_CODE_CHILD_SESSION, or edit ~/.acf/approvals.json from the agent."
)


def run_hook(payload, cwd) -> subprocess.CompletedProcess:
    data = payload if isinstance(payload, bytes) else json.dumps(payload).encode("utf-8")
    return subprocess.run(
        [sys.executable, str(HOOK)],
        input=data,
        capture_output=True,
        cwd=cwd,
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
    )


def deny_out(proc: subprocess.CompletedProcess) -> dict:
    assert proc.returncode == 0, proc.stderr
    out = json.loads(proc.stdout.decode("utf-8"))
    assert out["permission"] == "deny"
    assert out["user_message"] == DENY_MESSAGE
    assert out["agent_message"] == DENY_MESSAGE
    assert "ask" not in json.dumps(out)
    return out


@pytest.mark.parametrize(
    "payload",
    [
        {"command": "acf-allow --fingerprint abc", "cwd": "/tmp", "sandbox": False},
        {"tool_name": "Shell", "tool_input": {"command": "python -m acf.cli_allow"}},
        {"tool_name": "Bash", "tool_input": {"command": "acf-allow"}},
        {
            "tool_name": "Write",
            "tool_input": {"file_path": str(Path.home() / ".acf" / "approvals.json")},
        },
        {
            "tool_name": "Write",
            "tool_input": {"path": "/tmp/x.py", "contents": "touch approvals.json"},
        },
    ],
)
def test_denies(payload, tmp_path) -> None:
    deny_out(run_hook(payload, tmp_path))


@pytest.mark.parametrize(
    "payload",
    [
        {"command": "git status", "cwd": "/tmp"},
        {"tool_name": "Shell", "tool_input": {"command": "pytest"}},
        {"tool_name": "Write", "tool_input": {"path": "docs/x.md", "contents": "hello"}},
        {"tool_name": "Read", "tool_input": {"path": "approvals.json"}},
        {"tool_name": "Write", "tool_input": "not-an-object-but-acf-allow"},
    ],
)
def test_silent_or_fail_shapes(payload, tmp_path) -> None:
    proc = run_hook(payload, tmp_path)
    if payload.get("tool_name") == "Write" and not isinstance(payload.get("tool_input"), dict):
        assert proc.returncode == 2
        assert proc.stderr.decode("utf-8").startswith("acf: cursor approval deny hook failed")
        return
    assert proc.returncode == 0
    assert json.loads(proc.stdout.decode("utf-8")) == {"permission": "allow"}


def test_malformed_json_with_needle_fails_closed(tmp_path) -> None:
    proc = run_hook(b"{not json acf-allow", tmp_path)
    assert proc.returncode == 2
    assert proc.stderr.decode("utf-8").startswith("acf: cursor approval deny hook failed")


def test_malformed_json_without_needle_passes(tmp_path) -> None:
    proc = run_hook(b"{not json", tmp_path)
    assert proc.returncode == 0
    assert json.loads(proc.stdout.decode("utf-8")) == {"permission": "allow"}


def test_hooks_cursor_json_registers_deny_hooks() -> None:
    config = json.loads(HOOKS_CURSOR.read_text(encoding="utf-8"))
    assert "version" not in config
    before = config["hooks"]["beforeShellExecution"]
    assert len(before) == 1
    assert before[0]["failClosed"] is True
    assert "approval_deny_cursor.py" in before[0]["command"]
    assert "CURSOR_PLUGIN_ROOT" in before[0]["command"]
    pre = config["hooks"]["preToolUse"]
    assert len(pre) == 1
    assert pre[0]["failClosed"] is True
    assert pre[0]["matcher"] == "Shell|Write"
    assert "approval_deny_cursor.py" in pre[0]["command"]


def test_hook_imports_only_stdlib_and_acf_repo() -> None:
    tree = ast.parse(HOOK.read_text(encoding="utf-8"))
    modules: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0, "relative import"
            modules.append(node.module or "")
    assert modules
    for module in modules:
        assert module == "acf.repo" or module.split(".")[0] in sys.stdlib_module_names, module
