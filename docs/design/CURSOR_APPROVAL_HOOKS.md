# Cursor Approval Deny Hooks (Approval UX Only)

**Status:** Draft v2 — decisions locked in project plan 2026-12-01 (America/Toronto): 1a / 2b / 3a / 4b / 5c. File-tool subjects scan string values in `tool_input` for `STORE_REL.name` instead of asserting unpublished Cursor Write path keys; `preToolUse` matcher is `Shell|Write`.
**Adversarial review:** v2 — 2026-12-01, 4 reviewers, CLEARED_WITH_ABSORPTIONS (absorptions folded: GENERIC_HARNESS `:161` Cursor carve-out; §4.5 Write test aligned with string walk; Fail loud / One owner named in governing mandates)
**Date:** 2026-12-01
**Spec kinds:** `feature`
**Repo:** `IanDBallard/arch-compliance-for-superpowers`, branch `cursor/cursor-approval-hooks-ac90` off `main` at release `0.3.7`.

**Extends** `docs/design/CURSOR_PACKAGED_PEER.md` (Cursor as packaged peer) and the unhooked channel in `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md`. **Supersedes**, for Cursor only: packaged-peer Decision 2 empty event map (`docs/design/CURSOR_PACKAGED_PEER.md:50-66`), the §6 non-goal that forbids Cursor `preToolUse` / `beforeShellExecution` (`docs/design/CURSOR_PACKAGED_PEER.md:168`), the “adds no approval channel” sentence at `docs/design/CURSOR_PACKAGED_PEER.md:9` insofar as Cursor deny hooks are a fail-closed layer around existing channel (b) (not a new approval *meaning*), and the residual sentence at `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:161` (“Outside Claude Code, no PreToolUse hook intercepts…”) **for Cursor once deny hooks ship** (Antigravity and other hookless harnesses remain under that residual). Claude's `hooks/hooks.json` and Antigravity's zero-hook native manifest stay as those specs state. This change does **not** reopen Antigravity option C (`docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:110`).

**Project plan (decisions):** locked table **1a / 2b / 3a / 4b / 5c** (2026-12-01, America/Toronto) in the Project store plan file
`/cursor/stores/bc-96ea1be0-a0c6-4765-acc6-62909753269e/docs/three-harness-procedural-parity.md` *(external to this repository)*.

**Governing mandates:** `config/architecture/ARCHITECTURE.md` sections `## Fail loud`, `## No shims`, `## One owner for host paths`, `## Host detectors and call sites` trust boundary (`:180-203`), `## Release discipline`, `## Prose names no host`, `## No completeness claims`, `## Single point of definition` (approval needles / channel literals), `## Scoped refactor`.
**No state-machine surface.** `ApprovalState` is unchanged. `cli_allow.py` typed confirmation outside `CLAUDE_CODE_CHILD_SESSION == "1"` is unchanged (decision 5c).

---

## 0. Citation convention

Unprefixed paths are this repository unless marked proposed or asserted-absent.

**Proposed files created by this change:**

- `plugins/arch-compliance/hooks/hooks-cursor.json`
- `plugins/arch-compliance/hooks/approval_deny_cursor.py`
- `plugins/arch-compliance/tests/test_approval_deny_cursor.py`
- `docs/design/evidence/CURSOR_APPROVAL_HOOKS/probe.md` (builder fills; see §5)
- `docs/plans/PLAN_CURSOR_APPROVAL_HOOKS.md` (after this spec clears the gate)

**Asserted-absent after this change:**

- `plugins/arch-compliance/hooks.json` (Antigravity root hooks file — still absent; decision 3a)
- `plugins/arch-compliance/plugin.json`
- `.cursor-plugin/marketplace.json` at the repository root

**Paths outside the repository** are absolute, written with a leading `/` (`/<home>/.acf/approvals.json`, `/<home>/.cursor/plugins/local/arch-compliance`). They are user-environment paths, not files in this repository.

External documentation cited below is the same kind of absolute path. Fetch over https on that host and path:

- Cursor hooks: `/cursor.com/docs/hooks` — `beforeShellExecution` output includes `permission: allow|deny|ask`; `preToolUse` accepts `ask` in schema but docs state it is **not enforced today**; exit `2` denies; non-`0`/`2` failures fail open unless `failClosed: true`; plugin hooks run from the plugin install directory with `CURSOR_PLUGIN_ROOT`.
- Cursor plugins: `/cursor.com/docs/reference/plugins` — manifest `hooks` replaces folder discovery of `hooks/hooks.json`.

---

## 1. Problem

Cursor is a packaged peer on the unhooked channel (`docs/design/CURSOR_PACKAGED_PEER.md`). Approval is terminal-only: the agent is told not to run `acf-allow`, and `cli_allow.py` requires a typed fingerprint prefix outside `CLAUDE_CODE_CHILD_SESSION == "1"`. That channel does not fail-closed around agent Shell/Write tools the way Claude's `approval_prompt.py` does. Project prefs prefer a permission-gated approval path where the harness can support it, and prefer procedural similarity across Claude / Cursor / Antigravity.

Locked scope (1a): close the **approval-act** gap on Cursor only. Do not add Cursor mandate inject or per-edit Tier-1. Do not add Antigravity hooks (3a).

---

## 2. Approaches considered

| Option | What it trades | Outcome |
| --- | --- | --- |
| **A. Cursor deny+message hooks + keep typed confirmation; Antigravity unchanged; Phase A prose.** | Narrows Cursor residual for matched Shell/Write tools; skills still send the human to a typed terminal `acf-allow` (4b+5c). Not a Claude-like ask card. | **Chosen** (locked 2b/4b/5c/3a/1a). |
| B. Cursor `ask` on `beforeShellExecution` to mirror Claude. | Closer to Claude UX when Auto-run modes honor `ask`; forum + docs: `ask` unreliable (Auto-review; `preToolUse` ask not enforced). | Rejected (locked 4b). |
| C. Antigravity approval-only PreToolUse (`force_ask`) in the same change. | Cross-harness prompt UX; needs root `hooks.json`, payload adapter; prior option C rejected; PostToolUse still cannot block. | Rejected this round (locked 3a). |
| D. Docs-only Phase A. | No residual narrowing on Cursor. | Rejected as sole deliverable (locked 2b). |

---

## 3. Decisions

1. **Ship Cursor approval deny hooks only (no inject, no post-edit gate).** Register `beforeShellExecution` and `preToolUse` in `plugins/arch-compliance/hooks/hooks-cursor.json`. Point `plugins/arch-compliance/.cursor-plugin/plugin.json` `"hooks"` at `"./hooks/hooks-cursor.json"` so Cursor does not discover Claude's `hooks/hooks.json`. Event map is non-empty; Claude `hooks/hooks.json` stays Claude-only.
2. **Deny + messages (4b), never Cursor `ask`.** Matching approval acts return Cursor JSON `{"permission":"deny","user_message":…,"agent_message":…}` with reasons that tell the human to run `acf-allow --fingerprint <hex>` in their own terminal and type `<hex[:8]>` (or `revoke`). Do not emit `permission: "ask"`.
3. **Keep typed confirmation (5c).** Do not edit `plugins/arch-compliance/python/acf/cli_allow.py`. Do not add a Cursor child-session env that skips stdin. After a deny, the documented approval path is the existing terminal channel (b) in the trust boundary.
4. **One needle list in `acf.repo`.** Move `APPROVAL_NEEDLES` from `approval_prompt.py` into `plugins/arch-compliance/python/acf/repo.py` next to `STORE_REL` (stdlib-only module already imported by hooks). Claude `approval_prompt.py` and Cursor `approval_deny_cursor.py` both import that constant. `/acf-setup` `permissions.ask` prose remains a pinned second copy for Claude settings (`test_approval_prompt.py`).
5. **Cursor script contract.** `approval_deny_cursor.py` imports only the standard library and `acf.repo`. It runs in every repository regardless of `.acf/enabled` (same reason as Claude's approval prompt: the store is per-user). Fast path: if no needle appears in the raw stdin bytes, print {"permission":"allow"} and exit 0. If the input parses and is not an approval subject, print the same allow JSON and exit 0. On a match that is an approval subject, print deny JSON and exit `0`. On parse/match failure after a needle was seen, exit `2` (Cursor treats exit `2` as deny). Each registered hook sets `"failClosed": true`.
6. **Subject matching.** Cursor's published `preToolUse` schema example documents Shell `tool_input.command` but does **not** publish Write/`Edit` path field names (`/cursor.com/docs/hooks`). Matching therefore uses only published fields plus a key-agnostic file-tool rule:
   - `beforeShellExecution`: subject is top-level `command` (string); match any `APPROVAL_NEEDLES` case-insensitively.
   - `preToolUse` with `tool_name` equal to `Shell` (and, if present, Claude-shaped `Bash`/`PowerShell` for third-party import compatibility): subject is `tool_input.command` when it is a string; match any needle.
   - `preToolUse` with `tool_name` equal to `Write` (matcher may also list Claude-shaped `Edit`/`MultiEdit`/`NotebookEdit` for third-party import; Cursor's matcher vocabulary documents `Write`): if `tool_input` is a dict, walk **all string values** recursively (strings only; do not parse nested JSON strings) and deny when any value contains `STORE_REL.name` case-insensitively. Do **not** assert a specific path key name.
   - Any other `tool_name`: exit `0` (no deny) even if a needle appears elsewhere in the JSON.
7. **Phase A prose.** Update skills/docs so:
   - Claude: unchanged ask-prompt procedure.
   - Cursor: agent must **not** run `acf-allow`; print the terminal command; hooks deny matching agent Shell/Write attempts as a fail-closed backstop; user types the prefix.
   - Antigravity / other hookless: unchanged terminal-only (no plugin hooks).
8. **Version `0.3.7` → `0.3.8`** across `pyproject.toml` and the three manifests. Parity test gains Cursor hooks expectations (path string + non-empty deny events; Claude `hooks/hooks.json` still present; Antigravity root `hooks.json` still absent).
9. **Doctrine trust boundary.** Extend `config/architecture/ARCHITECTURE.md` trust-boundary prose so Cursor deny hooks are named as a harness-specific fail-closed layer around channel (b), not as a third approval *meaning*. `.acf/enabled` meaning unchanged (Claude SubagentStart/PostToolUse only).
10. **Non-goals (this change):** Antigravity hooks; Cursor `sessionStart` / `subagentStart` / `afterFileEdit` / `postToolUse` Tier-1; harness-owned skip-stdin path; marketplace; review-skill rewrites; edits to Claude `hooks/hooks.json` behavior beyond sharing `APPROVAL_NEEDLES` via `acf.repo`.

---

## 4. Design

### 4.1 `hooks-cursor.json`

```json
{
  "hooks": {
    "beforeShellExecution": [
      {
        "command": "python \"${CURSOR_PLUGIN_ROOT}/hooks/approval_deny_cursor.py\"",
        "failClosed": true
      }
    ],
    "preToolUse": [
      {
        "command": "python \"${CURSOR_PLUGIN_ROOT}/hooks/approval_deny_cursor.py\"",
        "failClosed": true,
        "matcher": "Shell|Write"
      }
    ]
  }
}
```

No top-level `version` key (matches Cursor plugin hooks shape used in packaged-peer tests). Matcher on `beforeShellExecution` is omitted so the script's needle fast-path decides; optional future matchers must not drop `approvals.json` path edits that only appear under `preToolUse`.

### 4.2 Deny messages (literals)

Shared intent, Cursor-specific wording (not Claude's ask reason):

- `user_message` / `agent_message` (same text both fields unless tests prefer a short user line):  
  `ACF approval: Cursor blocks agent-side approval acts. Run acf-allow --fingerprint <hex> in your own terminal and type the 8-character fingerprint prefix. Do not pipe confirmation, set CLAUDE_CODE_CHILD_SESSION, or edit ~/.acf/approvals.json from the agent.`

Do not interpolate a live fingerprint in the hook (the hook may not have run `acf-approval-status`). The `<hex>` token is instructional, matching skill prose.

### 4.3 `acf.repo.APPROVAL_NEEDLES`

```python
APPROVAL_NEEDLES = ("acf-allow", "acf.cli_allow", STORE_REL.name)
```

`approval_prompt.py` deletes its local tuple and imports this name. Cursor script imports the same.

### 4.4 Skills / docs touch list

- `plugins/arch-compliance/skills/acf-approve/SKILL.md` — split Cursor onto the terminal bullet with an explicit deny-hook backstop sentence; Claude bullet unchanged; Antigravity stays on the no-hook terminal bullet.
- `plugins/arch-compliance/skills/acf-setup/SKILL.md` — replace “No Antigravity or Cursor hooks” with: Antigravity none; Cursor ships approval deny hooks only; Tier-1 still Local verification / pre-push / CI on both.
- `README.md` Install (Cursor) — one sentence that agent-side approval attempts are denied and the user approves in their terminal with the typed prefix.
- `docs/guides/SUPERPOWERS_COMPLEMENT.md` — name Cursor deny hooks beside Claude ask hooks where approval channels are summarized; keep Antigravity hookless.
- `docs/design/CURSOR_PACKAGED_PEER.md` — status note at top: approval deny hooks superseded §6 bullet on empty lifecycle hooks; leave historical decisions otherwise intact.
- `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md` — narrow the §4 residual at `:161` so it no longer claims “no PreToolUse outside Claude” once Cursor deny hooks exist (Antigravity/other hookless unchanged).
- `config/architecture/ARCHITECTURE.md` — trust boundary + Single point (both hooks share `APPROVAL_NEEDLES`; Cursor deny literals recorded beside Claude ask/deny literals).
- `plugins/arch-compliance/hooks/approval_prompt.py` — import shared needles; Claude ask/bypass behavior unchanged.
- `plugins/arch-compliance/hooks/hooks.json` — untouched registration (Claude only).
- `plugins/arch-compliance/tests/test_approval_prompt.py` — still pins setup `permissions.ask` tokens to `APPROVAL_NEEDLES` after the move.
- `plugins/arch-compliance/tests/test_antigravity_plugin.py` — Cursor hooks path + event expectations.

### 4.5 Tests

- `plugins/arch-compliance/tests/test_approval_deny_cursor.py`: silent pass (no needle); deny on `beforeShellExecution` command with `acf-allow`; deny on `preToolUse` Shell; deny on Write when any `tool_input` string value contains `approvals.json` (path or contents — key-agnostic walk); pass on Write whose string values do not contain `STORE_REL.name`; exit `2` on truncated JSON after needle present; imports only stdlib + `acf.repo` (AST walk parallel to `plugins/arch-compliance/tests/test_approval_prompt.py`).
- `plugins/arch-compliance/tests/test_approval_prompt.py`: still green after needles move to `acf.repo`; still pins setup `permissions.ask` tokens to `APPROVAL_NEEDLES`.
- `plugins/arch-compliance/tests/test_antigravity_plugin.py`: Cursor `hooks` is `"./hooks/hooks-cursor.json"`; that file's event map contains `beforeShellExecution` and `preToolUse` with `failClosed: true`; not equal to `{ "hooks": {} }`; Claude `plugins/arch-compliance/hooks/hooks.json` remains; Antigravity root `plugins/arch-compliance/hooks.json` absent.

---

## 5. Probe / evidence

Write `docs/design/evidence/CURSOR_APPROVAL_HOOKS/probe.md`:

1. **Unit contract (required in CI):** commands that run `test_approval_deny_cursor.py` and the updated parity/approval_prompt tests, with exit 0.
2. **Live Cursor desktop (preferred):** after installing the local plugin from this branch, record that the plugin's registered hooks are from `hooks-cursor.json` (not Claude `hooks/hooks.json`), and that an agent Shell attempt matching `acf-allow` is denied with the hook message. If the implementation environment has no Cursor desktop, record that fact under item 2 as **deferred** — do not invent results — and do not soften deny/`failClosed` in code. Doctrine path edits that only name the already-probed install directory (`docs/design/evidence/CURSOR_PACKAGED_PEER/probe.md` item 2) do not require a new path probe.

**Live update (2026-12-01, America/Toronto, ManCave):** item 1 recorded pass; item 2 install of local 0.3.8 + `hooks-cursor.json` recorded; live agent Shell deny **not yet observed** on the desktop private-worker surface (Hooks Service not invoked for that worker’s Shell/Write). See `docs/design/evidence/CURSOR_APPROVAL_HOOKS/probe.md` verdict **partial**.

---

## 6. Acceptance

1. Version `0.3.8` equal across `pyproject.toml` and three manifests.
2. Pytest suite green, including new Cursor deny tests.
3. `python -X utf8 -m acf.cli_check_diff --repo . --base origin/main --call-site precommit` and `--call-site ci` exit 0 on a clean tree.
4. No `plugins/arch-compliance/hooks.json`; Claude hooks behavior for ask/bypass unchanged except shared needles import.
5. Skill/docs prose match decisions 1a/2b/3a/4b/5c; Antigravity not described as hooked.

---

## 7. Residual exposure

- Cursor deny hooks do not cover unmatched tools, runtime-constructed strings the matcher misses, direct Python `write_approval` imports, `HOME` redirection, or `--trusted-checkout` — same class of residual as Claude outside `approval_prompt.py`, now partially narrowed for Cursor Shell/Write needles.
- Exit codes other than `0`/`2` without `failClosed` would fail open; this design sets `failClosed: true` and uses exit `2` on failure after a needle.
- Typed confirmation remains bypassable by an agent that can pipe stdin if a hook does not run (plugin disabled, third-party import path, or non-agent shell). Skill prose continues to forbid piping.
- No claim that Cursor offers a Claude-equivalent permission **ask** card (explicitly rejected, 4b).
