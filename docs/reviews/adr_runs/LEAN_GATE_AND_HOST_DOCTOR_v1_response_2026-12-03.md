# Response record: docs/design/LEAN_GATE_AND_HOST_DOCTOR.md v1

**Spec:** `docs/design/LEAN_GATE_AND_HOST_DOCTOR.md`  
**Reviewed commit:** `0c3dbecba9a18aa830559c73d905613fa33e36ed`  
**Run record:** `docs/reviews/adr_runs/LEAN_GATE_AND_HOST_DOCTOR_v1_2026-12-03.md`  
**Declared revision class:** mechanism (D1 rewritten, delta review removed, decision record redesigned, D3/D4/D5/D6 changed, new D7). Full re-run.

## Design-simplification pass

Removed: `max_spec_bytes`, `max_claims`, the delta review and its two outcomes, the `doctor:` action input, four acf-doctor checks (baseline age, Tier-1 hook site, AGENTS.md rule, doctrine mirror), the 'verdicts changed since the previous run' summary, and GateDecision's `tokens` field. Added: `prior_runs` and `decision_path`, decision files, `GateResult.summary`, `WORKFLOWS_REL`, /acf-setup step 6d. A rehearsal pass (sweeper and refuter on the changed claims) then folded in: post-merge-housekeeping's selector and existing verification-pass run files routed through `prior_runs`, one re-dispatch rule with a per-reviewer budget, the behaviour census of ledger readers, the full load_host_config caller census, `registry.active` in place of a new method, and two precision corrections in §1.

## Blocking reasons

### 1. load-bearing claim C3 (premise) REFUTED — hm: has hand-written CLEARED_BY_VERIFICATION_PASS ledger rows.

Revised §1: the off-ledger exits now name hm:'s hand-written `CLEARED_BY_VERIFICATION_PASS` rows and cy:'s `_comment` clearances; recipe 7.1 excludes them and 7.2 counts them. Falsifier: the hm ledger holds off-model outcome rows.

```console
$ python -X utf8 C:/Users/iball/AppData/Local/Temp/claude/s/497759499579/scratchpad/recipe.py C:/Users/iball/AppData/Local/Temp/claude/s/497759499579/scratchpad/hm/docs/reviews/adversarial_design_ledger.jsonl | tail -1
{'_comment row': 1, 'amendment or other': 190, 'off-model outcome row: CLEARED_BY_VERIFICATION_PASS': 8, 'off-model outcome row: CLEARED': 1}
```

### 2. load-bearing claim C8 (premise) REFUTED — the v8 run detail does list its blocking reasons.

Revised §1 defect 2: the claim is now only that nothing at the top of the record states the reason in one line; D4 adds `GateResult.summary`. Falsifier: the v8 record's first lines.

```console
$ head -9 C:/Users/iball/AppData/Local/Temp/claude/s/497759499579/scratchpad/cy/docs/reviews/adr_runs/2026-11-22-batch-80-planning-3-working-list-design_v8_2026-11-22.md | cut -c1-120
# Adversarial design review — full detail

Spec: `docs/superpowers/specs/2026-11-22-batch-80-planning-3-working-list-design.md` @ `4cc054b4f80d682193ae07230b26010e
Kinds: defect, feature
Outcome: **BLOCKED**
Claims: 61 · Reviewers: 4 · Converged: 0

## Blocking reasons
```

### 3. load-bearing claim C9 (premise) REFUTED — only mandate/implementability claims print twice.

Revised §1 defect 2 to the rule-1-plus-rule-3/3b mechanism; D4 dedupes in `classify_outcome`, the producer. Falsifier: the append sites in gate.py.

```console
$ grep -n 'blocking.append' plugins/arch-compliance/python/acf/adr/gate.py
162:            blocking.append(
168:            blocking.append(
175:            blocking.append(
195:            blocking.append(
205:            blocking.append(
222:            blocking.append(
232:                    blocking.append(
256:                blocking.append(
```

### 4. load-bearing claim C16 (premise) REFUTED — post-merge-housekeeping prescribes the tracking-document writes.

Revised §4: the non-goal now quotes post-merge-housekeeping's prescription and defers only the size question. Falsifier: the quoted lines.

```console
$ sed -n '297,299p;313,316p' plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md
For each hit, check: status cells and tables that describe the old behavior ("not
atomic", "pending", "in flight"), counts your change moved, and revision histories.
Update them, with dates.
Each item gets **written into the durable tracking target declared under
`## Post-merge` in the host's doctrine** (or plan / project memory if appropriate),
following its declared filing rule (for example how an item's ID is allocated), before
you move on. With no filing rule declared, record
```

### 5. load-bearing claim C18 (premise) REFUTED — the 'efficacy ledger' sentence is the plugin's LEDGER_PREAMBLE.

Removed the non-goal that called the sentence host data; v2 does not mention it. Falsifier: grep the spec.

```console
$ grep -c 'efficacy' docs/design/LEAN_GATE_AND_HOST_DOCTOR.md || true
0
```

### 6. load-bearing claim C20 (root_cause) REFUTED — the companion skill has stop conditions.

Revised §2 item 1: names the companion skill's author-side stop heuristics and states that they bind no one and are unrecorded; the gate skill itself has no run limit. Falsifier: stop-condition text, and no limit term in the gate skill.

```console
$ grep -n 'Stop conditions' plugins/arch-compliance/skills/responding-to-adversarial-review/SKILL.md; grep -c 'max_full_runs' plugins/arch-compliance/skills/adversarial-design-review/SKILL.md || true
208:## 5. Stop conditions
0
```

### 7. load-bearing claim C21 (root_cause) UNPROVEN — 'will always find something new' is universal.

Removed the universal causal claim; §1 now states the measured cost distribution and §2 the absence of a limit. Falsifier: grep the spec.

```console
$ grep -cE 'always find|unbounded' docs/design/LEAN_GATE_AND_HOST_DOCTOR.md || true
0
```

### 8. load-bearing claim C26 (deletion) REFUTED — the header-only verification-pass record has unlisted dependents.

D2 now lists each statement that changes (ARCHITECTURE.md `## Frozen ledger format`, gate SKILL.md:410-420, AGENTS.md:22-25) and explains why post-merge-housekeeping/reference.md:24-26 stays true (a GateDecision is not a LedgerRow). Falsifier: every tracked statement that a verification pass writes no record.

```console
$ git grep -n -i 'verification pass writes no\|writes \*\*no\*\* .LedgerRow' -- . ':!docs/reviews' ':!docs/design/LEAN_GATE_AND_HOST_DOCTOR.md'
config/architecture/ARCHITECTURE.md:268:ledger is append-only and nothing moves. A verification pass writes no ledger record; the
docs/design/PLUGIN_SELF_HOSTING_AND_DOCTRINE.md:288:| `## Frozen ledger format` | A `LedgerRow` or `LedgerAmendment` field changes only through a spec and a gate run. A verification pass writes no ledger record; the spec header line is its record. | `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:443-452` | `plugin.frozen-ledger-format` (BLOCK) |
docs/design/POST_MERGE_HOUSEKEEPING_SKILL.md:176:1. **Single-source row identity after any clearance (`## Single point of definition`):** A controller verification pass (`plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:443-453`) or a user override after a blocked full run updates the spec's `**Adversarial review:**` header to the verification-pass or override commit SHA, but writes **no** `LedgerRow`. `LedgerAmendment` matches the prior `LedgerRow` by `spec_path` + `commit_sha` (`plugins/arch-compliance/python/acf/adr/ledger.py:139-140`, `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:362-365`). Meanwhile, `repo / cfg.runs_dir` contains both full-dispatch detail files named `{stem}_v{version}_{date}.md` (`plugins/arch-compliance/python/acf/adr/run_detail.py:43`) and author response files named `<SPEC_STEM>_v<N>_response_<date>.md` (`plugins/arch-compliance/skills/responding-to-adversarial-review/SKILL.md:133`, `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:134`), and lexicographic sorting fails once `version >= 10`. Selecting the file in `repo / cfg.runs_dir` shaped `<STEM>_v<N>_<YYYY-MM-DD>.md` (excluding `_response_` files) with the **highest `(int(N), YYYY-MM-DD)`** and reading `<commit_sha>` from its line 3 (``Spec: `<spec_path>` @ `<commit_sha>` ``, produced by `plugins/arch-compliance/python/acf/adr/run_detail.py:84`) gives one unambiguous, backslash-free source for every clearance kind without a second source ("or from the spec header"), without an inline JSONL ledger parser (`plugins/arch-compliance/python/acf/adr/ledger.py:146-149`), and without any `assert` statement (`## One base exception`).
docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:100:        i + 1 for i, ln in enumerate(gate_post_lines) if ln.startswith("**A verification pass writes no ledger record.**")
docs/plans/PLAN_GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:377:  - Verify `**A verification pass writes no ledger record.**` lands at lines `410-420`.
plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:410:**A verification pass writes no ledger record.** No model accepts one: a
plugins/arch-compliance/skills/post-merge-housekeeping/reference.md:26:header to the verification-pass or override commit SHA, but writes **no** `LedgerRow`.
```

### 9. load-bearing claim C28 (mandate) REFUTED — D3 contradicts `## Frozen ledger format`.

D2 amends the `## Frozen ledger format` sentence (quoted with its replacement in the spec) and the gate SKILL.md paragraph it cites; LedgerRow/LedgerAmendment are unchanged. Falsifier: the current doctrine text.

```console
$ sed -n '265,270p' config/architecture/ARCHITECTURE.md
## Frozen ledger format

A `LedgerRow` or `LedgerAmendment` field changes only through a spec and a gate run; the
ledger is append-only and nothing moves. A verification pass writes no ledger record; the
spec's header line is its record. Source:
`plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:410-420`. Row:
```

### 10. load-bearing claim C30 (mandate) UNPROVEN — the `doctor:` action input is not covered by the doctrine's action-input list.

Removed the action input; acf-doctor is local only (D6). Falsifier: grep the spec.

```console
$ grep -c 'doctor:' docs/design/LEAN_GATE_AND_HOST_DOCTOR.md || true
0
```

### 11. load-bearing claim C35 (shape_fit) REFUTED — GateDecision falls under the 'last row wins' spec_path+commit_sha rule.

GateDecision now has no `commit_sha` field (fields `run_commit_sha`, `decision_commit_sha`) and no `outcome`, so it is outside the preamble's supersession key; the header line is kept as the in-spec record, and the spec no longer calls GateDecision the only record. The run history now has one selector, `prior_runs`, consumed by gate steps 2b-ii, 3 and 11 and by post-merge-housekeeping's `dispatch_commit_sha`; existing `CLEARED_BY_VERIFICATION_PASS` run-detail-named files are read as decisions. Falsifier: the schema line, the preamble key, and post-merge-housekeeping's current selector.

```console
$ grep -n 'run_commit_sha' docs/design/LEAN_GATE_AND_HOST_DOCTOR.md | head -2; sed -n '44,47p' plugins/arch-compliance/python/acf/adr/ledger.py; sed -n '30,33p' plugins/arch-compliance/skills/post-merge-housekeeping/reference.md
97: "run_commit_sha": "...", "decision_commit_sha": "...", "reason": "..."}
102:Every reader of the ledger, found by behaviour (open the ledger file, or act on its rows): no module under `plugins/arch-compliance/python` reads it (`ledger.py:4-6`); the skill snippets at `plugins/arch-compliance/skills/responding-to-adversarial-review/SKILL.md:49` and `:197` select rows by `findings_by_lens_severity` and by `outcome`, which `GateDecision` lacks; the gate's step-10 re-read checks the last line after its own `append_row` (`plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:335-339`), and the decision write ends with the same re-read, checking `spec_path`, `decision` and `run_commit_sha`; step 10's worktree merge rule (`SKILL.md:350-354`) keeps every unique `spec_path`+`commit_sha` record and gains the same rule for `GateDecision` rows keyed on `spec_path`+`run_commit_sha`+`decision`. `post-merge-housekeeping`'s rule that a verification pass "writes **no** `LedgerRow`" (`plugins/arch-compliance/skills/post-merge-housekeeping/reference.md:24-26`) stays true: a `GateDecision` is not a `LedgerRow`.
        "support is reverted. This file is append-only: post-hoc counters (e.g. "
        "escapes) are corrected by appending a superseding row for the same "
        "spec_path+commit_sha, never by editing this file - a reader takes the "
        "LAST such row."
lexicographic sorting fails once `N >= 10`. Always resolve `dispatch_commit_sha` by
selecting the file in `repo / cfg.runs_dir` shaped `<STEM>_v<N>_<YYYY-MM-DD>.md`
(excluding `_response_` files) with the **highest `(int(N), YYYY-MM-DD)`** and reading
`<commit_sha>` from its line 3 (``Spec: `<spec_path>` @ `<commit_sha>` ``). Never take
```

### 12. load-bearing claim C36 (shape_fit) REFUTED — the delta review forks the reviewer contracts and overlaps the verification pass and the refuted_carryover precondition.

Removed the delta review. At the limit the gate dispatches nothing and the owner decides (D1). Falsifier: grep the spec.

```console
$ grep -ciE 'delta review|DELTA_' docs/design/LEAN_GATE_AND_HOST_DOCTOR.md || true
0
```

### 13. load-bearing claim C37 (shape_fit) REFUTED — acf-doctor duplicates existing checks.

Removed the baseline-age, Tier-1 hook-site, AGENTS.md and doctrine-mirror checks; the llm check consumes D5's registry method, the one owner of that predicate. Falsifier: grep the spec for the removed checks.

```console
$ grep -ciE 'baseline_max_age|\.acf/enabled|canonical|mirror' docs/design/LEAN_GATE_AND_HOST_DOCTOR.md || true
1
```

### 14. load-bearing claim C39 (shape_fit) REFUTED — acf-check-llm has no --call-site.

D5's notice now reads 'run acf-check-llm on the same diff'. Falsifier: the CLI's arguments and grep of the spec.

```console
$ grep -A1 'add_argument' plugins/arch-compliance/python/acf/cli_check_llm.py | grep -o '"--[a-z-]*"'; grep -c -- '--call-site <' docs/design/LEAN_GATE_AND_HOST_DOCTOR.md || true
"--diff-file"
"--mandates"
"--provider"
"--model"
"--json"
0
```

### 15. load-bearing claim C42 (sweep) REFUTED — the RLS misstatement is not caught by any D7 check.

Removed the RLS bullet from §1 and the coverage claim; §4 makes doctrine content a non-goal. Falsifier: grep the spec.

```console
$ grep -c 'RLS' docs/design/LEAN_GATE_AND_HOST_DOCTOR.md || true
0
```

### 16. load-bearing claim C44 (mechanism_justification) REFUTED — max_claims keys a refusal on a controller-chosen count.

Removed `max_claims` and `max_spec_bytes`; D1 keeps only `max_full_runs`. Falsifier: grep the spec.

```console
$ grep -cE 'max_claims|max_spec_bytes' docs/design/LEAN_GATE_AND_HOST_DOCTOR.md || true
0
```

### 17. load-bearing claim C45 (mechanism_justification) UNPROVEN — no reason for a delta review over a verification pass.

Removed the delta review (see C36). Falsifier: as C36.

```console
$ grep -ciE 'delta review' docs/design/LEAN_GATE_AND_HOST_DOCTOR.md || true
0
```

### 18. load-bearing claim C47 (mechanism_justification) UNPROVEN — no written rejection of the alternatives to the re-ask.

D3 now rejects both alternatives in writing (non-blocking: an unverified load-bearing claim; prompt text: already present in all four prompts) and reuses the existing single re-dispatch rather than a new retry. Falsifier: the rule text in each prompt.

```console
$ grep -ln 'only\*\* .file:line. in your .evidence.' plugins/arch-compliance/skills/adversarial-design-review/reviewers/*.md
plugins/arch-compliance/skills/adversarial-design-review/reviewers/compliance.md
plugins/arch-compliance/skills/adversarial-design-review/reviewers/hardening.md
plugins/arch-compliance/skills/adversarial-design-review/reviewers/refuter.md
plugins/arch-compliance/skills/adversarial-design-review/reviewers/sweeper.md
```

### 19. load-bearing claim C56 (implementability) UNPROVEN — merging a one-claim re-dispatch answer is undefined.

D3 rewrites step 6's re-dispatch as one rule with two triggers and one per-reviewer budget: the reviewer is re-dispatched whole, the replacement payload replaces the first whole (reviewer count stays four, no verdicts merge), and each trigger keeps its own end state. Falsifier: the existing re-dispatch rule it rewrites.

```console
$ sed -n '231,235p' plugins/arch-compliance/skills/adversarial-design-review/SKILL.md

`ReviewerContractViolationError` **aborts the run**: surface the message verbatim.
There is no per-reviewer FAILED status and no partial acceptance — absorbing a
malformed verdict is indistinguishable from a clean pass. Re-dispatch that reviewer
once with the same inputs; on a second violation, report the raw payload and stop.
```

### 20. load-bearing claim C57 (implementability) REFUTED — write_run_detail has no previous-run input.

Removed 'verdicts that changed since the previous run'. Falsifier: grep the spec.

```console
$ grep -c 'changed since' docs/design/LEAN_GATE_AND_HOST_DOCTOR.md || true
0
```

### 21. load-bearing claim C61 (implementability) UNPROVEN — no declared canonical doctrine file.

Removed the doctrine-mirror check (see C37). Falsifier: as C37.

```console
$ grep -ci 'canonical' docs/design/LEAN_GATE_AND_HOST_DOCTOR.md || true
0
```

### 22. load-bearing claim C63 (implementability) UNPROVEN — /acf-setup writes no adr.yml.

New D7 adds step 6d to /acf-setup that asks for and writes adr.yml; the workflow-writing claim is removed (acf-doctor is local). Falsifier: today's setup skill has no adr.yml step.

```console
$ grep -c 'adr.yml' plugins/arch-compliance/skills/acf-setup/SKILL.md || true
0
```

### 23. mandate claim C28 is REFUTED (rule-3 duplicate line)

Answered under C28 above.

### 24. implementability claim C56 is UNPROVEN (rule-3b duplicate line)

Answered under C56 above.

### 25. implementability claim C57 is REFUTED (rule-3b duplicate line)

Answered under C57 above.

### 26. implementability claim C61 is UNPROVEN (rule-3b duplicate line)

Answered under C61 above.

### 27. implementability claim C63 is UNPROVEN (rule-3b duplicate line)

Answered under C63 above.

### 28. [compliance] "D1's dispatch rule (count of full runs at max_full_runs and last run BLOCKED → run D2) never reads GateDecision ..."

D1's rule now reads decision files through `prior_runs`: `allowance = max_full_runs + count(owner_full_rerun)`, and an `owner_cleared` decision after the latest run stops the gate. The run history is read from committed run-dir files, not the ledger. Falsifier: the rule lines in the spec.

```console
$ grep -n 'allowance' docs/design/LEAN_GATE_AND_HOST_DOCTOR.md
80:- `allowance = max_full_runs + count(decisions == owner_full_rerun)`.
82:- Else, if the latest full run is BLOCKED and `count(full runs) >= allowance`, the gate dispatches nothing. It prints the latest run's blocking reasons and asks the owner: **clear**, or **one more full run** with a stated reason. Neither is a default.
167:- The dispatch rule: under the allowance runs full; at the allowance after BLOCKED asks the owner; after `owner_full_rerun` runs full once, then asks again on the next BLOCKED; after `owner_cleared` stops.
```

### 29. [hardening] "D1's dispatch rule counts only full-run rows and routes to the delta review ... never reads GateDecision rows ..."

Answered with the [compliance] line above.

## Sentence-type sweep

Swept the whole v2 spec, changed and carried text.

| # | Hits and disposition |
| --- | --- |
| T1 population claims | load_host_config callers: recipe inline, with every hit including the test fixtures that change. Ledger readers: censused by behaviour (opening the file or acting on its rows), not by name: two snippets, the step-10 re-read and the step-10 merge rule, each dispositioned in D2. Run-history selectors: gate steps 2b-ii, 3, 11 and post-merge-housekeeping, all routed through `prior_runs`. "All four reviewer prompts already state the rule": converted to one cited instance plus the response-record grep (entry 18). |
| T2 aggregates | §1 table and monthly rates: each is the output of a §7 recipe, not a bare claim. "20 such blocking reasons in 11 cy: runs": recipe 7.4. "seven host rows": cited to the line range they occupy. |
| T3 universal quantifiers | "keeps finding something every round" removed. "nothing in the gate bounds" rewritten to "the gate skill sets no limit" (entry 6 receipt). "No command reads the setup as a whole": backed by the console-script list at pyproject.toml:19-22. |
| T4 prose-only tool behaviour | acf-check-llm's options: cited to its argparse lines; §6 pins the notice text in a test. |
| T5 named hooks without receipts | `_is_uncorroborated_citation_copy` gate.py:87-115, `MandateRegistry.active` registry.py:130-142, `parse_host_detector_ref` registry.py:34-47, `_append_json_line` ledger.py:188-220, `GateResult` contract.py:347-352, `AdrHostConfig` host.py:19-25: each opened. New names (`prior_runs`, `decision_path`, `restated_citation_claims`, `WORKFLOWS_REL`, `cli_doctor.py`, `GateDecision`, `GateResult.summary`) are proposed. D5 and D6 use the existing `registry.active(sites, detection="llm")` rather than a new method. |
| T6 mandate attributions | `## Declared, never defaulted`, `## Frozen ledger format`, `## FSM transitions`, the ledger contract, the re-dispatch rule and post-merge-housekeeping's no-LedgerRow rule are quoted in place. |
| T7 completeness by recipe only | D2's ledger-reader list and D1's run-history-selector list were censused by behaviour in a rehearsal reviewer pass over the tree (the by-name grep had missed the step-10 re-read, the merge rule and post-merge-housekeeping's selector); each is now listed and dispositioned in the spec. |
