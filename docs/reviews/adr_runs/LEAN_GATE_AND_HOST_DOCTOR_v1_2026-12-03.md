# Adversarial design review — full detail

Spec: `docs/design/LEAN_GATE_AND_HOST_DOCTOR.md` @ `0c3dbecba9a18aa830559c73d905613fa33e36ed`
Kinds: defect, feature
Outcome: **BLOCKED**
Claims: 64 · Reviewers: 4 · Converged: 11

## Blocking reasons

- load-bearing claim C3 (premise) is REFUTED: The SKILL does say no model accepts a verification pass and that the header line is the record (SKILL.md:410-418). The claim that hm: recorded verification passes only in spec headers is false. hm:'s ledger holds 8 hand-written rows with outcome CLEARED_BY_VERIFICATION_PASS and route controller_verification_pass, in defiance of SKILL.md:416-417. The section 7 recipe then counts them as runs. The cy: owner clearances are hand-written _comment rows (:51, :55), as stated. The off-ledger exits are real, but the ledger does see some of them, as off-model rows that D3 never mentions retiring or migrating, and that the section 1 statistics silently include.
- load-bearing claim C8 (premise) is REFUTED: The first link holds: the v8 ledger row (commit 4cc054b4) has blocking=0 and important=0 for all four reviewers and outcome BLOCKED. The second link is false. The run detail, which SKILL.md:296-298 calls the record, has a '## Blocking reasons' section at :8 listing exactly the load-bearing REFUTED claims (C28, C55, C59) as the reasons. SKILL.md:345-348 already has the controller print claim-verdict counts because findings_by_lens_severity can show blocking 0 on a BLOCKED run. The record does say why. What it lacks is a one-line summary.
- load-bearing claim C9 (premise) is REFUTED: In the cited v12 record, C1 (premise) appears once (:10). C46 (mandate) and C60 (implementability) each appear twice (:11/:13, :12/:14). Duplication happens only because gate.py rule 1 (load-bearing) and rule 3 (mandate REFUTED) or rule 3b (implementability adverse) can fire for the same claim. Premise, root_cause and other families, and unanchored blocking findings, appear once. 'Every blocking reason is printed twice' overgeneralizes.
- load-bearing claim C16 (premise) is REFUTED: The plugin skill does prescribe the writes. Step 5 says to update every grep-hit tracking doc 'with dates' and its revision histories. Step 6 requires every deferred item to be written into the durable tracking target, or to STOP. Only the target is host-declared. hm: has no `## Post-merge` heading in its doctrine (AGENTS.md, GEMINI.md, config/architecture/ARCHITECTURE.md). Its 1.9 MB ARCHITECTURE_REVIEW_2026-07-30_REMEDIATION.md is driven by a host-local copy of post-merge-housekeeping that names that file and requires a priority-board row for every gap. cy:'s does come from its `## Post-merge` (ROADMAP.md 937 KB + FIX_ROADMAP.md 617 KB = 1.55 MB). The precondition 'no plugin skill prescribes writing those documents' does not hold.
- load-bearing claim C18 (premise) is REFUTED: The sentence 'Adversarial design-review efficacy ledger...' is the plugin's LEDGER_PREAMBLE. _append_json_line writes it as the first line of every new or empty host ledger, and tests pin its text. The hm: and cy: preambles are that constant verbatim. A host can edit its copy, but the plugin keeps writing the sentence into every new host, so it is not only host data.
- load-bearing claim C20 (root_cause) is REFUTED: The gate SKILL has no cap on run count, and SKILL.md:422-423 'any doubt is a mechanism revision' exists. But 'nowhere defines when to stop' is false. The companion skill the gate hands BLOCKED runs to has a '## 5. Stop conditions' section, including 'Harm refuted twice -> consider retiring the spec to a filed gap' and 'Stop editing; re-triage'. Its description triggers on 'a spec has been blocked more than twice'. The root cause should explain why those heuristic stop rules did not end the tails (they are author-side, unbounded and unrecorded), not assert that they are absent.
- load-bearing claim C21 (root_cause) is UNPROVEN: 'Will always find something new' and 'unbounded' are universal claims the data cannot establish. hm: specs did clear after re-runs (about 30 by LedgerRow outcome), and 4th-and-later runs carry only 16-18% of blocking findings. The growth link is also weak. Batch 80 stayed at 61 claims for v5-v9 and 64 for v10-v14 while still BLOCKED, so blocks continued without spec growth.
- load-bearing claim C26 (deletion) is REFUTED: The header-only verification-pass record has live dependents the spec does not list. The doctrine section the spec names as governing (`## Frozen ledger format`, ARCHITECTURE.md:268-270) states 'A verification pass writes no ledger record; the spec's header line is its record'. post-merge-housekeeping/reference.md:24-27 relies on a verification pass or override writing no row when resolving dispatch_commit_sha. AGENTS.md:15-19 also describes it. D3 contradicts that doctrine text, yet the spec claims to comply with it and lists no change to it. hm:'s 8 hand-written CLEARED_BY_VERIFICATION_PASS ledger rows are a further retired form that D3 does not address. No plugin code reads _comment rows; ledger.py:35-36 says nothing reads the ledger.
- load-bearing claim C28 (mandate) is REFUTED: The field-level half holds: LedgerRow and LedgerAmendment are unchanged (ledger.py:64-171). But the section the spec invokes also says 'A verification pass writes no ledger record; the spec's header line is its record' (ARCHITECTURE.md:268-269). D3 writes a 'verification_pass' decision into the ledger and 'retires ... the header-only verification-pass record' (spec:85). As the mandate stands, D3 violates it. The skill source does allow a new model through 'a spec and a gate run' ('Until a model exists', SKILL.md:417-420), and this spec is that vehicle. But it does not name amending ARCHITECTURE.md:268-269 or SKILL.md:410-420, so after merge the doctrine would contradict the shipped behaviour. The compatibility argument is also false: no reader exists. ledger.py:35-36 says 'Nothing in the pipeline reads the ledger, so no consumer needs to skip it', so 'readers already skip _comment rows' (spec:77) describes code that does not exist.
- load-bearing claim C30 (mandate) is UNPROVEN: The doctrine records the check-diff action's inputs as 'outside the rule too, being action inputs and not host declarations a gate reads', and lists each with its default (ARCHITECTURE.md:244-248). That sentence records defaults that are exempt from the rule. It is not a list of required inputs, so a 'must be set' input does not simply go 'with them' without rewording it. The design also does not say how 'must be set' is enforced. GitHub does not enforce `required` on composite-action inputs, and this action checks its inputs in a shell step: trusted-checkout is case-checked at action.yml:62-73. The spec names neither such a check nor the three existing `uses: ./.github/actions/check-diff` call sites in .github/workflows/ci.yml:62,76,90 that would have to set the input.
- load-bearing claim C35 (shape_fit) is REFUTED: The half 'no existing model can express a verification pass' holds (SKILL.md:410-417: LedgerRow's outcome Literal and required dispatch measurements reject it; LedgerAmendment carries no outcome). But GateDecision partially duplicates LedgerAmendment's responsibility: a post-hoc record appended to the same file, keyed by spec_path+commit_sha, that changes how a prior run is read (owner_cleared/delta_resolved effectively supersede a BLOCKED run's outcome). The ledger preamble written into every host's file (ledger.py:44-47) defines the read rule as 'a reader takes the LAST such row' for a spec_path+commit_sha, with no kind discriminator; a GateDecision whose commit_sha equals the run's commit falls into that supersession namespace. The spec adds a second supersession semantics (after_run_commit_sha, kind) beside the existing one without reconciling them, and also keeps minting the spec header line (D2), so GateDecision is not 'the only record' for those exits.
- load-bearing claim C36 (shape_fit) is REFUTED: The procedural correspondence holds: AGENTS.md:22-25 states the interim rule (after a second BLOCKED, refuter + sweeper on the changed sections, then the owner clears or names a reason for one more full run), explicitly until this spec ships it. But 'reuses the existing refuter and sweeper reviewers' forks them: the existing prompts take a claim subset and adjudicate claims blind (refuter.md:11-15), the field list handed to reviewers is exhaustive and prior-run information is 'archaeology' (SKILL.md:201-204, :396-397), and their output contract (claim_verdicts/unanchored_findings) cannot return DELTA_RESOLVED/DELTA_BLOCKED. D2 hands them the previous run's blocking reasons and a diff, and asks a different question, with no parser or classifier named. D2 also overlaps the existing verification pass (SKILL.md:394-420), another non-full exit that confirms prior blocking reasons are resolved, and it is the 'delta-only re-run' lane that ledger.py:106-113 says may be proposed only after refuted_carryover stays 0 across ~15-20 re-runs, a precondition the spec does not name.
- load-bearing claim C37 (shape_fit) is REFUTED: Searched each D7 check by behaviour. (a) 'review.yml baseline older than baseline_max_age_days' is the same check acf.review.rollup.staleness already performs and prints in /architecture-review's roll-up (rollup.py:45-58, consumed at :139-151): IDENTICAL. (b) '.acf/enabled and no active Tier-1 row at hook/posttooluse' is the same predicate as check-diff's 'selects no active ast or guard mandate' refusal (cli_check_diff.py:94-100), applied to HOOK_CALL_SITES; acf-setup Step 8 explicitly says 'The gate's own check decides; do not restate it by reading the YAML' (SKILL.md:229). (c) 'active llm row at ci/precommit not run' is also implemented by D6 in this same spec, so after landing it has two owners. The pin check and the doctrine checks are ADJACENT to scripts/check_installed_skills.py (installed-copy byte check) and do not duplicate it.
- load-bearing claim C39 (shape_fit) is REFUTED: The claim says acf-check-llm takes `--call-site`. It does not: its argparse declares only --diff-file, --mandates, --provider, --model, --json (cli_check_llm.py:17-47), so the D6 notice text 'run acf-check-llm --call-site <site>' names an invocation that exits 2 with a usage error. run_judge selects every llm mandate regardless of call site (judge.py:214), so no call-site selection exists to point to. Placing the notice in acf-check-diff (cli_check_diff.py:94-100 site selection) is otherwise the right home.
- load-bearing claim C42 (sweep) is REFUTED: In Cayenne the canonical file named by ARCHITECTURE.md is `.clinerules` ('the canonical mandates', cy ARCHITECTURE.md:7-8), with mirrors in Gemini.md and .cursor/rules/cayenne-mandates.mdc. The defect in section 1 is that the canonical file states RLS wrongly. D7's doctrine check explicitly exempts 'the file ARCHITECTURE.md names as canonical' and flags mirrors only by size (>4 KB), so the wrong RLS statement is not caught by any D7 check. Separately, the stale-pin check can fire only on a local run: via the action's `doctor:` input, the doctor runs from the plugin the action installs from its own pinned files (action.yml:96-100), so installed version == pin always, and a host pinned to an old tag (cy pins v0.3.4) has no `doctor:` input at all. The un-run llm row and lint-duplicating rows are covered by D7 checks 2 and 3.
- load-bearing claim C44 (mechanism_justification) is REFUTED: max_spec_bytes counts the author's own artifact and is genuine producer-side fail-loud. max_claims is not: the count of load-bearing claims is produced by the controller's extraction (extraction.md:60, a judgment of whether the mechanism changes if the claim is false; SKILL.md:158, step 3). So the refusal is aimed at the author but keyed on a number the controller chooses and can move by downgrading flags. The two refusals also disagree on this spec: it is 11,597 bytes, under the suggested 30000, yet this gate run extracted at least 64 load-bearing claims (this hardening subset alone is C43-C64, all load_bearing). The suggested max_claims 30 would therefore refuse the spec that proposes it. The spec gives no written reason for refusing rather than warning on max_claims.
- load-bearing claim C45 (mechanism_justification) is UNPROVEN: The spec justifies the cap against further full runs (section 2 item 1). It gives no written reason for a two-reviewer delta review over the existing controller verification pass, which it otherwise folds into GateDecision. Its delta reviewers receive the previous run's blocking reasons, which departs from the gate's own blindness rule ('reviewers must be blind to prior verdicts or they anchor', SKILL.md:396-397) without saying why that is acceptable here. Also, the owner decision is mandatory whatever the DELTA outcome (spec :73), so the delta review's outcome changes no path, and the spec does not justify paying for it. AGENTS.md:22 already runs this as a prose interim rule, which shows the shape works but not that it is needed over the verification pass.
- load-bearing claim C47 (mechanism_justification) is UNPROVEN: The prompts already carry the rule (reviewers/hardening.md:131, and the same text in refuter.md:34, compliance.md:33 and sweeper.md:68), and the slip still recurs in cy. That supports 'prompt hardening alone failed'. But the spec's only reason, 'a reviewer's slip, not a defect of the design', argues for not blocking. It does not argue against treating the restatement as non-blocking, or against folding the check into the existing single re-dispatch path. Today parse_reviewer_payload (parser.py:40) does not receive claims. If it did, a restated citation would become a contract violation, and the existing 're-dispatch once' rule (SKILL.md:232-235) would handle it with no second retry mechanism. Neither alternative is rejected in writing.
- load-bearing claim C56 (implementability) is UNPROVEN: The contract allows only fresh dispatches. Payloads are dispatch return values, and a running reviewer is never sent a follow-up (SKILL.md:218-220). So 'the same reviewer' can only mean a fresh agent with the same role prompt, as the contract-violation re-dispatch does (:235). The spec does not say this. Merging the answer back is also undefined. A one-claim re-dispatch must still return a full payload (silence check at contract.py:261; HardeningPayload requires mechanism_traces). Appending it to run.payloads changes len(run.payloads), which is the header's reviewer count (SKILL.md:379) and the detail's 'Reviewers:' (run_detail.py:88). Verdicts are keyed last-wins (gate.py:134), and the new payload's unanchored findings re-enter rule 5. The hook for re-asking exists, but the seam for folding the answer back in does not.
- load-bearing claim C57 (implementability) is REFUTED: write_run_detail(run, result, path) (run_detail.py:179) has no previous-run input. Earlier runs survive only as markdown detail files, and nothing in acf/adr parses them (grep for read_text, Outcome: and parse in acf/adr finds only writers). Claim IDs are renumbered on every run ('extraction renumbers per run', SKILL.md:181). So 'verdicts that changed since the previous run' has no identity key in code. The only cross-run link is the controller-judged revision_disposition, which records carried or delta, not a prior verdict.
- load-bearing claim C61 (implementability) is UNPROVEN: No declared field names a canonical doctrine file. This repository's ARCHITECTURE.md names none; its only 'canonical' hit (:342) is about implementations. The hosts name one in free prose with differing wording: hm :5 '`GEMINI.md` - the canonical mandates', cy :7 '`.clinerules` - the canonical mandates. ... mirrors'. The acf-setup skill and profiles carry no such convention. acf-doctor would have to scrape prose, and on a host that names no file the check cannot tell the canonical file from a mirror. The spec names no declaration to read.
- load-bearing claim C63 (implementability) is UNPROVEN: The /acf-setup checklist (SKILL.md:14-29) has no adr.yml step; grep finds no 'adr' anywhere in the skill. Step 8 only prints the CI snippet (:225), and nothing writes a workflow. So 'writes both on a new host' assumes two behaviours that do not exist. Setup would need a new step to write adr.yml, including runs_dir and ledger_path, and a step to write or edit the workflow, or else the spec should say it prints them. Adding acf-doctor as the last step is trivially possible in prose. The spec names none of these as new steps.
- mandate claim C28 is REFUTED: The field-level half holds: LedgerRow and LedgerAmendment are unchanged (ledger.py:64-171). But the section the spec invokes also says 'A verification pass writes no ledger record; the spec's header line is its record' (ARCHITECTURE.md:268-269). D3 writes a 'verification_pass' decision into the ledger and 'retires ... the header-only verification-pass record' (spec:85). As the mandate stands, D3 violates it. The skill source does allow a new model through 'a spec and a gate run' ('Until a model exists', SKILL.md:417-420), and this spec is that vehicle. But it does not name amending ARCHITECTURE.md:268-269 or SKILL.md:410-420, so after merge the doctrine would contradict the shipped behaviour. The compatibility argument is also false: no reader exists. ledger.py:35-36 says 'Nothing in the pipeline reads the ledger, so no consumer needs to skip it', so 'readers already skip _comment rows' (spec:77) describes code that does not exist.
- implementability claim C56 is UNPROVEN: The contract allows only fresh dispatches. Payloads are dispatch return values, and a running reviewer is never sent a follow-up (SKILL.md:218-220). So 'the same reviewer' can only mean a fresh agent with the same role prompt, as the contract-violation re-dispatch does (:235). The spec does not say this. Merging the answer back is also undefined. A one-claim re-dispatch must still return a full payload (silence check at contract.py:261; HardeningPayload requires mechanism_traces). Appending it to run.payloads changes len(run.payloads), which is the header's reviewer count (SKILL.md:379) and the detail's 'Reviewers:' (run_detail.py:88). Verdicts are keyed last-wins (gate.py:134), and the new payload's unanchored findings re-enter rule 5. The hook for re-asking exists, but the seam for folding the answer back in does not.
- implementability claim C57 is REFUTED: write_run_detail(run, result, path) (run_detail.py:179) has no previous-run input. Earlier runs survive only as markdown detail files, and nothing in acf/adr parses them (grep for read_text, Outcome: and parse in acf/adr finds only writers). Claim IDs are renumbered on every run ('extraction renumbers per run', SKILL.md:181). So 'verdicts that changed since the previous run' has no identity key in code. The only cross-run link is the controller-judged revision_disposition, which records carried or delta, not a prior verdict.
- implementability claim C61 is UNPROVEN: No declared field names a canonical doctrine file. This repository's ARCHITECTURE.md names none; its only 'canonical' hit (:342) is about implementations. The hosts name one in free prose with differing wording: hm :5 '`GEMINI.md` - the canonical mandates', cy :7 '`.clinerules` - the canonical mandates. ... mirrors'. The acf-setup skill and profiles carry no such convention. acf-doctor would have to scrape prose, and on a host that names no file the check cannot tell the canonical file from a mirror. The spec names no declaration to read.
- implementability claim C63 is UNPROVEN: The /acf-setup checklist (SKILL.md:14-29) has no adr.yml step; grep finds no 'adr' anywhere in the skill. Step 8 only prints the CI snippet (:225), and nothing writes a workflow. So 'writes both on a new host' assumes two behaviours that do not exist. Setup would need a new step to write adr.yml, including runs_dir and ledger_path, and a step to write or edit the workflow, or else the spec should say it prints them. Adding acf-doctor as the last step is trivially possible in prose. The spec names none of these as new steps.
- [compliance] D1's dispatch rule (count of full runs at max_full_runs and last run BLOCKED → run D2) never reads GateDecision, so the owner's 'one more full run' decision from D2 cannot execute: the next invocation meets the same condition and runs the delta review again. This contradicts D2 and the §6 test 'at the limit after an owner's full-rerun decision runs full once'. (docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:67)
- [hardening] D1's dispatch rule counts only full-run rows and routes to the delta review whenever count >= max_full_runs and the last run was BLOCKED. It never reads GateDecision rows, so after an owner_full_rerun decision it runs D2 again instead of the owner's full run. This contradicts D2's 'one more full run' option and the section 6 test 'at the limit after an owner's full-rerun decision runs full once'. (docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:67)

## Absorptions

- SUBSUMED: 'D1 max_full_runs / max_spec_bytes / max_claims fields' shares responsibility 'declare host values for the gate' with plugins/arch-compliance/python/acf/adr/host.py:19-25 — Extend AdrHostConfig in place (as proposed); update its docstring/module contract from 'storage locations the gate cannot derive' to include policy limits, and state that post-merge-housekeeping and responding-to-adversarial-review also refuse until the fields are present.
- PARTIAL_OVERLAP: 'D1 controller count of full runs per spec from the ledger' shares responsibility "determine a spec's prior-run history before dispatch" with plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:128-131 — R = 'prior runs of this spec'. Step 2b-ii derives it from run details under runs_dir, step 11 from header lines, D1 from the ledger. Extract one package function (e.g. acf.adr.prior_runs(repo, cfg, spec_path)) returning the ordered run history from one source (run details, which 2b-ii already treats as authoritative and which are committed), and have 2b-ii, the step-11 version fallback and the D1 limit all consume it.
- PARTIAL_OVERLAP: 'D3 GateDecision' shares responsibility 'append a post-hoc record that changes how a prior run is read, keyed by spec_path+commit_sha' with plugins/arch-compliance/python/acf/adr/ledger.py:132-166 — R = superseding records in the append-only ledger. Make the ledger a discriminated union (LedgerRow | LedgerAmendment | GateDecision) with one written supersession rule that names kind, update LEDGER_PREAMBLE's 'LAST such row' sentence accordingly, and have GateDecision reuse _validate_iso_date and _append_json_line.
- PARTIAL_OVERLAP: 'D2 delta review' shares responsibility "confirm a prior run's blocking reasons are resolved without a full blind dispatch" with plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:394-420 — R = resolution check of the previous run's blocking reasons. The verification pass (controller, precision-class) and the delta review (two reviewers, after the limit) should be two executors of one named 'resolution check' step with one record (GateDecision), selected by revision class and run count; state which reviewer prompt/output contract the delta reviewers use, since refuter.md/sweeper.md are claim-adjudication contracts.
- BOUNDARY_CUT: 'D2 delta review' shares responsibility 're-review only what changed since the last reviewed version' with plugins/arch-compliance/python/acf/adr/ledger.py:106-115 — refuted_carryover/refuted_delta exist to price exactly this lane and gate its adoption. Either cite the measured refuted_carryover series from host ledgers as meeting the stated precondition, or state that the owner overrides it and retire the comment's contract.
- IDENTICAL: 'D7 baseline-age check' shares responsibility 'warn when the review baseline is older than baseline_max_age_days' with plugins/arch-compliance/python/acf/review/rollup.py:45-58 — Delete the D7 row or have acf-doctor call acf.review.rollup.staleness and print its warnings; do not re-implement the age comparison.
- PARTIAL_OVERLAP: "D7 '.acf/enabled and no Tier-1 hook row' check" shares responsibility 'decide whether a call site selects any active row' with plugins/arch-compliance/python/acf/cli_check_diff.py:94-100 — R = 'site set selects no active ast/guard row'. Extract a MandateRegistry method (e.g. registry.selects_rows(sites)) that check-diff's refusal and the doctor's hook check both call, with HOOK_CALL_SITES vs DIFF sites as the only difference.
- PARTIAL_OVERLAP: 'D7 un-run llm row check' shares responsibility 'detect an active llm row at a diff call site that acf-check-diff does not run' with plugins/arch-compliance/python/acf/cli_check_diff.py:94-96 — R shared with D6 (same spec). One registry query (active llm rows at the given sites) consumed by the D6 notice and the D7 check; D7 adds only the workflow scan.
- PARTIAL_OVERLAP: 'D5 run-detail summary' shares responsibility "render a run's outcome and blocking reasons as a summary" with plugins/arch-compliance/python/acf/adr/rollup.py:46-95 — R = run summary (outcome, one-line reason, deduplicated blocking reasons). Extract one summary renderer used by format_rollup and the head of render_run_detail, and dedupe in classify_outcome (gate.py rules 1 vs 3/3b) rather than in one renderer.
- PARTIAL_OVERLAP: "D5 'verdicts that changed since the previous run'" shares responsibility "compare this run's claims against the previous run detail" with plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:179-187 — R = cross-run claim matching against the most recent run detail. revision_disposition already matches claims (carried/delta); the verdict-change summary should reuse that matching rather than a second claim-identity rule.
- BOUNDARY_CUT: 'D7 AGENTS.md gate-rule check' shares responsibility "locate the host's rule for when the gate is required" with plugins/arch-compliance/skills/acf-setup/SKILL.md:180 — acf-setup Step 6c and host.py:3-6 make ARCHITECTURE.md (and the files it points to) the owner of gate rules, with AGENTS.md as a pointer. Check the doctrine document, not AGENTS.md, or redraw Step 6c.
- mechanism 'D1 max_claims pre-dispatch refusal' sits at rung 3 when rung 2 applies, with no written justification
- mechanism 'D5 summary-first run detail listing each blocking reason once' sits at rung 5 when rung 2 applies, with no written justification

## Converged findings

- [2 reviewers: compliance, hardening] D1's dispatch rule never reads GateDecision, so after an owner_full_rerun decision it routes to the delta review again; the owner's 'one more full run' and the section 6 test cannot be met.
  - evidence: `docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:67`
- [2 reviewers: hardening, sweeper] D6's notice names `acf-check-llm --call-site <site>`, a flag acf-check-llm does not have; the judge has no call-site selection.
  - evidence: `plugins/arch-compliance/python/acf/cli_check_llm.py:17-47`
  - evidence: `plugins/arch-compliance/python/acf/judge.py:214`
- [3 reviewers: hardening, refuter, sweeper] D7's review.yml baseline-age check re-implements acf.review.rollup.staleness, which /architecture-review already runs.
  - evidence: `plugins/arch-compliance/python/acf/review/rollup.py:45-58`
- [2 reviewers: compliance, sweeper] D1 makes the ledger a control input, contradicting ledger.py's documented contract that it is a measurement instrument nothing in the pipeline reads; dedupe of superseding rows is unstated.
  - evidence: `plugins/arch-compliance/python/acf/adr/ledger.py:3-6`
- [2 reviewers: compliance, refuter] D3 contradicts `## Frozen ledger format`'s 'A verification pass writes no ledger record; the spec's header line is its record', and the header-only record has live dependents (post-merge-housekeeping reference, AGENTS.md) the spec does not amend; 'readers already skip _comment rows' describes no existing reader.
  - evidence: `config/architecture/ARCHITECTURE.md:266-270`
  - evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/reference.md:24-27`
  - evidence: `plugins/arch-compliance/python/acf/adr/ledger.py:35-36`
- [2 reviewers: hardening, sweeper] Duplicate blocking reasons are produced by classify_outcome (rule 1 plus rule 3/3b for one claim); D5 dedupes only in the run-detail writer, leaving format_rollup and the producer unchanged.
  - evidence: `plugins/arch-compliance/python/acf/adr/gate.py:157-225`
- [3 reviewers: compliance, hardening, sweeper] /acf-setup has no adr.yml step and writes no workflow today; section 5's '/acf-setup writes both' and D1's 'naming /acf-setup' are unlisted change surface.
  - evidence: `plugins/arch-compliance/skills/acf-setup/SKILL.md:225`
  - evidence: `plugins/arch-compliance/python/acf/loader.py:74-77`
- [2 reviewers: compliance, hardening] Making the D1 fields required in AdrHostConfig makes post-merge-housekeeping and responding-to-adversarial-review refuse un-upgraded hosts too, and the shared loader message names no /acf-setup remedy.
  - evidence: `plugins/arch-compliance/python/acf/loader.py:74-77`
  - evidence: `plugins/arch-compliance/python/acf/adr/host.py:19-25`
- [2 reviewers: hardening, refuter] check-diff's existing refusal when a site selects no ast/guard row fires before any D6 notice, so a site with only llm rows exits 1; the notice ordering is unstated.
  - evidence: `plugins/arch-compliance/python/acf/cli_check_diff.py:94-100`
- [2 reviewers: compliance, sweeper] D6's notice and D7's un-run-llm-row check decide the same predicate; one registry query should feed both.
  - evidence: `plugins/arch-compliance/python/acf/cli_check_diff.py:94-100`
  - evidence: `config/architecture/ARCHITECTURE.md:408-410`
- [2 reviewers: hardening, sweeper] D2's delta review hands reviewers the previous blocking reasons against the gate's blindness rule and overlaps the controller verification pass, with no written reason for either.
  - evidence: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:394-420`

## refuter

### Claim verdicts

#### C1 — REFUTED
- evidence: `hm:docs/reviews/adversarial_design_ledger.jsonl:61; hm:docs/reviews/adversarial_design_ledger.jsonl:80 (two of 8 hand-written CLEARED_BY_VERIFICATION_PASS rows, also at :86,:101,:105,:140,:178,:252); git show 34799bfd vs e6a42781 in the HistoricMansionsV3 history`
- reasoning: Running the section 7 recipe on the cited snapshot (e6a42781) gives 468 runs on 145 specs, 287.1M tokens and 37 specs ever cleared, not 466/144/286M/36. Those stated figures come from 34799bfd, the commit before the snapshot. The recipe also counts hm:'s 8 hand-written CLEARED_BY_VERIFICATION_PASS ledger rows as runs and as clearances. Counting only LedgerRow outcomes (BLOCKED/CLEARED/CLEARED_WITH_ABSORPTIONS) gives 461 runs, 93.3% BLOCKED and 30-31 specs the gate actually cleared. So the row 'Specs the gate ever cleared: 36' counts verification passes as gate clearances. These figures do match: 6 cleared on first run, 28% of tokens and 18% of blocking findings on 4th-and-later runs.

#### C2 — SURVIVED
- evidence: `cy:docs/reviews/adversarial_design_ledger.jsonl:24 (example BLOCKED row); recipe run over cy:docs/reviews/adversarial_design_ledger.jsonl`
- reasoning: I ran the recipe on the cy: snapshot. It gives 70 deduplicated runs on 14 specs, 56.6M tokens, 95.7% BLOCKED, 0 specs cleared on first run, 3 ever cleared, 50.1% of tokens and 16.0% of blocking findings on 4th-and-later runs. These match the spec after rounding. Run dates span 2026-11-19 to 2026-11-29.

#### C3 — REFUTED
- evidence: `hm:docs/reviews/adversarial_design_ledger.jsonl:61; hm:docs/reviews/adversarial_design_ledger.jsonl:86; plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:410-418; cy:docs/reviews/adversarial_design_ledger.jsonl:51; cy:docs/reviews/adversarial_design_ledger.jsonl:55`
- reasoning: The SKILL does say no model accepts a verification pass and that the header line is the record (SKILL.md:410-418). The claim that hm: recorded verification passes only in spec headers is false. hm:'s ledger holds 8 hand-written rows with outcome CLEARED_BY_VERIFICATION_PASS and route controller_verification_pass, in defiance of SKILL.md:416-417. The section 7 recipe then counts them as runs. The cy: owner clearances are hand-written _comment rows (:51, :55), as stated. The off-ledger exits are real, but the ledger does see some of them, as off-model rows that D3 never mentions retiring or migrating, and that the section 1 statistics silently include.

#### C4 — UNPROVEN
- evidence: `grep of '^**Adversarial review:**.*verification pass' over hm snapshot: 82 files in hm:docs/design, 2 in hm:docs/plans; cy:docs/superpowers/specs/2026-11-25-friends-design.md:5; cy:docs/reviews/adversarial_design_ledger.jsonl:51`
- reasoning: The spec gives no method for either count. My header grep finds 82 hm: design specs with a verification-pass header line, not 80, and 73 of them say user-approved. In cy: I found owner clearances or approvals without a further full run for batch 80, shopping-recipe-list, multi-timer-kitchen and friends, plus a possible fifth (measure-facts v13). Five is plausible, but I could not reproduce either figure exactly.

#### C5 — SURVIVED
- evidence: `hm:AGENTS.md:45; monthly computation over hm:docs/reviews/adversarial_design_ledger.jsonl at 34799bfd`
- reasoning: With the recipe's counting, the monthly cleared share is Aug 12.5%, Sep 1.5%, Oct 3.6%, Nov 10.2%: no downward trend in the block rate, roughly 2-13%. Excluding the hand-written verification-pass rows, September is 0%. The authoring rule exists at hm:AGENTS.md:45. Per git log -S, its content first appeared on 2026-08-24 (1ac5ddc1) and moved to AGENTS.md on 2026-12-02, so it predates the September-November months.

#### C6 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/adr/gate.py:108-115; plugins/arch-compliance/python/acf/adr/gate.py:167-173; plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:429-432`
- reasoning: _is_uncorroborated_citation_copy fires when the set of file:line tokens in the evidence equals the claim's spec_citation token. classify_outcome then adds a blocking reason for load-bearing claims ('treated as UNPROVEN'). The rule cannot fire when spec_citation is None.

#### C7 — SURVIVED
- evidence: `cy:docs/reviews/adr_runs/2026-11-22-batch-80-planning-3-working-list-design_v12_2026-11-22.md:10; grep of 'merely restates the spec's own' in Blocking reasons across cy:docs/reviews/adr_runs/*`
- reasoning: Counting that phrase inside the '## Blocking reasons' sections of all 86 cy: run details gives 20 reasons in 11 runs (batch-80 v9 alone has 8).

#### C8 — REFUTED
- evidence: `cy:docs/reviews/adversarial_design_ledger.jsonl:24; cy:docs/reviews/adr_runs/2026-11-22-batch-80-planning-3-working-list-design_v8_2026-11-22.md:8; plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:345-348`
- reasoning: The first link holds: the v8 ledger row (commit 4cc054b4) has blocking=0 and important=0 for all four reviewers and outcome BLOCKED. The second link is false. The run detail, which SKILL.md:296-298 calls the record, has a '## Blocking reasons' section at :8 listing exactly the load-bearing REFUTED claims (C28, C55, C59) as the reasons. SKILL.md:345-348 already has the controller print claim-verdict counts because findings_by_lens_severity can show blocking 0 on a BLOCKED run. The record does say why. What it lacks is a one-line summary.

#### C9 — REFUTED
- evidence: `cy:docs/reviews/adr_runs/2026-11-22-batch-80-planning-3-working-list-design_v12_2026-11-22.md:10-14; plugins/arch-compliance/python/acf/adr/gate.py:157-178; plugins/arch-compliance/python/acf/adr/gate.py:199-225`
- reasoning: In the cited v12 record, C1 (premise) appears once (:10). C46 (mandate) and C60 (implementability) each appear twice (:11/:13, :12/:14). Duplication happens only because gate.py rule 1 (load-bearing) and rule 3 (mandate REFUTED) or rule 3b (implementability adverse) can fire for the same claim. Premise, root_cause and other families, and unanchored blocking findings, appear once. 'Every blocking reason is printed twice' overgeneralizes.

#### C10 — REFUTED
- evidence: `size scan of hm:docs/reviews/adr_runs/*.md and cy:docs/reviews/adr_runs/*.md (non-response); du -sb hm:docs/reviews = 47142846; cy:docs/reviews/adr_runs/2026-11-22-batch-80-planning-3-working-list-design_v12_2026-11-22.md:1 (91.9 KB)`
- reasoning: hm:docs/reviews is 47.1 MB (true). But run records are not '60 to 93 KB each'. hm: has 459 records from 0.9 KB to 263 KB (median 80 KB, p90 132 KB). cy: has 86 records from 4.5 KB to 116 KB (median 56 KB). The range describes some batch-80 records, not the population.

#### C11 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_check_diff.py:94-100; plugins/arch-compliance/python/acf/cli_check_diff.py:124-231; plugins/arch-compliance/python/acf/detectors/host.py:191; plugins/arch-compliance/python/acf/detectors/host.py:220`
- reasoning: check-diff's precondition selects only detection ast or guard rows. Host rows are pulled by host_rows(detection='ast') and host_rows(detection='guard'). Built-ins are selected by detector id. Nothing in cli_check_diff references llm; the llm judge is the separate cli_check_llm.py.

#### C12 — SURVIVED
- evidence: `cy:config/architecture/mandates.yml:47-56; cy:.github/workflows/arch-compliance.yml:18; plugins/arch-compliance/python/acf/registry.py:66`
- reasoning: soft.react-boundaries is detection: llm, call_sites: [ci, audit], status partial. registry.py:66 counts any status other than unenforced as active. The only cy: workflow runs check-diff. `git log --all -S check-llm -- .github` and `-S check_llm` in the Cayenne history return nothing, and no file in the snapshot outside docs references check-llm or cli_check_llm.

#### C13 — UNPROVEN
- evidence: `cy:config/architecture/mandates.yml:95; cy:config/architecture/mandates.yml:153-248; cy:config/architecture/detectors/eslint_rules.py:44-72`
- reasoning: Verified: seven host rows point at eslint_rules.py, which runs eslint in a subprocess, and all of them declare only ci/precommit/audit, with no hook or posttooluse. I could not verify '158 CI runs, caught nothing lint missed' offline. Also unchecked is whether `npm run lint` enforces these same rules on every file. The workflow comment at cy:.github/workflows/arch-compliance.yml:5-6 mentions 'the three host guard rows', which is inconsistent with seven.

#### C14 — SURVIVED
- evidence: `cy:.github/workflows/arch-compliance.yml:18; plugins/arch-compliance/.claude-plugin/plugin.json:3`
- reasoning: cy: pins check-diff@v0.3.4. The plugin manifest version is 0.3.8.

#### C15 — SURVIVED
- evidence: `cy:config/architecture/ARCHITECTURE.md:7; cy:.clinerules:74; cy:Gemini.md:21; cy:supabase/migrations/20261002184147_shopping_households.sql:45`
- reasoning: ARCHITECTURE.md names .clinerules as canonical. .clinerules says the RLS pattern on every table is auth.uid() = user_id. Migrations use household_id = my_household() policies (9 occurrences) and sender/recipient policies, so the canonical statement is wrong. The same text is mirrored in Gemini.md and .cursor/rules/cayenne-mandates.mdc: two more files.

#### C16 — REFUTED
- evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:297-299; plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:313-319; hm:.claude/skills/post-merge-housekeeping/SKILL.md:277-289; cy:config/architecture/ARCHITECTURE.md:244-249`
- reasoning: The plugin skill does prescribe the writes. Step 5 says to update every grep-hit tracking doc 'with dates' and its revision histories. Step 6 requires every deferred item to be written into the durable tracking target, or to STOP. Only the target is host-declared. hm: has no `## Post-merge` heading in its doctrine (AGENTS.md, GEMINI.md, config/architecture/ARCHITECTURE.md). Its 1.9 MB ARCHITECTURE_REVIEW_2026-07-30_REMEDIATION.md is driven by a host-local copy of post-merge-housekeeping that names that file and requires a priority-board row for every gap. cy:'s does come from its `## Post-merge` (ROADMAP.md 937 KB + FIX_ROADMAP.md 617 KB = 1.55 MB). The precondition 'no plugin skill prescribes writing those documents' does not hold.

#### C17 — REFUTED
- evidence: `hm:docs/reviews/adversarial_design_ledger.jsonl:31; grep -E '"escapes": ?[1-9]' over hm:docs/reviews/adversarial_design_ledger.jsonl = 71 lines`
- reasoning: hm: has 71 LedgerAmendment rows with non-zero escapes, covering 69 distinct runs by the ledger's own last-record-wins rule (escapes values 1-5). Only the original outcome rows have escapes=0. The cy: figure (2 of 79 non-comment rows) counts amendments; the hm: figure does not, so the two methods are inconsistent. holdout=0 in both hosts is true. Not load-bearing, but the stated reason for this non-goal ('nothing measures escapes') is false for hm:.

#### C18 — REFUTED
- evidence: `plugins/arch-compliance/python/acf/adr/ledger.py:38-49; plugins/arch-compliance/python/acf/adr/ledger.py:206-212; plugins/arch-compliance/tests/test_adr_ledger.py:184-195; hm:docs/reviews/adversarial_design_ledger.jsonl:1`
- reasoning: The sentence 'Adversarial design-review efficacy ledger...' is the plugin's LEDGER_PREAMBLE. _append_json_line writes it as the first line of every new or empty host ledger, and tests pin its text. The hm: and cy: preambles are that constant verbatim. A host can edit its copy, but the plugin keeps writing the sentence into every new host, so it is not only host data.

#### C19 — REFUTED
- evidence: `hm:docs/reviews/adversarial_design_ledger.jsonl:61 (row with outcome but no findings_by_lens_severity); plugins/arch-compliance/python/acf/adr/ledger.py:132-166`
- reasoning: The recipe fails on hm:. Its blocking sum raises KeyError on the 8 hand-written verification-pass rows, which carry outcome and spec_path but no findings_by_lens_severity. Those rows have no commit_sha, so they collapse under the (spec_path, None) key and still count as runs and clearances. On the cited snapshot e6a42781 it gives 468/145/37, not the section 1 numbers, which reproduce only at 34799bfd. The paths and field names are otherwise right.

#### C20 — REFUTED
- evidence: `plugins/arch-compliance/skills/responding-to-adversarial-review/SKILL.md:208-217; plugins/arch-compliance/skills/responding-to-adversarial-review/SKILL.md:3; plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:394-423`
- reasoning: The gate SKILL has no cap on run count, and SKILL.md:422-423 'any doubt is a mechanism revision' exists. But 'nowhere defines when to stop' is false. The companion skill the gate hands BLOCKED runs to has a '## 5. Stop conditions' section, including 'Harm refuted twice -> consider retiring the spec to a filed gap' and 'Stop editing; re-triage'. Its description triggers on 'a spec has been blocked more than twice'. The root cause should explain why those heuristic stop rules did not end the tails (they are author-side, unbounded and unrecorded), not assert that they are absent.

#### C21 — UNPROVEN
- evidence: `cy:docs/reviews/adr_runs/2026-11-22-batch-80-planning-3-working-list-design_v5_2026-11-22.md:6; cy:docs/reviews/adr_runs/2026-11-22-batch-80-planning-3-working-list-design_v14_2026-11-22.md:6`
- reasoning: 'Will always find something new' and 'unbounded' are universal claims the data cannot establish. hm: specs did clear after re-runs (about 30 by LedgerRow outcome), and 4th-and-later runs carry only 16-18% of blocking findings. The growth link is also weak. Batch 80 stayed at 61 claims for v5-v9 and 64 for v10-v14 while still BLOCKED, so blocks continued without spec growth.

#### C22 — SURVIVED
- evidence: `cy:docs/reviews/adr_runs/2026-11-22-batch-80-planning-3-working-list-design_v2_2026-11-22.md:6; cy:docs/reviews/adr_runs/2026-11-22-batch-80-planning-3-working-list-design_v14_2026-11-22.md:6`
- reasoning: The 'Claims:' header is 47 at v2 and 64 at v10-v14.

#### C23 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/adr/gate.py:87-115; plugins/arch-compliance/python/acf/adr/gate.py:167-173; plugins/arch-compliance/python/acf/adr/gate.py:288-289`
- reasoning: A SURVIVED verdict whose only token is the claim's citation becomes a blocking reason, identical in effect to an adverse verdict. Any blocking reason yields BLOCKED. Calling the reviewer's slip a design defect is an interpretation, but the mechanism is as described.

#### C24 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/adr/ledger.py:64-129; plugins/arch-compliance/python/acf/adr/ledger.py:132-171; plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:410-418`
- reasoning: Only LedgerRow (outcome Literal BLOCKED/CLEARED_WITH_ABSORPTIONS/CLEARED, tokens>0) and LedgerAmendment (no outcome) exist, both extra=forbid, so no model can express a verification pass or owner clearance. The hosts work around this with off-model rows: 8 hm: verification-pass rows and cy: _comment rows. These are invisible to the models but not absent from the file.

#### C25 — SURVIVED
- evidence: `pyproject.toml:19-22; plugins/arch-compliance/skills/acf-setup/SKILL.md:299-314; plugins/arch-compliance/python/acf/cli_check_diff.py:94-100`
- reasoning: The CLIs are acf-allow, acf-approval-status, acf-check-diff and acf-check-llm, each covering one slice. acf-setup's Step 9 is a one-time smoke run of check-diff. Nothing inspects workflows for action pins or acf-check-llm, nor doctrine file mirroring. One caveat: the RLS misstatement (C15) is a content error that no proposed D7 check would detect either.

#### C26 — REFUTED
- evidence: `config/architecture/ARCHITECTURE.md:266-270; config/architecture/mandates.yml:203-212; plugins/arch-compliance/skills/post-merge-housekeeping/reference.md:24-27; AGENTS.md:15-19; plugins/arch-compliance/tests/test_adr_gate.py`
- reasoning: The header-only verification-pass record has live dependents the spec does not list. The doctrine section the spec names as governing (`## Frozen ledger format`, ARCHITECTURE.md:268-270) states 'A verification pass writes no ledger record; the spec's header line is its record'. post-merge-housekeeping/reference.md:24-27 relies on a verification pass or override writing no row when resolving dispatch_commit_sha. AGENTS.md:15-19 also describes it. D3 contradicts that doctrine text, yet the spec claims to comply with it and lists no change to it. hm:'s 8 hand-written CLEARED_BY_VERIFICATION_PASS ledger rows are a further retired form that D3 does not address. No plugin code reads _comment rows; ledger.py:35-36 says nothing reads the ledger.

### Unanchored findings

- **advisory**: D3's justification 'as readers already skip `_comment` rows' is false: no reader skips by key. The plugin's ledger readers filter on fields (findings_by_lens_severity, outcome and tokens), and ledger.py says nothing reads the ledger, so no consumer needs to skip anything.
  - evidence: `plugins/arch-compliance/skills/responding-to-adversarial-review/SKILL.md:49; plugins/arch-compliance/skills/responding-to-adversarial-review/SKILL.md:197-198; plugins/arch-compliance/python/acf/adr/ledger.py:34-36`
- **important**: hm:'s ledger already holds off-model, hand-written CLEARED_BY_VERIFICATION_PASS rows carrying `outcome`. D3 neither retires nor migrates them, and every outcome-keyed reader (including the section 7 recipe) counts them as gate runs.
  - evidence: `hm:docs/reviews/adversarial_design_ledger.jsonl:61`
- **advisory**: D7's review.yml baseline-age check duplicates an existing check: the architecture-review roll-up already warns on baseline_max_age_days.
  - evidence: `plugins/arch-compliance/python/acf/review/rollup.py:142`
- **advisory**: D6 cannot print its notice for a host whose call site selects only llm rows: check-diff refuses with 'selects no active ast or guard mandate' and exits 1 before any notice. The spec's 'notice, not a failure' does not cover that case.
  - evidence: `plugins/arch-compliance/python/acf/cli_check_diff.py:94-100`

### Looked for but did not find

- any workflow, script or config in the Cayenne history or snapshot (outside docs) referencing acf-check-llm or cli_check_llm
- a `## Post-merge` heading in hm:AGENTS.md, hm:GEMINI.md or hm:config/architecture/ARCHITECTURE.md
- a run-count cap or max-runs rule in plugins/arch-compliance/skills/adversarial-design-review/SKILL.md
- a non-zero escapes value on any hm: outcome row (all are on LedgerAmendment rows)
- a holdout=true row in either host ledger
- plugin code that reads or skips `_comment` ledger rows
- an existing CLI that checks workflow action pins or doctrine-file mirroring

## compliance

### Claim verdicts

#### C27 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/adr/host.py:22-25; plugins/arch-compliance/python/acf/loader.py:74-77; config/architecture/ARCHITECTURE.md:212-214`
- reasoning: The doctrine says adr.yml values are 'declared by the host ... no default stands in for a missing declaration, and a missing declaration fails loud' (ARCHITECTURE.md:212-214). AdrHostConfig is extra='forbid' with required fields that have no default (host.py:22-25), and the one loader turns a ValidationError into AcfInputError (loader.py:74-77). Three more required fields with no default fit that pattern, and suggested values printed by /acf-setup are not defaults. Caveat, filed separately: today the loader's message does not name /acf-setup, and /acf-setup has no adr.yml step at all. A grep of plugins/arch-compliance/skills/acf-setup/SKILL.md finds no adr.yml, so both the 'naming /acf-setup' message and the '/acf-setup writes both' step are new work the spec has to carry.

#### C28 — REFUTED
- evidence: `config/architecture/ARCHITECTURE.md:267-269; plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:410-420; plugins/arch-compliance/python/acf/adr/ledger.py:35-36; docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:77; docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:85`
- reasoning: The field-level half holds: LedgerRow and LedgerAmendment are unchanged (ledger.py:64-171). But the section the spec invokes also says 'A verification pass writes no ledger record; the spec's header line is its record' (ARCHITECTURE.md:268-269). D3 writes a 'verification_pass' decision into the ledger and 'retires ... the header-only verification-pass record' (spec:85). As the mandate stands, D3 violates it. The skill source does allow a new model through 'a spec and a gate run' ('Until a model exists', SKILL.md:417-420), and this spec is that vehicle. But it does not name amending ARCHITECTURE.md:268-269 or SKILL.md:410-420, so after merge the doctrine would contradict the shipped behaviour. The compatibility argument is also false: no reader exists. ledger.py:35-36 says 'Nothing in the pipeline reads the ledger, so no consumer needs to skip it', so 'readers already skip _comment rows' (spec:77) describes code that does not exist.

#### C29 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:28-32; plugins/arch-compliance/python/acf/cli_check_diff.py:94-100`
- reasoning: `## Fail loud` says 'Errors must surface ... Failures must not disappear' (ARCHITECTURE.md:28-32). It governs exception swallowing, not how severe an advisory is. D6 surfaces a condition that today is silent: cli_check_diff only selects ast and guard rows (cli_check_diff.py:94-100), and an llm row is dropped without a word. D7 rates the case with no judge at all (an active llm row at ci or precommit and no workflow naming acf-check-llm) as ERROR, exit 1, so the failure does not disappear. WARN for the heuristic checks swallows nothing. Ordering note, not a violation: the existing refusal at cli_check_diff.py:94-100 fires before any notice when a site has only llm rows, so the notice and the refusal never print together.

#### C30 — UNPROVEN
- evidence: `config/architecture/ARCHITECTURE.md:244-248; .github/actions/check-diff/action.yml:62-73`
- reasoning: The doctrine records the check-diff action's inputs as 'outside the rule too, being action inputs and not host declarations a gate reads', and lists each with its default (ARCHITECTURE.md:244-248). That sentence records defaults that are exempt from the rule. It is not a list of required inputs, so a 'must be set' input does not simply go 'with them' without rewording it. The design also does not say how 'must be set' is enforced. GitHub does not enforce `required` on composite-action inputs, and this action checks its inputs in a shell step: trusted-checkout is case-checked at action.yml:62-73. The spec names neither such a check nor the three existing `uses: ./.github/actions/check-diff` call sites in .github/workflows/ci.yml:62,76,90 that would have to set the input.

#### C31 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:306-309; plugins/arch-compliance/.claude-plugin/plugin.json:3; pyproject.toml:3`
- reasoning: Release discipline: 'A change to a skill's prose bumps the plugin version in' the three plugin.json manifests and pyproject.toml (ARCHITECTURE.md:306-309). All four are at 0.3.8 today (plugin.json:3, pyproject.toml:3, antigravity plugin.json:5, cursor plugin.json:4). D1, D2, D4 and D7 change the gate and /acf-setup prose, so the 0.4.0 bump on every manifest is what the section requires. The tag duty (ARCHITECTURE.md:333-335) also applies and is not named. It is a process rule, not something the claim gets wrong.

#### C32 — UNPROVEN
- evidence: `config/architecture/ARCHITECTURE.md:254-263; plugins/arch-compliance/tests/test_adr_code_portability.py:7-8`
- reasoning: The rule is 'Skill prose and runtime messages name no host repository, path or section' (ARCHITECTURE.md:254). The D6 and D7 message text in the spec is generic. But the spec does not say where the acf-doctor module lives, and §6 has no test for the claim. The row's enforcement scans only acf/adr/*.py with a regex that includes 'GEMINI' (test_adr_code_portability.py:7-8). If acf-doctor lives outside acf/adr, no row covers it. If it lives inside, D7's harness-file list (`GEMINI.md`) trips the test, even though that is a harness name, not a host name. As written, the claim cannot be checked.

#### C33 — UNPROVEN
- evidence: `config/architecture/ARCHITECTURE.md:90-94; docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:67; docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:128`
- reasoning: The doctrine's `## FSM transitions` scopes state machines to code that writes a state field next to a validator, and says 'Unenforced here: this repository has no state field' (ARCHITECTURE.md:90-94). D1-D3 add no such field. They do add a run-sequencing state machine derived from ledger records: full runs under the limit, then a delta review, then an owner decision (owner_cleared or owner_full_rerun), then 'runs full once' (spec:128). Its transitions are only partly specified: D1 (spec:67) does not read GateDecision, and nothing says what follows owner_cleared on a later revision. So the header line 'No state-machine surface' is not established.

### Unanchored findings

- **blocking**: D1's dispatch rule (count of full runs at max_full_runs and last run BLOCKED → run D2) never reads GateDecision, so the owner's 'one more full run' decision from D2 cannot execute: the next invocation meets the same condition and runs the delta review again. This contradicts D2 and the §6 test 'at the limit after an owner's full-rerun decision runs full once'.
  - evidence: `docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:67`
- **important**: D1 makes the ledger a control for the first time, against its documented contract ('a measurement instrument, not a control: nothing in the pipeline reads it'). The spec does not say how the new reader removes duplicate superseding rows (the preamble tells writers to append a superseding row for the same spec_path+commit_sha, which a plain count double-counts), and it treats hand-written host rows as silently skipped rather than refused.
  - evidence: `plugins/arch-compliance/python/acf/adr/ledger.py:4-6`
- **important**: D3's justification that 'readers already skip _comment rows' is false (no ledger reader exists; ledger.py says no consumer needs to skip the preamble). D3 also contradicts the Frozen ledger format sentence 'A verification pass writes no ledger record', and the spec names no amendment to ARCHITECTURE.md:268-269 or to gate SKILL.md:410-420.
  - evidence: `config/architecture/ARCHITECTURE.md:268-269`
- **important**: D7's ERROR check fires on this repository itself: soft.fail-loud is an active (partial) llm row declaring [ci, audit], and no file under .github/ names acf-check-llm. Once ci.yml's check-diff steps set doctor: true, or /acf-setup runs acf-doctor, this host fails, and the spec does not say how this repo resolves it.
  - evidence: `config/architecture/mandates.yml:138`
- **important**: acf-doctor reads host locations that acf.repo does not declare (.github/workflows/, AGENTS.md, CLAUDE.md, GEMINI.md, Gemini.md, .clinerules, .cursorrules, .cursor/rules/*.mdc, host detector sources). `## One owner for host paths` requires them to be declared in acf.repo and resolved through RepoTree, and the spec does not say so.
  - evidence: `config/architecture/ARCHITECTURE.md:117-131`
- **advisory**: Load-bearing §1 claims are universally quantified with no recipe ('no cy: workflow ran acf-check-llm', 'The row gated nothing for its whole life', 'In 158 CI runs they caught nothing lint missed'). The §7 recipe covers only ledger figures, and this is the doctrine's first high-frequency miss.
  - evidence: `config/architecture/ARCHITECTURE.md:281-283`
- **advisory**: The D1 fail-loud message names /acf-setup, and §5 says /acf-setup writes the D1 fields, but /acf-setup has no adr.yml step today (no adr.yml mention in its SKILL.md) and the loader's validation message names no remedy. Both are unlisted change surface.
  - evidence: `plugins/arch-compliance/python/acf/loader.py:74-77`
- **advisory**: D6 and D7's second check both detect 'active llm row at a diff call site'. Unless the spec says both consume acf.registry (registry.active, DIFF_CALL_SITES / HOOK_CALL_SITES) and the existing review.yml and adr.yml loaders, the check is written twice, which is a high-frequency miss and a Single point of definition breach.
  - evidence: `config/architecture/ARCHITECTURE.md:408-410`

### Looked for but did not find

- ## One base exception: D1 and D7 refusals can reuse AcfInputError via acf.loader (loader.py:18); nothing in the design adds a stdlib-mixin exception
- ## Build artifacts: the design stages no generated tree
- ## No shims: no compatibility bridge proposed; LedgerRow and LedgerAmendment are left unchanged rather than shimmed
- ## Façade sinks / ## React boundaries: not touched by this design
- ## Fail-loud ratchet: not touched
- ## Scoped refactor: the design stays within the gate, ledger, check-diff and setup surfaces it names
- ## Live consumers: acf-doctor has live consumers (/acf-setup final step, check-diff action input); GateDecision's consumer is D1, subject to the blocking finding above

### Unstated mandates

- ## One owner for host paths — acf-doctor reads workflow, doctrine-file and detector-source locations that acf.repo does not declare; the spec does not route them through acf.repo or RepoTree
- ## Declared text decoding — acf-doctor reads prose (AGENTS.md, workflows, .mdc rules, detector sources) and D1 reads the ledger; every such read must declare encoding='utf-8', and the spec says nothing
- ## Single point of definition (and the high-frequency miss 'a check re-implemented ... instead of consumed from the package') — D6 and D7 both decide 'active llm row at ci/precommit', and D7 needs TIER1/HOOK_CALL_SITES and the review.yml and adr.yml loaders; the spec does not say these are consumed
- ## No completeness claims — §1's motivating claims (no workflow ran acf-check-llm, gated nothing, caught nothing in 158 runs) carry quantifiers with no recipe
- ## Host detectors and call sites — D6 changes acf-check-diff's documented behaviour (ARCHITECTURE.md:160-163, which says it runs only ast/guard rows and refuses a site with none), and D7's lint check reads host detector source, where the trust boundary ('load_mandates never imports host code', ARCHITECTURE.md:206) should be stated; the spec names neither the section nor the doctrine edit
- ## POSIX paths — GateDecision persists spec_path (and SHAs) to JSON; LedgerRow types these as PosixStr (ledger.py:75-76), and the spec's GateDecision schema says nothing about it

## sweeper

### Claim verdicts

#### C34 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/adr/host.py:19-33; plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:34-36; plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:341-346`
- reasoning: AdrHostConfig (extra=forbid, runs_dir + ledger_path) loaded by load_host_config from acf.repo.ADR_REL is the single gate-configuration model; grep for max_full_runs/max_claims/max_spec_bytes and other gate config finds no second store in the package (the only other is this repo's self-expiring AGENTS.md:22-25 interim rule, which D1 retires). Caveat: the same loader is consumed by post-merge-housekeeping and responding-to-adversarial-review (SKILL.md:47-48, :195-196), so making the D1 fields required makes those skills refuse on un-upgraded hosts too, not only 'the gate' as section 5 states; and host.py:1-6/:20 describe the model as 'the two host values the gate cannot derive' (storage locations), which D1 widens to policy limits.

#### C35 — REFUTED
- evidence: `plugins/arch-compliance/python/acf/adr/ledger.py:38-49; plugins/arch-compliance/python/acf/adr/ledger.py:132-149; plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:410-417`
- reasoning: The half 'no existing model can express a verification pass' holds (SKILL.md:410-417: LedgerRow's outcome Literal and required dispatch measurements reject it; LedgerAmendment carries no outcome). But GateDecision partially duplicates LedgerAmendment's responsibility: a post-hoc record appended to the same file, keyed by spec_path+commit_sha, that changes how a prior run is read (owner_cleared/delta_resolved effectively supersede a BLOCKED run's outcome). The ledger preamble written into every host's file (ledger.py:44-47) defines the read rule as 'a reader takes the LAST such row' for a spec_path+commit_sha, with no kind discriminator; a GateDecision whose commit_sha equals the run's commit falls into that supersession namespace. The spec adds a second supersession semantics (after_run_commit_sha, kind) beside the existing one without reconciling them, and also keeps minting the spec header line (D2), so GateDecision is not 'the only record' for those exits.

#### C36 — REFUTED
- evidence: `AGENTS.md:22-25; plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:201-204; plugins/arch-compliance/skills/adversarial-design-review/reviewers/refuter.md:11-15; plugins/arch-compliance/python/acf/adr/ledger.py:106-113`
- reasoning: The procedural correspondence holds: AGENTS.md:22-25 states the interim rule (after a second BLOCKED, refuter + sweeper on the changed sections, then the owner clears or names a reason for one more full run), explicitly until this spec ships it. But 'reuses the existing refuter and sweeper reviewers' forks them: the existing prompts take a claim subset and adjudicate claims blind (refuter.md:11-15), the field list handed to reviewers is exhaustive and prior-run information is 'archaeology' (SKILL.md:201-204, :396-397), and their output contract (claim_verdicts/unanchored_findings) cannot return DELTA_RESOLVED/DELTA_BLOCKED. D2 hands them the previous run's blocking reasons and a diff, and asks a different question, with no parser or classifier named. D2 also overlaps the existing verification pass (SKILL.md:394-420), another non-full exit that confirms prior blocking reasons are resolved, and it is the 'delta-only re-run' lane that ledger.py:106-113 says may be proposed only after refuted_carryover stays 0 across ~15-20 re-runs, a precondition the spec does not name.

#### C37 — REFUTED
- evidence: `plugins/arch-compliance/python/acf/review/rollup.py:45-58; plugins/arch-compliance/python/acf/cli_check_diff.py:94-100; plugins/arch-compliance/skills/acf-setup/SKILL.md:229`
- reasoning: Searched each D7 check by behaviour. (a) 'review.yml baseline older than baseline_max_age_days' is the same check acf.review.rollup.staleness already performs and prints in /architecture-review's roll-up (rollup.py:45-58, consumed at :139-151): IDENTICAL. (b) '.acf/enabled and no active Tier-1 row at hook/posttooluse' is the same predicate as check-diff's 'selects no active ast or guard mandate' refusal (cli_check_diff.py:94-100), applied to HOOK_CALL_SITES; acf-setup Step 8 explicitly says 'The gate's own check decides; do not restate it by reading the YAML' (SKILL.md:229). (c) 'active llm row at ci/precommit not run' is also implemented by D6 in this same spec, so after landing it has two owners. The pin check and the doctrine checks are ADJACENT to scripts/check_installed_skills.py (installed-copy byte check) and do not duplicate it.

#### C38 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/adr/run_detail.py:74-91; plugins/arch-compliance/python/acf/adr/run_detail.py:179-192; plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:291-293`
- reasoning: render_run_detail/write_run_detail is the single run-record writer (only call site SKILL.md:291-293); D5 changes its section order and adds a summary in place, which creates no second persisted format. Caveats recorded as relationships: the new summary partially overlaps format_rollup (rollup.py:46-95: outcome + blocking reasons), and 'verdicts that changed since the previous run' needs a cross-run comparison that overlaps revision_disposition (SKILL.md:179-187). The spec does not say whether the D2 delta review writes a run detail; if it does under another shape, that would be a second format.

#### C39 — REFUTED
- evidence: `plugins/arch-compliance/python/acf/cli_check_llm.py:17-47; plugins/arch-compliance/python/acf/judge.py:214`
- reasoning: The claim says acf-check-llm takes `--call-site`. It does not: its argparse declares only --diff-file, --mandates, --provider, --model, --json (cli_check_llm.py:17-47), so the D6 notice text 'run acf-check-llm --call-site <site>' names an invocation that exits 2 with a usage error. run_judge selects every llm mandate regardless of call site (judge.py:214), so no call-site selection exists to point to. Placing the notice in acf-check-diff (cli_check_diff.py:94-100 site selection) is otherwise the right home.

#### C40 — REFUTED
- evidence: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:93`
- reasoning: The repo's own Antigravity probe records that 'Antigravity loads workspace rules from AGENTS.md, GEMINI.md, or .agents/rules/' (GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:93). Antigravity is a supported harness (ARCHITECTURE.md:316-327), and `.agents/rules/` is missing from D7's list. Conversely `.clinerules` (Cline) is not a harness the plugin documents support for. The list was not derived from the harness probes.

#### C41 — UNPROVEN
- evidence: `cy:config/architecture/detectors/eslint_rules.py:61-62`
- reasoning: The one known instance (Cayenne's eslint_rules.py) shells out as `node <...>/eslint/bin/eslint.js`, which the substring 'eslint' catches. hm's host detectors (hm:scripts/ci/arch_compliance/) run no subprocess linter. No recipe in the spec or the repo bounds the set of linters a host detector might run (biome, oxlint, stylelint, mypy, pyright, tsc, prettier are all plausible), and the substring-in-source method matches names, not the behaviour (a linter run in a subprocess). It also fires on comments: hm:scripts/ci/arch_compliance/engine.py:499 mentions 'mypy' in a comment, and the same would happen for a listed name. Completeness cannot be established.

#### C42 — REFUTED
- evidence: `cy:config/architecture/ARCHITECTURE.md:7-8; cy:.github/workflows/arch-compliance.yml:18; .github/actions/check-diff/action.yml:96-100`
- reasoning: In Cayenne the canonical file named by ARCHITECTURE.md is `.clinerules` ('the canonical mandates', cy ARCHITECTURE.md:7-8), with mirrors in Gemini.md and .cursor/rules/cayenne-mandates.mdc. The defect in section 1 is that the canonical file states RLS wrongly. D7's doctrine check explicitly exempts 'the file ARCHITECTURE.md names as canonical' and flags mirrors only by size (>4 KB), so the wrong RLS statement is not caught by any D7 check. Separately, the stale-pin check can fire only on a local run: via the action's `doctor:` input, the doctor runs from the plugin the action installs from its own pinned files (action.yml:96-100), so installed version == pin always, and a host pinned to an old tag (cy pins v0.3.4) has no `doctor:` input at all. The un-run llm row and lint-duplicating rows are covered by D7 checks 2 and 3.

### Unanchored findings

- **important**: D6's notice tells users to run `acf-check-llm --call-site <site>`, but acf-check-llm has no --call-site argument (argparse usage error), and the judge has no call-site selection.
  - evidence: `plugins/arch-compliance/python/acf/cli_check_llm.py:17-47`
- **important**: D1 makes the ledger a control input (the dispatch decision reads it), contradicting the ledger's stated contract that it is a measurement instrument nothing in the pipeline reads, without naming or retiring that contract.
  - evidence: `plugins/arch-compliance/python/acf/adr/ledger.py:3-6`
- **important**: D1's ledger-based full-run count is a third owner of 'how many prior runs does this spec have', beside step 2b-ii (run details under runs_dir) and step 11 (header-line count); the ledger is also branch-local in worktrees and carries LedgerAmendment rows, so the three can disagree.
  - evidence: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:128-131`
- **important**: D2 is the delta-only re-run lane that LedgerRow's documented contract says may be proposed only after refuted_carryover stays 0 across ~15-20 ledgered re-runs; the spec neither cites that precondition nor measures refuted_carryover from the host ledgers it already reads.
  - evidence: `plugins/arch-compliance/python/acf/adr/ledger.py:106-113`
- **important**: GateDecision rows keyed by spec_path+commit_sha fall under the ledger preamble's 'reader takes the LAST such row' supersession rule, which has no kind discriminator, so an owner/delta decision at a run's commit reads as superseding that LedgerRow; the spec adds a second supersession semantics without reconciling the preamble.
  - evidence: `plugins/arch-compliance/python/acf/adr/ledger.py:44-47`
- **important**: D7's baseline-age check re-implements acf.review.rollup.staleness, which /architecture-review already runs against the same review.yml thresholds.
  - evidence: `plugins/arch-compliance/python/acf/review/rollup.py:45-58`
- **important**: D7's AGENTS.md check (WARN when AGENTS.md names no gate-required rule) contradicts acf-setup Step 6c, which keeps gate rules out of AGENTS.md (a pointer), and the gate's own rule that the requirement comes from the host's doctrine (ARCHITECTURE.md and the files it points to).
  - evidence: `plugins/arch-compliance/skills/acf-setup/SKILL.md:180`
- **advisory**: The D6 notice and D7's un-run-llm-row check both decide 'an active llm row at a diff call site is not run by acf-check-diff'; after landing that predicate has two owners in one spec.
  - evidence: `plugins/arch-compliance/python/acf/cli_check_diff.py:94-100`
- **advisory**: Duplicate blocking reasons come from classify_outcome (a load-bearing implementability/mandate claim fires rule 1 and rule 3/3b); D5 dedupes only in the run-detail writer, so format_rollup's terminal Blocking list and the detail summary diverge.
  - evidence: `plugins/arch-compliance/python/acf/adr/gate.py:157-225`
- **advisory**: D7's doctrine-file list omits Antigravity's `.agents/rules/` directory, which the repo's own probe records as loaded.
  - evidence: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:93`

### Looked for but did not find

- A second store of gate configuration besides adr.yml/AdrHostConfig: grep max_full_runs|max_claims|max_spec_bytes|load_host_config across plugins/ (only host.py and its skill callers)
- An existing ledger model with an outcome for verification passes or owner decisions: read ledger.py LedgerRow/LedgerAmendment and SKILL.md:410-420 (none)
- An existing check for a workflow pinning the check-diff action to a stale tag: grep 'check-diff@|@v0' in plugins/ and skills (only acf-setup's snippet template, SKILL.md:246-249)
- An existing check that a workflow runs acf-check-llm for active llm rows: grep acf-check-llm|cli_check_llm|detection.*llm in python/ and skills (none besides the CLI itself)
- An existing linter-subprocess detector or lint-duplication check: grep subprocess|eslint|ruff in plugins/arch-compliance/python (none)
- A second run-detail writer: grep write_run_detail|render_run_detail|_last_run (single writer in run_detail.py)

### Relationships

- SUBSUMED: `D1 max_full_runs / max_spec_bytes / max_claims fields` — responsibility `declare host values for the gate` — existing `plugins/arch-compliance/python/acf/adr/host.py:19-25`
  - resolution: Extend AdrHostConfig in place (as proposed); update its docstring/module contract from 'storage locations the gate cannot derive' to include policy limits, and state that post-merge-housekeeping and responding-to-adversarial-review also refuse until the fields are present.
- PARTIAL_OVERLAP: `D1 controller count of full runs per spec from the ledger` — responsibility `determine a spec's prior-run history before dispatch` — existing `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:128-131`
  - resolution: R = 'prior runs of this spec'. Step 2b-ii derives it from run details under runs_dir, step 11 from header lines, D1 from the ledger. Extract one package function (e.g. acf.adr.prior_runs(repo, cfg, spec_path)) returning the ordered run history from one source (run details, which 2b-ii already treats as authoritative and which are committed), and have 2b-ii, the step-11 version fallback and the D1 limit all consume it.
- PARTIAL_OVERLAP: `D3 GateDecision` — responsibility `append a post-hoc record that changes how a prior run is read, keyed by spec_path+commit_sha` — existing `plugins/arch-compliance/python/acf/adr/ledger.py:132-166`
  - resolution: R = superseding records in the append-only ledger. Make the ledger a discriminated union (LedgerRow | LedgerAmendment | GateDecision) with one written supersession rule that names kind, update LEDGER_PREAMBLE's 'LAST such row' sentence accordingly, and have GateDecision reuse _validate_iso_date and _append_json_line.
- PARTIAL_OVERLAP: `D2 delta review` — responsibility `confirm a prior run's blocking reasons are resolved without a full blind dispatch` — existing `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:394-420`
  - resolution: R = resolution check of the previous run's blocking reasons. The verification pass (controller, precision-class) and the delta review (two reviewers, after the limit) should be two executors of one named 'resolution check' step with one record (GateDecision), selected by revision class and run count; state which reviewer prompt/output contract the delta reviewers use, since refuter.md/sweeper.md are claim-adjudication contracts.
- BOUNDARY_CUT: `D2 delta review` — responsibility `re-review only what changed since the last reviewed version` — existing `plugins/arch-compliance/python/acf/adr/ledger.py:106-115`
  - resolution: refuted_carryover/refuted_delta exist to price exactly this lane and gate its adoption. Either cite the measured refuted_carryover series from host ledgers as meeting the stated precondition, or state that the owner overrides it and retire the comment's contract.
- IDENTICAL: `D7 baseline-age check` — responsibility `warn when the review baseline is older than baseline_max_age_days` — existing `plugins/arch-compliance/python/acf/review/rollup.py:45-58`
  - resolution: Delete the D7 row or have acf-doctor call acf.review.rollup.staleness and print its warnings; do not re-implement the age comparison.
- PARTIAL_OVERLAP: `D7 '.acf/enabled and no Tier-1 hook row' check` — responsibility `decide whether a call site selects any active row` — existing `plugins/arch-compliance/python/acf/cli_check_diff.py:94-100`
  - resolution: R = 'site set selects no active ast/guard row'. Extract a MandateRegistry method (e.g. registry.selects_rows(sites)) that check-diff's refusal and the doctor's hook check both call, with HOOK_CALL_SITES vs DIFF sites as the only difference.
- PARTIAL_OVERLAP: `D7 un-run llm row check` — responsibility `detect an active llm row at a diff call site that acf-check-diff does not run` — existing `plugins/arch-compliance/python/acf/cli_check_diff.py:94-96`
  - resolution: R shared with D6 (same spec). One registry query (active llm rows at the given sites) consumed by the D6 notice and the D7 check; D7 adds only the workflow scan.
- PARTIAL_OVERLAP: `D5 run-detail summary` — responsibility `render a run's outcome and blocking reasons as a summary` — existing `plugins/arch-compliance/python/acf/adr/rollup.py:46-95`
  - resolution: R = run summary (outcome, one-line reason, deduplicated blocking reasons). Extract one summary renderer used by format_rollup and the head of render_run_detail, and dedupe in classify_outcome (gate.py rules 1 vs 3/3b) rather than in one renderer.
- PARTIAL_OVERLAP: `D5 'verdicts that changed since the previous run'` — responsibility `compare this run's claims against the previous run detail` — existing `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:179-187`
  - resolution: R = cross-run claim matching against the most recent run detail. revision_disposition already matches claims (carried/delta); the verdict-change summary should reuse that matching rather than a second claim-identity rule.
- ADJACENT: `D7 action-pin check` — responsibility `compare a deployed plugin copy to the expected version` — existing `scripts/check_installed_skills.py`
  - resolution: none
  - non-merge: check_installed_skills.py byte-compares installed skill trees to the clone on the developer machine; the pin check compares a workflow's action tag to the plugin version. Different artefact, same 'version drift' vocabulary.
- BOUNDARY_CUT: `D7 AGENTS.md gate-rule check` — responsibility `locate the host's rule for when the gate is required` — existing `plugins/arch-compliance/skills/acf-setup/SKILL.md:180`
  - resolution: acf-setup Step 6c and host.py:3-6 make ARCHITECTURE.md (and the files it points to) the owner of gate rules, with AGENTS.md as a pointer. Check the doctrine document, not AGENTS.md, or redraw Step 6c.

### Two-owner counts

- prior-run history of a spec (2b-ii run details, step-11 header count, D1 ledger count): 3
- baseline staleness against baseline_max_age_days (rollup.staleness, D7): 2
- site selects no active row (check-diff refusal, D7 hook check): 2
- active llm row at a diff site not run by check-diff (D6, D7): 2
- run summary of outcome and blocking reasons (format_rollup, D5 summary): 2
- superseding record for a prior run keyed by spec_path+commit_sha (LedgerAmendment, GateDecision): 2
- resolution check of prior blocking reasons without a full run (verification pass, D2 delta review): 2
- record of a non-dispatch gate exit (spec header line, GateDecision): 2

### Document conflicts

- `plugins/arch-compliance/python/acf/adr/ledger.py:5` (contradicts): It is a measurement instrument, not a control: nothing in the pipeline reads it
- `plugins/arch-compliance/python/acf/adr/ledger.py:110` (contradicts): delta-only re-runs: that lane may be proposed only if refuted_carryover stays 0 across ~15-20 consecutive ledgered re-runs
- `plugins/arch-compliance/python/acf/adr/ledger.py:46` (contradicts): a superseding row for the same spec_path+commit_sha ... a reader takes the LAST such row
- `plugins/arch-compliance/skills/acf-setup/SKILL.md:180` (contradicts): Keep config/architecture/ARCHITECTURE.md and mandates.yml as sole owner of host paths, gate rules, and local verification
- `plugins/arch-compliance/skills/acf-setup/SKILL.md:229` (contradicts): The gate's own check decides; do not restate it by reading the YAML.
- `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:396` (contradicts): re-runs in full; reviewers must be blind to prior verdicts or they anchor
- `AGENTS.md:23` (restates): After a second BLOCKED, fix its findings and dispatch only a refuter and a sweeper on the changed sections; then the owner clears the spec or names the reason for one more full run.
- `plugins/arch-compliance/python/acf/adr/host.py:20` (contradicts): The two host values the gate cannot derive.

## hardening

### Claim verdicts

#### C43 — SURVIVED
- evidence: `hm:AGENTS.md:45; hm:docs/reviews/adversarial_design_ledger.jsonl:1`
- reasoning: hm:AGENTS.md:45 carries the 'Spec self-review - a fifth check' authoring rule. hm git history (-S 'fifth check') shows it was introduced in 1ac5ddc1 on 2026-08-24 and moved in 704abb41 on 2026-12-02. I recomputed monthly cleared rates from the hm ledger with the spec's section 7 dedupe: 2026-08 12.5%, 09 1.5%, 10 3.6%, 11 10.2%. The block rate did not fall after the rule landed, so the spec's justification for a stopping rule rather than more authoring rules holds against the data.

#### C44 — REFUTED
- evidence: `plugins/arch-compliance/skills/adversarial-design-review/claims/extraction.md:60; plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:158; docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:64`
- reasoning: max_spec_bytes counts the author's own artifact and is genuine producer-side fail-loud. max_claims is not: the count of load-bearing claims is produced by the controller's extraction (extraction.md:60, a judgment of whether the mechanism changes if the claim is false; SKILL.md:158, step 3). So the refusal is aimed at the author but keyed on a number the controller chooses and can move by downgrading flags. The two refusals also disagree on this spec: it is 11,597 bytes, under the suggested 30000, yet this gate run extracted at least 64 load-bearing claims (this hardening subset alone is C43-C64, all load_bearing). The suggested max_claims 30 would therefore refuse the spec that proposes it. The spec gives no written reason for refusing rather than warning on max_claims.

#### C45 — UNPROVEN
- evidence: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:396; AGENTS.md:22; docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:73`
- reasoning: The spec justifies the cap against further full runs (section 2 item 1). It gives no written reason for a two-reviewer delta review over the existing controller verification pass, which it otherwise folds into GateDecision. Its delta reviewers receive the previous run's blocking reasons, which departs from the gate's own blindness rule ('reviewers must be blind to prior verdicts or they anchor', SKILL.md:396-397) without saying why that is acceptable here. Also, the owner decision is mandatory whatever the DELTA outcome (spec :73), so the delta review's outcome changes no path, and the spec does not justify paying for it. AGENTS.md:22 already runs this as a prose interim rule, which shows the shape works but not that it is needed over the verification pass.

#### C46 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/adr/ledger.py:100; plugins/arch-compliance/python/acf/adr/ledger.py:157; plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:410`
- reasoning: LedgerRow requires dispatch measurements: tokens gt=0 and wall_clock_s gt=0 (ledger.py:100-101), plus findings_by_lens_severity (ledger.py:89). An owner decision or verification pass has none of these, so widening the outcome Literal would need nullable dispatch fields on a frozen persisted model. LedgerAmendment (ledger.py:157-166) carries no outcome and only corrects counters. SKILL.md:410-420 already records that neither model can express a clearance. A separate model is the rung-1 shape. Caveat: GateDecision's 'tokens integer for delta, null otherwise' is a cross-field invariant the spec should state as a model validator.

#### C47 — UNPROVEN
- evidence: `plugins/arch-compliance/skills/adversarial-design-review/reviewers/hardening.md:131; plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:232; plugins/arch-compliance/python/acf/adr/parser.py:40`
- reasoning: The prompts already carry the rule (reviewers/hardening.md:131, and the same text in refuter.md:34, compliance.md:33 and sweeper.md:68), and the slip still recurs in cy. That supports 'prompt hardening alone failed'. But the spec's only reason, 'a reviewer's slip, not a defect of the design', argues for not blocking. It does not argue against treating the restatement as non-blocking, or against folding the check into the existing single re-dispatch path. Today parse_reviewer_payload (parser.py:40) does not receive claims. If it did, a restated citation would become a contract violation, and the existing 're-dispatch once' rule (SKILL.md:232-235) would handle it with no second retry mechanism. Neither alternative is rejected in writing.

#### C48 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/adr/gate.py:174; plugins/arch-compliance/python/acf/adr/gate.py:221; cy:docs/reviews/adr_runs/2026-11-22-batch-80-planning-3-working-list-design_v12_2026-11-22.md:8`
- reasoning: The duplication is real. classify_outcome appends one reason under rule 1 (load-bearing UNPROVEN/REFUTED, gate.py:174-178) and a second under rule 3b for implementability claims (gate.py:217-225); rule 3 does the same for REFUTED mandate claims (gate.py:199-207). The cy v12 detail is 94,122 bytes and opens with '## Blocking reasons' at :8. So the justification is factual and no size target is promised. Where the fix belongs is filed as an unanchored finding: deduplicating at render time leaves the producer emitting duplicates.

#### C49 — SURVIVED
- evidence: `pyproject.toml:22; plugins/arch-compliance/python/acf/cli_check_llm.py:16`
- reasoning: acf-check-llm is a separate console script (pyproject.toml:22, cli_check_llm.py:16) that takes a diff on stdin or --diff-file. A host can run it as its own CI step, so failing acf-check-diff on an llm row would wrongly fail such hosts. A notice is justified. The notice's text is wrong; see the unanchored findings.

#### C50 — SURVIVED
- evidence: `pyproject.toml:18; plugins/arch-compliance/python/acf/cli_check_diff.py:65; plugins/arch-compliance/python/acf/cli_check_diff.py:97`
- reasoning: The existing scripts (pyproject.toml:18-22) are each scoped to one slice. acf-check-diff requires --call-site and refuses when the site has no ast/guard row (cli_check_diff.py:65-69, 94-100), so it cannot host whole-setup checks such as workflow pins or doctrine-file sizes. acf-approval-status covers approval only. A separate read-only CLI fits the spec's root cause 4.

#### C51 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/adr/ledger.py:146; plugins/arch-compliance/skills/responding-to-adversarial-review/SKILL.md:49; plugins/arch-compliance/skills/responding-to-adversarial-review/SKILL.md:198; plugins/arch-compliance/skills/post-merge-housekeeping/reference.md:34`
- reasoning: No Python code reads the ledger back (ledger.py:5 and :146-149). post-merge-housekeeping is told never to parse the ledger (reference.md:34). The only readers are two snippets in responding-to-adversarial-review. :49-53 sums r.get('findings_by_lens_severity'), and :198 filters on r.get('outcome') and r.get('tokens'). A GateDecision row has neither outcome nor findings_by_lens_severity, so both snippets skip it. The section 7 recipe also filters on 'outcome'. The spec's mechanism statement is inaccurate: no reader checks a `kind` discriminator or `_comment`; rows are skipped because keys are missing. The outcome (no reader breaks) holds.

#### C52 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/adr/ledger.py:88; plugins/arch-compliance/python/acf/adr/ledger.py:157; cy:docs/reviews/adversarial_design_ledger.jsonl:72`
- reasoning: Full-run rows are the only ones carrying 'outcome' (ledger.py:88). LedgerAmendment (ledger.py:157-166), _comment rows and the proposed GateDecision lack it. I measured duplicate (spec_path, commit_sha) outcome rows: hm 6, cy 5. In cy (rows 62-66 superseded by 72-76) they are token-correction duplicates, which a last-wins dedupe on spec_path+commit_sha collapses correctly. Each run commits its detail and ledger row (SKILL.md:341), so HEAD moves between runs and genuine runs do not share a key. Caveats: some hm rows have commit_sha null, and no counting helper exists yet; the spec should name one. The rule's failure to read GateDecision rows is filed as a blocking finding.

#### C53 — SURVIVED
- evidence: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:30; plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:158; plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:196`
- reasoning: cfg (with ledger_path) is loaded before step 1 (SKILL.md:30-37), so the full-run count can run there. Claims are extracted at step 3 (:158), and dispatch happens only at step 5 (:196), so a max_claims refusal after step 3 is still before dispatch. The spec's phrase 'before step 1 dispatches' is imprecise because step 1 dispatches nothing. The spec should name where max_claims runs, and whether the D1 refusals also apply to a D2 delta review.

#### C54 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/adr/host.py:19; plugins/arch-compliance/python/acf/loader.py:74; plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:346; tests/test_self_host.py:34`
- reasoning: AdrHostConfig is extra='forbid' with required fields (host.py:19-25). load_host_config is the only constructor; its callers are the gate (SKILL.md:34-36), post-merge-housekeeping (SKILL.md:341-346), responding (SKILL.md:47-48, 195-196) and test_self_host. A missing required field raises AcfInputError via loader.py:74-77. Two side effects the spec does not state: the shared loader message does not name /acf-setup, as D1 promises; and post-merge-housekeeping and responding will also refuse an un-upgraded host.

#### C55 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/adr/gate.py:87; plugins/arch-compliance/python/acf/adr/gate.py:167; plugins/arch-compliance/python/acf/adr/contract.py:351`
- reasoning: _is_uncorroborated_citation_copy (gate.py:87-115) is a pure predicate over (claim, verdict). classify_outcome uses it in its own branch, separate from adverse verdicts (gate.py:167-173). The controller can identify exactly the D4 claims by applying it to each load-bearing claim. The predicate is private, and GateResult carries only strings (contract.py:351), so the result does not mark these claims structurally. The predicate must be exported, or the result extended; the spec names neither.

#### C56 — UNPROVEN
- evidence: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:218; plugins/arch-compliance/python/acf/adr/contract.py:261; plugins/arch-compliance/python/acf/adr/gate.py:134; plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:379`
- reasoning: The contract allows only fresh dispatches. Payloads are dispatch return values, and a running reviewer is never sent a follow-up (SKILL.md:218-220). So 'the same reviewer' can only mean a fresh agent with the same role prompt, as the contract-violation re-dispatch does (:235). The spec does not say this. Merging the answer back is also undefined. A one-claim re-dispatch must still return a full payload (silence check at contract.py:261; HardeningPayload requires mechanism_traces). Appending it to run.payloads changes len(run.payloads), which is the header's reviewer count (SKILL.md:379) and the detail's 'Reviewers:' (run_detail.py:88). Verdicts are keyed last-wins (gate.py:134), and the new payload's unanchored findings re-enter rule 5. The hook for re-asking exists, but the seam for folding the answer back in does not.

#### C57 — REFUTED
- evidence: `plugins/arch-compliance/python/acf/adr/run_detail.py:179; plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:181`
- reasoning: write_run_detail(run, result, path) (run_detail.py:179) has no previous-run input. Earlier runs survive only as markdown detail files, and nothing in acf/adr parses them (grep for read_text, Outcome: and parse in acf/adr finds only writers). Claim IDs are renumbered on every run ('extraction renumbers per run', SKILL.md:181). So 'verdicts that changed since the previous run' has no identity key in code. The only cross-run link is the controller-judged revision_disposition, which records carried or delta, not a prior verdict.

#### C58 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/registry.py:130; plugins/arch-compliance/python/acf/cli_check_diff.py:94`
- reasoning: MandateRegistry.active(call_sites, detection=...) exists (registry.py:130-142), so active(sites, detection='llm') works. The refusal at cli_check_diff.py:94-100 returns exit 1 when the site has no ast or guard row, and would pre-empt the notice for a site that declares only llm rows if the notice is printed after it. The notice can be emitted before that check, inside the same try block. The spec should state this ordering.

#### C59 — SURVIVED
- evidence: `.github/actions/check-diff/action.yml:6; .github/actions/check-diff/action.yml:100; pyproject.toml:3`
- reasoning: The composite action declares inputs (action.yml:6-36) and already validates a true/false input in a step (the trusted-checkout case in 'Resolve inputs'), so a must-be-set `doctor` input can follow the same pattern. The installed version is readable as the 'acf' distribution's metadata version (pyproject.toml:3). Inside the action, though, the plugin is installed from the action's own files (action.yml:100), so the installed version always equals the pinned tag; see the unanchored findings.

#### C60 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/review/host.py:20; plugins/arch-compliance/python/acf/baseline.py:28; plugins/arch-compliance/python/acf/review/rollup.py:45`
- reasoning: ReviewHostConfig.baseline_max_age_days is a required field (review/host.py:20), and the baseline file carries generated_at (baseline.py:28). A staleness() function already compares these (review/rollup.py:45, called at :139-145). D7 should reuse it rather than add a second age check.

#### C61 — UNPROVEN
- evidence: `config/architecture/ARCHITECTURE.md:342; hm:config/architecture/ARCHITECTURE.md:5; cy:config/architecture/ARCHITECTURE.md:7`
- reasoning: No declared field names a canonical doctrine file. This repository's ARCHITECTURE.md names none; its only 'canonical' hit (:342) is about implementations. The hosts name one in free prose with differing wording: hm :5 '`GEMINI.md` - the canonical mandates', cy :7 '`.clinerules` - the canonical mandates. ... mirrors'. The acf-setup skill and profiles carry no such convention. acf-doctor would have to scrape prose, and on a host that names no file the check cannot tell the canonical file from a mirror. The spec names no declaration to read.

#### C62 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/repo.py:48; plugins/arch-compliance/python/acf/registry.py:17; plugins/arch-compliance/python/acf/registry.py:20`
- reasoning: ENABLED_REL = .acf/enabled (repo.py:48). CallSite includes hook and posttooluse (registry.py:17), and TIER1_CALL_SITES = ci|precommit|hook|posttooluse (registry.py:18-20). 'Tier-1' is a set of call sites, not a row attribute, so the check reduces to 'no active row declares hook or posttooluse', which is computable through registry.active(HOOK_CALL_SITES).

#### C63 — UNPROVEN
- evidence: `plugins/arch-compliance/skills/acf-setup/SKILL.md:14; plugins/arch-compliance/skills/acf-setup/SKILL.md:225`
- reasoning: The /acf-setup checklist (SKILL.md:14-29) has no adr.yml step; grep finds no 'adr' anywhere in the skill. Step 8 only prints the CI snippet (:225), and nothing writes a workflow. So 'writes both on a new host' assumes two behaviours that do not exist. Setup would need a new step to write adr.yml, including runs_dir and ledger_path, and a step to write or edit the workflow, or else the spec should say it prints them. Adding acf-doctor as the last step is trivially possible in prose. The spec names none of these as new steps.

#### C64 — SURVIVED
- evidence: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:190; plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:16; plugins/arch-compliance/python/acf/adr/ledger.py:76`
- reasoning: commit_sha is `git rev-parse HEAD` captured before dispatch (SKILL.md:190; LedgerRow.commit_sha at ledger.py:76). The spec must be committed and clean (SKILL.md:16-18), so the spec at commit_sha is the reviewed text, and `git diff <commit_sha> HEAD -- <spec>` computes the delta. Caveats: some older hm rows have a null commit_sha, a renamed spec path breaks the lookup, and a commit from a squash-merged branch may be unreachable in another clone.

### Unanchored findings

- **blocking**: D1's dispatch rule counts only full-run rows and routes to the delta review whenever count >= max_full_runs and the last run was BLOCKED. It never reads GateDecision rows, so after an owner_full_rerun decision it runs D2 again instead of the owner's full run. This contradicts D2's 'one more full run' option and the section 6 test 'at the limit after an owner's full-rerun decision runs full once'.
  - evidence: `docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:67`
- **important**: D6's notice tells the user to run `acf-check-llm --call-site <site>`, but acf-check-llm declares no --call-site argument and judges every llm row regardless of site (judge.py:214). The advised command exits with an argparse error.
  - evidence: `plugins/arch-compliance/python/acf/cli_check_llm.py:16`
- **important**: D5 deduplicates blocking reasons in run_detail, but classify_outcome produces the duplicates: rule 1 plus rule 3/3b for one claim (gate.py:174, 205, 222). format_rollup (rollup.py:88) still prints both, and the 2b-ii response record must cover 'every line' of the detail's blocking reasons. The single-owner fix is to emit one reason per claim in classify_outcome.
  - evidence: `plugins/arch-compliance/python/acf/adr/gate.py:221`
- **important**: D4 does not specify how the one-claim re-dispatch answer folds back into the run. It must be a full reviewer payload. Appending it changes len(run.payloads), which is the header's reviewer count; verdicts are keyed last-wins; and its unanchored findings re-enter blocking rule 5.
  - evidence: `plugins/arch-compliance/python/acf/adr/gate.py:134`
- **important**: D7's 'pinned tag differs from installed plugin version' check can never fire when acf-doctor runs through the check-diff action's `doctor: true`. The action installs the plugin from its own pinned files, so the installed version equals the pinned tag by construction. The check works only from a local /acf-setup run.
  - evidence: `.github/actions/check-diff/action.yml:100`
- **important**: max_claims refuses the author on a count the controller produces by judging load-bearing flags. This spec, 11,597 bytes and under max_spec_bytes, drew at least 64 load-bearing claims, so the suggested limit of 30 would refuse the spec that proposes it. The limit measures how finely claims are extracted, not how large the spec is.
  - evidence: `plugins/arch-compliance/skills/adversarial-design-review/claims/extraction.md:60`
- **important**: D2's delta reviewers have no payload contract or truth table. Existing payloads key verdicts by claim id and the sweeper payload requires relationships, two_owner_counts and document_conflicts. 'Is each blocking reason resolved' and the DELTA_RESOLVED / DELTA_BLOCKED outcome have no parser or classifier, while Constraint 6 says Python owns the truth table.
  - evidence: `plugins/arch-compliance/python/acf/adr/contract.py:281`
- **advisory**: D2's delta outcome binds nothing: the owner is asked to clear or re-run whether the result is DELTA_RESOLVED or DELTA_BLOCKED. The review's tokens buy no change in path unless the outcome gates or defaults something.
  - evidence: `docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:73`
- **advisory**: Making the D1 fields required in AdrHostConfig also makes post-merge-housekeeping and responding-to-adversarial-review refuse an un-upgraded host, because both call load_host_config. The shared loader's message does not name /acf-setup as D1 promises.
  - evidence: `plugins/arch-compliance/python/acf/loader.py:76`
- **advisory**: D7's baseline-age check duplicates the existing acf.review.rollup.staleness(), which already compares baseline age against baseline_max_age_days. D7 should call it rather than add a second implementation.
  - evidence: `plugins/arch-compliance/python/acf/review/rollup.py:45`
- **advisory**: /acf-setup writes no adr.yml today and only prints the CI snippet. Section 5's '/acf-setup writes both' needs two new setup steps, and must also collect runs_dir and ledger_path.
  - evidence: `plugins/arch-compliance/skills/acf-setup/SKILL.md:225`

### Looked for but did not find

- A Python reader of the ledger that would choke on a new row shape: none; ledger.py:146-149 says no read-back exists, and post-merge-housekeeping/reference.md:34 forbids parsing.
- A reader that checks a `kind` or `_comment` key: none; the skill snippets skip rows by missing outcome or findings keys.
- A run-detail parser or prior-verdict input that D5 could use: none in acf/adr.
- A `--call-site` flag on acf-check-llm: absent.
- A declared field naming a canonical doctrine file: absent in this repo, the acf-setup profiles, and the hm and cy declarations; prose only.
- An adr.yml-writing step in /acf-setup: absent.
- An exported predicate or structured GateResult field marking restated-citation claims: only private gate.py:87.
- Duplicate (spec_path, commit_sha) full-run rows that would break a last-wins count: hm 6 and cy 5, all superseding corrections (cy rows 62-66 superseded by 72-76).

### Mechanism traces

- **D1 declared limit on full runs (max_full_runs dispatch decision)**
  - invalid state: a spec_path whose ledger full-run rows number >= max_full_runs with the last outcome BLOCKED, about to receive another full dispatch
  - producer: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:394`
  - rung 3 (highest applicable 3); repairs=False
  - hardening rejected because: The block rate did not fall over time in hm (between 2% and 13% of runs cleared in each month), even after the host added authoring rules in response to earlier blocks.
  - spec citation: `docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:67`
- **D1 max_spec_bytes pre-dispatch refusal**
  - invalid state: byte length of the committed spec > max_spec_bytes
  - producer: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:364`
  - rung 3 (highest applicable 3); repairs=False
  - spec citation: `docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:63`
- **D1 max_claims pre-dispatch refusal**
  - invalid state: count of extracted claims with load_bearing == true > max_claims
  - producer: `plugins/arch-compliance/skills/adversarial-design-review/claims/extraction.md:60`
  - rung 3 (highest applicable 2); repairs=False
  - spec citation: `docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:64`
- **D2 delta review (refuter + sweeper on the diff) then owner decision**
  - invalid state: a spec at the full-run limit with last outcome BLOCKED and a committed revision since that run's commit_sha
  - producer: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:394`
  - rung 3 (highest applicable 3); repairs=False
  - spec citation: `docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:71`
- **D3 GateDecision ledger model**
  - invalid state: a spec that left the gate by verification pass or owner clearance, with no machine-readable ledger record (header line or hand-written _comment row only)
  - producer: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:410`
  - rung 1 (highest applicable 1); repairs=False
  - spec citation: `docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:77`
- **D4 re-dispatch of a restated-citation claim once to the same reviewer**
  - invalid state: a load-bearing claim whose verdict is SURVIVED and whose evidence file:line token set equals {spec_citation token} (gate.py:115)
  - producer: `plugins/arch-compliance/python/acf/adr/parser.py:40`
  - rung 5 (highest applicable 2); repairs=False
  - hardening rejected because: It is a reviewer's slip, not a defect of the design.
  - spec citation: `docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:89`
- **D5 summary-first run detail listing each blocking reason once**
  - invalid state: GateResult.blocking_reasons holds two entries for the same claim id (rule 1 and rule 3 or 3b)
  - producer: `plugins/arch-compliance/python/acf/adr/gate.py:221`
  - rung 5 (highest applicable 2); repairs=True
  - spec citation: `docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:93`
- **D6 check-diff notice for active llm rows at the call site**
  - invalid state: an active mandate with detection == 'llm' whose call_sites include the site acf-check-diff is running, where no acf-check-llm run covers that site
  - producer: `cy:config/architecture/mandates.yml:50`
  - rung 5 (highest applicable 3); repairs=False
  - hardening rejected because: It is a notice, not a failure, because a host may run the judge as a separate step.
  - spec citation: `docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:97`
- **D7 acf-doctor host-setup validator (incl. doctor action input)**
  - invalid state: host setup in which, for example, a workflow pins check-diff to a tag != the plugin version, or an active llm row at ci/precommit has no workflow naming acf-check-llm
  - producer: `cy:.github/workflows/arch-compliance.yml:18`
  - rung 5 (highest applicable 3); repairs=False
  - hardening rejected because: No tool reads a host's setup as a whole. Each check (registry load, approval, check-diff) validates its own slice.
  - spec citation: `docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:101`

## Claims

- **C1** [premise]: hm: ledger figures (2026-08-10 to 2026-12-03): 466 full runs on 144 specs, 286M tokens recorded, 92% of runs BLOCKED, 6 specs cleared on their first run, 36 specs ever cleared, 28% of tokens spent on a spec's 4th and later runs, 18% of blocking findings from those runs. Precision figures, reproducible with the spec's section 7 recipe.
  - spec citation: `hm:docs/reviews/adversarial_design_ledger.jsonl`
- **C2** [premise]: cy: ledger figures (2026-11-19 to 2026-12-03, cy: at e01d2cb): 70 full runs on 14 specs, 57M tokens, 96% BLOCKED, 0 specs cleared on their first run, 3 specs ever cleared, 50% of tokens on 4th and later runs, 16% of blocking findings from those runs. Precision figures.
  - spec citation: `cy:docs/reviews/adversarial_design_ledger.jsonl`
- **C3** [premise] [load-bearing]: Specs leave the gate by routes the ledger cannot represent: a user-approved verification pass (recorded only in the spec header, because no ledger model accepts one) and owner clearances (recorded in cy: as hand-written `_comment` ledger rows and spec headers). These off-ledger exits are real and are how most specs leave in both hosts.
  - spec citation: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:410-420`
- **C4** [premise]: Counts behind the off-ledger exits: 80 hm: spec headers record a user-approved verification pass; the cy: owner cleared specs five times. Precision figures.
  - spec citation: `None`
- **C5** [premise]: The hm: block rate did not fall over time: between 2% and 13% of runs cleared in each month August to November 2026 with no trend, even after hm: added authoring rules in response to earlier blocks (hm:AGENTS.md, 'Spec self-review — a fifth check').
  - spec citation: `hm:AGENTS.md`
- **C6** [premise] [load-bearing]: Under current gate rules a SURVIVED verdict whose only evidence repeats the claim's own spec_citation is classified UNPROVEN, and UNPROVEN on a load-bearing claim blocks the run.
  - spec citation: `SKILL.md (Constraints 3) — bare `SKILL.md`; the gate's own SKILL.md is plugins/arch-compliance/skills/adversarial-design-review/SKILL.md`
- **C7** [premise]: In cy: the restated-citation rule produced 20 blocking reasons in 11 runs. Precision figure.
  - spec citation: `None`
- **C8** [premise] [load-bearing]: A run can be BLOCKED with 0 blocking and 0 important findings, on claim verdicts alone, and the run record does not say that this is why (cy: batch 80 v8 is the instance cited).
  - spec citation: `None`
- **C9** [premise] [load-bearing]: The current run detail prints every blocking reason twice: once as a load-bearing claim and once under its family (instance: cy: batch 80 v12 run detail, section 'Blocking reasons').
  - spec citation: `cy:docs/reviews/adr_runs/2026-11-22-batch-80-planning-3-working-list-design_v12_2026-11-22.md`
- **C10** [premise]: Run records are 60 to 93 KB each and hm:docs/reviews is 47 MB. Precision figures.
  - spec citation: `hm:docs/reviews`
- **C11** [premise] [load-bearing]: acf-check-diff runs only rows whose detection is `ast` or `guard`; an active `detection: llm` row is never run by it.
  - spec citation: `plugins/arch-compliance/python/acf/cli_check_diff.py:95`
- **C12** [premise]: cy: declared an active `detection: llm` row with `call_sites: [ci, audit]`, and no cy: workflow ran acf-check-llm, so the row gated nothing for its whole life.
  - spec citation: `None`
- **C13** [premise]: cy: ran seven host rows that re-ran ESLint rules `npm run lint` already enforced on every file; in 158 CI runs they caught nothing lint missed, and none declared an edit-time call site.
  - spec citation: `None`
- **C14** [premise]: cy: pinned the check-diff action to `v0.3.4` while the plugin was at `0.3.8`.
  - spec citation: `None`
- **C15** [premise]: cy:'s doctrine pointed agents to a canonical file that stated RLS wrongly, and that content was mirrored in two more files.
  - spec citation: `None`
- **C16** [premise] [load-bearing]: Deferral (non-goal): both hosts' heaviest documents (hm: a 1.9 MB remediation roadmap; cy: 1.5 MB across two) come from the hosts' own `## Post-merge` declarations, not from any plugin skill, so post-merge bookkeeping is host work and out of scope. Verify the condition still holds: that no plugin skill (e.g. post-merge-housekeeping) prescribes writing those documents.
  - spec citation: `None`
- **C17** [premise]: Deferral (non-goal): measuring escapes is out of scope; 0 of 466 hm: rows and 2 of 79 cy: rows have non-zero `escapes`, and no run has been a holdout. Not load-bearing: the design's mechanisms (D1-D7) are identical whether or not escapes are measured.
  - spec citation: `None`
- **C18** [premise] [load-bearing]: Deferral (non-goal): the ledger header sentence calling the file an efficacy ledger is host data and the host's to change, not the plugin's. Verify: no plugin code or skill writes or regenerates that ledger header/preamble.
  - spec citation: `None`
- **C19** [premise]: The spec's section 7 recipe reproduces the section 1 figures: each host's ledger is at docs/reviews/adversarial_design_ledger.jsonl, full-run rows carry `outcome`, `spec_path`, `commit_sha`, `tokens`, and `findings_by_lens_severity` with a `blocking` count per reviewer, and a later row with the same spec_path+commit_sha supersedes an earlier one.
  - spec citation: `docs/reviews/adversarial_design_ledger.jsonl`
- **C20** [root_cause] [load-bearing]: The gate defines how to re-run (full, blind, 'any doubt is a mechanism revision') and nowhere defines when to stop; that absence is why runs of BLOCKED results have no end.
  - spec citation: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md`
- **C21** [root_cause] [load-bearing]: Blind reviewers re-reviewing a spec that grows each round will always find something new, so a full blind re-run after every revision produces an unbounded BLOCKED tail.
  - spec citation: `None`
- **C22** [root_cause]: cy: batch 80 grew from 47 to 64 claims across its runs. Precision figure.
  - spec citation: `None`
- **C23** [root_cause] [load-bearing]: The classifier (classify_outcome) treats evidence quality as design quality: it converts a reviewer's citation slip (SURVIVED evidence = only the spec's own citation) into UNPROVEN, which blocks as a design defect would.
  - spec citation: `None`
- **C24** [root_cause] [load-bearing]: The ledger models only full runs (`LedgerRow`) and their later amendments (`LedgerAmendment`), so every other way a spec leaves the gate (verification pass, owner clearance) is invisible to it.
  - spec citation: `None`
- **C25** [root_cause] [load-bearing]: No existing tool reads a host's setup as a whole; each existing check (registry load, detector approval, check-diff) validates only its own slice, which is why the misconfigurations in section 1 went unreported.
  - spec citation: `None`
- **C26** [deletion] [load-bearing]: What the design removes: D3 retires the hand-written `_comment` clearance rows and the header-only verification-pass record (the SKILL.md rule that a verification pass writes no ledger record and the header line is the record); D4 removes the direct block on a restated-citation SURVIVED. Otherwise the design only adds. Verify that nothing still reads or depends on what is removed (e.g. readers of `_comment` rows, skills that rely on the header-only record).
  - spec citation: `None`
- **C27** [mandate] [load-bearing]: D1's three new adr.yml fields are required with no default, and a missing one fails loud naming /acf-setup; /acf-setup prints 30000/30/2 only as suggestions. This complies with ARCHITECTURE.md `## Declared, never defaulted`.
  - spec citation: `config/architecture/ARCHITECTURE.md`
- **C28** [mandate] [load-bearing]: D3 appends a new model, GateDecision, to the same ledger file without changing LedgerRow or LedgerAmendment, and this complies with ARCHITECTURE.md `## Frozen ledger format`.
  - spec citation: `config/architecture/ARCHITECTURE.md`
- **C29** [mandate] [load-bearing]: D6 makes an un-run llm row a notice (exit 0), not a failure, and D7 rates most findings WARN; these severities comply with ARCHITECTURE.md `## Fail loud`.
  - spec citation: `config/architecture/ARCHITECTURE.md`
- **C30** [mandate] [load-bearing]: D7's new check-diff action input `doctor: true|false` must be set, and ARCHITECTURE.md `## Declared, never defaulted` already records the check-diff action's inputs, so the new input is recorded there with them.
  - spec citation: `config/architecture/ARCHITECTURE.md`
- **C31** [mandate] [load-bearing]: The 0.4.0 release changes skill prose, so every manifest bumps, as ARCHITECTURE.md `## Release discipline` requires.
  - spec citation: `config/architecture/ARCHITECTURE.md`
- **C32** [mandate]: acf-doctor's messages name no host, complying with ARCHITECTURE.md `## Prose names no host`.
  - spec citation: `config/architecture/ARCHITECTURE.md`
- **C33** [mandate]: The design has no state-machine surface (spec header: 'No state-machine surface').
  - spec citation: `None`
- **C34** [shape_fit] [load-bearing]: D1 extends the existing adr.yml / AdrHostConfig shape (loaded by load_host_config) with three fields; it creates no second place for gate configuration.
  - spec citation: `config/architecture/adr.yml`
- **C35** [shape_fit] [load-bearing]: D3's GateDecision does not partially duplicate LedgerAmendment or LedgerRow: no existing model can express a verification pass, a delta review, or an owner decision, and GateDecision is the only record for those exits.
  - spec citation: `None`
- **C36** [shape_fit] [load-bearing]: D2's delta review reuses the existing refuter and sweeper reviewers and is the existing AGENTS.md interim rule (after a second BLOCKED, a refuter and a sweeper on the changed sections, then the owner decides) moved into the skill, not a second review procedure alongside it.
  - spec citation: `AGENTS.md`
- **C37** [shape_fit] [load-bearing]: acf-doctor creates no second way to do an existing check: none of its seven checks is already performed by an existing command or skill (acf-setup validation, acf-approve, acf-check-diff, architecture-review's baseline handling, scripts/check_installed_skills.py, registry loading).
  - spec citation: `None`
- **C38** [shape_fit] [load-bearing]: D5 restructures the existing run-detail writer (write_run_detail) in place; it introduces no second run-record format.
  - spec citation: `None`
- **C39** [shape_fit] [load-bearing]: D6 places the un-run-row notice inside acf-check-diff, alongside the existing acf-check-llm CLI that takes `--call-site`, rather than adding a separate check.
  - spec citation: `plugins/arch-compliance/python/acf/cli_check_diff.py:95`
- **C40** [sweep]: D7's list of doctrine files harnesses load (AGENTS.md, CLAUDE.md, GEMINI.md, Gemini.md, .clinerules, .cursorrules, .cursor/rules/*.mdc) is complete for the harnesses this plugin supports. Precision of the list; the mechanism is the same with a longer list.
  - spec citation: `None`
- **C41** [sweep]: D7's linter-subprocess check names the complete set of linters a host detector might shell out to (eslint, ruff, flake8, pylint). Precision of the list.
  - spec citation: `None`
- **C42** [sweep] [load-bearing]: Every host misconfiguration listed in section 1 (un-run llm row, lint-duplicating host rows, stale action pin, mirrored doctrine file stating RLS wrongly) is caught by at least one D7 check.
  - spec citation: `None`
- **C43** [mechanism_justification] [load-bearing]: D1's declared cap on full runs is needed rather than hardening the producer (better-authored specs), because hardening by authoring rules did not lower the block rate in hm:.
  - spec citation: `hm:AGENTS.md`
- **C44** [mechanism_justification] [load-bearing]: D1's max_spec_bytes and max_claims pre-dispatch refusals are the producer-side hardening, and refusing (rather than warning) is justified.
  - spec citation: `None`
- **C45** [mechanism_justification] [load-bearing]: D2's delta review (two reviewers on the diff plus the previous blocking reasons, outcomes DELTA_RESOLVED / DELTA_BLOCKED) followed by a mandatory owner decision is needed in place of a further full run or a controller verification pass.
  - spec citation: `None`
- **C46** [mechanism_justification] [load-bearing]: D3 needs a new ledger model rather than widening LedgerRow's outcome Literal or extending LedgerAmendment.
  - spec citation: `None`
- **C47** [mechanism_justification] [load-bearing]: D4's re-dispatch of a restated-citation claim once, to the same reviewer, is needed rather than hardening the reviewer prompts (which already instruct refute-by-default and independent evidence) or treating the restatement as non-blocking.
  - spec citation: `None`
- **C48** [mechanism_justification] [load-bearing]: D5's summary-first run detail is justified by the duplicated blocking reasons and unreadable record size; it promises no size target.
  - spec citation: `None`
- **C49** [mechanism_justification] [load-bearing]: D6 as a notice (not a failure) is justified because a host may run acf-check-llm as a separate step.
  - spec citation: `None`
- **C50** [mechanism_justification] [load-bearing]: D7 as a new CLI (acf-doctor) run by /acf-setup and optionally by the check-diff action is needed rather than extending an existing command.
  - spec citation: `None`
- **C51** [implementability] [load-bearing]: Existing ledger readers skip `_comment` rows today and would skip a row carrying a `kind: gate_decision` discriminator, so appending GateDecision rows breaks no reader (acf.adr ledger code, post-merge-housekeeping, any loader); LedgerRow and LedgerAmendment are extra='forbid'.
  - spec citation: `None`
- **C52** [implementability] [load-bearing]: The controller can count 'the ledger's full runs for the spec path' from existing ledger rows: full-run rows are distinguishable from LedgerAmendment records and from _comment / GateDecision rows, and superseding records for the same spec_path+commit_sha are not double-counted.
  - spec citation: `None`
- **C53** [implementability] [load-bearing]: The D1 limit check can run at the point the spec names ('before step 1 dispatches'), and the max_claims check (which counts load-bearing claims) can run before dispatch even though claims are extracted at step 3.
  - spec citation: `None`
- **C54** [implementability] [load-bearing]: load_host_config / AdrHostConfig is the single parse point for adr.yml, so adding required fields there makes the gate refuse a host that lacks them.
  - spec citation: `config/architecture/adr.yml`
- **C55** [implementability] [load-bearing]: classify_outcome (or its result) distinguishes a restated-citation UNPROVEN from a reviewer's own UNPROVEN, giving the controller a seam to identify exactly which claims D4 re-dispatches.
  - spec citation: `None`
- **C56** [implementability] [load-bearing]: D4's re-dispatch of one claim to 'the same reviewer' is possible under the skill's dispatch contract (each payload is the return value of a dispatch; never send a running reviewer a follow-up message; a contract violation re-dispatches once).
  - spec citation: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md`
- **C57** [implementability] [load-bearing]: write_run_detail can produce 'the verdicts that changed since the previous run' (D5): it has, or can be given, the previous run's verdicts.
  - spec citation: `None`
- **C58** [implementability] [load-bearing]: acf-check-diff can print a per-row notice for active llm rows at the call site within its existing flow; its registry offers active(sites, detection='llm'), and the existing refusal when no ast/guard row is active at the site does not pre-empt the notice.
  - spec citation: `plugins/arch-compliance/python/acf/cli_check_diff.py:95`
- **C59** [implementability] [load-bearing]: The check-diff GitHub action exists with declared inputs to which `doctor` can be added, and acf-doctor can learn 'the installed plugin version' to compare against a workflow's pinned tag.
  - spec citation: `None`
- **C60** [implementability] [load-bearing]: review.yml exists with a baseline date and a `baseline_max_age_days` field that acf-doctor can read.
  - spec citation: `None`
- **C61** [implementability] [load-bearing]: ARCHITECTURE.md names a canonical doctrine file in a form acf-doctor can read, so the 'mirror; make it a pointer' check can tell the canonical file from a mirror.
  - spec citation: `None`
- **C62** [implementability] [load-bearing]: The mandates registry has a Tier-1 concept and `hook` / `posttooluse` call sites, and `.acf/enabled` is a real marker file, as D7's fourth check assumes.
  - spec citation: `None`
- **C63** [implementability] [load-bearing]: /acf-setup can run acf-doctor as its last step and write the three D1 fields and the `doctor:` input on a new host.
  - spec citation: `plugins/arch-compliance/skills/acf-setup/SKILL.md`
- **C64** [implementability] [load-bearing]: D2's diff 'between the last full run's commit and the spec's current commit' is computable: the ledger row's commit_sha is the commit the last full run reviewed.
  - spec citation: `None`
