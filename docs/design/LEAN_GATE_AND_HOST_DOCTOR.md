# Lean gate and host doctor (0.4.0)

**Status:** Draft v2, 2026-12-03. Written for the owner's review. Not yet through the gate.
**Adversarial review:** pending.
**Date:** 2026-12-03
**Spec kinds:** `defect` (the gate has no bound on full runs; a host can be configured so a row never runs, and nothing reports it), `feature` (`acf-doctor`).
**Repo:** `IanDBallard/arch-compliance-for-superpowers`, off `main` at `0c3dbec` (release `0.3.8`).
**Governing mandates:** `config/architecture/ARCHITECTURE.md` sections `## Declared, never defaulted`, `## Frozen ledger format`, `## One owner for host paths`, `## Host detectors and call sites`, `## Prose names no host`, `## Declared text decoding`, `## POSIX paths`, `## Single point of definition`, `## Release discipline`.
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

- `acf-check-diff` selects only `ast` and `guard` rows (`plugins/arch-compliance/python/acf/cli_check_diff.py:94-100`). `cy:` declares an active `detection: llm` row at `[ci, audit]` (`cy:config/architecture/mandates.yml:47-56`), and its one workflow runs only check-diff (`cy:.github/workflows/arch-compliance.yml:18`), so at `ci` the row gates nothing and no tool says so. This repository has the same shape: `soft.fail-loud` is `detection: llm` at `[ci, audit]` (`config/architecture/mandates.yml:132-142`).
- `cy:` runs seven host rows whose detector runs ESLint in a subprocess (`cy:config/architecture/detectors/eslint_rules.py:44-72`), declared at `ci`, `precommit` and `audit` with no edit-time site (`cy:config/architecture/mandates.yml:153-248`).
- `cy:` pins the check-diff action to `v0.3.4` (`cy:.github/workflows/arch-compliance.yml:18`) while the plugin is at `0.3.8` (`plugins/arch-compliance/.claude-plugin/plugin.json:3`).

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

`AdrHostConfig` (`plugins/arch-compliance/python/acf/adr/host.py:19-25`) gains the field, required, `ge=1`. `load_host_config` is called by the gate, `post-merge-housekeeping` and `responding-to-adversarial-review` (recipe: `git grep -n "load_host_config(" -- plugins tests`, which finds `adversarial-design-review/SKILL.md:36`, `post-merge-housekeeping/SKILL.md:346`, `responding-to-adversarial-review/SKILL.md:48` and `:196`, and `tests/test_self_host.py:34`), so all three refuse a host that has not added it; the validation message names `/acf-setup` as the remedy.

The run history comes from committed files under the declared `runs_dir`, never from the ledger, which stays a measurement instrument (`plugins/arch-compliance/python/acf/adr/ledger.py:4-6`: "It is a measurement instrument, not a control: nothing in the pipeline reads it"). One new function, `acf.adr.history.prior_runs(repo, cfg, spec_path)`, returns for a spec stem, in `(int(N), date)` order:

- full runs: files named `<SPEC_STEM>_v<N>_<date>.md`, each with its `Outcome:` line;
- decisions: files named `<SPEC_STEM>_v<N>_decision_<date>.md` (D2), each with its `Decision:` line.

Response records (`_response_`) are neither. Step 2b-ii's selection of the latest run detail and step 11's version fallback consume `prior_runs`, so the run history has one owner. Files are read with `encoding="utf-8"` (`## Declared text decoding`).

The dispatch rule, applied after step 2b-ii and before step 3:

- `allowance = max_full_runs + count(decisions == owner_full_rerun)`.
- If the latest full run is BLOCKED and `count(full runs) >= allowance`, and no decision names that run's `commit_sha` in its `After run:` line, the gate dispatches nothing. It prints the latest run's blocking reasons and asks the owner: **clear**, or **one more full run** with a stated reason. Neither is a default.
- If an `owner_cleared` or `verification_pass` decision names the latest full run in its `After run:` line, the gate stops and reports that the spec is cleared.
- Otherwise it runs a full review as today.

A spec renamed between runs starts a new history; the rename is the author's choice and is visible in git.

### D2. A record for every non-dispatch exit

A decision writes two records, the same pattern a full run uses (run detail plus ledger row):

1. A decision file `<SPEC_STEM>_v<N>_decision_<date>.md` under `runs_dir`, carrying `Decision:`, `Spec: <spec_path> @ <decision commit>`, `After run: <the latest full run's commit_sha>` and `Reason:`. This is what D1 reads.
2. A ledger row of a new model, `GateDecision`, appended through the existing `_append_json_line` (`plugins/arch-compliance/python/acf/adr/ledger.py:188-220`) and dated through `_validate_iso_date`:

```json
{"kind": "gate_decision", "spec_path": "...", "date": "YYYY-MM-DD",
 "decision": "verification_pass | owner_cleared | owner_full_rerun",
 "run_commit_sha": "...", "decision_commit_sha": "...", "reason": "..."}
```

`extra="forbid"`; `spec_path` and both SHAs are `PosixStr` (`## POSIX paths`). It has no `commit_sha` field and no `outcome`, so it is outside the ledger preamble's supersession key ("a superseding row for the same spec_path+commit_sha", `plugins/arch-compliance/python/acf/adr/ledger.py:44-47`) and outside the filters of the skill snippets that read the ledger (recipe: `git grep -n "cfg.ledger_path" -- 'plugins/*.md'`; the two readers, `plugins/arch-compliance/skills/responding-to-adversarial-review/SKILL.md:49` and `:197`, select rows by `findings_by_lens_severity` and by `outcome`; the other hits write). `post-merge-housekeeping`'s rule that a verification pass "writes **no** `LedgerRow`" (`plugins/arch-compliance/skills/post-merge-housekeeping/reference.md:24-26`) stays true: a `GateDecision` is not a `LedgerRow`.

The skill still mints the spec header line for a cleared spec. A verification pass writes a decision with `decision: verification_pass`.

Doctrine and prose that change with D1 and D2 (the first two state that a verification pass writes no ledger record; the third is the interim rule D1 replaces):

- `config/architecture/ARCHITECTURE.md:266-270` (`## Frozen ledger format`): "A verification pass writes no ledger record; the spec's header line is its record" becomes "A verification pass or owner decision writes a decision file and a `GateDecision` row; `LedgerRow` and `LedgerAmendment` do not change."
- `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:410-420`, the paragraph beginning "A verification pass writes no ledger record", is replaced by the D2 procedure.
- `AGENTS.md:22-25`, the interim two-run rule, is removed; D1 replaces it.

Recipe for the first two: `git grep -n -i 'verification pass writes no' -- config plugins AGENTS.md`, which returns exactly `config/architecture/ARCHITECTURE.md:268` and `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:410`. The other tracked hits are shipped specs and plans under `docs/` and an evidence script (`docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:100`) that no test or workflow runs (`git grep -n antigravity_probe -- tests plugins/arch-compliance/tests .github scripts` is empty); they stay as historical records.

Host ledgers keep their hand-written rows; nothing migrates them.

### D3. A restated citation gets the existing single re-dispatch

After step 6 parses the four payloads, the controller applies a public predicate, `restated_citation_claims(claims, payload)` (the current private `_is_uncorroborated_citation_copy`, `plugins/arch-compliance/python/acf/adr/gate.py:87-115`, renamed and exported, with its docstring), to each payload, over load-bearing claims only. When it returns any claim id for a reviewer, that reviewer is re-dispatched once, exactly as a contract violation is (`plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:234-235`: "Re-dispatch that reviewer once with the same inputs"), with one added line naming its own claim ids whose evidence offered only the spec's citation. The replacement payload replaces the first one whole, so `len(run.payloads)` is still four and no verdicts are merged. `classify_outcome` then runs unchanged: a restatement in the replacement still blocks.

Why not make a restatement non-blocking: a SURVIVED verdict with no independent evidence is an unverified load-bearing claim, which is what Constraint 3 exists to block. Why not prompt text: the prompts already carry the rule (§1, defect 1).

### D4. One reason per claim, and a one-line summary

`classify_outcome` adds a claim's reason under rule 3 or rule 3b only when rule 1 has not already added one for that claim (`plugins/arch-compliance/python/acf/adr/gate.py:199-225`). `GateResult` (`plugins/arch-compliance/python/acf/adr/contract.py:347-352`) gains `summary: str`, computed in `classify_outcome`: for example "BLOCKED on 3 claim verdicts; no blocking finding". `format_rollup` and `render_run_detail` both print `result.summary` first and do not compute their own.

### D5. check-diff names the llm rows it does not run

`MandateRegistry` (`plugins/arch-compliance/python/acf/registry.py:130-142`) gains `unrun_llm_rows(sites)`, the active `detection: llm` rows declaring any of `sites`. `acf-check-diff` calls it before its existing refusal (`plugins/arch-compliance/python/acf/cli_check_diff.py:94-100`) and prints one notice per row to stderr: `<id>: llm row at <site> is not run by acf-check-diff; run acf-check-llm on the same diff`. `acf-check-llm` takes the diff on stdin or `--diff-file` (`plugins/arch-compliance/python/acf/cli_check_llm.py:18-47`) and has no call-site option, so the notice names none. The notice changes no exit code; a site with only llm rows is still refused, after the notice prints. `config/architecture/ARCHITECTURE.md:156-166` (`## Host detectors and call sites`) gains one sentence describing the notice.

### D6. `acf-doctor`

A read-only console script, `acf-doctor --repo .` (`plugins/arch-compliance/python/acf/cli_doctor.py`), that prints one line per finding with a severity and exits 1 on any ERROR, 0 otherwise. `/acf-setup` runs it as a new last step before its summary. It is a local command; the check-diff action does not run it.

| Check | Severity | Source of truth it consumes |
| --- | --- | --- |
| `registry.unrun_llm_rows(DIFF_CALL_SITES)` is non-empty and no file under the workflows directory names `acf-check-llm` | ERROR | D5's registry method |
| A workflow pins the check-diff action to a tag other than the installed `acf` distribution's version | WARN | `importlib.metadata.version("acf")` |
| The `.py` file an active host row's `detector` reference names (`<path>.py:<callable>`, parsed by `parse_host_detector_ref`, `plugins/arch-compliance/python/acf/registry.py:34-47`) contains the text `eslint`, `ruff`, `flake8` or `pylint` and the row declares no `hook` or `posttooluse` site: "may duplicate lint; give it an edit-time site or remove it" | WARN | the registry's host rows |

The workflows directory (`.github/workflows`) is declared in `acf.repo` as `WORKFLOWS_REL` and resolved through `RepoTree` (`## One owner for host paths`, `config/architecture/ARCHITECTURE.md:115-131`). Detector modules are read as text with `encoding="utf-8"` and never imported. Messages name no host (`## Prose names no host`); `plugins/arch-compliance/tests/test_adr_code_portability.py`'s scan extends to `acf/cli_doctor.py`.

This repository fixes its own instance in the same release: `soft.fail-loud` moves to `call_sites: [audit]` through `/acf-mandate`, since no workflow here runs `acf-check-llm`.

### D7. `/acf-setup` writes `adr.yml`

`/acf-setup` today has no `adr.yml` step (its checklist is `plugins/arch-compliance/skills/acf-setup/SKILL.md:14-28`). A new step 6d asks the user for `runs_dir`, `ledger_path` and `max_full_runs`, prints `2` for the last as a suggestion, not a default, and writes `config/architecture/adr.yml`.

## 4. Non-goals

- **Size of post-merge tracking documents.** `post-merge-housekeeping` prescribes the writes (`plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:297-299`, "Update them, with dates"; `:313-319`, each deferred item "gets **written into the durable tracking target**"). Their size is a separate change.
- **Reviewer count on a full run.** It stays at four.
- **Doctrine content.** `acf-doctor` does not judge whether a doctrine file is correct.

## 5. Release

`0.4.0`. Skill prose changes, so the plugin version bumps in every manifest `## Release discipline` lists (`config/architecture/ARCHITECTURE.md:306-309`), and the release is tagged. Upgrade note: a host adds `max_full_runs` to `adr.yml`; the gate, `post-merge-housekeeping` and `responding-to-adversarial-review` refuse until it does.

## 6. Tests

- `AdrHostConfig` refuses an `adr.yml` without `max_full_runs`, and its message names `/acf-setup`.
- `prior_runs`: response records are excluded; decision files are returned as decisions; `v10` sorts after `v9`.
- The dispatch rule: under the allowance runs full; at the allowance after BLOCKED asks the owner; after `owner_full_rerun` runs full once, then asks again on the next BLOCKED; after `owner_cleared` stops.
- `GateDecision` round-trips and rejects an unknown key; a ledger holding all three models loads line by line; the two reader snippets' filters skip it.
- D3: a payload with a restated citation on a load-bearing claim triggers one re-dispatch; the replacement replaces the first; a second restatement blocks.
- D4: a load-bearing REFUTED mandate claim yields one blocking reason; a BLOCKED run with no blocking finding prints the one-line summary first in both the roll-up and the run detail.
- D5: an active llm row at `ci` prints the notice; a site with only llm rows prints the notice, then refuses.
- D6: one fixture host per check, each firing exactly its check; a clean fixture prints nothing and exits 0; this repository exits 0 after the `soft.fail-loud` change.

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
