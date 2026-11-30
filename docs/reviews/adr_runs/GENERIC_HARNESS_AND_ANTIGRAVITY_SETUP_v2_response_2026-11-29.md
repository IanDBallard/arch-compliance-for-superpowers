# Adversarial Design Review Response — `GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP` (`v2` → `v3`)

- **Spec:** `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md`
- **Reviewed commit:** `2ded815f1aedd3d27aa02d0aa883824a9345a5fe`
- **Run record:** `docs/reviews/adr_runs/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP_v2_2026-11-29.md`
- **Declared revision class:** `mechanism`

---

## Responses to `## Blocking reasons`

### `C6` (load-bearing premise — `UNPROVEN`)
- **Finding:** `antigravity_probe.py` wrote JSON to `stdout` under PowerShell redirection, leaving a UTF-8 BOM in `antigravity_probe.out` and confounding `invoking_process.stdout_tty`.
- **Classification:** `mechanism` (probe script changed to take `<output-path>` and write UTF-8 directly from inside Python with no stdout redirection).
- **Resolution in `v3`:** `antigravity_probe.py:471-501` writes UTF-8 JSON directly to `out_path` (`encoding="utf-8"`, zero BOM) with no shell redirection, recording unredirected `stdin_tty`, `stdout_tty`, `stderr_tty`, and `CLAUDE_CODE_CHILD_SESSION` in `antigravity_probe.out:4-11` (§0, §1.1 item 1).
- **Executed verification:**
  ```text
  $ python -X utf8 docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py "$HOME\.gemini\bin\agy.exe" docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out
  Wrote 6933 UTF-8 bytes (no BOM) to antigravity_probe.out

  $ python -c "from pathlib import Path; raw = Path('docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out').read_bytes(); print('BOM:', raw.startswith(b'\xef\xbb\xbf'), 'lines:', len(raw.splitlines())); print(raw.decode('utf-8').splitlines()[:11])"
  BOM: False lines: 210
  ['{', '  "agy_version": "1.5.20",', '  "platform": "win32",', '  "invoking_process": {', '    "ANTIGRAVITY_AGENT": "1",', '    "ANTIGRAVITY_LS_VERSION": "hub-2.35.0",', '    "CLAUDE_CODE_CHILD_SESSION": null,', '    "stdin_tty": false,', '    "stdout_tty": false,', '    "stderr_tty": false', '  },']
  ```

### `C7` (load-bearing premise — `UNPROVEN`)
- **Finding:** The probe covered one App process and one `agy -p` run, not persistent terminals, TUI, or IDE surfaces, and Windows `NUL` (`DEVNULL`) reports `isatty() == (True, True)`.
- **Classification:** `mechanism` (`_interactive_terminal()` / `isatty()` removed completely from the design; `v3` makes zero non-TTY claims across unprobed surfaces).
- **Resolution in `v3`:** Replaced `_interactive_terminal()` with `_read_confirmation(expected, prompt)` reading `sys.stdin.readline().strip() == expected` (`current[:8]` for approve, `"revoke"` for `--revoke`) whenever `CLAUDE_CODE_CHILD_SESSION != "1"` (§2.1 Option A vs rejected Option B, §3 Decision 4, §5.3), and dropped every cross-surface `isatty()` claim (§1.1 item 1, §4).
- **Executed verification:**
  ```text
  $ python -c "import json; from pathlib import Path; d = json.loads(Path('docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out').read_text(encoding='utf-8')); print(json.dumps(d['stdio_and_utf8'], indent=2))"
  {
    "devnull_stdin_isatty": true,
    "devnull_stdout_isatty": true,
    "devnull_readline": "",
    "devnull_subprocess": {
      "stdin_tty": true,
      "stdout_tty": true,
      "stdin_readline": ""
    },
    "python_dash_X_utf8": {
      "utf8_mode": 1,
      "encoding": "cp1252"
    }
  }
  ```

### `C8` (load-bearing premise — `REFUTED`)
- **Finding:** Gemini CLI runs shell commands under `node-pty` by default (`isatty() == True`), so an ordinary `acf-allow` command would pass `_interactive_terminal()`.
- **Classification:** `mechanism`.
- **Resolution in `v3`:** Dropped `_interactive_terminal()` (§2.1 Option B records `node-pty` as a rejection reason). Under `_read_confirmation`, `cli_allow` prints `describe_approval` and waits for the exact 8-character fingerprint prefix (`current[:8]`) or `"revoke"` on `sys.stdin`, so a single unconfirmed `acf-allow --fingerprint <hex>` call even inside a PTY does not write `~/.acf/approvals.json`, while §4 explicitly discloses that harnesses granting interactive/piped stdin to unhooked shell tools have a wider residual governed by harness command/file permissions.
- **Executed verification:**
  ```text
  $ python -c "import io; expected = 'deadbeef'; print('empty/unconfirmed:', io.StringIO('').readline().strip() == expected, 'matching prefix:', io.StringIO('deadbeef\n').readline().strip() == expected)"
  empty/unconfirmed: False matching prefix: True
  ```

### `C9` (load-bearing premise — `REFUTED`)
- **Finding:** `antigravity_probe.out` did not record `CLAUDE_CODE_CHILD_SESSION`, and `CLAUDE_CODE_CHILD_SESSION=1` is an inheritable environment variable (and set in Claude Code even when the plugin/hooks are disabled while `acf-allow` stays on `PATH`).
- **Classification:** `mechanism`.
- **Resolution in `v3`:** `antigravity_probe.py` and `antigravity_probe.out:7`, `:201` now record `"CLAUDE_CODE_CHILD_SESSION": null` explicitly; §4 (`Wider trust-boundary residual`) and §5.5 (`ARCHITECTURE.md` `**Trust boundary.**`) explicitly disclose that `CLAUDE_CODE_CHILD_SESSION=1` is an inheritable/prefixable environment variable and that processes inheriting/prefixing it or running in Claude Code with `arch-compliance` disabled reach that branch without `approval_prompt.py`.
- **Executed verification:**
  ```text
  $ python -c "import json; from pathlib import Path; d = json.loads(Path('docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out').read_text(encoding='utf-8')); print('App:', d['invoking_process']['CLAUDE_CODE_CHILD_SESSION'], 'CLI child:', d['cli_run']['child_result']['CLAUDE_CODE_CHILD_SESSION'])"
  App: None CLI child: None
  ```

### `C12` (load-bearing premise — `REFUTED`)
- **Finding:** Unhooked harnesses have a wider residual than `HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md:146-151` because no `PreToolUse` hook guards `approvals.json` or shell commands there.
- **Classification:** `mechanism` (supersession and trust-boundary contract rewritten).
- **Resolution in `v3`:** `Supersedes:` (bullet 2 under `HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md`), §4 (`Wider trust-boundary residual on unhooked harnesses`), and §5.5 (`ARCHITECTURE.md:180-193`) state outright that the unhooked residual is wider than Claude Code's: without `approval_prompt.py`, piped stdin, `CLAUDE_CODE_CHILD_SESSION=1` prefixing/inheritance, `write_approval` imports, and direct `~/.acf/approvals.json` edits are governed solely by the harness's command and file-write permissions.
- **Executed verification:**
  ```text
  $ python -c "from pathlib import Path; s = Path('docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md').read_text(encoding='utf-8'); assert 'This residual is wider than Claude Code' in s and 'matches the accepted residual' not in s; print('Wider residual stated explicitly; false equivalence removed.')"
  Wider residual stated explicitly; false equivalence removed.
  ```

### `C13` (load-bearing premise — `REFUTED`)
- **Finding:** `acf-check-diff` takes line numbers from the selected diff while reading file text from the working tree (`diff.py:95-122`, `cli_check_diff.py:148-153`), so mixed uncommitted + staged/committed edits can shift line numbers or skip working-tree-deleted files, and "inspecting" untracked files runs no detector.
- **Classification:** `mechanism`.
- **Resolution in `v3`:** §4, §5.2 item 3, §5.4 Step 6c & Step 8, §7 row 1, and §8 item 2 require a **clean working tree (`git status --porcelain` empty)** before claiming implementation or branch verification complete alongside `python -X utf8 -m acf.cli_check_diff --repo . --base origin/<default-branch> --call-site precommit` (making working-tree text identical to `HEAD` so none of cases `(a)-(d)` can occur), while scoping `--mode worktree` / `--mode staged` (after `git add -N` for new files) strictly to in-progress feedback with an explicit pointer to the working-tree line-shift/deletion caveats in `plugins/arch-compliance/skills/acf-setup/SKILL.md:266-267`.
- **Executed verification:**
  ```text
  $ python -X utf8 -m acf.cli_check_diff --repo . --base origin/main --call-site precommit ; echo "exit:$LASTEXITCODE"
  No findings.
  exit:0
  ```

### `C17` (load-bearing premise — `REFUTED`)
- **Finding:** Starting Claude Code in a subdirectory loads parent `CLAUDE.md`, where `@AGENTS.md` resolves outside the working directory and triggers Claude Code's one-time external-import approval prompt (`memory.md`).
- **Classification:** `precision` / contract clarification within a `mechanism` revision.
- **Resolution in `v3`:** Removed the false "without an external-import prompt" claim; §3 Decision 3, §5.4 Step 6c, and §7 row 4 document that starting Claude Code in a subdirectory triggers a one-time external-import approval prompt for parent `@AGENTS.md` (so sessions should start at the repository root or approve that prompt).
- **Executed verification:**
  ```text
  $ python -c "from pathlib import Path; s = Path('docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md').read_text(encoding='utf-8'); assert 'without an external-import prompt' not in s and 'one-time external-import' in s; print('Subdirectory @AGENTS.md external-import prompt documented.')"
  Subdirectory @AGENTS.md external-import prompt documented.
  ```

### `C18` (load-bearing premise — `REFUTED`), `C19` (load-bearing premise — `REFUTED`), and `C24` (load-bearing `root_cause` — `REFUTED`)
- **Finding:** `adversarial-design-review` (`:196-214`, `:460-461`) and `architecture-review` (`:185`) require synchronous dispatch return values, reviewer blindness, `Read`/`Grep`/`Glob` tool allowlists, and `auditor_model`, which Antigravity's asynchronous message-passing subagents do not expose; `subagents.md` / `hooks.md` did not state the `invoke_subagent` / `define_subagent` / `flash_lite` / `research`-no-shell details claimed in `v2`; and §1.1 overstated what blocked installing/running.
- **Classification:** `mechanism` (scope boundary redrawn per user-confirmed `A3`).
- **Resolution in `v3`:** Removed the unsupported `invoke_subagent` / `define_subagent` / `flash_lite` / `self`-auditor mapping claims. §1.1 item 5, §3 Decision 5, §4 (`adversarial-design-review and architecture-review remain Claude-shaped in this release`), §5.5 (`README.md` and `SUPERPOWERS_COMPLEMENT.md`), and §9 follow-up 1 explicitly scope cross-harness execution in v0.3.6 to `acf-setup`, `acf-mandate`, `acf-approve`, `post-merge-housekeeping` (inline or verified via `git status --porcelain`), `acf-check-diff`, `acf-check-llm`, `pre-push`, CI, and workspace `AGENTS.md`, while deferring Antigravity `agents/*.md` + async collection for `adversarial-design-review` and `architecture-review` to follow-up 1. §1.1 also cites `antigravity_probe.out:205-207` showing `acf-check-diff` already catching violations under `agy`.
- **Executed verification:**
  ```text
  $ python -c "from pathlib import Path; s = Path('docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md').read_text(encoding='utf-8'); assert 'flash_lite' not in s and 'EnableWriteTools' not in s and 'remain Claude-shaped in this release' in s; print('Multi-agent skill boundary scoped cleanly.')"
  Multi-agent skill boundary scoped cleanly.
  ```

### `C21` (load-bearing premise — `UNPROVEN`) and `C64` (load-bearing & implementability — `REFUTED`)
- **Finding:** No command ran inside the Antigravity sandbox in the probe (`sandbox_drive_letter_grant` failed with `connecting to sandbox server: EOF`), `Path.is_file()` re-raises `PermissionError` on access-denied while returning `False` (`MISSING`) on `ENOENT`, CLI sandbox defaults off unless enabled, and Windows `read_file(C:/Users/...)` sandbox grant guidance had zero working evidence (and sat at rung 5 without justification).
- **Classification:** `mechanism` (dropped unverified sandbox `read_file(...)` grant instructions).
- **Resolution in `v3`:** Removed all `read_file(...)` sandbox path-grant recipes from the spec and probe. §4 (`No Antigravity sandbox path-grant recipes`), §5.4 Step 7, and §7 row 2 state accurately that Antigravity's terminal sandbox (`Default`/`Auto` in the App; off by default in `agy` CLI unless enabled) blocks unmounted user-profile paths (`Path.is_file()` returns `False` -> `MISSING` on `ENOENT` and raises `PermissionError` on access-denied), and instruct running `acf-check-diff` and `acf-approval-status` outside the terminal sandbox when those paths sit outside the workspace.
- **Executed verification:**
  ```text
  $ python -c "from pathlib import Path; s = Path('docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md').read_text(encoding='utf-8'); assert 'C:/Users/' not in s and 'sandbox_drive_letter_grant' not in s and 'outside the terminal sandbox' in s; print('Unverified sandbox grant guidance removed.')"
  Unverified sandbox grant guidance removed.
  ```

### `C26` (load-bearing `deletion` — `REFUTED`), `C46` (load-bearing `mechanism_justification` — `REFUTED`), `C56` (load-bearing & implementability — `REFUTED`), and unanchored Windows `NUL` lines (`:48`, `:50`)
- **Quoted unanchored blocking lines covered here:**
  - `- [refuter] On Windows, isatty() is True for the NUL device: measured on Python 3.13.2, stdin=DEVNULL with stdout=DEVNULL gives (True, True), so `acf-allow --fingerprint <hex>` with null stdio passes _interactive_terminal() and approves non-interactively, making 'every non-interactive invocation refuses' false. (plugins/arch-compliance/python/acf/cli_allow.py:54)`
  - `- [hardening] _interactive_terminal() returns True on Windows for a non-interactive process whose stdin and stdout are both NUL (executed: (True, True)), so an agent redirecting output to the null device under a NUL-stdin harness approves host code with no human; the section 6.1 tests use pipes and stubs and cannot detect it. (plugins/arch-compliance/python/acf/cli_allow.py:90)`
- **Finding:** On Windows, `NUL` (`stdin=DEVNULL, stdout=DEVNULL`) reports `isatty() == (True, True)` so `_interactive_terminal()` passed non-interactively, while Git for Windows' default `MinTTY` reports `isatty() == False` and locked out interactive Git Bash users; §2.1 never weighed typed `stdin` confirmation; and §6.1 never tested `DEVNULL` stdio.
- **Classification:** `mechanism` (replaced `_interactive_terminal()` with `_read_confirmation` per user-confirmed `A1`).
- **Resolution in `v3`:**
  - §2.1 weighs typed `stdin` confirmation (Option A, chosen) directly against `isatty()` / `GetConsoleMode` / `CONIN$` (Option B, rejected with measured Windows `NUL` and `MinTTY` evidence).
  - §5.3 defines `_read_confirmation(expected, prompt)` (`sys.stdin.readline().strip() == expected`): works in Git Bash (`MinTTY`), PowerShell, `cmd.exe`, and POSIX terminals, and returns `False` (`"" != expected`, exit `1`) on `NUL` (`DEVNULL`) and empty pipes (`antigravity_probe.out:13-20`).
  - §6.1 adds `test_subprocess_devnull_and_empty_pipe_refuse`, invoking `python -m acf.cli_allow` in a real subprocess with `stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE` as well as `input=""`.
- **Executed verification:**
  ```text
  $ python -c "import os, subprocess, sys; r = subprocess.run([sys.executable, '-c', 'import sys; line = sys.stdin.readline().strip(); sys.exit(0 if line == \"deadbeef\" else 1)'], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE); print('DEVNULL subprocess returncode:', r.returncode)"
  DEVNULL subprocess returncode: 1
  ```

### `C28` (load-bearing & mandate — `REFUTED`), `C38` (load-bearing `shape_fit` — `REFUTED`), `C48` (load-bearing `mechanism_justification` — `REFUTED`), `C52` (load-bearing & implementability — `REFUTED`), and unanchored `.acf/enabled` / `rules/AGENTS.md` line (`:49`)
- **Quoted unanchored blocking line covered here:**
  - `- [sweeper] The always-on plugin rule says 'when .acf/enabled is absent, take no ACF action unless the user invokes /acf-setup', but this repository gitignores .acf/, so a linked worktree has no marker. On Antigravity the rule then forbids what the design's own root AGENTS.md requires (gate run, pre-completion acf-check-diff), and it forbids user-invoked adversarial-design-review, architecture-review and acf-approve, none of whose skills condition on the marker; the marker today switches off only the hooks. (.gitignore:8 (not an extension site); docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:187; plugins/arch-compliance/skills/acf-setup/SKILL.md:188; plugins/arch-compliance/hooks/posttooluse_gate.py:104; docs/design/ADR_GATE_HOST_CONTRACT.md:109)`
- **Finding:** `plugins/arch-compliance/rules/AGENTS.md` overlapped `<host>/AGENTS.md` and `posttooluse_gate.py`, broke linked worktrees (`.gitignore:8` ignores `.acf/`), named `read_file` instead of `view_file` instead of splitting the two `> 24,000`-byte `SKILL.md` files (rung 5 vs rung 1) with no body-size test bound, wasn't validated verbatim in `antigravity_probe.py`, and `<INSTALL_PATH>` + pre-completion `acf-check-diff` copies were unrecorded under `## Single point of definition`.
- **Classification:** `mechanism` (deleted `plugins/arch-compliance/rules/AGENTS.md` completely and split the two oversized `SKILL.md` files per user-confirmed `A2`).
- **Resolution in `v3`:**
  - `plugins/arch-compliance/rules/AGENTS.md` is omitted (`asserted_absent` in §0; asserted absent in `test_antigravity_plugin.py`, §6.2); `.acf/enabled` keeps its single existing role (enabling Claude hooks, §3 Decision 1).
  - Extracted `plugins/arch-compliance/skills/adversarial-design-review/reference.md` (`SKILL.md` body now `21,938` CRLF bytes) and `plugins/arch-compliance/skills/post-merge-housekeeping/reference.md` (`SKILL.md` body now `22,560` CRLF bytes), validated with `agy plugin validate` (`0` rules, `7` skills, `0` truncation warnings, `antigravity_probe.out:39-97`), and bounded `< 24,000` CRLF body bytes across every `skills/*/SKILL.md` in `test_adr_skill_invariants.py` (§3 Decision 2, §5.4, §6.2).
  - Consolidated `<INSTALL_PATH>` ownership into `config/architecture/ARCHITECTURE.md` `## Release discipline` alone, with `AGENTS.md` and `scripts/check_installed_skills.py` pointing there (§5.2, §5.5; Absorption `:59`), and recorded all four intentional multi-surface copies under `## Single point of definition` (§5.5; Absorptions `:54`, `:55`, `:57`, `:58`, `:59`, `:61`).
- **Executed verification:**
  ```text
  $ python -c "import json; from pathlib import Path; d = json.loads(Path('docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out').read_text(encoding='utf-8'))['plugin']; print('sizes:', {k: v['body_crlf_bytes'] for k, v in d['skill_body_sizes'].items()}); print('validate exit:', d['validate']['default']['exit_code'], 'components:', d['validate']['default']['report']['components'], 'findings:', [f['file'] for f in d['validate']['default']['report']['findings']])"
  sizes: {'acf-approve': 2182, 'acf-mandate': 9949, 'acf-setup': 20617, 'adversarial-design-review': 21938, 'architecture-review': 19281, 'post-merge-housekeeping': 22560, 'responding-to-adversarial-review': 13970}
  validate exit: 0 components: {'agents': 0, 'hooks': 0, 'mcpServers': 0, 'rules': 0, 'sidecars': 0, 'skills': 7} findings: ['hooks/hooks.json', '.antigravity-plugin/plugin.json']
  ```

### `C29` (load-bearing & mandate — `REFUTED`)
- **Finding:** The `ARCHITECTURE.md:185-188` replacement overstated Claude Code's substring hook (`approval_prompt.py`), equated `CLAUDE_CODE_CHILD_SESSION == '1'` with `approval_prompt.py` being active, omitted `bypassPermissions` denial, and cut `:184-188` (`"and files match"`, `"The PostToolUse hook also needs .acf/enabled"`, `"the diff gate refuses"`).
- **Classification:** `mechanism` / doctrine contract precision.
- **Resolution in `v3`:** §5.5 (`config/architecture/ARCHITECTURE.md:180-193`) preserves `:180-185` up through *"and files match."* and preserves `:186-193` (*"The PostToolUse hook also needs `.acf/enabled`..."*), replacing only the single sentence at `:185-186` with an exact statement of `approval_prompt.py`'s substring match and `bypassPermissions` denial, `CLAUDE_CODE_CHILD_SESSION=1` inheritance/prefixing/disabled-plugin exposure, and `_read_confirmation`'s `sys.stdin` check plus the wider unhooked-harness residual.
- **Executed verification:**
  ```text
  $ python -c "from pathlib import Path; lines = Path('config/architecture/ARCHITECTURE.md').read_text(encoding='utf-8').splitlines()[179:193]; print('\n'.join(f'{i}: {l}' for i, l in enumerate(lines, 180)))"
  180: **Trust boundary.** Host detector code runs in the gate's Python process, with
  181: `<repo>` on `sys.path`. That is code execution on the developer's machine when a
  182: hook or local `acf-check-diff` runs, and in the CI runner on pull requests. Local
  183: gates run host rows only after the user has approved them (`acf-approve`), stored in
  184: `~/.acf/approvals.json`: one entry per repository, covering every worktree whose rows
  185: and files match. An agent may start `acf-allow --fingerprint`; the plugin's PreToolUse
  186: hook makes it prompt, and the user's answer is the approval. The PostToolUse hook
  187: also needs `.acf/enabled`; without an approval it runs the built-ins and reports the
  188: skipped host rows, and the diff gate refuses. `acf-check-diff` also runs them when
  189: passed `--trusted-checkout`, which CI workflows pass because the workflow file is the
  190: opt-in; local runs do not pass it.
  191: 
  192: No row: registries and detector contracts are pinned in pytest (`test_registry.py`,
  193: `test_builtin_detectors.py`, `test_host_detectors.py`, `test_approval.py`, `test_cli_allow.py`, `test_approval_prompt.py`, `test_cli_approval_status.py`, `test_git_runner.py`).
  ```

### `C32` (mandate — `REFUTED`) and `C36` (mandate — `REFUTED`)
- **Finding:** Unbacked universal quantifiers (`"stops non-adversarial agent subprocesses across Antigravity ... regardless of permission preset"` and `"nothing in the host repository tells main sessions..."`), and `test_agents_md_and_claude_md_single_source` in `tests/test_self_host.py` spelled `config/architecture/ARCHITECTURE.md` and `config/architecture/mandates.yml` as string literals instead of using the already-imported `ARCH_REL` and `MANDATES_REL` constants (`tests/test_self_host.py:17`).
- **Classification:** `precision` within a `mechanism` revision.
- **Resolution in `v3`:** Removed the unbacked preset/harness quantifiers in §2.1 and §4, added the runnable recipe `git grep -n "AGENTS\.md" plugins/arch-compliance/skills/` (`0` matches at `f509fe9`) in §1.1 item 4, and updated §6.2 so `test_agents_md_and_claude_md_single_source` asserts `ARCH_REL.as_posix()` and `MANDATES_REL.as_posix()` imported at `tests/test_self_host.py:17`.
- **Executed verification:**
  ```text
  $ git grep -n "AGENTS\.md" plugins/arch-compliance/skills/ ; echo "matches_exit:$LASTEXITCODE"
  matches_exit:1

  $ python -c "from acf.repo import ARCH_REL, MANDATES_REL; print(ARCH_REL.as_posix(), MANDATES_REL.as_posix())"
  config/architecture/ARCHITECTURE.md config/architecture/mandates.yml
  ```

### `C35` (load-bearing mandate — `UNPROVEN`) and `C41` (load-bearing `shape_fit` — `REFUTED`)
- **Finding:** `SUPERPOWERS_COMPLEMENT.md:32`, `README.md:24`, `constraints_template.md:4`, and `ARCH_COMPLIANCE_FOR_SUPERPOWERS.md:169` already assign plan/spec location and verification-command ownership to `config/architecture/ARCHITECTURE.md` + `mandates.yml`; having `/acf-setup` Step 6c write spec/plan directories, `origin/<default-branch>`, and active-`precommit` snapshots into `<host>/AGENTS.md` created a second owner (`BOUNDARY_CUT`) and an undeclared `<default-branch>` placeholder.
- **Classification:** `mechanism` (Step 6c redesigned as a pure pointer; Absorption `:56`).
- **Resolution in `v3`:** §3 Decision 3 and §5.4 Step 6c keep `config/architecture/ARCHITECTURE.md` and `config/architecture/mandates.yml` as the single owner of host spec/plan locations, gate requirements, and verification commands; Step 6c writes only a three-bullet pointer in `<host>/AGENTS.md` with no directory paths, no `origin/<default-branch>` literal, and no active-row snapshot.
- **Executed verification:**
  ```text
  $ python -c "from pathlib import Path; s = Path('docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md').read_text(encoding='utf-8'); assert 'Do **not** duplicate spec/plan directory paths' in s; print('Step 6c keeps ARCHITECTURE.md + mandates.yml as sole owner.')"
  Step 6c keeps ARCHITECTURE.md + mandates.yml as sole owner.
  ```

### `C39` (load-bearing `shape_fit` — `REFUTED`)
- **Finding:** Beyond `approval.py` and `posttooluse_gate.py`, `approval_prompt.py:38-39` (`stdlib` + `acf.repo` only) and `cli_allow.py:60-62` carry separate approval-channel strings that `v2` neither consolidated nor recorded under `## Single point of definition`.
- **Classification:** `precision` / doctrine alignment (Absorption `:58`).
- **Resolution in `v3`:** Scoped `acf.approval.APPROVAL_CHANNEL_TEXT` explicitly to the two gate messages (`approval.py` and `posttooluse_gate.py`, §3 Decision 4, §5.3; note `_read_confirmation` adds no channel-prose string in `cli_allow.py`) and recorded the context-specific literals in `approval_prompt.py:38` (`stdlib` + `acf.repo`-only `bypassPermissions` deny message) and `cli_allow.py:60` (Claude child-session missing-`--fingerprint` refusal) under `config/architecture/ARCHITECTURE.md` `## Single point of definition` (§5.5).

### `C43` (load-bearing `sweep` — `REFUTED`)
- **Finding:** §5.5's grep recipes searched literal `CLAUDE_*` tokens rather than behaviors (`acf-allow`, `own terminal`, `SubagentStart|PostToolUse`, `npm ci`, `acf-check-diff`), missing `acf-approve/SKILL.md:22, 29`, `README.md:58-59, 81, 166`, and `ARCHITECTURE.md:319-324` (plus `ARCHITECTURE.md:254` after splitting `adversarial-design-review/SKILL.md`).
- **Classification:** `precision` / change-surface sweep (Absorption `:61`).
- **Resolution in `v3`:** Added the behavioral grep recipes (`own terminal`, `acf-allow`, `SubagentStart`, `PostToolUse`, `npm ci`, `acf-check-diff`) to §5.5, updated §5.3 (`acf-approve/SKILL.md:22-29` prints `acf-allow --fingerprint <hex>` and `<hex[:8]>` confirmation rather than bare `acf-allow`), and added explicit §5.5 table modifications for `README.md:56-65, 81, 166`, `config/architecture/ARCHITECTURE.md:253-255` (`:443-452` -> `:409-419`), and `config/architecture/ARCHITECTURE.md:319-324` (`/acf-setup` step 4 TypeScript `node_modules` locations).

### `C44` (load-bearing `sweep` — `REFUTED`)
- **Finding:** `Supersedes:` missed `ARCH_COMPLIANCE_FOR_SUPERPOWERS.md:11, 13, 28`, `PLUGIN_SELF_HOSTING_AND_DOCTRINE.md:209, 505`, and `HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md:148` (and `:287-295`).
- **Classification:** `precision` / supersession sweep.
- **Resolution in `v3`:** Expanded `Supersedes:` (`GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:7-22`) to name and quote `ARCH_COMPLIANCE_FOR_SUPERPOWERS.md` (`:11`, `:13`, `:28`, noting `:169` stands unchanged), `HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md` (`:114`, `:130-131`, `:146-151`, `:230`, `:235`, `:272-273`, `:287-295`), `PLUGIN_SELF_HOSTING_AND_DOCTRINE.md` (`:209`, `:333-349`, `:505`, noting `.acf/enabled` at `:208, :365-366` keeps its existing meaning), `POST_MERGE_HOUSEKEEPING_SKILL.md` (`:174-178`, `:188`, `:249`), `POST_MERGE_HOST_STEPS.md` (`:109-111`, `:177-178`), and `CHECK_DIFF_HOST_WIRING.md` (`:60-66`, `:411`).

### `C54` (load-bearing & implementability — `UNPROVEN`)
- **Finding:** `agy plugin install` byte-identity under `skills/` was not probed in `v2`.
- **Classification:** `mechanism` (probe extended to run `agy plugin install` in an isolated temporary `HOME` / `USERPROFILE`).
- **Resolution in `v3`:** `antigravity_probe.py:175-250` runs `agy plugin install` on the staged `plugins/arch-compliance` tree with `HOME` and `USERPROFILE` pointed to a temporary directory (`fake_home`), verifies `profiles/react-app/` and `profiles/python-service/` are copied (`profiles_copied`), compares all `27` files under `skills/` byte-for-byte (`all_skills_byte_mismatches: []`), and runs `scripts/check_installed_skills.py`'s `differing_files` (`check_installed_skills_diff: []`), recorded in `antigravity_probe.out:131-143` (§0, §3 Decision 6, §8 item 3).
- **Executed verification:**
  ```text
  $ python -c "import json; from pathlib import Path; inst = json.loads(Path('docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out').read_text(encoding='utf-8'))['plugin']['isolated_install']; print(json.dumps(inst, indent=2))"
  {
    "exit_code": 0,
    "stdout": "[ok]    arch-compliance\n          \u2714 skills      : 7 installed (acf-approve, acf-mandate, acf-setup, adversarial-design-review, architecture-review, post-merge-housekeeping, responding-to-adversarial-review)\n          Installed to <tmp>\\fake_home\\.gemini\\config\\plugins\\arch-compliance",
    "stderr": "",
    "installed_dir_exists": true,
    "profiles_copied": {
      "react-app": true,
      "python-service": true
    },
    "skill_files_checked": 27,
    "all_skills_byte_mismatches": [],
    "check_installed_skills_diff": []
  }
  ```

### `C55` (load-bearing & implementability — `REFUTED`)
- **Finding:** Running `scripts/check_installed_skills.py` from the registered live-clone itself compares files with themselves (vacuous), whereas in a linked worktree it compares the worktree against the registered main clone, and `"path"` in `plugins.json` may name either `<main-clone>/plugins` (`<entry-path>/arch-compliance`) or `<main-clone>/plugins/arch-compliance` (`<entry-path>`).
- **Classification:** `mechanism` / process-rule specification.
- **Resolution in `v3`:** §5.2 (`## Release discipline`), §5.5, and §7 row 3 define both `"path"` forms (`<entry-path>/arch-compliance` vs `<entry-path>`) and distinguish the two checkout topologies explicitly: skip `check_installed_skills.py` when working directly inside the registered live clone (restart the session after skill edits), and in a linked worktree pass the main clone's `plugins/arch-compliance` directory as `<INSTALL_PATH>` and re-point `plugins.json` / `agy plugin install` on mismatch.
- **Executed verification:**
  ```text
  $ python -c "import importlib.util, shutil, tempfile; from pathlib import Path; spec = importlib.util.spec_from_file_location('cis', 'scripts/check_installed_skills.py'); cis = importlib.util.module_from_spec(spec); spec.loader.exec_module(cis); td = Path(tempfile.mkdtemp()); ext = td / 'arch-compliance'; shutil.copytree('plugins/arch-compliance', ext, ignore=shutil.ignore_patterns('node_modules', '__pycache__')); print('identical:', cis.differing_files(ext, Path('.'))); p = ext / 'skills' / 'adversarial-design-review' / 'SKILL.md'; p.write_bytes(p.read_bytes() + b'\n'); print('drifted:', cis.differing_files(ext, Path('.'))); shutil.rmtree(td)"
  identical: []
  drifted: ['skills/adversarial-design-review/SKILL.md']
  ```

### `C65` (load-bearing & implementability — `REFUTED`)
- **Finding:** `PYTHONUTF8=1 python ...` fails in Windows PowerShell (`CommandNotFoundException`), which is the shell Antigravity `run_command` invokes on `win32`.
- **Classification:** `mechanism` (switched CLI invocations to `python -X utf8`).
- **Resolution in `v3`:** Replaced `PYTHONUTF8=1 python -m acf.cli_check_diff ...` with `python -X utf8 -m acf.cli_check_diff ...` across §1.1, §3 Decision 3, §4, §5.2, §5.4 Step 8, §5.5, §6.2, §7, and §8 (`antigravity_probe.out:21-24`, `:31-35`, `:205-207` verifies `CommandNotFoundException` on `PYTHONUTF8=1`, `utf8_mode == 1` on `python -X utf8`, and `acf-check-diff` execution in PowerShell on `win32`).
- **Executed verification:**
  ```text
  $ python -X utf8 -m acf.cli_check_diff --repo . --base origin/main --call-site ci ; echo "exit:$LASTEXITCODE"
  No findings.
  exit:0
  ```

### Additional absorption addressed (`C40` / `SUBSUMED` at `GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP_v2_2026-11-29.md:60`)
- **`SUBSUMED` (`test_claude_child_session_non_interactive_still_allows_fingerprint_and_revoke` vs `test_cli_allow.py:184`):** Removed the duplicate test function; §6.1 widens the existing `test_child_session_requires_fingerprint` (`:184-194`) and `test_child_session_revoke_without_fingerprint` (`:196-204`) to assert `_read_confirmation` is never called when `CLAUDE_CODE_CHILD_SESSION == "1"`.

---

## Sentence-type sweep (`T1`–`T7`)

| Type | Pattern swept across `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md` | Result |
| --- | --- | --- |
| **T1** — Aggregate count (`N files/rows/hits/skills/bytes`) | Verified `7` skills, `27` files under `skills/` after adding `2` companion reference files (`antigravity_probe.out:83`, `:140`), `25,421` / `25,905` and `28,055` / `28,552` pre-split LF/CRLF body bytes vs `21,938` and `22,560` post-split CRLF body bytes (`antigravity_probe.out:54`, `:62`), `210` lines in `antigravity_probe.out`, `2` test modules importing `acf.cli_allow` (`test_cli_allow.py:22`, `test_cli_approval_status.py:14`), and `0` matches for `git grep -n "AGENTS\.md" plugins/arch-compliance/skills/`. Avoided unbacked WARN-lane aggregate nouns (`hits`, `rows`, `sites`, `consumers`, `classes`, `owners`, `intersects`). | Clean |
| **T2** — Enumerated list (`properties`, `proposed_paths`, `asserted_absent`, `Supersedes:`) | Verified the `20` schema keys against `https://antigravity.google/schemas/v1/plugin.json`, `5` `proposed_paths` (`AGENTS.md`, `plugins/arch-compliance/.antigravity-plugin/plugin.json`, two `reference.md` files, `plugins/arch-compliance/tests/test_antigravity_plugin.py`), `3` `asserted_absent` paths (`hooks.json`, `plugin.json`, `rules/AGENTS.md`), and `Supersedes:` line ranges across `ARCH_COMPLIANCE_FOR_SUPERPOWERS.md`, `HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md`, `PLUGIN_SELF_HOSTING_AND_DOCTRINE.md`, `POST_MERGE_HOUSEKEEPING_SKILL.md`, `POST_MERGE_HOST_STEPS.md`, and `CHECK_DIFF_HOST_WIRING.md`. | Clean |
| **T3** — Universally quantified claim (`every`, `all`, `only`, `untouched`, `across ... regardless of`) | Removed unbacked cross-harness/preset quantifiers (`C32`); normative requirements (`every SKILL.md body < 24,000 CRLF bytes`, pinned by `test_adr_skill_invariants.py`) and recipe-backed factual checks (`git grep -n "AGENTS\.md" plugins/arch-compliance/skills/`) carry explicit verification recipes; §5.5 states explicitly that its table is per-item and claims no completeness. | Clean |
| **T4** — Citation (`file:line` and external URLs) | Verified all repository `file:line` citations against `f509fe9` (including `inject_constraints.py:71-80` and `acf-setup/SKILL.md:186-188`), all `antigravity_probe.out` line references against the 210-line BOM-free `antigravity_probe.out`, updated `ARCHITECTURE.md:254`'s target range from `:443-452` to `:409-419` after extracting `adversarial-design-review/SKILL.md:327-361`, and paired every *(external)* URL with an adjacent verbatim quote. | Clean |
| **T5** — Behavioral / runtime claim (`_read_confirmation`, `NUL`, `python -X utf8`, `agy plugin validate`, `agy plugin install`, `acf-check-diff` working-tree caveats) | Executed on Windows (`win32`) in `antigravity_probe.py` and in the command+output blocks above (`DEVNULL` subprocess returns `1`; `python -X utf8` sets `utf8_mode == 1`; `agy plugin validate` exits `0` with `0` truncation warnings; `agy plugin install` copies all `27` skill files with `0` byte mismatches). | Clean |
| **T6** — Negative / absence claim (`no hooks.json`, `no plugin.json`, `no rules/AGENTS.md`, `no ~/.gemini/ mutation`) | Listed in §0 `asserted_absent` and pinned by `plugins/arch-compliance/tests/test_antigravity_plugin.py` (§6.2). | Clean |
| **T7** — Supersession / residual / archaeology check | Swept `GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md` for tabs (`0`), `TODO`/`TBD`/`FIXME`/`???` (`0`), prior-run/reviewer archaeology (`0`), and slice-tag mismatches (`0`). | Clean |
