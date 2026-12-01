"""Probe Antigravity CLI (`agy`) validation, install/import, Windows NUL/CONIN$/MinTTY/PowerShell, and `AGENTS.md`.

Run from the repository root (or worktree root), passing the `agy` executable path and output file:

    python docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py ~/.gemini/bin/agy.exe docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out

Writes UTF-8 JSON (no BOM, no shell stdout redirection) directly to the output path with user/repo/temp paths scrubbed:
1. Invoking process environment (`ANTIGRAVITY_AGENT`, `ANTIGRAVITY_LS_VERSION`, `CLAUDE_CODE_CHILD_SESSION`) and `sys.stdin/stdout/stderr.isatty()` without shell redirection.
2. Windows/OS `os.devnull` (`NUL`) (`isatty()` vs `readline()`), empty-pipe and piped-stdio confirmation (`sys.stdout.flush()` + `stderr` prompt + `sys.stdin.readline()`), Windows `GetConsoleMode(stdin)` vs `CONIN$`, Git for Windows `MinTTY` install option, PowerShell `PYTHONUTF8=1` failure (`CommandNotFoundException`), and `subprocess._text_encoding()` + child Python `utf8_mode` across default, `python -X utf8`, and `PYTHONUTF8=1`.
3. `agy plugin validate --json` on the unsplit staged copy (recording `> 24,000`-byte truncation warnings) and `--json` / `--strict --json` after splitting `SKILL.md` + `reference.md` under `24,000` CRLF bytes.
4. `agy plugin install` into an isolated temporary `HOME`/`USERPROFILE` (verifying `profiles/` copy and byte-identity across `skills/` and `scripts/check_installed_skills.py`), plus `agy plugin import` on the raw Claude plugin (recording the converted fail-open `hooks.json` and silent allow of `approval_prompt.py` / `posttooluse_gate.py` on Antigravity's `{"toolCall": ...}` payload).
5. Headless `agy -p` run (`unsandboxed_gate`) recording workspace `AGENTS.md` vs `CLAUDE.md` rule loading (without file-read tool calls), `CLAUDE_CODE_CHILD_SESSION`, `ANTIGRAVITY_AGENT`, `isatty()`, and `python -X utf8 -m acf.cli_check_diff --base main --call-site precommit`.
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


def _split_oversized_skills(staged: Path) -> dict[str, object]:
    gate_dir = staged / "skills" / "adversarial-design-review"
    gate_lines = (gate_dir / "SKILL.md").read_text(encoding="utf-8").splitlines()
    gate_ref = "\n".join(
        ["# /adversarial-design-review — Reference", ""]
        + gate_lines[326:360]
        + [""]
        + gate_lines[473:]
    ) + "\n"
    gate_skill = "\n".join(
        gate_lines[:326]
        + ["Read `reference.md` for the pinned predictor definitions."]
        + gate_lines[360:473]
        + ["## Failure modes", "", "Read `reference.md` for the controller failure-modes summary table."]
    ) + "\n"
    (gate_dir / "SKILL.md").write_text(gate_skill, encoding="utf-8")
    (gate_dir / "reference.md").write_text(gate_ref, encoding="utf-8")

    gate_post_lines = gate_skill.splitlines()
    vp_start = next(
        i + 1 for i, ln in enumerate(gate_post_lines) if ln.startswith("**A verification pass writes no ledger record.**")
    )
    vp_end = next(i + 1 for i in range(vp_start - 1, len(gate_post_lines)) if gate_post_lines[i] == "a pass.")

    hk_dir = staged / "skills" / "post-merge-housekeeping"
    hk_lines = (hk_dir / "SKILL.md").read_text(encoding="utf-8").splitlines()
    hk_intro = list(hk_lines[:35])
    hk_intro[33] = hk_intro[33].replace("named below", "named in `reference.md`")
    hk_ref = "\n".join(
        ["# Post-Merge Housekeeping — Reference", "", "## Host declarations table", ""]
        + hk_lines[35:51]
        + ["", "## Ledger amendment provenance", ""]
        + hk_lines[376:396]
        + [""]
        + hk_lines[465:492]
    ) + "\n"
    hk_skill = "\n".join(
        hk_intro
        + ["Read `reference.md` for the per-declaration owner table."]
        + hk_lines[51:376]
        + ["Read `reference.md` for single-source `dispatch_commit_sha` and counter-provenance rules."]
        + hk_lines[396:465]
        + ["## Rationalizations and Red Flags", "", "Read `reference.md` for rationalizations and red flags.", ""]
        + hk_lines[492:]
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
    return {
        "sizes": sizes,
        "gate_verification_pass_lines": [vp_start, vp_end],
        "housekeeping_keeps_when_not_to_use": "## When NOT to use" in hk_skill,
    }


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
        unsplit_proc = subprocess.run(
            [os.fspath(agy), "plugin", "validate", os.fspath(staged), "--json"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        validate_unsplit = {
            "exit_code": unsplit_proc.returncode,
            "report": json.loads(_scrub(unsplit_proc.stdout, extra_paths=[(tmp, "<tmp>")])),
            "stderr": _scrub(unsplit_proc.stderr.strip(), extra_paths=[(tmp, "<tmp>")]),
        }

        split_info = _split_oversized_skills(staged)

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

        # Also probe `agy plugin import` on raw Claude plugin (no .antigravity-plugin/plugin.json)
        claude_only = tmp / "claude_only" / "arch-compliance"
        claude_only.parent.mkdir(parents=True)
        shutil.copytree(
            PLUGIN_SRC,
            claude_only,
            ignore=shutil.ignore_patterns("node_modules", "__pycache__", ".pytest_cache"),
        )
        imp_home = tmp / "imp_home"
        imp_home.mkdir()
        imp_env = {**os.environ, "HOME": os.fspath(imp_home), "USERPROFILE": os.fspath(imp_home)}
        imp_proc = subprocess.run(
            [os.fspath(agy), "plugin", "import", os.fspath(claude_only)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            env=imp_env,
            check=False,
        )
        imp_hooks_path = imp_home / ".gemini" / "config" / "plugins" / "arch-compliance" / "hooks.json"
        converted_hooks = (
            json.loads(imp_hooks_path.read_text(encoding="utf-8")) if imp_hooks_path.is_file() else None
        )
        # Feed Antigravity's documented hook payload shape (`{"toolCall": {"name": ..., "args": ...}}`)
        hook_probe_proc = subprocess.run(
            [sys.executable, os.fspath(PLUGIN_SRC / "hooks" / "approval_prompt.py")],
            input=json.dumps(
                {
                    "toolCall": {
                        "name": "run_command",
                        "args": {"CommandLine": "acf-allow --fingerprint deadbeef"},
                    }
                }
            ),
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        posttool_repo = tmp / "posttool_repo"
        posttool_repo.mkdir()
        _seed_scratch_repo(posttool_repo)
        posttool_probe_proc = subprocess.run(
            [sys.executable, os.fspath(PLUGIN_SRC / "hooks" / "posttooluse_gate.py")],
            input=json.dumps(
                {
                    "toolCall": {
                        "name": "write_to_file",
                        "args": {"TargetFile": "app.py"},
                    }
                }
            ),
            cwd=posttool_repo,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )

        return {
            "validate_unsplit": validate_unsplit,
            "skill_split": split_info,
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
            "isolated_claude_import": {
                "exit_code": imp_proc.returncode,
                "stdout": _scrub(imp_proc.stdout.strip(), extra_paths=[(tmp, "<tmp>")]),
                "converted_hooks_json": converted_hooks,
                "approval_prompt_on_agy_payload": {
                    "exit_code": hook_probe_proc.returncode,
                    "stdout": hook_probe_proc.stdout.strip(),
                    "stderr": hook_probe_proc.stderr.strip(),
                },
                "posttooluse_gate_on_agy_payload": {
                    "exit_code": posttool_probe_proc.returncode,
                    "stdout": posttool_probe_proc.stdout.strip(),
                    "stderr": posttool_probe_proc.stderr.strip(),
                },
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

    empty_pipe_proc = subprocess.run(
        [
            sys.executable,
            "-c",
            (
                "import json, sys; print(json.dumps({"
                "'stdin_tty': sys.stdin.isatty(), "
                "'stdout_tty': sys.stdout.isatty(), "
                "'stdin_readline': sys.stdin.readline()"
                "}))"
            ),
        ],
        input="",
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )

    piped_confirm_proc = subprocess.run(
        [
            sys.executable,
            "-c",
            (
                "import json, sys; "
                "print('describe_approval_preview'); "
                "sys.stdout.flush(); "
                "print('Type deadbeef to approve: ', end='', file=sys.stderr, flush=True); "
                "line = sys.stdin.readline().strip(); "
                "print(json.dumps({'stdin_tty': sys.stdin.isatty(), 'stdout_tty': sys.stdout.isatty(), "
                "'stdout_line_buffering': sys.stdout.line_buffering, 'matched': line == 'deadbeef', 'read': line}))"
            ),
        ],
        input="deadbeef\n",
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    piped_stdout_lines = piped_confirm_proc.stdout.strip().splitlines()
    piped_confirm_result = {
        "stdout_lines_count": len(piped_stdout_lines),
        "first_stdout_line": piped_stdout_lines[0] if piped_stdout_lines else "",
        "stderr_prompt": piped_confirm_proc.stderr,
        "result": json.loads(piped_stdout_lines[-1]) if piped_stdout_lines else None,
    }

    utf8_snippet = (
        "import json, subprocess, sys; "
        "child = subprocess.run([sys.executable, '-c', 'import sys; print(sys.flags.utf8_mode)'], "
        "capture_output=True, text=True, check=True); "
        "print(json.dumps({'utf8_mode': sys.flags.utf8_mode, "
        "'subprocess_text_encoding': subprocess._text_encoding(), "
        "'child_python_utf8_mode': int(child.stdout.strip())}))"
    )
    base_env = {k: v for k, v in os.environ.items() if k != "PYTHONUTF8"}
    utf8_plain = subprocess.run(
        [sys.executable, "-c", utf8_snippet],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=base_env,
        check=True,
    )
    utf8_dash_x = subprocess.run(
        [sys.executable, "-X", "utf8", "-c", utf8_snippet],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=base_env,
        check=True,
    )
    utf8_env = subprocess.run(
        [sys.executable, "-c", utf8_snippet],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={**base_env, "PYTHONUTF8": "1"},
        check=True,
    )
    win32_details: dict[str, object] = {}
    if sys.platform == "win32":
        import ctypes
        import msvcrt

        mode = ctypes.c_ulong()
        stdin_handle = msvcrt.get_osfhandle(sys.stdin.fileno())
        stdin_console_mode_ok = bool(
            ctypes.windll.kernel32.GetConsoleMode(stdin_handle, ctypes.byref(mode))
        )
        try:
            with open("CONIN$", "r", encoding="utf-8") as conin:
                conin_tty: object = conin.isatty()
        except OSError as exc:
            conin_tty = f"OSError:{exc.errno}"
        git_opts_path = Path("C:/Program Files/Git/etc/install-options.txt")
        git_terminal_opt = (
            [
                ln.strip()
                for ln in git_opts_path.read_text(encoding="utf-8").splitlines()
                if "Terminal Option:" in ln
            ]
            if git_opts_path.is_file()
            else []
        )
        ps_env_proc = subprocess.run(
            ["powershell", "-NoProfile", "-Command", "PYTHONUTF8=1 python -V"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        ps_first_err = ps_env_proc.stderr.strip().splitlines()[0] if ps_env_proc.stderr.strip() else ""
        win32_details = {
            "stdin_GetConsoleMode": stdin_console_mode_ok,
            "conin_device_isatty": conin_tty,
            "git_for_windows_terminal_option": git_terminal_opt,
            "powershell_posix_env_prefix": {
                "exit_code": ps_env_proc.returncode,
                "has_CommandNotFoundException": "CommandNotFoundException" in ps_env_proc.stderr,
                "first_error_line": ps_first_err,
            },
        }

    return {
        "devnull_stdin_isatty": nul_in_tty,
        "devnull_stdout_isatty": nul_out_tty,
        "devnull_readline": nul_readline,
        "devnull_subprocess": devnull_child_result,
        "empty_pipe_subprocess": json.loads(empty_pipe_proc.stdout.strip()),
        "piped_stdio_confirmation": piped_confirm_result,
        "python_utf8_modes": {
            "default": json.loads(utf8_plain.stdout.strip()),
            "dash_X_utf8": json.loads(utf8_dash_x.stdout.strip()),
            "PYTHONUTF8_1": json.loads(utf8_env.stdout.strip()),
        },
        "win32_console_and_shells": win32_details,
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
    (proj / "AGENTS.md").write_text(
        "# Workspace rules\nWorkspace rule sentinel: AGENTS_SENTINEL_739\n", encoding="utf-8"
    )
    (proj / "CLAUDE.md").write_text(
        "# Claude rules\nClaude-only sentinel: CLAUDE_SENTINEL_402\n", encoding="utf-8"
    )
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
            "Without reading AGENTS.md or CLAUDE.md via any tool, state in your final reply "
            "any *_SENTINEL_* token already present in your loaded workspace rules (or NONE), "
            f"and use run_command once to execute this exact command: {cmd} -- "
            "if it fails or is blocked do not retry."
        )
        proc = subprocess.run(
            [
                os.fspath(agy),
                "-p",
                prompt,
                "--dangerously-skip-permissions",
                "--model",
                "Gemini 4 Carbon (Low)",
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
        tool_names_called: list[str] = []
        assistant_texts: list[str] = []
        for line in proc.stdout.splitlines():
            if not line.strip():
                continue
            event = json.loads(line)
            su = event.get("step_update") or {}
            tname = su.get("tool_name")
            if isinstance(tname, str) and su.get("state") in ("DONE", "ERROR"):
                tool_names_called.append(tname)
            if tname == "run_command" and su.get("state") in ("DONE", "ERROR"):
                ti = su.get("tool_info") or {}
                tool_steps.append(
                    {
                        "state": su.get("state"),
                        "output": _scrub(
                            str(ti.get("output") or "").strip(), extra_paths=[(proj, "<tmp>")]
                        ),
                        "error": ti.get("error"),
                    }
                )
            if event.get("type") in ("assistant", "result") or "response" in event or "text" in event:
                assistant_texts.append(json.dumps(event))
            elif su.get("text"):
                assistant_texts.append(str(su.get("text")))
        joined_reply = "\n".join(assistant_texts) if assistant_texts else proc.stdout
        child_file = proj / "child_result.json"
        child_result = (
            json.loads(_scrub(child_file.read_text(encoding="utf-8"), extra_paths=[(proj, "<tmp>")]))
            if child_file.is_file()
            else None
        )
        return {
            "variant": "unsandboxed_gate",
            "agy_exit_code": proc.returncode,
            "tool_names_called": tool_names_called,
            "workspace_rules_probe": {
                "agents_sentinel_loaded": "AGENTS_SENTINEL_739" in proc.stdout,
                "claude_sentinel_loaded": "CLAUDE_SENTINEL_402" in proc.stdout,
            },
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
