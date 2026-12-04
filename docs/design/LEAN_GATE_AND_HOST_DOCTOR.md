# Lean gate and host doctor (0.4.0)

**Status:** Draft v4, 2026-12-04. Owner-cleared; ready for the implementation plan.
**Adversarial review:** v3 — 2026-12-04, delta review under the two-run limit (refuter + sweeper on the changed sections, after full runs v1 and v2 BLOCKED): 4 load-bearing claims refuted, 2 blocking findings; owner decision pending (repo @ 587df6c0e6ab8cffe206fc5d297e4bc707fa483a)
**Date:** 2026-12-03
**Spec kinds:** `defect` (the gate has no bound on full runs; a host can be configured so a row never runs, and nothing reports it), `feature` (`acf-doctor`).
**Repo:** `IanDBallard/arch-compliance-for-superpowers`, off `main` at `0c3dbec` (release `0.3.8`).
**Governing mandates:** `config/architecture/ARCHITECTURE.md` sections `## Declared, never defaulted`, `## Frozen ledger format`, `## One owner for host paths`, `## Host detectors and call sites`, `## Prose names no host`, `## Declared text decoding`, `## POSIX paths`, `## Single point of definition`, `## Release discipline`, `## Live consumers`, `## No completeness claims`, `## Soft fail-loud smells`.
**No state-machine surface** in the sense of `## FSM transitions` (`config/architecture/ARCHITECTURE.md:88-94`: "writes to a state field must call a named validator"): the D1 dispatch decision is a pure function of committed files and persists no state field.

---

## 0. Citation convention

Unprefixed paths are this repository. `hm:` is HistoricMansionsV3 at `e6a42781` and `cy:` is Cayenne at `e01d2cb`, both on `main` on 2026-12-03. Every host figure below is the output of a recipe in §7, which a reader can re-run from that host's root at that commit.

## 1. Problem

Most full runs block, a large share of the cost lands on a spec's 4th and later runs, and the gate skill sets no limit on the number of full runs a spec receives.

Recipe 7.1 over each host's ledger, counting only rows a `LedgerRow` could have written:

| | `hm:` | `cy:` |
| --- | --- | --- |
| Run dates in the ledger | 2026-08-10 to 2026-12-03 | 2026-11-19 to 2026-11-29 |
| Full runs | 461 on 145 specs | 70 on 14 specs |
| Tokens recorded | 287.1M | 56.6M |
| Runs BLOCKED | 93.3% | 95.7% |
| Specs cleared on their first run | 6 | 0 |
| Specs a full run ever cleared | 31 | 3 |
| Share of tokens spent on a spec's 4th and later runs | 28.0% | 50.1% |
| Share of blocking findings from those runs | 18.2% | 16.0% |

Specs also leave the gate by routes no ledger model can record. The gate skill says so: "A verification pass writes no ledger record. No model accepts one" (`plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:410-411`). Recipe 7.2 finds the workarounds the hosts built: `hm:` wrote hand-written ledger rows with outcome `CLEARED_BY_VERIFICATION_PASS` (for example `hm:docs/reviews/adversarial_design_ledger.jsonl:61`) and verification-pass header lines in spec files; `cy:` wrote owner clearances as hand-written `_comment` rows (`cy:docs/reviews/adversarial_design_ledger.jsonl:51`, `:55`). Recipe 7.1 excludes those rows.

Recipe 7.3 gives `hm:`'s monthly clear rate: 8.5% (August), 0.0% (September), 3.6% (October), 10.2% (November). It did not rise after `hm:` added an authoring rule in response to earlier blocks (`hm:AGENTS.md:45`, *Spec self-review — a fifth check*, first committed on 2026-08-24 as `1ac5ddc1`).

Two defects in the run record:

1. **A citation slip blocks with no second chance.** `_is_uncorroborated_citation_copy` (`plugins/arch-compliance/python/acf/adr/gate.py:87-115`) marks a SURVIVED verdict whose only `file:line` is the claim's own citation, and `classify_outcome` turns that into a blocking reason on a load-bearing claim. Recipe 7.4 counts 20 such blocking reasons in 11 `cy:` runs. All four reviewer prompts already state the rule (for example `plugins/arch-compliance/skills/adversarial-design-review/reviewers/refuter.md:34-41`), so prompt text alone has not prevented it.
2. **A blocking reason can print twice, and the record has no one-line reason.** `classify_outcome` appends a reason under rule 1 for a load-bearing adverse claim, and again under rule 3 (a REFUTED mandate claim) or rule 3b (an adverse implementability claim) for the same claim (`plugins/arch-compliance/python/acf/adr/gate.py:157-225`; instance: `cy:docs/reviews/adr_runs/2026-11-22-batch-80-planning-3-working-list-design_v12_2026-11-22.md:11-14`). A run can be BLOCKED on claim verdicts with zero blocking findings (`cy:docs/reviews/adversarial_design_ledger.jsonl:24`), and nothing at the top of the record says so in one line.

A host can also be misconfigured with no signal:

- `acf-check-diff` selects only `ast` and `guard` rows (`plugins/arch-compliance/python/acf/cli_check_diff.py:94-100`). `cy:` declares an active `detection: llm` row at `[ci, audit]` (`cy:config/architecture/mandates.yml:47-56`), and neither of its two workflows (`cy:.github/workflows/arch-compliance.yml`, `cy:.github/workflows/ci.yml`) names `acf-check-llm`; the first runs only check-diff (`cy:.github/workflows/arch-compliance.yml:18`), so at `ci` the row gates nothing and no tool says so. This repository has the same shape: `soft.fail-loud` is `detection: llm` at `[ci, audit]` (`config/architecture/mandates.yml:132-142`).
- `cy:` runs seven host rows whose detector runs ESLint in a subprocess (`cy:config/architecture/detectors/eslint_rules.py:44-72`; rows at `cy:config/architecture/mandates.yml:95` and `:153-248`), declared at `ci` and `precommit` (three also at `audit`) with no edit-time site.
- `cy:` pins the check-diff action to `v0.3.4` (`cy:.github/workflows/arch-compliance.yml:18`) while the plugin is at `0.3.8` (`plugins/arch-compliance/.claude-plugin/plugin.json:3`). The pin was current when written: the workflow's only commit, `cy:a983c365` (2026-11-24, `/acf-setup` step 8), came after `v0.3.4` was tagged here (2026-11-21) and before `v0.3.5` (2026-11-27). The drift came from later plugin releases, not from any host commit (`git -C <cy> log -- .github/workflows/arch-compliance.yml`; `git log -1 --format=%ad --date=short v0.3.4 v0.3.5` here).

## 2. Root cause

1. The gate skill defines how to re-run (full, blind, "When any doubt exists about which class a revision is, it is a mechanism revision", `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:422-423`) and sets no limit on full runs. The only stop rules are author-side heuristics in the companion skill (`plugins/arch-compliance/skills/responding-to-adversarial-review/SKILL.md:208-217`, "Harm refuted twice → ... Consider retiring the spec"); they bind no one, the gate does not read them, and nothing records when one was applied.
2. The restated-citation rule has no repair path: the existing single re-dispatch applies only to a `ReviewerContractViolationError` (`plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:231-235`).
3. The ledger models only full runs (`LedgerRow`) and counter corrections (`LedgerAmendment`), both `extra="forbid"` (`plugins/arch-compliance/python/acf/adr/ledger.py:64-171`), so a verification pass or an owner decision has no model.
4. Each existing check validates its own slice: `acf-check-diff` its call site, `acf-approve` approval, the registry loader the schema. No command reads the setup as a whole (the console scripts are listed at `pyproject.toml:19-22`).

## 3. Design

### D1. A declared limit on full runs, then the owner decides

`config/architecture/adr.yml` gains one required field (`## Declared, never defaulted`, `config/architecture/ARCHITECTURE.md:212-214`: "no default stands in for a missing declaration, and a missing declaration fails loud"):

```yaml
max_full_runs: 2   # full blind runs per spec before the owner must decide
```

`AdrHostConfig` (`plugins/arch-compliance/python/acf/adr/host.py:19-25`) gains the field, required, `ge=1`, and its docstring ("The two host values the gate cannot derive", `host.py:20`) is rewritten to name the policy value. The adr.yml validation message names `/acf-setup` as the remedy. Every caller of `load_host_config` then refuses a host without the field. Recipe: `git grep -n "load_host_config(" -- plugins tests`. Its hits are the definition (`host.py:28`), the three skills (`adversarial-design-review/SKILL.md:36`, `post-merge-housekeeping/SKILL.md:346`, `responding-to-adversarial-review/SKILL.md:48` and `:196`), and the tests (`tests/test_self_host.py:34`, `plugins/arch-compliance/tests/test_adr_host.py`, `plugins/arch-compliance/tests/test_adr_host_acceptance.py`). The test fixtures that write an `adr.yml` (`test_adr_host.py:11`, `test_adr_host_acceptance.py:31`) and this repository's `config/architecture/adr.yml` gain the field in the same change.

The run history comes from committed files under the declared `runs_dir`, never from the ledger, which stays a measurement instrument (`plugins/arch-compliance/python/acf/adr/ledger.py:4-6`: "It is a measurement instrument, not a control: nothing in the pipeline reads it"). One new function, `acf.adr.history.prior_runs(repo, cfg, spec_path)`, is the one selector of a spec's run history. It parses filenames through the module that names them (`run_detail_path`, `plugins/arch-compliance/python/acf/adr/run_detail.py:34`, plus a new `decision_path` beside it), reads each file with `encoding="utf-8"` (`## Declared text decoding`), and returns two lists:

- full runs, in `(int(N), date)` order: files named `<SPEC_STEM>_v<N>_<date>.md` whose `Outcome:` line is `Outcome: **BLOCKED**`, `**CLEARED**` or `**CLEARED_WITH_ABSORPTIONS**`, each with that outcome and the commit on its `Spec: ... @ <sha>` line. These are the two lines `write_run_detail` emits (`plugins/arch-compliance/python/acf/adr/run_detail.py:85` and `:87`).
- decisions: files named `<SPEC_STEM>_v<N>_decision_<date>.md` (D2), each with its `Decision:` and `After run:` lines. A decision is matched to a full run by the commit on its `After run:` line, never by its position in the order, so its `N` (the version of the spec the decision is about, the same number its header line carries) never decides anything.

Response records (`_response_`) are neither. A file named like a run detail for this stem (`<SPEC_STEM>_v<N>_<date>.md`, the stem matched exactly, so `<SPEC_STEM>_delta_review_v3_...` or `..._payloads.md` names are not this stem's run details) whose `Outcome:` or `Spec: ... @` line does not parse as above is a **legacy record**: `prior_runs` returns it in the full-run order with its `N`, date and filename only, never refuses on reading it, and never guesses an outcome or commit from it. A decision file whose name does not parse, or that lacks `Decision:` or both `After run:` and `After record:`, makes `prior_runs` raise `AcfInputError`; the plugin writes decision files, so a malformed one is a defect, not a legacy shape.

Legacy records exist today in two hosts (recipe, from each host's root: for every file in `docs/reviews/adr_runs` named `*_v<N>_<YYYY-MM-DD>.md` and not `_response_`, test for ``^Outcome: \*\*(BLOCKED|CLEARED|CLEARED_WITH_ABSORPTIONS)\*\*`` and ``^Spec: `[^`]*` @ `[0-9a-f]+` ``;). `hm:` has 2, the hand-written `CLEARED_BY_VERIFICATION_PASS` records `hm:docs/reviews/adr_runs/MARGIN_WRAP_FOOTNOTE_COLLISION_v3_2026-08-19.md` (commit on an `Over:` line, `:4`; outcome at `:12`) and `hm:docs/reviews/adr_runs/SLUG_AUTHORITY_AND_PROTECTED_BOOK_ROOT_v4_2026-09-02.md` (unbolded outcome at `:3`, commit in prose at `:7`). `cy:` has 8, all for one spec, written in an older hand layout with a `- **Spec:**` bullet, a separate `- **Commit:**` bullet and an `## Outcome: BLOCKED` heading (`cy:docs/reviews/adr_runs/2026-09-01-sveltekit-migration-design_v1_2026-09-01.md:3-14`; versions v1 to v5 and v7 to v9). This repository has none. The layouts differ from each other and from the decision file, so reading them would mean a parser per layout; the gate reads none of them and asks the owner instead.

**How a decision ends a legacy record's hold.** A decision file names what it applies to on exactly one of two lines: `After run: <commit>` for a full run `prior_runs` parsed, or `After record: <filename>` for a legacy record. The dispatch rule below treats the latest entry in the full-run order as **resolved** when a decision names it on the matching line. When the latest entry is an unresolved legacy record, the dispatch rule returns `ask_owner`, naming the file; the owner's answer is written once as a decision with `After record:` naming that file, and from then on that entry is resolved. Earlier legacy records never need a decision; only the latest entry is read. The `hm:` and `cy:` specs above therefore need one decision each, and only if the gate runs on them again. A spec cleared only by a header line, with no file (for example `docs/design/CURSOR_PACKAGED_PEER.md:4` here), has a BLOCKED latest full run; if the gate is run on it again, the dispatch rule asks the owner, who records the clearance as a decision once.

`prior_runs` and the dispatch rule below live in one module, `acf.adr.history`, exported from `acf.adr`; the gate skill calls both, so each has a live call site (`## Live consumers`). Their consumers, each of which today selects run details by its own prose rule:

- the gate's step 2b-ii and step 3 (the latest detail with a `## Claims` section, `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:183-186`). "The latest run detail" in those steps becomes the latest parsed full run from `prior_runs`; step 3's fallback sentence, which names "a verification-pass record" as a possible latest detail (`SKILL.md:184-186`), drops that case, since a verification pass is now a decision and hand-written ones are legacy records. Step 11's version fallback is **not** a consumer: it counts `**Adversarial review:**` header lines in the spec and reads no run detail (`SKILL.md:374-378`), and it keeps doing so. Step 2b-ii's branch "Any cleared variant (including `CLEARED_WITH_ABSORPTIONS` and `CLEARED_BY_VERIFICATION_PASS`)" (`SKILL.md:142-143`) loses `CLEARED_BY_VERIFICATION_PASS`, which is no longer a full-run outcome; a verification pass is a decision, and the dispatch rule reads it before 2b-ii runs.
- `post-merge-housekeeping`'s `dispatch_commit_sha` (`plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:350-354`, `plugins/arch-compliance/skills/post-merge-housekeeping/reference.md:30-34`), which takes the latest full run, so a decision file is never read as a dispatch.

The tests that pin that prose move with it: `plugins/arch-compliance/tests/test_adr_skill_invariants.py:122-128` (housekeeping needles, including `(int(N),`) and `:173` (the gate's `(int(N), <date>)`), and `plugins/arch-compliance/tests/test_adr_import_graph.py:51`, which pins `set(adr.__all__)` and gains the new exports.

The dispatch rule, `acf.adr.history.dispatch(history, cfg)`, returns one of `cleared`, `ask_owner` or `full_run`. The gate applies it after step 2b (the mechanical stop) and **before** step 2b-ii, so the owner-clear path never meets 2b-ii's response-record stop:

- `allowance = max_full_runs + count(decisions == owner_full_rerun)`. Legacy records do not count toward `count(full runs)`: the limit counts runs the plugin recorded.
- `ask_owner` (legacy): the latest entry in the full-run order is an unresolved legacy record. The gate dispatches nothing and asks the owner, naming the file.
- `cleared`: an `owner_cleared` or `verification_pass` decision names the latest full run's commit in its `After run:` line. The gate stops and reports that the spec is cleared.
- `ask_owner`: the latest full run is BLOCKED and `count(full runs) >= allowance`. The gate dispatches nothing. It prints the latest run's blocking reasons and asks the owner: **clear**, or **one more full run** with a stated reason. Neither is a default. The owner's answer is written as a decision (D2); on **one more full run**, the gate then continues at step 2b-ii, which still requires the response record.
- `full_run`: otherwise. The gate continues at step 2b-ii and runs a full review as today.

Why the gate prescribes no reduced review at the limit: a dispatch of two reviewers on the changed sections leaves the load-bearing claims of the other two families with no verdict, and `classify_outcome` blocks on a load-bearing claim that "received no verdict" (rule 1, `plugins/arch-compliance/python/acf/adr/gate.py:157-165`), so its result has no outcome the gate can record. The reduced review already exists where it fits, as the author's delta pre-flight, which dispatches the sweeper (and the refuter when premises changed) on only the added or changed claims and "writes no ledger row" (`plugins/arch-compliance/skills/responding-to-adversarial-review/SKILL.md`, §2). The owner may ask for it before answering, and their decision cites it as its reason.

A spec renamed between runs starts a new history; the rename is the author's choice and is visible in git.

### D2. A record for every non-dispatch exit

A decision writes two records, the same pattern a full run uses (run detail plus ledger row):

1. A decision file at `decision_path(...)`, `<SPEC_STEM>_v<N>_decision_<date>.md` under `runs_dir`, carrying `Decision:`, `Spec: <spec_path> @ <decision commit>`, either `After run: <the latest full run's commit_sha>` or `After record: <the legacy record's filename>` (D1), and `Reason:`. This is what D1 reads.
2. A ledger row of a new model, `GateDecision`, appended through the existing `_append_json_line` (`plugins/arch-compliance/python/acf/adr/ledger.py:188-220`) and dated through `_validate_iso_date`:

```json
{"kind": "gate_decision", "spec_path": "...", "date": "YYYY-MM-DD",
 "decision": "verification_pass | owner_cleared | owner_full_rerun",
 "run_commit_sha": "... | null", "after_record": "... | null",
 "decision_commit_sha": "...", "reason": "..."}
```

`extra="forbid"`; `spec_path`, the SHAs and `after_record` are `PosixStr` (`## POSIX paths`); exactly one of `run_commit_sha` and `after_record` is set, checked by a model validator. It has no `commit_sha` field and no `outcome`, so it is outside the ledger preamble's supersession key ("a superseding row for the same spec_path+commit_sha", `plugins/arch-compliance/python/acf/adr/ledger.py:44-47`).

The readers of the ledger, by recipe (`## No completeness claims`): `git grep -n -e adversarial_design_ledger -e "cfg.ledger_path" -e findings_by_lens_severity -- plugins tests scripts .github`. Its hits that open the file or act on its rows are: the model definition (`ledger.py:89`); tests that read only rows they wrote (`plugins/arch-compliance/tests/test_adr_host_acceptance.py:90`, `plugins/arch-compliance/tests/test_adr_ledger.py`) or compare the declared path string (`tests/test_self_host.py:36`, `plugins/arch-compliance/tests/test_adr_host.py:28`); `post-merge-housekeeping`'s amendment append (`plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:366`), a writer; and the gate and companion skills below. No module under `plugins/arch-compliance/python` reads it (`ledger.py:4-6`). The skill snippets at `plugins/arch-compliance/skills/responding-to-adversarial-review/SKILL.md:49` and `:197` select rows by `findings_by_lens_severity` and by `outcome`, which `GateDecision` lacks; the gate's step-10 re-read checks the last line after its own `append_row` (`plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:335-339`), and the decision write ends with the same re-read, checking `spec_path`, `decision` and `run_commit_sha`; step 10's worktree merge rule (`SKILL.md:350-354`) keeps every unique `spec_path`+`commit_sha` record and gains the same rule for `GateDecision` rows keyed on `spec_path`+`run_commit_sha`+`decision`. `post-merge-housekeeping`'s rule that a verification pass "writes **no** `LedgerRow`" (`plugins/arch-compliance/skills/post-merge-housekeeping/reference.md:24-26`) stays true: a `GateDecision` is not a `LedgerRow`.

The skill still mints the spec header line for a cleared spec. A verification pass writes a decision with `decision: verification_pass`.

Doctrine and prose that change with D1 and D2 (the first two state that a verification pass writes no ledger record; the third is the interim rule D1 replaces):

- `config/architecture/ARCHITECTURE.md:266-270` (`## Frozen ledger format`): "A verification pass writes no ledger record; the spec's header line is its record" becomes "A verification pass or owner decision writes a decision file and a `GateDecision` row; `LedgerRow` and `LedgerAmendment` do not change."
- `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:410-420`, the paragraph beginning "A verification pass writes no ledger record", is replaced by the D2 procedure.
- `AGENTS.md:22-25`, the interim two-run rule, is removed; D1 replaces it (D1 states why its reduced review is not carried into the gate).
- `AGENTS.md:15-19`, the brainstorming terminal state, names `CLEARED_BY_VERIFICATION_PASS` as an outcome that proceeds to plan-writing with the header as its record. It is rewritten to: a `CLEARED` or `CLEARED_WITH_ABSORPTIONS` full run, or a `verification_pass` or `owner_cleared` decision (the dispatch rule's `cleared`), proceeds.
- `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:184-186`, step 3's fallback, drops "or is a verification-pass record" (D1).
- `plugins/arch-compliance/skills/responding-to-adversarial-review/SKILL.md:144-145`, "takes the controller verification pass instead and owes no record", becomes "owes no response record"; the verification pass still writes its decision (D2).
- `pyproject.toml:18-22`, `[project.scripts]`, gains `acf-doctor = "acf.cli_doctor:main"` (D6).
- The `acf-mandate` and `post-merge-housekeeping` skills each gain the step that runs `acf-doctor` (D6), and `acf-setup` gains its last-step run (D6) and step 6d (D7).
- `plugins/arch-compliance/skills/adversarial-design-review/reference.md:40-48`, the failure-mode table, gains three rows: the dispatch rule's `cleared` stop and its `ask_owner` stop (no dispatch, no `LedgerRow`; the owner's answer writes a decision file and a `GateDecision` row), and `prior_runs`'s `AcfInputError` on an unparseable file (no dispatch, no row).
- `README.md:121`, which lists `adr.yml` as "(`runs_dir`, `ledger_path`)", gains `max_full_runs`. `docs/design/ADR_GATE_HOST_CONTRACT.md:248-249` tables the same two fields; it is a shipped spec and stays a historical record, like the `docs/` hits below.

Recipe for the first two: `git grep -n -i 'verification pass writes no' -- config plugins AGENTS.md`, which returns exactly `config/architecture/ARCHITECTURE.md:268` and `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:410`. The other tracked hits are shipped specs and plans under `docs/` and an evidence script (`docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:100`) that no test or workflow runs (`git grep -n antigravity_probe -- tests plugins/arch-compliance/tests .github scripts` is empty); they stay as historical records.

Host ledgers keep their hand-written rows; nothing migrates them.

### D3. One re-dispatch rule with two triggers

Step 6's re-dispatch paragraph (`plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:231-235`, today: "Re-dispatch that reviewer once with the same inputs; on a second violation, report the raw payload and stop") is rewritten as one rule:

- **Budget:** each reviewer is re-dispatched at most once per run, whatever the trigger.
- **Trigger 1, contract violation:** a `ReviewerContractViolationError`. The re-dispatch carries the same inputs. If the replacement violates the contract too, report the raw payload and stop, as today.
- **Trigger 2, restated citation:** the payload parses, and a public predicate, `restated_citation_claims(claims, payload)` (the current private `_is_uncorroborated_citation_copy`, `plugins/arch-compliance/python/acf/adr/gate.py:87-115`, renamed and exported, applied to load-bearing claims only), returns claim ids. The re-dispatch carries the same inputs plus one line naming those claim ids as ones whose evidence offered only the spec's citation. If the replacement restates again, `classify_outcome` blocks on it, as today.
- **Either way** the replacement payload replaces the first one whole, so `len(run.payloads)` stays four and no verdicts are merged. A reviewer already re-dispatched for trigger 1 is not re-dispatched for trigger 2.

Why not make a restatement non-blocking: a SURVIVED verdict with no independent evidence is an unverified load-bearing claim, which is what Constraint 3 exists to block. Why not prompt text: the prompts already carry the rule (§1, defect 1).

### D4. One reason per claim, and a one-line summary

`classify_outcome` adds a claim's reason under rule 3 or rule 3b only when rule 1 has not already added one for that claim (`plugins/arch-compliance/python/acf/adr/gate.py:199-225`). `GateResult` (`plugins/arch-compliance/python/acf/adr/contract.py:347-352`) gains `summary: str = ""`, set only by `classify_outcome` (its one producer), for example "BLOCKED on 3 claim verdicts; no blocking finding". `format_rollup` and `render_run_detail` print `result.summary` first when it is set and compute none of their own. Step 10's claim-verdict-count print (`SKILL.md:345-348`) stays; the summary does not replace counts.

### D5. check-diff names the llm rows it does not run

A new function in the registry module, `unrun_llm_rows(registry, sites)`, returns the `(row, site)` pairs of active llm rows at the given sites through the existing `registry.active(sites, detection="llm")` (`plugins/arch-compliance/python/acf/registry.py:130-142`, the same selection `acf-check-diff` already makes for `ast` and `guard` at `plugins/arch-compliance/python/acf/cli_check_diff.py:94-96`), and formats each pair's notice. It is the one owner of that selection and its wording; D5 and D6 both call it. `acf-check-diff` calls it before its existing refusal, and prints one notice per row to stderr: `<id>: llm row at <site> is not run by acf-check-diff; run acf-check-llm on the same diff`. `acf-check-llm` takes the diff on stdin or `--diff-file` (`plugins/arch-compliance/python/acf/cli_check_llm.py:18-47`), has no call-site option, and judges every llm row (`plugins/arch-compliance/python/acf/judge.py:214`), so the notice names no option. The notice changes no exit code; a site with only llm rows is still refused, after the notice prints. `config/architecture/ARCHITECTURE.md:156-166` (`## Host detectors and call sites`) gains one sentence describing the notice.

### D6. `acf-doctor`

A read-only console script, `acf-doctor --repo .` (`plugins/arch-compliance/python/acf/cli_doctor.py`), that prints one line per finding with a severity and exits 1 on any ERROR, 0 otherwise. It runs where the drift it reports is introduced: `/acf-setup` runs it as a new last step before its summary (setup copies a profile's rows); `/acf-mandate` runs it after any row change (host rows and call sites change there); and `post-merge-housekeeping` runs it as a new step after a merge (a workflow pin changes in an ordinary commit). In `cy:`'s history the llm row arrived with the profile at setup (`cy:30de27b6`, 2026-11-19) and the ESLint host rows as later row additions. The stale pin arrived differently: it was current when setup wrote it, and became stale when this repository released `0.3.5` and later (§1). No host commit introduces that drift, so the doctor catches it at the next run after the installed plugin is upgraded: the post-merge-housekeeping step after any later merge, or a re-run of `/acf-setup`.

Why not in the check-diff action: the action runs at the version its workflow pins, so a stale pin cannot report its own staleness against the installed plugin, and the action runs once per diff while these checks read the whole setup. **Alternative for the plan to decide: refuse llm rows at diff sites in the registry.** Nothing consumes `ci` or `precommit` on an llm row: `acf-check-llm` ignores `call_sites` (`plugins/arch-compliance/python/acf/judge.py:214`), `acf-check-diff` selects only `ast` and `guard` (`plugins/arch-compliance/python/acf/cli_check_diff.py:94-95`), and the doctrine says call sites select Tier-1 gate sites (`config/architecture/ARCHITECTURE.md:156-166`). So `Mandate._row_shape` (`plugins/arch-compliance/python/acf/registry.py:92-94`, which today returns early for llm rows) could refuse an llm row whose `call_sites` include `ci` or `precommit`. That makes the state unrepresentable rather than reported, and would replace D6's ERROR check and D5's notice. Its cost: every host whose registry declares such a row fails to load until it edits the row, at upgrade. The implementation plan chooses between this and D6's ERROR.

| Check | Severity | Source of truth it consumes |
| --- | --- | --- |
| `unrun_llm_rows(registry, DIFF_CALL_SITES)` is non-empty and no file under the workflows directory names `acf-check-llm` | ERROR | the function D5 calls |
| A workflow pins the check-diff action to a tag other than `v` followed by the installed `acf` distribution's version (the form `/acf-setup` prints, `@v<version>`, `plugins/arch-compliance/skills/acf-setup/SKILL.md:246-249`) | WARN | `importlib.metadata.version("acf")` (`pyproject.toml:2-3`) |
| The `.py` file an active host row's `detector` reference names (`<path>.py:<callable>`, parsed by `parse_host_detector_ref`, `plugins/arch-compliance/python/acf/registry.py:34-47`) contains the text `eslint`, `ruff`, `flake8` or `pylint`, and the row declares no `hook` or `posttooluse` site: "may duplicate lint; give it an edit-time site or remove it" | WARN | the registry's host rows |

The workflows directory (`.github/workflows`) is declared in `acf.repo` as `WORKFLOWS_REL` and resolved through `RepoTree` (`## One owner for host paths`, `config/architecture/ARCHITECTURE.md:115-131`). Detector files are located by a function extracted from `approval.file_digests` (`plugins/arch-compliance/python/acf/approval.py:127-143`), `located_detector_files(repo, rows) -> dict[str, Path]`, which `file_digests` then calls to hash and the doctor calls to read, so the doctor adds no locator of its own. Detector modules are read as text with `encoding="utf-8"` and never imported. Messages name no host (`## Prose names no host`); `plugins/arch-compliance/tests/test_adr_code_portability.py`'s scan extends to `acf/cli_doctor.py`.

The producers of that state change in the same release, so a fresh `/acf-setup` does not end on an ERROR. Both shipped profiles declare their llm row at `[ci, audit]`: `soft.fail-loud` (`plugins/arch-compliance/profiles/python-service/mandates.yml:97`) and `soft.react-boundaries` (`plugins/arch-compliance/profiles/react-app/mandates.yml:42`). Both move to `call_sites: [audit]`, and so does this repository's own `soft.fail-loud` (`config/architecture/mandates.yml:138`, `## Soft fail-loud smells`), through `/acf-mandate`, since no workflow here runs `acf-check-llm`. `acf-check-llm` ignores `call_sites` (`plugins/arch-compliance/python/acf/judge.py:214`), so a host that runs it judges the same rows after the change, and `audit` stays. Recipe for the producers: `git grep -n -B6 'call_sites: \[ci' -- plugins/arch-compliance/profiles config/architecture/mandates.yml`, filtered to rows with `detection: llm`. Its four hits are the three rows above and this repository's `soft.react-boundaries` (`config/architecture/mandates.yml:41-49`), whose `status: unenforced` keeps it out of `registry.active` (`Mandate.runs_at` requires `is_active`, `plugins/arch-compliance/python/acf/registry.py:68-69`); it is left as it is.

### D7. `/acf-setup` writes `adr.yml`

`/acf-setup` today has no `adr.yml` step (its checklist is `plugins/arch-compliance/skills/acf-setup/SKILL.md:14-28`). A new step 6d, run when the host adopts the gate, mirrors step 6b's wording: it asks the user for `runs_dir`, `ledger_path` and `max_full_runs`, prints `2` for the last as a suggestion, not a default, and writes `config/architecture/adr.yml`. Step 10's list of written paths gains `adr.yml`.

## 4. Non-goals

- **Size of post-merge tracking documents.** `post-merge-housekeeping` prescribes the writes (`plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:297-299`, "Update them, with dates"; `:313-319`, each deferred item "gets **written into the durable tracking target**"). Their size is a separate change.
- **Reviewer count on a full run.** It stays at four.
- **Doctrine content.** `acf-doctor` does not judge whether a doctrine file is correct.

## 5. Release

`0.4.0`. Skill prose changes, so the plugin version bumps in every manifest `## Release discipline` lists (`config/architecture/ARCHITECTURE.md:306-309`), and the release is tagged. Upgrade note: a host adds `max_full_runs` to `adr.yml`; the gate, `post-merge-housekeeping` and `responding-to-adversarial-review` refuse until it does. A spec whose latest run file is in a hand layout (`hm:` 2, `cy:` 1 spec) gets one owner question the next time the gate runs on it, answered once as a decision file with `After record:`.

## 6. Tests

- `AdrHostConfig` refuses an `adr.yml` without `max_full_runs`, and its message names `/acf-setup`.
- `prior_runs`: response records are excluded; decision files are returned as decisions and matched by their `After run:` commit; `v10` sorts after `v9`; run-detail-named files in the `hm:` verification-pass layouts and the `cy:` older layout (fixtures copied from each) are returned as legacy records, never refused; a `..._delta_review_v3_...` or `..._payloads.md` name is not read as this stem's run detail; a malformed decision file raises `AcfInputError`; `post-merge-housekeeping`'s `dispatch_commit_sha` never comes from a decision file.
- The dispatch rule (`acf.adr.history.dispatch`): under the allowance returns `full_run`; at the allowance after BLOCKED returns `ask_owner`; after `owner_full_rerun` returns `full_run` once, then `ask_owner` on the next BLOCKED; after `owner_cleared` or `verification_pass` naming the latest full run returns `cleared`; an unresolved legacy latest entry returns `ask_owner` naming the file; a decision with `After record:` naming it resolves it; legacy records do not count toward the allowance. A skill-invariant test pins that the gate applies it before step 2b-ii.
- The pinned surfaces move with the change: `test_adr_import_graph.py`'s `EXPECTED_SURFACE` gains `prior_runs`, `dispatch`, `decision_path`, `GateDecision` and `restated_citation_claims`; `test_adr_skill_invariants.py`'s needles at `:122-128` and `:173` follow the rewritten selection prose.
- `GateDecision` round-trips and rejects an unknown key; a ledger holding all three models loads line by line; the two reader snippets' filters skip it.
- D3: a payload with a restated citation on a load-bearing claim triggers one re-dispatch; the replacement replaces the first; a second restatement blocks; a reviewer re-dispatched for a contract violation is not re-dispatched again.
- D4: a load-bearing REFUTED mandate claim yields one blocking reason; a BLOCKED run with no blocking finding prints the one-line summary first in both the roll-up and the run detail.
- D5: an active llm row at `ci` prints the notice; a site with only llm rows prints the notice, then refuses; `unrun_llm_rows` is the only call of `registry.active` with `detection="llm"`, checked by an AST walk over `plugins/arch-compliance/python` for `Call` nodes on an `active` attribute with that keyword (a text grep also matches the `Finding(..., detection="llm")` keyword at `judge.py:254`).
- D6: one fixture host per check, each firing exactly its check; a clean fixture prints nothing and exits 0; a pin of `@v<installed version>` does not warn; a fixture host set up from each shipped profile exits 0; this repository exits 0 after the `soft.fail-loud` change.

## 7. Recipes for §1

From each host's root at the commit in §0.

**7.1 Full runs.**

```python
import json, collections
LEGAL = {"BLOCKED", "CLEARED", "CLEARED_WITH_ABSORPTIONS"}
rows = [json.loads(l) for l in open("docs/reviews/adversarial_design_ledger.jsonl", encoding="utf-8") if l.strip()]
runs = {}
for r in rows:
    if r.get("outcome") in LEGAL and r.get("commit_sha") and "findings_by_lens_severity" in r:
        runs[(r["spec_path"], r["commit_sha"])] = r          # a later row supersedes
by = collections.defaultdict(list)
for (s, _), r in runs.items():
    by[s].append(r)
blk = lambda r: sum(v.get("blocking", 0) for v in r["findings_by_lens_severity"].values())
late = [r for rs in by.values() for r in rs[3:]]               # a spec's 4th and later runs
# tokens: r["tokens"]; first-run clear: by[s][0]["outcome"] != "BLOCKED"
```

**7.2 Off-model exits.** In the same loop, rows with an `outcome` outside `LEGAL` (`hm:` holds 8 `CLEARED_BY_VERIFICATION_PASS` and 1 `CLEARED` without `commit_sha`), and `_comment` rows (`cy:` lines 51 and 55 are owner clearances). Header lines: `grep -rlE '^\*\*Adversarial review:\*\*.*verification pass' docs`.

**7.3 Monthly clear rate.** Group 7.1's `runs` by `r["date"][:7]`; the share whose `outcome` is not `BLOCKED`.

**7.4 Restated-citation reasons.** In each `cy:docs/reviews/adr_runs/*.md` that is not a response record, count lines under `## Blocking reasons` containing `merely restates the spec's own`.

## 8. Open questions for the owner

1. Is 2 the right suggested `max_full_runs`?
2. Should `acf-doctor`'s lint-duplication check be an ERROR? This draft makes it a WARN, because a host may want the edit-time feedback.
