# Adversarial design review — full detail

Spec: `docs/design/CURSOR_APPROVAL_HOOKS.md` @ `0331aac2199822e4844808369d08bba593ab41ef`
Kinds: feature
Outcome: **BLOCKED**
Claims: 21 · Reviewers: 4 · Converged: 0

## Blocking reasons

- load-bearing claim C20 (implementability) is UNPROVEN: Decision 6 asserted Cursor Write/Edit subjects as `tool_input.file_path|path|notebook_path`, but Cursor's published preToolUse schema documents Shell `tool_input.command` and does not name Write path keys (`/cursor.com/docs/hooks`). Sufficiency of those file-side subjects cannot be corroborated.

## Absorptions

- SUBSUMED: 'hooks-cursor.json deny event map' shares responsibility 'register Cursor plugin hooks so folder discovery does not load Claude hooks/hooks.json' with plugins/arch-compliance/.cursor-plugin/plugin.json:10 — Keep the single manifest hooks key; collapse the empty placeholder map into hooks-cursor.json.
- PARTIAL_OVERLAP: 'approval_deny_cursor.py' shares responsibility 'match approval needles and block agent-side approval tool use' with plugins/arch-compliance/hooks/approval_prompt.py:49 — Shared APPROVAL_NEEDLES in acf.repo; harness-specific JSON stay separate.
- ADJACENT: Cursor subject extraction vs Claude `_subject_matches` — share needles only; different payload schemas.
- ADJACENT: Cursor deny message literals vs Claude ask/deny reasons — harness-specific channel literals under Single point.

## Claims

- C1 premise load_bearing=true — SURVIVED (refuter)
- C2 premise load_bearing=true — SURVIVED (refuter)
- C3 premise load_bearing=true — SURVIVED (refuter)
- C4 premise load_bearing=true — SURVIVED (refuter)
- C5 premise load_bearing=true — SURVIVED (refuter)
- C6 premise load_bearing=true — SURVIVED (refuter)
- C7 deletion load_bearing=true — SURVIVED (refuter)
- C8 mandate load_bearing=true — SURVIVED (compliance)
- C9 mandate load_bearing=true — SURVIVED (compliance)
- C10 mandate load_bearing=true — SURVIVED (compliance)
- C11 mandate load_bearing=true — SURVIVED (compliance)
- C12 mandate load_bearing=true — SURVIVED (compliance)
- C13 shape_fit load_bearing=true — SURVIVED (sweeper)
- C14 shape_fit load_bearing=true — SURVIVED (sweeper)
- C15 shape_fit load_bearing=true — SURVIVED (sweeper)
- C16 sweep load_bearing=false — SURVIVED (sweeper)
- C17 mechanism_justification load_bearing=true — SURVIVED (hardening)
- C18 implementability load_bearing=true — SURVIVED (hardening)
- C19 implementability load_bearing=true — SURVIVED (hardening)
- C20 implementability load_bearing=true — UNPROVEN (hardening)
- C21 mechanism_justification load_bearing=true — SURVIVED (hardening)

## hardening

### Claim verdicts

#### C20 — UNPROVEN
- evidence: `plugins/arch-compliance/hooks/approval_prompt.py:54-62; docs/design/CURSOR_APPROVAL_HOOKS.md:73-75`
- reasoning: Claude matcher uses file_path|notebook_path; Cursor docs show Shell tool_input.command but not Write path keys. Spec asserted file_path|path|notebook_path without a resolved Cursor schema site.
