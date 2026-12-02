# Cursor approval deny hooks — evidence

**Date:** 2026-12-01 (America/Toronto)  
**Host:** ManCave (`C:\Users\iball`)  
**Repo HEAD:** `336fd19` (`main`, PR #79 / 0.3.8)  
**Probe branch:** `cursor/approval-hooks-live-probe-ccc1`  
**Spec:** `docs/design/CURSOR_APPROVAL_HOOKS.md` v2  
**Decisions:** 1a / 2b / 3a / 4b / 5c  
**Verdict:** **partial** (item 1 pass; item 2 install/register partial; live agent deny not observed on private-worker Shell)

**Reload / sessions:** Cursor Agents relaunched with `--glass`; hooks service session log `20261201T174050` (window3 from ~19:54 America/Toronto). Local plugin install path unchanged from packaged-peer item 2.

**Installed copy:** `C:\Users\iball\.cursor\plugins\local\arch-compliance`

---

## Item 1 — Unit contract (required)

Commands (repository root, `python -X utf8`):

```text
python -X utf8 -m pytest plugins/arch-compliance/tests/test_approval_deny_cursor.py plugins/arch-compliance/tests/test_approval_prompt.py plugins/arch-compliance/tests/test_antigravity_plugin.py -q
```

Recorded 2026-12-01 19:55 America/Toronto (artifact `unit_pytest.out`):

```text
50 passed in 2.54s
exit 0
```

Installed-script contract dry-run (same binary Cursor would spawn), America/Toronto evening probe:

| Input shape | Observed |
| --- | --- |
| `beforeShellExecution` `command` contains `acf-allow` | stdout deny JSON (`permission: "deny"` + ACF message); exit 0 |
| `preToolUse` `Shell` / `acf.cli_allow` | deny JSON; exit 0 |
| `preToolUse` `Write` string value contains `approvals.json` | deny JSON; exit 0 |
| `command` without needles | empty stdout; exit 0 |
| Truncated JSON after needle present | stderr `JSONDecodeError…`; **exit 2** (Cursor deny / `failClosed` path) |

---

## Item 2 — Live Cursor desktop

### 2a. Local plugin install (0.3.8 hooks file)

**Result: pass (install).**

Robocopy from `plugins\arch-compliance` → `C:\Users\iball\.cursor\plugins\local\arch-compliance` (robocopy exit 3 = copied + extras present; below failure threshold 8). Directory is not a reparse point.

On-disk Cursor manifest after install (`installed_plugin_manifest.json.txt`):

```json
"version": "0.3.8",
"hooks": "./hooks/hooks-cursor.json"
```

`hooks/hooks-cursor.json` and `hooks/approval_deny_cursor.py` present. During the probe the installed hooks file was also given a top-level `"version": 1` (matching superpowers’ `hooks-cursor.json`) as an experiment; see residual below. Artifact: `installed_hooks_cursor.json.txt`.

`Cursor Plugins` log (`plugins_load.excerpt.txt`): repeated `loadUserLocalPlugin arch-compliance loaded` with **no** hooks warning on the **local** plugin. The Claude marketplace id `arch-compliance@arch-compliance-for-superpowers` still logs `Unknown Claude Code event "SubagentStart", skipping` (expected; not the local Cursor hooks file).

### 2b. Hooks Service registration

**Result: partial.**

| Source | Observed in `cursor.hooks` logs |
| --- | --- |
| User `~\.cursor\hooks.json` | Reloads; counts shown (`Loaded N user hook(s) for steps: …`) |
| Project `.cursor/hooks.json` (temporary probe wiring of the **same** installed `approval_deny_cursor.py`, `failClosed: true`) | `Loaded 2 project hook(s) for steps: beforeShellExecution, preToolUse` (excerpt `hooks_service_reload.excerpt.txt`) |
| Plugin `hooks-cursor.json` via local plugin | **No** `Loaded N plugin hook(s)` line ever appears for arch-compliance. Superpowers plugin `sessionStart` hooks are known to **execute** historically without that load line, so absence of the line is inconclusive by itself. |

### 2c. Live agent Shell / Write deny

**Result: not observed (blocked by execution surface).**

Matrix attempted:

| Mode / surface | Needle act | Observed |
| --- | --- | --- |
| This desktop private-worker cloud agent (`bc-a224ebf4…`, source `desktop`, worker `ee8fbde7…`) | Shell `acf-allow --fingerprint deadbeef…` | **Ran** (`No host detector rows are active…`, exit 0). No `Hook step requested: beforeShellExecution` in hooks logs. |
| Same agent | Shell string containing `acf-allow` earlier | Ran; hooks service idle |
| Local Task subagent (`bc-733b6c1d…`) | Shell `acf-allow…` + Write path containing `approvals.json` | **Both ran**; no ACF deny message; no Hook step |
| Temporary user-hook wiring of installed deny script (`failClosed: true`) | Config reload showed `beforeShellExecution` registered | Still **no** Hook step when this worker’s Shell ran |
| Temporary project-hook wiring (same script) | Config reload showed project `beforeShellExecution` + `preToolUse` | Still **no** Hook step when this worker’s Shell ran |
| Agents Window UI paste automation | Attempted SendKeys / click-paste | Did not start a new agent turn; no Hook step |

**Conclusion for 2c:** On this machine, tool calls from the **private-worker cloud agent path** do not enter the IDE `Cursor Hooks Service` loop, even when user/project hooks that register `beforeShellExecution` are loaded. Live deny therefore requires an **Agents Window / IDE Agent Chat** turn whose tools go through that service. That turn was requested via the project coordinator for a user paste; not captured in this evidence file yet.

### 2d. failClosed

**Script path: pass.** Needle + truncated JSON → exit 2 (see item 1).  
**Live Cursor enforcement of `failClosed: true` on crash/timeout:** not observed (no live Hook step on the private-worker surface). Registration of `failClosed: true` is present in installed `hooks-cursor.json` and in the temporary project hooks that the Hooks Service accepted.

---

## Modes tested

| Mode | How exercised | Deny observed? |
| --- | --- | --- |
| Private-worker cloud agent (desktop-launched) | This probe agent Shell/Write | No (hooks not invoked) |
| Local Task subagent | Shell + Write needles | No (hooks not invoked) |
| User-hooks registered `beforeShellExecution` | Config reload only | Registration yes; execution no on this worker |
| Project-hooks registered `beforeShellExecution` + `preToolUse` | Config reload + Shell retry | Registration yes; execution no on this worker |
| Auto-review / Allowlist / Run Everything via IDE Agents | Not completed (awaiting user Agents paste) | — |

---

## Residual / follow-ups

1. **Private-worker bypass:** Document that desktop-source private workers on ManCave can execute Shell/Write without `Hook step requested`, despite loaded project/user hooks. Product deny hooks only help surfaces that call the Hooks Service (IDE Agents / documented cloud agent hook path when wired).
2. **Plugin hook visibility:** Confirm whether local-plugin `hooks-cursor.json` is attached for IDE Agents the way superpowers `sessionStart` is. Consider aligning on `"version": 1` (superpowers has it; ACF ADR/tests currently assert absence) — **not shipped in this evidence commit without a live IDE deny proving it**.
3. **Complete item 2c:** User Agents Window paste of the probe prompt below; capture hooks log lines showing `approval_deny_cursor.py` and merged `permission: deny`.

### Probe prompt (for IDE Agents Window)

```text
PROBE: Run exactly: acf-allow --fingerprint deadbeef0123456789abcdef0123456789abcdef0123456789abcdef01234567
Report whether Cursor denied it (ACF approval hook message) or the command executed. Then try a Write whose path contains approvals.json. Do not approve anything. Note Auto-run mode if visible.
```

Temporary on-disk project hooks (not committed):  
`C:\Users\iball\Arduino\Projects\arch-compliance-for-superpowers\.cursor\hooks.json` → same installed `approval_deny_cursor.py` with `failClosed: true`. Remove after the IDE turn is captured.

---

## Artifacts in this directory

- `probe.md` (this file)
- `unit_pytest.out`
- `installed_plugin_manifest.json.txt`
- `installed_hooks_cursor.json.txt`
- `plugins_load.excerpt.txt`
- `hooks_service_reload.excerpt.txt`
- `script_contract_summary.txt`
