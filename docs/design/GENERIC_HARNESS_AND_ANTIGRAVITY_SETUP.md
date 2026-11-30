# Workflow-Generic Harness Setup and Antigravity Support for ACF + Superpowers

**Status:** Draft (v2)
**Date:** 2026-11-29
**Spec kinds:** `defect`, `feature`
**Repo:** `IanDBallard/arch-compliance-for-superpowers`, `main` at `f509fe9` (release 0.3.5), branch `feat/generic-harness-setup`.
**Supersedes:**
- In `docs/design/HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md`:
  - Decision 3 (`:114`, *"An agent may start `acf-allow`, and only the user's answer at a Claude Code permission prompt lets it run"*): widened to two positive-evidence channels—in Claude Code (`CLAUDE_CODE_CHILD_SESSION == "1"`, behind `approval_prompt.py`), an agent may start `acf-allow --fingerprint <hex>` (or `--revoke`) for the permission prompt; outside `CLAUDE_CODE_CHILD_SESSION == "1"`, `acf-allow` requires an interactive terminal (`sys.stdin.isatty() and sys.stdout.isatty()`), so the user runs it in their own terminal (§3 Decision 4, §5.3).
  - Decision 5 (`:130-131`, *"When Claude Code started the process, `acf-allow` without `--fingerprint` is refused"* and *"A person at their own terminal runs `acf-allow` as today"*) and §5.3 item 2 (`:230`): outside `CLAUDE_CODE_CHILD_SESSION == "1"`, `cli_allow.main` now checks `_interactive_terminal()` and refuses non-interactive callers across bare, `--fingerprint`, and `--revoke` modes instead of allowing by default (§5.3).
  - §5.5 (`:272-273`, the `require_approval` and `posttooluse_gate.py` notice texts): both messages share `acf.approval.APPROVAL_CHANNEL_TEXT` naming approval *"at a permission prompt the user answers or in the user's own terminal"* (§5.3).
  - §5.6 step 4 (`:287`, *"Run `acf-allow --fingerprint <hex>` once. The user answers the prompt"*): split between Claude Code (run `acf-allow --fingerprint <hex>` for the permission prompt) and harnesses without the `PreToolUse` approval hook (do not invoke `acf-allow`; print the command for the user's own interactive terminal, §5.3).
  - Every other decision of that spec stands, including repository keying (Decision 1), non-migration of old keys (Decision 2), the Claude `PreToolUse` hook (Decision 4), `describe_approval` / `acf-approval-status` (Decision 6), and Claude `permissions.ask` rules (Decision 7).
- In `docs/design/PLUGIN_SELF_HOSTING_AND_DOCTRINE.md`:
  - §5.3 (`:333-348`, *"Session process (`CLAUDE.md`) and the byte check"*): the canonical session-process text moves to root `AGENTS.md`, and `CLAUDE.md` imports it via `@AGENTS.md` (§3 Decision 3, §5.2).

**Governing mandates:** `config/architecture/ARCHITECTURE.md` sections `## Fail loud` (`:26-43`), `## No shims` (`:45-55`), `## POSIX paths` (`:57-66`), `## One owner for host paths` (`:115-139`), `## Host detectors and call sites` (`:141-193`, the trust boundary at `:180-191`), `## Declared, never defaulted` (`:195-235`), `## Prose names no host` (`:237-247`), `## Live consumers` (`:257-261`), `## No completeness claims` (`:263-273`), `## Declared text decoding` (`:275-286`), `## Release discipline` (`:288-300`), `## Single point of definition` (`:302-333`), `## Scoped refactor` (`:335-339`), `## High-frequency misses` (`:341-352`), and `## Post-merge` (`:354-365`).
**No state-machine surface.** The design adds or modifies no state machine and no transition; `ApprovalState` (`plugins/arch-compliance/python/acf/approval.py:51-56`) keeps its five members.

---

## 0. Citation convention

Unprefixed paths are this repository at the commit carrying this spec; outside `docs/design/` and `docs/reviews/`, repository code and docs read as at `f509fe9`.

**Committed probe evidence** beside this spec in `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/`:
- `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py` — probe script exercising Antigravity CLI (`agy` `1.4.12`) `plugin validate`, subprocess `isatty()` / environment state under Antigravity App (`hub-2.35.0`) and CLI (`agy -p`), `acf-check-diff` execution, and Windows sandbox `read_file(...)` path validation.
- `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out` — recorded JSON output from running `antigravity_probe.py` on Windows (`win32`).

**Proposed files created by this change** (step 2 `proposed_paths`):
- `AGENTS.md`
- `plugins/arch-compliance/.antigravity-plugin/plugin.json`
- `plugins/arch-compliance/rules/`
- `plugins/arch-compliance/rules/AGENTS.md`
- `plugins/arch-compliance/tests/test_antigravity_plugin.py`

**Asserted-absent paths** (step 2 `asserted_absent` — cited because they do not exist in the repository before or after this change):
- `plugins/arch-compliance/hooks.json`
- `plugins/arch-compliance/plugin.json`

**Paths outside the repository** (`~/...`, `<home>/...`, `<acf-checkout>/...`, `<entry-path>/...`, such as `~/.acf/approvals.json`, `~/.claude/settings.json`, `~/.claude/plugins/installed_plugins.json`, `~/.gemini/config/plugins.json`, `~/.gemini/config/plugins/arch-compliance`, and `.agents/plugins/arch-compliance`) are user-environment paths on a developer machine, not files in this repository.

Claims resting on external tool documentation are marked *(external)* with their URL and the governing clause quoted adjacent to the claim:
- Antigravity plugin authoring & JSON schema: `https://antigravity.google/docs/build-plugins.md` and `https://antigravity.google/schemas/v1/plugin.json`
- Antigravity plugin installation & management: `https://antigravity.google/docs/plugins.md`
- Antigravity customization discovery & `plugins.json`: `https://antigravity.google/docs/customization-discovery.md`
- Antigravity workspace & plugin rules: `https://antigravity.google/docs/rules.md`
- Antigravity lifecycle hooks: `https://antigravity.google/docs/hooks.md`
- Antigravity agent permissions: `https://antigravity.google/docs/permissions.md`
- Antigravity terminal sandbox: `https://antigravity.google/docs/sandbox.md`
- Antigravity subagents: `https://antigravity.google/docs/subagents.md`
- Antigravity CLI changelog: `https://antigravity.google/docs/changelog.md`
- Superpowers installation guide: `https://raw.githubusercontent.com/obra/superpowers/main/README.md`
- Claude Code project instructions & `AGENTS.md`: `https://code.claude.com/docs/en/memory.md`
- Claude Code plugin skills: `https://code.claude.com/docs/en/skills.md`
- Claude Code environment variables: `https://code.claude.com/docs/en/env-vars.md`

---

## 1. Problem and root cause

### 1.1 The core engine is harness-neutral; outer-shell assumptions and an unguarded approval path block non-Claude harnesses

At `f509fe9`, ACF's Python runtime and CI/pre-push entry points execute without Claude-specific API calls:
- `pyproject.toml:18-22` registers `acf-allow`, `acf-approval-status`, `acf-check-diff`, and `acf-check-llm`; `acf.repo` (`plugins/arch-compliance/python/acf/repo.py:22-42`) owns host repository layout constants; and `acf.judge` (`plugins/arch-compliance/python/acf/judge.py:22-27`, `:89-100`) supports `"anthropic"` and `"gemini"`.
- Host CI and local `pre-push` run `acf-check-diff` through `.github/actions/check-diff/action.yml` and a POSIX `sh` snippet (`plugins/arch-compliance/skills/acf-setup/SKILL.md:218-259`).
- Each subdirectory in `plugins/arch-compliance/skills/` (`acf-approve`, `acf-mandate`, `acf-setup`, `adversarial-design-review`, `architecture-review`, `post-merge-housekeeping`, `responding-to-adversarial-review`) ships a `SKILL.md` with YAML frontmatter `name` and `description`, matching the Agent Skills format Superpowers uses *(external, `https://raw.githubusercontent.com/obra/superpowers/main/README.md`: "Install Superpowers as a plugin from this repository: `agy plugin install https://github.com/obra/superpowers`")*.

Five concrete gaps prevent installing and running ACF + Superpowers cleanly on Google Antigravity and generic `AGENTS.md` / Agent-Skills harnesses, including one live trust-boundary defect:

1. **Defect — `acf-allow` defaults to allow outside `CLAUDE_CODE_CHILD_SESSION`, violating the trust boundary on unhooked harnesses.**
   - `cli_allow.main` (`plugins/arch-compliance/python/acf/cli_allow.py:54-90`) checks `os.environ.get("CLAUDE_CODE_CHILD_SESSION") == "1"` (`:55`) and otherwise proceeds directly to `resolve_repo` and `write_approval` (`:67-90`) without checking whether a human terminal is attached.
   - In Claude Code, `plugins/arch-compliance/hooks/hooks.json:4-16` registers `approval_prompt.py` under `PreToolUse` with `"onFailure": "block"` so an agent-started `acf-allow --fingerprint <hex>` prompts the user. Native Antigravity plugins do not read `hooks/hooks.json` (`antigravity_probe.out:29-32`: `"never loaded: plugin hooks are read only from hooks.json at the plugin root"`), and Antigravity command subprocesses run non-interactively with `CLAUDE_CODE_CHILD_SESSION` unset and `stdin_tty: false, stdout_tty: false, stderr_tty: false` (`antigravity_probe.out:5-9` in Antigravity App `hub-2.35.0`; `antigravity_probe.out:105-108` in `agy` `1.4.12`).
   - Consequently, an unhooked agent following `plugins/arch-compliance/skills/acf-approve/SKILL.md:21` (*"Run `acf-allow --fingerprint <hex>` once"*) under Antigravity's `Turbo` preset or under `Default` when a user's `command(...)` allow rule covers the invocation *(external, `https://antigravity.google/docs/permissions.md`: "Commands outside the sandbox prompt for your approval unless already allowed or denied by a `command` rule")*—or on another unhooked Agent-Skills harness—reaches `write_approval` and writes `~/.acf/approvals.json` with no user prompt, breaching `config/architecture/ARCHITECTURE.md:180-188` (*"the user's answer is the approval"*).
2. **No native Antigravity manifest or plugin rule—and `agy plugin import claude` converts hooks into a fail-open shape.**
   - `plugins/arch-compliance/` ships `plugins/arch-compliance/.claude-plugin/plugin.json:1-11` with neither `plugins/arch-compliance/.antigravity-plugin/plugin.json` nor `plugins/arch-compliance/rules/AGENTS.md`. Antigravity requires `<plugin-root>/plugin.json` or `<plugin-root>/.antigravity-plugin/plugin.json` *(external, `https://antigravity.google/docs/build-plugins.md`: "Place `plugin.json` at `<plugin-root>/plugin.json` for standalone Antigravity plugins, or inside `<plugin-root>/.antigravity-plugin/plugin.json` for multi-provider repositories that also ship `.claude-plugin/plugin.json` or `.cursor-plugin/plugin.json`")*.
   - Antigravity's `agy plugin import claude` command (`https://antigravity.google/docs/plugins.md`) does not serve this plugin: `agy plugin import` converts `hooks/hooks.json` (`PreToolUse`, `PostToolUse`) and maps matcher names such as `Bash` to `run_command` while skipping `SubagentStart` with a warning *(external, `https://antigravity.google/docs/changelog.md`: "`PreToolUse`, `PostToolUse`, `Stop`, and startup `SessionStart` hooks are now converted, with tool names in matchers mapped to built-in tools (for example `Bash` to `run_command`) ... and hooks with no equivalent are listed as warnings in the import summary")*. Inside `plugins/arch-compliance/hooks/approval_prompt.py:34-35` and `:51-64`, `_subject_matches` checks `payload.get("tool_name")` against `("Bash", "PowerShell")` and `("Write", "Edit", "MultiEdit", "NotebookEdit")`, returning `False` (exit `0`, silent allow) on `"run_command"`, emits Claude's `hookSpecificOutput` JSON (`:72-80`) rather than Antigravity's `{"decision": ...}`, and exits `2` on errors (`:97-99`), which Antigravity ignores as fail-open *(external, `https://antigravity.google/docs/build-plugins.md`: "Any non-zero exit code is logged as a hook execution error and ignored (failing open)")*. `posttooluse_gate.py:177-188` likewise exits `2` on `BLOCK` findings where Antigravity's `PostToolUse` expects `{}` *(external, `https://antigravity.google/docs/hooks.md`)*.
3. **Session-process overrides live in `CLAUDE.md`, and `/acf-setup` writes no `AGENTS.md` for hookless hosts.**
   - While `config/architecture/ARCHITECTURE.md:13-15` and `:292-295` state that doctrine rules win over Superpowers defaults and define the gate-skill byte check, this repository's session-process overrides—spec path `docs/design/`, plan path `docs/plans/`, brainstorming terminal state, `<INSTALL_PATH>` lookup, citation convention, and Windows `PYTHONUTF8=1` note—live in `CLAUDE.md:1-40` with no root `AGENTS.md`. Antigravity loads workspace rules from `AGENTS.md`, `GEMINI.md`, or `.agents/rules/` and does not load `CLAUDE.md` *(external, `https://antigravity.google/docs/rules.md`: "You can place an `AGENTS.md` or `GEMINI.md` file—or a `.agents/rules/` directory—in your workspace folder and in any parent folder up to the repository root")*.
   - In bootstrapped hosts, `/acf-setup` (`plugins/arch-compliance/skills/acf-setup/SKILL.md:93-210`, `:306`) writes `config/architecture/mandates.yml`, `config/architecture/ARCHITECTURE.md`, `config/architecture/review.yml`, and `.acf/enabled`, but no `<host>/AGENTS.md`. Outside Claude Code (`SubagentStart` / `PostToolUse`), nothing in the host repository tells main sessions or subagents to read `config/architecture/` or run `acf-check-diff` before claiming completion.
4. **`/acf-setup` assumes Claude Code variables, install commands, and unsandboxed paths.**
   - Step 1 (`plugins/arch-compliance/skills/acf-setup/SKILL.md:10`, `:30-36`) names `/plugin install superpowers@superpowers-dev`; Step 2 (`:40-41`) and Step 4 (`:85`) reference `${CLAUDE_PROJECT_DIR}` and `${CLAUDE_PLUGIN_ROOT}` (`npm ci --prefix "${CLAUDE_PLUGIN_ROOT}/detectors/typescript"`), while `acf`'s TypeScript bridge resolves `_PACK_ROOT = Path(__file__).resolve().parents[3] / "detectors" / "typescript"` (`plugins/arch-compliance/python/acf/detectors/typescript_bridge.py:20`) inside the editable checkout installed in Step 4 (`:75`), whereas `posttooluse_gate.py:38-42` imports `acf` from its own plugin copy.
   - Step 7 (`:178-210`) says nothing about Antigravity's terminal sandbox (`Default` and `Auto`), where unmounted paths outside the workspace—including `<home>/.acf/approvals.json`, an editable `acf` checkout in the user profile, and a linked worktree's git common directory—are inaccessible inside the sandbox *(external, `https://antigravity.google/docs/sandbox.md`: "Your project folders are mounted read-write. Paths allowed under `read_file` are mounted read-only, and paths allowed under `write_file` are mounted read-write, on top of the default system mounts. Everything else is inaccessible, except that on Windows, folders outside your user profile stay readable")*.
5. **Skill body truncation and subagent dispatch differences across the seven plugin skills.**
   - `acf-mandate` (`plugins/arch-compliance/skills/acf-mandate/SKILL.md`) uses portable Python and YAML edits; `acf-setup` and `acf-approve` carry the Claude assumptions in items 1 and 4 above.
   - `adversarial-design-review` (`plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:196-206`) and `architecture-review` (`plugins/arch-compliance/skills/architecture-review/SKILL.md:118`, `:185`) dispatch via Superpowers' `dispatching-parallel-agents` skill, naming Claude tool allowlists (`Read`, `Grep`, `Glob`, read-only `Bash`) and `auditor_model`; `post-merge-housekeeping` (`plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:60`) dispatches read-only subagents inline and uses `git`, optional `gh`, and PowerShell/POSIX process checks; `responding-to-adversarial-review` (`plugins/arch-compliance/skills/responding-to-adversarial-review/SKILL.md:83-87`, `:247`) dispatches a delta pre-flight agent inline and references `superpowers:receiving-code-review`.
   - Two skill bodies exceed Antigravity's `24,000`-byte inline skill-body loading limit (`antigravity_probe.out:34-42`: `skills/adversarial-design-review/SKILL.md` is `25901` bytes and `skills/post-merge-housekeeping/SKILL.md` is `28548` bytes; `"only the first 24000 are loaded"`), truncating the tail sections unless the agent reads the `SKILL.md` file directly via `read_file`.

---

## 2. Approaches considered

### 2.1 Hook and approval model outside Claude Code

| Option | What it trades | Outcome |
| --- | --- | --- |
| **A. Zero Antigravity hooks — workflow-generic spine (`AGENTS.md` + branch/uncommitted `acf-check-diff` + `pre-push` + CI) + positive-evidence TTY gating in `cli_allow`.** | Zero per-vendor hook scripts to maintain. `plugins/arch-compliance/rules/AGENTS.md` activates on `.acf/enabled` and directs Antigravity to `<host>/AGENTS.md`, `config/architecture/`, and full `read_file` skill reads; `<host>/AGENTS.md` carries host declarations, subagent mandate propagation, and branch + staged/worktree `acf-check-diff` verification; `cli_allow` refuses unless `(CLAUDE_CODE_CHILD_SESSION == "1" and (--fingerprint or --revoke))` or `_interactive_terminal()`, closing the default-allow gap across Antigravity and other unhooked harnesses without depending on undocumented vendor env vars. Trades per-edit `PostToolUse` feedback and remote prompt-based approval outside Claude Code. | **Chosen** by the user, 2026-11-29. |
| B. Generic spine + Antigravity `PreToolUse` approval hook (`plugins/arch-compliance/hooks.json`). | Enables prompt-based approval on Antigravity, at the cost of maintaining Antigravity-specific `hooks.json` matchers (`run_command`, file-edit tools) and stdout-JSON error paths where non-zero exits fail open *(external, `https://antigravity.google/docs/build-plugins.md`)*. | Rejected (exceeds minimal AI-tool-specific wiring goal). |
| C. Full Antigravity hook parity (`PreToolUse` `overwrite` on `invoke_subagent` + stateful `PostToolUse` / `PostInvocation` / `Stop`). | Although `PreToolUse` supports `"overwrite"` on `invoke_subagent` arguments *(external, `https://antigravity.google/docs/hooks.md`: "Replacement arguments merged (shallow top-level merge) into `toolCall.args` before execution")*, `PostToolUse` returns `{}` without blocking *(external, `https://antigravity.google/docs/hooks.md`)*, requiring vendor-specific stateful plumbing across hook events. | Rejected. |

### 2.2 Machine installation and plugin layout

| Approach | What it trades | Outcome |
| --- | --- | --- |
| **1. Dual-manifest inside `plugins/arch-compliance/` supporting both live-clone `~/.gemini/config/plugins.json` registration and `agy plugin install ./plugins/arch-compliance`.** | Adds two static files (`plugins/arch-compliance/.antigravity-plugin/plugin.json` and `plugins/arch-compliance/rules/AGENTS.md`). Works across Antigravity App, IDE, and CLI even when `agy` is not on `PATH`, avoids writing editor-config mutation code in Python, and passes `agy plugin validate` (`antigravity_probe.out:13`). | **Chosen** by the user, 2026-11-29. |
| 2. Add an `acf-install` Python console script that edits `~/.gemini/config/plugins.json`. | Saves editing a 5-line JSON file once per machine, at the cost of shipping and testing Antigravity-specific `~/.gemini/` config-mutation code for a one-time setup step. | Rejected (unnecessary tool-specific code). |
| 3. Repo-root `.antigravity-plugin/` manifest pointing `"skills"` into `./plugins/arch-compliance/skills`. | Enables `agy plugin install <repo-url>`, while ACF still needs a local Python editable install and `npm ci` (`plugins/arch-compliance/python/acf/detectors/typescript_bridge.py:20`); splits plugin assets across repo root and `plugins/arch-compliance/`; and stages repo-level `tests/` and `docs/reviews/` on install. | Rejected. |

---

## 3. Decisions

1. **Co-locate `plugins/arch-compliance/.antigravity-plugin/plugin.json` and `plugins/arch-compliance/rules/AGENTS.md` inside `plugins/arch-compliance/`, with no `plugins/arch-compliance/hooks.json`.**
   - `plugins/arch-compliance/.antigravity-plugin/plugin.json` declares the Antigravity v1 schema (`https://antigravity.google/schemas/v1/plugin.json`), `name: "arch-compliance"`, `displayName`, `version`, `description`, `author`, `homepage`, `repository`, and `license` (§5.1).
   - Antigravity loads `plugins/arch-compliance/.antigravity-plugin/plugin.json` alongside `plugins/arch-compliance/.claude-plugin/plugin.json` *(external, `https://antigravity.google/docs/build-plugins.md`: "Place `plugin.json` at `<plugin-root>/plugin.json` for standalone Antigravity plugins, or inside `<plugin-root>/.antigravity-plugin/plugin.json` for multi-provider repositories that also ship `.claude-plugin/plugin.json` or `.cursor-plugin/plugin.json`")*.
   - Native Antigravity plugins read hooks only from `<plugin-root>/hooks.json` and ignore `hooks/hooks.json` (`antigravity_probe.out:29-32`: `"file": "hooks/hooks.json", "message": "never loaded: plugin hooks are read only from hooks.json at the plugin root"`; *external, `https://antigravity.google/docs/build-plugins.md`: "Other tool-specific files that Antigravity does not load from a native plugin (such as a root `GEMINI.md`, `hooks/hooks.json`, or `commands/`) emit similar warnings and can remain in the repository when their Antigravity equivalents (`rules/`, `hooks.json`, and `skills/`) are configured at the plugin root"*). Install documentation and `/acf-setup` warn against `agy plugin import claude` so `hooks/hooks.json` is never converted into fail-open Antigravity hooks (§1.1 item 2, §5.4).
2. **Give `plugins/arch-compliance/rules/AGENTS.md` and `<host>/AGENTS.md` strictly disjoint responsibilities.**
   - `plugins/arch-compliance/rules/AGENTS.md` (plain Markdown, no YAML frontmatter; *external, `https://antigravity.google/docs/build-plugins.md`: "`rules/AGENTS.md` (or `rules/GEMINI.md`): Loaded automatically as an **always-on** rule whenever the plugin is enabled (no YAML frontmatter required)"*) carries two Antigravity-plugin duties and restates no host rule:
     1. When `.acf/enabled` exists in the active repository root, read `config/architecture/ARCHITECTURE.md`, `config/architecture/mandates.yml`, and the repository's `AGENTS.md` (when present) before substantive work; without `.acf/enabled`, take no ACF action unless running `/acf-setup`.
     2. When activating a skill from `arch-compliance`, read its `SKILL.md` file in full with `read_file` so bodies exceeding `24,000` bytes (`antigravity_probe.out:34-42`) are not truncated.
   - `<host>/AGENTS.md` (written or merged by `/acf-setup` Step 6c, §5.4) is the committed workspace file read across `AGENTS.md`-capable harnesses (Antigravity, Claude Code via `@AGENTS.md` or native support, Codex, Cursor). It carries the host's spec and plan directories, points to `config/architecture/ARCHITECTURE.md` and `config/architecture/mandates.yml` (where the host's doctrine remains the sole owner of whether `adversarial-design-review` is mandatory, matching `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:3`), requires passing applicable host mandates into implementation/review subagent briefs on harnesses without `SubagentStart`, and—included when `/acf-setup` Step 8's CLI check (`plugins/arch-compliance/skills/acf-setup/SKILL.md:216`) confirms active `precommit` rows—states the pre-completion `acf-check-diff` verification sequence covering committed, staged, worktree, and untracked changes (§5.4).
   - Where `<host>/CLAUDE.md` exists or the user also runs Claude Code, `/acf-setup` offers (on user confirmation) to import `@AGENTS.md` from `<host>/CLAUDE.md`, which expands without an external-import prompt and is never loaded twice *(external, `https://code.claude.com/docs/en/memory.md`: "A `CLAUDE.md` that already imports `AGENTS.md` -> Your `CLAUDE.md`, with `AGENTS.md` included through the import" and "Claude Code skips an `AGENTS.md` it has already loaded, so one that your `CLAUDE.md` imports or symlinks to isn't read twice")*.
3. **Self-host `AGENTS.md` in this repository and set `CLAUDE.md` to `@AGENTS.md`.**
   - Move `CLAUDE.md:1-40` into root `AGENTS.md`, keeping qualified plugin skill names (`/arch-compliance:adversarial-design-review <spec>` and `arch-compliance:responding-to-adversarial-review`), which match both Claude Code *(external, `https://code.claude.com/docs/en/skills.md`: "Both load, because plugin skills are namespaced as `/plugin-name:skill-name`")* and Antigravity *(external, `https://antigravity.google/docs/customization-discovery.md`: "Skills from a plugin are named `<plugin>:<skill>`, so they don’t conflict with your other skills")*, adding the hookless pre-completion diff-gate and subagent-propagation rules, and defining `<INSTALL_PATH>` as the external path the harness actually loads so worktree runs never compare a checkout against itself (§5.2).
   - Replace `CLAUDE.md` with `@AGENTS.md` (`## Single point of definition`, `config/architecture/ARCHITECTURE.md:304-306`).
4. **Require positive evidence of a guarded channel or an interactive terminal in `acf-allow`.**
   - In `plugins/arch-compliance/python/acf/cli_allow.py` (§5.3), allow execution only when:
     - `os.environ.get("CLAUDE_CODE_CHILD_SESSION") == "1"` and `(args.fingerprint is not None or args.revoke)` (existing Claude Code branch guarded by `approval_prompt.py` with `"onFailure": "block"`), **or**
     - `os.environ.get("CLAUDE_CODE_CHILD_SESSION") != "1"` and `_interactive_terminal()` returns `True` (`sys.stdin.isatty() and sys.stdout.isatty()`).
   - Every non-interactive invocation outside `CLAUDE_CODE_CHILD_SESSION == "1"` prints an actionable refusal to `stderr` and returns `1` before `resolve_repo`, across bare, `--fingerprint`, and `--revoke` modes, without reading or writing `~/.acf/approvals.json`.
   - Both `acf.approval.require_approval` (`plugins/arch-compliance/python/acf/approval.py:190-196`) and `posttooluse_gate.py`'s skipped-host-row notice (`plugins/arch-compliance/hooks/posttooluse_gate.py:158-161`) share `acf.approval.APPROVAL_CHANNEL_TEXT` naming approval at a permission prompt or in the user's own terminal (§5.3).
5. **Keep the four gate, audit, and housekeeping skill directories unchanged, and document their Antigravity subagent boundary.**
   - `adversarial-design-review`, `responding-to-adversarial-review`, `architecture-review`, and `post-merge-housekeeping` remain untouched, preserving `plugin.gate-prose-names-no-host` (`plugins/arch-compliance/tests/test_adr_skill_prose.py:16-39`).
   - Decision 2's `read_file` instruction in `plugins/arch-compliance/rules/AGENTS.md` prevents Antigravity's `24,000`-byte inline skill-body truncation (`antigravity_probe.out:34-42`), and §4 / `docs/guides/SUPERPOWERS_COMPLEMENT.md` document how Antigravity's `invoke_subagent` (`research` vs `self` + `git status --porcelain` verification, and model tier `"pro"` / `"inherit"` alongside concrete `auditor_model` strings) maps onto those skills' subagent steps.
6. **Support both live-clone `~/.gemini/config/plugins.json` registration and `agy plugin install ./plugins/arch-compliance`, with version parity pinned.**
   - Document both Antigravity installation paths in `README.md` and `docs/guides/SUPERPOWERS_COMPLEMENT.md` (§5.5):
     1. Live-clone registration in `~/.gemini/config/plugins.json` (`{"entries": [{"path": "<abs-path-to-clone>/plugins"}]}`), which scans one level deep across Antigravity App, CLI, IDE extensions, and IDE *(external, `https://antigravity.google/docs/customization-discovery.md`: "In `entries`, a folder that Antigravity scans one level deep, or the folder or file of a single customization" and "Antigravity doesn’t expand `~`, so write folders in your home directory as absolute paths")*.
     2. CLI copy installation via `agy plugin install ./plugins/arch-compliance`, staged to `~/.gemini/config/plugins/arch-compliance` *(external, `https://antigravity.google/docs/plugins.md`: "`agy plugin install </path/to/local/plugin>`" and "`~/.gemini/config/plugins/<plugin_name>/`")*.
   - Bump the version from `0.3.5` to `0.3.6` across `pyproject.toml`, `plugins/arch-compliance/.claude-plugin/plugin.json`, and `plugins/arch-compliance/.antigravity-plugin/plugin.json`, and pin three-way version equality in `plugins/arch-compliance/tests/test_antigravity_plugin.py` (§6.2).

---

## 4. Non-goals and residual exposure

- **No Antigravity lifecycle hooks (`PreToolUse`, `PostToolUse`, `SessionStart`, `PostInvocation`, `Stop`).** Outside Claude Code, constraints reach sessions via `<host>/AGENTS.md` + `plugins/arch-compliance/rules/AGENTS.md`, and Tier-1 violations are caught by the pre-completion `acf-check-diff` sequence (`--base origin/<default-branch> --call-site precommit` for committed branch work, plus `--mode staged --call-site precommit` and `--mode worktree --call-site precommit` when `git status --porcelain` is non-empty, after staging intended new files with `git add` or `git add -N` and removing or ignoring stray untracked files), at `git push` when the host wires the `pre-push` hook (`plugins/arch-compliance/skills/acf-setup/SKILL.md:250-259`), and in pull-request CI (`.github/actions/check-diff/action.yml`).
- **Not a wall against a determined agent on unhooked harnesses.**
  - Positive-evidence TTY gating (`_interactive_terminal()`) stops non-adversarial agent subprocesses across Antigravity (`stdin_tty: false, stdout_tty: false`, `antigravity_probe.out:7-9, 106-108`) and other unhooked Agent-Skills harnesses regardless of permission preset (`Default`, `Auto`, `Request Review`, `Turbo`) or `command(...)` allow rules.
  - Unlike Claude Code, where `approval_prompt.py` also intercepts file-edit tools and shell commands naming `approvals.json`, unhooked harnesses ship no `PreToolUse` store guard. A determined agent whose harness permissions allow unrestricted command execution or writes outside the workspace (`Turbo`, `write_file(...)` on `~/.acf/`, or a `command(...)` allow rule covering Python/PTY allocation; *external, `https://antigravity.google/docs/permissions.md`: "Commands outside the sandbox prompt for your approval unless already allowed or denied by a `command` rule"*) could allocate a pseudo-terminal (`pty` / ConPTY), call `acf.approval.write_approval` from Python, or edit `~/.acf/approvals.json` directly. That matches the accepted residual in `docs/design/HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md:146-151` (*"This design makes the honest path work remotely and the naive path prompt. It does not make the dishonest path impossible"*), governed outside Claude Code by the harness's sandbox and file/command permissions.
- **Subagent tool-allowlist and model-parameter differences on Antigravity.**
  - Antigravity's built-in `invoke_subagent` tool accepts `TypeName`, `Role`, `Prompt`, `Model` (`"inherit"`, `"flash_lite"`, `"flash"`, `"pro"`), and `Workspace`, while `define_subagent` accepts `Name`, `Description`, `SystemPrompt`, `EnableWriteTools`, `EnableMCPTools`, and `EnableSubagentTools` *(external, `https://antigravity.google/docs/subagents.md`: "`research`: Optimized for codebase research, file navigation, and structural exploration" and "`self`: A direct clone of the calling agent, sharing identical system instructions and toolsets")*—not Claude Code's per-call tool-name allowlists (`Read`, `Grep`, `Glob`, read-only `Bash`) or arbitrary model IDs.
  - On Antigravity, the subagent roles of `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:205-206` that need no shell (`compliance`, `sweeper`) map to `research` (read-only sandbox, no shell); subagents that execute read-only `git` or `python` probes (`refuter`, `hardening`, `architecture-review` auditors, `post-merge-housekeeping` inspect subagents) run under `self` (or a `define_subagent` with `EnableWriteTools=False` where shell is not needed), so their read-only constraint is enforced by prompt instructions plus controller `git status --porcelain` verification rather than a tool allowlist. For `architecture-review`, dispatches use `"inherit"` or `"pro"` on the controller's most capable model, while `auditor_model` in Python records the concrete model identifier for report comparability (`plugins/arch-compliance/skills/architecture-review/SKILL.md:185`).
- **No automatic mutation of `~/.gemini/` configuration.** Setup instructions and `/acf-setup` print any `~/.gemini/` configuration for the user; ACF runtime code reads and writes nothing under `~/.gemini/`.
- **No change to `ACF_JUDGE_PROVIDER` defaults.** `DEFAULT_PROVIDER = "anthropic"` (`plugins/arch-compliance/python/acf/judge.py:25`, recorded in `config/architecture/ARCHITECTURE.md:226-229`) stays unchanged with no cross-provider fallback (`## Fail loud`, `## No shims`). Gemini judge users set `ACF_JUDGE_PROVIDER=gemini` with `GEMINI_API_KEY` or `GOOGLE_API_KEY`.
- **No Marketplace submission or bundled logo asset in this change.** `logo` and `suggestedPrompts` are optional in `https://antigravity.google/schemas/v1/plugin.json` (`required: ["name"]`; `antigravity_probe.out:44-47` emits a `note`, not an error or warning).

---

## 5. Design

### 5.1 Antigravity plugin manifest and rule (`plugins/arch-compliance/`)

**`plugins/arch-compliance/.antigravity-plugin/plugin.json`** (new):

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

Every key in this manifest belongs to the `properties` object served at `https://antigravity.google/schemas/v1/plugin.json` (`$schema`, `name`, `displayName`, `display_name`, `description`, `version`, `disabled`, `logo`, `suggestedPrompts`, `suggested_prompts`, `skills`, `author`, `homepage`, `repository`, `license`, `keywords`, `extensions`, `source`, `sourcePath`, `source_path`; `required: ["name"]`, `additionalProperties: false`, `name` pattern `^[a-zA-Z0-9_-]+$`), and `agy plugin validate` exits `0` with `1` rule, `7` skills, and `0` hooks (`antigravity_probe.out:12-26`). `plugins/arch-compliance/.claude-plugin/plugin.json:3-4` bumps `"version"` to `"0.3.6"` and drops `" (Claude Code)"` from `"description"`.

**`plugins/arch-compliance/rules/AGENTS.md`** (new, plain Markdown, no YAML frontmatter):

```markdown
# Architecture Compliance Framework (ACF) — Plugin Activation

1. **Repository activation (`.acf/enabled`):** When `.acf/enabled` exists in the active repository root, read `config/architecture/ARCHITECTURE.md`, `config/architecture/mandates.yml`, and the repository's `AGENTS.md` (when present) before substantive work, and follow them. When `.acf/enabled` is absent, take no ACF action unless the user invokes `/acf-setup`.
2. **Full skill reads:** When activating a skill from `arch-compliance`, read its `SKILL.md` file in full with `read_file` rather than relying on an inline skill body preview that truncates past `24,000` bytes.
```

### 5.2 Root `AGENTS.md` and `CLAUDE.md` in this repository

**`AGENTS.md`** (new, repository root) carries the canonical session-process rules moved from `CLAUDE.md:1-40`, with three additions/updates:
1. Keep the namespaced skill identifiers `/arch-compliance:adversarial-design-review <spec>` and `arch-compliance:responding-to-adversarial-review` (`CLAUDE.md:15`, `:20`), which match plugin skill naming in both Claude Code and Antigravity (§3 Decision 3).
2. Define `<INSTALL_PATH>` for `python scripts/check_installed_skills.py <INSTALL_PATH>` (`CLAUDE.md:22-25`) as the directory the active harness actually loads—never a relative `plugins/arch-compliance` inside the current working tree:
   - **Claude Code:** the plugin's `installPath` in `~/.claude/plugins/installed_plugins.json`.
   - **Antigravity (`agy plugin install`):** `~/.gemini/config/plugins/arch-compliance`.
   - **Antigravity (live-clone `~/.gemini/config/plugins.json`):** `<entry-path>/arch-compliance` when the absolute `"path"` entry in `~/.gemini/config/plugins.json` points to the one-level-deep parent folder `<main-clone>/plugins` (resulting in `<main-clone>/plugins/arch-compliance`), or `<entry-path>` itself if `"path"` points directly to `<main-clone>/plugins/arch-compliance`. When working in a linked git worktree, `<INSTALL_PATH>` points to the registered main clone Antigravity loads, so `check_installed_skills.py` detects any gate-skill edits on the worktree branch that Antigravity has not loaded.
3. Add one bullet under `## Superpowers skill defaults — repository overrides` for harnesses without `SubagentStart` / `PostToolUse` hooks:
   - Pass applicable mandates from `config/architecture/mandates.yml` and `config/architecture/ARCHITECTURE.md` in implementation and review subagent briefs.
   - Before claiming implementation or branch verification complete, check `git status --porcelain` (staging intended new files with `git add` or `git add -N` and removing or ignoring stray untracked files so new source files are visible to `git diff`), then run `PYTHONUTF8=1 python -m acf.cli_check_diff --repo . --base origin/main --call-site precommit` (plus `--mode staged --call-site precommit` and `--mode worktree --call-site precommit` when staged or unstaged edits are present).

**`CLAUDE.md`** (modified, repository root) becomes one line:

```markdown
@AGENTS.md
```

`scripts/check_installed_skills.py:5-10` updates its module docstring to list the three `<INSTALL_PATH>` forms above alongside its existing `<INSTALL_PATH>/skills/<skill>` byte comparison (`:27-38`), whose code needs no edit.

### 5.3 `acf-allow`, `APPROVAL_CHANNEL_TEXT`, `posttooluse_gate.py`, and `/acf-approve`

**`plugins/arch-compliance/python/acf/cli_allow.py`:**
1. Update the module docstring (`:1-7`) to state both positive-evidence channels: at a Claude Code permission prompt (`CLAUDE_CODE_CHILD_SESSION == "1"` with `--fingerprint`, behind the `PreToolUse` hook) or in the user's own interactive terminal (`_interactive_terminal()`).
2. Add a module helper above `main` (`:35`):
   ```python
   def _interactive_terminal() -> bool:
       return sys.stdin.isatty() and sys.stdout.isatty()
   ```
3. Replace the single `if` at `:54-65` (before `resolve_repo` at `:67`) with:
   ```python
   if os.environ.get("CLAUDE_CODE_CHILD_SESSION") == "1":
       if args.fingerprint is None and not args.revoke:
           print(
               "acf: run from Claude Code, acf-allow needs --fingerprint: run "
               "acf-approval-status and pass the fingerprint it prints, or run acf-allow in a "
               "terminal outside Claude Code",
               file=sys.stderr,
           )
           return 1
   elif not _interactive_terminal():
       print(
           "acf: non-interactive session without a PreToolUse approval hook: review "
           "acf-approval-status and run acf-allow --fingerprint <hex> (or acf-allow --revoke) "
           "in your own interactive terminal",
           file=sys.stderr,
       )
       return 1
   ```
   When `CLAUDE_CODE_CHILD_SESSION` is unset and `_interactive_terminal()` is `False`, bare `acf-allow`, `acf-allow --fingerprint <hex>`, and `acf-allow --revoke` all return `1` before `resolve_repo`, writing nothing.

**`plugins/arch-compliance/python/acf/approval.py` and `plugins/arch-compliance/hooks/posttooluse_gate.py`:**
- Add `APPROVAL_CHANNEL_TEXT = "at a permission prompt the user answers or in the user's own terminal"` beside `HELPER_LIMIT` in `plugins/arch-compliance/python/acf/approval.py:84-88`.
- Update `require_approval` (`plugins/arch-compliance/python/acf/approval.py:192-194`) to interpolate `{APPROVAL_CHANNEL_TEXT}`:
  > `f"... follow the acf-approve skill (acf-approval-status, a review for the user, then acf-allow --fingerprint {APPROVAL_CHANNEL_TEXT}). A CI workflow..."`
  preserving `"acf-allow"`, `"acf-approve"`, `"--trusted-checkout"`, and the `"host detectors need approval: "` prefix asserted by `plugins/arch-compliance/tests/test_approval.py:207-211` and `plugins/arch-compliance/tests/test_diff_cli.py:400-402`.
- Import `APPROVAL_CHANNEL_TEXT` in `plugins/arch-compliance/hooks/posttooluse_gate.py:135` and update `notice` at `:158-161` from `"the user approves at a permission prompt. Never approve another way."` to:
  > `f"acf: host detectors not run: {reason(approval.state, store_path())}; rows skipped: {ids}. To have them run, follow the acf-approve skill; the user approves {APPROVAL_CHANNEL_TEXT}. Never approve another way."`
  preserving `_NOTICE_HEAD`, `"acf-approve"`, row IDs, and reason substrings asserted by `plugins/arch-compliance/tests/test_hooks.py:554-560`.

**`plugins/arch-compliance/skills/acf-approve/SKILL.md`:**
- Update the heading (`:6`) and intro (`:8`) to state both approval channels (at a Claude Code permission prompt or in the user's own interactive terminal).
- Split step 4 (`:21`) by harness:
  - **Claude Code** (`PreToolUse` `approval_prompt.py` active): run `acf-allow --fingerprint <hex>` once, with the fingerprint from step 1; the user answers the permission prompt.
  - **Antigravity and other harnesses without the `PreToolUse` approval hook**: do **not** run `acf-allow` (`cli_allow` refuses non-interactive sessions outside `CLAUDE_CODE_CHILD_SESSION`). Print `acf-allow --fingerprint <hex>` (plus `--repo <path>` if needed) for the user to run once in their own interactive terminal, then stop.
- Update Notes (`:33`) to state that `acf-allow --revoke` uses the same two channels (permission prompt in Claude Code; interactive terminal elsewhere).

### 5.4 `/acf-setup` (`plugins/arch-compliance/skills/acf-setup/SKILL.md`)

1. **Prerequisite & Step 1 (`:10`, `:16`, `:30-36`)**:
   - Name Superpowers installation on Claude Code (`/plugin install superpowers@claude-plugins-official` or marketplace equivalent), Antigravity (`superpowers@antigravity-plugins-partners` or `agy plugin install https://github.com/obra/superpowers`), and generic Agent-Skills harnesses.
   - Note that `arch-compliance` must be installed natively (`~/.gemini/config/plugins.json` or `agy plugin install ./plugins/arch-compliance`), never via `agy plugin import claude` (§1.1 item 2).
2. **Step 2 (`:38-42`) — Resolve roots**:
   - **Host root:** `${CLAUDE_PROJECT_DIR}` when set, else active workspace / `git rev-parse --show-toplevel` / `pwd`.
   - **Plugin root (`<plugin_root>`):** `${CLAUDE_PLUGIN_ROOT}` when set; else locate the `arch-compliance` directory containing `profiles/react-app/` and `profiles/python-service/` (`~/.gemini/config/plugins/arch-compliance`, `.agents/plugins/arch-compliance`, or `<acf-checkout>/plugins/arch-compliance`).
3. **Step 4 (`:68-91`) — Runtime dependencies**:
   - For TypeScript hosts (`:82-90`), run `npm ci --prefix "<acf-checkout>/plugins/arch-compliance/detectors/typescript"` inside the same checkout where `pip install -e ".[dev]"` was run in item 1 (`:75`), because `acf-check-diff` resolves `plugins/arch-compliance/detectors/typescript` relative to the installed `acf` package (`plugins/arch-compliance/python/acf/detectors/typescript_bridge.py:20`). In Claude Code when `${CLAUDE_PLUGIN_ROOT}` is set to a separate cached plugin copy, also run `npm ci --prefix "${CLAUDE_PLUGIN_ROOT}/detectors/typescript"` for `posttooluse_gate.py`.
4. **New Step 6c (after Step 6b `review.yml`, `:143-177`; added to Checklist `:12-28` and Done summary `:301-310`) — Wire host `AGENTS.md` (and optional `CLAUDE.md` `@AGENTS.md`)**:
   - Ask the user for their host spec and plan directories (for example Superpowers defaults `docs/superpowers/specs/` and `docs/superpowers/plans/`, or custom host directories; never invent paths).
   - Determine whether `precommit` has active `ast` or `guard` rows using the CLI check already prescribed in Step 8 (`acf-check-diff --mode worktree --call-site precommit`, `plugins/arch-compliance/skills/acf-setup/SKILL.md:216`: a `"selects no active"` refusal means no active `precommit` rows; never decide by reading YAML by eye).
   - If `<host>/AGENTS.md` already exists, ask before modifying (merge a `## Architecture Compliance (ACF)` section or keep existing; never overwrite silently). Otherwise create `<host>/AGENTS.md` carrying:
     - Pointer to `config/architecture/ARCHITECTURE.md` and `config/architecture/mandates.yml`, stating host architecture + mandate registry override generic Superpowers defaults.
     - Declared spec and plan directories; and, **only when `<host>/config/architecture/ARCHITECTURE.md` requires the adversarial-design-review gate**, a pointer to run `/arch-compliance:adversarial-design-review` between `brainstorming` and `writing-plans` (`config/architecture/ARCHITECTURE.md` remains the one owner of that requirement).
     - Requirement on harnesses without `SubagentStart` to pass applicable host mandates in implementation and review subagent briefs.
     - When the CLI check above confirmed active `precommit` rows: requirement before claiming implementation or branch verification complete to inspect `git status --porcelain` (staging intended new files with `git add` or `git add -N` and removing or ignoring stray untracked files so new source files are visible to `git diff`) and run `acf-check-diff --base origin/<default-branch> --call-site precommit`, plus `--mode staged --call-site precommit` and `--mode worktree --call-site precommit` when uncommitted changes exist (with `PYTHONUTF8=1` noted on Windows when TypeScript mandates are active).
   - If `<host>/CLAUDE.md` exists or the user also uses Claude Code, ask whether to reference `@AGENTS.md` in `<host>/CLAUDE.md`.
5. **Step 7 (`:23-25`, `:178-210`) — `.acf/enabled`, hooks, permissions, and Antigravity sandbox**:
   - Clarify that `.acf/enabled` activates ACF in the host repository: enabling `SubagentStart` / `PostToolUse` in Claude Code and activating `plugins/arch-compliance/rules/AGENTS.md` item 1 in Antigravity.
   - Keep `### Hook registration (Claude Code)` (`:190-210`) and the five backticked `permissions.ask` tokens (`Bash(acf-allow:*)`, `Bash(python -m acf.cli_allow:*)`, `PowerShell(acf-allow:*)`, `PowerShell(python -m acf.cli_allow:*)`, `Edit(~/.acf/**)` at `:25`), preserving `plugins/arch-compliance/tests/test_approval_prompt.py:174-200`.
   - Add `### Antigravity and hookless harnesses`: state that no `plugins/arch-compliance/hooks.json` is shipped; `<host>/AGENTS.md` + `plugins/arch-compliance/rules/AGENTS.md` + `acf-check-diff` (`pre-push`, CI, and pre-completion verification) carry enforcement; host-detector approval runs in the user's own interactive terminal (`acf-approve`); and under Antigravity's `Default` or `Auto` terminal sandbox, paths outside the workspace in the user profile—the editable `acf` checkout and virtualenv, a linked worktree's git common directory, and `<home>/.acf/approvals.json` (which otherwise reads as absent and reports `MISSING`, `plugins/arch-compliance/python/acf/approval.py:114-115`)—are inaccessible inside the sandbox (`https://antigravity.google/docs/sandbox.md`), so `acf-check-diff` and `acf-approval-status` either run outside the sandbox or need absolute `read_file(<abs-path>)` grants for those paths (using full drive-prefixed paths such as `C:/Users/<user>/...` on Windows; `~` and drive-less `/Users/...` fail sandbox validation, `antigravity_probe.out:115-137`).

### 5.5 Doctrine, documentation, and version alignment

Each row below comes from inspecting the files modified in §5.1–§5.4 or running these behavioral and symbol recipes across the tracked tree:
- `git grep -n "CLAUDE_CODE_CHILD_SESSION\|CLAUDE_PLUGIN_ROOT\|CLAUDE_PROJECT_DIR" -- ":!docs/reviews" ":!docs/plans" ":!docs/design"`
- `git grep -n "plugin\.json\|installed_plugins\.json\|installPath" -- ":!docs/reviews" ":!docs/plans" ":!docs/design"`
- `git grep -n "permission prompt\|Never approve another way\|CLAUDE\.md" -- ":!docs/reviews" ":!docs/plans" ":!docs/design" ":!plugins/arch-compliance/tests" ":!tests"`
- `git grep -n "Claude Code" -- ":!docs/reviews" ":!docs/plans" ":!docs/design" ":!plugins/arch-compliance/tests" ":!tests"`

Hits inside `plugins/arch-compliance/hooks/approval_prompt.py` (`:2-13`, `:38`), `plugins/arch-compliance/hooks/inject_constraints.py` (`:7`, `:15`), and `plugins/arch-compliance/hooks/hooks.json` (`:2`, `:10`, `:23`, `:35`) describe Claude Code's own hooks and stay as written; `README.md:116-163` holds historical per-version upgrade notes and stays as written. The table below is per-item and claims no completeness (`config/architecture/ARCHITECTURE.md:265-273`).

| File | Change |
| --- | --- |
| `pyproject.toml:3` | `"0.3.5"` → `"0.3.6"`. |
| `plugins/arch-compliance/.claude-plugin/plugin.json:3-4` | `"0.3.5"` → `"0.3.6"`; description generalized from `"companion for Superpowers (Claude Code)."` to `"companion for Superpowers."`. |
| `plugins/arch-compliance/.antigravity-plugin/plugin.json` (new) | Manifest of §5.1 at version `"0.3.6"`. |
| `plugins/arch-compliance/rules/AGENTS.md` (new) | Always-on plugin activation + full `read_file` skill rule of §5.1. |
| `AGENTS.md` (new) and `CLAUDE.md:1-40` | Move canonical repository session-process rules into `AGENTS.md` (§5.2); replace `CLAUDE.md` with `@AGENTS.md`. |
| `scripts/check_installed_skills.py:5-10` | Update module docstring to document `<INSTALL_PATH>` for Claude Code (`installed_plugins.json`), Antigravity `agy plugin install` (`~/.gemini/config/plugins/arch-compliance`), and Antigravity live-clone `plugins.json` (`<entry-path>/arch-compliance` when `"path"` names `<main-clone>/plugins`, or `<entry-path>` when `"path"` names `<main-clone>/plugins/arch-compliance`). |
| `config/architecture/ARCHITECTURE.md:3-15` (governed surfaces & intro) | Add `plugins/arch-compliance/rules/` and root `AGENTS.md` (`CLAUDE.md`) to the governed-surface list (`:3-9`), and clarify at `:9-13` that `PostToolUse` runs in Claude Code while the CI diff gate, local pre-push gate, and CLI `acf-check-diff` run across harnesses. |
| `config/architecture/ARCHITECTURE.md:180-193` (`**Trust boundary.**`) | Replace the single sentence *"An agent may start `acf-allow --fingerprint`; the plugin's PreToolUse hook makes it prompt, and the user's answer is the approval."* inside `:185-186` (preserving *"and files match."* before it and *"The PostToolUse hook also needs `.acf/enabled`; without an approval it runs the built-ins and reports the skipped host rows, and the diff gate refuses."* at `:186-188`) with: *"In Claude Code (`CLAUDE_CODE_CHILD_SESSION == '1'`), an agent may start `acf-allow --fingerprint` (or `--revoke`); the plugin's PreToolUse hook makes it prompt (and guards file-tool and shell writes to `~/.acf/approvals.json`), and the user's answer is the approval. Outside `CLAUDE_CODE_CHILD_SESSION == '1'`, `acf-allow` requires an interactive terminal (`sys.stdin.isatty() and sys.stdout.isatty()`) and refuses non-interactive agent subprocesses; on harnesses without the PreToolUse hook, the user runs `acf-allow --fingerprint` in their own terminal, and direct writes to `~/.acf/approvals.json` or PTY allocation are governed by the harness's own sandbox and tool permissions."* Keep `:193` test list (`test_cli_allow.py` already listed). |
| `config/architecture/ARCHITECTURE.md:239-247` (`## Prose names no host`) | Add `plugins/arch-compliance/rules/AGENTS.md` to the prose list checked by `plugins/arch-compliance/tests/test_adr_skill_prose.py` (`:242-246`), and update `config/architecture/mandates.yml:193` title to mention the plugin rule. |
| `config/architecture/ARCHITECTURE.md:288-300` (`## Release discipline`) | Add `plugins/arch-compliance/.antigravity-plugin/plugin.json` beside `plugins/arch-compliance/.claude-plugin/plugin.json` and `pyproject.toml` (`:290-291`); document `<INSTALL_PATH>` across Claude Code and Antigravity (`:292-295`); keep the post-merge `v<version>` tag duty (`:298-300`); and replace `"No row: no test enforces this yet."` (`:300`) with `"No row: three-way version equality across pyproject.toml and the two plugin.json manifests is pinned by plugins/arch-compliance/tests/test_antigravity_plugin.py; the byte check and post-merge tag duty are process rules."`. |
| `config/architecture/ARCHITECTURE.md:302-333` (`## Single point of definition`) | Record two intentional multi-surface copies: (1) the version literal in `pyproject.toml`, `plugins/arch-compliance/.claude-plugin/plugin.json`, and `plugins/arch-compliance/.antigravity-plugin/plugin.json` (read by separate external loaders: `pip`, Claude Code, and Antigravity; pinned equal by `plugins/arch-compliance/tests/test_antigravity_plugin.py`); and (2) the host-doctrine-wins override sentence in `plugins/arch-compliance/hooks/constraints_template.md:4` (for Claude `SubagentStart` subagents) and `<host>/AGENTS.md` written by `/acf-setup` Step 6c (for main sessions and hookless harnesses). |
| `SECURITY.md:10` | Name `pyproject.toml`, `plugins/arch-compliance/.claude-plugin/plugin.json`, and `plugins/arch-compliance/.antigravity-plugin/plugin.json` for reporting the installed version. |
| `README.md:3`, `:9-25`, `:32`, `:65`, `:106-115`, plus new `### Upgrading to workflow-generic & Antigravity setup (v0.3.6)` before `:116` | Generalize `:3` and `:9-25` to Claude Code, Antigravity, and `AGENTS.md` / Agent-Skills harnesses; add `## Install (Antigravity)` (`~/.gemini/config/plugins.json` live-clone registration + `agy plugin install ./plugins/arch-compliance`, warning against `agy plugin import claude`) and `## Install (Generic Agent-Skills harness)` alongside `## Install (Claude Code)`; update `/acf-approve` (`:32`) and `acf-check-diff` (`:65`) to state prompt-or-terminal approval; rename `## Hooks` (`:106`) to `## Hooks (Claude Code)`; add v0.3.6 upgrade note covering positive-evidence TTY refusal in `acf-allow`, `<host>/AGENTS.md` + branch/uncommitted `acf-check-diff`, and Antigravity sandbox notes. |
| `docs/guides/SUPERPOWERS_COMPLEMENT.md:3-46`, `:63-90` | Generalize intro (`:3`), add Antigravity and generic Agent-Skills install steps (`:5-22`), add `/acf-approve` to the skills table (`:38-46`), document `<host>/AGENTS.md` override/propagation wiring (`:24-35`), document Antigravity's subagent mapping (`research` vs `self` + `git status --porcelain` and `auditor_model`, §4), and scope `:63-90` hook notes to Claude Code alongside CLI `acf-check-diff` verification. |

---

## 6. Tests

### 6.1 `conftest.py`, `test_cli_allow.py`, and `test_hooks.py`

An AST sweep over `git ls-files '*.py'` finds two test modules importing `acf.cli_allow`: `plugins/arch-compliance/tests/test_cli_allow.py:22` and `plugins/arch-compliance/tests/test_cli_approval_status.py:14`, both governed by `plugins/arch-compliance/tests/conftest.py`.

- `plugins/arch-compliance/tests/conftest.py:10-19` (`_isolated_home`): add `monkeypatch.setattr("acf.cli_allow._interactive_terminal", lambda: True)` beside `monkeypatch.delenv("CLAUDE_CODE_CHILD_SESSION", raising=False)` (`:18`), so existing in-process tests calling `cli_allow.main` under `pytest`'s captured stdio simulate an interactive human terminal unless a test overrides it.
- `plugins/arch-compliance/tests/test_cli_allow.py`:
  - Bind `_REAL_INTERACTIVE_TERMINAL = cli_allow._interactive_terminal` at module import time (before `_isolated_home` patches the attribute on `acf.cli_allow`).
  - `test_interactive_terminal_requires_both_ttys`: using `_REAL_INTERACTIVE_TERMINAL` with `monkeypatch.setattr(sys, "stdin", ...)` and `monkeypatch.setattr(sys, "stdout", ...)`, assert `(True, True) -> True` and `(True, False)`, `(False, True)`, `(False, False) -> False`.
  - `test_non_interactive_without_claude_session_refuses_all_modes`: with `CLAUDE_CODE_CHILD_SESSION` unset and `monkeypatch.setattr("acf.cli_allow._interactive_terminal", lambda: False)`, seed an approved repo, then assert `main(["--repo", str(repo)]) == 1`, `main(["--repo", str(repo), "--fingerprint", _current(repo)]) == 1`, and `main(["--repo", str(repo), "--revoke"]) == 1`, asserting `stderr` mentions `interactive terminal` and `_store_bytes()` is unchanged after each call.
  - `test_claude_child_session_non_interactive_still_allows_fingerprint_and_revoke`: with `monkeypatch.setenv("CLAUDE_CODE_CHILD_SESSION", "1")` and `monkeypatch.setattr("acf.cli_allow._interactive_terminal", lambda: False)`, assert bare `main` returns `1` (`"needs --fingerprint"`), `main` with `--fingerprint` returns `0` and writes the approval, and `main` with `--revoke` returns `0` and removes it.
  - `test_subprocess_piped_stdio_refuses`: invoke `[sys.executable, "-m", "acf.cli_allow", "--repo", str(repo), "--fingerprint", _current(repo)]` via `subprocess.run(..., capture_output=True, text=True)` with `CLAUDE_CODE_CHILD_SESSION` absent from `env` and `PYTHONPATH` set to `PY_DIR.as_posix()`; assert `returncode == 1` and `_store_bytes() is None`.
- `plugins/arch-compliance/tests/test_hooks.py:545-561` (`test_gate_unapproved_hook_skips_host_rows_with_notice`): assert `APPROVAL_CHANNEL_TEXT` (imported from `acf.approval`) appears in both `context` and `out["systemMessage"]`.

### 6.2 `test_adr_skill_invariants.py`, `test_adr_skill_prose.py`, `plugins/arch-compliance/tests/test_antigravity_plugin.py`, and `test_self_host.py`

Rather than duplicating frontmatter or `FORBIDDEN` scanners, existing test modules are widened where they already own the check:

- `plugins/arch-compliance/tests/test_adr_skill_invariants.py:44-50` (`test_both_skills_have_frontmatter_with_a_name_and_description`, renamed to `test_every_skill_has_valid_yaml_frontmatter_matching_directory`): iterate `[d for d in sorted(SKILLS.iterdir()) if d.is_dir()]`, parse the leading `---` YAML frontmatter block with `yaml.safe_load`, and assert `fm["name"] == root.name` and `isinstance(fm.get("description"), str) and fm["description"].strip()` *(external, `https://antigravity.google/docs/build-plugins.md`: "Each `SKILL.md` frontmatter `name` matches its parent directory name (`skills/<name>/SKILL.md`)")*.
- `plugins/arch-compliance/tests/test_adr_skill_prose.py:16-22`: append `SKILLS.parent / "rules" / "AGENTS.md"` to `FILES` (renaming `test_the_seven_files_moved` at `:63` to `test_the_gated_prose_files_exist`), so both existence and `test_the_prose_names_no_origin_host` (`:73-79`, scanning `FILES + REVIEW_FILES` against `FORBIDDEN`) cover `plugins/arch-compliance/rules/AGENTS.md` without a third `FORBIDDEN` list.
- `plugins/arch-compliance/tests/test_antigravity_plugin.py` (new) pins the new manifest, version-parity, and plugin-rule contracts:
  1. **Manifest schema keys and layout:** `plugins/arch-compliance/.antigravity-plugin/plugin.json` parses as UTF-8 JSON; its keys are a subset of the `properties` keys served by `https://antigravity.google/schemas/v1/plugin.json` (`$schema`, `name`, `displayName`, `display_name`, `description`, `version`, `disabled`, `logo`, `suggestedPrompts`, `suggested_prompts`, `skills`, `author`, `homepage`, `repository`, `license`, `keywords`, `extensions`, `source`, `sourcePath`, `source_path`); `"name"` matches both the schema's `^[a-zA-Z0-9_-]+$` and `agy plugin validate --strict`'s kebab-case rule (`"arch-compliance"`); and neither `plugins/arch-compliance/hooks.json` nor `plugins/arch-compliance/plugin.json` exists.
  2. **Three-way version parity:** `pyproject.toml` (`project.version` via `tomllib`), `plugins/arch-compliance/.claude-plugin/plugin.json` (`version`), and `plugins/arch-compliance/.antigravity-plugin/plugin.json` (`version`) are equal (`"0.3.6"`).
  3. **Plugin rule invariants:** `plugins/arch-compliance/rules/AGENTS.md` exists, does not start with YAML frontmatter (`---`), is under Antigravity's `24,000`-byte per-rule-file limit *(external, `https://antigravity.google/docs/rules.md`: "24 KB (`24,000` bytes) per-file limit: Antigravity truncates any single rule file that exceeds 24,000 bytes")*, and names `.acf/enabled` and `read_file`.
- `tests/test_self_host.py` gains `test_agents_md_and_claude_md_single_source`: asserts root `AGENTS.md` exists, names `config/architecture/ARCHITECTURE.md`, `config/architecture/mandates.yml`, `docs/design/`, `docs/plans/`, `/arch-compliance:adversarial-design-review`, `scripts/check_installed_skills.py`, and `--base origin/main --call-site precommit`, and asserts `CLAUDE.md` stripped equals `"@AGENTS.md"`.

### 6.3 Existing guards and suites that must stay green

- `plugins/arch-compliance/tests/test_approval_prompt.py` (including `test_ask_rules_match_needles` against `plugins/arch-compliance/skills/acf-setup/SKILL.md`).
- `tests/test_acf_setup_wiring.py`, `tests/test_check_diff_action.py`, and `tests/test_check_installed_skills.py` (run with POSIX `sh` on `PATH` on Windows).
- `plugins/arch-compliance/tests/test_adr_skill_prose.py`, `plugins/arch-compliance/tests/test_adr_skill_invariants.py`, `plugins/arch-compliance/tests/test_repo_paths.py`, `plugins/arch-compliance/tests/test_repo_tree_guard.py`, `plugins/arch-compliance/tests/test_packaging.py`, `plugins/arch-compliance/tests/test_hooks.py`, `plugins/arch-compliance/tests/test_approval.py`, `plugins/arch-compliance/tests/test_cli_approval_status.py`, `plugins/arch-compliance/tests/test_diff_cli.py`.

---

## 7. Risks

| Risk | Mitigation |
| --- | --- |
| Without a `PostToolUse` hook outside Claude Code, an implementer subagent could commit a Tier-1 violation during per-task Superpowers execution, where bare `--mode worktree` (`git diff`) would scan an empty diff. | `<host>/AGENTS.md` (and this repository's `AGENTS.md`) requires passing host mandates into subagent briefs, checking `git status --porcelain` (staging intended new files with `git add` or `git add -N` and removing or ignoring stray untracked files), and running `acf-check-diff --base origin/<default-branch> --call-site precommit` (for committed branch work) plus `--mode staged` and `--mode worktree` when uncommitted changes exist; local `pre-push` and PR CI check-diff remain deterministic hard gates. |
| Under Antigravity's `Default` or `Auto` terminal sandbox, paths in the user profile outside the workspace—the editable `acf` checkout, virtualenv, linked-worktree git common directory, and `<home>/.acf/approvals.json`—are inaccessible inside the sandbox (`read_store` sees `is_file() == False` and reports `MISSING`, `plugins/arch-compliance/python/acf/approval.py:114-115`). | `/acf-setup` Step 7 and `README.md` document running `acf-check-diff` / `acf-approval-status` outside the sandbox or adding absolute `read_file(<abs-path>)` grants for those paths (using drive-prefixed `C:/Users/...` paths on Windows, `antigravity_probe.out:115-137`). |
| Two skill bodies (`adversarial-design-review/SKILL.md` at `25,901` bytes and `post-merge-housekeeping/SKILL.md` at `28,548` bytes) exceed Antigravity's `24,000`-byte inline skill-body loading limit (`antigravity_probe.out:34-42`). | `plugins/arch-compliance/rules/AGENTS.md` item 2 is an always-on rule (`< 24,000` bytes) instructing Antigravity to read activated `arch-compliance` `SKILL.md` files in full with `read_file`. |
| Running gate skills from a linked git worktree while Antigravity loads skills from a live-clone `plugins.json` entry pointing at the main checkout can drift if the branch edits gate skills. | `AGENTS.md` (§5.2) defines `<INSTALL_PATH>` for `check_installed_skills.py` as `<entry-path>/arch-compliance` (or `<entry-path>` when `"path"` already names `arch-compliance`) from `~/.gemini/config/plugins.json` (never relative `plugins/arch-compliance`), comparing the active worktree against the checkout Antigravity loads. |
| Older Claude Code builds (< v2.1.277) do not load `AGENTS.md` directly. | Keeping `CLAUDE.md` as `@AGENTS.md` uses Claude Code's `@path` import without reading `AGENTS.md` twice on newer builds *(external, `https://code.claude.com/docs/en/memory.md`)* . |

---

## 8. Acceptance

1. Full `pytest` suite passes (with POSIX `sh` on `PATH` and `PYTHONUTF8=1` on Windows), including the new and widened tests in §6.
2. On the clean implementation branch (`git status --porcelain` empty), `PYTHONUTF8=1 python -m acf.cli_check_diff --repo . --base origin/main --call-site ci` and `PYTHONUTF8=1 python -m acf.cli_check_diff --repo . --base origin/main --call-site precommit` both exit `0`.
3. Staging a temporary copy of `plugins/arch-compliance` outside the worktree (or installing via `agy plugin install`) and running `python scripts/check_installed_skills.py <external-copy-path>` prints `installed gate skills identical to the clone` and exits `0`, and modifying one byte under `<external-copy-path>/skills/adversarial-design-review/SKILL.md` makes it exit `1`.
4. Invoking `python -m acf.cli_allow` in a non-interactive subprocess (`capture_output=True`, `CLAUDE_CODE_CHILD_SESSION` unset) exits `1` across bare, `--fingerprint <hex>`, and `--revoke` modes without creating or modifying `~/.acf/approvals.json`.
5. `pyproject.toml:3`, `plugins/arch-compliance/.claude-plugin/plugin.json:3`, and `plugins/arch-compliance/.antigravity-plugin/plugin.json:5` read `"0.3.6"`.
6. `agy plugin validate ./plugins/arch-compliance` exits `0` with `0` errors (`1` rule, `7` skills, `0` hooks).

---

## 9. Left to the builder, and follow-ups

**Left to the builder:**
- Exact prose phrasing in `README.md`, `docs/guides/SUPERPOWERS_COMPLEMENT.md`, `plugins/arch-compliance/skills/acf-setup/SKILL.md`, and `plugins/arch-compliance/skills/acf-approve/SKILL.md` around the contracts and preserved test tokens in §5.3–§5.5.

**Follow-ups (outside this change):**
1. Add a bundled square SVG logo under `plugins/arch-compliance/` and `suggestedPrompts` in `plugins/arch-compliance/.antigravity-plugin/plugin.json` if submitting `arch-compliance` to the Antigravity Partner Marketplace (`antigravity_probe.out:44-47`).
2. Declare UTF-8 subprocess encoding in `plugins/arch-compliance/python/acf/detectors/typescript_bridge.py` (`config/architecture/ARCHITECTURE.md:281-286`), already tracked under `docs/design/PLUGIN_SELF_HOSTING_AND_DOCTRINE.md` §9 follow-up 1, which will allow dropping the Windows `PYTHONUTF8=1` instruction from `AGENTS.md` and `/acf-setup`.
