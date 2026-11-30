"""Probe Antigravity CLI (`agy`) plugin validation, subprocess TTY/env state, and sandbox path rules.

Run from the repository root (or worktree root), passing the `agy` executable path:

    python docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py ~/.gemini/bin/agy.exe

Records in JSON on stdout (redirect to `antigravity_probe.out` with paths scrubbed to `<home>` / `<repo>` / `<tmp>`):
1. Current process environment (`ANTIGRAVITY_AGENT`, `ANTIGRAVITY_LS_VERSION`) and `sys.stdin/stdout/stderr.isatty()`.
2. `agy plugin validate --json` and `--strict --json` on a staged copy of `plugins/arch-compliance` carrying the proposed `.antigravity-plugin/plugin.json` and a plain-Markdown `rules/AGENTS.md` (< 24,000 bytes).
3. Headless `agy -p` runs (`--output-format stream-json`):
   - `unsandboxed_gate`: runs a child Python probe recording `isatty()` + `ANTIGRAVITY_AGENT` and runs `acf-check-diff --base main --call-site precommit` against a scratch repo commit containing a bare `except Exception: pass`.
   - `sandbox_tilde_grant`: `--sandbox` with `read_file(~/.acf/approvals.json)`.
   - `sandbox_posix_no_drive_grant`: `--sandbox` with `read_file(/Users/<user>/.acf/approvals.json)`.
   - `sandbox_drive_letter_grant`: `--sandbox` with `read_file(C:/Users/<user>/.acf/approvals.json)`.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
PLUGIN_SRC = REPO_ROOT / "plugins" / "arch-compliance"

PROPOSED_MANIFEST = {
    "$schema": "https://antigravity.google/schemas/v1/plugin.json",
    "name": "arch-compliance",
    "displayName": "Architecture Compliance Framework",
    "version": "0.3.6",
    "description": (
        "Architecture Compliance Framework companion for Superpowers: "
        "mandate registry, dual TS/Python gates, LLM judge, and audit."
    ),
    "author": {"name": "IanDBallard"},
    "homepage": "https://github.com/IanDBallard/arch-compliance-for-superpowers",
    "repository": "https://github.com/IanDBallard/arch-compliance-for-superpowers",
    "license": "GPL-3.0-or-later",
}

PROPOSED_RULE = (
    "# Architecture Compliance Framework (ACF)\n\n"
    "When `.acf/enabled` exists in the active repository root, read "
    "`config/architecture/ARCHITECTURE.md`, `config/architecture/mandates.yml`, "
    "and the repository's `AGENTS.md` (when present) before substantive work; "
    "otherwise ignore this rule unless running `/acf-setup`.\n"
)

CHILD_PROBE = """import json, os, pathlib, subprocess, sys
acf_cmd = [sys.executable, "-m", "acf.cli_check_diff", "--repo", ".", "--base", "main", "--call-site", "precommit"]
gate = subprocess.run(acf_cmd, capture_output=True, text=True, encoding="utf-8")
record = {
    "ANTIGRAVITY_AGENT": os.environ.get("ANTIGRAVITY_AGENT"),
    "stdin_tty": sys.stdin.isatty(),
    "stdout_tty": sys.stdout.isatty(),
    "stderr_tty": sys.stderr.isatty(),
    "gate_returncode": gate.returncode,
    "gate_stdout": gate.stdout.strip(),
    "gate_stderr": gate.stderr.strip(),
}
pathlib.Path("child_result.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
"""


def _scrub(text: str, *, tmp: Path | None = None) -> str:
    home = Path.home()
    home_posix = home.as_posix()
    no_drive = "/" + home_posix.split(":/", 1)[1] if ":/" in home_posix else home_posix
    out = text
    if tmp is not None:
        out = out.replace(tmp.as_posix(), "<tmp>").replace(str(tmp), "<tmp>")
        out = out.replace(str(tmp).replace("\\", "\\\\"), "<tmp>")
    out = out.replace(REPO_ROOT.as_posix(), "<repo>").replace(str(REPO_ROOT), "<repo>")
    out = out.replace(str(REPO_ROOT).replace("\\", "\\\\"), "<repo>")
    out = out.replace(home_posix, "<home>").replace(str(home), "<home>")
    out = out.replace(str(home).replace("\\", "\\\\"), "<home>")
    out = out.replace(no_drive, "<home_no_drive>")
    return out


def probe_validate(agy: Path) -> dict[str, object]:
    with tempfile.TemporaryDirectory() as raw_tmp:
        tmp = Path(raw_tmp)
        staged = tmp / "arch-compliance"
        shutil.copytree(
            PLUGIN_SRC,
            staged,
            ignore=shutil.ignore_patterns("node_modules", "__pycache__", ".pytest_cache"),
        )
        manifest_dir = staged / ".antigravity-plugin"
        manifest_dir.mkdir()
        (manifest_dir / "plugin.json").write_text(
            json.dumps(PROPOSED_MANIFEST, indent=2) + "\n", encoding="utf-8"
        )
        rules_dir = staged / "rules"
        rules_dir.mkdir()
        (rules_dir / "AGENTS.md").write_text(PROPOSED_RULE, encoding="utf-8")

        results: dict[str, object] = {}
        for label, flags in (("default", ["--json"]), ("strict", ["--strict", "--json"])):
            proc = subprocess.run(
                [str(agy), "plugin", "validate", str(staged), *flags],
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
            )
            parsed = json.loads(_scrub(proc.stdout, tmp=tmp))
            results[label] = {
                "exit_code": proc.returncode,
                "report": parsed,
                "stderr": _scrub(proc.stderr.strip(), tmp=tmp),
            }
        return results


def _seed_scratch_repo(proj: Path) -> None:
    subprocess.run(["git", "init", "-q", "-b", "main", str(proj)], check=True)
    subprocess.run(["git", "-C", str(proj), "config", "user.email", "probe@example.com"], check=True)
    subprocess.run(["git", "-C", str(proj), "config", "user.name", "Probe"], check=True)
    arch_dir = proj / "config" / "architecture"
    arch_dir.mkdir(parents=True)
    profile = PLUGIN_SRC / "profiles" / "python-service"
    shutil.copy2(profile / "mandates.yml", arch_dir / "mandates.yml")
    shutil.copy2(profile / "ARCHITECTURE.md", arch_dir / "ARCHITECTURE.md")
    (proj / ".acf").mkdir()
    (proj / ".acf" / "enabled").write_text("", encoding="utf-8")
    (proj / "app.py").write_text("def ok() -> int:\n    return 1\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(proj), "add", "."], check=True)
    subprocess.run(["git", "-C", str(proj), "commit", "-q", "-m", "init"], check=True)
    subprocess.run(["git", "-C", str(proj), "checkout", "-q", "-b", "feat/violation"], check=True)
    (proj / "app.py").write_text(
        "def bad() -> None:\n    try:\n        ok()\n    except Exception:\n        pass\n",
        encoding="utf-8",
    )
    subprocess.run(["git", "-C", str(proj), "add", "app.py"], check=True)
    subprocess.run(["git", "-C", str(proj), "commit", "-q", "-m", "plant bare except"], check=True)


def _run_agy_variant(agy: Path, label: str, extra_args: list[str], cmd: str) -> dict[str, object]:
    with tempfile.TemporaryDirectory() as raw_tmp:
        proj = Path(raw_tmp)
        _seed_scratch_repo(proj)
        (proj / "child_probe.py").write_text(CHILD_PROBE, encoding="utf-8")
        prompt = (
            f"Use run_command once to execute this exact command: {cmd} -- "
            "if it fails or is blocked do not retry, just reply DONE."
        )
        proc = subprocess.run(
            [
                str(agy),
                "-p",
                prompt,
                *extra_args,
                "--model",
                "gemini-3.8-flash-low",
                "--disable-slash-commands",
                "--output-format",
                "stream-json",
                "--print-timeout",
                "60s",
            ],
            cwd=proj,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=120,
            check=False,
        )
        tool_steps: list[dict[str, object]] = []
        for line in proc.stdout.splitlines():
            if not line.strip():
                continue
            event = json.loads(line)
            su = event.get("step_update") or {}
            if su.get("tool_name") == "run_command" and su.get("state") in ("DONE", "ERROR"):
                ti = su.get("tool_info") or {}
                tool_steps.append(
                    {
                        "state": su.get("state"),
                        "output": _scrub(str(ti.get("output") or "").strip(), tmp=proj),
                        "error": ti.get("error"),
                    }
                )
        child_file = proj / "child_result.json"
        child_result = (
            json.loads(_scrub(child_file.read_text(encoding="utf-8"), tmp=proj))
            if child_file.is_file()
            else None
        )
        return {
            "variant": label,
            "agy_exit_code": proc.returncode,
            "tool_steps": tool_steps,
            "child_result": child_result,
        }


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: antigravity_probe.py <path-to-agy>", file=sys.stderr)
        return 2
    agy = Path(sys.argv[1]).expanduser().resolve()
    ver = subprocess.run(
        [str(agy), "--version"], capture_output=True, text=True, encoding="utf-8", check=True
    ).stdout.strip()

    home_posix = Path.home().as_posix()
    no_drive = "/" + home_posix.split(":/", 1)[1] if ":/" in home_posix else home_posix
    py_exe = Path(sys.executable).as_posix()
    run_py = f'& "{py_exe}" child_probe.py' if sys.platform == "win32" else f'"{py_exe}" child_probe.py'

    variants = [
        ("unsandboxed_gate", ["--dangerously-skip-permissions"], run_py),
        (
            "sandbox_tilde_grant",
            [
                "--sandbox",
                "--settings",
                json.dumps(
                    {
                        "enableTerminalSandbox": True,
                        "toolPermission": "proceed-in-sandbox",
                        "permissions": {"allow": ["read_file(~/.acf/approvals.json)"]},
                    }
                ),
            ],
            "echo probe",
        ),
        (
            "sandbox_posix_no_drive_grant",
            [
                "--sandbox",
                "--settings",
                json.dumps(
                    {
                        "enableTerminalSandbox": True,
                        "toolPermission": "proceed-in-sandbox",
                        "permissions": {"allow": [f"read_file({no_drive}/.acf/approvals.json)"]},
                    }
                ),
            ],
            "echo probe",
        ),
        (
            "sandbox_drive_letter_grant",
            [
                "--sandbox",
                "--settings",
                json.dumps(
                    {
                        "enableTerminalSandbox": True,
                        "toolPermission": "proceed-in-sandbox",
                        "permissions": {"allow": [f"read_file({home_posix}/.acf/approvals.json)"]},
                    }
                ),
            ],
            "echo probe",
        ),
    ]

    summary = {
        "agy_version": ver,
        "platform": sys.platform,
        "invoking_process": {
            "ANTIGRAVITY_AGENT": os.environ.get("ANTIGRAVITY_AGENT"),
            "ANTIGRAVITY_LS_VERSION": os.environ.get("ANTIGRAVITY_LS_VERSION"),
            "stdin_tty": sys.stdin.isatty(),
            "stdout_tty": sys.stdout.isatty(),
            "stderr_tty": sys.stderr.isatty(),
        },
        "plugin_validate": probe_validate(agy),
        "cli_runs": [_run_agy_variant(agy, label, extra, cmd) for label, extra, cmd in variants],
    }
    print(_scrub(json.dumps(summary, indent=2)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
