# /adversarial-design-review — Reference

**Predictor definitions — pinned.** These figures only mean anything as a *series*.
Use these definitions verbatim; if one is wrong, change it **here**, never in one run.

- `cited_files` — **computed, not judged**, via `count_cited_files(cited)` from
  `acf.adr.citations`. Line references are stripped;
  `historical`, `proposed`, and `external` all count — they were handed to reviewers.
- `phases` — every stage the design sequences, prerequisite slices included: the
  number of things that must land in order, not headings that say Phase N.
- `new_design_elements` — every element the design introduces that does not exist
  today: a module, function, exception, command, schema field, guard, or CI task.
  Count elements, not the tasks that build them.
- `surface_call_sites` — call sites of the **touched surface**, not of the spec's
  subject: a façade's call sites; a public interface's callers. The blast-radius
  proxy.
- `touched_surfaces` — closed set: `facade`, `persistence_format`, `hfsm`,
  `metadata_facade`, `public_interface`, `ui`, `none`. Pick every one the design
  touches. The ledger rejects an empty list.
- `spec_kinds` — non-empty; the ledger rejects an empty list.
- `findings_by_lens_severity` — `dict[ReviewerName, dict[Severity, int]]`. Outer keys
  are exactly the four reviewer names; inner keys are exactly `blocking`,
  `important`, `advisory`. Include reviewers who found nothing as all-zero counts.
- `holdout` — `false` for every run until a narrower trigger filter ships.
- `filter_would_skip` — derived, not guessed: `true` when `touched_surfaces` contains
  none of `facade`, `persistence_format`, `hfsm`, `metadata_facade`,
  `public_interface`. Change it together with `TouchedSurface` in `acf.adr.ledger`, the persisted
  vocabulary it is a subset of.
- `tokens`, `wall_clock_s` — measured integers, both **`gt=0`** in the contract: the
  summed token count of the four dispatches plus your own; elapsed seconds from step
  1 to this step. Round; never fabricate. Exclude any row with `tokens: 0` when reading the series.
- `date` — a genuine ISO `YYYY-MM-DD`; the ledger rejects a placeholder.

A value outside these shapes raises Pydantic's `ValidationError` at `LedgerRow(...)`,
one line above `append_row`. `LedgerWriteError` fires only once construction has
succeeded and the write itself fails.

## Failure modes

| Condition | Exception | Behaviour |
|---|---|---|
| Spec is docs/measurement only | — | Decline with a stated reason; no dispatch. |
| Step 2b mechanical hit | — | Stop before extract/dispatch; no ledger row. |
| Step 2b-i: dispatch `cleared` | — | Report the spec cleared; no dispatch, no ledger row. |
| Step 2b-i: dispatch `ask_owner` | — | No dispatch, no `LedgerRow`; the owner's answer writes a decision file and a `GateDecision` row. |
| Step 2b-i: malformed decision file | `AcfInputError` | Stop; no dispatch, no ledger row. |
| 2b-ii: response record missing, blocking line uncovered, or sweep section absent | — | Mechanical stop before extract/dispatch; no ledger row; hand the author responding-to-adversarial-review. |
| 2b-ii: response record present but its run detail absent | — | Stop and say so; no dispatch, no ledger row — never treat as a first run. |
| Spec fits neither defect nor feature (step 1) | `SpecKindUndeterminedError` | You raise it yourself, before dispatch; name what you read and why it fit neither. |
| An unrecognized kind string reaches the gate (step 8) | `SpecKindUndeterminedError` | `classify_outcome` raises as a backstop, naming the offending kind and the legal set (`defect`, `feature`, `docs`) — reviewers have already run by this point. |
| A cited path classifies `unresolved` | `UnresolvableCitationError` | Hard fail before dispatch; list every unresolved path. `historical` / `proposed` / `external` are NOT errors — pass them to reviewers with their kind. |
| Reviewer payload malformed | `ReviewerContractViolationError` | Re-dispatch once, then abort with the raw payload. |
| Run detail unwritable | `RunDetailWriteError` | Hard fail; DO NOT proceed to the ledger row without the detail. |
| `tokens`/`wall_clock_s` unmeasured | `ValidationError` at `LedgerRow(...)` | Both are `gt=0`; measure them rather than passing a placeholder. |
| Ledger unwritable | `LedgerWriteError` | Hard fail; DO NOT proceed without the row. |
