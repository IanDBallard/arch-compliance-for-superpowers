# Cursor Approval Deny Hooks — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Ship Cursor approval-only deny hooks at `0.3.8` (decisions 1a/2b/3a/4b/5c): fail-closed deny+message around agent approval acts; keep typed `acf-allow` confirmation; no Antigravity hooks; Phase A prose alignment.

**Architecture:** Point `.cursor-plugin/plugin.json` `hooks` at `hooks/hooks-cursor.json` registering `beforeShellExecution` + `preToolUse` (`Shell|Write`) with `failClosed: true` calling `approval_deny_cursor.py`. Move `APPROVAL_NEEDLES` into `acf.repo`. Claude ask path untouched except shared needles. Typed confirmation in `cli_allow.py` unchanged.

**Tech Stack:** Python 3.11+, Cursor plugin hooks JSON, pytest.

**Spec:** `docs/design/CURSOR_APPROVAL_HOOKS.md` (v2 CLEARED_WITH_ABSORPTIONS, 2026-12-01).

**Merged:** PR #79, commit 336fd19, 2026-12-02, tag v0.3.8. The live desktop probe was recorded as partial in PR #80 (43943d2); the open items are in issue #82. PR #81 (7f59067) changed the script contract: the no-needle fast path and a parsed non-approval subject now print `{"permission":"allow"}` and exit 0, because Cursor treats empty stdout as a failure under `failClosed`.

## File map

- Create: `plugins/arch-compliance/hooks/hooks-cursor.json`
- Create: `plugins/arch-compliance/hooks/approval_deny_cursor.py`
- Create: `plugins/arch-compliance/tests/test_approval_deny_cursor.py`
- Create: `docs/design/evidence/CURSOR_APPROVAL_HOOKS/probe.md`
- Modify: `plugins/arch-compliance/python/acf/repo.py` — `APPROVAL_NEEDLES`
- Modify: `plugins/arch-compliance/hooks/approval_prompt.py` — import shared needles
- Modify: `plugins/arch-compliance/.cursor-plugin/plugin.json` — hooks path + version
- Modify: `plugins/arch-compliance/.claude-plugin/plugin.json`, `.antigravity-plugin/plugin.json`, `pyproject.toml` — `0.3.8`
- Modify: `plugins/arch-compliance/tests/test_antigravity_plugin.py`, `test_approval_prompt.py`
- Modify: `acf-approve` / `acf-setup` skills, `README.md`, `SUPERPOWERS_COMPLEMENT.md`, `CURSOR_PACKAGED_PEER.md` status, `GENERIC_HARNESS…` §4 residual, `ARCHITECTURE.md` trust boundary + Single point

## Global constraints

- Do not edit `cli_allow.py` confirmation behavior.
- Do not create `plugins/arch-compliance/hooks.json`.
- Do not emit Cursor `permission: "ask"`.
- Do not add inject / afterFileEdit / postToolUse Tier-1.
- No Antigravity hooks.

---

### Task 1: Shared needles + Cursor deny script + tests

- [x] Add `APPROVAL_NEEDLES` to `acf.repo`; update `approval_prompt.py` import.
- [x] Implement `approval_deny_cursor.py` per Decision 5–6.
- [x] Add `hooks-cursor.json`; point Cursor manifest at it.
- [x] Write `test_approval_deny_cursor.py`; update parity + approval_prompt tests.
- [x] Bump version to `0.3.8`.
- [x] Run targeted pytest.

### Task 2: Phase A prose + doctrine

- [x] Update skills/docs/ARCHITECTURE/GENERIC_HARNESS residual / CURSOR_PACKAGED_PEER status per §4.4.
- [x] Write evidence probe.md (unit contract required; live desktop deferred if unavailable).

### Task 3: Verify + PR

- [x] Full pytest; clean tree; `acf-check-diff` precommit + ci.
- [x] Commit, push `cursor/cursor-approval-hooks-ac90`, open PR.
