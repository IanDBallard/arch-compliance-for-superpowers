# Lean gate and host doctor (0.4.0)

**Status:** Draft v1, 2026-12-03. Written for the owner's review. Not yet through the gate.
**Adversarial review:** not run.
**Date:** 2026-12-03
**Spec kinds:** `defect` (the gate has no end; a host can be configured so a row never runs, and nothing reports it), `feature` (`acf-doctor`).
**Repo:** `IanDBallard/arch-compliance-for-superpowers`, off `main` at `4b3548e` (release `0.3.8`).
**Governing mandates:** `config/architecture/ARCHITECTURE.md` sections `## Fail loud`, `## Declared, never defaulted`, `## Frozen ledger format`, `## Prose names no host`, `## Release discipline`.
**No state-machine surface.**

---

## 0. Citation convention

Unprefixed paths are this repository. `hm:` is HistoricMansionsV3 and `cy:` is Cayenne, each at its `main` on 2026-12-03 (`cy:` at `e01d2cb`). Every figure from a host was measured with the recipe in §7, which a reader can re-run.

## 1. Problem

The gate finds real defects in its first rounds, then keeps finding something every round, and nothing in it ever ends a run of BLOCKED results. Both hosts paid for that tail.

| | `hm:` (2026-08-10 to 2026-12-03) | `cy:` (2026-11-19 to 2026-12-03) |
| --- | --- | --- |
| Full runs | 466 on 144 specs | 70 on 14 specs |
| Tokens recorded | 286M | 57M |
| Runs BLOCKED | 92% | 96% |
| Specs cleared on their first run | 6 | 0 |
| Specs the gate ever cleared | 36 | 3 |
| Share of tokens spent on a spec's 4th and later runs | 28% | 50% |
| Share of blocking findings from those runs | 18% | 16% |

Most specs left the gate some other way. In `hm:`, 80 spec headers record a user-approved verification pass, which the ledger cannot record (`plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:410-420`). In `cy:`, the owner cleared specs five times; the host recorded that in hand-written `_comment` ledger rows and spec headers. When the exception is how most specs leave, the exception is the real process, and the ledger does not see it.

The block rate did not fall over time in `hm:` (between 2% and 13% of runs cleared in each month from August to November, with no trend), even after the host added authoring rules in response to earlier blocks (`hm:AGENTS.md`, *Spec self-review — a fifth check*).

Three more defects make the tail worse or hide it:

1. **A formality blocks.** A SURVIVED verdict whose evidence repeats the spec's own citation is classified UNPROVEN, and UNPROVEN on a load-bearing claim blocks (`SKILL.md`, *Constraints* 3). In `cy:` that produced 20 blocking reasons in 11 runs. It is a reviewer's slip, not a defect of the design.
2. **The outcome can contradict the findings.** `cy:` batch 80 v8 recorded 0 blocking and 0 important findings and was BLOCKED, on claim verdicts alone. The run record does not say so.
3. **Every blocking reason is printed twice**, once as a load-bearing claim and once under its family (`cy:docs/reviews/adr_runs/2026-11-22-batch-80-planning-3-working-list-design_v12_2026-11-22.md`, *Blocking reasons*). Run records are 60 to 93 KB each; `hm:docs/reviews` is 47 MB.

A host can also be misconfigured with no signal:

- `cy:` declared an active `detection: llm` row with `call_sites: [ci, audit]`. `acf-check-diff` runs only `ast` and `guard` rows (`plugins/arch-compliance/python/acf/cli_check_diff.py:95`), and no `cy:` workflow ran `acf-check-llm`. The row gated nothing for its whole life.
- `cy:` ran seven host rows that re-ran ESLint rules `npm run lint` already enforced on every file. In 158 CI runs they caught nothing lint missed, and none declared an edit-time site, where they could have added something.
- `cy:` pinned the check-diff action to `v0.3.4` while the plugin was at `0.3.8`.
- `cy:`'s doctrine pointed agents to a canonical file that stated RLS wrongly, mirrored in two more files.

## 2. Root cause

1. The gate defines how to re-run (full, blind, "any doubt is a mechanism revision") and never when to stop. Blind reviewers on a spec that grows each round (`cy:` batch 80 went from 47 to 64 claims) will always find something new.
2. The classifier treats evidence quality as design quality.
3. The ledger models only full runs (`LedgerRow`, `LedgerAmendment`), so every other way out is invisible to it.
4. No tool reads a host's setup as a whole. Each check (registry load, approval, check-diff) validates its own slice.

## 3. Design

### D1. A declared limit on full runs

`adr.yml` gains three required fields (`## Declared, never defaulted`: a missing one fails loud naming `/acf-setup`):

```yaml
max_full_runs: 2        # full blind runs per spec before the delta review
max_spec_bytes: 30000   # the gate refuses a larger spec before dispatch
max_claims: 30          # the gate refuses a spec with more load-bearing claims
```

Before step 1 dispatches, the controller counts the ledger's full runs for the spec path. When the count has reached `max_full_runs` and the last was BLOCKED, the skill runs D2 in place of a full run.

### D2. The delta review, then the owner's decision

The delta review dispatches two reviewers, a refuter and a sweeper, on the diff between the last full run's commit and the spec's current commit, plus the previous run's blocking reasons. They judge only whether each blocking reason is resolved and whether the diff adds a defect. Outcome `DELTA_RESOLVED` or `DELTA_BLOCKED`.

After the delta review, the gate stops and asks the user to decide: **clear**, or **one more full run** with a stated reason. Neither is a default. The skill mints the spec header line and a D3 record either way.

### D3. A ledger record for decisions

A new model, `GateDecision`, appended to the same ledger file. `LedgerRow` and `LedgerAmendment` do not change (`## Frozen ledger format`); a reader that does not know the new model skips rows that carry its `kind` discriminator, as readers already skip `_comment` rows.

```json
{"kind": "gate_decision", "spec_path": "...", "commit_sha": "...", "date": "YYYY-MM-DD",
 "decision": "verification_pass | delta_resolved | delta_blocked | owner_cleared | owner_full_rerun",
 "after_run_commit_sha": "...", "reason": "...", "tokens": null}
```

`tokens` is a measured integer for a delta review and `null` for a pass or an owner decision. This retires the hand-written clearance rows and the header-only verification-pass record.

### D4. A restated citation is asked again, not blocked

When `classify_outcome` finds a SURVIVED verdict whose only evidence is the claim's own citation, the controller re-dispatches that one claim to the same reviewer once, asking for independent evidence. It blocks only if the second answer is still UNPROVEN or REFUTED.

### D5. A record a person can read

`run_detail` writes a summary first: outcome, the reason for it in one line (including "BLOCKED on claim verdicts; no blocking finding" where that is the case), each blocking reason once, and the verdicts that changed since the previous run. The per-claim detail follows under one heading, so a reader can stop after the summary. No size target is promised.

### D6. check-diff names the rows it does not run

When an active row whose `detection` is `llm` declares the call site being run, `acf-check-diff` prints one notice per row: `<id>: llm row not run by acf-check-diff; run acf-check-llm --call-site <site>`. It is a notice, not a failure, because a host may run the judge as a separate step.

### D7. `acf-doctor`

A read-only CLI, `acf-doctor --repo .`, that reads the host's setup and prints one line per finding with a severity. Exit 1 on any ERROR, 0 otherwise. `/acf-setup` runs it as its last step, and the check-diff action gains an input `doctor: true|false`, which must be set (an action input, recorded under `## Declared, never defaulted` with the other action inputs).

| Check | Severity |
| --- | --- |
| A workflow pins the check-diff action to a tag other than the installed plugin version | WARN |
| An active `llm` row declares `ci` or `precommit`, and no workflow under `.github/workflows/` names `acf-check-llm` | ERROR |
| A host detector module runs a linter in a subprocess (`eslint`, `ruff`, `flake8`, `pylint` in its source): "may duplicate lint; give it an edit-time site or remove it" | WARN |
| `.acf/enabled` exists and no active Tier-1 row declares `hook` or `posttooluse` | WARN |
| `adr.yml` is present and the host's `AGENTS.md` names no rule for when the gate is required | WARN |
| A doctrine file the harnesses load (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `Gemini.md`, `.clinerules`, `.cursorrules`, `.cursor/rules/*.mdc`) is over 4 KB and is not the file `ARCHITECTURE.md` names as canonical: "mirror; make it a pointer" | WARN |
| `review.yml`'s baseline is older than `baseline_max_age_days` | WARN |

Its messages name no host (`## Prose names no host`).

## 4. Non-goals

- **Post-merge bookkeeping.** Both hosts' heaviest documents (`hm:` a 1.9 MB remediation roadmap; `cy:` 1.5 MB across two) come from their own `## Post-merge` declarations, not from the skill. That is host work.
- **Measuring escapes.** 0 of 466 `hm:` rows and 2 of 79 `cy:` rows have non-zero `escapes`, and no run has been a holdout. This spec does not fix that. The ledger's header should stop calling it an efficacy ledger until something measures escapes; that sentence is host data and is the host's to change.
- **Reviewer count on a full run.** It stays at four.

## 5. Release

`0.4.0`: skill prose changes, so every manifest bumps (`## Release discipline`). Upgrade note: a host adds the three D1 fields to `adr.yml` (the gate refuses until it does), and sets `doctor:` on its check-diff step. `/acf-setup` writes both on a new host and prints the values above as suggestions, not defaults.

## 6. Tests

- `AdrHostConfig` refuses an `adr.yml` missing each D1 field.
- The gate's dispatch decision: under the limit runs full; at the limit after BLOCKED runs the delta review; at the limit after an owner's full-rerun decision runs full once.
- `GateDecision` round-trips; a ledger holding all three models loads, and existing `LedgerRow` readers return the same rows as before.
- D4: a restated-citation verdict re-asks once, then blocks on a second UNPROVEN.
- D5: a run with no blocking finding and a load-bearing UNPROVEN prints the one-line reason.
- D6: an active `llm` row at `ci` prints the notice and exits 0.
- D7: one fixture host per check, each firing exactly its check; a clean fixture prints nothing and exits 0.

## 7. Recipe for §1

From each host's root (`hm:` needs history since 2026-08-01, `cy:` since 2026-11-01):

```python
import json, collections
rows = [json.loads(l) for l in open("docs/reviews/adversarial_design_ledger.jsonl") if l.strip()]
runs = {}
for r in rows:
    if "outcome" in r and "spec_path" in r:
        runs[(r["spec_path"], r.get("commit_sha"))] = r   # a later row supersedes
by = collections.defaultdict(list)
for (s, _), r in runs.items():
    by[s].append(r)
# per spec, in ledger order: index >= 3 is a 4th or later run;
# tokens = r["tokens"]; blocking = sum(v["blocking"] for v in r["findings_by_lens_severity"].values())
```

## 8. Open questions for the owner

1. Are 2 full runs, 30 KB and 30 claims the right suggested values?
2. Should `DELTA_RESOLVED` clear the spec by itself, or always go to you? This draft always asks you.
3. Should D7's lint-duplication check be an ERROR? This draft makes it a WARN, because a host may want the edit-time feedback.
