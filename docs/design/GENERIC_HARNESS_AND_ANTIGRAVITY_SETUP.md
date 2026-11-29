# Workflow-Generic Harness Setup and Antigravity Support for ACF + Superpowers

**Status:** Draft (v1)
**Date:** 2026-11-29
**Spec kinds:** `feature`
**Repo:** `IanDBallard/arch-compliance-for-superpowers`, `main` at `f509fe9` (release 0.3.5), branch `feat/generic-harness-setup`.
**Governing mandates:** `config/architecture/ARCHITECTURE.md` sections `## Fail loud` (`:26-44`), `## No shims` (`:46-55`), `## POSIX paths` (`:57-66`), `## One owner for host paths` (`:115-139`), `## Host detectors and call sites` (`:141-193`, the trust boundary at `:180-191`), `## Declared, never defaulted` (`:195-235`), `## Prose names no host` (`:237-247`), `## Live consumers` (`:257-261`), `## No completeness claims` (`:263-273`), `## Declared text decoding` (`:275-286`), `## Release discipline` (`:288-300`), `## Single point of definition` (`:302-333`), `## Scoped refactor` (`:335-339`), and `## Post-merge` (`:354-365`).
**No state-machine surface.** The design adds or modifies no state machine and no transition; `ApprovalState` (`plugins/arch-compliance/python/acf/approval.py:51-56`) keeps its five members.

---

## 0. Citation convention

Unprefixed paths are this repository at `f509fe9`.

**Proposed files created by this change** (step 2 `proposed_paths`):
- `AGENTS.md`
- `plugins/arch-compliance/.antigravity-plugin/plugin.json`
- `plugins/arch-compliance/rules/AGENTS.md`
- `plugins/arch-compliance/tests/test_antigravity_plugin.py`

**Asserted-absent paths** (step 2 `asserted_absent` — cited because they do not exist in the repository before or after this change):
- `plugins/arch-compliance/hooks.json`
- `plugins/arch-compliance/plugin.json`

**Paths outside the repository** (`~/...`, such as `~/.acf/approvals.json`, `~/.claude/settings.json`, `~/.claude/plugins/installed_plugins.json`, `~/.gemini/config/plugins.json`, `~/.gemini/config/plugins/arch-compliance`, and `~/.gemini/config/skills/`) are user-environment paths on a developer machine, not files in this repository.

Claims resting on external tool documentation are marked *(external)* with their URL and the governing clause quoted adjacent to the claim:
- Antigravity plugin authoring & JSON schema: `https://antigravity.google/docs/build-plugins.md` and `https://antigravity.google/schemas/v1/plugin.json`
- Antigravity plugin installation & management: `https://antigravity.google/docs/plugins.md`
- Antigravity workspace & plugin rules: `https://antigravity.google/docs/rules.md`
- Antigravity lifecycle hooks: `https://antigravity.google/docs/hooks.md`
- Antigravity agent permissions & sandbox: `https://antigravity.google/docs/permissions.md`
- Superpowers installation guide: `https://raw.githubusercontent.com/obra/superpowers/main/README.md`
- Claude Code project instructions & `AGENTS.md`: `https://code.claude.com/docs/en/memory.md`
- Claude Code environment variables: `https://code.claude.com/docs/en/env-vars.md`

---

## 1. Problem and current state

### 1.1 The core engine is harness-neutral; the outer shell is Claude-only

At `f509fe9`, ACF's runtime and skill procedures already execute without Claude-specific APIs:
- The Python package (`pyproject.toml:1-41`) exposes four console entry points (`acf-allow`, `acf-approval-status`, `acf-check-diff`, `acf-check-llm` at `pyproject.toml:18-22`), reads host declarations through `acf.repo` (`plugins/arch-compliance/python/acf/repo.py:22-42`), and supports both `"anthropic"` and `"gemini"` in the Tier-2 LLM judge (`plugins/arch-compliance/python/acf/judge.py:22-27`).
- Host CI and local pre-push enforcement run `acf-check-diff` through `.github/actions/check-diff/action.yml` and a POSIX `sh` pre-push snippet (`plugins/arch-compliance/skills/acf-setup/SKILL.md:218-259`), independent of which coding agent authored the commits.
- Each directory returned by `ls plugins/arch-compliance/skills` (`acf-approve`, `acf-mandate`, `acf-setup`, `adversarial-design-review`, `architecture-review`, `post-merge-housekeeping`, `responding-to-adversarial-review`) carries a `SKILL.md` with YAML frontmatter `name` and `description`, the standard Agent Skills format used by Superpowers across Claude Code, Antigravity, Codex, and other harnesses *(external, `https://raw.githubusercontent.com/obra/superpowers/main/README.md`: "Install Superpowers as a plugin from this repository: `agy plugin install https://github.com/obra/superpowers`")*.

Four outer-shell surfaces prevent installing and running ACF + Superpowers in tandem on Google Antigravity (and other Agent-Skills harnesses) without ad-hoc manual copying:

1. **No Antigravity plugin manifest or rule bundle.** `plugins/arch-compliance/` ships `plugins/arch-compliance/.claude-plugin/plugin.json:1-11` and `.claude-plugin/marketplace.json:1-13` at the repository root, with no `plugins/arch-compliance/.antigravity-plugin/plugin.json` and no `plugins/arch-compliance/rules/AGENTS.md`. Antigravity's plugin loader requires a manifest at `<plugin-root>/plugin.json` or `<plugin-root>/.antigravity-plugin/plugin.json` *(external, `https://antigravity.google/docs/build-plugins.md`: "Place `plugin.json` at `<plugin-root>/plugin.json` for standalone Antigravity plugins, or inside `<plugin-root>/.antigravity-plugin/plugin.json` for multi-provider repositories that also ship `.claude-plugin/plugin.json` or `.cursor-plugin/plugin.json`")*.
2. **Repository and host instructions live only in `CLAUDE.md` and Claude hooks.**
   - This repository's Superpowers overrides (spec path, plan path, `adversarial-design-review` terminal state after `brainstorming`, `scripts/check_installed_skills.py`, citation convention, and Windows `PYTHONUTF8=1` note) live in `CLAUDE.md:1-40`, with no root `AGENTS.md`. Antigravity discovers workspace rules from `<dir>/AGENTS.md` or `<dir>/GEMINI.md` *(external, `https://antigravity.google/docs/rules.md`: "You can place an `AGENTS.md` or `GEMINI.md` file—or a `.agents/rules/` directory—in your workspace folder and in any parent folder up to the repository root")*, not from `CLAUDE.md`.
   - In bootstrapped host repositories, `/acf-setup` (`plugins/arch-compliance/skills/acf-setup/SKILL.md:93-210`) writes `config/architecture/mandates.yml`, `config/architecture/ARCHITECTURE.md`, `config/architecture/review.yml`, and `.acf/enabled`, relying on Claude Code's `SubagentStart` (`plugins/arch-compliance/hooks/inject_constraints.py:1-179`) and `PostToolUse` (`plugins/arch-compliance/hooks/posttooluse_gate.py:1-393`) hooks to inject host constraints and gate edits. On a harness without those hooks, nothing in the host root tells the agent or its subagents that host `config/architecture/` overrides Superpowers defaults or that `acf-check-diff` must run before completion.
3. **`/acf-setup` assumes Claude Code variables and install commands.**
   - Step 1 (`plugins/arch-compliance/skills/acf-setup/SKILL.md:10`, `:30-36`) names only `/plugin install superpowers@superpowers-dev`.
   - Step 2 (`:40-41`) and Step 4 (`:85`) reference `${CLAUDE_PROJECT_DIR}` and `${CLAUDE_PLUGIN_ROOT}` (`npm ci --prefix "${CLAUDE_PLUGIN_ROOT}/detectors/typescript"`). Meanwhile, `acf`'s TypeScript detector bridge locates its Node scanner relative to `typescript_bridge.py` itself:
     > `_PACK_ROOT = Path(__file__).resolve().parents[3] / "detectors" / "typescript"` (`plugins/arch-compliance/python/acf/detectors/typescript_bridge.py:20`)
     so `acf-check-diff` resolves `plugins/arch-compliance/detectors/typescript` inside the editable Python checkout installed in Step 4 (`pip install -e ".[dev]"` at `plugins/arch-compliance/skills/acf-setup/SKILL.md:75`), whereas Claude's `posttooluse_gate.py` imports `acf` from its own plugin copy (`plugins/arch-compliance/hooks/posttooluse_gate.py:38-42`).
4. **The host-detector approval boundary checks only `CLAUDE_CODE_CHILD_SESSION` and has no hook guard on Antigravity.**
   - `acf-allow` (`plugins/arch-compliance/python/acf/cli_allow.py:54-65`) checks `os.environ.get("CLAUDE_CODE_CHILD_SESSION") == "1"` to require `--fingerprint`, relying on Claude Code's `PreToolUse` hook (`plugins/arch-compliance/hooks/approval_prompt.py:1-103`, registered with `"onFailure": "block"` in `plugins/arch-compliance/hooks/hooks.json:12`) to force a user permission prompt whenever an agent runs `acf-allow --fingerprint <hex>`.
   - On Antigravity, command subprocesses started by the agent carry `ANTIGRAVITY_AGENT=1` in `os.environ` (observed in Antigravity `run_command` under `ANTIGRAVITY_LS_VERSION=hub-2.35.0`), not `CLAUDE_CODE_CHILD_SESSION=1`. Furthermore, Antigravity hooks fail open on non-zero exit codes *(external, `https://antigravity.google/docs/build-plugins.md`: "Any non-zero exit code is logged as a hook execution error and ignored (failing open)")*. Without an Antigravity `PreToolUse` hook, an Antigravity agent following today's `acf-approve` step 4 (`plugins/arch-compliance/skills/acf-approve/SKILL.md:21`, *"Run `acf-allow --fingerprint <hex>` once"*) under an auto-approving preset (`Auto` or `Turbo`, *external, `https://antigravity.google/docs/permissions.md`*) could write `~/.acf/approvals.json` without a human prompt, violating `config/architecture/ARCHITECTURE.md:180-188` (`**Trust boundary.**`).

---

## 2. Approaches considered

### 2.1 Hook model outside Claude Code

| Option | What it trades | Outcome |
| --- | --- | --- |
| **A. Zero Antigravity hooks — workflow-generic spine (`AGENTS.md` + `acf-check-diff` CLI / `pre-push` / CI) + fail-closed `cli_allow` refusal.** | Zero per-harness hook adapters to maintain. Constraint injection uses host `AGENTS.md` + `plugins/arch-compliance/rules/AGENTS.md`; Tier-1 gating uses `acf-check-diff` during Superpowers verification, local `pre-push`, and CI; host-detector approval runs once per repository in the user's own terminal because `cli_allow` refuses `ANTIGRAVITY_AGENT=1`. Loses per-edit `PostToolUse` feedback and remote prompt-based approval outside Claude Code. | **Chosen** by the user, 2026-11-29. |
| B. Generic spine + Antigravity `PreToolUse` approval hook only. | Enables prompt-based approval on Antigravity, at the cost of maintaining `plugins/arch-compliance/hooks.json`, Antigravity tool-name matchers across App/CLI/IDE, and stdout-JSON fail-closed error handling. | Rejected (exceeds minimal AI-tool-specific wiring goal). |
| C. Full Antigravity hook parity (`SessionStart`, `PreToolUse`, `PostInvocation`/`Stop`). | Replicates Claude hook behavior on Antigravity, but Antigravity has no `SubagentStart` event and its `PostToolUse` returns `{}` without blocking or injecting context *(external, `https://antigravity.google/docs/hooks.md`)*, requiring stateful `PostToolUse` + `PostInvocation`/`Stop` plumbing specific to one vendor. | Rejected. |

### 2.2 Machine installation and plugin layout

| Approach | What it trades | Outcome |
| --- | --- | --- |
| **1. Dual-manifest inside `plugins/arch-compliance/` + live-clone `~/.gemini/config/plugins.json` registration (with `agy plugin install ./plugins/arch-compliance` also supported).** | Adds two static files (`plugins/arch-compliance/.antigravity-plugin/plugin.json` and `plugins/arch-compliance/rules/AGENTS.md`). Works in Antigravity App, IDE, and CLI even when the `agy` CLI binary is absent from `PATH`, keeps `acf.repo` free of user-editor config paths, and avoids skill-copy drift in live-clone mode while staying valid for `agy plugin install` and `agy plugin validate`. | **Chosen** by the user, 2026-11-29. |
| 2. Add an `acf-install` Python console script that edits `~/.gemini/config/plugins.json`. | Saves editing a 5-line JSON file once per machine, but embeds Antigravity user-config paths and mutation rules inside the `acf` runtime package (`## One owner for host paths`, `config/architecture/ARCHITECTURE.md:117-120`). | Rejected. |
| 3. Repo-root `.antigravity-plugin/` manifest pointing `"skills"` into `./plugins/arch-compliance/skills`. | Enables `agy plugin install https://github.com/IanDBallard/arch-compliance-for-superpowers`, but ACF still requires a local Python editable install and `npm ci` (`plugins/arch-compliance/python/acf/detectors/typescript_bridge.py:20`); splits plugin files across repo root and `plugins/arch-compliance/`; and copies repo-level `tests/` and `docs/reviews/` when installed. | Rejected. |

---

## 3. Decisions

1. **Co-locate `plugins/arch-compliance/.antigravity-plugin/plugin.json` and `plugins/arch-compliance/rules/AGENTS.md` inside `plugins/arch-compliance/`, with no `plugins/arch-compliance/hooks.json`.**
   - `plugins/arch-compliance/.antigravity-plugin/plugin.json` declares the Antigravity v1 manifest schema (`https://antigravity.google/schemas/v1/plugin.json`), `name: "arch-compliance"`, `displayName`, `version`, `description`, `author`, `homepage`, `repository`, and `license` (§5.1).
   - Antigravity loads `plugins/arch-compliance/.antigravity-plugin/plugin.json` without touching `plugins/arch-compliance/.claude-plugin/plugin.json` *(external, `https://antigravity.google/docs/build-plugins.md`: "inside `<plugin-root>/.antigravity-plugin/plugin.json` for multi-provider repositories that also ship `.claude-plugin/plugin.json`")*.
   - Native Antigravity plugins load hooks from `<plugin-root>/hooks.json` and ignore `hooks/hooks.json` *(external, `https://antigravity.google/docs/build-plugins.md`: "Other tool-specific files that Antigravity does not load from a native plugin (such as a root `GEMINI.md`, `hooks/hooks.json`, or `commands/`) emit similar warnings and can remain in the repository")*. Omitting `plugins/arch-compliance/hooks.json` leaves `plugins/arch-compliance/hooks/hooks.json` intact for Claude Code and inert in Antigravity.
2. **Split portable activation (`plugins/arch-compliance/rules/AGENTS.md`) from host-specific declarations (`<host>/AGENTS.md`).**
   - The two files own disjoint concerns (`## Single point of definition`, `config/architecture/ARCHITECTURE.md:304-306`):
     - `plugins/arch-compliance/rules/AGENTS.md` (plain Markdown, no YAML frontmatter; *external, `https://antigravity.google/docs/build-plugins.md`: "`rules/AGENTS.md` (or `rules/GEMINI.md`): Loaded automatically as an always-on rule whenever the plugin is enabled (no YAML frontmatter required)"*) owns the portable `.acf/enabled` activation contract: when `.acf/enabled` exists in the workspace, read `config/architecture/ARCHITECTURE.md`, `config/architecture/mandates.yml`, and any root `AGENTS.md`, propagate applicable host mandates into subagent briefs, run `adversarial-design-review` after `brainstorming` when `config/architecture/adr.yml` exists, and run `acf-check-diff --mode worktree --call-site precommit` before claiming verification complete (when active `precommit` rows exist); without `.acf/enabled`, take no ACF action unless running `/acf-setup`.
     - `<host>/AGENTS.md` (written or merged by `/acf-setup` Step 6c, §5.4) owns that host repository's committed declarations (its spec directory, plan directory, whether `config/architecture/adr.yml` gates `brainstorming` → `writing-plans`, host release/citation notes, and `acf-check-diff` command) so every teammate and every `AGENTS.md`-reading tool (Antigravity, Claude Code, Codex, Cursor) receives the host's rules from source control.
   - Where a host also uses Claude Code alongside a `<host>/CLAUDE.md` file, `/acf-setup` offers (on user confirmation) to reference `@AGENTS.md` from `<host>/CLAUDE.md` rather than duplicating the block. Claude Code expands `@AGENTS.md` inside `CLAUDE.md` without an external-import prompt because the target lies inside the working directory, and does not read `AGENTS.md` twice *(external, `https://code.claude.com/docs/en/memory.md`: "A `CLAUDE.md` that already imports `AGENTS.md` -> Your `CLAUDE.md`, with `AGENTS.md` included through the import" and "Claude Code skips an `AGENTS.md` it has already loaded, so one that your `CLAUDE.md` imports or symlinks to isn't read twice")*.
3. **Self-host `AGENTS.md` in this repository and delegate `CLAUDE.md` to `@AGENTS.md`.**
   - Move the pointer-and-process content of `CLAUDE.md:1-40` into root `AGENTS.md` with harness-neutral skill names and `<INSTALL_PATH>` guidance covering both Claude Code and Antigravity (§5.2).
   - Replace `CLAUDE.md` with `@AGENTS.md` (one line), keeping one canonical definition (`config/architecture/ARCHITECTURE.md:304-306`).
4. **Refuse `acf-allow` unconditionally when `ANTIGRAVITY_AGENT == "1"`.**
   - In `plugins/arch-compliance/python/acf/cli_allow.py` (§5.3), before reading the repository or touching `~/.acf/approvals.json`, if `os.environ.get("ANTIGRAVITY_AGENT") == "1"`, print an actionable refusal to `stderr` and return `1`—whether or not `--fingerprint` or `--revoke` was passed.
   - `CLAUDE_CODE_CHILD_SESSION == "1"` keeps its existing behavior (`plugins/arch-compliance/python/acf/cli_allow.py:54-65`) because Claude Code ships `PreToolUse` `approval_prompt.py` with `"onFailure": "block"` (`plugins/arch-compliance/hooks/hooks.json:4-16`).
   - `/acf-approve` (`plugins/arch-compliance/skills/acf-approve/SKILL.md`, §5.3) branches explicitly at step 4: run `acf-allow --fingerprint <hex>` for the permission prompt in Claude Code; on Antigravity or any harness without the approval hook, do not invoke `acf-allow`—print `acf-allow --fingerprint <hex>` for the user to run once per repository in their own terminal.
5. **Keep the four gate, audit, and housekeeping skills unchanged.**
   - `adversarial-design-review`, `responding-to-adversarial-review`, `architecture-review`, and `post-merge-housekeeping` delegate subagents through `superpowers:dispatching-parallel-agents` (`plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:196-197`, `plugins/arch-compliance/skills/architecture-review/SKILL.md:118`) and execute standard Python and `git` commands. Superpowers maps subagent dispatch to Antigravity's `invoke_subagent` (`self` / `research`). Leaving those four skill directories as-is preserves `plugin.gate-prose-names-no-host` (`plugins/arch-compliance/tests/test_adr_skill_prose.py:16-39`).
6. **Support live-clone registration (`~/.gemini/config/plugins.json`) and `agy plugin install` equally.**
   - Document both Antigravity installation paths in `README.md` and `docs/guides/SUPERPOWERS_COMPLEMENT.md` (§5.5):
     1. Live-clone registration in `~/.gemini/config/plugins.json` (`{"entries": [{"path": "<clone>/plugins"}]}`), which scans one level deep, works in Antigravity App, IDE, and CLI even without the `agy` binary on `PATH`, and keeps installed skills identical to the clone by construction.
     2. CLI copy installation via `agy plugin install ./plugins/arch-compliance` *(external, `https://antigravity.google/docs/plugins.md`: "`agy plugin install </path/to/local/plugin>`")*, unpacked to `~/.gemini/config/plugins/arch-compliance`, verified before gate runs by `python scripts/check_installed_skills.py <INSTALL_PATH>` (`scripts/check_installed_skills.py:27-38`).
   - Bump the version from `0.3.5` to `0.3.6` across `pyproject.toml`, `plugins/arch-compliance/.claude-plugin/plugin.json`, and `plugins/arch-compliance/.antigravity-plugin/plugin.json`, and pin version equality across those three files with a test (§6.2).

---

## 4. Non-goals and residual exposure

- **No Antigravity lifecycle hooks (`PreToolUse`, `PostToolUse`, `SessionStart`, `PostInvocation`, `Stop`).** Outside Claude Code, constraints arrive via `<host>/AGENTS.md` + `plugins/arch-compliance/rules/AGENTS.md` rather than `SubagentStart`, and Tier-1 violations are caught when the agent runs `acf-check-diff --mode worktree --call-site precommit`, at `git push` (via the guarded `pre-push` hook of `plugins/arch-compliance/skills/acf-setup/SKILL.md:250-259`), and in pull-request CI (`.github/actions/check-diff/action.yml`).
- **Agent-session refusal in `cli_allow.py` covers `ANTIGRAVITY_AGENT == "1"` and `CLAUDE_CODE_CHILD_SESSION == "1"`, not arbitrary third-party agents.**
  - Another unhooked coding agent that sets neither variable is not detected by `cli_allow.py`; there, `/acf-approve` step 4's prose instruction (*"On Antigravity or any harness without that PreToolUse hook, do not run `acf-allow` yourself"*) and the user's own tool permissions govern execution, matching the existing residual in `docs/design/HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md:147-148` (*"Whoever can write the user's home directory, or run `acf-allow`, can approve"*).
  - Under Antigravity, an agent determined to bypass `cli_allow.py` could unset `ANTIGRAVITY_AGENT` in a shell command or call `acf.approval.write_approval` from Python if the user's Antigravity permissions allow unrestricted commands and writes outside the workspace (`~/.acf/approvals.json`). Under Antigravity's `Default` preset, `~/.acf/approvals.json` lies outside the workspace sandbox, so writing to it prompts for outside-sandbox approval unless the user granted `write_file(~/.acf/)` or selected `Turbo` *(external, `https://antigravity.google/docs/permissions.md`: "Workspace files: Reading and writing files inside your active project directory is allowed without prompting, while non-workspace files require approval")*. Decision 4 blocks non-adversarial agent execution of `acf-allow` under every preset, including `Turbo`.
- **No automatic mutation of `~/.gemini/config/plugins.json`, `~/.gemini/config/config.json`, or `~/.gemini/config/skills/`.** Installation instructions and `/acf-setup` tell the user what to add or remove; ACF runtime code touches no files under `~/.gemini/`.
- **No change to `ACF_JUDGE_PROVIDER` defaults.** `DEFAULT_PROVIDER = "anthropic"` (`plugins/arch-compliance/python/acf/judge.py:25`, recorded in `config/architecture/ARCHITECTURE.md:226-229`) remains unchanged, with no cross-provider fallback (`## Fail loud`, `## No shims`). Antigravity users who enable enforced `detection: llm` mandates set `ACF_JUDGE_PROVIDER=gemini` alongside `GEMINI_API_KEY` or `GOOGLE_API_KEY`.
- **No Marketplace submission or bundled logo asset in this change.** `logo` and `suggestedPrompts` are optional in the Antigravity v1 plugin JSON schema (`required: ["name"]`, *external, `https://antigravity.google/schemas/v1/plugin.json`*). Adding a square logo asset under `plugins/arch-compliance/` for partner Marketplace submission is a separate change if Marketplace publishing is later desired.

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

Each key in this object belongs to the official schema's `properties` (`$schema`, `name`, `displayName`, `version`, `description`, `author`, `homepage`, `repository`, `license`; `additionalProperties: false` at `https://antigravity.google/schemas/v1/plugin.json`). `plugins/arch-compliance/.claude-plugin/plugin.json:3-4` updates `"version"` to `"0.3.6"` and drops `" (Claude Code)"` from `"description"` so both manifests describe the cross-harness plugin accurately.

**`plugins/arch-compliance/rules/AGENTS.md`** (new, plain Markdown, no YAML frontmatter):

```markdown
# Architecture Compliance Framework (ACF) — Companion Rule

Apply this rule only when `.acf/enabled` exists in the active repository root (otherwise ignore it unless running `/acf-setup`):

1. **Override contract:** Read `config/architecture/ARCHITECTURE.md`, `config/architecture/mandates.yml`, and the repository's `AGENTS.md` (when present) before substantive work. Where host doctrine, registry rows, or repository `AGENTS.md` overrides conflict with generic Superpowers defaults (spec/plan locations, mandatory review gates, verification commands, fail-loud / no-shim rules), the host rules win.
2. **Spec gate:** When `config/architecture/adr.yml` exists in the repository, run `adversarial-design-review` against the committed spec after `brainstorming`, and proceed to `writing-plans` only on a cleared outcome (`CLEARED`, `CLEARED_WITH_ABSORPTIONS` with absorptions folded in, or `CLEARED_BY_VERIFICATION_PASS`).
3. **Subagent constraint propagation:** When dispatching implementation or review subagents on a harness without `SubagentStart` hook injection, include the applicable host mandates and doctrine constraints in each subagent's brief or global-constraints block.
4. **Pre-completion gate:** Before claiming implementation or branch verification complete, run `acf-check-diff --mode worktree --call-site precommit` when the registry declares active `precommit` rows (and fix any `BLOCK` findings rather than bypassing the gate).
```

### 5.2 Root `AGENTS.md` and `CLAUDE.md` in this repository

**`AGENTS.md`** (new, repository root) carries the single canonical text moved from `CLAUDE.md:1-40`, with two updates:
1. Line 15's `/arch-compliance:adversarial-design-review <spec>` and line 20's `arch-compliance:responding-to-adversarial-review` become `/adversarial-design-review <spec>` (`arch-compliance:adversarial-design-review` in Claude Code) and `responding-to-adversarial-review`, so the instructions resolve in both harnesses.
2. Lines 22-25 (`python scripts/check_installed_skills.py <INSTALL_PATH>`) define `<INSTALL_PATH>` for each harness:
   - Claude Code: the plugin's `installPath` in `~/.claude/plugins/installed_plugins.json`.
   - Antigravity: `~/.gemini/config/plugins/arch-compliance` when installed via `agy plugin install`, or `plugins/arch-compliance` when registered live from this clone via `~/.gemini/config/plugins.json`.

**`CLAUDE.md`** (modified, repository root) becomes:

```markdown
@AGENTS.md
```

`scripts/check_installed_skills.py:5-8` updates its module docstring to name both install locations alongside its existing `<INSTALL_PATH>/skills/<skill>` byte comparison (`:27-38`), whose code needs no change because both Claude Code and Antigravity unpack skills at `<INSTALL_PATH>/skills/<skill>/`.

### 5.3 `acf-allow`, `require_approval`, and `/acf-approve`

**`plugins/arch-compliance/python/acf/cli_allow.py`:**
1. Update the module docstring (`:1-7`) to state both approval channels: at a Claude Code permission prompt (guarded by the plugin's `PreToolUse` hook, with `--fingerprint`) or in the user's own terminal (required on unhooked agent harnesses such as Antigravity).
2. Before the `CLAUDE_CODE_CHILD_SESSION` check at `:54-65`, add:
   ```python
   if os.environ.get("ANTIGRAVITY_AGENT") == "1":
       print(
           "acf: run from an Antigravity agent session, acf-allow is refused because "
           "no PreToolUse hook guards approval here: review acf-approval-status and run "
           "acf-allow --fingerprint <hex> (or acf-allow --revoke) in your own terminal",
           file=sys.stderr,
       )
       return 1
   ```
   This runs before `resolve_repo` (`:67`) and returns `1` regardless of `--fingerprint` or `--revoke`, writing nothing.

**`plugins/arch-compliance/python/acf/approval.py`:**
- Update `require_approval` (`:190-196`) from:
  > `"Ask the user to approve them: follow the acf-approve skill (acf-approval-status, a review for the user, then acf-allow --fingerprint at a permission prompt the user answers)."`
  to:
  > `"Ask the user to approve them: follow the acf-approve skill (acf-approval-status, a review for the user, then acf-allow --fingerprint at a permission prompt the user answers or in the user's own terminal)."`
  Both `"acf-approve"` and `"acf-allow"` remain substrings of the message, preserving `plugins/arch-compliance/tests/test_approval.py:209-211` and `plugins/arch-compliance/tests/test_diff_cli.py:400-401`.

**`plugins/arch-compliance/skills/acf-approve/SKILL.md`:**
- Line 6 heading and line 8 intro state that the user approves either at a Claude Code permission prompt (backed by the plugin's `PreToolUse` hook) or in their own terminal on harnesses without that hook (such as Antigravity).
- Step 4 (`:21`) splits explicitly by harness:
  - **Claude Code** (where the plugin's `PreToolUse` hook guards `acf-allow`): run `acf-allow --fingerprint <hex>` once, with the fingerprint from step 1; the user answers the permission prompt.
  - **Antigravity and other harnesses without the `PreToolUse` approval hook**: do **not** invoke `acf-allow` (`cli_allow` refuses `ANTIGRAVITY_AGENT=1`). Print `acf-allow --fingerprint <hex>` (and `--repo <path>` if needed) for the user to run once in their own terminal, then stop.
- Notes (`:33`): state that `acf-allow --revoke` uses the same channel (permission prompt in Claude Code; user's own terminal on Antigravity).

### 5.4 `/acf-setup` (`plugins/arch-compliance/skills/acf-setup/SKILL.md`)

1. **Prerequisite & Step 1 (`:10`, `:16`, `:30-36`)**:
   - Name both Claude Code (`/plugin install superpowers@claude-plugins-official` or equivalent) and Antigravity (`superpowers@antigravity-plugins-partners` from Customizations > Marketplace, or `agy plugin install https://github.com/obra/superpowers`), plus generic Agent-Skills installation for other harnesses.
   - On Antigravity, check `~/.gemini/config/skills/` for loose manual copies of Superpowers skills or ACF skills (`acf-setup`, `acf-mandate`, `acf-approve`, `architecture-review`, `adversarial-design-review`, `responding-to-adversarial-review`, `post-merge-housekeeping`). Warn the user to remove loose copies so global skill folders in `~/.gemini/config/skills/` do not shadow the installed plugins.
2. **Step 2 (`:38-42`) — Resolve roots**:
   - **Host root:** `${CLAUDE_PROJECT_DIR}` when set, else active workspace / `git rev-parse --show-toplevel` / `pwd`.
   - **Plugin root (`<plugin_root>`):** `${CLAUDE_PLUGIN_ROOT}` when set; else locate the `arch-compliance` plugin directory containing `profiles/react-app/` and `profiles/python-service/` (`~/.gemini/config/plugins/arch-compliance`, `.agents/plugins/arch-compliance`, or from the editable Python package via `python -c "import acf; from pathlib import Path; print(Path(acf.__file__).resolve().parents[2].as_posix())"`).
3. **Step 4 (`:68-91`) — Runtime dependencies**:
   - For TypeScript hosts (`:82-90`), run `npm ci` inside the TypeScript detector directory that `acf`'s TypeScript bridge resolves (`python -c "from acf.detectors.typescript_bridge import _PACK_ROOT; print(_PACK_ROOT.as_posix())"`, which is `plugins/arch-compliance/detectors/typescript` inside the editable checkout; in Claude Code when the `PostToolUse` hook runs from a separate cached `${CLAUDE_PLUGIN_ROOT}`, also run `npm ci --prefix "${CLAUDE_PLUGIN_ROOT}/detectors/typescript"` when `${CLAUDE_PLUGIN_ROOT}` is set and differs from `_PACK_ROOT.parent.parent`).
4. **New Step 6c (after Step 6b `review.yml`, `:144-176`; added to Checklist `:12-28` and Done summary `:302-310`) — Wire host `AGENTS.md` (and optional `CLAUDE.md` `@AGENTS.md`)**:
   - Ask the user for their preferred spec/plan paths (Superpowers defaults `docs/superpowers/specs/` and `docs/superpowers/plans/`, or custom host directories) and whether `config/architecture/adr.yml` will gate `brainstorming` → `writing-plans`.
   - If `<host>/AGENTS.md` already exists, ask before modifying (merge a `## Architecture Compliance (ACF)` section or keep existing; never overwrite silently). Otherwise create `<host>/AGENTS.md` with:
     - Pointer to `config/architecture/ARCHITECTURE.md` and `config/architecture/mandates.yml`, stating host doctrine and registry win over generic Superpowers defaults.
     - Declared spec and plan locations, plus the `adversarial-design-review` terminal-state rule if `config/architecture/adr.yml` is present.
     - Requirement to include applicable host mandates in implementation/review subagent briefs and to run `acf-check-diff --mode worktree --call-site precommit` before claiming work complete (with `PYTHONUTF8=1` noted on Windows when TypeScript mandates are active).
   - If `<host>/CLAUDE.md` exists or the user also uses Claude Code, ask whether to add `@AGENTS.md` to `<host>/CLAUDE.md` so both harnesses share one file.
5. **Step 7 (`:23-25`, `:178-210`) — `.acf/enabled`, hooks, and permissions**:
   - Clarify that `.acf/enabled` activates ACF in the host repository: turning on automatic plugin hooks in Claude Code and activating `plugins/arch-compliance/rules/AGENTS.md` in Antigravity.
   - Keep `### Hook registration (Claude Code)` (`:190-210`) and the five backticked `permissions.ask` tokens (`Bash(acf-allow:*)`, `Bash(python -m acf.cli_allow:*)`, `PowerShell(acf-allow:*)`, `PowerShell(python -m acf.cli_allow:*)`, `Edit(~/.acf/**)` at `:25`), preserving `plugins/arch-compliance/tests/test_approval_prompt.py:174-200`.
   - Add `### Antigravity and hookless harnesses`: state that no `plugins/arch-compliance/hooks.json` is used; `<host>/AGENTS.md` + `plugins/arch-compliance/rules/AGENTS.md` + `acf-check-diff` (`pre-push`, CI, and pre-completion verification) carry enforcement; host detector approval runs in the user's terminal following `acf-approve`; and when host detector rows exist under Antigravity's `Default` or `Auto` sandbox presets, offer printing `read_file(~/.acf/approvals.json)` for the user to add to Antigravity Settings > Global Permissions > Allow (read-only access so `acf-check-diff` and `acf-approval-status` can read the store inside the sandbox without granting write access).

### 5.5 Doctrine, documentation, and version alignment

Each row below comes from inspecting the files changed above or running the recipes:
- `git grep -n "CLAUDE_CODE_CHILD_SESSION\|CLAUDE_PLUGIN_ROOT\|CLAUDE_PROJECT_DIR" -- ":!docs/reviews" ":!docs/plans" ":!docs/design"`
- `git grep -n "plugin\.json" -- ":!docs/reviews" ":!docs/plans" ":!docs/design"`
- `git grep -n "Claude Code" README.md docs/guides/SUPERPOWERS_COMPLEMENT.md config/architecture/ARCHITECTURE.md plugins/arch-compliance/skills/acf-setup/SKILL.md plugins/arch-compliance/skills/acf-approve/SKILL.md`

The table is per-item and makes no completeness claim (`config/architecture/ARCHITECTURE.md:265-273`). Historical upgrade notes in `README.md:116-163` and already-approved specs under `docs/design/` record past releases and are left as written.

| File | Change |
| --- | --- |
| `pyproject.toml:3` | `"0.3.5"` → `"0.3.6"`. |
| `plugins/arch-compliance/.claude-plugin/plugin.json:3-4` | `"0.3.5"` → `"0.3.6"`; description generalized from `"companion for Superpowers (Claude Code)."` to `"companion for Superpowers."`. |
| `plugins/arch-compliance/.antigravity-plugin/plugin.json` (new) | Manifest of §5.1 at version `"0.3.6"`. |
| `plugins/arch-compliance/rules/AGENTS.md` (new) | Always-on companion rule of §5.1. |
| `AGENTS.md` (new) and `CLAUDE.md:1-40` | Move canonical repository overrides into `AGENTS.md` (§5.2); replace `CLAUDE.md` with `@AGENTS.md`. |
| `scripts/check_installed_skills.py:5-8` | Update module docstring to document `<INSTALL_PATH>` for both Claude Code (`installed_plugins.json`) and Antigravity (`~/.gemini/config/plugins/arch-compliance` or live-clone `plugins/arch-compliance`). |
| `config/architecture/ARCHITECTURE.md:9-13` (intro) | Clarify that the `PostToolUse` hook runs in Claude Code, while the CI diff gate, local pre-push gate, and CLI `acf-check-diff` run across harnesses. |
| `config/architecture/ARCHITECTURE.md:180-193` (`**Trust boundary.**`) | State both approval channels: in Claude Code an agent may start `acf-allow --fingerprint` behind the plugin's `PreToolUse` hook; under `ANTIGRAVITY_AGENT=1` `cli_allow` refuses and the user runs `acf-allow --fingerprint` in their own terminal. |
| `config/architecture/ARCHITECTURE.md:290-297` (`## Release discipline`) | Add `plugins/arch-compliance/.antigravity-plugin/plugin.json` beside `plugins/arch-compliance/.claude-plugin/plugin.json` and `pyproject.toml` as the version-bumped manifests (pinned by `plugins/arch-compliance/tests/test_antigravity_plugin.py`), and note `AGENTS.md` / `<INSTALL_PATH>` for skill byte-checking. |
| `SECURITY.md:10` | Name `pyproject.toml` and `plugins/arch-compliance/.claude-plugin/plugin.json` / `plugins/arch-compliance/.antigravity-plugin/plugin.json` for reporting the installed version. |
| `README.md:3`, `:9-25`, `:32`, `:65`, `:106-115`, plus new `### Upgrading to workflow-generic & Antigravity setup (v0.3.6)` | Describe multi-harness support (Claude Code, Antigravity, and `AGENTS.md` / Agent-Skills harnesses); add `## Install (Antigravity)` and `## Install (Generic Agent-Skills harness)` alongside `## Install (Claude Code)`; note `ACF_JUDGE_PROVIDER=gemini` for Gemini judge users; update `/acf-approve` table row and `Hooks (Claude Code)` heading; add v0.3.6 upgrade note. |
| `docs/guides/SUPERPOWERS_COMPLEMENT.md:3-36`, `:63-90` | Parallel install instructions for Antigravity (Superpowers Partner Marketplace / GitHub install + `~/.gemini/config/plugins.json` live-clone registration or `agy plugin install ./plugins/arch-compliance` + loose-skill cleanup), `AGENTS.md` override wiring, and Claude-scoped hook notes. |

---

## 6. Tests

### 6.1 `plugins/arch-compliance/tests/conftest.py` and `plugins/arch-compliance/tests/test_cli_allow.py`

- `plugins/arch-compliance/tests/conftest.py:10-19` (`_isolated_home`): add `monkeypatch.delenv("ANTIGRAVITY_AGENT", raising=False)` beside `monkeypatch.delenv("CLAUDE_CODE_CHILD_SESSION", raising=False)` (`:18`), so running `pytest` inside an Antigravity agent session does not trip `cli_allow`'s refusal in unrelated tests.
- `plugins/arch-compliance/tests/test_cli_allow.py`:
  - `test_antigravity_agent_refuses_all_modes`: with `monkeypatch.setenv("ANTIGRAVITY_AGENT", "1")`, assert `main(["--repo", str(repo)]) == 1`, `main(["--repo", str(repo), "--fingerprint", _current(repo)]) == 1`, and `main(["--repo", str(repo), "--revoke"]) == 1`; assert `stderr` mentions `Antigravity` and `terminal`, and `_store_bytes()` remains unchanged before and after each call (including when an approval already exists before `--revoke`).

### 6.2 `plugins/arch-compliance/tests/test_antigravity_plugin.py` (new) and `tests/test_self_host.py`

`plugins/arch-compliance/tests/test_antigravity_plugin.py` pins:
1. **Manifest validity and schema keys:** `plugins/arch-compliance/.antigravity-plugin/plugin.json` parses as UTF-8 JSON; its keys are a subset of the official Antigravity v1 schema keys (`$schema`, `name`, `displayName`, `description`, `version`, `disabled`, `logo`, `suggestedPrompts`, `skills`, `author`, `homepage`, `repository`, `license`, `keywords`, `extensions`); `name` matches `^[a-z0-9]+(-[a-z0-9]+)*$` and equals `"arch-compliance"`; and neither `plugins/arch-compliance/hooks.json` nor `plugins/arch-compliance/plugin.json` exists.
2. **Three-way version parity:** `pyproject.toml` (`project.version` via `tomllib`), `plugins/arch-compliance/.claude-plugin/plugin.json` (`version`), and `plugins/arch-compliance/.antigravity-plugin/plugin.json` (`version`) are equal (`"0.3.6"`).
3. **Antigravity skill frontmatter requirements:** For each subdirectory of `plugins/arch-compliance/skills/`, `SKILL.md` exists, begins with YAML frontmatter (`---`), and declares `name` equal to the directory name plus a non-empty string `description` *(external, `https://antigravity.google/docs/build-plugins.md`: "Each `SKILL.md` frontmatter `name` matches its parent directory name (`skills/<name>/SKILL.md`)")*.
4. **Plugin rule constraints:** `plugins/arch-compliance/rules/AGENTS.md` exists, does not start with YAML frontmatter (`---`), is under Antigravity's `24,000`-byte per-rule-file limit *(external, `https://antigravity.google/docs/rules.md`: "24 KB (`24,000` bytes) per-file limit: Antigravity truncates any single rule file that exceeds 24,000 bytes")*, names `.acf/enabled` and `acf-check-diff`, and contains none of the origin-host `FORBIDDEN` strings from `plugins/arch-compliance/tests/test_adr_skill_prose.py:31-39`.
5. **`check_installed_skills.py` compatibility with live-clone path:** `differing_files(REPO_ROOT / "plugins" / "arch-compliance", REPO_ROOT)` returns `[]`.

`tests/test_self_host.py` gains:
- `test_agents_md_and_claude_md_single_source`: asserts root `AGENTS.md` exists, names `config/architecture/ARCHITECTURE.md`, `config/architecture/mandates.yml`, `docs/design/`, `docs/plans/`, `adversarial-design-review`, and `scripts/check_installed_skills.py`, and asserts `CLAUDE.md` stripped equals `"@AGENTS.md"`.

### 6.3 Existing guards and suites that must stay green

- `plugins/arch-compliance/tests/test_approval_prompt.py` (including `test_ask_rules_match_needles` against `plugins/arch-compliance/skills/acf-setup/SKILL.md`).
- `tests/test_acf_setup_wiring.py` (run with Git's `sh` on `PATH` on Windows).
- `plugins/arch-compliance/tests/test_adr_skill_prose.py`, `plugins/arch-compliance/tests/test_repo_paths.py`, `plugins/arch-compliance/tests/test_repo_tree_guard.py`, `plugins/arch-compliance/tests/test_packaging.py`, `plugins/arch-compliance/tests/test_hooks.py`, `plugins/arch-compliance/tests/test_approval.py`, `plugins/arch-compliance/tests/test_diff_cli.py`.

---

## 7. Risks

| Risk | Mitigation |
| --- | --- |
| Stale loose skill copies in `~/.gemini/config/skills/` (from manual pre-plugin copying) take loading precedence over `~/.gemini/config/plugins/` in Antigravity. | Documented in `README.md` / `docs/guides/SUPERPOWERS_COMPLEMENT.md` install steps, and checked explicitly in `/acf-setup` Step 1 so the agent warns the user to remove shadowing loose directories. |
| Without a `PostToolUse` hook on Antigravity, an implementer subagent could introduce a Tier-1 violation and only catch it later. | `plugins/arch-compliance/rules/AGENTS.md` and host `AGENTS.md` both require passing host constraints into subagent briefs and running `acf-check-diff --mode worktree --call-site precommit` before completion; the local `pre-push` hook and PR CI check-diff action remain hard deterministic gates. |
| Under Antigravity's `Default` or `Auto` terminal sandbox, reading `~/.acf/approvals.json` from `acf-check-diff` or `acf-approval-status` in a host with host detectors may prompt for outside-workspace read permission. | `/acf-setup` Step 7 documents adding read-only `read_file(~/.acf/approvals.json)` to Antigravity's Allow list while keeping `~/.acf/` ungranted for writes. Hosts with only built-in detectors exit `check_approval` at `NOT_NEEDED` (`plugins/arch-compliance/python/acf/approval.py:168-169`) before reading `~/.acf/approvals.json`. |
| Older Claude Code builds (< v2.1.277) cannot load `AGENTS.md` directly. | Keeping `CLAUDE.md` as `@AGENTS.md` uses Claude Code's `@path` import rather than direct `AGENTS.md` discovery, which works across older and restricted Claude Code sessions *(external, `https://code.claude.com/docs/en/memory.md`)*. |
| Antigravity might rename or stop setting `ANTIGRAVITY_AGENT=1` in a future release. | `/acf-approve` step 4 instructs the agent in prose never to invoke `acf-allow` outside Claude Code, and Antigravity's default workspace sandbox prompts on writes outside the workspace (`~/.acf/approvals.json`). |

---

## 8. Acceptance

1. Full `pytest` suite passes (with POSIX `sh` on `PATH` for `tests/test_acf_setup_wiring.py` and `tests/test_check_diff_action.py`), including the new tests in §6.
2. `PYTHONUTF8=1 python -m acf.cli_check_diff --repo . --base origin/main --call-site ci` and `--mode worktree --call-site precommit` exit `0` on the branch.
3. `python scripts/check_installed_skills.py plugins/arch-compliance` prints `installed gate skills identical to the clone` and exits `0`.
4. With `ANTIGRAVITY_AGENT=1` in the environment, `acf-allow`, `acf-allow --fingerprint <hex>`, and `acf-allow --revoke` each exit `1` without creating or modifying `~/.acf/approvals.json`.
5. `pyproject.toml:3`, `plugins/arch-compliance/.claude-plugin/plugin.json:3`, and `plugins/arch-compliance/.antigravity-plugin/plugin.json:5` read `"0.3.6"`.
6. When `agy` CLI is available on a developer machine, `agy plugin validate ./plugins/arch-compliance` exits `0` with zero errors.

---

## 9. Left to the builder, and follow-ups

**Left to the builder:**
- Exact prose phrasing in `README.md`, `docs/guides/SUPERPOWERS_COMPLEMENT.md`, `plugins/arch-compliance/skills/acf-setup/SKILL.md`, and `plugins/arch-compliance/skills/acf-approve/SKILL.md` around the contracts and preserved test tokens in §5.3–§5.5.

**Follow-ups (outside this change):**
1. Add a bundled square SVG logo under `plugins/arch-compliance/` and `suggestedPrompts` in `plugins/arch-compliance/.antigravity-plugin/plugin.json` if submitting `arch-compliance` to the Antigravity Partner Marketplace.
2. Declare UTF-8 subprocess encoding in `plugins/arch-compliance/python/acf/detectors/typescript_bridge.py` (`config/architecture/ARCHITECTURE.md:281-286`), already tracked under `docs/design/PLUGIN_SELF_HOSTING_AND_DOCTRINE.md` §9 follow-up 1, which will allow dropping the Windows `PYTHONUTF8=1` instruction from `AGENTS.md` and `/acf-setup`.
