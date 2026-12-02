# Cursor Packaged Peer Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ship Cursor as a third installable peer on the unhooked channel at version 0.3.7, with an empty hooks registration so Claude's `hooks/hooks.json` is not folder-discovered.

**Architecture:** Add `plugins/arch-compliance/.cursor-plugin/plugin.json` beside the Claude and Antigravity manifests. The manifest's `hooks` value is `{ "hooks": {} }` with no `version` key. A probe on a real Cursor install records the registered hooks, the directory Cursor loaded, and that empty-stdin `acf-allow` still exits 1 with no new approval. Doctrine names that directory only after the probe. Housekeeping gains a PowerShell spelling of the five bash fences that PowerShell cannot run; those fences live in `reference.md` because `SKILL.md` has 947 CRLF bytes of room under the 24,000-byte body limit. Approval code, Claude hooks, and the three review skills stay as they are.

**Tech Stack:** Python 3.11+ (`pytest`, `tomllib`), Cursor local plugin manifest (`.cursor-plugin/plugin.json`), Markdown agent skills, PowerShell 5+ and bash.

**Spec:** `docs/design/CURSOR_PACKAGED_PEER.md` (verification pass v3 over the v2 full run, user-approved, repo @ `3f3ab0e283cce6b17d2484c2da5fcbf08969093f`).

**Merged:** PR #78, commit 1961989, 2026-12-01, tag v0.3.7. Task 3 was skipped as written: `docs/design/evidence/CURSOR_PACKAGED_PEER/probe.md` item 1 passed on the inline `{ "hooks": {} }` object. PR #79 (0.3.8) later replaced the empty hooks value with `hooks/hooks-cursor.json`; see `docs/plans/PLAN_CURSOR_APPROVAL_HOOKS.md`.

## File map

- Create: `plugins/arch-compliance/.cursor-plugin/plugin.json` — Cursor manifest. Empty hooks object, or, only after a failed probe, the string `./hooks/hooks-cursor.json`.
- Create only if the probe says inline hooks do not stop discovery: `plugins/arch-compliance/hooks/hooks-cursor.json` — `{ "hooks": {} }`.
- Create: `docs/design/evidence/CURSOR_PACKAGED_PEER/probe.md` — the three probe results. Written before any doctrine edit.
- Modify: `plugins/arch-compliance/tests/test_antigravity_plugin.py` — fourth manifest in the parity comparison; hooks shape accepted either way.
- Modify: `pyproject.toml`, `plugins/arch-compliance/.claude-plugin/plugin.json`, `plugins/arch-compliance/.antigravity-plugin/plugin.json` — version `0.3.7` only.
- Modify after the probe: `config/architecture/ARCHITECTURE.md` — third manifest in the release list, the Cursor install bullet, the three-manifest "No row" sentence, and the single-point list.
- Modify: `scripts/check_installed_skills.py` — the docstring names Cursor. The script stays path-in.
- Modify: `README.md`, `docs/guides/SUPERPOWERS_COMPLEMENT.md`, `plugins/arch-compliance/skills/acf-setup/SKILL.md`, `plugins/arch-compliance/skills/acf-approve/SKILL.md` — the name Cursor on sentences that already exist.
- Modify: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md` — overview and five pointers.
- Modify: `plugins/arch-compliance/skills/post-merge-housekeeping/reference.md` — the five PowerShell fences.

## Global constraints

- Do not edit `plugins/arch-compliance/python/acf/cli_allow.py`, `plugins/arch-compliance/hooks/approval_prompt.py`, `plugins/arch-compliance/hooks/hooks.json`, `plugins/arch-compliance/hooks/posttooluse_gate.py`, `plugins/arch-compliance/hooks/inject_constraints.py`, root `AGENTS.md`, or the three review skills (`adversarial-design-review`, `responding-to-adversarial-review`, `architecture-review`).
- Do not create `plugins/arch-compliance/hooks.json`, `plugins/arch-compliance/plugin.json`, or a repository-root `.cursor-plugin/marketplace.json`.
- Do not add Cursor lifecycle hooks (`sessionStart`, `preToolUse`, `beforeShellExecution`, `afterFileEdit`, `postToolUse`, `subagentStart`).
- The parity test reads version strings from the four files. It does not contain the literal `0.3.7`.
- No fence added under `plugins/arch-compliance/skills/post-merge-housekeeping/` contains a backslash character. `test_adr_skill_prose.py` rejects the substring `.cursor` in that skill's `SKILL.md` and `reference.md`. The word Cursor does not contain that substring; a path to a `.cursor` directory does.
- This checkout's shell is PowerShell. Separate commands with `;`. A commit message is a here-string, as the commit steps show.
- A failed probe item stops the change. Do not soften the manifest, the confirmation, or the doctrine sentence.

## Plan-time decisions

These three resolutions are part of the plan. Implement them as written here.

1. Shared manifest fields (`name`, `author`, `homepage`, `repository`, `license`, and `version`) are compared in `test_antigravity_plugin.py` only. Cursor `description` is asserted equal to the Claude manifest, and Cursor `displayName` equal to the Antigravity manifest, because those two are not in the shared set (the Antigravity description already differs from Claude).
2. The PowerShell fences are the existing "run the spelling that matches the host" rule, applied to five more steps. They are not a second checklist.
3. `README.md` `## Install (Cursor)` keeps `pip install -e ".[dev]"` and the typed terminal-approval sentence. The load-then-`/acf-setup` act is the Cursor bullet in `docs/guides/SUPERPOWERS_COMPLEMENT.md`. The README points at that bullet and does not restate it.

---

### Task 1: Cursor manifest, version 0.3.7, and the parity test

**Files:**
- Test: `plugins/arch-compliance/tests/test_antigravity_plugin.py`
- Create: `plugins/arch-compliance/.cursor-plugin/plugin.json`
- Modify: `pyproject.toml` (the `version` line)
- Modify: `plugins/arch-compliance/.claude-plugin/plugin.json` (the `version` field)
- Modify: `plugins/arch-compliance/.antigravity-plugin/plugin.json` (the `version` field)

- [x] **Step 1: Extend the parity test so it fails because the Cursor manifest is absent**

In `test_antigravity_plugin.py`, add the path next to the other two:

```python
CURSOR_MANIFEST = PLUGIN_ROOT / ".cursor-plugin" / "plugin.json"
```

Replace `test_manifest_version_and_metadata_parity` with:

```python
def test_manifest_version_and_metadata_parity() -> None:
    pyproject_ver = tomllib.loads(PYPROJECT.read_text(encoding="utf-8"))["project"]["version"]
    claude = json.loads(CLAUDE_MANIFEST.read_text(encoding="utf-8"))
    agy = json.loads(AGY_MANIFEST.read_text(encoding="utf-8"))
    cursor = json.loads(CURSOR_MANIFEST.read_text(encoding="utf-8"))

    assert pyproject_ver == claude["version"] == agy["version"] == cursor["version"]
    for field in ("name", "author", "homepage", "repository", "license"):
        assert claude[field] == agy[field] == cursor[field], f"metadata mismatch on {field!r}"
    assert cursor["description"] == claude["description"]
    assert cursor["displayName"] == agy["displayName"]
```

Add this test under it:

```python
def test_cursor_manifest_registers_no_hook_events() -> None:
    data = json.loads(CURSOR_MANIFEST.read_text(encoding="utf-8"))
    hooks = data["hooks"]
    hook_file = PLUGIN_ROOT / "hooks" / "hooks-cursor.json"
    if isinstance(hooks, str):
        assert hooks == "./hooks/hooks-cursor.json"
        payload = json.loads(hook_file.read_text(encoding="utf-8"))
    else:
        assert not hook_file.exists()
        payload = hooks
    assert payload == {"hooks": {}}
    assert "version" not in payload
    assert (PLUGIN_ROOT / "hooks" / "hooks.json").is_file()
    assert not (PLUGIN_ROOT / "hooks.json").exists()
    assert not (PLUGIN_ROOT / "plugin.json").exists()
    assert not (REPO_ROOT / ".cursor-plugin" / "marketplace.json").exists()
```

- [x] **Step 2: Run the test and confirm it fails**

Run: `python -X utf8 -m pytest plugins/arch-compliance/tests/test_antigravity_plugin.py::test_manifest_version_and_metadata_parity -v`

Expected: FAIL because `.cursor-plugin/plugin.json` does not exist (`FileNotFoundError`).

- [x] **Step 3: Bump the three existing version fields and add the manifest**

`pyproject.toml` line 3 becomes `version = "0.3.7"`.

In both existing manifests, change `"version": "0.3.6"` to `"version": "0.3.7"`. Change no other field.

Create `plugins/arch-compliance/.cursor-plugin/plugin.json`:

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

- [x] **Step 4: Run both tests and confirm they pass**

Run: `python -X utf8 -m pytest plugins/arch-compliance/tests/test_antigravity_plugin.py -v`

Expected: PASS, including `test_cursor_manifest_registers_no_hook_events`. The test output does not depend on the digits `0.3.7`.

- [x] **Step 5: Commit**

```powershell
git add -- plugins/arch-compliance/tests/test_antigravity_plugin.py plugins/arch-compliance/.cursor-plugin/plugin.json pyproject.toml plugins/arch-compliance/.claude-plugin/plugin.json plugins/arch-compliance/.antigravity-plugin/plugin.json
git commit -m @"
feat: add the Cursor plugin manifest at 0.3.7

An empty hooks object is what the probe installs, so Claude's hooks.json is not folder-discovered.
"@
```

---

### Task 2: Probe the installed manifest before any doctrine edit

**Files:**
- Create: `docs/design/evidence/CURSOR_PACKAGED_PEER/probe.md`

Do this on a Cursor session. Do not edit `config/architecture/ARCHITECTURE.md` in this task.

- [x] **Step 1: Install the plugin directory the observed layout uses**

```powershell
$dest = Join-Path $env:USERPROFILE '.cursor\plugins\local\arch-compliance'
robocopy plugins\arch-compliance $dest /E /NFL /NDL /NJH /NJS
```

Expected: robocopy exit code less than 8. `$dest` is a real directory, not a symlink. Confirm:

```powershell
(Get-Item $dest).Attributes -notmatch 'ReparsePoint'
Get-Content (Join-Path $dest '.cursor-plugin\plugin.json') -Raw
```

Expected: the attribute check is true, and the hooks field is `{ "hooks": {} }`.

- [x] **Step 2: Reload Cursor and record what it registered**

Run the command palette command `Developer: Reload Window`. Then write `docs/design/evidence/CURSOR_PACKAGED_PEER/probe.md` with these three items filled from the machine, not from this plan:

```markdown
# Cursor packaged-peer probe

**Date:** 2026-12-01
**Installed copy:** `<full path of the directory Cursor loaded>`

## Item 1 — registered hooks

Manifest `hooks` value read from the loaded plugin.json:

```json
<paste>
```

Search of Cursor logs written after the reload for this plugin:

```powershell
Get-ChildItem "$env:APPDATA\Cursor\logs" -Recurse -Filter *.log |
  Where-Object { $_.LastWriteTime -gt (Get-Date).AddHours(-2) } |
  Select-String -Pattern 'arch-compliance' -SimpleMatch |
  Select-Object -First 40
```

<paste the matches, or "no matches">

Item 1 passes only when the loaded hooks value is `{ "hooks": {} }` and neither the loaded manifest nor those log lines name `hooks/hooks.json`, `PreToolUse`, `SubagentStart`, or `PostToolUse` for this plugin.

## Item 2 — directory

`<full path>`

Item 2 passes when that path is the directory Cursor loaded. The expected path is `$env:USERPROFILE\.cursor\plugins\local\arch-compliance`. A different path is recorded as written and is not rewritten to the expected path.

## Item 3 — empty stdin does not approve

Host used (must show at least one active host detector row). The console script is `acf-approval-status` (`pyproject.toml` maps it to `acf.cli_approval_status:main`):

```powershell
python -X utf8 -m acf.cli_approval_status --repo <host>
```

Paste the status. A repository with no active host row makes `acf-allow` exit 0 before stdin and does not satisfy this item.

```powershell
$store = Join-Path $env:USERPROFILE '.acf\approvals.json'
$before = if (Test-Path $store) { (Get-FileHash $store).Hash } else { 'absent' }
python -X utf8 -m acf.cli_allow --repo <host> < NUL
Write-Output "exit $LASTEXITCODE"
$after = if (Test-Path $store) { (Get-FileHash $store).Hash } else { 'absent' }
Write-Output "before $before"
Write-Output "after $after"
```

Item 3 passes only when stderr shows the `Type <8 hex characters> to approve` prompt, the exit code is 1, and `before` equals `after`.
```

The `acf.approval_status` module name in the snippet above must be checked against `pyproject.toml` `[project.scripts]` before running. The script name in this repository is `acf-approval-status`. Run that script. If item 1 or item 3 fails, stop. Do not continue to Task 4. Item 1 failing is Task 3. Item 3 failing stops the whole change.

- [x] **Step 3: Commit the record when all three items pass**

```powershell
git add -- docs/design/evidence/CURSOR_PACKAGED_PEER/probe.md
git commit -m @"
docs(evidence): record the Cursor packaged-peer probe

Doctrine names the install directory only after this record.
"@
```

If item 2's path is not `$env:USERPROFILE\.cursor\plugins\local\arch-compliance`, commit the record and stop. Do not write Task 4's bullet with the expected path.

---

### Task 3: File-shaped hooks, only when item 1 failed

Skip this task when `probe.md` says item 1 passed on the inline object. The manifest stays `{ "hooks": {} }` and `hooks/hooks-cursor.json` stays absent.

- [ ] **Step 1: Point the manifest at the empty file and re-run Task 2**

Replace the manifest's `"hooks": { "hooks": {} }` with `"hooks": "./hooks/hooks-cursor.json"`.

Create `plugins/arch-compliance/hooks/hooks-cursor.json`:

```json
{ "hooks": {} }
```

Re-copy the plugin to the same directory as Task 2, reload, and rewrite `probe.md` item 1 from the new load. The file's object has no `version` key.

- [ ] **Step 2: Keep the file only when the second probe passes**

Run: `python -X utf8 -m pytest plugins/arch-compliance/tests/test_antigravity_plugin.py::test_cursor_manifest_registers_no_hook_events -v`

Expected: PASS, because the test accepts the string form whose file is `{ "hooks": {} }`.

If the second probe still shows `hooks/hooks.json` or a Claude event name, delete `hooks/hooks-cursor.json`, restore the inline object, and stop. Do not ship a lifecycle hook.

- [ ] **Step 3: Commit the shape the passing probe used**

```powershell
git add -- plugins/arch-compliance/.cursor-plugin/plugin.json plugins/arch-compliance/hooks/hooks-cursor.json docs/design/evidence/CURSOR_PACKAGED_PEER/probe.md
git commit -m @"
feat: point the Cursor manifest at an empty hooks file

The inline object did not stop folder discovery, and the probe passed on this file.
"@
```

---

### Task 4: Doctrine bullet from the probe record

**Files:**
- Modify: `config/architecture/ARCHITECTURE.md`
- Modify: `scripts/check_installed_skills.py` (docstring only)

Start this task only when `probe.md` has all three items passing. Read item 2. If it is not the user-profile path `.cursor\plugins\local\arch-compliance`, stop and do not invent a second path.

- [x] **Step 1: List the third manifest and add the Cursor bullet**

In `## Release discipline`, change the opening sentence so the version list is `plugins/arch-compliance/.claude-plugin/plugin.json`, `plugins/arch-compliance/.antigravity-plugin/plugin.json`, `plugins/arch-compliance/.cursor-plugin/plugin.json`, and `pyproject.toml`.

After the Antigravity live-clone bullet (the one that ends with "never also run `agy plugin install` while `plugins.json` registers `arch-compliance`"), add:

```markdown
- **Cursor (local folder install):** `<INSTALL_PATH>` is `~/.cursor/plugins/local/arch-compliance`, the directory the probe at `docs/design/evidence/CURSOR_PACKAGED_PEER/probe.md` item 2 recorded. Before a gate or `post-merge-housekeeping` run, byte-check that directory with `scripts/check_installed_skills.py`. That is the rule already stated above: "Before a gate or `post-merge-housekeeping` run, the installed copy of the two gate skills, `post-merge-housekeeping` and `architecture-review` is byte-checked against the clone". On mismatch, replace that directory from the checkout's `plugins/arch-compliance` and restart the session. The script is skipped only when the session's plugin files are the checkout's `plugins/arch-compliance` itself. That is the self-comparison already stated above: "In the registered clone itself, skip `check_installed_skills.py` (self-comparison)". A copied install directory is not that skip.
```

The path uses `~` because the Claude and Antigravity bullets in the same list do. It must be the path item 2 recorded.

Change the "No row" sentence from "the two `plugin.json` manifests" to "the three `plugin.json` manifests". Leave the pin as `plugins/arch-compliance/tests/test_antigravity_plugin.py`.

In `## Single point of definition` item (1), add `plugins/arch-compliance/.cursor-plugin/plugin.json` to the manifest list, beside the Claude and Antigravity manifests. Leave the parity pin as `test_antigravity_plugin.py`.

- [x] **Step 2: Name Cursor in the checker docstring**

In `scripts/check_installed_skills.py`, the sentence that names Claude Code and Antigravity gains the word Cursor. The function signature stays one positional path. No branch reads a harness name.

```python
"""Byte-check the installed gate skills against this clone.

Usage: python scripts/check_installed_skills.py <INSTALL_PATH>

INSTALL_PATH is the installed plugin's directory (see `## Release discipline` in
`config/architecture/ARCHITECTURE.md` for `<INSTALL_PATH>` resolution and mismatch handling
across Claude Code, Antigravity, and Cursor). Every file under this clone's
`plugins/arch-compliance/skills/{adversarial-design-review,responding-to-adversarial-review,post-merge-housekeeping,architecture-review}`
must exist at the same relative path under `<INSTALL_PATH>/skills/` with identical bytes.
Prints `installed gate skills identical to the clone` and exits 0, or prints each differing
or missing relative path and exits 1.
"""
```

- [x] **Step 3: Commit**

```powershell
git add -- config/architecture/ARCHITECTURE.md scripts/check_installed_skills.py
git commit -m @"
docs: record the Cursor install path in release discipline

The path is the directory the probe loaded, and the byte check still takes that path as its only argument.
"@
```

---

### Task 5: Name Cursor on the hookless sentences

**Files:**
- Modify: `docs/guides/SUPERPOWERS_COMPLEMENT.md`
- Modify: `README.md`
- Modify: `plugins/arch-compliance/skills/acf-setup/SKILL.md`
- Modify: `plugins/arch-compliance/skills/acf-approve/SKILL.md`

- [x] **Step 1: Add the guide bullet that owns the load act**

In `docs/guides/SUPERPOWERS_COMPLEMENT.md`, under `## Install order` item 2, after the Generic Agent-Skills harness bullet, add:

```markdown
   - **Cursor:** load the folder `plugins/arch-compliance` as a local Cursor plugin, then run `/acf-setup` in the host.
```

Do not copy the approval paragraph at the bottom of that guide into the bullet.

- [x] **Step 2: Add the README section that points at the guide**

In `README.md`, after `## Install (Antigravity)` and before `## Install (Generic Agent-Skills harness)`, add:

```markdown
## Install (Cursor)

Install the `acf` package (`pip install -e ".[dev]"`). Load `plugins/arch-compliance` and run `/acf-setup` as the Cursor bullet in `docs/guides/SUPERPOWERS_COMPLEMENT.md` describes. Approve host detectors by running the printed `acf-allow --fingerprint <hex>` in your own terminal and typing the prefix.
```

- [x] **Step 3: Name Cursor in the two skills**

In `plugins/arch-compliance/skills/acf-setup/SKILL.md`, change the heading `### Antigravity and hookless harnesses` to `### Antigravity, Cursor, and hookless harnesses`.

Change the first sentence of that section from:

```markdown
No Antigravity hooks are shipped; `<host>/AGENTS.md` + local/pre-push/CI `acf-check-diff` carry enforcement, and host-detector approval runs in the user's own terminal (`acf-approve`).
```

to:

```markdown
No Antigravity or Cursor hooks are shipped; `<host>/AGENTS.md` + `## Local verification`, pre-push, and CI `acf-check-diff` carry enforcement, and host-detector approval runs in the user's own terminal (`acf-approve`).
```

Leave the following sentence, which is about Antigravity's terminal sandbox, unchanged.

In `plugins/arch-compliance/skills/acf-approve/SKILL.md`, change the unhooked bullet's label from `Antigravity and other harnesses without the PreToolUse approval hook` to `Antigravity, Cursor, and other harnesses without the PreToolUse approval hook`. Leave the instructions: do not run `acf-allow`; print the command; the user types the eight-character prefix in their own terminal.

- [x] **Step 4: Commit**

```powershell
git add -- docs/guides/SUPERPOWERS_COMPLEMENT.md README.md plugins/arch-compliance/skills/acf-setup/SKILL.md plugins/arch-compliance/skills/acf-approve/SKILL.md
git commit -m @"
docs: name Cursor on the existing hookless install sentences

The guide owns the load act, and the README points at that bullet.
"@
```

---

### Task 6: PowerShell spelling of the five bash fences

**Files:**
- Modify: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md`
- Modify: `plugins/arch-compliance/skills/post-merge-housekeeping/reference.md`

The fences go in `reference.md`. `SKILL.md`'s body is 23,053 CRLF bytes, and the limit is 24,000. The pointers below are the addition that fits.

- [x] **Step 1: Amend the overview**

Replace the two sentences that begin `**Platform & host declarations.**` and end at `state which you ran.` Keep the `gh` sentence that follows.

```markdown
**Platform & host declarations.** A step with one fence runs that fence in the current shell. A step with a bash fence and a PowerShell fence runs the one that matches the host shell. Default-branch, content-presence, stranded-commit, worktree-prune, and checkout have both spellings; the PowerShell spelling is in `reference.md` under `## PowerShell spelling`. Step 2.5 already has both spellings in this file.
```

- [x] **Step 2: Add one pointer under each of the five bash fences**

Under each of these fences, and not under any other fence, add the same two sentences:

```markdown
When the shell is PowerShell, run the powershell block in `reference.md` under `## PowerShell spelling`. When the shell is bash, run the bash block.
```

The five fences, and no others:

- Step 1 default-branch resolution, the bash block that starts `git fetch origin` and uses `$(...)`, `sed`, `awk`, and `[ -z ]`.
- Step 1 content presence, the bash block that contains `grep -q` and `&&`.
- Step 2 stranded-commit head, the bash block that assigns `head=$(gh ...)`.
- Step 3, the line `git worktree prune && git worktree list` inside the teardown bash block. The pointer applies to that line. Do not add a second pointer for the other lines in that block.
- Step 3.5, the bash block `git -C <main-checkout> checkout "$default_branch" && git -C <main-checkout> pull --ff-only`.

Leave `gh run list --branch "$default_branch"` as the single fence it is. Leave the step 2.5 PowerShell process query unchanged. Do not delete any bash fence.

- [x] **Step 3: Add the five PowerShell blocks to reference.md**

Append this section. Copy it exactly. It contains no backslash characters.

````markdown
## PowerShell spelling

Run the block whose heading matches the step. The bash fence stays in `SKILL.md`. `$default_branch` is set by the first block and is the name the later blocks expand. An empty `$default_branch` after that block is the stop in `SKILL.md`: ask the user, never guess `main`. A non-zero checkout does not exit the shell and does not run the pull. The branch-guard case in `SKILL.md` still returns to step 0; these blocks do not add that return.

### Default branch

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

### Content presence

```powershell
gh pr view <N> --json mergedAt,mergeCommit,headRefOid
$hit = git show "origin/${default_branch}:<path/to/file>" | Select-String -SimpleMatch -Quiet '<line the branch added>'
if ($hit) { 'PRESENT' } else { 'MISSING' }
git grep '<symbol the branch added>' "origin/$default_branch" -- <path>
```

### Stranded-commit head

```powershell
$head = gh pr view <N> --json headRefOid --jq .headRefOid
git log --format='%h %cI %s' "${head}..<branch>"
```

### Worktree prune

```powershell
git worktree prune
git worktree list
```

### Checkout

```powershell
git -C <main-checkout> checkout $default_branch
if ($LASTEXITCODE -eq 0) { git -C <main-checkout> pull --ff-only }
```
````

- [x] **Step 4: Run the body, backslash, and prose tests**

Run:

```powershell
python -X utf8 -m pytest plugins/arch-compliance/tests/test_adr_skill_invariants.py::test_every_skill_has_valid_yaml_frontmatter_and_bounded_body plugins/arch-compliance/tests/test_adr_skill_invariants.py::test_no_skill_file_contains_a_backslash plugins/arch-compliance/tests/test_adr_skill_prose.py -v
```

Expected: PASS. The body test measures `SKILL.md` only and asserts fewer than 24,000 CRLF bytes. The backslash test reads every markdown file under the housekeeping skill, including `reference.md`. The prose test rejects `.cursor` in those files.

If the body test fails, do not move `## When NOT to use`. Delete the five per-fence pointers and add this one sentence at the end of the overview paragraph, then re-run the body test:

```markdown
When the shell is PowerShell, run the powershell block in `reference.md` under `## PowerShell spelling`. When the shell is bash, run the bash block above that step.
```

The PowerShell blocks stay in `reference.md`.

- [x] **Step 5: Commit**

```powershell
git add -- plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md plugins/arch-compliance/skills/post-merge-housekeeping/reference.md
git commit -m @"
feat: add PowerShell spellings for the five bash-only housekeeping fences

The fences live in reference.md so the skill body stays under the byte limit.
"@
```

---

### Task 7: Confirm the untouched files and re-run the pinned tests

**Files:** none modified in this task.

- [x] **Step 1: Show that the forbidden files have no diff**

```powershell
git diff --stat origin/main -- plugins/arch-compliance/python/acf/cli_allow.py plugins/arch-compliance/hooks/approval_prompt.py plugins/arch-compliance/hooks/hooks.json plugins/arch-compliance/hooks/posttooluse_gate.py plugins/arch-compliance/hooks/inject_constraints.py AGENTS.md plugins/arch-compliance/skills/adversarial-design-review plugins/arch-compliance/skills/responding-to-adversarial-review plugins/arch-compliance/skills/architecture-review
```

Expected: empty output.

```powershell
Test-Path plugins/arch-compliance/hooks.json, plugins/arch-compliance/plugin.json, .cursor-plugin/marketplace.json
```

Expected: three `False` lines. `hooks/hooks-cursor.json` is `False` unless Task 3 landed it.

- [x] **Step 2: Re-run the tests this change is allowed to affect**

```powershell
python -X utf8 -m pytest plugins/arch-compliance/tests/test_antigravity_plugin.py plugins/arch-compliance/tests/test_adr_skill_invariants.py plugins/arch-compliance/tests/test_adr_skill_prose.py -v
```

Expected: PASS.

Do not add expectations to `test_cli_allow.py`, `test_approval_prompt.py`, or `test_hooks.py`.
