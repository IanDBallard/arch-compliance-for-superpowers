from __future__ import annotations

import json
import re
import tomllib
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
PLUGIN_ROOT = REPO_ROOT / "plugins" / "arch-compliance"
CLAUDE_MANIFEST = PLUGIN_ROOT / ".claude-plugin" / "plugin.json"
AGY_MANIFEST = PLUGIN_ROOT / ".antigravity-plugin" / "plugin.json"
CURSOR_MANIFEST = PLUGIN_ROOT / ".cursor-plugin" / "plugin.json"
PYPROJECT = REPO_ROOT / "pyproject.toml"

ANTIGRAVITY_V1_SCHEMA_KEYS = frozenset(
    {
        "$schema",
        "name",
        "displayName",
        "display_name",
        "description",
        "version",
        "disabled",
        "logo",
        "suggestedPrompts",
        "suggested_prompts",
        "skills",
        "author",
        "homepage",
        "repository",
        "license",
        "keywords",
        "extensions",
        "source",
        "sourcePath",
        "source_path",
    }
)


def test_antigravity_manifest_schema_keys_and_layout() -> None:
    assert AGY_MANIFEST.is_file(), f"missing {AGY_MANIFEST.as_posix()}"
    data = json.loads(AGY_MANIFEST.read_text(encoding="utf-8"))
    unknown = set(data) - ANTIGRAVITY_V1_SCHEMA_KEYS
    assert not unknown, f"unknown Antigravity v1 schema keys: {sorted(unknown)}"
    assert data.get("name") == "arch-compliance"
    assert re.fullmatch(r"^[a-zA-Z0-9_-]+$", data["name"])
    assert not (PLUGIN_ROOT / "hooks.json").exists()
    assert not (PLUGIN_ROOT / "plugin.json").exists()
    assert not (PLUGIN_ROOT / "rules" / "AGENTS.md").exists()


def test_manifest_version_and_metadata_parity() -> None:
    pyproject_ver = tomllib.loads(PYPROJECT.read_text(encoding="utf-8"))["project"]["version"]
    claude = json.loads(CLAUDE_MANIFEST.read_text(encoding="utf-8"))
    agy = json.loads(AGY_MANIFEST.read_text(encoding="utf-8"))
    cursor = json.loads(CURSOR_MANIFEST.read_text(encoding="utf-8"))

    assert pyproject_ver == claude["version"] == agy["version"] == cursor["version"]
    for field in ("name", "author", "homepage", "repository", "license"):
        assert claude[field] == agy[field] == cursor[field], f"metadata mismatch on {field!r}"
    assert cursor["description"] == claude["description"]
    assert cursor["displayName"] == agy["displayName"]


def test_cursor_manifest_registers_approval_deny_hooks() -> None:
    data = json.loads(CURSOR_MANIFEST.read_text(encoding="utf-8"))
    hooks = data["hooks"]
    hook_file = PLUGIN_ROOT / "hooks" / "hooks-cursor.json"
    assert hooks == "./hooks/hooks-cursor.json"
    payload = json.loads(hook_file.read_text(encoding="utf-8"))
    assert "version" not in payload
    events = payload["hooks"]
    assert "beforeShellExecution" in events
    assert "preToolUse" in events
    for entries in events.values():
        for entry in entries:
            assert entry.get("failClosed") is True
            assert "approval_deny_cursor.py" in entry["command"]
    assert events["preToolUse"][0]["matcher"] == "Shell|Write"
    assert (PLUGIN_ROOT / "hooks" / "hooks.json").is_file()
    assert not (PLUGIN_ROOT / "hooks.json").exists()
    assert not (PLUGIN_ROOT / "plugin.json").exists()
    assert not (REPO_ROOT / ".cursor-plugin" / "marketplace.json").exists()
