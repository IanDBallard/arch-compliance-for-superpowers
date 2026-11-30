# Response: GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP v1

- **Spec:** `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md`
- **Reviewed commit:** `0c5828a50a25bb63e1b15e71434b757563f9bfb6`
- **Run record:** `docs/reviews/adr_runs/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP_v1_2026-11-29.md`
- **Declared revision class:** mechanism. `cli_allow.main` moves from a vendor-variable denylist (`ANTIGRAVITY_AGENT == "1"`) to positive-evidence TTY gating (`_interactive_terminal()`); the hookless pre-completion check moves from `--mode worktree` alone to `--base origin/<default-branch>` plus staged/worktree/untracked checks; `plugins/arch-compliance/rules/AGENTS.md` shrinks to `.acf/enabled` activation + full `read_file` skill reads; `acf.approval.APPROVAL_CHANNEL_TEXT` unifies `approval.py` and `posttooluse_gate.py`; the `/acf-setup` loose-skill check and `read_file(~/.acf/approvals.json)` offer are removed; and duplicate/self-comparing tests in §6.2 are replaced by widening `test_adr_skill_invariants.py` and `test_adr_skill_prose.py`.

All commands below were executed on `feat/generic-harness-setup` against the repository and `agy` `1.4.12` / Antigravity App `hub-2.35.0` on Windows 11 (`win32`, Python 3.13 venv).

## Blocking reasons

### C6 (premise, load-bearing, UNPROVEN): `ANTIGRAVITY_AGENT=1` undocumented and uncommitted

**Resolution (mechanism).**
- The `ANTIGRAVITY_AGENT == "1"` runtime check is removed from `cli_allow.py`; runtime approval gating no longer depends on any undocumented `ANTIGRAVITY_*` environment variable (§3 Decision 4, §5.3).
- An executed probe script and its scrubbed output are committed beside the spec at `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py` and `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out`, recording `stdin_tty: false, stdout_tty: false, stderr_tty: false` in both Antigravity App (`hub-2.35.0`, `:5-9`) and headless Antigravity CLI (`agy` `1.4.12`, `:105-108`).

Falsifier (committed probe output + absence of `ANTIGRAVITY_AGENT` from v2 spec):

```
$ python -c "import json; d=json.load(open('docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out', encoding='utf-8')); print('app:', d['invoking_process']); print('cli:', d['cli_runs'][0]['child_result'])"
app: {'ANTIGRAVITY_AGENT': '1', 'ANTIGRAVITY_LS_VERSION': 'hub-2.35.0', 'stdin_tty': False, 'stdout_tty': False, 'stderr_tty': False}
cli: {'ANTIGRAVITY_AGENT': '1', 'stdin_tty': False, 'stdout_tty': False, 'stderr_tty': False, 'gate_returncode': 1, 'gate_stdout': 'BLOCK fail-loud.bare-except app.py:4 Bare except or broad `except Exception` swallows errors', 'gate_stderr': ''}
$ git grep -n "ANTIGRAVITY_AGENT" docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md || echo "exit=$?"
exit=1
```

### C10 (premise, load-bearing, REFUTED): `Default` preset exceptions incomplete (`command(...)` allow rule, `Request Review` when sandbox unavailable)

**Resolution (mechanism & precision).**
- §1.1 item 1 and §4 now quote the exact `permissions.md` clause (*"Commands outside the sandbox prompt for your approval unless already allowed or denied by a `command` rule"*) and state that under `Turbo`, `write_file(...)` on `~/.acf/`, or a matching `command(...)` allow rule, a determined agent can run commands outside the sandbox or write outside the workspace without a prompt.
- Positive-evidence TTY gating (`_interactive_terminal()`, §5.3) blocks non-adversarial `acf-allow` invocations even when covered by a `command(...)` allow rule, while §4 explicitly records PTY allocation and direct `write_approval` / file-write access as the unhooked residual.

Falsifier (quoted clause in `permissions.md` and v2 spec):

```
$ grep -n "unless already allowed or denied by a \`command\` rule" docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md
58:   - Consequently, an unhooked agent following `plugins/arch-compliance/skills/acf-approve/SKILL.md:21` (*"Run `acf-allow --fingerprint <hex>` once"*) under Antigravity's `Turbo` preset or under `Default` when a user's `command(...)` allow rule covers the invocation *(external, `https://antigravity.google/docs/permissions.md`: "Commands outside the sandbox prompt for your approval unless already allowed or denied by a `command` rule")*—or on another unhooked Agent-Skills harness—reaches `write_approval` and writes `~/.acf/approvals.json` with no user prompt, breaching `config/architecture/ARCHITECTURE.md:180-188` (*"the user's answer is the approval"*).
146:   - Unlike Claude Code, where `approval_prompt.py` also intercepts file-edit tools and shell commands naming `approvals.json`, unhooked harnesses ship no `PreToolUse` store guard. A determined agent whose harness permissions allow unrestricted command execution or writes outside the workspace (`Turbo`, `write_file(...)` on `~/.acf/`, or a `command(...)` allow rule covering Python/PTY allocation; *external, `https://antigravity.google/docs/permissions.md`: "Commands outside the sandbox prompt for your approval unless already allowed or denied by a `command` rule"*) could allocate a pseudo-terminal (`pty` / ConPTY), call `acf.approval.write_approval` from Python, or edit `~/.acf/approvals.json` directly.
```

### C11 (premise, load-bearing, UNPROVEN): preset-independent blocking rested on `ANTIGRAVITY_AGENT=1`

**Resolution (mechanism).**
- Decision 4 (§3, §5.3) replaces `ANTIGRAVITY_AGENT == "1"` with `not _interactive_terminal()` (`sys.stdin.isatty() and sys.stdout.isatty()`) whenever `CLAUDE_CODE_CHILD_SESSION != "1"`.
- §6.1 pins both in-process `_REAL_INTERACTIVE_TERMINAL` truth-table cases and a real piped subprocess invocation (`subprocess.run([sys.executable, "-m", "acf.cli_allow", ...], capture_output=True)`), independent of Antigravity presets or environment variables.

Falsifier (subprocess stdio TTY check in Python):

```
$ python -c "import subprocess, sys; r=subprocess.run([sys.executable, '-c', 'import sys; print(sys.stdin.isatty(), sys.stdout.isatty())'], capture_output=True, text=True, check=True); print(r.stdout.strip())"
False False
```

### C12 (premise, load-bearing, REFUTED): `--mode worktree` scans only unstaged tracked edits, missing committed, staged, and untracked files

**Resolution (mechanism).**
- Every hookless pre-completion `acf-check-diff` site (§2.1 Option A, §3 Decision 2 & 3, §4, §5.2 item 3, §5.4 Step 6c, §7, §8 item 2) now requires checking `git status --porcelain` (staging or inspecting untracked files) and running `acf-check-diff --base origin/<default-branch> --call-site precommit` for committed branch work, plus `--mode staged --call-site precommit` and `--mode worktree --call-site precommit` when uncommitted changes exist.

Falsifier (`_diff_args` and `changed_files` on this branch, where commits exist and the working tree has no unstaged tracked diff on committed files):

```
$ python -c "from pathlib import Path; from acf.diff import _diff_args, changed_files; print('worktree:', _diff_args('worktree', None)); print('staged:', _diff_args('staged', None)); print('base:', _diff_args('worktree', 'origin/main')); print('branch changed:', changed_files(Path('.'), base='origin/main'))"
worktree: []
staged: ['--cached']
base: ['origin/main...HEAD']
branch changed: ['docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md', 'docs/reviews/adr_runs/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP_v1_2026-11-29.md', 'docs/reviews/adversarial_design_ledger.jsonl']
```

### C18 (premise, load-bearing, REFUTED): false claim that all four skills dispatch via `dispatching-parallel-agents` and have no Claude-specific tool/model assumptions

**Resolution (mechanism & precision).**
- §1.1 item 5 states the exact dispatch and tool usage of each skill: `adversarial-design-review/SKILL.md:196-206` and `architecture-review/SKILL.md:118, 185` dispatch via `superpowers:dispatching-parallel-agents` with Claude tool names (`Read`, `Grep`, `Glob`, read-only `Bash`) and `auditor_model`; `post-merge-housekeeping/SKILL.md:60` dispatches inline and uses `git`, optional `gh`, and PowerShell/POSIX process checks; `responding-to-adversarial-review/SKILL.md:83-87, 247` dispatches inline and names `superpowers:receiving-code-review`; and `adversarial-design-review/SKILL.md` (`25,901` bytes) + `post-merge-housekeeping/SKILL.md` (`28,548` bytes) exceed Antigravity's `24,000`-byte inline skill-body limit (`antigravity_probe.out:34-42`).
- Decision 2 (§3, §5.1) adds item 2 to `plugins/arch-compliance/rules/AGENTS.md` instructing Antigravity to read activated `arch-compliance` `SKILL.md` files in full with `read_file`, and Decision 5 / §4 / §5.5 (`docs/guides/SUPERPOWERS_COMPLEMENT.md`) document the exact Antigravity `invoke_subagent` boundary (`research` vs `self` + controller `git status --porcelain` verification, and `"inherit"`/`"pro"` model tiers alongside concrete `auditor_model` strings).

Falsifier (grep for `dispatching-parallel-agents` and skill byte sizes):

```
$ git grep -n "dispatching-parallel-agents" plugins/arch-compliance/skills/
plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:197:`superpowers:dispatching-parallel-agents`. Each agent receives its own prompt file
plugins/arch-compliance/skills/architecture-review/SKILL.md:118:Use `superpowers:dispatching-parallel-agents`. Each auditor receives its rendered rule
$ python -c "from pathlib import Path; [print(p.parent.name, p.stat().st_size) for p in sorted(Path('plugins/arch-compliance/skills').glob('*/SKILL.md'))]"
acf-approve 2183
acf-mandate 5987
acf-setup 15463
adversarial-design-review 26106
architecture-review 15383
post-merge-housekeeping 28865
responding-to-adversarial-review 11689
```

### C21 (root_cause, load-bearing, REFUTED): omitted gate/audit skill differences and `agy plugin import claude`

**Resolution (mechanism & precision).**
- §1.1 now states all five gaps, including:
  - Item 2: why `agy plugin import claude` fails to serve ACF (`changelog.md:2266` converts `PreToolUse` / `PostToolUse` matchers such as `Bash` → `run_command` and skips `SubagentStart`, while `approval_prompt.py:34-35, 51-64, 72-80, 97-99` checks `payload.get("tool_name")` against `("Bash", "PowerShell")`, returning `False` / exit `0` on `"run_command"`, emits Claude's `hookSpecificOutput` JSON, and exits `2` where Antigravity hooks fail open per `build-plugins.md:461`).
  - Item 5: the subagent allowlist/model differences and the `24,000`-byte inline skill-body truncation (`antigravity_probe.out:34-42`).
- Decision 1 (§3), §5.4 Step 1, and §5.5 (`README.md`) explicitly warn against `agy plugin import claude`.

Falsifier (`approval_prompt.py` behavior when handed an Antigravity-mapped `tool_name: "run_command"` payload):

```
$ python -c "import subprocess, sys, json; p=subprocess.run([sys.executable, 'plugins/arch-compliance/hooks/approval_prompt.py'], input=json.dumps({'tool_name': 'run_command', 'tool_input': {'command': 'acf-allow --fingerprint abc'}}), capture_output=True, text=True); print('rc:', p.returncode, 'stdout:', repr(p.stdout), 'stderr:', repr(p.stderr))"
rc: 0 stdout: '' stderr: ''
```

### C23 (deletion, load-bearing, REFUTED): bare `/adversarial-design-review` and `responding-to-adversarial-review` are not Claude Code's documented plugin namespace

**Resolution (mechanism).**
- Decision 3 (§3) and §5.2 item 1 keep the namespaced forms `/arch-compliance:adversarial-design-review <spec>` and `arch-compliance:responding-to-adversarial-review` (`CLAUDE.md:15, 20`), quoting both `https://code.claude.com/docs/en/skills.md` (*"Both load, because plugin skills are namespaced as `/plugin-name:skill-name`"*) and `https://antigravity.google/docs/customization-discovery.md` (*"Skills from a plugin are named `<plugin>:<skill>`, so they don’t conflict with your other skills"*).

Falsifier (verify `CLAUDE.md:15, 20` and v2 spec §5.2 item 1 preserve the `arch-compliance:` prefix):

```
$ sed -n '15p;20p' CLAUDE.md
- **Brainstorming terminal state:** `/arch-compliance:adversarial-design-review <spec>`,
  `arch-compliance:responding-to-adversarial-review`; the re-run scope follows the
$ grep -n "arch-compliance:adversarial-design-review" docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md
126:   - Move `CLAUDE.md:1-40` into root `AGENTS.md`, keeping qualified plugin skill names (`/arch-compliance:adversarial-design-review <spec>` and `arch-compliance:responding-to-adversarial-review`), which match both Claude Code *(external, `https://code.claude.com/docs/en/skills.md`: "Both load, because plugin skills are namespaced as `/plugin-name:skill-name`")* and Antigravity *(external, `https://antigravity.google/docs/customization-discovery.md`: "Skills from a plugin are named `<plugin>:<skill>`, so they don’t conflict with your other skills")*, adding the hookless pre-completion diff-gate and subagent-propagation rules, and defining `<INSTALL_PATH>` as the external path the harness actually loads so worktree runs never compare a checkout against itself (§5.2).
192:1. Keep the namespaced skill identifiers `/arch-compliance:adversarial-design-review <spec>` and `arch-compliance:responding-to-adversarial-review` (`CLAUDE.md:15`, `:20`), which match plugin skill naming in both Claude Code and Antigravity (§3 Decision 3).
263:     - Declared spec and plan directories; and, **only when `<host>/config/architecture/ARCHITECTURE.md` requires the adversarial-design-review gate**, a pointer to run `/arch-compliance:adversarial-design-review` between `brainstorming` and `writing-plans` (`config/architecture/ARCHITECTURE.md` remains the one owner of that requirement).
335:- `tests/test_self_host.py` gains `test_agents_md_and_claude_md_single_source`: asserts root `AGENTS.md` exists, names `config/architecture/ARCHITECTURE.md`, `config/architecture/mandates.yml`, `docs/design/`, `docs/plans/`, `/arch-compliance:adversarial-design-review`, `scripts/check_installed_skills.py`, and `--base origin/main --call-site precommit`, and asserts `CLAUDE.md` stripped equals `"@AGENTS.md"`.
```

### C24 (mandate, load-bearing, REFUTED — covers lines 17 and 29): `rules/AGENTS.md` and `<host>/AGENTS.md` restated the same four rules (`## Single point of definition`)

**Resolution (mechanism).**
- `plugins/arch-compliance/rules/AGENTS.md` (§3 Decision 2, §5.1) is shrunk to two Antigravity-plugin-only items: (1) when `.acf/enabled` exists, read and follow `config/architecture/ARCHITECTURE.md`, `config/architecture/mandates.yml`, and `<host>/AGENTS.md` (otherwise take no ACF action unless running `/acf-setup`); and (2) read activated `arch-compliance` `SKILL.md` files in full via `read_file` to avoid `24,000`-byte truncation. It restates zero rules from `<host>/AGENTS.md` or `ARCHITECTURE.md`.
- §5.5 (`config/architecture/ARCHITECTURE.md:302-333`, `## Single point of definition`) explicitly records the two intentional cross-surface copies: (1) the three-manifest version literal (pinned by `test_antigravity_plugin.py`) and (2) the host-doctrine-wins override sentence in `constraints_template.md:4` (for Claude `SubagentStart`) and `<host>/AGENTS.md` (for main sessions and hookless harnesses).

Falsifier (inspect exact `rules/AGENTS.md` block in §5.1):

```
$ sed -n '183,188p' docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md
```markdown
# Architecture Compliance Framework (ACF) — Plugin Activation

1. **Repository activation (`.acf/enabled`):** When `.acf/enabled` exists in the active repository root, read `config/architecture/ARCHITECTURE.md`, `config/architecture/mandates.yml`, and the repository's `AGENTS.md` (when present) before substantive work, and follow them. When `.acf/enabled` is absent, take no ACF action unless the user invokes `/acf-setup`.
2. **Full skill reads:** When activating a skill from `arch-compliance`, read its `SKILL.md` file in full with `read_file` rather than relying on an inline skill body preview that truncates past `24,000` bytes.
```
```

### C25 (mandate, load-bearing, UNPROVEN): `**Trust boundary.**` rested on `ANTIGRAVITY_AGENT=1`, omitted store-write and generic-harness residuals, and gave no exact replacement wording

**Resolution (mechanism & precision).**
- `cli_allow.py` (§5.3) now enforces positive-evidence TTY gating (`_interactive_terminal()`), closing the default-allow gap across both Antigravity and generic unhooked Agent-Skills harnesses (`antigravity_probe.out:7-9, 106-108`).
- §5.5 (`config/architecture/ARCHITECTURE.md:180-193`) supplies the exact replacement wording for `**Trust boundary.**`, explicitly naming both positive-evidence channels AND the residual on harnesses without `PreToolUse` (where direct `~/.acf/approvals.json` writes or PTY allocation are governed by the harness's sandbox and tool permissions).

Falsifier (verify exact replacement doctrine wording in §5.5):

```
$ grep -n "Trust boundary\." docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md
301:| `config/architecture/ARCHITECTURE.md:180-193` (`**Trust boundary.**`) | Replace the single sentence *"An agent may start `acf-allow --fingerprint`; the plugin's PreToolUse hook makes it prompt, and the user's answer is the approval."* inside `:185-186` (preserving *"and files match."* before it and *"The PostToolUse hook also needs `.acf/enabled`; without an approval it runs the built-ins and reports the skipped host rows, and the diff gate refuses."* at `:186-188`) with: *"In Claude Code (`CLAUDE_CODE_CHILD_SESSION == '1'`), an agent may start `acf-allow --fingerprint` (or `--revoke`); the plugin's PreToolUse hook makes it prompt (and guards file-tool and shell writes to `~/.acf/approvals.json`), and the user's answer is the approval. Outside `CLAUDE_CODE_CHILD_SESSION == '1'`, `acf-allow` requires an interactive terminal (`sys.stdin.isatty() and sys.stdout.isatty()`) and refuses non-interactive agent subprocesses; on harnesses without the PreToolUse hook, the user runs `acf-allow --fingerprint` in their own terminal, and direct writes to `~/.acf/approvals.json` or PTY allocation are governed by the harness's own sandbox and tool permissions."* Keep `:193` test list (`test_cli_allow.py` already listed). |
```

### C26 (mandate, REFUTED): false attribution of Approach 2 rejection to `## One owner for host paths`

**Resolution (precision).**
- §2.2 Approach 2 drops the false citation to `## One owner for host paths` (`config/architecture/ARCHITECTURE.md:117-120`) and states the actual trade-off: avoiding shipping and testing Antigravity-specific `~/.gemini/` config-mutation code in Python for a one-time 5-line JSON file edit.

Falsifier (verify `One owner for host paths` is absent from §2.2):

```
$ sed -n '98,105p' docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md
| Approach | What it trades | Outcome |
| --- | --- | --- |
| **1. Dual-manifest inside `plugins/arch-compliance/` supporting both live-clone `~/.gemini/config/plugins.json` registration and `agy plugin install ./plugins/arch-compliance`.** | Adds two static files (`plugins/arch-compliance/.antigravity-plugin/plugin.json` and `plugins/arch-compliance/rules/AGENTS.md`). Works across Antigravity App, IDE, and CLI even when `agy` is not on `PATH`, avoids writing editor-config mutation code in Python, and passes `agy plugin validate` (`antigravity_probe.out:13`). | **Chosen** by the user, 2026-11-29. |
| 2. Add an `acf-install` Python console script that edits `~/.gemini/config/plugins.json`. | Saves editing a 5-line JSON file once per machine, at the cost of shipping and testing Antigravity-specific `~/.gemini/` config-mutation code for a one-time setup step. | Rejected (unnecessary tool-specific code). |
```

### C27 (mandate, load-bearing, REFUTED — covers lines 19 and 31): relative `plugins/arch-compliance` self-comparison in `check_installed_skills.py` and unmentioned tag duty in `## Release discipline`

**Resolution (mechanism).**
- §5.2 item 2 defines `<INSTALL_PATH>` as the external directory the harness actually loads—for live-clone `plugins.json`, `<entry-path>/arch-compliance` using the absolute `"path"` entry in `~/.gemini/config/plugins.json` (never a relative `plugins/arch-compliance`), so running from a linked worktree compares the worktree against the registered checkout Antigravity loads (§7 row 4).
- Test `6.2(5)` (self-comparison) is deleted, Acceptance 3 (§8) stages an external copy outside the worktree and verifies both exit `0` (identical) and exit `1` (1-byte drift), and §5.5 (`config/architecture/ARCHITECTURE.md:288-300`) explicitly preserves the post-merge `v<version>` tag duty and updates line `:300`.

Falsifier (`differing_files` on a separate external copy before and after a 1-byte drift edit):

```
$ python -c "import importlib.util, shutil, tempfile; from pathlib import Path; wt=Path('.'); s=importlib.util.spec_from_file_location('c','scripts/check_installed_skills.py'); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); td=Path(tempfile.mkdtemp()); ext=td/'arch-compliance'; shutil.copytree(wt/'plugins/arch-compliance/skills', ext/'skills'); print('clean:', m.differing_files(ext, wt)); p=ext/'skills/adversarial-design-review/SKILL.md'; p.write_text(p.read_text('utf-8')+'\n', 'utf-8'); print('drifted:', m.differing_files(ext, wt)); shutil.rmtree(td)"
clean: []
drifted: ['skills/adversarial-design-review/SKILL.md']
```

### C29 (mandate, REFUTED): recipe-less `"only"` / `"every"` quantifiers (`## No completeness claims`)

**Resolution (precision).**
- Removed `"live only in CLAUDE.md and Claude hooks"` (§1.1 item 3 now explicitly cites `config/architecture/ARCHITECTURE.md:13-15` and `:292-295`), removed `"every teammate and every AGENTS.md-reading tool"`, and replaced `"under every preset"` with the enumerated list of Antigravity's four documented presets (`Default`, `Auto`, `Request Review`, `Turbo`).
- Added `## High-frequency misses` (`:341-352`) to Governing mandates, and swept the entire v2 spec in `## Sentence-type sweep` below.

Falsifier (grep for the refuted phrases and WARN-lane patterns across v2 spec):

```
$ python -c "import re; t=open('docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md', encoding='utf-8').read(); print('live only:', 'live only' in t); print('under every preset:', 'under every preset' in t); print('every teammate:', 'every teammate' in t); print('agg warn:', re.findall(r'[0-9]+ (hits|rows|sites|consumers|classes|owners|intersects)', t, re.I))"
live only: False
under every preset: False
every teammate: False
agg warn: []
```

### C33 (shape_fit, load-bearing, REFUTED): `rules/AGENTS.md` repeated `constraints_template.md:4`, cleared-outcome list, and `<host>/AGENTS.md` rules

**Resolution (mechanism).**
- `plugins/arch-compliance/rules/AGENTS.md` (§5.1) now holds only the `.acf/enabled` activation pointer and the `read_file` full-skill-read rule—it contains no override sentence, no cleared-outcome list, no subagent-propagation text, and no `acf-check-diff` command.
- `<host>/AGENTS.md` (§5.4 Step 6c) carries no cleared-outcome list (it points to `/arch-compliance:adversarial-design-review` only when `<host>/config/architecture/ARCHITECTURE.md` requires the gate, leaving cleared outcomes to the gate skill), and `ARCHITECTURE.md` `## Single point of definition` (§5.5) records the override pointer in `constraints_template.md:4` and `<host>/AGENTS.md`.

Falsifier (verify `rules/AGENTS.md` in §5.1 contains none of `CLEARED`, `acf-check-diff`, or `Superpowers`):

```
$ python -c "t=open('docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md', encoding='utf-8').read().splitlines(); block='\n'.join(t[182:188]); print(block); assert all(w not in block for w in ('CLEARED', 'acf-check-diff', 'Superpowers', 'adr.yml'))"
```markdown
# Architecture Compliance Framework (ACF) — Plugin Activation

1. **Repository activation (`.acf/enabled`):** When `.acf/enabled` exists in the active repository root, read `config/architecture/ARCHITECTURE.md`, `config/architecture/mandates.yml`, and the repository's `AGENTS.md` (when present) before substantive work, and follow them. When `.acf/enabled` is absent, take no ACF action unless the user invokes `/acf-setup`.
2. **Full skill reads:** When activating a skill from `arch-compliance`, read its `SKILL.md` file in full with `read_file` rather than relying on an inline skill body preview that truncates past `24,000` bytes.
```
```

### C35 (shape_fit, load-bearing, REFUTED): `rules/AGENTS.md` item 2 and Step 6c made `adr.yml` existence the spec-gate trigger instead of host doctrine

**Resolution (mechanism).**
- `rules/AGENTS.md` no longer mentions `adr.yml` or `adversarial-design-review` (§5.1).
- `/acf-setup` Step 6c (§5.4 item 4) drops the question asking whether `adr.yml` gates `brainstorming` → `writing-plans`; instead, `<host>/config/architecture/ARCHITECTURE.md` remains the one owner of whether `adversarial-design-review` is mandatory (`adversarial-design-review/SKILL.md:3`), and Step 6c includes the `/arch-compliance:adversarial-design-review` pointer in `<host>/AGENTS.md` only when `<host>/config/architecture/ARCHITECTURE.md` requires it.

Falsifier (verify `adr.yml` is never used as a trigger in v2 spec):

```
$ git grep -n "adr\.yml" docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md || echo "exit=$?"
exit=1
```

### C36 (sweep, load-bearing, REFUTED): §5.5 recipes missed `posttooluse_gate.py:160`, `approval.py:193`, `installed_plugins.json`, and `ARCHITECTURE.md:300`

**Resolution (mechanism & sweep).**
- §5.3 adds `APPROVAL_CHANNEL_TEXT` in `acf.approval` and updates both `approval.py:192-194` and `posttooluse_gate.py:135, 158-161` (pinned in `test_hooks.py:545-561`, §6.1).
- §5.5 widens the recipes to behavioral patterns (`permission prompt`, `Never approve another way`, `CLAUDE\.md`, `installed_plugins\.json`, `installPath`, `Claude Code` across the repo), accounts for hook-internal Claude files and historical `README.md:116-163` notes, and adds explicit rows for `ARCHITECTURE.md:3-15`, `:239-247`, `:288-300` (including `:300`), and `:302-333`.

Falsifier (run the §5.5 behavioral recipes and confirm every known site appears):

```
$ git grep -n "permission prompt\|Never approve another way" -- ":!docs/reviews" ":!docs/plans" ":!docs/design" ":!plugins/arch-compliance/tests" ":!tests"
README.md:32:| `/acf-approve` | Approve host detectors for the repository at a Claude Code permission prompt, after a review the agent posts (`acf-approval-status` prints the review without writing) |
README.md:65:`acf-check-diff` scans git-changed `.py` / `.ts` / `.tsx` against the host mandate registry, and host guards see every changed file inside the repository. `--call-site {ci,precommit}` is required: the gates run the active rows whose `call_sites` declare that site. `BLOCK` findings exit non-zero. In CI use `--base` — a fresh checkout has an empty staged/worktree diff. A registry with host rows runs them only after the user has reviewed the detector files and approved them through `acf-approve`, answering a permission prompt (stored in `~/.acf/approvals.json`, one entry per repository), or, for `acf-check-diff`, when the invocation passes `--trusted-checkout`, which CI workflows pass because the workflow file is the opt-in (the check-diff action passes it by default); without either, the diff gate refuses.
README.md:111:- **PreToolUse** (`Bash|PowerShell|Write|Edit|MultiEdit|NotebookEdit`) — `approval_prompt.py` forces a permission prompt around any shell command that mentions approval (`acf-allow`, `acf.cli_allow`) and any file tool aimed at `~/.acf/approvals.json`, and denies them in `bypassPermissions` mode, where no prompt is shown. It runs in every repository whatever `.acf/enabled` says, and it is registered with `"onFailure": "block"`, so a crash or timeout blocks the call instead of passing it; that setting needs Claude Code v2.1.295 or later.
README.md:119:- The approval is given at a Claude Code permission prompt. An agent prepares the review with `acf-approval-status` (read-only: key and scope, state, rows, files with SHA-256, the fingerprint, and the limit on imported helpers) and runs `acf-allow --fingerprint <hex>`; your Allow is the approval, your Deny ends it. `acf-allow` refuses, writing nothing, unless the current fingerprint equals `<hex>`. `/acf-approve` is the procedure.
docs/guides/SUPERPOWERS_COMPLEMENT.md:89:Plugin hooks live under `plugins/arch-compliance/hooks/hooks.json` and invoke `python` — ensure `python` on PATH is Python 3.11+ with the `acf` package installed. ...
plugins/arch-compliance/hooks/approval_prompt.py:2:"""PreToolUse hook: force a permission prompt around ACF approval.
plugins/arch-compliance/hooks/approval_prompt.py:5:permission prompt lets it run. This hook returns ``ask`` for a shell command that
plugins/arch-compliance/hooks/approval_prompt.py:38:    "ACF approval needs your answer at a permission prompt, which bypass mode skips. "
plugins/arch-compliance/hooks/hooks.json:2:  "description": "ACF PreToolUse approval prompt (forces a permission prompt around approval, in every repository whatever .acf/enabled says; fails closed)...
plugins/arch-compliance/hooks/posttooluse_gate.py:160:            "the user approves at a permission prompt. Never approve another way."
plugins/arch-compliance/python/acf/approval.py:193:        "a review for the user, then acf-allow --fingerprint at a permission prompt the "
plugins/arch-compliance/python/acf/cli_allow.py:5:Claude Code permission prompt approves; ``--fingerprint`` binds that answer to the
plugins/arch-compliance/skills/acf-approve/SKILL.md:8:Host detector rows (`detector: <path>.py:<callable>`) run only with a per-user approval. ...
plugins/arch-compliance/skills/acf-approve/SKILL.md:21:4. Run `acf-allow --fingerprint <hex>` once, with the fingerprint from step 1. The user answers the permission prompt. ...
plugins/arch-compliance/skills/acf-setup/SKILL.md:197:| `PreToolUse` (`Bash\|PowerShell\|Write\|Edit\|MultiEdit\|NotebookEdit`) | `hooks/approval_prompt.py` | Force a permission prompt around any approval command or edit of the per-user approval store, in every repository whatever `.acf/enabled` says; fails closed |
$ git grep -n "plugin\.json\|installed_plugins\.json\|installPath" -- ":!docs/reviews" ":!docs/plans" ":!docs/design"
CLAUDE.md:23:  (`INSTALL_PATH` is the plugin's `installPath` in
CLAUDE.md:24:  `~/.claude/plugins/installed_plugins.json`). The rule and what to do on a mismatch are
SECURITY.md:10:Include the plugin version (`plugins/arch-compliance/.claude-plugin/plugin.json`),
config/architecture/ARCHITECTURE.md:291:`plugins/arch-compliance/.claude-plugin/plugin.json` and `pyproject.toml`. Before a gate
scripts/check_installed_skills.py:5:INSTALL_PATH is the installed plugin's directory (the `installPath` that
scripts/check_installed_skills.py:6:`~/.claude/plugins/installed_plugins.json` records). Every file under this clone's
```

### C37 (sweep, load-bearing, REFUTED): missing `Supersedes:` header block for prior specs

**Resolution (precision).**
- Added a `**Supersedes:**` block in the spec header (`:7-16`) naming every superseded clause in `docs/design/HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md` (Decision 3 `:114`, Decision 5 `:130-131`, §5.3 item 2 `:230`, §5.5 `:272-273`, §5.6 step 4 `:287`) and `docs/design/PLUGIN_SELF_HOSTING_AND_DOCTRINE.md` (§5.3 `:333-348`). `docs/design/ADR_GATE_HOST_CONTRACT.md:190` is no longer contradicted because host doctrine remains the sole spec-gate trigger (see C35).

Falsifier (verify cited lines in the two superseded specs):

```
$ sed -n '114p;130,131p;230p;272,273p;287p' docs/design/HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md
3. **An agent may start `acf-allow`, and only the user's answer at a Claude Code permission prompt lets it run.**
   - When Claude Code started the process, `acf-allow` without `--fingerprint` is refused. Claude Code is detected by `CLAUDE_CODE_CHILD_SESSION` being `1`. *(external, env-vars.md: set only by Claude Code for its Bash, PowerShell, Monitor, hook and status-line subprocesses.)*
   - A person at their own terminal runs `acf-allow` as today.
2. **Refusal under Claude Code.** When `os.environ.get("CLAUDE_CODE_CHILD_SESSION") == "1"` and neither `--fingerprint` nor `--revoke` is given: stderr `acf: run from Claude Code, acf-allow needs --fingerprint: run acf-approval-status and pass the fingerprint it prints, or run acf-allow in a terminal outside Claude Code`, exit `1`.
- `require_approval` (`approval.py:149-154`): `host detectors need approval: <reason>; rows: <ids>. Ask the user to approve them: follow the acf-approve skill (acf-approval-status, a review for the user, then acf-allow --fingerprint at a permission prompt the user answers). A CI workflow, or a run with --mandates naming another file, passes --trusted-checkout.`
- The hook's notice (`posttooluse_gate.py:150-155`): `acf: host detectors not run: <reason>; rows skipped: <ids>. To have them run, follow the acf-approve skill; the user approves at a permission prompt. Never approve another way.`
4. Run `acf-allow --fingerprint <hex>` once. The user answers the prompt.
$ sed -n '333p' docs/design/PLUGIN_SELF_HOSTING_AND_DOCTRINE.md
### 5.3 Session process (`CLAUDE.md`) and the byte check
```

### C38 (mechanism_justification, load-bearing, REFUTED): vendor-variable denylist left default-allow instead of positive-evidence gating

**Resolution (mechanism).**
- §1.1 (`Spec kinds: defect, feature`), §2.1 Option A, §3 Decision 4, §5.3, and §6.1 adopt positive-evidence gating in `cli_allow.py`: `acf-allow` runs only when `(CLAUDE_CODE_CHILD_SESSION == "1" and (args.fingerprint is not None or args.revoke))` or `(CLAUDE_CODE_CHILD_SESSION != "1" and _interactive_terminal())`, refusing all non-interactive callers outside `CLAUDE_CODE_CHILD_SESSION == "1"`.
- An AST sweep across `git ls-files '*.py'` verifies that only `test_cli_allow.py:22` and `test_cli_approval_status.py:14` import `acf.cli_allow`, both covered by `plugins/arch-compliance/tests/conftest.py`.

Falsifier (AST sweep of `cli_allow` importers across all tracked Python files):

```
$ python -c "import ast, subprocess; from pathlib import Path; [print(f, n.lineno, n.module, [a.name for a in n.names]) for f in subprocess.run(['git','ls-files','*.py'],capture_output=True,text=True,check=True).stdout.splitlines() for n in ast.walk(ast.parse(Path(f).read_text('utf-8'))) if isinstance(n, ast.ImportFrom) and n.module and 'cli_allow' in n.module]"
plugins/arch-compliance/tests/test_cli_allow.py 22 acf.cli_allow ['main']
plugins/arch-compliance/tests/test_cli_approval_status.py 14 acf.cli_allow ['main']
```

### C39 (mechanism_justification, load-bearing, REFUTED): Option A's compensating control `--mode worktree` missed committed, staged, and untracked work

**Resolution (mechanism).**
- §2.1 Option A, §4, §5.2 item 3, §5.4 Step 6c, §7 row 1, and §8 item 2 replace `--mode worktree` alone with `git status --porcelain` (for untracked files) plus `acf-check-diff --base origin/<default-branch> --call-site precommit` (committed branch work) and `--mode staged` / `--mode worktree` when uncommitted changes exist, alongside `pre-push` and PR CI.
- §2.1 Option C also records `PreToolUse` `"overwrite"` on `invoke_subagent` (`hooks.md:318`).

Falsifier (live `acf-check-diff --base origin/main --call-site precommit` execution on this branch):

```
$ PYTHONUTF8=1 python -m acf.cli_check_diff --repo . --base origin/main --call-site precommit; echo "rc=$?"
No findings.
rc=0
```

### C42 (implementability, load-bearing, REFUTED — covers lines 26 and 33): schema key list and `name` regex in §6.2 did not match the served schema `https://antigravity.google/schemas/v1/plugin.json`

**Resolution (mechanism — test specification).**
- §5.1 and §6.2 item 1 now list the exact `properties` keys served at `https://antigravity.google/schemas/v1/plugin.json` (`$schema`, `name`, `displayName`, `display_name`, `description`, `version`, `disabled`, `logo`, `suggestedPrompts`, `suggested_prompts`, `skills`, `author`, `homepage`, `repository`, `license`, `keywords`, `extensions`, `source`, `sourcePath`, `source_path`), its `name` pattern `^[a-zA-Z0-9_-]+$`, and `agy plugin validate --strict`'s kebab-case rule (`"arch-compliance"`).

Falsifier (fetch `https://antigravity.google/schemas/v1/plugin.json` and compare its `properties` keys and `name` pattern):

```
$ python -c "import json, urllib.request; s=json.loads(urllib.request.urlopen(urllib.request.Request('https://antigravity.google/schemas/v1/plugin.json', headers={'User-Agent':'Mozilla/5.0'}), timeout=15).read().decode('utf-8')); print('keys:', list(s['properties'].keys())); print('pattern:', s['properties']['name']['pattern']); print('additionalProperties:', s['additionalProperties'])"
keys: ['$schema', 'name', 'displayName', 'display_name', 'description', 'version', 'disabled', 'logo', 'suggestedPrompts', 'suggested_prompts', 'skills', 'author', 'homepage', 'repository', 'license', 'keywords', 'extensions', 'source', 'sourcePath', 'source_path']
pattern: ^[a-zA-Z0-9_-]+$
additionalProperties: False
```

### C52 (implementability, load-bearing, UNPROVEN — covers lines 27 and 34): `read_file(~/.acf/approvals.json)` used `~`, which is non-absolute

**Resolution (mechanism).**
- Executed `agy --sandbox` in `antigravity_probe.py`: `read_file(~/.acf/approvals.json)` fails immediately with `sandbox configuration error: readonly ~/.acf/approvals.json: non-absolute file path.` (`antigravity_probe.out:115-124`), and drive-less `read_file(/Users/<user>/.acf/approvals.json)` on Windows fails identically (`antigravity_probe.out:127-136`), while drive-prefixed `read_file(C:/Users/<user>/.acf/approvals.json)` passes path validation (`antigravity_probe.out:139-148`).
- The `read_file(~/.acf/approvals.json)` offer is removed. §5.4 Step 7 and §7 row 2 document the full sandbox boundary accurately: user-profile paths outside the workspace (editable `acf` checkout, virtualenv, linked-worktree git common directory, and `<home>/.acf/approvals.json`, which reads as `MISSING` when hidden) require running `acf-check-diff` / `acf-approval-status` outside the sandbox or mounting those paths via absolute `read_file(<abs-path>)` grants (drive-prefixed `C:/Users/...` on Windows).

Falsifier (`antigravity_probe.out` sandbox runs):

```
$ python -c "import json; d=json.load(open('docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out', encoding='utf-8')); [print(r['variant'], '->', r['tool_steps'][0]['output'].splitlines()[0]) for r in d['cli_runs'][1:]]"
sandbox_tilde_grant -> Command failed to run: sandbox configuration error: readonly ~/.acf/approvals.json: non-absolute file path.
sandbox_posix_no_drive_grant -> Command failed to run: sandbox configuration error: readonly <home_no_drive>/.acf/approvals.json: non-absolute file path.
sandbox_drive_letter_grant -> Command failed to run: connecting to sandbox server: EOF.
```

### C53 (implementability, load-bearing, REFUTED — covers lines 28 and 35): test `6.2(5)` and Acceptance 3 compared `plugins/arch-compliance` against the same clone and could never fail

**Resolution (mechanism — test & acceptance specification).**
- Deleted test `6.2(5)` (`tests/test_check_installed_skills.py:41` already pins two distinct identical trees, one changed byte, and one missing file) and replaced Acceptance 3 (§8) with staging a temporary external copy outside the worktree, verifying both exit `0` when identical and exit `1` after a 1-byte edit.
- Widened `test_adr_skill_invariants.py:44-50` across all subdirectories of `plugins/arch-compliance/skills/` with `yaml.safe_load`, and added `SKILLS.parent / "rules" / "AGENTS.md"` to `FILES` in `test_adr_skill_prose.py:16-22`.

Falsifier (verify `yaml.safe_load` frontmatter across all `plugins/arch-compliance/skills/` directories and absence of `differing_files` from §6.2):

```
$ python -c "import yaml; from pathlib import Path; skills=Path('plugins/arch-compliance/skills'); dirs=[d for d in sorted(skills.iterdir()) if d.is_dir()]; [yaml.safe_load((d/'SKILL.md').read_text('utf-8').split('---\n',2)[1])['name']==d.name or (_ for _ in ()).throw(AssertionError(d)) for d in dirs]; print('validated:', [d.name for d in dirs])"
validated: ['acf-approve', 'acf-mandate', 'acf-setup', 'adversarial-design-review', 'architecture-review', 'post-merge-housekeeping', 'responding-to-adversarial-review']
$ git grep -n "differing_files" docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md || echo "exit=$?"
exit=1
```

### Unanchored blocking line 36

> `[compliance] The hookless pre-completion gate `acf-check-diff --mode worktree --call-site precommit` cannot see the work it gates: worktree mode is plain `git diff` (unstaged tracked edits), so after normal per-task commits, or for staged or untracked new files, per-file rows scan an empty diff and print 'No findings.' with exit 0, though the rule tells agents to run it before claiming branch verification complete and section 7 uses it as the mitigation for the missing PostToolUse hook; `--base origin/<default>` would be needed for committed work. (plugins/arch-compliance/python/acf/diff.py:95-101; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:160; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:291)`

**Resolution (mechanism).**
- Answered together with C12 and C39: `rules/AGENTS.md` drops the pre-completion rule (§5.1), and `<host>/AGENTS.md` (§5.4 Step 6c), root `AGENTS.md` (§5.2 item 3), §4, §7 row 1, and §8 item 2 require checking `git status --porcelain` (for untracked files) and running `acf-check-diff --base origin/<default-branch> --call-site precommit` plus `--mode staged` and `--mode worktree` when uncommitted changes exist.

Falsifier (verify `--base origin/` in every pre-completion verification section of v2 spec):

```
$ grep -n "\-\-base origin/" docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md
141:- **No Antigravity lifecycle hooks (`PreToolUse`, `PostToolUse`, `SessionStart`, `PostInvocation`, `Stop`).** Outside Claude Code, constraints reach sessions via `<host>/AGENTS.md` + `plugins/arch-compliance/rules/AGENTS.md`, and Tier-1 violations are caught by the pre-completion `acf-check-diff` sequence (`--base origin/<default-branch> --call-site precommit` for committed branch work, plus `--mode staged --call-site precommit` and `--mode worktree --call-site precommit` when `git status --porcelain` is non-empty, after staging or inspecting untracked files), at `git push` when the host wires the `pre-push` hook (`plugins/arch-compliance/skills/acf-setup/SKILL.md:250-259`), and in pull-request CI (`.github/actions/check-diff/action.yml`).
199:   - Before claiming implementation or branch verification complete, check `git status --porcelain` (staging or inspecting untracked files so new files are not invisible to `git diff`), then run `PYTHONUTF8=1 python -m acf.cli_check_diff --repo . --base origin/main --call-site precommit` (plus `--mode staged --call-site precommit` and `--mode worktree --call-site precommit` when staged or unstaged edits are present).
265:     - When the CLI check above confirmed active `precommit` rows: requirement before claiming implementation or branch verification complete to inspect `git status --porcelain` (so untracked files are staged or checked) and run `acf-check-diff --base origin/<default-branch> --call-site precommit`, plus `--mode staged --call-site precommit` and `--mode worktree --call-site precommit` when uncommitted changes exist (with `PYTHONUTF8=1` noted on Windows when TypeScript mandates are active).
335:- `tests/test_self_host.py` gains `test_agents_md_and_claude_md_single_source`: asserts root `AGENTS.md` exists, names `config/architecture/ARCHITECTURE.md`, `config/architecture/mandates.yml`, `docs/design/`, `docs/plans/`, `/arch-compliance:adversarial-design-review`, `scripts/check_installed_skills.py`, and `--base origin/main --call-site precommit`, and asserts `CLAUDE.md` stripped equals `"@AGENTS.md"`.
348:| Without a `PostToolUse` hook outside Claude Code, an implementer subagent could commit a Tier-1 violation during per-task Superpowers execution, where bare `--mode worktree` (`git diff`) would scan an empty diff. | `<host>/AGENTS.md` (and this repository's `AGENTS.md`) requires passing host mandates into subagent briefs, checking `git status --porcelain` for untracked files, and running `acf-check-diff --base origin/<default-branch> --call-site precommit` (for committed branch work) plus `--mode staged` and `--mode worktree` when uncommitted changes exist; local `pre-push` and PR CI check-diff remain deterministic hard gates. |
358:2. On the clean implementation branch (`git status --porcelain` empty), `PYTHONUTF8=1 python -m acf.cli_check_diff --repo . --base origin/main --call-site ci` and `PYTHONUTF8=1 python -m acf.cli_check_diff --repo . --base origin/main --call-site precommit` both exit `0`.
```

### Unanchored blocking line 37

> `[sweeper] The pre-completion gate that replaces PostToolUse on hookless harnesses (`acf-check-diff --mode worktree --call-site precommit`) runs a bare `git diff`, so it sees only unstaged edits to tracked files; staged, untracked and already committed work is not scanned and the run exits clean at the moment the agent claims completion, especially under commit-per-task Superpowers flows. The existing pre-push and CI shape uses `--base`. (plugins/arch-compliance/python/acf/diff.py:101)`

**Resolution (mechanism).**
- Answered together with C12, C39, and line 36 above: pre-completion verification uses `--base origin/<default-branch> --call-site precommit` (matching `pre-push` at `acf-setup/SKILL.md:252`), plus `git status --porcelain`, `--mode staged`, and `--mode worktree` when uncommitted work is present.

Falsifier (`antigravity_probe.out:109-110` demonstrating `acf-check-diff --repo . --base main --call-site precommit` catching a committed `BLOCK fail-loud.bare-except` violation on a clean working tree):

```
$ python -c "import json; r=json.load(open('docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out', encoding='utf-8'))['cli_runs'][0]['child_result']; print('rc:', r['gate_returncode'], 'stdout:', r['gate_stdout'])"
rc: 1 stdout: BLOCK fail-loud.bare-except app.py:4 Bare except or broad `except Exception` swallows errors
```

### Unanchored blocking line 38

> `mechanism '/acf-setup loose-skill-copy check and warning' has no named producer for the state it handles (a directory in ~/.gemini/config/skills/ has the same resolved skill name as an installed plugin skill and takes precedence over it) — superstition`

**Resolution (mechanism — deletion of element).**
- Deleted the `/acf-setup` Step 1 `~/.gemini/config/skills/` loose-skill check and warning, its `SUPERPOWERS_COMPLEMENT.md` cleanup instruction, and its §7 risk row. Antigravity namespaces plugin skills as `<plugin>:<skill>` (`customization-discovery.md:186`: *"Skills from a plugin are named `<plugin>:<skill>`, so they don’t conflict with your other skills"*), and `AGENTS.md` keeps the `<plugin>:<skill>` names (§5.2 item 1).

Falsifier (confirm `~/.gemini/config/skills` and `loose` are absent from v2 spec):

```
$ git grep -n "config/skills\|loose" docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md || echo "exit=$?"
exit=1
```

### Unanchored blocking line 39

> `[hardening] The pre-completion gate (rule item 4, host AGENTS.md, section 4, section 7, acceptance 2) uses --mode worktree, which is plain `git diff`: staged, committed and untracked changes are not scanned, so after Superpowers' per-task commits it exits 0 without looking at the work; it should be base-scoped plus an uncommitted-work check. (plugins/arch-compliance/python/acf/diff.py:95)`

**Resolution (mechanism).**
- Answered across all five named locations: `rules/AGENTS.md` item 4 is removed (§5.1); `<host>/AGENTS.md` (§5.4 Step 6c), root `AGENTS.md` (§5.2 item 3), §4, §7 row 1, and §8 item 2 all specify base-scoped `--base origin/<default-branch> --call-site precommit` plus `git status --porcelain` / `--mode staged` / `--mode worktree` for uncommitted work.

Falsifier (confirm `--mode worktree` never appears without `--base` alongside it in v2 spec, except in `/acf-setup` Step 8's CLI row-selection probe at `:259`):

```
$ grep -n "\-\-mode worktree" docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md
141:- **No Antigravity lifecycle hooks (`PreToolUse`, `PostToolUse`, `SessionStart`, `PostInvocation`, `Stop`).** Outside Claude Code, constraints reach sessions via `<host>/AGENTS.md` + `plugins/arch-compliance/rules/AGENTS.md`, and Tier-1 violations are caught by the pre-completion `acf-check-diff` sequence (`--base origin/<default-branch> --call-site precommit` for committed branch work, plus `--mode staged --call-site precommit` and `--mode worktree --call-site precommit` when `git status --porcelain` is non-empty, after staging or inspecting untracked files), at `git push` when the host wires the `pre-push` hook (`plugins/arch-compliance/skills/acf-setup/SKILL.md:250-259`), and in pull-request CI (`.github/actions/check-diff/action.yml`).
199:   - Before claiming implementation or branch verification complete, check `git status --porcelain` (staging or inspecting untracked files so new files are not invisible to `git diff`), then run `PYTHONUTF8=1 python -m acf.cli_check_diff --repo . --base origin/main --call-site precommit` (plus `--mode staged --call-site precommit` and `--mode worktree --call-site precommit` when staged or unstaged edits are present).
259:   - Determine whether `precommit` has active `ast` or `guard` rows using the CLI check already prescribed in Step 8 (`acf-check-diff --mode worktree --call-site precommit`, `plugins/arch-compliance/skills/acf-setup/SKILL.md:216`: a `"selects no active"` refusal means no active `precommit` rows; never decide by reading YAML by eye).
265:     - When the CLI check above confirmed active `precommit` rows: requirement before claiming implementation or branch verification complete to inspect `git status --porcelain` (so untracked files are staged or checked) and run `acf-check-diff --base origin/<default-branch> --call-site precommit`, plus `--mode staged --call-site precommit` and `--mode worktree --call-site precommit` when uncommitted changes exist (with `PYTHONUTF8=1` noted on Windows when TypeScript mandates are active).
348:| Without a `PostToolUse` hook outside Claude Code, an implementer subagent could commit a Tier-1 violation during per-task Superpowers execution, where bare `--mode worktree` (`git diff`) would scan an empty diff. | `<host>/AGENTS.md` (and this repository's `AGENTS.md`) requires passing host mandates into subagent briefs, checking `git status --porcelain` for untracked files, and running `acf-check-diff --base origin/<default-branch> --call-site precommit` (for committed branch work) plus `--mode staged` and `--mode worktree` when uncommitted changes exist; local `pre-push` and PR CI check-diff remain deterministic hard gates. |
```

## Other findings absorbed (non-blocking)

| Finding | Resolution in v2 |
| --- | --- |
| `C16` / `C40` — `~/.gemini/config/skills/` does not shadow `<plugin>:<skill>` plugin skills | Deleted Step 1 loose-skill check/warning and §7 row. |
| `C19` — `README.md:106` is `## Hooks`, not `Hooks (Claude Code)` | §5.5 `README.md` row now says `rename ## Hooks (:106) to ## Hooks (Claude Code)`. |
| `C34` + Absorptions (frontmatter, `FORBIDDEN`, `differing_files`) | Widened `test_adr_skill_invariants.py:44-50` across all skill dirs with `yaml.safe_load`; added `SKILLS.parent / "rules" / "AGENTS.md"` to `FILES` in `test_adr_skill_prose.py:16-22`; deleted `6.2(5)`. |
| `C45` — `plugins.json` is documented on `customization-discovery.md`, not `plugins.md`, and requires absolute paths | §0 and §3 Decision 6 cite `https://antigravity.google/docs/customization-discovery.md` with exact adjacent quotes and `<abs-path-to-clone>/plugins`. |
| Absorption (`precommit` row check by eye) | Removed from `rules/AGENTS.md`; `/acf-setup` Step 6c reuses Step 8's CLI `"selects no active"` check (`acf-setup/SKILL.md:216`). |
| Absorption (`_PACK_ROOT` private import in `/acf-setup` Step 4) | Removed `_PACK_ROOT` import; Step 4 runs `npm ci --prefix "<acf-checkout>/plugins/arch-compliance/detectors/typescript"` directly inside the Step 4 item 1 checkout. |
| Advisory (`build-plugins.md:542` dropped qualifying clause on `hooks/hooks.json`) | §3 Decision 1 quotes the full sentence including `"when their Antigravity equivalents (rules/, hooks.json, and skills/) are configured at the plugin root"` alongside `antigravity_probe.out:29-32`. |
| Advisory (sandbox hides user-profile `acf` checkout / venv / worktree common dir, and hidden store reports `MISSING` rather than prompting) | §1.1 item 4, §5.4 Step 7, and §7 row 2 state both facts explicitly (`approval.py:114-115`, `sandbox.md:111`). |
| Unstated mandate (`## High-frequency misses`) | Added `## High-frequency misses` (`:341-352`) to Governing mandates (`:17`). |

## Delta pre-flight

One read-only subagent ran the `refuter` and `sweeper` lenses blind to `docs/reviews/` over ten delta claims (`D1`–`D10`). It writes no ledger row.

| Claim | Verdict | Fix folded into v2 |
| --- | --- | --- |
| `D1` `cli_allow` non-TTY root cause | `SURVIVED` | None. |
| `D2` `agy plugin import claude` hook conversion | `SURVIVED` | Widened `posttooluse_gate.py:177-185` citation to `:177-188` (`return 2` is on `:188`). |
| `D3` `agy plugin validate` & 7-skill dispatch state | `SURVIVED` | Clarified `architecture-review/SKILL.md:118` writes `dispatching-parallel-agents` without `superpowers:`. |
| `D4` `--base` + `--mode staged` + `--mode worktree` + `git status --porcelain` | `SURVIVED` | Tightened untracked wording (`git add` / `git add -N` so new source files enter `git diff`). |
| `D5` `cli_allow` AST caller census & `_REAL_INTERACTIVE_TERMINAL` | `SURVIVED` | None. |
| `D6` Disjoint `rules/AGENTS.md` vs `<host>/AGENTS.md` & doctrine ownership | `SURVIVED` | None. |
| `D7` `APPROVAL_CHANNEL_TEXT` shared by `approval.py` and `posttooluse_gate.py` | `SURVIVED` | None. |
| `D8` Widened `test_adr_skill_invariants.py` & `test_adr_skill_prose.py` | `SURVIVED` | None. |
| `D9` §5.5 sweep & `Supersedes:` line ranges | `REFUTED` | `ARCHITECTURE.md:180-193` row narrowed from replacing `:185-188` (which would delete the `PostToolUse` `.acf/enabled` sentence on `:186-188`) to replacing only the approval-channel sentence inside `:185-186`. Fixed `:17` (`:26-43`, `:45-55`) and `:65` (`judge.py:89-100`). |
| `D10` Live-clone `<INSTALL_PATH>` byte check | `SURVIVED` | Clarified §5.2 item 2, §5.5, and §7 row 4 for both `"path": "<main-clone>/plugins"` (`<entry-path>/arch-compliance`) and `"path": "<main-clone>/plugins/arch-compliance"` (`<entry-path>`). |

## Sentence-type sweep

Swept the entire revised spec (`docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md`, lines 1–374) across `T1`–`T7`.

| # | Refutation-prone type | Hits and disposition |
| --- | --- | --- |
| T1 | Population/consumer claim without a recipe | `acf.cli_allow` test importers (§6.1): backed by the AST sweep over `git ls-files '*.py'` (output pasted under C38). Documentation/message sites (§5.5): backed by the four validated behavioral/symbol `git grep` recipes in §5.5, with Claude-hook-internal files and historical `README.md:116-163` exclusions explicitly stated and completeness disclaimed. |
| T2 | Aggregate count or partition as a claim | Removed aggregate totals from test claims (`"19 properties keys"` and `"7 skill directories"` removed in §6.2; the explicit key tuple and `SKILLS.iterdir()` comprehension are the claims). `"Five concrete gaps"` (§1.1) and `"five members"` (`ApprovalState`, `:26`, `approval.py:51-56`) introduce immediately enumerated items in the same section/enum. `agy plugin validate` component counts (`1` rule, `7` skills, `0` hooks in §5.1 / §8.6) come directly from committed `antigravity_probe.out:19-26` and are verified by Acceptance 6. |
| T3 | Universally quantified claim | Deleted recipe-less factual quantifiers (`"live only in CLAUDE.md"`, `"under every preset"`, `"every teammate and every AGENTS.md-reading tool"`). Remaining uses are normative design rules or bounded sets: `"Every other decision of that spec stands"` (`:21`, normative supersession scope); `"Every non-interactive invocation outside CLAUDE_CODE_CHILD_SESSION == '1'"` (`:132`, code branch of §5.3 pinned by §6.1); `"Every key in this manifest belongs to the properties object"` (`:179`, 9-key manifest checked against the 20-key schema list right beside it, pinned by §6.2 item 1); `"sole owner"` / `"one owner"` (`:123`, `:263`, normative ownership rule). |
| T4 | Prose-only measurement of tool/library behavior | Antigravity subprocess `isatty()` (`False`), `agy plugin validate` findings (`hooks/hooks.json`, `24,000`-byte skill warnings), `acf-check-diff` execution, and Windows sandbox `read_file(...)` path errors are backed by committed `antigravity_probe.py` + `antigravity_probe.out`, plus executable in-tree tests in §6.1 (`test_subprocess_piped_stdio_refuses`, `test_interactive_terminal_requires_both_ttys`) and §6.2 (`test_antigravity_plugin.py`). |
| T5 | Named hook/method/attribute without an existence receipt | Verified every named symbol at its cited lines: `ApprovalState` (`approval.py:51-56`), `HELPER_LIMIT` (`approval.py:84-87`), `read_store` (`approval.py:113-116`), `require_approval` (`approval.py:183-196`), `cli_allow.main` (`cli_allow.py:35-96`), `_PACK_ROOT` (`typescript_bridge.py:20`), `_subject_matches` / `_decision` (`approval_prompt.py:48-80`), `posttooluse_gate.main` (`posttooluse_gate.py:54, 135, 158-161`), `differing_files` (`scripts/check_installed_skills.py:27-38`), `_isolated_home` (`conftest.py:10-19`). |
| T6 | Mandate/doc attribution without the quoted trigger | Every external URL claim (`build-plugins.md`, `plugins.md`, `customization-discovery.md`, `rules.md`, `hooks.md`, `permissions.md`, `sandbox.md`, `subagents.md`, `changelog.md`, Superpowers `README.md`, Claude `memory.md`, `skills.md`) carries the verbatim quotation adjacent in the same sentence/bullet. Superseded clauses in `HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md` and `PLUGIN_SELF_HOSTING_AND_DOCTRINE.md` quote the superseded text adjacent (`:9-23`). `ARCHITECTURE.md:180-188` is quoted at `:58`. |
| T7 | Completeness claim backed only by a recipe validated on known sites | None: §5.5 explicitly disclaims completeness (`"claims no completeness"`, `:283`), and the `cli_allow` caller list in §6.1 is backed by a full-tree `ast.walk` over `git ls-files '*.py'` rather than regex. |
