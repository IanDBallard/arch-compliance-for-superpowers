# Cursor as a Packaged Peer on the Unhooked Channel

**Status:** Draft — design approved in session on 2026-12-01. **Superseded in part** by `docs/design/CURSOR_APPROVAL_HOOKS.md` (v0.3.8): Cursor now ships approval deny hooks (`beforeShellExecution` / `preToolUse`); the empty-hooks non-goal and “adds no approval channel” sentences no longer apply to those two events. Inject / per-edit Tier-1 remain out of scope.
**Adversarial review:** v3 — 2026-12-01, verification pass over the v2 full run (BLOCKED; all blocking findings precision-class, absorbed and re-measured), user-approved (repo @ 3f3ab0e283cce6b17d2484c2da5fcbf08969093f)
**Date:** 2026-12-01
**Spec kinds:** `feature`
**Repo:** `IanDBallard/arch-compliance-for-superpowers`, `main` at `634469f` (release 0.3.6).

**Extends** `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md` Decision 1 and Decision 5. Cursor is a third installable peer on the unhooked channel those decisions already run. That spec's option C, vendor lifecycle hooks, stays rejected (`docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:110`). An empty Cursor `hooks` value is not option C: it registers no event and exists so Cursor does not folder-discover `hooks/hooks.json`. Claude's `PreToolUse`, `SubagentStart`, and `PostToolUse` hooks stay Claude's. This spec adds no approval channel.

**Governing mandates:** `config/architecture/ARCHITECTURE.md` sections `## No shims`, `## Release discipline` (`:301-332`), `## Prose names no host`, `## No completeness claims`, and `## Scoped refactor`.
**No state-machine surface.** `ApprovalState` is unchanged. `cli_allow.py` is unchanged.

---

## 0. Citation convention

Unprefixed paths are this repository at `634469f` unless this spec marks them as created by the change.

**Observed on the machine where this draft was written** (not a committed probe of an `arch-compliance` install): a local Cursor plugin named `superpowers` is a real directory at `/<home>/.cursor/plugins/local/superpowers`, not a symlink. This spec's install path uses that directory pattern. The implementation probe in §5 confirms it for `arch-compliance` before `config/architecture/ARCHITECTURE.md` is edited. If the probe records a different directory, stop. Revise this sentence and the doctrine bullet to the recorded path. Do not guess a second path in prose or in the test.

**Proposed files created by this change:**

- `plugins/arch-compliance/.cursor-plugin/plugin.json`

`plugins/arch-compliance/hooks/hooks-cursor.json` is created only when the §5 probe shows the inline `hooks` value does not stop Cursor from registering `hooks/hooks.json`. It is absent in the inline outcome. The manifest value that points at it is `./hooks/hooks-cursor.json`, relative to `plugins/arch-compliance`.

**Asserted-absent after this change, either outcome:**

- `plugins/arch-compliance/hooks.json`
- `plugins/arch-compliance/plugin.json`
- `.cursor-plugin/marketplace.json` at the repository root

**Paths outside the repository** are absolute, written with a leading `/` (`/<home>/.cursor/plugins/local/arch-compliance`, `/<home>/.acf/approvals.json`). They are user-environment paths, not files in this repository.

External documentation cited below is the same kind of absolute path. Fetch it over https on that host and path.

- Cursor plugin manifest and hook discovery: `/cursor.com/docs/reference/plugins` — a Cursor plugin manifest is plugin.json inside a .cursor-plugin directory; when the manifest sets `hooks`, that value replaces folder discovery of `hooks/hooks.json`; `hooks` may be a path or an inline hook config.
- Cursor hook file shape, quoted from that page's Hooks format example: a top-level `hooks` object keyed by event name, with no `version` key. The same page says a manifest field that is specified replaces folder discovery for that component, and the default folder is not also scanned. Hooks' default location on that page is `hooks/hooks.json`.

---

## 1. What this change ships

Cursor loads `plugins/arch-compliance` as a local plugin. The manifest's `hooks` value registers no events, so Cursor does not discover Claude's `hooks/hooks.json`. Skills, the diff gate, the judge, setup, mandate edits, and terminal approval run as they do for any unhooked harness. `/post-merge-housekeeping` gains a PowerShell spelling beside each bash block that PowerShell cannot run. The version becomes `0.3.7` on `pyproject.toml` and all three manifests.

## 2. Decisions

1. **One manifest, inside the plugin directory.** `plugins/arch-compliance/.cursor-plugin/plugin.json` sits beside `plugins/arch-compliance/.claude-plugin/plugin.json` and `plugins/arch-compliance/.antigravity-plugin/plugin.json`. There is no root `.cursor-plugin/marketplace.json`. Marketplace submission is out of scope.
2. **The manifest registers no hook events.** The shipped `hooks` value is inline:

   ```json
   {
     "name": "arch-compliance",
     "displayName": "Architecture Compliance Framework",
     "version": "0.3.7",
     "description": "Architecture Compliance Framework companion for Superpowers.",
     "author": { "name": "IanDBallard" },
     "homepage": "https://github.com/IanDBallard/arch-compliance-for-superpowers",
     "repository": "https://github.com/IanDBallard/arch-compliance-for-superpowers",
     "license": "GPL-3.0-or-later",
     "hooks": { "hooks": {} }
   }
   ```

   `description` matches `plugins/arch-compliance/.claude-plugin/plugin.json`. `displayName` matches `plugins/arch-compliance/.antigravity-plugin/plugin.json`. `name`, `author`, `homepage`, `repository`, and `license` match both. If the §5 probe shows Cursor still registers `hooks/hooks.json`, replace the inline value with `"hooks": "./hooks/hooks-cursor.json"` and add `plugins/arch-compliance/hooks/hooks-cursor.json` as `{ "hooks": {} }`. Re-run the probe. Ship only the shape the passing probe used.
3. **Approval and Claude hooks are untouched.** `plugins/arch-compliance/python/acf/cli_allow.py`, `plugins/arch-compliance/hooks/approval_prompt.py`, `plugins/arch-compliance/hooks/hooks.json`, `plugins/arch-compliance/hooks/posttooluse_gate.py`, and `plugins/arch-compliance/hooks/inject_constraints.py` are not edited. When `CLAUDE_CODE_CHILD_SESSION` is not `"1"` and the repository has at least one active host detector row, `plugins/arch-compliance/python/acf/cli_allow.py:96-100` requires the typed prefix before `write_approval`. No active host rows exits 0 at `plugins/arch-compliance/python/acf/cli_allow.py:78-80` before reading stdin. When the variable is `"1"` and neither the fingerprint argument nor the revoke flag is set, `main` returns 1 at `plugins/arch-compliance/python/acf/cli_allow.py:63-70` and does not write. A child session reaches `write_approval` without reading stdin only when the fingerprint argument matches and host rows are active (`plugins/arch-compliance/python/acf/cli_allow.py:86-101`), or when revoke is set and an approval is already recorded (`plugins/arch-compliance/python/acf/cli_allow.py:74-75`, `plugins/arch-compliance/python/acf/cli_allow.py:112-121`). This repository does not record whether a Cursor process sets that variable. §5 item 3 stops the change if an empty stdin from the agent shell does not exit 1 with no new approval. The wider unhooked residual in `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md` §4 stands, as that section states at `:161`: an agent can pipe the 8-character prefix to `acf-allow`'s stdin, prefix `CLAUDE_CODE_CHILD_SESSION=1` on `acf-allow` with a matching fingerprint, or write `/<home>/.acf/approvals.json` directly. This spec does not add a hook to narrow that residual.
4. **Name Cursor in the hookless sentences that already exist.** Do not add a procedure.
   - `README.md` gains `## Install (Cursor)` after `## Install (Antigravity)`: install the `acf` package (`pip install -e ".[dev]"`), load the folder `plugins/arch-compliance` as a local Cursor plugin, run `/acf-setup` in the host, and approve host detectors by running the printed `acf-allow --fingerprint <hex>` in the user's own terminal and typing the prefix.
   - `docs/guides/SUPERPOWERS_COMPLEMENT.md` install list gains one Cursor bullet with those same two acts (load `plugins/arch-compliance`, then `/acf-setup`). It does not restate the approval paragraph.
   - `plugins/arch-compliance/skills/acf-setup/SKILL.md` § "Antigravity and hookless harnesses" (`:221-223`) names Cursor in that paragraph: no Cursor hooks are shipped; enforcement is `<host>/AGENTS.md`, `## Local verification`, pre-push, and CI; approval is the user's terminal.
   - `plugins/arch-compliance/skills/acf-approve/SKILL.md:23` names Cursor on the existing unhooked bullet. The bullet's instructions stay: do not run `acf-allow`; print the command; the user types `<hex[:8]>` in their own terminal.
   - Root `AGENTS.md` is not edited. Its hookless bullets already cover a Cursor session.
5. **Release discipline gains one Cursor bullet and a third manifest.** `config/architecture/ARCHITECTURE.md` `## Release discipline` (`:303-305`) lists `plugins/arch-compliance/.cursor-plugin/plugin.json` with the other two manifests and `pyproject.toml`. The new bullet, written only after the §5 probe:
   - **Cursor (local folder install):** `<INSTALL_PATH>` is the directory §5 item 2 records. The bullet names `/<home>/.cursor/plugins/local/arch-compliance` only when the probe records that directory. Before a gate or `post-merge-housekeeping` run, byte-check that directory with `scripts/check_installed_skills.py`. That is the rule at `config/architecture/ARCHITECTURE.md:306-308`: "Before a gate or `post-merge-housekeeping` run, the installed copy of the two gate skills, `post-merge-housekeeping` and `architecture-review` is byte-checked against the clone". On mismatch, replace that directory from the checkout's `plugins/arch-compliance` and restart the session. The script is skipped only when the session's plugin files are the checkout's `plugins/arch-compliance` itself. That is the self-comparison already stated at `config/architecture/ARCHITECTURE.md:319-320`: "In the registered clone itself, skip `check_installed_skills.py` (self-comparison)". A copied install directory is not that skip.
   - `scripts/check_installed_skills.py` stays path-in, result-out. It does not learn a harness name or resolve `<INSTALL_PATH>`. Its module docstring (`scripts/check_installed_skills.py:7`) names Claude Code and Antigravity only; that sentence gains Cursor so it matches the doctrine list.
   - The "No row" sentence (`:330-331`) says manifest parity is across `pyproject.toml` and the three `plugin.json` manifests, pinned by `plugins/arch-compliance/tests/test_antigravity_plugin.py`.
   - `## Single point of definition` item (1) at `config/architecture/ARCHITECTURE.md:367-373` records "plugin manifest metadata (`name`, `version`, `description`, `author`, `homepage`, `repository`, `license`) across `plugins/arch-compliance/.claude-plugin/plugin.json` and `plugins/arch-compliance/.antigravity-plugin/plugin.json`, plus `version` in `pyproject.toml`". The same edit adds `plugins/arch-compliance/.cursor-plugin/plugin.json` to that recorded list. The parity pin in that sentence stays `plugins/arch-compliance/tests/test_antigravity_plugin.py`.
6. **Housekeeping keeps one procedure and adds PowerShell only where bash syntax is required.** This is the PowerShell-spelling slice of `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md` §9 follow-up 1 (`:397`). The Antigravity `agents/*.md` files and the asynchronous subagent adapter in that follow-up stay there. `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md` does not delete a bash fence. Plain `git` and `gh` lines stay a single fence. The implementation amends `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:16-18`, which today says steps 1–3 and 3.5–8 use `git` and run anywhere and that only step 2.5 has a PowerShell branch, so that overview names these five twins as well. A PowerShell fence is added directly under the bash fence, with the sentence "When the shell is PowerShell, run the powershell block. When the shell is bash, run the bash block.", at these five sites:
   - Step 1 default-branch resolution (`:91-97`), replacing `$(...)`, `sed`, `awk`, and `[ -z ]`.
   - Step 1 content presence (`:104-109`), replacing `grep -q` and `&&`.
   - Step 2 stranded-commit head (`:147-149`), replacing `head=$(gh ...)`.
   - Step 3 `git worktree prune && git worktree list` (`:235`), as two statements.
   - Step 3.5 checkout and pull (`:251`), as two statements, stopping when checkout's exit code is non-zero.

   Step 2.5 already has a PowerShell process query (`:198-204`). It is not duplicated.

   The PowerShell for those sites:

   ```powershell
   git fetch origin
   $default_branch = git symbolic-ref --short refs/remotes/origin/HEAD 2>$null
   if ($default_branch) { $default_branch = $default_branch -replace '^origin/', '' }
   if (-not $default_branch) {
     $sym = git ls-remote --symref origin HEAD | Select-String -Pattern '^ref:' | Select-Object -First 1
     if ($sym) {
       $fields = -split $sym.Line
       $default_branch = $fields[1] -replace '^refs/heads/', ''
     }
   }
   ```

   ```powershell
   gh pr view <N> --json mergedAt,mergeCommit,headRefOid
   $hit = git show "origin/${default_branch}:<path/to/file>" | Select-String -SimpleMatch -Quiet '<line the branch added>'
   if ($hit) { 'PRESENT' } else { 'MISSING' }
   git grep '<symbol the branch added>' "origin/$default_branch" -- <path>
   ```

   ```powershell
   $head = gh pr view <N> --json headRefOid --jq .headRefOid
   git log --format='%h %cI %s' "${head}..<branch>"
   ```

   ```powershell
   git worktree prune
   git worktree list
   ```

   ```powershell
   git -C <main-checkout> checkout $default_branch
   if ($LASTEXITCODE -eq 0) { git -C <main-checkout> pull --ff-only }
   ```

   The PowerShell steps in one run set `$default_branch`, the name the later fences already expand. `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:132`, `gh run list --branch "$default_branch"`, stays a single fence, because both shells expand `$default_branch` after step 1 assigns it. `:252` is the bash `&&` inside the fence that opens at `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:251`, and that fence is one of the five that gain a PowerShell twin. The twin uses `$default_branch` and skips the pull when `$LASTEXITCODE` is non-zero. An empty `$default_branch` after the step 1 block is the stop already written at `:99`: ask the user, never guess `main`. A non-zero checkout does not exit the shell. The existing branch-guard case (`:257`) still returns to step 0. The PowerShell block does not add that return.

   No fence added to a skill file contains a backslash. The backslash check is `plugins/arch-compliance/tests/test_adr_skill_invariants.py:84-87` (`test_no_skill_file_contains_a_backslash`), which reads every `*.md` under the housekeeping skill, including `reference.md`. The 24,000 CRLF-byte body limit is a different test in the same file, `test_every_skill_has_valid_yaml_frontmatter_and_bounded_body` at `:60`, and it measures `SKILL.md` only. If adding the twins reaches that limit, move the PowerShell fences to `plugins/arch-compliance/skills/post-merge-housekeeping/reference.md` and leave a pointer in each step. `## When NOT to use` stays in `SKILL.md`. A fence that moves into `reference.md` is covered by `plugins/arch-compliance/tests/test_adr_skill_prose.py` because that file is already in the scanned set.
7. **The review skills are not rewritten.** `adversarial-design-review`, `responding-to-adversarial-review`, and `architecture-review` stay as they are, because this change does not edit their dispatch text. Whether a Cursor session's subagent call returns a payload is not a fact in this repository, and this spec does not use it as a premise.

## 3. Version

`0.3.6` becomes `0.3.7` in:

- `pyproject.toml` (`version = "0.3.7"`)
- `plugins/arch-compliance/.claude-plugin/plugin.json`
- `plugins/arch-compliance/.antigravity-plugin/plugin.json`
- `plugins/arch-compliance/.cursor-plugin/plugin.json`

The parity test reads the four files. It does not embed the literal `0.3.7`.

## 4. Tests

Extend `plugins/arch-compliance/tests/test_antigravity_plugin.py`. The module name stays; it already owns cross-manifest parity.

- `version` is equal across `pyproject.toml`, the Claude manifest, the Antigravity manifest, and the Cursor manifest.
- Cursor `name`, `author`, `homepage`, `repository`, and `license` equal the Claude manifest.
- Cursor `hooks` is either an object `{ "hooks": {} }` or the string `./hooks/hooks-cursor.json` whose file is that object. The event map is empty either way. The object has no `version` key.
- `plugins/arch-compliance/hooks.json` and `plugins/arch-compliance/plugin.json` are absent.
- `hooks/hooks.json` is still present, so the Claude registration is not deleted to satisfy Cursor discovery.

`test_cli_allow.py`, `test_approval_prompt.py`, and `test_hooks.py` are not given new expectations. Those tests pin the Claude channel, which this change does not edit.

The 24,000-byte body test is unchanged and applies to the edited housekeeping skill.

## 5. Probe the implementation runs before editing the doctrine path

On a Cursor session with the manifest installed from `plugins/arch-compliance`, record:

1. The hook config Cursor registered for this plugin, and that `hooks/hooks.json` is not in it.
2. The directory Cursor created for the local plugin.
3. Against a repository that has at least one active host detector row: `acf-allow` started from the agent shell with empty stdin reaches the confirmation prompt, exits 1, and `/<home>/.acf/approvals.json` gains no approval. A repository with no host rows exits 0 at `cli_allow.py` before reading stdin (`plugins/arch-compliance/python/acf/cli_allow.py:78-80`) and does not satisfy this item.

Write the record under `docs/design/evidence/CURSOR_PACKAGED_PEER/`. The doctrine bullet in Decision 5 is filled from item 2. Item 1 selects inline hooks or `plugins/arch-compliance/hooks/hooks-cursor.json` under Decision 2. Item 3 confirms the existing unhooked confirmation still refuses an empty agent stdin. A failed item stops the change. It does not soften the manifest, the confirmation, or the doctrine sentence.

## 6. Non-goals

- No root marketplace manifest, no logo, no Cursor marketplace submission.
- No Cursor `sessionStart`, `preToolUse`, `beforeShellExecution`, `afterFileEdit`, `postToolUse`, or `subagentStart` behavior.
- No edit to `acf-allow`, the approval store, or `.acf/enabled`'s meaning.
- No rewrite of the two review skills or of `responding-to-adversarial-review`.
- No second housekeeping procedure. PowerShell is a spelling of the same steps.
