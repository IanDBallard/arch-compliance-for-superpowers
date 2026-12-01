from __future__ import annotations

import site
import sys
from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def _isolated_home(monkeypatch, tmp_path_factory):
    """Point the per-user approval store at a fresh home; keep user-site packages importable."""
    userbase = site.getuserbase()
    home = str(tmp_path_factory.mktemp("home"))
    monkeypatch.setenv("PYTHONUSERBASE", userbase)
    monkeypatch.setenv("HOME", home)
    monkeypatch.setenv("USERPROFILE", home)
    monkeypatch.delenv("CLAUDE_CODE_CHILD_SESSION", raising=False)
    monkeypatch.setattr("acf.cli_allow._read_confirmation", lambda expected, prompt: True)


@pytest.fixture
def fresh_host_loader(monkeypatch):
    """Isolate the host loader's process state (root, sys.path, host modules) per test."""
    import acf.detectors.host as host

    monkeypatch.setattr(host, "_ACTIVE_ROOT", None)
    path_before = list(sys.path)
    keys_before = set(sys.modules)
    try:
        yield host
    finally:
        root = host._ACTIVE_ROOT
        sys.path[:] = path_before
        for key in set(sys.modules) - keys_before:
            mod_file = getattr(sys.modules.get(key), "__file__", None)
            under_root = (
                root is not None
                and isinstance(mod_file, str)
                and root in Path(mod_file).resolve().parents
            )
            if key.startswith("_acf_host_") or under_root:
                sys.modules.pop(key, None)
