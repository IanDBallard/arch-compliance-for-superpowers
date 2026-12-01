# Cursor approval deny hooks — evidence

**Date:** 2026-12-01
**Branch:** `cursor/cursor-approval-hooks-ac90`
**Spec:** `docs/design/CURSOR_APPROVAL_HOOKS.md` v2

## Item 1 — Unit contract (required)

Commands (from repository root, with `acf` editable install):

```text
python3 -m pytest plugins/arch-compliance/tests/test_approval_deny_cursor.py plugins/arch-compliance/tests/test_approval_prompt.py plugins/arch-compliance/tests/test_antigravity_plugin.py -q
```

Recorded on this branch:

```text
50 passed in 1.19s
exit 0
```

## Item 2 — Live Cursor desktop

**Deferred** in this cloud-agent environment (no Cursor desktop IDE available to install the local plugin and observe agent Shell deny UX).

Do not invent live results. Do not soften `failClosed` or deny-only behavior. Install directory for local plugins remains the path already recorded in `docs/design/evidence/CURSOR_PACKAGED_PEER/probe.md` item 2 (`/<home>/.cursor/plugins/local/arch-compliance`).
