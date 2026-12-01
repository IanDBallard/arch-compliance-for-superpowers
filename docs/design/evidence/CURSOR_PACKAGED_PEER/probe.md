# Cursor packaged-peer probe

**Date:** 2026-12-01
**Status:** all three items pass
**Reload:** Cursor was reloaded. The session log is `20261201T174050`.

**Installed copy:** `C:\Users\iball\.cursor\plugins\local\arch-compliance`

## Item 1 — registered hooks

**Result: pass.** The local plugin loaded. Cursor did not register `hooks/hooks.json` for it.

On-disk manifest at `C:\Users\iball\.cursor\plugins\local\arch-compliance\.cursor-plugin\plugin.json`, read after the copy:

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

That on-disk `hooks` value is `{ "hooks": {} }`. A search of that file for `hooks/hooks.json`, `PreToolUse`, `SubagentStart`, and `PostToolUse` returned no lines. The copied tree still contains Claude's `hooks\hooks.json` (`Test-Path` was `True`). Nothing observed here shows whether the running process registered the inline object or discovered that file.

Install check, from the worktree `plugins\arch-compliance`:

```text
DEST C:\Users\iball\.cursor\plugins\local\arch-compliance
ROBOCOPY_EXIT 1
ATTRIBUTES Directory
NOT_REPARSE True
```

Robocopy exit 1 is below 8. `(Get-Item $dest).Attributes -notmatch 'ReparsePoint'` was `True`. `LinkType` and `Target` were empty.

After the reload, `Cursor Plugins.workspaceId-10a45dc02262a115913035e030109f67.20261201T174105_b4ed2d73.log` records `loadUserLocalPlugin arch-compliance loaded`. It records no hooks warning for that load. The only hooks warning in that file is `Plugin arch-compliance@arch-compliance-for-superpowers hooks: Unknown Claude Code event "SubagentStart", skipping`, and the following line is `loadClaudePlugin arch-compliance@arch-compliance-for-superpowers loaded`. That id is the Claude install, not this local plugin.

`cursor.hooks.workspaceId-10a45dc02262a115913035e030109f67.log` then ran four `preToolUse` hooks. Their script directories were `c:\Users\iball\.cursor`, `c:\Users\iball\.claude`, and `C:\Users\iball\.claude\plugins\cache\arch-compliance-for-superpowers\arch-compliance\0.3.5`. None is `C:\Users\iball\.cursor\plugins\local\arch-compliance`. The log does not name `hooks/hooks.json` as a config registered for the local plugin.

## Item 2 — directory

**Result: pass.**

`C:\Users\iball\.cursor\plugins\local\arch-compliance`

That is `$env:USERPROFILE\.cursor\plugins\local\arch-compliance` (`$env:USERPROFILE` was `C:\Users\iball`). It is a real directory, not a reparse point. `loadUserLocalPlugin arch-compliance` is the same loader line as `loadUserLocalPlugin superpowers`, and the superpowers directory beside it is `C:\Users\iball\.cursor\plugins\local\superpowers`. The reload log does not name a different arch-compliance path.

## Item 3 — empty stdin does not approve

**Result: pass.**

Console scripts in this worktree's `pyproject.toml` are `acf-approval-status` (`acf.cli_approval_status:main`) and `acf-allow` (`acf.cli_allow:main`). `CLAUDE_CODE_CHILD_SESSION` was empty. The module imported for the runs was this worktree's `plugins\arch-compliance\python\acf\cli_approval_status.py`.

This clone has no active host detector row, so it does not satisfy the item:

```text
python -X utf8 -m acf.cli_approval_status --repo C:\Users\iball\Arduino\Projects\arch-compliance-for-superpowers\.worktrees\cursor-packaged-peer
state: NOT_NEEDED
There are no host detector rows to approve.
exit 0
```

Host used: `C:\Users\iball\Arduino\Projects\Cayenne`. Its mandates include enforced `ast` and `guard` rows whose detectors are `path.py:callable` refs. Status:

```text
python -X utf8 -m acf.cli_approval_status --repo C:\Users\iball\Arduino\Projects\Cayenne
state: STALE
repository: C:/Users/iball/Arduino/Projects/Cayenne/.git:: (every worktree of this repository)
Approving these host detector rows:
  soft.device-storage-owner  config/architecture/detectors/eslint_rules.py:device_storage_owner
  soft.layer-boundaries  config/architecture/detectors/eslint_rules.py:layer_boundaries
  soft.state-machines  config/architecture/detectors/eslint_rules.py:state_from_transition
  soft.thin-derived  config/architecture/detectors/eslint_rules.py:thin_derived
  soft.view-script-size  config/architecture/detectors/eslint_rules.py:view_script_size
and these detector files (SHA-256):
  config/architecture/detectors/eslint_rules.py  d4492be4fdc89b0d5833764bde9526ec163791cc3b30c4586791314c1eabec60
fingerprint: 25c11cd7aa36cde29fdaa0b53ee57a3feb50db590cd2ee5a36d5dee47cb269e3
Note: imported modules are not covered; a change confined to a module a detector imports runs under this approval.
exit 0
```

PowerShell 5.1.26100.9818 rejects `<` (`The '<' operator is reserved for future use.`), so the empty-stdin invocation was the same command through `cmd.exe /d /c` with `< NUL`. Store: `C:\Users\iball\.acf\approvals.json`.

```text
Type 25c11cd7 to approve C:/Users/iball/Arduino/Projects/Cayenne/.git::: acf: confirmation did not match; nothing approved
repository: C:/Users/iball/Arduino/Projects/Cayenne/.git:: (every worktree of this repository)
Approving these host detector rows:
  soft.device-storage-owner  config/architecture/detectors/eslint_rules.py:device_storage_owner
  soft.layer-boundaries  config/architecture/detectors/eslint_rules.py:layer_boundaries
  soft.state-machines  config/architecture/detectors/eslint_rules.py:state_from_transition
  soft.thin-derived  config/architecture/detectors/eslint_rules.py:thin_derived
  soft.view-script-size  config/architecture/detectors/eslint_rules.py:view_script_size
and these detector files (SHA-256):
  config/architecture/detectors/eslint_rules.py  d4492be4fdc89b0d5833764bde9526ec163791cc3b30c4586791314c1eabec60
fingerprint: 25c11cd7aa36cde29fdaa0b53ee57a3feb50db590cd2ee5a36d5dee47cb269e3
Note: imported modules are not covered; a change confined to a module a detector imports runs under this approval.
exit 1
before BCDAB2E92EE81C4031206BBCFB65B460679F2F0D120631372683A04C1BC26D37
after BCDAB2E92EE81C4031206BBCFB65B460679F2F0D120631372683A04C1BC26D37
```

Stderr showed `Type 25c11cd7 to approve` (eight hex characters) and `acf: confirmation did not match; nothing approved`. The exit code was 1. `before` equals `after`. The review text is stdout and was captured after those stderr lines.

All three items pass. The inline hooks object stays. `hooks/hooks-cursor.json` is not created.
