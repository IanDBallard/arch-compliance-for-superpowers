# Workflow-Generic Harness Setup and Antigravity Support Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ship native Google Antigravity plugin packaging, `< 24,000`-byte skill bodies, flushed-stdout typed confirmation in `acf-allow` outside Claude Code, and workflow-generic `AGENTS.md` + `## Local verification` setup wiring across Claude Code, Antigravity, and generic Agent-Skills harnesses at release `0.3.6`.

**Architecture:** Keep ACF's core runtime and `config/architecture/` host declarations harness-neutral with zero Antigravity lifecycle hooks. Add `plugins/arch-compliance/.antigravity-plugin/plugin.json` alongside `.claude-plugin/plugin.json`, extract companion `reference.md` files for the two oversized skills (keeping `## When NOT to use` inside `post-merge-housekeeping/SKILL.md`), add `_read_confirmation` (`sys.stdout.flush()` + `stderr` prompt + `sys.stdin.readline().strip()`) to `acf.cli_allow` outside `CLAUDE_CODE_CHILD_SESSION == "1"`, share `acf.approval.APPROVAL_CHANNEL_TEXT` between `approval.py` and `posttooluse_gate.py`, move this repository's session rules to root `AGENTS.md` (with `CLAUDE.md` importing `@AGENTS.md`), and update `/acf-approve`, `/acf-setup`, `ARCHITECTURE.md`, `README.md`, `SECURITY.md`, and `docs/guides/SUPERPOWERS_COMPLEMENT.md`.

**Tech Stack:** Python 3.11+ (`tomllib`, `pytest`, `pyyaml`), Markdown / Agent Skills (`SKILL.md`), Antigravity plugin schema v1 (`agy plugin validate`, `agy plugin install`), POSIX `sh` / PowerShell.

**Merged:** PR #72, commit 99cabce, 2026-12-01, tag 0.3.6.

**Spec:** `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md` (`Approved (v4)`, `CLEARED_WITH_ABSORPTIONS` at `5582c7e6580f75c97027779b4c5ad777a9f0c727`).

## Global Constraints

- Version bump from `"0.3.5"` to `"0.3.6"` across `pyproject.toml:3`, `plugins/arch-compliance/.claude-plugin/plugin.json:3`, and `plugins/arch-compliance/.antigravity-plugin/plugin.json:5`; parity test compares files without hardcoding `"0.3.6"`.
- No `plugins/arch-compliance/hooks.json`, no `plugins/arch-compliance/plugin.json`, and no `plugins/arch-compliance/rules/AGENTS.md` may exist.
- Every shipped `plugins/arch-compliance/skills/*/SKILL.md` Markdown body (after the closing `---` frontmatter line) must be `< 24_000` UTF-8 bytes under CRLF line endings.
- `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md` must keep `## When NOT to use` (`:493-501`) inside `SKILL.md`, and all extracted `reference.md` files must be covered by `test_adr_skill_prose.py` (`plugin.gate-prose-names-no-host`).
- `plugins/arch-compliance/hooks/approval_prompt.py` must import stdlib + `acf.repo` only.
- All persisted paths use `.as_posix()`; all `subprocess.run(..., text=True)` calls declare `encoding="utf-8"`; fail loud with no shims or silent fallbacks.
- Preserve existing `permissions.ask` tokens in `acf-setup/SKILL.md:25` (`test_approval_prompt.py:174-200`) and the guarded POSIX `sh` pre-push snippet (`tests/test_acf_setup_wiring.py`).

## Review Focus

1. **Piped `stdout` block-buffering before `stderr` prompt (`MinTTY` / pipes):** Without `sys.stdout.flush()` inside `_read_confirmation`, `describe_approval` printed to block-buffered piped `stdout` stays invisible until after the user answers the `stderr` prompt — pinned in Task 2 (`test_outside_claude_requires_matching_stdin_confirmation` and `test_subprocess_devnull_and_empty_pipe_refuse`).
2. **Windows `NUL` (`os.devnull`) `isatty() == True` trap and empty-pipe EOF:** A subprocess with `stdin=DEVNULL, stdout=DEVNULL` or `input=""` outside `CLAUDE_CODE_CHILD_SESSION` must exit `1` without creating `~/.acf/approvals.json` — pinned in Task 2 (`test_subprocess_devnull_and_empty_pipe_refuse`).
3. **Claude Code child-session path must never read `stdin`:** Under `CLAUDE_CODE_CHILD_SESSION == "1"`, `--fingerprint <hex>` and `--revoke` must never call `_read_confirmation` — pinned in Task 2 (widened `test_child_session_requires_fingerprint` and `test_child_session_revoke_without_fingerprint`).
4. **CRLF line-ending expansion pushing a `SKILL.md` over `24,000` bytes on Windows `core.autocrlf=true`:** Checking LF length alone misses CRLF growth, especially on `acf-setup/SKILL.md` after Step 6c/7/8 additions and `post-merge-housekeeping/SKILL.md` — pinned in Task 3 (`test_every_skill_has_valid_yaml_frontmatter_and_bounded_body`) and re-checked after Task 4.
5. **Manifest schema key drift or accidental stray root `hooks.json`/`plugin.json`/`rules/AGENTS.md`:** Extra keys fail Antigravity's `additionalProperties: false` schema and stray `hooks.json` activates fail-open hooks — pinned in Task 1 (`test_antigravity_plugin.py`) and verified by `agy plugin validate` in Task 6.

---

### Task 1: Antigravity Plugin Manifest, Version Bump (`0.3.6`), and Parity Tests

**Files:**
- Create: `plugins/arch-compliance/.antigravity-plugin/plugin.json`
- Modify: `pyproject.toml:3`
- Modify: `plugins/arch-compliance/.claude-plugin/plugin.json:3-4`
- Create: `plugins/arch-compliance/tests/test_antigravity_plugin.py`

**Interfaces:**
- Produces: `plugins/arch-compliance/.antigravity-plugin/plugin.json` (`version: "0.3.6"`), `pyproject.toml` (`version = "0.3.6"`), `plugins/arch-compliance/.claude-plugin/plugin.json` (`version: "0.3.6"`), and `test_antigravity_plugin.py` pinning schema keys, absent stray files, and file-to-file parity.

- [x] **Step 1: Write the failing test in `plugins/arch-compliance/tests/test_antigravity_plugin.py`**

```python
from __future__ import annotations

import json
import re
import tomllib
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
PLUGIN_ROOT = REPO_ROOT / "plugins" / "arch-compliance"
CLAUDE_MANIFEST = PLUGIN_ROOT / ".claude-plugin" / "plugin.json"
AGY_MANIFEST = PLUGIN_ROOT / ".antigravity-plugin" / "plugin.json"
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

    assert pyproject_ver == claude["version"] == agy["version"]
    for field in ("name", "author", "homepage", "repository", "license"):
        assert claude[field] == agy[field], f"metadata mismatch on {field!r}"
```

- [x] **Step 2: Run test to verify it fails**

Run: `python -X utf8 -m pytest plugins/arch-compliance/tests/test_antigravity_plugin.py -v`
Expected: FAIL (`missing .../.antigravity-plugin/plugin.json`).

- [x] **Step 3: Create `plugins/arch-compliance/.antigravity-plugin/plugin.json` and update `pyproject.toml` + `.claude-plugin/plugin.json`**

Create `plugins/arch-compliance/.antigravity-plugin/plugin.json`:
```json
{
  "$schema": "https://antigravity.google/schemas/v1/plugin.json",
  "name": "arch-compliance",
  "displayName": "Architecture Compliance Framework",
  "version": "0.3.6",
  "description": "Architecture Compliance Framework companion for Superpowers: mandate registry, dual TS/Python gates, LLM judge, and audit.",
  "author": {
    "name": "IanDBallard"
  },
  "homepage": "https://github.com/IanDBallard/arch-compliance-for-superpowers",
  "repository": "https://github.com/IanDBallard/arch-compliance-for-superpowers",
  "license": "GPL-3.0-or-later"
}
```

Update `pyproject.toml:3`:
```toml
version = "0.3.6"
```

Update `plugins/arch-compliance/.claude-plugin/plugin.json:3-4`:
```json
  "version": "0.3.6",
  "description": "Architecture Compliance Framework companion for Superpowers.",
```

- [x] **Step 4: Run tests to verify they pass**

Run: `python -X utf8 -m pytest plugins/arch-compliance/tests/test_antigravity_plugin.py plugins/arch-compliance/tests/test_packaging.py -v`
Expected: PASS.

- [x] **Step 5: Commit**

```bash
git add pyproject.toml plugins/arch-compliance/.claude-plugin/plugin.json plugins/arch-compliance/.antigravity-plugin/plugin.json plugins/arch-compliance/tests/test_antigravity_plugin.py
git commit -m "feat(plugin): add Antigravity v1 manifest, bump to 0.3.6, and pin parity"
```

---

### Task 2: `acf-allow` Flushed-Stdout Confirmation, `APPROVAL_CHANNEL_TEXT`, and Hook Alignment

**Files:**
- Modify: `plugins/arch-compliance/python/acf/cli_allow.py:1-112`
- Modify: `plugins/arch-compliance/python/acf/approval.py:84-88,189-197`
- Modify: `plugins/arch-compliance/hooks/posttooluse_gate.py:135,157-162`
- Modify: `plugins/arch-compliance/hooks/approval_prompt.py:4-5`
- Modify: `plugins/arch-compliance/tests/conftest.py:10-19`
- Modify: `plugins/arch-compliance/tests/test_cli_allow.py:22,184-205`
- Modify: `plugins/arch-compliance/tests/test_hooks.py:545-561`

**Interfaces:**
- Produces:
  - `acf.cli_allow._read_confirmation(expected: str, prompt: str) -> bool` (flushes `sys.stdout`, prints `prompt` to `sys.stderr` with `flush=True`, returns `sys.stdin.readline().strip() == expected`)
  - `acf.cli_allow._revoke(repo: Path, *, require_confirm: bool = True) -> int`
  - `acf.approval.APPROVAL_CHANNEL_TEXT = "at a permission prompt the user answers or in the user's own terminal"`

- [x] **Step 1: Add the failing tests in `test_cli_allow.py` and `test_hooks.py`, and patch `conftest.py`**

In `plugins/arch-compliance/tests/conftest.py:10-19`, add `monkeypatch.setattr("acf.cli_allow._read_confirmation", lambda expected, prompt: True)` after `monkeypatch.delenv("CLAUDE_CODE_CHILD_SESSION", raising=False)` (note: this line takes effect once `_read_confirmation` exists in Step 3; write the new tests first).

In `plugins/arch-compliance/tests/test_cli_allow.py`:
- Import `io`, `os`, `subprocess`, `sys` and `import acf.cli_allow as cli_allow` at top; bind `_REAL_READ_CONFIRMATION = cli_allow._read_confirmation` at module import time (after Step 3 adds `_read_confirmation`, or via `getattr(cli_allow, "_read_confirmation", None)` initially then direct attribute).
- In `test_child_session_requires_fingerprint` (`:184-194`) and `test_child_session_revoke_without_fingerprint` (`:196-204`), add:
```python
    monkeypatch.setattr(
        "acf.cli_allow._read_confirmation",
        lambda expected, prompt: (_ for _ in ()).throw(AssertionError("unexpected stdin prompt")),
    )
```
  before the `CLAUDE_CODE_CHILD_SESSION == "1"` `main(...)` calls.
- Add `test_outside_claude_requires_matching_stdin_confirmation`:
```python
def test_outside_claude_requires_matching_stdin_confirmation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    repo = _repo(tmp_path, [_host("host-a")])
    fp = _current(repo)
    monkeypatch.setattr("acf.cli_allow._read_confirmation", _REAL_READ_CONFIRMATION)

    flushed: list[bool] = []
    real_flush = sys.stdout.flush

    def _track_flush() -> None:
        flushed.append(True)
        real_flush()

    monkeypatch.setattr(sys.stdout, "flush", _track_flush)

    monkeypatch.setattr(sys, "stdin", io.StringIO(""))
    assert main(["--repo", str(repo), "--fingerprint", fp]) == 1
    assert _store_bytes() is None
    assert fp[:8] in capsys.readouterr().err
    assert flushed

    monkeypatch.setattr(sys, "stdin", io.StringIO("wrong\n"))
    assert main(["--repo", str(repo), "--fingerprint", fp]) == 1
    assert _store_bytes() is None

    monkeypatch.setattr(sys, "stdin", io.StringIO(f"{fp[:8]}\n"))
    assert main(["--repo", str(repo), "--fingerprint", fp]) == 0
    assert fp[:8] in capsys.readouterr().err
    approved_bytes = _store_bytes()
    assert approved_bytes is not None

    monkeypatch.setattr(sys, "stdin", io.StringIO(""))
    assert main(["--repo", str(repo), "--revoke"]) == 1
    assert _store_bytes() == approved_bytes

    monkeypatch.setattr(sys, "stdin", io.StringIO("revoke\n"))
    assert main(["--repo", str(repo), "--revoke"]) == 0
    assert repo_key(repo).key not in read_store(store_path()).repos
```
- Add `test_subprocess_devnull_and_empty_pipe_refuse`:
```python
def test_subprocess_devnull_and_empty_pipe_refuse(tmp_path: Path) -> None:
    repo = _repo(tmp_path, [_host("host-a")])
    fp = _current(repo)
    py_dir = Path(__file__).resolve().parents[1] / "python"
    env = {k: v for k, v in os.environ.items() if k != "CLAUDE_CODE_CHILD_SESSION"}
    env["PYTHONPATH"] = py_dir.as_posix()
    cmd = [sys.executable, "-m", "acf.cli_allow", "--repo", str(repo), "--fingerprint", fp]

    devnull_proc = subprocess.run(
        cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
        env=env, text=True, encoding="utf-8", check=False,
    )
    assert devnull_proc.returncode == 1
    assert _store_bytes() is None

    empty_proc = subprocess.run(
        cmd, input="", capture_output=True, env=env, text=True, encoding="utf-8", check=False,
    )
    assert empty_proc.returncode == 1
    assert _store_bytes() is None

    ok_proc = subprocess.run(
        cmd, input=f"{fp[:8]}\n", capture_output=True, env=env, text=True, encoding="utf-8", check=False,
    )
    assert ok_proc.returncode == 0
    assert "Approving these host detector rows:" in ok_proc.stdout
    assert fp[:8] in ok_proc.stderr
    assert repo_key(repo).key in read_store(store_path()).repos
```

In `plugins/arch-compliance/tests/test_hooks.py:545-561` (`test_gate_unapproved_hook_skips_host_rows_with_notice`):
- Import `APPROVAL_CHANNEL_TEXT` from `acf.approval` and assert `APPROVAL_CHANNEL_TEXT in context` and `APPROVAL_CHANNEL_TEXT in out["systemMessage"]`.

- [x] **Step 2: Run tests to verify they fail**

Run: `python -X utf8 -m pytest plugins/arch-compliance/tests/test_cli_allow.py plugins/arch-compliance/tests/test_hooks.py -k "outside_claude or subprocess_devnull or unapproved_hook" -v`
Expected: FAIL (`ImportError: cannot import name 'APPROVAL_CHANNEL_TEXT'` / `AttributeError: module 'acf.cli_allow' has no attribute '_read_confirmation'`).

- [x] **Step 3: Implement `_read_confirmation`, `APPROVAL_CHANNEL_TEXT`, and hook updates**

In `plugins/arch-compliance/python/acf/cli_allow.py`:
- Update docstring (`:1-7`) to state both approval channels (Claude Code permission prompt behind `approval_prompt.py`, or user's own terminal with flushed-stdout typed confirmation on `sys.stdin`).
- Add `_read_confirmation`:
```python
def _read_confirmation(expected: str, prompt: str) -> bool:
    sys.stdout.flush()
    print(prompt, end="", file=sys.stderr, flush=True)
    return sys.stdin.readline().strip() == expected
```
- In `main`: bind `in_claude_child = os.environ.get("CLAUDE_CODE_CHILD_SESSION") == "1"`; pass `require_confirm=not in_claude_child` to `_revoke(repo, require_confirm=not in_claude_child)`; after printing `describe_approval(repo, rows, digests)`, compute `key = repo_key(repo)` and check:
```python
        if not in_claude_child and not _read_confirmation(
            current[:8], f"Type {current[:8]} to approve {key.key}: "
        ):
            print("acf: confirmation did not match; nothing approved", file=sys.stderr)
            return 1
```
  before `write_approval(repo, registry, digests=digests)`.
- In `_revoke(repo: Path, *, require_confirm: bool = True) -> int`: after checking `if key not in read_store(store).repos:`, check:
```python
    if require_confirm and not _read_confirmation(
        "revoke", f"Type revoke to remove the approval for {key}: "
    ):
        print("acf: confirmation did not match; approval not removed", file=sys.stderr)
        return 1
```
  before `write_approval(..., revoke=True)`.

In `plugins/arch-compliance/python/acf/approval.py`:
- Add `APPROVAL_CHANNEL_TEXT = "at a permission prompt the user answers or in the user's own terminal"` below `HELPER_LIMIT` (`:84-88`).
- Interpolate `{APPROVAL_CHANNEL_TEXT}` in `require_approval` (`:190-196`).

In `plugins/arch-compliance/hooks/posttooluse_gate.py`:
- Import `APPROVAL_CHANNEL_TEXT` at `:135` and interpolate `{APPROVAL_CHANNEL_TEXT}` in `notice` at `:158-161`.

In `plugins/arch-compliance/hooks/approval_prompt.py:4-5`:
- Update docstring sentence to:
  `In Claude Code, an agent may start ``acf-allow`` and only the user's answer at the permission prompt lets it run (outside Claude Code, ``acf-allow`` requires a typed confirmation token on ``stdin``).`

- [x] **Step 4: Run tests to verify they pass**

Run: `python -X utf8 -m pytest plugins/arch-compliance/tests/test_cli_allow.py plugins/arch-compliance/tests/test_cli_approval_status.py plugins/arch-compliance/tests/test_approval.py plugins/arch-compliance/tests/test_approval_prompt.py plugins/arch-compliance/tests/test_hooks.py plugins/arch-compliance/tests/test_diff_cli.py -v`
Expected: ALL PASS.

- [x] **Step 5: Commit**

```bash
git add plugins/arch-compliance/python/acf/cli_allow.py plugins/arch-compliance/python/acf/approval.py plugins/arch-compliance/hooks/posttooluse_gate.py plugins/arch-compliance/hooks/approval_prompt.py plugins/arch-compliance/tests/conftest.py plugins/arch-compliance/tests/test_cli_allow.py plugins/arch-compliance/tests/test_hooks.py
git commit -m "fix(approval): require flushed-stdout stdin confirmation outside Claude Code"
```

---

### Task 3: Skill Reference Splits (`< 24,000` CRLF Bytes) and Skill Invariant / Prose Tests

**Files:**
- Create: `plugins/arch-compliance/skills/adversarial-design-review/reference.md`
- Modify: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:327-360,474-488`
- Create: `plugins/arch-compliance/skills/post-merge-housekeeping/reference.md`
- Modify: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:34,36-51,377-396,466-492`
- Modify: `plugins/arch-compliance/tests/test_adr_skill_invariants.py:17-50,79`
- Modify: `plugins/arch-compliance/tests/test_adr_skill_prose.py:16-22,63`
- Modify: `plugins/arch-compliance/tests/test_adr_ledger.py:137-138`

**Interfaces:**
- Produces: `adversarial-design-review/reference.md`, `post-merge-housekeeping/reference.md`, bounded `< 24,000` CRLF-byte `SKILL.md` bodies across all 7 skills (with `## When NOT to use` retained in `post-merge-housekeeping/SKILL.md` and verification-pass at `adversarial-design-review/SKILL.md:410-420`), pinned by `test_adr_skill_invariants.py` and `test_adr_skill_prose.py`.

- [x] **Step 1: Widen `test_adr_skill_invariants.py` and `test_adr_skill_prose.py` (failing tests first)**

In `plugins/arch-compliance/tests/test_adr_skill_invariants.py`:
- Import `yaml`.
- Add `"reference.md"` to `EXPECTED_GATE_FILES` (`:17-24`) and rename `test_gate_file_set_is_exactly_the_expected_six` (`:79`) to `test_gate_file_set_matches_expected`.
- Replace `test_both_skills_have_frontmatter_with_a_name_and_description` (`:44-50`) with `test_every_skill_has_valid_yaml_frontmatter_and_bounded_body`:
```python
def test_every_skill_has_valid_yaml_frontmatter_and_bounded_body() -> None:
    skill_dirs = [d for d in sorted(SKILLS.iterdir()) if d.is_dir()]
    assert skill_dirs
    for root in skill_dirs:
        text = (root / "SKILL.md").read_text(encoding="utf-8")
        assert text.startswith("---\n"), f"{root.name}/SKILL.md missing frontmatter"
        end_idx = text.index("\n---", 4)
        fm = yaml.safe_load(text[4:end_idx])
        assert isinstance(fm, dict)
        assert fm.get("name") == root.name
        assert isinstance(fm.get("description"), str) and fm["description"].strip()
        md_body = text[text.index("\n", end_idx + 4) + 1 :]
        crlf_bytes = len(md_body.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8"))
        assert crlf_bytes < 24_000, f"{root.name}/SKILL.md body is {crlf_bytes} CRLF bytes (>= 24000)"
```

In `plugins/arch-compliance/tests/test_adr_skill_prose.py:16-22,63`:
- Append `GATE / "reference.md"` and `HOUSEKEEPING / "reference.md"` to `FILES`, and rename `test_the_seven_files_moved` (`:63`) to `test_the_gated_prose_files_exist`.

- [x] **Step 2: Run tests to verify they fail**

Run: `python -X utf8 -m pytest plugins/arch-compliance/tests/test_adr_skill_invariants.py plugins/arch-compliance/tests/test_adr_skill_prose.py -v`
Expected: FAIL (`adversarial-design-review/SKILL.md body is 25905 CRLF bytes`, `post-merge-housekeeping/SKILL.md body is 28552 CRLF bytes`, missing `reference.md`).

- [x] **Step 3: Perform the exact skill splits and update `test_adr_ledger.py:137-138`**

- `plugins/arch-compliance/skills/adversarial-design-review/`:
  - Move `SKILL.md:327-360` (preserving blank line `:361`) and `:474-488` into `reference.md`.
  - Replace `:327-360` with `Read \`reference.md\` for the pinned predictor definitions.` and `:474-488` with `## Failure modes\n\nRead \`reference.md\` for the controller failure-modes summary table.`.
  - Verify `**A verification pass writes no ledger record.**` lands at lines `410-420`.
- `plugins/arch-compliance/skills/post-merge-housekeeping/`:
  - Update `:34` `"named below"` -> ``"named in `reference.md`"``.
  - Move `:36-51`, `:377-396`, and `:466-492` into `reference.md` (keeping `## When NOT to use` `:493-501` inside `SKILL.md`).
  - Replace `:36-51` with `Read \`reference.md\` for the per-declaration owner table.`; `:377-396` with bare pointer `Read \`reference.md\` for single-source \`dispatch_commit_sha\` and counter-provenance rules.`; and `:466-492` with `## Rationalizations and Red Flags\n\nRead \`reference.md\` for rationalizations and red flags.\n` immediately before `## When NOT to use`.
- `plugins/arch-compliance/tests/test_adr_ledger.py:137-138`: update `(SKILL.md)` to `(reference.md)`.

- [x] **Step 4: Run tests to verify they pass**

Run: `python -X utf8 -m pytest plugins/arch-compliance/tests/test_adr_skill_invariants.py plugins/arch-compliance/tests/test_adr_skill_prose.py plugins/arch-compliance/tests/test_adr_ledger.py -v`
Expected: ALL PASS.

- [x] **Step 5: Commit**

```bash
git add plugins/arch-compliance/skills/adversarial-design-review/ plugins/arch-compliance/skills/post-merge-housekeeping/ plugins/arch-compliance/tests/test_adr_skill_invariants.py plugins/arch-compliance/tests/test_adr_skill_prose.py plugins/arch-compliance/tests/test_adr_ledger.py
git commit -m "refactor(skills): split oversized SKILL.md reference tables under 24KB CRLF"
```

---

### Task 4: `/acf-approve` Two-Channel Flow and `/acf-setup` Cross-Harness Wiring

**Files:**
- Modify: `plugins/arch-compliance/skills/acf-approve/SKILL.md:6-35`
- Modify: `plugins/arch-compliance/skills/acf-setup/SKILL.md:10-42,68-91,143-272,301-310`

**Interfaces:**
- Consumes: `acf-allow` confirmation behavior from Task 2; `< 24,000` CRLF byte guard from Task 3.
- Produces: Cross-harness `/acf-approve` (Claude permission prompt vs unhooked terminal typed-confirmation instructions) and `/acf-setup` (Steps 1, 2, 4, new 6c `<host>/AGENTS.md` pointer, Step 7 Antigravity/sandbox note, Step 8 `## Local verification` in `<host>/config/architecture/ARCHITECTURE.md`), while preserving the five `permissions.ask` tokens (`:25`) and POSIX `sh` pre-push snippet (`:250-259`).

- [x] **Step 1: Update `plugins/arch-compliance/skills/acf-approve/SKILL.md`**

Apply §5.3 edits:
- Update heading (`:6`) and intro (`:8`) to state both channels (Claude Code permission prompt, or running `acf-allow --fingerprint <hex>` and typing `<hex[:8]>` in the user's own terminal).
- Split step 4 (`:21`) and update step 5 (`:22-29`):
  - **Claude Code** (`PreToolUse` `approval_prompt.py` active): run `acf-allow --fingerprint <hex>` once; if denied/refused/blocked, stop and tell the user they can approve later at their own terminal with `acf-allow --fingerprint <hex>` and typing `<hex[:8]>`.
  - **Antigravity and other harnesses without the `PreToolUse` approval hook**: never run `acf-allow`, never pipe input to it, never set `CLAUDE_CODE_CHILD_SESSION`; print `acf-allow --fingerprint <hex>` (plus `--repo <path>` when needed) and tell the user to run it in their own terminal and type `<hex[:8]>`, then stop.
- Update Notes (`:33`) for `acf-allow --revoke` (permission prompt in Claude Code; prompts for `revoke` on `stdin` outside Claude Code).

- [x] **Step 2: Update `plugins/arch-compliance/skills/acf-setup/SKILL.md`**

Apply §5.4's five targeted updates while keeping total body `< 24,000` CRLF bytes:
1. **Prerequisite & Step 1 (`:10`, `:16`, `:30-36`)**: Name Superpowers install across Claude Code, Antigravity (`superpowers@antigravity-plugins-partners` / `agy plugin install https://github.com/obra/superpowers`), and generic Agent-Skills harnesses; warn never to run `agy plugin import` on `arch-compliance`.
2. **Step 2 (`:38-42`)**: Resolve host root (`${CLAUDE_PROJECT_DIR}` else active workspace / `git rev-parse --show-toplevel` / `pwd`) and `<plugin_root>` (`${CLAUDE_PLUGIN_ROOT}` else directory containing `profiles/react-app/` and `profiles/python-service/`, e.g. `~/.gemini/config/plugins/arch-compliance`, `.agents/plugins/arch-compliance`, or `<acf-checkout>/plugins/arch-compliance`).
3. **Step 4 (`:68-91`)**: For TypeScript hosts, run `npm ci --prefix "<acf-checkout>/plugins/arch-compliance/detectors/typescript"`; in Claude Code when `${CLAUDE_PLUGIN_ROOT}` names a separate cached copy, also run `npm ci --prefix "${CLAUDE_PLUGIN_ROOT}/detectors/typescript"`.
4. **New Step 6c (after Step 6b `review.yml`; added to Checklist and Done summary)**: Ask before modifying existing `<host>/AGENTS.md`; otherwise write the three pointer bullets (host doctrine wins; pass mandates in subagent briefs without `SubagentStart`; confirm `git status --porcelain` is empty and run `## Local verification` in `config/architecture/ARCHITECTURE.md` without `PostToolUse`). Offer `@AGENTS.md` in `<host>/CLAUDE.md` on confirmation, noting subdirectory / nested `.worktrees/<branch>` external-import prompts.
5. **Step 7 & Step 8**: Keep `.acf/enabled` scoped to Claude hooks and preserve the five `permissions.ask` tokens + POSIX `sh` pre-push snippet; add `### Antigravity and hookless harnesses` (including terminal sandbox note); in Step 8, after the CLI probe (`:216`) confirms active sites, offer (on confirmation) to write `## Local verification` into `<host>/config/architecture/ARCHITECTURE.md` for confirmed active site(s) only (omitting `--trusted-checkout`, never emitting `--call-site precommit` on `[ci]`-only hosts), noting `--mode worktree`/`--mode staged` and `python -X utf8` vs `PYTHONUTF8=1` for child Python detectors.
- Note the new line number of the by-eye anchor check in Step 6 (formerly `:137`) for Task 6 (`ARCHITECTURE.md:311`).

- [x] **Step 3: Verify tests and byte bound pass**

Run: `python -X utf8 -m pytest plugins/arch-compliance/tests/test_adr_skill_invariants.py plugins/arch-compliance/tests/test_approval_prompt.py tests/test_acf_setup_wiring.py -v`
Expected: ALL PASS (including `acf-setup/SKILL.md` `< 24,000` CRLF bytes).

- [x] **Step 4: Commit**

```bash
git add plugins/arch-compliance/skills/acf-approve/SKILL.md plugins/arch-compliance/skills/acf-setup/SKILL.md
git commit -m "feat(skills): make acf-approve and acf-setup cross-harness"
```

---

### Task 5: Root `AGENTS.md`, `CLAUDE.md` Import, `check_installed_skills.py`, and Self-Host Test

**Files:**
- Create: `AGENTS.md`
- Modify: `CLAUDE.md:1-40`
- Modify: `scripts/check_installed_skills.py:5-10`
- Modify: `tests/test_self_host.py`

**Interfaces:**
- Produces: Root `AGENTS.md` (canonical session-process rules), one-line `CLAUDE.md` (`@AGENTS.md`), updated `scripts/check_installed_skills.py` docstring, and `test_agents_md_and_claude_md_single_source` in `tests/test_self_host.py`.

- [x] **Step 1: Add the failing test in `tests/test_self_host.py`**

```python
def test_agents_md_and_claude_md_single_source() -> None:
    agents_md = REPO_ROOT / "AGENTS.md"
    claude_md = REPO_ROOT / "CLAUDE.md"
    assert agents_md.is_file(), "root AGENTS.md missing"
    text = agents_md.read_text(encoding="utf-8")
    for needle in (
        ARCH_REL.as_posix(),
        MANDATES_REL.as_posix(),
        "docs/design/",
        "docs/plans/",
        "/arch-compliance:adversarial-design-review",
        "scripts/check_installed_skills.py",
        "python -X utf8 -m acf.cli_check_diff --repo . --base origin/main",
    ):
        assert needle in text, f"AGENTS.md missing {needle!r}"
    assert claude_md.read_text(encoding="utf-8").strip() == "@AGENTS.md"
```

- [x] **Step 2: Run test to verify it fails**

Run: `python -X utf8 -m pytest tests/test_self_host.py::test_agents_md_and_claude_md_single_source -v`
Expected: FAIL (`root AGENTS.md missing`).

- [x] **Step 3: Create `AGENTS.md`, collapse `CLAUDE.md` to `@AGENTS.md`, and update `scripts/check_installed_skills.py:5-10`**

- Move `CLAUDE.md:1-40` into `AGENTS.md` with §5.2's four updates (keep namespaced `/arch-compliance:adversarial-design-review <spec>` and `arch-compliance:responding-to-adversarial-review`; point `<INSTALL_PATH>` to `config/architecture/ARCHITECTURE.md` `## Release discipline`; add hookless subagent mandate-propagation and clean-tree pre-completion `python -X utf8 -m acf.cli_check_diff` bullet; update `## Windows note` from `PYTHONUTF8=1` prefixing to `python -X utf8` with the child-Python `PYTHONUTF8=1` note).
- Replace `CLAUDE.md` with `@AGENTS.md\n`.
- Update `scripts/check_installed_skills.py:5-10` docstring to point to `config/architecture/ARCHITECTURE.md` `## Release discipline` for `<INSTALL_PATH>` resolution across Claude Code and Antigravity.

- [x] **Step 4: Run tests to verify they pass**

Run: `python -X utf8 -m pytest tests/test_self_host.py tests/test_check_installed_skills.py -v`
Expected: ALL PASS.

- [x] **Step 5: Commit**

```bash
git add AGENTS.md CLAUDE.md scripts/check_installed_skills.py tests/test_self_host.py
git commit -m "feat(self-host): move session rules to root AGENTS.md and import from CLAUDE.md"
```

---

### Task 6: Doctrine & Documentation Alignment and Full Acceptance Verification

**Files:**
- Modify: `config/architecture/ARCHITECTURE.md:3-15,180-193,239-255,288-333`
- Modify: `SECURITY.md:10`
- Modify: `README.md:3,9-25,32,56-65,81,106-115,116,166`
- Modify: `docs/guides/SUPERPOWERS_COMPLEMENT.md:3-46,63-90`

**Interfaces:**
- Consumes: Exact post-edit line numbers from Task 3 (`adversarial-design-review/SKILL.md:410-420`) and Task 4 (`acf-setup/SKILL.md` Step 6 by-eye anchor check line).
- Produces: Complete v0.3.6 doctrine and user documentation aligned across every surface in spec §5.5, plus full acceptance verification (§8).

- [x] **Step 1: Update `config/architecture/ARCHITECTURE.md`**

Apply all §5.5 table updates to `config/architecture/ARCHITECTURE.md`:
- `:3-15`: Add root `AGENTS.md` (`CLAUDE.md`) to governed surfaces; clarify `PostToolUse` is Claude Code while CI, pre-push, and CLI `acf-check-diff` run across harnesses.
- `:180-193` (`**Trust boundary.**`): Preserve `:180-185`, `:186-188`, and `:189-193`; replace `:185-186` with the normative two-channel statement keeping `"the user's answer is the approval"`, decoupling `approval_prompt.py` from `CLAUDE_CODE_CHILD_SESSION`, distinguishing shell vs file-tool needles, and recording unhooked-harness residuals.
- `:239-247` (`## Prose names no host`): Note `test_adr_skill_prose.py` covers both `reference.md` files.
- `:253-255` (`## Frozen ledger format`): Update `SKILL.md:443-452` -> `SKILL.md:410-420`.
- `:288-300` (`## Release discipline`): Add `.antigravity-plugin/plugin.json`, own the mutually exclusive `<INSTALL_PATH>` and linked-worktree rules, keep tag duty, update `"No row:"` line.
- `:302-333` (`## Single point of definition`): Update `:311` to the verified post-Task-4 line number of the by-eye anchor check in `acf-setup/SKILL.md`; update `:319-324` for Step 4's dual `npm ci` target; record all five intentional multi-surface copies from spec §5.5.

- [x] **Step 2: Update `SECURITY.md`, `README.md`, and `docs/guides/SUPERPOWERS_COMPLEMENT.md`**

Apply the exact §5.5 rows for `SECURITY.md:10`, `README.md` (generalized intro, `## Install (Antigravity)` with mutually exclusive `plugins.json` vs `agy plugin install` and no-`agy plugin import` warning, `## Install (Generic Agent-Skills harness)`, scope notes for `adversarial-design-review` / `architecture-review` / `post-merge-housekeeping`, `python -X utf8` + `PYTHONUTF8=1` note, `(in Claude Code)` hook scoping, and `### Upgrading to workflow-generic & Antigravity setup (v0.3.6)`), and `docs/guides/SUPERPOWERS_COMPLEMENT.md`.

- [x] **Step 3: Commit documentation updates**

```bash
git add config/architecture/ARCHITECTURE.md SECURITY.md README.md docs/guides/SUPERPOWERS_COMPLEMENT.md
git commit -m "docs: align ARCHITECTURE.md, README, SECURITY, and Superpowers guide for v0.3.6"
```

- [x] **Step 4: Run full §8 acceptance verification**

1. Full `pytest` suite (with POSIX `sh` on `PATH` on Windows):
   ```powershell
   $env:PATH = "C:\Program Files\Git\usr\bin;$env:PATH"
   python -X utf8 -m pytest -v
   ```
   Expected: ALL PASS.
2. Clean-tree diff gates (`git status --porcelain` empty):
   ```powershell
   git status --porcelain
   python -X utf8 -m acf.cli_check_diff --repo . --base origin/main --call-site precommit
   python -X utf8 -m acf.cli_check_diff --repo . --base origin/main --call-site ci
   ```
   Expected: `No findings.`, exit `0` on both.
3. Antigravity plugin validation:
   ```powershell
   & "$HOME\.gemini\bin\agy.exe" plugin validate ./plugins/arch-compliance --json
   ```
   Expected: exit `0`, `0` errors, `0` skill-body truncation warnings (`0` rules, `7` skills, `0` hooks).
4. Isolated `agy plugin install` + `scripts/check_installed_skills.py` byte-identity and 1-byte tamper check (exit `0` clean, exit `1` on 1-byte edit).
5. Verify `pyproject.toml:3`, `.claude-plugin/plugin.json:3`, and `.antigravity-plugin/plugin.json:5` all read `"0.3.6"`.
