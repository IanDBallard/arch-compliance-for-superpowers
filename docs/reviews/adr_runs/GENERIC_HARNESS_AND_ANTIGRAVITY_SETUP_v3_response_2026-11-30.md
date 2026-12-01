# Adversarial Design Review — Author Response (v3 → v4)

- **Spec:** `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md`
- **Reviewed commit:** `015a183095489b360c559b29e88ee50a1fcaaa4b`
- **Run record:** `docs/reviews/adr_runs/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP_v3_2026-11-30.md`
- **Declared revision class:** `mechanism` (adds `sys.stdout.flush()` to `_read_confirmation`, adds `## Local verification` written by `/acf-setup` Step 8 into `<host>/config/architecture/ARCHITECTURE.md` gated on Step 8's CLI probe, keeps `## When NOT to use` inside `post-merge-housekeeping/SKILL.md`, re-scopes `post-merge-housekeeping` out of v0.3.6 Windows-PowerShell cross-harness claims, makes `plugins.json` and `agy plugin install` mutually exclusive in `## Release discipline`, and adds sweep edits to `approval_prompt.py:4-5`, `ARCHITECTURE.md:311`, and `test_adr_ledger.py:137-138`).

---

## Blocking reasons (15 / 15 lines addressed)

### 1. `load-bearing claim C7 (premise) is UNPROVEN`
- **Disposition:** `absorbed` (mechanism + evidence + wording).
- **Root cause:** `v3` claimed `MinTTY` delivered typed lines normally to `sys.stdin.readline()` without probing piped stdio ordering/flushing (`stdout.line_buffering == False` on pipes means `describe_approval` printed to `stdout` would buffer behind the `stderr` prompt unless flushed), and without probing an empty pipe (`input=""`).
- **Change in v4:**
  - Added `sys.stdout.flush()` at the start of `_read_confirmation` in `plugins/arch-compliance/python/acf/cli_allow.py` (§3 Decision 4, §5.3) and pinned it in `test_cli_allow.py` (§6.1).
  - Updated `antigravity_probe.py` / `antigravity_probe.out` (`:21-37`) to probe both `empty_pipe_subprocess` (`input=""` -> `stdin_readline: ""`) and `piped_stdio_confirmation` (`stdin_tty: false, stdout_tty: false, stdout_line_buffering: false`, `sys.stdout.flush()` before `stderr` prompt + `sys.stdin.readline().strip() == "deadbeef"`).
  - Narrowed §1.1 item 1 and §2.1 Option B so `MinTTY` is cited strictly from `install-options.txt` (`antigravity_probe.out:58-60`) and the Git for Windows FAQ (`https://github.com/git-for-windows/git/wiki/FAQ`: `mintty` does not present as a Windows console to native Windows applications, so `isatty()` is `False`), while piped-stdio confirmation is evidenced by `antigravity_probe.out:26-37`.
- **Falsifying command & output:**
  ```powershell
  python docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py "$HOME\.gemini\bin\agy.exe" docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out
  ```
  ```json
  "empty_pipe_subprocess": { "stdin_tty": false, "stdout_tty": false, "stdin_readline": "" },
  "piped_stdio_confirmation": {
    "stdout_lines_count": 2,
    "first_stdout_line": "describe_approval_preview",
    "stderr_prompt": "Type deadbeef to approve: ",
    "result": { "stdin_tty": false, "stdout_tty": false, "stdout_line_buffering": false, "matched": true, "read": "deadbeef" }
  }
  ```

### 2. `load-bearing claim C12 (premise) is REFUTED`
- **Disposition:** `absorbed` (narrowed claim).
- **Root cause:** `v3` overstated what `git status --porcelain` empty guarantees, ignoring existing `acf.diff` edge cases (`diff.py:109` missing `-z` under `core.quotePath`, `diff.py:138-149` skipping `+++`-prefixed lines and form feeds, stale `origin/<default-branch>` at `acf-setup/SKILL.md:269`).
- **Change in v4:** Narrowed §4, §5.2, §5.4, and §7 to state that a clean working tree (`git status --porcelain` empty) eliminates working-tree vs committed-diff drift (line shifts, hidden violations, deleted-file skips per `acf-setup/SKILL.md:266-267`), while explicitly noting that existing `acf.diff` and git scope behaviors (`diff.py:109`, `diff.py:138-149`, stale `origin/<default-branch>` at `:269`) remain unchanged.

### 3. `load-bearing claim C13 (premise) is REFUTED`
- **Disposition:** `absorbed` (mechanism + wording; also resolves Converged #1, #4, #5 and Absorption `:30`).
- **Root cause:** `v3` implied pre-completion (`--call-site precommit`), `pre-push`, and PR CI (`--call-site ci --trusted-checkout`) checked identical rows, and wired `<host>/AGENTS.md` bullet 3 to a local command never written into `<host>/config/architecture/ARCHITECTURE.md` (which also fails with `"selects no active"` on `[ci]`-only hosts).
- **Change in v4:**
  - Updated `/acf-setup` Step 8 (§5.4 item 5) to offer (on user confirmation) writing a `## Local verification` section into `<host>/config/architecture/ARCHITECTURE.md` **only after** Step 8's existing CLI probe (`acf-check-diff --mode worktree --call-site precommit` / `ci`, `:216`) confirms which site(s) have active rows — emitting `--call-site precommit` only when `precommit` has active rows, or `--call-site ci` (without `--trusted-checkout`) on `[ci]`-only hosts.
  - Updated `<host>/AGENTS.md` bullet 3 (§5.4 item 4) to point to `## Local verification` in `config/architecture/ARCHITECTURE.md`.
  - Updated §4 and §7 to state explicitly that `precommit` and `ci` select only rows declaring each site (plus `--trusted-checkout` in PR CI only).
- **Falsifying check:** Verified `plugins/arch-compliance/skills/acf-setup/SKILL.md:216` already probes both `--call-site precommit` and `--call-site ci` and documents `"selects no active"` refusal on empty sites.

### 4. `load-bearing claim C15 (premise) is UNPROVEN`
- **Disposition:** `absorbed` (scope narrowed).
- **Root cause:** `v3` claimed `post-merge-housekeeping` was cross-harness when run inline or with read-only inspect subagents, even though no §5 edit added that qualifier to `SKILL.md` and `post-merge-housekeeping/SKILL.md:106-124` uses POSIX `sh` that fails in Windows PowerShell (`run_command` on `win32`).
- **Change in v4:** Moved `post-merge-housekeeping` into the documented Claude-shaped / POSIX-shell-assuming boundary alongside `adversarial-design-review` and `architecture-review` across §1.1 item 5, §3 Decision 5, §4, §5.5 (`README.md`, `SUPERPOWERS_COMPLEMENT.md`), and §9 follow-up 1.

### 5. `load-bearing claim C18 (premise) is REFUTED`
- **Disposition:** `absorbed` (evidence + narrowed claim).
- **Root cause:** `python -X utf8` sets `subprocess._text_encoding()` to `"utf-8"` inside `acf-check-diff` (covering `typescript_bridge.py`'s `node` child), but is **not** inherited by child Python processes (`child_python_utf8_mode: 0` vs `1` under `PYTHONUTF8=1`), and `locale.getencoding()` in `v3`'s probe did not test `subprocess._text_encoding()`.
- **Change in v4:** Updated `antigravity_probe.py` / `antigravity_probe.out` (`:38-54`) to record `subprocess._text_encoding()` and `child_python_utf8_mode` across default, `-X utf8`, and `PYTHONUTF8=1`; updated §1.1 item 4, §5.2 item 4, §5.4 Step 8, and §5.5 (`README.md`) to state that `-X utf8` covers `acf-check-diff` and its Node TypeScript bridge across shells, while hosts whose custom host detectors spawn child Python processes needing UTF-8 mode must set `PYTHONUTF8=1` in the shell environment.
- **Falsifying command & output:**
  ```json
  "python_utf8_modes": {
    "default": { "utf8_mode": 0, "subprocess_text_encoding": "cp1252", "child_python_utf8_mode": 0 },
    "dash_X_utf8": { "utf8_mode": 1, "subprocess_text_encoding": "utf-8", "child_python_utf8_mode": 0 },
    "PYTHONUTF8_1": { "utf8_mode": 1, "subprocess_text_encoding": "utf-8", "child_python_utf8_mode": 1 }
  }
  ```

### 6. `load-bearing claim C21 (premise) is REFUTED`
- **Disposition:** `absorbed` (corrected external-doc fact).
- **Root cause:** `v3` claimed the terminal sandbox was off by default in `agy` CLI, whereas `https://antigravity.google/docs/sandbox.md:147-148` states that in `v1.5.7+` (`1.5.20` probed), `agentMode` defaults to `"auto"` where available (which enables the terminal sandbox automatically), while `enableTerminalSandbox` (governing non-`auto` modes) defaults to `false`.
- **Change in v4:** Corrected §4 (`No Antigravity sandbox path-grant recipes`) and §7 row 2 with the exact quote from `sandbox.md:147-148`.

### 7. `load-bearing claim C24 (root_cause) is REFUTED`
- **Disposition:** `absorbed` (scope aligned with gap 5).
- **Root cause:** `v3` treated POSIX-only `PYTHONUTF8=1` as gap 4 while claiming `post-merge-housekeeping` (which embeds POSIX `sh` at `:106-124`) was cross-harness.
- **Change in v4:** Added `post-merge-housekeeping`'s POSIX `sh` snippets (`:106-124`) and synchronous inspect-subagent wording (`:66-70`) to gap 5 (§1.1 item 5), moved `post-merge-housekeeping` out of v0.3.6 cross-harness claims (§3 Decision 5, §4), and added PowerShell adaptation to §9 follow-up 1.

### 8. `load-bearing claim C28 (deletion) is REFUTED`
- **Disposition:** `absorbed` (mechanism change + re-measured sizes).
- **Root cause:** Moving `## When NOT to use` (`:493-501`) behind a conditional pointer at the end of `post-merge-housekeeping/SKILL.md` hid three destructive-teardown exclusions.
- **Change in v4:**
  - Kept `## When NOT to use` (`:493-501`) **inside `post-merge-housekeeping/SKILL.md`** (`housekeeping_keeps_when_not_to_use: true`, `antigravity_probe.out:144`).
  - Moved only `:36-51` (`## Host declarations` table, updating `:34` `"named below"` -> ``"named in `reference.md`"``), `:377-396` (replaced with a bare pointer with no parenthetical restatement, resolving Absorption `:29`), and `:466-492` (`## Rationalizations vs Reality` + `## Red Flags`), yielding `22,611` LF / `23,051` CRLF bytes (`< 24,000`, `antigravity_probe.out:131-134`).
  - Fixed `adversarial-design-review/SKILL.md` cut to `:327-360` (preserving blank line `:361`), shifting the verification-pass paragraph to `:410-420` (`antigravity_probe.out:140-143`, `21,940` CRLF bytes at `:123-126`).
  - Added `validate_unsplit` to `antigravity_probe.py` / `antigravity_probe.out:69-108` so the `25,901`- and `28,548`-byte truncation warnings on `agy 1.5.20` are directly evidenced before the split.
- **Falsifying command & output:**
  ```json
  "adversarial-design-review": { "body_lf_bytes": 21501, "body_crlf_bytes": 21940 },
  "post-merge-housekeeping": { "body_lf_bytes": 22611, "body_crlf_bytes": 23051 },
  "gate_verification_pass_lines": [410, 420],
  "housekeeping_keeps_when_not_to_use": true
  ```

### 9 & 14. `load-bearing claim C30 (mandate) is REFUTED` and `mandate claim C30 is REFUTED`
- **Disposition:** `absorbed` (all created copies recorded in `## Single point of definition` and pinned by test).
- **Root cause:** `v3`'s four recorded copies omitted (a) the subagent mandate-propagation rule duplicated between root `AGENTS.md` and `/acf-setup` Step 6c `<host>/AGENTS.md`, (b) `<host>/AGENTS.md` bullet 3 + `README.md` + `SUPERPOWERS_COMPLEMENT.md` for local diff-gate pointers, and (c) manifest metadata fields (`name`, `description`, `author`, `homepage`, `repository`, `license`) copied between `.claude-plugin/plugin.json` and `.antigravity-plugin/plugin.json`.
- **Change in v4:** Updated §5.5 (`config/architecture/ARCHITECTURE.md:302-333`) to record all five intentional multi-surface copies explicitly, and updated `test_antigravity_plugin.py` (§6.2) to pin file-to-file parity across `version` (all three files) and shared metadata fields (`name`, `author`, `homepage`, `repository`, `license`) between both manifests without hardcoding `"0.3.6"` (also resolving Absorption `:32`).

### 10. `load-bearing claim C31 (mandate) is UNPROVEN`
- **Disposition:** `absorbed` (normative clause restored + hook mechanics decoupled from `CLAUDE_CODE_CHILD_SESSION`).
- **Root cause:** `v3`'s `ARCHITECTURE.md:185-186` replacement dropped the normative clause `"the user's answer is the approval"`, tied `approval_prompt.py` to `CLAUDE_CODE_CHILD_SESSION == "1"` (which the hook never reads), and grouped file-tool needles with shell-command needles (file tools match only `approvals.json`, `:58-62`).
- **Change in v4:** Updated §5.5 (`config/architecture/ARCHITECTURE.md:180-193`) to preserve **"the user's answer is the approval"** explicitly across both channels, decouple `approval_prompt.py` from `CLAUDE_CODE_CHILD_SESSION`, distinguish shell-command needles (`acf-allow`, `acf.cli_allow`, `approvals.json`) from file-tool matching (`approvals.json` only), and include `manage_task` `send_input`, `HOME`/`USERPROFILE` redirection, and `--trusted-checkout` among the non-exhaustive unhooked residual examples in §4 and §5.5.

### 11. `load-bearing claim C46 (sweep) is REFUTED`
- **Disposition:** `absorbed` (all three missed sites added + three missing grep recipes added; also resolves Converged #2 and #3).
- **Root cause:** `v3` missed `approval_prompt.py:4-5` (still carrying superseded Decision 3), `ARCHITECTURE.md:311` (`acf-setup/SKILL.md:137` shifts after Steps 1/2/4 edits), and `test_adr_ledger.py:137-138` (comment naming `SKILL.md` for `filter_would_skip`'s surface list moved to `reference.md`), and omitted `PYTHONUTF8`, `0\.3\.5`, and `SKILL\.md:[0-9]` from its grep recipes.
- **Change in v4:** Added all three rows to §5.5's table and added `0\.3\.5`, `PYTHONUTF8`, and `SKILL\.md:[0-9]` to §5.5's grep recipes.
- **Falsifying command & output:**
  ```powershell
  git grep -n "SKILL\.md:[0-9]" -- ":!docs/reviews" ":!docs/plans" ":!docs/design"
  ```
  ```text
  config/architecture/ARCHITECTURE.md:254:Source: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:443-452`.
  config/architecture/ARCHITECTURE.md:311:`plugins/arch-compliance/skills/acf-setup/SKILL.md:137` (by-eye anchor check instead of
  ```

### 12. `load-bearing claim C47 (sweep) is REFUTED`
- **Disposition:** `absorbed` (added both missing `Supersedes:` entries).
- **Root cause:** `docs/design/HOST_DETECTOR_LOCAL_APPROVAL.md` Decision 6 (`:72`) and §4.3 (`:140-141`) (live write/revoke contract exiting `0` without typed confirmation) and `docs/design/HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md` §6.2 (`:379`) were contradicted outside `CLAUDE_CODE_CHILD_SESSION == "1"` and unnamed in `Supersedes:`.
- **Change in v4:** Added explicit `Supersedes:` entries for `docs/design/HOST_DETECTOR_LOCAL_APPROVAL.md` (Decision 6 `:72`, §4.3 `:140-141`) and `docs/design/HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md` §6.2 (`:379`).

### 13 & 15. `load-bearing claim C59 (implementability) is UNPROVEN` and `implementability claim C59 is UNPROVEN`
- **Disposition:** `absorbed` (mutually exclusive install methods; `"or agy plugin install"` removed from live-clone remedy).
- **Root cause:** Offering `"or agy plugin install"` while `~/.gemini/config/plugins.json` still registered the main clone created two plugins named `arch-compliance` with undocumented precedence and ambiguous `<INSTALL_PATH>`.
- **Change in v4:** Made `~/.gemini/config/plugins.json` live-clone registration and `agy plugin install ./plugins/arch-compliance` explicitly **mutually exclusive** across §3 Decision 6, §5.2 (`## Release discipline`), §5.5 (`README.md`), and §7 row 3: under `plugins.json`, re-point `plugins.json` to the worktree and restart (never also run `agy plugin install`); under `agy plugin install`, re-run `agy plugin install ./plugins/arch-compliance` from the worktree and restart.

---

## Absorptions (6 / 6 addressed) & Converged findings (5 / 5 addressed)

- **Absorption `:28` (`APPROVAL_CHANNEL_TEXT`):** Retained as designed.
- **Absorption `:29` (`post-merge-housekeeping` pointer 2 parenthetical):** Collapsed pointer 2 to a bare pointer (`Read reference.md for single-source dispatch_commit_sha and counter-provenance rules.`) with no parenthetical restatement of `(int(N), ...)` (§5.4).
- **Absorption `:30` + Converged #1, #4, #5 (`Local verification` & call-site alignment):** `/acf-setup` Step 8 writes `## Local verification` into `<host>/config/architecture/ARCHITECTURE.md` only for sites confirmed active by Step 8's CLI probe (`:216`); `<host>/AGENTS.md` bullet 3 points solely to it (§3 Decision 3, §5.4).
- **Absorption `:31` (`constraints_template.md:4` vs `<host>/AGENTS.md` bullet 1):** Kept recorded in `## Single point of definition` (§5.5).
- **Absorption `:32` (`test_antigravity_plugin.py` version literal):** Updated `test_antigravity_plugin.py` (§6.2) to compare files for version and metadata parity without hardcoding `"0.3.6"`.
- **Absorption `:33` (`AGENTS.md` / `CLAUDE.md`):** Retained as designed.
- **Converged #2 (`approval_prompt.py:4-5`) & #3 (`ARCHITECTURE.md:311`):** Both added to §5.5 table.
- **Important unanchored findings folded:**
  - Fed Antigravity's documented `{"toolCall": {"name": ..., "args": ...}}` payload to both `approval_prompt.py` and `posttooluse_gate.py` (with `.acf/enabled` + planted violation) in `antigravity_probe.py` / `.out:252-261`.
  - Quoted `subagents.md:94` and `:119` verbatim in §1.1 item 5 and §4.
  - Documented nested linked worktrees (`.worktrees/<branch>`) triggering Claude Code's external `@AGENTS.md` import dialog in §3 Decision 3, §5.4 Step 6c, and §7 row 4.
  - Noted `--strict` exit `1` (from retained Claude `hooks/hooks.json`) in §2.2 and §5.1, `ANTIGRAVITY_AGENT=1` trade-off in §2.1, and Acceptance #4's active-host-row fixture precondition in §8.

---

## Sentence-type sweep

- **T1 (Premise / environment facts):** Every Windows `NUL`, empty-pipe, piped-stdio flush, `-X utf8` vs `PYTHONUTF8=1`, `agy plugin validate` (pre-split and post-split), `agy plugin install`, `agy plugin import`, and `agy -p` `AGENTS.md` claim is backed by `antigravity_probe.out:1-292` (re-run on `agy 1.5.20`); `sandbox.md:147-148`, `subagents.md:94, 119`, and Git for Windows FAQ are quoted verbatim.
- **T2 (Root cause / scope):** Gap 5 and Decision 5 match 100% (`post-merge-housekeeping` moved to the Claude-shaped / POSIX-shell-assuming boundary alongside `adversarial-design-review` and `architecture-review`).
- **T3 (Deletion / extraction):** `post-merge-housekeeping/SKILL.md` retains `## When NOT to use` (`:493-501`) and stays `< 24,000` CRLF bytes (`23,051`); `adversarial-design-review/SKILL.md` keeps blank line `:361` and verification-pass lands at `:410-420`.
- **T4 (Mandate / doctrine):** `## Single point of definition` records all 5 created multi-surface copies; `**Trust boundary.**` preserves `"the user's answer is the approval"` and decouples `approval_prompt.py` from `CLAUDE_CODE_CHILD_SESSION`.
- **T5 (Sweep / cross-references):** All 5 grep recipes cover `CLAUDE_*`, `plugin.json`/`0.3.5`, approval strings, `PYTHONUTF8`, and `SKILL.md:<n>`; `approval_prompt.py:4-5`, `ARCHITECTURE.md:311`, and `test_adr_ledger.py:137-138` are covered.
- **T6 (Supersedes):** `HOST_DETECTOR_LOCAL_APPROVAL.md` (Decision 6 `:72`, §4.3 `:140-141`) and `HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md` §6.2 (`:379`) added alongside existing entries.
- **T7 (Implementability / tests):** Live-clone `plugins.json` and `agy plugin install` are mutually exclusive with unambiguous remedies; `test_cli_allow.py` pins `sys.stdout.flush()` and piped-stdio confirmation; `test_antigravity_plugin.py` compares files with no hardcoded version literal.
