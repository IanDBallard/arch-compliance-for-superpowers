"""Probe Antigravity CLI (`agy`) validation, isolated install byte-identity, NUL/stdio state, and `-X utf8`.

Run from the repository root (or worktree root), passing the `agy` executable path and output file:

    python docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py ~/.gemini/bin/agy.exe docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out

Writes UTF-8 JSON (no BOM, no shell stdout redirection) directly to the output path with user/repo/temp paths scrubbed:
1. Invoking process environment (`ANTIGRAVITY_AGENT`, `ANTIGRAVITY_LS_VERSION`, `CLAUDE_CODE_CHILD_SESSION`) and `sys.stdin/stdout/stderr.isatty()` without shell redirection.
2. Windows/OS `os.devnull` (`NUL`) behavior (`isatty()` vs `readline()`) and `python -X utf8` behavior under PowerShell/POSIX.
3. `agy plugin validate --json` and `--strict --json` on a staged copy of `plugins/arch-compliance` carrying the exact `.antigravity-plugin/plugin.json` manifest, no `rules/`, and the `< 24,000`-byte split `SKILL.md` + `reference.md` files.
4. `agy plugin install` into an isolated temporary `HOME`/`USERPROFILE`, verifying byte-for-byte identity across `skills/` and `scripts/check_installed_skills.py`, plus whether `profiles/` is copied.
5. Headless `agy -p` run (`unsandboxed_gate`) recording `CLAUDE_CODE_CHILD_SESSION`, `ANTIGRAVITY_AGENT`, `isatty()`, and `python -X utf8 -m acf.cli_check_diff --base main --call-site precommit`.
"""

from __future__ import annotations

import importlib.util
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

CHILD_PROBE = """import json, os, pathlib, subprocess, sys
acf_cmd = [sys.executable, "-X", "utf8", "-m", "acf.cli_check_diff", "--repo", ".", "--base", "main", "--call-site", "precommit"]
gate = subprocess.run(acf_cmd, capture_output=True, text=True, encoding="utf-8")
record = {
    "ANTIGRAVITY_AGENT": os.environ.get("ANTIGRAVITY_AGENT"),
    "CLAUDE_CODE_CHILD_SESSION": os.environ.get("CLAUDE_CODE_CHILD_SESSION"),
    "stdin_tty": sys.stdin.isatty(),
    "stdout_tty": sys.stdout.isatty(),
    "stderr_tty": sys.stderr.isatty(),
    "gate_returncode": gate.returncode,
    "gate_stdout": gate.stdout.strip(),
    "gate_stderr": gate.stderr.strip(),
}
pathlib.Path("child_result.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
"""


def _scrub(text: str, *, extra_paths: list[tuple[Path, str]] | None = None) -> str:
    home = Path.home()
    home_posix = home.as_posix()
    no_drive = "/" + home_posix.split(":/", 1)[1] if ":/" in home_posix else home_posix
    out = text
    for p, tag in extra_paths or []:
        raw_p = os.fspath(p)
        out = out.replace(p.as_posix(), tag).replace(raw_p, tag)
        out = out.replace(raw_p.replace("\\", "\\\\"), tag)
    repo_raw = os.fspath(REPO_ROOT)
    out = out.replace(REPO_ROOT.as_posix(), "<repo>").replace(repo_raw, "<repo>")
    out = out.replace(repo_raw.replace("\\", "\\\\"), "<repo>")
    home_raw = os.fspath(home)
    out = out.replace(home_posix, "<home>").replace(home_raw, "<home>")
    out = out.replace(home_raw.replace("\\", "\\\\"), "<home>")
    out = out.replace(no_drive, "<home_no_drive>")
    return out


def _split_oversized_skills(staged: Path) -> dict[str, dict[str, int]]:
    gate_dir = staged / "skills" / "adversarial-design-review"
    gate_lines = (gate_dir / "SKILL.md").read_text(encoding="utf-8").splitlines()
    gate_ref = "\n".join(
        ["# /adversarial-design-review — Reference", ""]
        + gate_lines[326:361]
        + [""]
        + gate_lines[473:]
    ) + "\n"
    gate_skill = "\n".join(
        gate_lines[:326]
        + ["Read `reference.md` for the pinned predictor definitions."]
        + gate_lines[361:473]
        + ["## Failure modes", "", "Read `reference.md` for the controller failure-modes summary table."]
    ) + "\n"
    (gate_dir / "SKILL.md").write_text(gate_skill, encoding="utf-8")
    (gate_dir / "reference.md").write_text(gate_ref, encoding="utf-8")

    hk_dir = staged / "skills" / "post-merge-housekeeping"
    hk_lines = (hk_dir / "SKILL.md").read_text(encoding="utf-8").splitlines()
    hk_ref = "\n".join(
        ["# Post-Merge Housekeeping — Reference", "", "## Host declarations table", ""]
        + hk_lines[35:51]
        + ["", "## Ledger amendment provenance", ""]
        + hk_lines[376:396]
        + [""]
        + hk_lines[465:]
    ) + "\n"
    hk_skill = "\n".join(
        hk_lines[:35]
        + ["Read `reference.md` for the per-declaration owner table."]
        + hk_lines[51:376]
        + [
            "Read `reference.md` for single-source `dispatch_commit_sha` "
            "(highest `(int(N), YYYY-MM-DD)` excluding `_response_` files) and counter-provenance rules."
        ]
        + hk_lines[396:465]
        + ["", "## Rationalizations, Red Flags, and Exclusions", "", "Read `reference.md` before skipping any check above."]
    ) + "\n"
    (hk_dir / "SKILL.md").write_text(hk_skill, encoding="utf-8")
    (hk_dir / "reference.md").write_text(hk_ref, encoding="utf-8")

    sizes: dict[str, dict[str, int]] = {}
    for skill_md in sorted((staged / "skills").glob("*/SKILL.md")):
        txt = skill_md.read_text(encoding="utf-8")
        idx = txt.index("\n---", 4)
        body = txt[txt.index("\n", idx + 4) + 1:]
        sizes[skill_md.parent.name] = {
            "body_lf_bytes": len(body.encode("utf-8")),
            "body_crlf_bytes": len(body.replace("\n", "\r\n").encode("utf-8")),
        }
    return sizes


def probe_validate_and_install(agy: Path) -> dict[str, object]:
    spec = importlib.util.spec_from_file_location(
        "check_installed_skills", REPO_ROOT / "scripts" / "check_installed_skills.py"
    )
    assert spec is not None and spec.loader is not None
    cis = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cis)

    with tempfile.TemporaryDirectory() as raw_tmp:
        tmp = Path(raw_tmp)
        fake_clone = tmp / "clone"
        staged = fake_clone / "plugins" / "arch-compliance"
        staged.parent.mkdir(parents=True)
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
        skill_sizes = _split_oversized_skills(staged)

        validate_results: dict[str, object] = {}
        for label, flags in (("default", ["--json"]), ("strict", ["--strict", "--json"])):
            proc = subprocess.run(
                [os.fspath(agy), "plugin", "validate", os.fspath(staged), *flags],
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
            )
            parsed = json.loads(_scrub(proc.stdout, extra_paths=[(tmp, "<tmp>")]))
            validate_results[label] = {
                "exit_code": proc.returncode,
                "report": parsed,
                "stderr": _scrub(proc.stderr.strip(), extra_paths=[(tmp, "<tmp>")]),
            }

        fake_home = tmp / "fake_home"
        fake_home.mkdir()
        env = {**os.environ, "HOME": os.fspath(fake_home), "USERPROFILE": os.fspath(fake_home)}
        inst_proc = subprocess.run(
            [os.fspath(agy), "plugin", "install", os.fspath(staged)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            env=env,
            check=False,
        )
        installed_dir = fake_home / ".gemini" / "config" / "plugins" / "arch-compliance"
        skill_mismatches: list[str] = []
        skill_files_checked = 0
        if installed_dir.is_dir():
            for src_file in sorted((staged / "skills").rglob("*")):
                if src_file.is_file():
                    skill_files_checked += 1
                    dst_file = installed_dir / "skills" / src_file.relative_to(staged / "skills")
                    if not dst_file.is_file() or src_file.read_bytes() != dst_file.read_bytes():
                        skill_mismatches.append(src_file.relative_to(staged).as_posix())
        cis_diff = cis.differing_files(installed_dir, fake_clone) if installed_dir.is_dir() else ["<missing>"]

        return {
            "skill_body_sizes": skill_sizes,
            "validate": validate_results,
            "isolated_install": {
                "exit_code": inst_proc.returncode,
                "stdout": _scrub(inst_proc.stdout.strip(), extra_paths=[(tmp, "<tmp>")]),
                "stderr": _scrub(inst_proc.stderr.strip(), extra_paths=[(tmp, "<tmp>")]),
                "installed_dir_exists": installed_dir.is_dir(),
                "profiles_copied": {
                    "react-app": (installed_dir / "profiles" / "react-app").is_dir(),
                    "python-service": (installed_dir / "profiles" / "python-service").is_dir(),
                },
                "skill_files_checked": skill_files_checked,
                "all_skills_byte_mismatches": skill_mismatches,
                "check_installed_skills_diff": cis_diff,
            },
        }


def probe_stdio_and_utf8() -> dict[str, object]:
    with open(os.devnull, "r", encoding="utf-8") as nul_in, open(
        os.devnull, "w", encoding="utf-8"
    ) as nul_out:
        nul_in_tty = nul_in.isatty()
        nul_out_tty = nul_out.isatty()
        nul_readline = nul_in.readline()

    devnull_child_result: dict[str, object] = {}
    with tempfile.TemporaryDirectory() as raw_tmp:
        res_file = Path(raw_tmp) / "devnull_child.json"
        subprocess.run(
            [
                sys.executable,
                "-c",
                (
                    "import json, pathlib, sys; "
                    "pathlib.Path(sys.argv[1]).write_text(json.dumps({"
                    "'stdin_tty': sys.stdin.isatty(), "
                    "'stdout_tty': sys.stdout.isatty(), "
                    "'stdin_readline': sys.stdin.readline()"
                    "}), encoding='utf-8')"
                ),
                os.fspath(res_file),
            ],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True,
        )
        devnull_child_result = json.loads(res_file.read_text(encoding="utf-8"))

    utf8_proc = subprocess.run(
        [
            sys.executable,
            "-X",
            "utf8",
            "-c",
            "import json, locale, sys; print(json.dumps({'utf8_mode': sys.flags.utf8_mode, 'encoding': locale.getencoding()}))",
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={k: v for k, v in os.environ.items() if k != "PYTHONUTF8"},
        check=True,
    )
    return {
        "devnull_stdin_isatty": nul_in_tty,
        "devnull_stdout_isatty": nul_out_tty,
        "devnull_readline": nul_readline,
        "devnull_subprocess": devnull_child_result,
        "python_dash_X_utf8": json.loads(utf8_proc.stdout.strip()),
    }


def _seed_scratch_repo(proj: Path) -> None:
    subprocess.run(["git", "init", "-q", "-b", "main", os.fspath(proj)], check=True)
    subprocess.run(["git", "-C", os.fspath(proj), "config", "user.email", "probe@example.com"], check=True)
    subprocess.run(["git", "-C", os.fspath(proj), "config", "user.name", "Probe"], check=True)
    arch_dir = proj / "config" / "architecture"
    arch_dir.mkdir(parents=True)
    profile = PLUGIN_SRC / "profiles" / "python-service"
    shutil.copy2(profile / "mandates.yml", arch_dir / "mandates.yml")
    shutil.copy2(profile / "ARCHITECTURE.md", arch_dir / "ARCHITECTURE.md")
    (proj / ".acf").mkdir()
    (proj / ".acf" / "enabled").write_text("", encoding="utf-8")
    (proj / "app.py").write_text("def ok() -> int:\n    return 1\n", encoding="utf-8")
    subprocess.run(["git", "-C", os.fspath(proj), "add", "."], check=True)
    subprocess.run(["git", "-C", os.fspath(proj), "commit", "-q", "-m", "init"], check=True)
    subprocess.run(["git", "-C", os.fspath(proj), "checkout", "-q", "-b", "feat/violation"], check=True)
    (proj / "app.py").write_text(
        "def bad() -> None:\n    try:\n        ok()\n    except Exception:\n        pass\n",
        encoding="utf-8",
    )
    subprocess.run(["git", "-C", os.fspath(proj), "add", "app.py"], check=True)
    subprocess.run(["git", "-C", os.fspath(proj), "commit", "-q", "-m", "plant bare except"], check=True)


def probe_cli_unsandboxed_gate(agy: Path) -> dict[str, object]:
    py_exe = Path(sys.executable).as_posix()
    cmd = f'& "{py_exe}" child_probe.py' if sys.platform == "win32" else f'"{py_exe}" child_probe.py'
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
                os.fspath(agy),
                "-p",
                prompt,
                "--dangerously-skip-permissions",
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
                        "output": _scrub(str(ti.get("output") or "").strip(), extra_paths=[(proj, "<tmp>")]),
                        "error": ti.get("error"),
                    }
                )
        child_file = proj / "child_result.json"
        child_result = (
            json.loads(_scrub(child_file.read_text(encoding="utf-8"), extra_paths=[(proj, "<tmp>")]))
            if child_file.is_file()
            else None
        )
        return {
            "variant": "unsandboxed_gate",
            "agy_exit_code": proc.returncode,
            "tool_steps": tool_steps,
            "child_result": child_result,
        }


def main() -> int:
    if len(sys.argv) != 3:
        print("usage: antigravity_probe.py <path-to-agy> <output-path>", file=sys.stderr)
        return 2
    agy = Path(sys.argv[1]).expanduser().resolve()
    out_path = Path(sys.argv[2]).expanduser().resolve()
    ver = subprocess.run(
        [os.fspath(agy), "--version"], capture_output=True, text=True, encoding="utf-8", check=True
    ).stdout.strip()

    invoking = {
        "ANTIGRAVITY_AGENT": os.environ.get("ANTIGRAVITY_AGENT"),
        "ANTIGRAVITY_LS_VERSION": os.environ.get("ANTIGRAVITY_LS_VERSION"),
        "CLAUDE_CODE_CHILD_SESSION": os.environ.get("CLAUDE_CODE_CHILD_SESSION"),
        "stdin_tty": sys.stdin.isatty(),
        "stdout_tty": sys.stdout.isatty(),
        "stderr_tty": sys.stderr.isatty(),
    }

    summary = {
        "agy_version": ver,
        "platform": sys.platform,
        "invoking_process": invoking,
        "stdio_and_utf8": probe_stdio_and_utf8(),
        "plugin": probe_validate_and_install(agy),
        "cli_run": probe_cli_unsandboxed_gate(agy),
    }
    scrubbed = _scrub(json.dumps(summary, indent=2)) + "\n"
    out_path.write_text(scrubbed, encoding="utf-8")
    print(f"Wrote {len(scrubbed)} UTF-8 bytes (no BOM) to {out_path.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
