# Adversarial design review — full detail

Spec: `docs/design/LEAN_GATE_AND_HOST_DOCTOR.md` @ `2ebd6bde5523d88148750cbc5beeff37c4617f49`
Kinds: defect, feature
Outcome: **BLOCKED**
Claims: 65 · Reviewers: 4 · Converged: 4

## Blocking reasons

- load-bearing claim C35 (shape_fit) is REFUTED: I confirmed the selector consumers. Gate 2b-ii (SKILL.md:128-131), step 3's fallback (:184-186), post-merge-housekeeping SKILL.md:350-354 and reference.md:30-34 each select run details by their own copy of the prose rule. prior_runs would be one owner of that selection. The 'reconciled' half fails. D1's cleared branch fires only when a decision's `After run:` line names the latest full run's commit. The existing CLEARED_BY_VERIFICATION_PASS files the spec says it reads as verification_pass decisions carry no `After run:` line. MARGIN_WRAP_v3 has `Over: v2 full run @ <sha>` (line 4) and a bolded `Outcome: **...**` (line 12). SLUG_AUTHORITY_v4 has a plain `Outcome:` on line 3 and the commit only in prose under `**Over:**` (lines 6-7). There are two hand-written shapes, neither with the field the dispatch rule reads, so the existing shape is never matched by the cleared rule. Also, test_adr_skill_invariants.py:173 pins the gate's 2b-ii text '(int(N), <date>)'. The spec names only :122-128 as changing with the selector.
- load-bearing claim C45 (mechanism_justification) is REFUTED: The spec says only that at the limit the gate 'dispatches nothing' and asks the owner (spec:82). It removes AGENTS.md:22-25, the interim rule whose mechanism is 'dispatch only a refuter and a sweeper on the changed sections; then the owner clears' (spec:110). Grepping the spec for 'reduced', 'refuter and a sweeper' and 'why not' finds only D3's justification (spec:125). No sentence justifies dropping the reduced re-review, or choosing against the controller verification pass, at the limit. The claimed written justification does not exist.
- load-bearing claim C51 (mechanism_justification) is UNPROVEN: The spec gives no reason for not extending an existing command or running in the action, only 'It is a local command' (spec:137). Cayenne history shows its one scheduled site, the last step of /acf-setup, misses every motivating instance. The llm row came from the profile at bootstrap 30de27b6 (2026-11-19), before any workflow existed. The ESLint host rows were added later (c01f3270 2026-11-20, e0e36e0b and 5e501271 2026-11-21). The v0.3.4 pin was written by a983c365 on 2026-11-24, outside /acf-setup, when v0.3.4 was the latest tag (v0.3.5 was tagged 2026-11-27). The placement is unjustified, and the evidence argues against it.
- load-bearing claim C53 (implementability) is REFUTED: write_run_detail emits 'Spec: `p` @ `sha`' (run_detail.py:85) and 'Outcome: **X**' (:87), so full runs parse. run_detail.py has no name parser, only the formatter run_detail_path (:34), so parsing is new code. That part is buildable. The hm CLEARED_BY_VERIFICATION_PASS files do not share that shape. MARGIN v3:3 is 'Spec: `path`' with no '@ sha', the sha is on a free-form 'Over:' line (:4), and Outcome is at :12. SLUG v4 puts Outcome at :3 unbolded, uses '**Spec:** `path` (v4)' at :5, and the sha is buried in prose at :7. Neither has an 'After run:' line. prior_runs cannot produce the run commit for these files, so D1's cleared-stop ('a verification_pass decision names the latest full run's commit') can never match them. Reading them as verification_pass decisions is not implementable as specified.
- implementability claim C53 is REFUTED: write_run_detail emits 'Spec: `p` @ `sha`' (run_detail.py:85) and 'Outcome: **X**' (:87), so full runs parse. run_detail.py has no name parser, only the formatter run_detail_path (:34), so parsing is new code. That part is buildable. The hm CLEARED_BY_VERIFICATION_PASS files do not share that shape. MARGIN v3:3 is 'Spec: `path`' with no '@ sha', the sha is on a free-form 'Over:' line (:4), and Outcome is at :12. SLUG v4 puts Outcome at :3 unbolded, uses '**Spec:** `path` (v4)' at :5, and the sha is buried in prose at :7. Neither has an 'After run:' line. prior_runs cannot produce the run commit for these files, so D1's cleared-stop ('a verification_pass decision names the latest full run's commit') can never match them. Reading them as verification_pass decisions is not implementable as specified.
- [hardening] D6's ERROR check fires at the new last step of every /acf-setup on a profile-based host. Both shipped profiles declare llm rows at [ci, audit], and /acf-setup never wires acf-check-llm. The spec hardens only this repo's own row and leaves the producer, the profiles copied at step 5, unchanged. Cayenne had exactly this state at its bootstrap 30de27b6, before any workflow existed. (plugins/arch-compliance/profiles/python-service/mandates.yml:97)

## Absorptions

- SUBSUMED: 'acf.adr.history.prior_runs' shares responsibility "select a spec's run history from runs_dir" with plugins/arch-compliance/skills/post-merge-housekeeping/reference.md:30-34 — prior_runs is the generalized selector. Gate 2b-ii (SKILL.md:128-131), the step-3 fallback (:184-186) and post-merge-housekeeping (SKILL.md:350-354, reference.md:30-34) collapse into calls to it. Their pinned needles (test_adr_skill_invariants.py:122-128 and :173) move together.
- PARTIAL_OVERLAP: 'prior_runs reading CLEARED_BY_VERIFICATION_PASS run-detail-named files as verification_pass decisions' shares responsibility 'read the commit a decision applies to' with hm:docs/reviews/adr_runs/MARGIN_WRAP_FOOTNOTE_COLLISION_v3_2026-08-19.md:4 — Responsibility R is 'the full-run commit a clearance applies to'. New decision files carry it as `After run:`; legacy pass files carry it as `Over: ... @ <sha>` or in prose under `**Over:**`. Either prior_runs parses each legacy shape into the same after_run field, or the spec states that legacy passes count only toward history and never satisfy the cleared branch.
- PARTIAL_OVERLAP: 'D5 check-diff llm notice' shares responsibility 'report active llm rows that check-diff does not run' with plugins/arch-compliance/python/acf/registry.py:130-142 — D5 (per call site, at run time) and D6's ERROR (DIFF_CALL_SITES against the workflow text) share R = 'active llm rows at diff call sites'. Extract one registry helper (e.g. unrun_llm_rows(sites)) that both call, so the selection and the row-id wording have one owner. D5 adds its stderr notice and D6 adds its workflow test.
- PARTIAL_OVERLAP: 'acf-doctor lint-duplication check' shares responsibility "resolve an active host row's detector reference to a located file and read it" with plugins/arch-compliance/python/acf/approval.py:127-143 — R is host-row to RepoTree-located detector file. approval.file_digests hashes the bytes, registry.load_mandates (registry.py:185-197) checks the file exists, and the doctor would scan the text. Extract a shared locator (rows to {rel_path: located Path}). approval hashes, doctor reads utf-8 text, and the registry validates presence.
- SUBSUMED: 'AdrHostConfig.max_full_runs' shares responsibility 'declare host policy values for a gate' with plugins/arch-compliance/python/acf/adr/host.py:19-25 — Extend AdrHostConfig in place and rewrite its docstring, as proposed.
- mechanism 'prior_runs reading CLEARED_BY_VERIFICATION_PASS run-detail-named files as verification_pass decisions' sits at rung 5 when rung 4 applies, with no written justification
- mechanism 'D6 acf-doctor ERROR: llm row at a diff site with no workflow naming acf-check-llm' sits at rung 5 when rung 1 applies, with no written justification
- mechanism 'D6 acf-doctor WARN: host row detector may duplicate lint' sits at rung 5 when rung 2 applies, with no written justification

## Converged findings

- [4 reviewers: compliance, hardening, refuter, sweeper] The legacy hand-written CLEARED_BY_VERIFICATION_PASS files carry no `After run:` line (and no `Spec: ... @ <sha>`), in two different layouts, so prior_runs cannot read them as verification_pass decisions and D1's cleared branch can never match them.
  - evidence: `hm:docs/reviews/adr_runs/MARGIN_WRAP_FOOTNOTE_COLLISION_v3_2026-08-19.md:4`
  - evidence: `hm:docs/reviews/adr_runs/SLUG_AUTHORITY_AND_PROTECTED_BOOK_ROOT_v4_2026-09-02.md:3`
- [2 reviewers: hardening, refuter] D1 drops the interim rule's refuter+sweeper re-review on changed sections at the limit without a written reason.
  - evidence: `AGENTS.md:22`
- [2 reviewers: refuter, sweeper] How gate step 2b-ii behaves once verification passes become decisions is unstated, including whether its BLOCKED response-record stop runs before D1's cleared branch.
  - evidence: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:128`
- [2 reviewers: hardening, refuter] New acf.adr exports change __all__, which test_adr_import_graph.py pins; section 6 does not list that test.
  - evidence: `plugins/arch-compliance/tests/test_adr_import_graph.py:51`

## refuter

### Claim verdicts

#### C1 — SURVIVED
- evidence: `hm:docs/reviews/adversarial_design_ledger.jsonl:61; docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:178`
- reasoning: Re-ran recipe 7.1 read-only over the hm snapshot ledger. Output: 461 runs on 145 specs, dates 2026-08-10 to 2026-12-03, 287.10M tokens, 93.28% BLOCKED, 6 first-run clears, 31 ever cleared, 28.01% of tokens and 18.16% of blocking findings on 4th+ runs. Every figure matches.

#### C2 — SURVIVED
- evidence: `cy:docs/reviews/adversarial_design_ledger.jsonl:24; docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:178`
- reasoning: Re-ran recipe 7.1 over the cy snapshot ledger. Output: 70 runs on 14 specs, 2026-11-19 to 2026-11-29, 56.64M tokens, 95.71% BLOCKED, 0 first-run clears, 3 ever cleared, 50.06% of tokens and 16.0% of blocking findings on 4th+ runs. All match.

#### C3 — SURVIVED
- evidence: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:410-420; plugins/arch-compliance/python/acf/adr/ledger.py:88; plugins/arch-compliance/python/acf/adr/ledger.py:155; hm:docs/reviews/adversarial_design_ledger.jsonl:61; cy:docs/reviews/adversarial_design_ledger.jsonl:51; cy:docs/reviews/adversarial_design_ledger.jsonl:55`
- reasoning: LedgerRow's outcome Literal (ledger.py:88) lacks CLEARED_BY_VERIFICATION_PASS, and both models are extra=forbid (ledger.py:72 and :155). hm ledger line 61 is a hand-written row with outcome CLEARED_BY_VERIFICATION_PASS and route controller_verification_pass. cy lines 51 and 55 are _comment objects that each begin 'Owner clearance, not a review run'. In the hm snapshot, 84 docs files carry a verification-pass Adversarial review header.

#### C4 — SURVIVED
- evidence: `hm:AGENTS.md:45; hm:docs/reviews/adversarial_design_ledger.jsonl:61`
- reasoning: Recipe 7.3 gives 2026-08 8.5%, 09 0.0%, 10 3.6%, 11 10.2%. git log -S 'fifth check' finds 1ac5ddc1 (2026-08-24) as the first commit; it added the rule to CLAUDE.md, and 704abb41 moved it to AGENTS.md on 2026-12-02. Splitting runs at 2026-08-24 gives 8.4% clears before (95 runs) and 6.3% after (366 runs), so the rate did not rise. Caveats: November's 10.2% is above August's 8.5%, and the table omits December (25.0%, 12 runs).

#### C5 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/adr/gate.py:115; plugins/arch-compliance/python/acf/adr/gate.py:167-172`
- reasoning: The function returns evidence_tokens == {citation_token}, only for SURVIVED verdicts with a citation (gate.py:111-115). Rule 1, which iterates load-bearing claims only, appends the 'merely restates' blocking reason when it fires (gate.py:157-172).

#### C6 — SURVIVED
- evidence: `cy:docs/reviews/adr_runs/2026-11-22-batch-80-planning-3-working-list-design_v12_2026-11-22.md:11; cy:docs/reviews/adr_runs/2026-11-20-batch-62-planning-1-design_v11_2026-11-21.md:13`
- reasoning: Ran recipe 7.4 over the cy snapshot adr_runs, excluding _response_ files and counting only lines under '## Blocking reasons'. Result: 20 lines in 11 files.

#### C7 — SURVIVED
- evidence: `plugins/arch-compliance/skills/adversarial-design-review/reviewers/compliance.md:33; plugins/arch-compliance/skills/adversarial-design-review/reviewers/sweeper.md:68; plugins/arch-compliance/skills/adversarial-design-review/reviewers/hardening.md:131; plugins/arch-compliance/skills/adversarial-design-review/reviewers/refuter.md:34`
- reasoning: All four reviewer prompts carry the 'uncorroborated restatement' paragraph. git log -S shows it present since 369a3f0 (2026-10-12), before every cy run (2026-11-19 onward), which supports the 'prompt text alone has not prevented it' inference.

#### C8 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/adr/gate.py:175; plugins/arch-compliance/python/acf/adr/gate.py:205; plugins/arch-compliance/python/acf/adr/gate.py:222; cy:docs/reviews/adr_runs/2026-11-22-batch-80-planning-3-working-list-design_v12_2026-11-22.md:11-14`
- reasoning: Rule 1 appends a reason for a load-bearing claim that is REFUTED or UNPROVEN (gate.py:174-178). Rules 3 and 3b then loop again with no exclusion and append for REFUTED mandate (gate.py:200-207) and adverse implementability (gate.py:217-225) claims. The cy v12 detail shows C46 and C60 each listed twice (lines 12/13 and 14/15 of that file). Duplicates arise only for load-bearing claims.

#### C9 — SURVIVED
- evidence: `cy:docs/reviews/adversarial_design_ledger.jsonl:24; plugins/arch-compliance/python/acf/adr/run_detail.py:82-95; plugins/arch-compliance/python/acf/adr/contract.py:347-352`
- reasoning: cy ledger line 24 is outcome BLOCKED with every lens at blocking 0. GateResult has only outcome, blocking_reasons and absorptions (contract.py:347-352). render_run_detail's header prints Spec/Kinds/Outcome/Claims counts and then the reasons list, with no one-line reason.

#### C10 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_check_diff.py:94-99; plugins/arch-compliance/python/acf/cli_check_diff.py:139-140; plugins/arch-compliance/python/acf/registry.py:137-142`
- reasoning: The refusal guard tests only detection ast/guard. _scan_changed selects rows by builtin or host detector id (cli_check_diff.py:139-140); grep finds no llm reference in cli_check_diff.py, and llm detectors are not in KNOWN_DETECTORS (detectors/__init__.py). An llm row is never run.

#### C11 — SURVIVED
- evidence: `cy:config/architecture/mandates.yml:50; cy:config/architecture/mandates.yml:53; cy:.github/workflows/arch-compliance.yml:18`
- reasoning: soft.react-boundaries is detection: llm (:50), call_sites [ci, audit] (:53), status partial, which is active because only 'unenforced' is inactive (registry.py:65-66). cy has only arch-compliance.yml and ci.yml, and grep for check-llm/check_llm under cy .github returns nothing. arch-compliance.yml:18 is the check-diff action.

#### C12 — SURVIVED
- evidence: `config/architecture/mandates.yml:135; config/architecture/mandates.yml:138; .github/workflows/ci.yml:88; plugins/arch-compliance/python/acf/registry.py:18`
- reasoning: soft.fail-loud is detection: llm (:135), call_sites [ci, audit] (:138), status partial, so active. ci.yml is the only workflow, and grep for check-llm over .github (including actions/) is empty. DIFF_CALL_SITES includes ci (registry.py:18), so the proposed D6 check would return ERROR.

#### C13 — SURVIVED
- evidence: `cy:config/architecture/mandates.yml:95; cy:config/architecture/mandates.yml:246; cy:config/architecture/detectors/eslint_rules.py:61-62; cy:config/architecture/detectors/eslint_rules.py:129-130`
- reasoning: Seven rows name eslint_rules.py callables, at mandates.yml lines 95, 153, 172, 197, 211, 226 and 246. All are ast or guard and enforced. Three are [ci, precommit, audit]; four are [ci, precommit]; none has hook or posttooluse. Both _hits and _guard_hits run node eslint.js through subprocess.run.

#### C14 — SURVIVED
- evidence: `cy:.github/workflows/arch-compliance.yml:18; plugins/arch-compliance/.claude-plugin/plugin.json:3; pyproject.toml:3`
- reasoning: The workflow pins check-diff@v0.3.4. plugin.json and pyproject both say 0.3.8.

#### C15 — SURVIVED
- evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:299; plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:313-314`
- reasoning: 'Update them, with dates.' is at :299, and 'Each item gets **written into the durable tracking target**' is at :313-314. The deferral does not touch D1-D7.

#### C16 — SURVIVED
- evidence: `hm:docs/reviews/adversarial_design_ledger.jsonl:61`
- reasoning: The same read-only pass over the hm ledger counted outcomes outside LEGAL as {CLEARED_BY_VERIFICATION_PASS: 8}, and LEGAL outcomes lacking commit_sha as {CLEARED: 1}. Recipe 7.1's filter excludes both.

#### C17 — SURVIVED
- evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/reference.md:26-27; plugins/arch-compliance/python/acf/adr/ledger.py:132; plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:350-354`
- reasoning: reference.md says such passes write no LedgerRow, and LedgerAmendment matches on spec_path + commit_sha (:27). The proposed GateDecision is a separate model with run_commit_sha and no commit_sha, so the sentence stays literally true. The decision filename shape _v<N>_decision_<date> does not match the dispatch selector's <STEM>_v<N>_<YYYY-MM-DD>.md.

#### C18 — SURVIVED
- evidence: `plugins/arch-compliance/skills/responding-to-adversarial-review/SKILL.md:208-217; plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:128-131`
- reasoning: Searched the gate SKILL.md for limit, at most, maximum, cap and third run: there is no run bound. Step 2b-ii only checks for a response record. §5 'Stop conditions' are 'Consider ...' heuristics, and the gate SKILL.md does not reference §5. With no cap, 4th+ runs exist: 28.0% of hm tokens and 50.1% of cy tokens.

#### C19 — SURVIVED
- evidence: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:231-235; plugins/arch-compliance/python/acf/exceptions.py:45; plugins/arch-compliance/python/acf/adr/gate.py:167-172`
- reasoning: The only re-dispatch text in the gate skill is under ReviewerContractViolationError (grep for re-dispatch finds only :234). classify_outcome turns a restatement straight into a blocking reason with no retry.

#### C20 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/adr/ledger.py:72; plugins/arch-compliance/python/acf/adr/ledger.py:155; plugins/arch-compliance/python/acf/adr/ledger.py:88`
- reasoning: The only classes in ledger.py are LedgerRow (:64) and LedgerAmendment (:132), both ConfigDict(extra='forbid'). LedgerRow's outcome Literal has no verification-pass value, and the amendment carries no outcome.

#### C21 — SURVIVED
- evidence: `pyproject.toml:19-22; plugins/arch-compliance/python/acf/cli_check_diff.py:92-99`
- reasoning: [project.scripts] lists only acf-allow, acf-approval-status, acf-check-diff and acf-check-llm. check-diff loads the registry for one --call-site and refuses per site. acf-approve is a skill, not a console script. No script reads the setup as a whole.

#### C22 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/adr/gate.py:167; plugins/arch-compliance/tests/test_adr_gate.py:204-210; plugins/arch-compliance/tests/test_adr_gate.py:513-526; AGENTS.md:22`
- reasoning: _is_uncorroborated_citation_copy is referenced only in gate.py (lines 87 and 167); no test imports it. No test pins the gate SKILL.md 410-420 paragraph, the Frozen-ledger sentence or the AGENTS.md two-run rule. Rule-3/3b tests use any(...) or non-load-bearing claims; the only count assertion (test_adr_gate.py:152) concerns orphan ids. 'Two full gate runs' appears only at AGENTS.md:22 and in docs/. The new public export is a separate problem, filed as an unanchored finding.

#### C23 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:268; plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:410; docs/plans/PLAN_GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:377`
- reasoning: Over the whole repo, git grep -n -i 'verification pass writes no' hits exactly those two lines under config/plugins/AGENTS.md. The rest are under docs/: design, plans, reviews and the antigravity_probe.py evidence script. git grep antigravity_probe over tests, plugins/arch-compliance/tests, .github and scripts exits 1 (no hits).

### Unanchored findings

- **important**: D1 says hm-style run-detail-named CLEARED_BY_VERIFICATION_PASS files are read as verification_pass decisions, but D1's clearance rule keys on an 'After run:' line those files do not have (they carry 'Over: v2 full run @ <sha>', and their Spec: line has no '@ sha'). A host spec already cleared by such a pass therefore never matches the clearance branch and falls through to the allowance check or a new full run.
  - evidence: `hm:docs/reviews/adr_runs/MARGIN_WRAP_FOOTNOTE_COLLISION_v3_2026-08-19.md:4`
- **important**: Exporting restated_citation_claims (and any new GateDecision/decision_path/prior_runs export) from acf.adr breaks test_public_surface_is_complete, which pins set(adr.__all__) == EXPECTED_SURFACE. Neither the spec nor its §6 test list mentions updating it.
  - evidence: `plugins/arch-compliance/tests/test_adr_import_graph.py:51`
- **important**: Gate step 2b-ii prose treats CLEARED_BY_VERIFICATION_PASS run-detail-shaped files as run details for re-run selection. The spec moves step 2b-ii onto prior_runs, which reclassifies those files as decisions; whether 'latest run detail' then means latest full run is not stated for 2b-ii's BLOCKED-response-record check.
  - evidence: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:140-141`
- **advisory**: D1 says it replaces AGENTS.md:22-25, but the interim rule also prescribes a refuter+sweeper dispatch on changed sections after the second BLOCKED. D1 drops that step and goes straight to the owner. Also, the decision filename's <N> (the latest run's N or N+1) is unspecified, and that matters for (int(N), date) ordering and step 11's version fallback.
  - evidence: `AGENTS.md:23`

### Looked for but did not find

- any test or non-docs file importing _is_uncorroborated_citation_copy
- any test pinning the gate SKILL.md 410-420 paragraph, 'is the record', or the step-6 re-dispatch sentence
- any acf-check-llm / check_llm reference under this repo's .github (workflows or actions) or cy's .github
- any run cap, 'at most', 'maximum' or 'limit' on full runs in adversarial-design-review/SKILL.md
- a third ledger model class in acf/adr/ledger.py besides LedgerRow and LedgerAmendment
- a console script in pyproject.toml beyond acf-allow, acf-approval-status, acf-check-diff and acf-check-llm
- a test asserting blocking_reasons counts for load-bearing mandate/implementability claims that D4 would change
- any reference to antigravity_probe in tests, plugins/arch-compliance/tests, .github or scripts

## compliance

### Claim verdicts

#### C24 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/adr/host.py:19-25; plugins/arch-compliance/python/acf/review/host.py:30; docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:151`
- reasoning: Doctrine (ARCHITECTURE.md:212-214): 'no default stands in for a missing declaration, and a missing declaration fails loud'. Today AdrHostConfig's two fields are required with no default (host.py:24-25) under extra=forbid. D1 adds max_full_runs the same way: required, ge=1, no default. Naming /acf-setup in the message has a working precedent: the review loader passes it through `subject` (review/host.py:30), so the shared loader needs no change. D7 prints 2 only as a suggestion and has the user write the value. No default re-enters.

#### C25 — SURVIVED
- evidence: `config/architecture/mandates.yml:204; plugins/arch-compliance/python/acf/adr/ledger.py:188-213; docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:108`
- reasoning: The section (ARCHITECTURE.md:267-269) freezes LedgerRow and LedgerAmendment fields only: they change 'only through a spec and a gate run'. The row title says the same (mandates.yml:204). GateDecision is a new model and leaves both existing models untouched. It is appended through _append_json_line, which only opens in append mode and never truncates (ledger.py:207), so the ledger stays append-only. The section's verification-pass sentence takes its source from SKILL.md:410-420. The spec replaces that sentence and that paragraph together (spec:108-109), and does so by spec and gate run.

#### C26 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/repo.py:27-48; plugins/arch-compliance/python/acf/repo.py:138-145; docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:145`
- reasoning: The doctrine makes acf.repo the one declaration of host locations and RepoTree the one place a path string becomes a location (ARCHITECTURE.md:117-129). Host-relative constants live in repo.py as Path values (CONFIG_DIR, ADR_REL, REVIEW_REL, ...). A WORKFLOWS_REL constant beside them, resolved with RepoTree.directory, fits the rule. Files walked beneath that directory are covered by RepoTree.key (repo.py:143-145). The claim is limited to the workflows directory and holds for it. The detector-path gap is filed separately.

#### C27 — UNPROVEN
- evidence: `docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:68; docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:145; config/architecture/ARCHITECTURE.md:293-294`
- reasoning: Doctrine: 'every file read of prose declares its encoding'. The design states encoding='utf-8' for prior_runs's reads (spec:68) and for acf-doctor's detector-module reads (spec:145). It does not state an encoding for acf-doctor's other reads: the workflow files it scans for `acf-check-llm` and for the check-diff action pin. The claim covers all of acf-doctor's reads, but the design only establishes it for the detector modules.

#### C28 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/adr/contract.py:129; plugins/arch-compliance/python/acf/adr/ledger.py:75-76; docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:100`
- reasoning: The POSIX section (ARCHITECTURE.md:59-66) says this plugin's persisted path fields refuse a backslash through PosixStr (contract.py:129). LedgerRow already types spec_path and commit_sha as PosixStr (ledger.py:75-76). GateDecision types spec_path, run_commit_sha and decision_commit_sha the same way (spec:100), so it follows the convention.

#### C29 — SURVIVED
- evidence: `plugins/arch-compliance/tests/test_adr_code_portability.py:7-18; config/architecture/mandates.yml:181-190; docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:143`
- reasoning: Doctrine (ARCHITECTURE.md:254-255): runtime messages name no host repository, path or section. Today the portability test scans only acf/adr/*.py (test:7,14). The new acf.adr.history module falls inside that scan automatically. cli_doctor.py lives outside acf/adr, so the scan has to be extended to reach it, and the spec says it will be. The quoted doctor messages (spec:141-143) and the D5 notice name tools and sites only, never a host.

#### C30 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:333-336; plugins/arch-compliance/.claude-plugin/plugin.json:3; pyproject.toml:3`
- reasoning: Release discipline requires a skill-prose change to bump the version in three plugin.json files plus pyproject.toml (ARCHITECTURE.md:306-309), and requires the merger to tag `v<version>` (ARCHITECTURE.md:333-334). All four manifests currently read 0.3.8. The spec bumps 'every manifest' the section lists to 0.4.0 and tags the release (spec:161).

#### C31 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_check_diff.py:94-100; config/architecture/ARCHITECTURE.md:206; docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:133`
- reasoning: The section documents that acf-check-diff runs only active rows at the chosen site and refuses a site with no active ast/guard row (ARCHITECTURE.md:160-162). D5 adds a stderr notice before that refusal (cli_check_diff.py:94-100), leaves exit codes alone, and still refuses. That is a change in documented behaviour, so adding a sentence to the section is right. The trust boundary governs running host code; 'load_mandates never imports host code' (ARCHITECTURE.md:206). Reading detector source as text without importing it runs no host code and needs no approval.

#### C32 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:90-94; config/architecture/mandates.yml:117-126; docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:9`
- reasoning: The spec's quotation matches the real text: 'writes to a state field must call a named validator in the same function scope'. The doctrine says 'this repository has no state field', and the fsm.transition-guard row is unenforced for that reason (mandates.yml:117,126). The design writes append-only decision files and ledger rows, and recomputes the dispatch decision from them on every run. It never updates a mutable state field.

#### C33 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/registry.py:130-142; plugins/arch-compliance/python/acf/adr/run_detail.py:34-44; plugins/arch-compliance/python/acf/adr/gate.py:294`
- reasoning: Lifted rule (ARCHITECTURE.md:341-343): one canonical implementation per shared operation. Each owner the claim names holds:
- D5 and D6 both reuse MandateRegistry.active(..., detection='llm') (registry.py:130-142); neither re-implements it.
- decision_path sits beside run_detail_path, which owns the run filename (run_detail.py:34-44).
- classify_outcome is GateResult's only package producer (gate.py:294).
- prior_runs replaces the gate's and post-merge-housekeeping's separate prose selectors (SKILL.md:129-130, post-merge-housekeeping/SKILL.md:351-352).
The items listed hold. The dispatch rule itself is left without an owner; that is filed separately.

### Unanchored findings

- **important**: D1 reads hand-written run-detail-named CLEARED_BY_VERIFICATION_PASS files as verification_pass decisions, but those files have no 'After run:' line and no 'Spec: ... @ <sha>' line (the cited example gives the commit only on an 'Over:' line). D1's cleared check needs the decision's 'After run:' line to name the latest full run's commit, so the legacy shape can never clear a spec. How prior_runs handles the missing field is also left open: silently drop the file or fail loud. Separately, keeping this host-specific legacy read path permanently, next to the new decision file, is a compatibility path the No shims section would expect the spec to justify.
  - evidence: `hm:docs/reviews/adr_runs/MARGIN_WRAP_FOOTNOTE_COLLISION_v3_2026-08-19.md:4`
- **important**: No package function is named as the owner of the dispatch rule: allowance = max_full_runs + owner_full_rerun count, the cleared check, and the ask-the-owner branch. §6 tests 'the dispatch rule', so it is either written once in skill prose and again in a test, or it needs a named package function. The spec names only prior_runs (the history selector), not the decision procedure. This is the doctrine's high-frequency miss 'A check re-implemented in a test or a skill instead of consumed from the package', under ## Single point of definition.
  - evidence: `docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:78`
- **advisory**: prior_runs returns only run-detail-named files whose Outcome is BLOCKED, CLEARED or CLEARED_WITH_ABSORPTIONS. The spec does not say what happens to a file with that name but a missing, malformed or other Outcome. Silently dropping it would undercount full runs and quietly raise the allowance; ## Fail loud governs this case.
  - evidence: `docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:70`
- **advisory**: D6 resolves the workflows directory through RepoTree but does not say how it turns each host row's detector `<path>.py` into a file before reading it as text. ## One owner for host paths requires RepoTree.file, as load_mandates already does (registry.py:185-187); a direct `repo / rel_path` join would breach test_repo_tree_guard.
  - evidence: `plugins/arch-compliance/python/acf/registry.py:185-187`
- **advisory**: D6's pin check compares a workflow's action tag with importlib.metadata.version('acf'). Release discipline tags releases `v<version>`, which hosts pin (for example `@v0.3.4`), while the distribution reports `0.3.8` with no prefix. The spec does not say the 'v' prefix is normalized, so a literal comparison would WARN on every correctly pinned host.
  - evidence: `config/architecture/ARCHITECTURE.md:333-334`

### Looked for but did not find

- ## High-frequency misses, 'A default that re-enters for a declared value': max_full_runs is required with no default; GateResult.summary = '' is a model field, not a host declaration.
- ## High-frequency misses, 'A host name in skill prose or a runtime message': the quoted acf-doctor and D5 messages name no host. The hm:/cy: citations appear only in the spec.
- ## High-frequency misses, 'A stdlib mixin on an exception class' / ## One base exception: the design introduces no named exception class.
- ## High-frequency misses, 'A subprocess text call without an encoding': acf-doctor uses importlib.metadata and file reads only; no subprocess is introduced.
- ## No shims (type escape hatches and hasattr): no `any` or hasattr probing is proposed. The legacy-shape read path is filed as a finding.
- ## Build artifacts, ## Fail-loud ratchet, ## Façade sinks, ## React boundaries: not touched by this design.
- ## Scoped refactor: the changes stay inside the gate package, check-diff, a new CLI and the affected skills; no unrelated module is pulled in.
- ## Post-merge: no host operational declaration changes. post-merge-housekeeping's dispatch_commit_sha selection is covered by C33.
- ## Declared text decoding, subprocess half: there is no new subprocess. The file-read half is covered by C27.

### Unstated mandates

- ## No completeness claims: the doctrine's first high-frequency miss. D2's 'Every reader of the ledger, found by behaviour' (spec:102) rests on a docstring (ledger.py:4-6) and a hand list, not a re-runnable recipe. Unlike the load_host_config and 'verification pass writes no' claims, which do carry recipes, it is load-bearing for 'GateDecision rows break no reader'. The spec never names this section.
- ## Soft fail-loud smells: D6 moves the soft.fail-loud row (arch_anchor '## Soft fail-loud smells') to call_sites [audit] (spec:147). The spec changes that section's row without naming the section or saying the judge still reaches it through `auditor: fail-loud`.
- ## Live consumers: D3 exports restated_citation_claims, and D1/D2 add prior_runs, decision_path and GateDecision as new public exports. The section requires each export to have a live call site in the package, a hook or a skill. The spec names consumers for each but never cites the section, so no reviewer checks that the gate skill actually calls restated_citation_claims rather than only the tests calling it.

## sweeper

### Claim verdicts

#### C34 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/adr/__init__.py:24, plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:36, plugins/arch-compliance/python/acf/repo.py:37`
- reasoning: Searched by behaviour for any other reader or declarer of gate configuration (ADR_REL, AdrHostConfig, runs_dir:, adr.yml, max_full_runs) across the tree outside docs. The only store is ADR_REL (repo.py:37), loaded through AdrHostConfig and load_host_config. It is re-exported at acf/adr/__init__.py:24 and consumed by the skills (gate SKILL.md:36 and the others). review.yml is a different gate's store (/architecture-review), so it is ADJACENT. Adding max_full_runs to AdrHostConfig extends the one store and does not fork it.

#### C35 — REFUTED
- evidence: `hm:docs/reviews/adr_runs/MARGIN_WRAP_FOOTNOTE_COLLISION_v3_2026-08-19.md:4, hm:docs/reviews/adr_runs/SLUG_AUTHORITY_AND_PROTECTED_BOOK_ROOT_v4_2026-09-02.md:3, plugins/arch-compliance/tests/test_adr_skill_invariants.py:173`
- reasoning: I confirmed the selector consumers. Gate 2b-ii (SKILL.md:128-131), step 3's fallback (:184-186), post-merge-housekeeping SKILL.md:350-354 and reference.md:30-34 each select run details by their own copy of the prose rule. prior_runs would be one owner of that selection. The 'reconciled' half fails. D1's cleared branch fires only when a decision's `After run:` line names the latest full run's commit. The existing CLEARED_BY_VERIFICATION_PASS files the spec says it reads as verification_pass decisions carry no `After run:` line. MARGIN_WRAP_v3 has `Over: v2 full run @ <sha>` (line 4) and a bolded `Outcome: **...**` (line 12). SLUG_AUTHORITY_v4 has a plain `Outcome:` on line 3 and the commit only in prose under `**Over:**` (lines 6-7). There are two hand-written shapes, neither with the field the dispatch rule reads, so the existing shape is never matched by the cleared rule. Also, test_adr_skill_invariants.py:173 pins the gate's 2b-ii text '(int(N), <date>)'. The spec names only :122-128 as changing with the selector.

#### C36 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/adr/ledger.py:44-47, plugins/arch-compliance/python/acf/adr/ledger.py:157-158, plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:287-299`
- reasoning: A full run writes two records: the run detail at step 9b (SKILL.md:287-299) and a LedgerRow at step 10 (:301-325). The decision pair copies that pattern. The supersession key in the preamble is spec_path+commit_sha (ledger.py:44-47). LedgerAmendment's identity is spec_path+commit_sha plus counters (ledger.py:157-166). A GateDecision with neither commit_sha nor outcome cannot be matched by either rule, and it carries no counters, so it does not duplicate LedgerAmendment. _append_json_line (ledger.py:188-220) and _validate_iso_date (:174) are already the shared append and date code, so no second writer is added.

#### C37 — SURVIVED
- evidence: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:234-235, plugins/arch-compliance/python/acf/adr/gate.py:167`
- reasoning: The only re-dispatch rule in the gate is SKILL.md:234-235. I searched for other retry or re-dispatch prose ('re-dispatch', 'once with the same inputs') and found no second one. The trigger-2 predicate is the private function gate.py:87-115, whose only caller is classify_outcome rule 1 (gate.py:167). Exporting it as restated_citation_claims leaves one predicate with two consumers (the step-6 trigger and rule 1), not a second copy. D3 folds both triggers into one budget.

#### C38 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/adr/contract.py:347-352, plugins/arch-compliance/python/acf/adr/rollup.py:84-88, plugins/arch-compliance/python/acf/adr/run_detail.py:93-96`
- reasoning: GateResult's docstring already says 'so the roll-up never re-derives them' (contract.py:348). Today both renderers read result.blocking_reasons verbatim and compute no summary (rollup.py:84-88, run_detail.py:93-96). A summary set once in classify_outcome and printed by both follows that existing pattern. The duplicate reason comes from rule 1 (gate.py:157-178) and again from rule 3/3b (:199-225) for the same claim, so fixing it in the producer is correct. Step 10's claim-verdict counts (SKILL.md:345-348) measure something different and stay (ADJACENT).

#### C39 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/registry.py:130-142, plugins/arch-compliance/skills/acf-setup/SKILL.md:246-249, plugins/arch-compliance/python/acf/cli_check_diff.py:94-100`
- reasoning: No existing command or skill checks these three conditions. I grepped the package and tests for workflow reads (.github, workflows): none in the package. Version-pin checks (check-diff@, importlib.metadata): only tests/test_acf_setup_wiring.py:53, which asserts the setup skill's snippet text, not a host workflow. acf-setup only prints `@v<version>` (SKILL.md:246-249). Lint-text scans: none. check-diff's refusal (cli_check_diff.py:94-100) checks ast/guard presence, not unrun llm rows. The llm check does use registry.active(..., detection='llm'). Note that after this design lands, D5 and D6 both own reporting unrun llm rows (see relationships).

#### C40 — SURVIVED
- evidence: `plugins/arch-compliance/skills/acf-setup/SKILL.md:143, plugins/arch-compliance/skills/acf-setup/SKILL.md:323`
- reasoning: Step 6b writes review.yml (SKILL.md:143-176). Step 6c already exists (:178), so 6d is the next free label. No step in acf-setup writes or names adr.yml (grep 'adr.yml' finds no hit in the skill). Step 10's path list (:323) has no adr.yml today. Step 6d would be the only adr.yml writer in setup.

#### C41 — SURVIVED
- evidence: `cy:config/architecture/detectors/eslint_rules.py:44, cy:config/architecture/detectors/eslint_rules.py:61`
- reasoning: Census of every host-row detector file. cy: one file, eslint_rules.py, runs ESLint in a subprocess (:44, :61-69) and matches 'eslint' (true positive). hm: every host row points at scripts/ci/arch_compliance/host_ast_detectors.py or host_guards.py, and neither contains eslint/ruff/flake8/pylint (no false positive). This repo has no host rows. The list is precise on today's census. Caveat: the match is on text, so a detector carrying a '# pylint: disable' comment would fire falsely. None does today.

#### C42 — SURVIVED
- evidence: `plugins/arch-compliance/skills/responding-to-adversarial-review/SKILL.md:197-198, plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:350-354, tests/test_self_host.py:36`
- reasoning: Searched by behaviour (ledger_path, adversarial_design_ledger, findings_by_lens_severity, open of the ledger) across the tree outside docs. Python: only ledger.py writes it. tests/test_self_host.py:36 compares the declared path string and never opens the file. test_adr_ledger.py reads only files it writes itself. Skills: responding :49-53 filters by findings_by_lens_severity and :197-198 by outcome+tokens, and GateDecision lacks both keys. The gate re-reads the last line at :335-339 and has the worktree merge rule at :350-354. SECURITY.md:20 and README.md:121 only name the path. No other reader exists.

#### C43 — SURVIVED
- evidence: `plugins/arch-compliance/tests/test_adr_host.py:11, plugins/arch-compliance/tests/test_adr_host_acceptance.py:31, plugins/arch-compliance/skills/responding-to-adversarial-review/SKILL.md:196`
- reasoning: Grep of 'load_host_config(' outside docs returns exactly host.py:28; gate SKILL.md:36; post-merge-housekeeping SKILL.md:346; responding SKILL.md:48 and :196; test_adr_host.py:25,34,51,57,67; test_adr_host_acceptance.py:80; tests/test_self_host.py:34. I also searched by behaviour for writers of adr.yml text. The valid fixtures are test_adr_host.py:11 and test_adr_host_acceptance.py:31. The invalid parametrized cases at test_adr_host.py:43-45 stay invalid without max_full_runs. No other test writes ADR_REL.

### Unanchored findings

- **important**: D1 runs its dispatch rule after step 2b-ii, and 2b-ii on a BLOCKED latest full run first requires a full response record or stops. The owner-clear path at the limit, and every later invocation after an owner_cleared decision, therefore hit 2b-ii's response-record stop before D1's 'stop: cleared' branch. The spec also does not say how 2b-ii's 'any cleared variant (including CLEARED_BY_VERIFICATION_PASS)' branch changes now that verification passes are decisions rather than full runs.
  - evidence: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:133-143`
- **advisory**: D6's lint check adds a fourth place that resolves an active host row's detector reference to a located file (registry.py:185-197, approval.py:130-140 and detectors/host.py:78 already do it) instead of reusing one of them.
  - evidence: `plugins/arch-compliance/python/acf/approval.py:127-143`
- **advisory**: README.md states the adr.yml contract as the two fields (runs_dir, ledger_path). The spec makes max_full_runs required but does not list README.md among the documents it changes.
  - evidence: `README.md:121`
- **advisory**: The gate's failure-mode table lists every 2b-ii stop with its 'no ledger row' consequence. D1's new 'dispatch nothing, ask the owner' exit and the decision write are not added there.
  - evidence: `plugins/arch-compliance/skills/adversarial-design-review/reference.md:43-45`

### Looked for but did not find

- A second store of gate configuration: grep ADR_REL|AdrHostConfig|adr.yml|max_full_runs outside docs (only repo.py:37 / host.py)
- A Python reader of the ledger file: grep ledger_path|adversarial_design_ledger|findings_by_lens_severity in plugins/arch-compliance/python and tests (only ledger.py writes; test_self_host compares the string)
- An existing workflow or version-pin check: grep '.github|workflows' in the package, 'check-diff@|importlib.metadata' tree-wide (only the setup-snippet text test)
- A false positive for the lint list in host detectors: grep eslint|ruff|flake8|pylint over hm scripts/ci/arch_compliance and cy config/architecture/detectors (cy eslint_rules.py only)
- A second re-dispatch or retry rule in the gate skill: grep 're-dispatch' / 'same inputs' (SKILL.md:234-235 only)
- An existing summary line in the renderers: rollup.py and run_detail.py read result.blocking_reasons verbatim and derive no summary
- A prior on-record rejection of a verification-pass ledger model: hm docs/design/ADR_GATE_PLUGIN_COMPONENT.md (status 'scope reduced; do not re-dispatch as written', line 3) proposed a verification_pass kind keyed on spec_path+amends_run_commit_sha. It is a scope reduction, not a rejection, so no conflict was filed

### Relationships

- SUBSUMED: `acf.adr.history.prior_runs` — responsibility `select a spec's run history from runs_dir` — existing `plugins/arch-compliance/skills/post-merge-housekeeping/reference.md:30-34`
  - resolution: prior_runs is the generalized selector. Gate 2b-ii (SKILL.md:128-131), the step-3 fallback (:184-186) and post-merge-housekeeping (SKILL.md:350-354, reference.md:30-34) collapse into calls to it. Their pinned needles (test_adr_skill_invariants.py:122-128 and :173) move together.
- PARTIAL_OVERLAP: `prior_runs reading CLEARED_BY_VERIFICATION_PASS run-detail-named files as verification_pass decisions` — responsibility `read the commit a decision applies to` — existing `hm:docs/reviews/adr_runs/MARGIN_WRAP_FOOTNOTE_COLLISION_v3_2026-08-19.md:4`
  - resolution: Responsibility R is 'the full-run commit a clearance applies to'. New decision files carry it as `After run:`; legacy pass files carry it as `Over: ... @ <sha>` or in prose under `**Over:**`. Either prior_runs parses each legacy shape into the same after_run field, or the spec states that legacy passes count only toward history and never satisfy the cleared branch.
- ADJACENT: `GateDecision ledger model` — responsibility `append a typed record to the ledger` — existing `plugins/arch-compliance/python/acf/adr/ledger.py:188-220`
  - resolution: Consume _append_json_line and _validate_iso_date, as the spec states.
  - non-merge: GateDecision identifies a decision (spec_path+run_commit_sha+decision) and carries no counters. LedgerAmendment (ledger.py:157-166) corrects counters on a spec_path+commit_sha row. They share only the append code, which is already shared.
- PARTIAL_OVERLAP: `D5 check-diff llm notice` — responsibility `report active llm rows that check-diff does not run` — existing `plugins/arch-compliance/python/acf/registry.py:130-142`
  - resolution: D5 (per call site, at run time) and D6's ERROR (DIFF_CALL_SITES against the workflow text) share R = 'active llm rows at diff call sites'. Extract one registry helper (e.g. unrun_llm_rows(sites)) that both call, so the selection and the row-id wording have one owner. D5 adds its stderr notice and D6 adds its workflow test.
- PARTIAL_OVERLAP: `acf-doctor lint-duplication check` — responsibility `resolve an active host row's detector reference to a located file and read it` — existing `plugins/arch-compliance/python/acf/approval.py:127-143`
  - resolution: R is host-row to RepoTree-located detector file. approval.file_digests hashes the bytes, registry.load_mandates (registry.py:185-197) checks the file exists, and the doctor would scan the text. Extract a shared locator (rows to {rel_path: located Path}). approval hashes, doctor reads utf-8 text, and the registry validates presence.
- ADJACENT: `D1 max_full_runs dispatch stop` — responsibility `decide when a spec stops receiving full runs` — existing `plugins/arch-compliance/skills/responding-to-adversarial-review/SKILL.md:208-217`
  - resolution: Keep both. Optionally have section 5 point at the gate's limit.
  - non-merge: Section 5 holds author-side revision heuristics that bind no one. D1 is the gate's binding dispatch rule. One advises the author and the other decides dispatch.
- SUBSUMED: `AdrHostConfig.max_full_runs` — responsibility `declare host policy values for a gate` — existing `plugins/arch-compliance/python/acf/adr/host.py:19-25`
  - resolution: Extend AdrHostConfig in place and rewrite its docstring, as proposed.
- ADJACENT: `/acf-setup step 6d (write adr.yml)` — responsibility `write a gate's host declaration file during setup` — existing `plugins/arch-compliance/skills/acf-setup/SKILL.md:143`
  - resolution: Mirror step 6b's wording, as proposed.
  - non-merge: 6b writes review.yml for /architecture-review and 6d writes adr.yml for the design gate. They are different files with different consumers, and each step owns one.
- ADJACENT: `GateResult.summary` — responsibility `state the outcome's reason in one line` — existing `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:345-348`
  - resolution: Keep the step-10 counts, as the spec states.
  - non-merge: Step 10 prints SURVIVED/UNPROVEN/REFUTED tallies from the payloads. The summary names which rule classes blocked. These are different measures.

### Two-owner counts

- report active llm rows not run by check-diff: 2
- locate an active host row's detector file: 4
- decide when a spec stops receiving full runs: 2
- persist a gate decision (decision file, GateDecision row, spec header line): 3
- select llm rows from the registry (registry.active vs judge.py:214 inline filter): 2

### Document conflicts

- `README.md:121` (contradicts): A host enables them by writing config/architecture/adr.yml (runs_dir, ledger_path)
- `config/architecture/ARCHITECTURE.md:268` (contradicts): A verification pass writes no ledger record; the spec's header line is its record.
- `docs/design/ADR_GATE_HOST_CONTRACT.md:248` (contradicts): adr.yml declares runs_dir and ledger_path (approved v4 host contract)

## hardening

### Claim verdicts

#### C44 — SURVIVED
- evidence: `hm:AGENTS.md:45; hm:docs/reviews/adversarial_design_ledger.jsonl:61; plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:422`
- reasoning: hm:AGENTS.md:45 is the 'Spec self-review — a fifth check' rule. git show 1ac5ddc1 in the HistoricMansionsV3 history dates it 2026-08-24. I re-ran recipe 7.1/7.3 over the hm snapshot ledger: 2026-08 11/130=8.5%, 2026-09 0/64=0.0%, 2026-10 5/137=3.6%, 2026-11 12/118=10.2%. The clear rate did not rise after the rule. The producer of unbounded full runs is the gate's own re-run rule (SKILL.md:422-423, 'any doubt ... is a mechanism revision'). D1 refuses at that producer, the dispatch step. So the cap sits at the producer, not in a downstream repair.

#### C45 — REFUTED
- evidence: `AGENTS.md:22; docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:82`
- reasoning: The spec says only that at the limit the gate 'dispatches nothing' and asks the owner (spec:82). It removes AGENTS.md:22-25, the interim rule whose mechanism is 'dispatch only a refuter and a sweeper on the changed sections; then the owner clears' (spec:110). Grepping the spec for 'reduced', 'refuter and a sweeper' and 'why not' finds only D3's justification (spec:125). No sentence justifies dropping the reduced re-review, or choosing against the controller verification pass, at the limit. The claimed written justification does not exist.

#### C46 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/adr/ledger.py:100; plugins/arch-compliance/python/acf/adr/ledger.py:157`
- reasoning: LedgerRow requires dispatch measurements: tokens and wall_clock_s are gt=0 (ledger.py:100-101), and findings_by_lens_severity is required (:89). A decision produces none of them, so widening the outcome Literal (:88) would force invented numbers. LedgerAmendment (:157-166) carries no outcome or decision field and is keyed on spec_path+commit_sha. A new model is the only way that stays extra='forbid'. SKILL.md:410-417 states the same reasoning.

#### C47 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/adr/ledger.py:5; plugins/arch-compliance/python/acf/adr/run_detail.py:179; plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:292`
- reasoning: ledger.py:4-6 says nothing in the pipeline reads the ledger. D1 needs a readable record, so it needs a file under runs_dir. That copies the existing full-run pair: write_run_detail (run_detail.py:179, called at SKILL.md:292) plus append_row (ledger.py:222). The two writes come from one decision at one site. That is the same dual record a full run already has, not a second producer.

#### C48 — SURVIVED
- evidence: `docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:125; plugins/arch-compliance/skills/adversarial-design-review/reviewers/refuter.md:34; plugins/arch-compliance/python/acf/adr/gate.py:114`
- reasoning: The written rejection is at spec:125. The prompt already carries the rule (refuter.md:34-41). The predicate fires only when the evidence token set equals {citation} (gate.py:114), and rule 1 blocks on it (gate.py:168-174). Both rejections are stated and true.

#### C49 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/adr/gate.py:176; plugins/arch-compliance/python/acf/adr/gate.py:206; plugins/arch-compliance/python/acf/adr/gate.py:294`
- reasoning: Rule 1 appends for a load-bearing adverse claim (gate.py:175-179). Rule 3 (:200-208) and rule 3b (:219-225) append again for the same claim id without checking. classify_outcome is the only production constructor of GateResult (gate.py:294). So both the dedupe and the summary land at the producer. Rung 2, no read-side repair.

#### C50 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_check_llm.py:18; plugins/arch-compliance/python/acf/judge.py:230`
- reasoning: acf-check-llm has no call-site argument (cli_check_llm.py:17-47) and judges every llm row whatever its call_sites (judge.py:214, :230). A host can therefore run it as a separate CI step, so the stated premise is true. But the same fact means llm call_sites are read by no tool, which is why a rung-1 refusal was available. See unanchored findings.

#### C51 — UNPROVEN
- evidence: `cy:.github/workflows/arch-compliance.yml:18; plugins/arch-compliance/profiles/python-service/mandates.yml:97`
- reasoning: The spec gives no reason for not extending an existing command or running in the action, only 'It is a local command' (spec:137). Cayenne history shows its one scheduled site, the last step of /acf-setup, misses every motivating instance. The llm row came from the profile at bootstrap 30de27b6 (2026-11-19), before any workflow existed. The ESLint host rows were added later (c01f3270 2026-11-20, e0e36e0b and 5e501271 2026-11-21). The v0.3.4 pin was written by a983c365 on 2026-11-24, outside /acf-setup, when v0.3.4 was the latest tag (v0.3.5 was tagged 2026-11-27). The placement is unjustified, and the evidence argues against it.

#### C52 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/registry.py:93; config/architecture/mandates.yml:138`
- reasoning: The registry does not constrain llm call_sites: _row_shape returns early for non-ast/guard rows (registry.py:92-94). soft.fail-loud is at [ci, audit] (mandates.yml:138), and the only CI workflow (.github/workflows/ci.yml:62-90) runs check-diff only. Moving the row to [audit] is legal. But the shipped profiles keep the same row at [ci, audit]; see unanchored findings.

#### C53 — REFUTED
- evidence: `hm:docs/reviews/adr_runs/MARGIN_WRAP_FOOTNOTE_COLLISION_v3_2026-08-19.md:3; hm:docs/reviews/adr_runs/SLUG_AUTHORITY_AND_PROTECTED_BOOK_ROOT_v4_2026-09-02.md:5; plugins/arch-compliance/python/acf/adr/run_detail.py:85`
- reasoning: write_run_detail emits 'Spec: `p` @ `sha`' (run_detail.py:85) and 'Outcome: **X**' (:87), so full runs parse. run_detail.py has no name parser, only the formatter run_detail_path (:34), so parsing is new code. That part is buildable. The hm CLEARED_BY_VERIFICATION_PASS files do not share that shape. MARGIN v3:3 is 'Spec: `path`' with no '@ sha', the sha is on a free-form 'Over:' line (:4), and Outcome is at :12. SLUG v4 puts Outcome at :3 unbolded, uses '**Spec:** `path` (v4)' at :5, and the sha is buried in prose at :7. Neither has an 'After run:' line. prior_runs cannot produce the run commit for these files, so D1's cleared-stop ('a verification_pass decision names the latest full run's commit') can never match them. Reading them as verification_pass decisions is not implementable as specified.

#### C54 — SURVIVED
- evidence: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:36; plugins/arch-compliance/python/acf/adr/run_detail.py:85; plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:128`
- reasoning: cfg is loaded before step 1 (SKILL.md:36) and reused afterwards. Step 2b-ii (:128) precedes step 3 (:170). A run detail's commit is run.commit_sha (run_detail.py:85), which is HEAD captured at step 4 (:190). Step 10 commits the detail (:341), so successive full runs get distinct shas and an 'After run:' sha matches one run. Note: at the limit, 2b-ii still demands the response record before D1 is reached, so the owner is asked only after a response exists. That is consistent, but unstated.

#### C55 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/adr/host.py:32; plugins/arch-compliance/python/acf/loader.py:76`
- reasoning: AdrHostConfig (host.py:19-25) is extra='forbid' with two required fields, so adding a required Field(ge=1) is direct. load_host_config owns its subject argument (host.py:32). The shared loader interpolates that subject into every message (loader.py:58, :65, :76), so host.py can name /acf-setup without touching the shared loader. Every caller is the spec's list (git grep load_host_config). No test constructs AdrHostConfig directly. Fixtures at test_adr_host.py:11 and test_adr_host_acceptance.py:31 write adr.yml.

#### C56 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/adr/gate.py:85; plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:221`
- reasoning: _is_uncorroborated_citation_copy(claim, verdict) at gate.py:85 is a pure per-pair predicate. Wrapping it over payload.claim_verdicts joined to load-bearing claims by id yields claim ids. Its one in-module caller is gate.py:168. Step 6 parses each payload (SKILL.md:221-226) before step 7/8, so the controller holds each parsed payload there. Exporting it changes acf.adr.__all__, which test_adr_import_graph.py:14-51 pins verbatim. That test must change too, and §6 does not list it.

#### C57 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/adr/parser.py:40; plugins/arch-compliance/python/acf/adr/contract.py:362`
- reasoning: parse_reviewer_payload (parser.py:40) is stateless per payload, so a replacement validates identically. DesignReviewRun.payloads (contract.py:362) has no length validator. classify_outcome takes the list as given (gate.py:117). Replacing an element keeps four, and nothing merges. The per-reviewer budget is controller prose like today's trigger-1 rule (SKILL.md:231-235). No code enforces it, but the controller can.

#### C58 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/adr/gate.py:294; plugins/arch-compliance/tests/test_adr_rollup.py:62; plugins/arch-compliance/python/acf/adr/contract.py:347`
- reasoning: GateResult (contract.py:347-352) is _StrictModel. A defaulted summary keeps every direct test construction valid (test_adr_rollup.py:62-363, test_adr_contract.py:422 pass only outcome and lists). Production constructs it only at gate.py:294. Rule 1's loop (gate.py:157-179) can record claim ids for rules 3 and 3b to skip.

#### C59 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/adr/rollup.py:46; plugins/arch-compliance/python/acf/adr/run_detail.py:74`
- reasoning: format_rollup(run, result: GateResult) at rollup.py:46 and render_run_detail(run, result: GateResult) at run_detail.py:74 both receive the result. render_run_detail already emits result.blocking_reasons near the top (:93-96).

#### C60 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/registry.py:130; plugins/arch-compliance/python/acf/cli_check_diff.py:94; plugins/arch-compliance/python/acf/judge.py:230`
- reasoning: MandateRegistry.active accepts detection= (registry.py:130-142). cli_check_diff builds the registry and refuses inside one try block (cli_check_diff.py:92-100), so a stderr print before the refusal leaves the return codes unchanged. acf-check-llm reads --diff-file or stdin (cli_check_llm.py:18-23, :56-59) and judges all llm rows (judge.py:214, :230).

#### C61 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/registry.py:34; pyproject.toml:2; cy:.github/workflows/arch-compliance.yml:18`
- reasoning: parse_host_detector_ref returns (rel_path, attr) (registry.py:34-47). Mandate.is_host_row selects host rows (:71-73). The distribution name is 'acf' (pyproject.toml:2) and the console scripts need it installed (pyproject.toml:18-22), so importlib.metadata.version resolves. The pin is literal text 'check-diff@v0.3.4' at cy workflow :18. This repo uses the unpinned local './.github/actions/check-diff' (.github/workflows/ci.yml:62).

#### C62 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/repo.py:4; plugins/arch-compliance/python/acf/repo.py:138`
- reasoning: acf.repo is documented stdlib-only (repo.py:4-8) and declares other *_REL Paths (ADR_REL :37). RepoTree.directory(path: str) exists at repo.py:138, so WORKFLOWS_REL passed as POSIX text resolves as a directory.

#### C63 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/registry.py:93; plugins/arch-compliance/python/acf/registry.py:160`
- reasoning: _row_shape returns immediately for any detection other than ast or guard (registry.py:92-94), so the Tier-1 call-site requirement (:99) never applies to llm rows. load_mandates' only llm check is the prompt id (:159-163). An active llm row at [audit] loads.

#### C64 — SURVIVED
- evidence: `plugins/arch-compliance/skills/acf-setup/SKILL.md:22; plugins/arch-compliance/skills/acf-setup/SKILL.md:143`
- reasoning: The checklist has 6b and 6c (SKILL.md:22-23), and step 6b's ask-every-value section is at :143. Step 10's written-paths list is at :323. Adding a 6d step is a prose insertion with an existing model to mirror.

#### C65 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/adr/ledger.py:188; plugins/arch-compliance/python/acf/adr/ledger.py:174`
- reasoning: _append_json_line(line: str, path) (ledger.py:188) is model-agnostic, and append_row and append_amendment both pass model_dump_json() (:228, :237). _validate_iso_date is a module-level function (:174) already shared by two field_validators (:126-129, :168-171).

### Unanchored findings

- **blocking**: D6's ERROR check fires at the new last step of every /acf-setup on a profile-based host. Both shipped profiles declare llm rows at [ci, audit], and /acf-setup never wires acf-check-llm. The spec hardens only this repo's own row and leaves the producer, the profiles copied at step 5, unchanged. Cayenne had exactly this state at its bootstrap 30de27b6, before any workflow existed.
  - evidence: `plugins/arch-compliance/profiles/python-service/mandates.yml:97`
- **important**: The prior_runs reader for legacy CLEARED_BY_VERIFICATION_PASS run-detail-named files cannot get a run commit. Those hand-written files have no 'Spec: ... @ <sha>' line and no 'After run:' line, and their layouts differ (MARGIN v3 vs SLUG v4). So D1's cleared-stop can never match them. It is also a read-time shim for records the gate skill forbids writing (SKILL.md:417-418), where a one-shot migration to decision files (rung 4) applies.
  - evidence: `hm:docs/reviews/adr_runs/MARGIN_WRAP_FOOTNOTE_COLLISION_v3_2026-08-19.md:3`
- **important**: acf-doctor's only scheduled run, at the end of /acf-setup, cannot see the drift it exists for. Cayenne's v0.3.4 pin was written on 2026-11-24 by a non-setup commit while v0.3.4 was the latest tag (v0.3.5 on 2026-11-27). Its ESLint host rows were added 1-2 days after bootstrap. Each state's producer is a later step (/acf-mandate, a plugin release), and that is where a check would observe it.
  - evidence: `cy:.github/workflows/arch-compliance.yml:18`
- **important**: D5's notice and D6's ERROR detect, after the fact, a state that rung 1 could make unrepresentable. acf-check-llm ignores call_sites and judges every llm row, so ci or precommit on an llm row has no consumer at all. Mandate._row_shape returns early for llm rows, so the registry could refuse that shape at load. As designed, the notice prints to stderr on a green check-diff run, a failure mode that is close to silence.
  - evidence: `plugins/arch-compliance/python/acf/judge.py:230`
- **advisory**: D3's trigger-2 hint tells the reviewer exactly which claims tripped a token-equality predicate (evidence tokens == {citation}). That invites adding a decorative second file:line rather than verifying. Folding the check into parse_reviewer_payload as a contract violation (rung 3, one trigger) would avoid both the hint and a second retry path.
  - evidence: `plugins/arch-compliance/python/acf/adr/gate.py:114`
- **advisory**: Exporting restated_citation_claims, GateDecision, decision_path and prior_runs changes acf.adr.__all__, which a test pins verbatim. §6 does not list that test as changing.
  - evidence: `plugins/arch-compliance/tests/test_adr_import_graph.py:51`

### Looked for but did not find

- A second production constructor of GateResult besides classify_outcome (gate.py:294): none, only tests.
- A direct AdrHostConfig construction anywhere that a required max_full_runs would break: none (git grep).
- A registry rule constraining llm-row call_sites: none (registry.py:92-94 skips non-ast/guard).
- A call-site option or call_sites filter in acf-check-llm or run_judge: none (cli_check_llm.py:17-47, judge.py:214-230).
- A length validator on DesignReviewRun.payloads: none (contract.py:362).
- A run-detail filename parser in run_detail.py: none, only the run_detail_path formatter (:34).
- Any /acf-setup step or snippet mentioning acf-check-llm: none (grep of the acf-setup SKILL.md).
- A written justification in the spec for dropping the interim reduced re-review: none.
- Mechanism traced and cleared: D4 dedupe plus summary (at producer, rung 2).
- Mechanism traced and cleared: D2 GateDecision plus decision file (single write site, rung 2, justified by ledger.py:4-6).
- Mechanism traced and cleared: the max_full_runs required field (fail loud at load, not a recovery mechanism).

### Mechanism traces

- **D1 declared limit on full runs (prior_runs + allowance + owner decision)**
  - invalid state: a spec whose latest full-run detail is BLOCKED and whose count of full-run details >= max_full_runs + count(owner_full_rerun decisions) receives another full dispatch
  - producer: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:422`
  - rung 3 (highest applicable 3); repairs=False
  - hardening rejected because: It did not rise after `hm:` added an authoring rule in response to earlier blocks (`hm:AGENTS.md:45`)
  - spec citation: `docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:82`
- **prior_runs reading CLEARED_BY_VERIFICATION_PASS run-detail-named files as verification_pass decisions**
  - invalid state: a file under runs_dir named <SPEC_STEM>_v<N>_<date>.md whose Outcome line is CLEARED_BY_VERIFICATION_PASS, which is a hand-written, off-model record with no 'After run:' line
  - producer: `hm:docs/reviews/adr_runs/MARGIN_WRAP_FOOTNOTE_COLLISION_v3_2026-08-19.md:12`
  - rung 5 (highest applicable 4); repairs=True
  - spec citation: `docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:71`
- **D2 GateDecision ledger row plus decision file**
  - invalid state: a spec that left the gate by a verification pass or owner decision with no record under runs_dir and no model-validated ledger row (hand-written CLEARED_BY_VERIFICATION_PASS or _comment rows instead)
  - producer: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:410`
  - rung 2 (highest applicable 2); repairs=False
  - hardening rejected because: the ledger, which stays a measurement instrument (`plugins/arch-compliance/python/acf/adr/ledger.py:4-6`: "It is a measurement instrument, not a control: nothing in the pipeline reads it")
  - spec citation: `docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:95`
- **D3 trigger 2: restated-citation re-dispatch**
  - invalid state: a SURVIVED verdict on a load-bearing claim whose evidence file:line token set equals {the claim's spec_citation token}
  - producer: `plugins/arch-compliance/skills/adversarial-design-review/reviewers/refuter.md:34`
  - rung 5 (highest applicable 3); repairs=False
  - hardening rejected because: Why not make a restatement non-blocking: a SURVIVED verdict with no independent evidence is an unverified load-bearing claim, which is what Constraint 3 exists to block. Why not prompt text: the prompts already carry the rule (§1, defect 1).
  - spec citation: `docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:122`
- **D4 one reason per claim and GateResult.summary**
  - invalid state: GateResult.blocking_reasons holds two entries naming the same claim id (rule 1 plus rule 3/3b)
  - producer: `plugins/arch-compliance/python/acf/adr/gate.py:206`
  - rung 2 (highest applicable 2); repairs=False
  - spec citation: `docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:129`
- **D5 check-diff notice for llm rows it does not run**
  - invalid state: an active mandate with detection == 'llm' whose call_sites intersect {ci, precommit}
  - producer: `plugins/arch-compliance/profiles/python-service/mandates.yml:97`
  - rung 5 (highest applicable 1); repairs=False
  - hardening rejected because: a host may run acf-check-llm as a separate step
  - spec citation: `docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:133`
- **D6 acf-doctor ERROR: llm row at a diff site with no workflow naming acf-check-llm**
  - invalid state: registry.active(DIFF_CALL_SITES, detection='llm') non-empty and no file under .github/workflows contains 'acf-check-llm'
  - producer: `plugins/arch-compliance/profiles/react-app/mandates.yml:41`
  - rung 5 (highest applicable 1); repairs=False
  - spec citation: `docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:141`
- **D6 acf-doctor WARN: check-diff action pinned to a tag other than the installed acf version**
  - invalid state: a workflow line 'uses: .../check-diff@vX' where X != importlib.metadata.version('acf')
  - producer: `cy:.github/workflows/arch-compliance.yml:18`
  - rung 5 (highest applicable 5); repairs=False
  - spec citation: `docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:142`
- **D6 acf-doctor WARN: host row detector may duplicate lint**
  - invalid state: an active host row whose detector .py text contains eslint|ruff|flake8|pylint and whose call_sites do not intersect {hook, posttooluse}
  - producer: `cy:config/architecture/mandates.yml:95`
  - rung 5 (highest applicable 2); repairs=False
  - spec citation: `docs/design/LEAN_GATE_AND_HOST_DOCTOR.md:143`

## Claims

- **C1** [premise]: hm: figures from recipe 7.1 at e6a42781 (LedgerRow-shaped rows only, deduped by spec_path+commit_sha): 461 full runs on 145 specs, 2026-08-10 to 2026-12-03, 287.1M tokens, 93.3% BLOCKED, 6 specs cleared on first run, 31 ever cleared by a full run, 28.0% of tokens and 18.2% of blocking findings on a spec's 4th and later runs. Precision figures.
  - spec citation: `hm:docs/reviews/adversarial_design_ledger.jsonl`
- **C2** [premise]: cy: figures from recipe 7.1 at e01d2cb: 70 full runs on 14 specs, 2026-11-19 to 2026-11-29, 56.6M tokens, 95.7% BLOCKED, 0 cleared on first run, 3 ever cleared, 50.1% of tokens and 16.0% of blocking findings on 4th and later runs. Precision figures.
  - spec citation: `cy:docs/reviews/adversarial_design_ledger.jsonl`
- **C3** [premise] [load-bearing]: No ledger model can record a verification pass or an owner decision (gate SKILL.md:410-411), and the hosts worked around it: hm: wrote hand-written ledger rows with outcome CLEARED_BY_VERIFICATION_PASS (e.g. hm ledger line 61) plus verification-pass header lines in specs; cy: wrote owner clearances as hand-written `_comment` rows (cy ledger lines 51 and 55).
  - spec citation: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:410-420`
- **C4** [premise]: hm:'s monthly clear rate by recipe 7.3 was 8.5% (Aug), 0.0% (Sep), 3.6% (Oct), 10.2% (Nov) and did not rise after the authoring rule at hm:AGENTS.md:45 ('Spec self-review — a fifth check') was first committed on 2026-08-24 as 1ac5ddc1. Precision figures.
  - spec citation: `hm:AGENTS.md:45`
- **C5** [premise] [load-bearing]: `_is_uncorroborated_citation_copy` marks a SURVIVED verdict whose only file:line is the claim's own citation, and classify_outcome turns that into a blocking reason on a load-bearing claim.
  - spec citation: `plugins/arch-compliance/python/acf/adr/gate.py:87-115`
- **C6** [premise]: Recipe 7.4 counts 20 restated-citation blocking reasons in 11 cy: runs. Precision figure.
  - spec citation: `None`
- **C7** [premise]: All four reviewer prompts already state the restated-citation rule (instance cited: refuter.md:34-41).
  - spec citation: `plugins/arch-compliance/skills/adversarial-design-review/reviewers/refuter.md:34-41`
- **C8** [premise] [load-bearing]: classify_outcome can append two blocking reasons for one claim: once under rule 1 (load-bearing adverse) and again under rule 3 (REFUTED mandate) or rule 3b (adverse implementability); instance at cy v12 run detail lines 11-14.
  - spec citation: `plugins/arch-compliance/python/acf/adr/gate.py:157-225`
- **C9** [premise] [load-bearing]: A run can be BLOCKED on claim verdicts with zero blocking findings (cy ledger line 24), and nothing at the top of the run record states the reason in one line.
  - spec citation: `cy:docs/reviews/adversarial_design_ledger.jsonl:24`
- **C10** [premise] [load-bearing]: acf-check-diff selects only rows whose detection is `ast` or `guard`; an active llm row is never run by it.
  - spec citation: `plugins/arch-compliance/python/acf/cli_check_diff.py:94-100`
- **C11** [premise]: cy: declares an active `detection: llm` row at [ci, audit] (cy mandates.yml:47-56), neither of its two workflows names acf-check-llm, and arch-compliance.yml runs only check-diff (:18), so at ci the row gates nothing.
  - spec citation: `cy:config/architecture/mandates.yml:47-56`
- **C12** [premise] [load-bearing]: This repository's `soft.fail-loud` row is `detection: llm` at [ci, audit], and no workflow in this repository runs acf-check-llm, so the D6 ERROR check would fire here until the row moves to [audit].
  - spec citation: `config/architecture/mandates.yml:132-142`
- **C13** [premise]: cy: runs seven host rows (cy mandates.yml:95 and :153-248) whose detector runs ESLint in a subprocess, declared at ci and precommit (three also at audit) with no edit-time (hook/posttooluse) site. Precision figure.
  - spec citation: `cy:config/architecture/detectors/eslint_rules.py:44-72`
- **C14** [premise]: cy: pins the check-diff action to v0.3.4 while the plugin is at 0.3.8.
  - spec citation: `cy:.github/workflows/arch-compliance.yml:18`
- **C15** [premise]: Deferral: the size of post-merge tracking documents is out of scope; post-merge-housekeeping prescribes the writes (SKILL.md:297-299 and 313-319, quoted in the spec). Not load-bearing: D1-D7 are the same design whether or not that size is addressed.
  - spec citation: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:297-299`
- **C16** [premise]: Recipe 7.2 at hm: finds 8 rows with outcome CLEARED_BY_VERIFICATION_PASS and 1 CLEARED row without commit_sha, which 7.1 excludes. Precision figures.
  - spec citation: `None`
- **C17** [premise] [load-bearing]: post-merge-housekeeping's rule that a verification pass 'writes **no** `LedgerRow`' (reference.md:24-26) stays true under D2, because a GateDecision is not a LedgerRow and has no commit_sha to match a LedgerAmendment against.
  - spec citation: `plugins/arch-compliance/skills/post-merge-housekeeping/reference.md:24-26`
- **C18** [root_cause] [load-bearing]: The gate skill sets no limit on full runs; the only stop rules are author-side heuristics in responding-to-adversarial-review §5, which bind no one, which the gate does not read, and whose application nothing records. That absence is why BLOCKED tails run long.
  - spec citation: `plugins/arch-compliance/skills/responding-to-adversarial-review/SKILL.md:208-217`
- **C19** [root_cause] [load-bearing]: The restated-citation rule has no repair path: the gate's single re-dispatch applies only to a ReviewerContractViolationError.
  - spec citation: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:231-235`
- **C20** [root_cause] [load-bearing]: The ledger models only full runs (LedgerRow) and counter corrections (LedgerAmendment), both extra='forbid', so a verification pass or owner decision has no model.
  - spec citation: `plugins/arch-compliance/python/acf/adr/ledger.py:64-171`
- **C21** [root_cause] [load-bearing]: Each existing check validates its own slice (acf-check-diff its call site, acf-approve approval, the registry loader the schema); no console script reads the setup as a whole (pyproject.toml:19-22).
  - spec citation: `pyproject.toml:19-22`
- **C22** [deletion] [load-bearing]: What the design removes or replaces: the `## Frozen ledger format` sentence 'A verification pass writes no ledger record; the spec's header line is its record'; the gate SKILL.md:410-420 paragraph; the AGENTS.md:22-25 interim two-run rule; the private name `_is_uncorroborated_citation_copy` (renamed `restated_citation_claims` and exported); and the duplicate rule-3/3b blocking reasons. Verify nothing still depends on what is removed (tests importing the private name, tests pinning the SKILL.md paragraph or reason counts, other prose).
  - spec citation: `None`
- **C23** [deletion] [load-bearing]: Census: `git grep -n -i 'verification pass writes no' -- config plugins AGENTS.md` returns exactly ARCHITECTURE.md:268 and gate SKILL.md:410; the other tracked hits are shipped specs/plans under docs/ and an evidence script (antigravity_probe.py:100) that no test or workflow runs.
  - spec citation: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:100`
- **C24** [mandate] [load-bearing]: D1's `max_full_runs` is required with no default, fails loud naming /acf-setup, and /acf-setup prints 2 only as a suggestion: complies with `## Declared, never defaulted`.
  - spec citation: `config/architecture/ARCHITECTURE.md:212-214`
- **C25** [mandate] [load-bearing]: D2 complies with `## Frozen ledger format`: LedgerRow and LedgerAmendment fields do not change, the ledger stays append-only, and the section's verification-pass sentence is amended by this spec, which is the 'spec and a gate run' route the section requires.
  - spec citation: `config/architecture/ARCHITECTURE.md:265-270`
- **C26** [mandate] [load-bearing]: D6 complies with `## One owner for host paths`: the workflows directory is declared in acf.repo as WORKFLOWS_REL and resolved through RepoTree.
  - spec citation: `config/architecture/ARCHITECTURE.md:115-131`
- **C27** [mandate]: prior_runs and acf-doctor read files with encoding='utf-8', complying with `## Declared text decoding`.
  - spec citation: `config/architecture/ARCHITECTURE.md`
- **C28** [mandate]: GateDecision's spec_path and SHAs are PosixStr, complying with `## POSIX paths`.
  - spec citation: `config/architecture/ARCHITECTURE.md`
- **C29** [mandate]: acf-doctor's messages name no host, and test_adr_code_portability's scan extends to acf/cli_doctor.py, complying with `## Prose names no host`.
  - spec citation: `plugins/arch-compliance/tests/test_adr_code_portability.py`
- **C30** [mandate] [load-bearing]: 0.4.0 bumps every manifest `## Release discipline` lists and is tagged.
  - spec citation: `config/architecture/ARCHITECTURE.md:306-309`
- **C31** [mandate] [load-bearing]: D5 changes acf-check-diff's documented behaviour, so `## Host detectors and call sites` (ARCHITECTURE.md:156-166) gains a sentence; D6 reads host detector source as text and never imports it, consistent with that section's trust boundary.
  - spec citation: `config/architecture/ARCHITECTURE.md:156-166`
- **C32** [mandate]: The design has no state-machine surface in the sense of `## FSM transitions` (ARCHITECTURE.md:88-94): the dispatch decision is a pure function of committed files and persists no state field.
  - spec citation: `config/architecture/ARCHITECTURE.md:88-94`
- **C33** [mandate] [load-bearing]: Each selection has one owner per `## Single point of definition`: the llm-row selection is the existing registry.active(sites, detection='llm') used by D5 and D6; prior_runs is the one run-history selector (gate steps 2b-ii, 3, 11, D1, post-merge-housekeeping's dispatch_commit_sha); GateResult.summary is set once in classify_outcome and printed by format_rollup and render_run_detail; decision filenames are defined beside run_detail_path.
  - spec citation: `config/architecture/ARCHITECTURE.md`
- **C34** [shape_fit] [load-bearing]: D1 extends AdrHostConfig in place; no second gate-configuration store.
  - spec citation: `plugins/arch-compliance/python/acf/adr/host.py:19-25`
- **C35** [shape_fit] [load-bearing]: prior_runs becomes the one selector of a spec's run history: gate step 2b-ii, step 3's Claims fallback, step 11's version fallback and post-merge-housekeeping's dispatch_commit_sha (SKILL.md:350-354, reference.md:30-34) consume it; existing CLEARED_BY_VERIFICATION_PASS run-detail-named files are read as verification_pass decisions, so the existing and new verification-pass shapes are reconciled.
  - spec citation: `None`
- **C36** [shape_fit] [load-bearing]: A decision writes a decision file plus a GateDecision ledger row, the same two-record pattern a full run uses (run detail plus LedgerRow); GateDecision has no commit_sha and no outcome, so it neither falls under the preamble's spec_path+commit_sha supersession rule nor duplicates LedgerAmendment.
  - spec citation: `plugins/arch-compliance/python/acf/adr/ledger.py:44-47`
- **C37** [shape_fit] [load-bearing]: D3 rewrites step 6's re-dispatch as one rule with two triggers (contract violation, restated citation), one per-reviewer budget of one re-dispatch per run, whole-payload replacement, and an end state per trigger, rather than a second retry mechanism beside the first.
  - spec citation: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:231-235`
- **C38** [shape_fit] [load-bearing]: D4 fixes duplication in the producer (classify_outcome) and computes the summary once in GateResult, consumed by both format_rollup and render_run_detail; no second summary renderer.
  - spec citation: `None`
- **C39** [shape_fit] [load-bearing]: None of acf-doctor's three checks duplicates an existing command or skill check; its llm check makes the same registry.active call D5 makes.
  - spec citation: `None`
- **C40** [shape_fit]: /acf-setup step 6d (write adr.yml, when the host adopts the gate) mirrors step 6b (write review.yml), is the only adr.yml writer in setup, and step 10's written-path list gains adr.yml.
  - spec citation: `plugins/arch-compliance/skills/acf-setup/SKILL.md:14-28`
- **C41** [sweep]: D6's linter list (eslint, ruff, flake8, pylint) is the set to match. Precision of the list.
  - spec citation: `None`
- **C42** [sweep] [load-bearing]: Every reader of the ledger, censused by behaviour, is listed and dispositioned in D2: no Python module reads it; responding SKILL.md:49 and :197 filter by findings_by_lens_severity and outcome; gate step 10's last-line re-read (SKILL.md:335-339) and its worktree merge rule (SKILL.md:350-354), which gains a GateDecision key of spec_path+run_commit_sha+decision.
  - spec citation: `plugins/arch-compliance/skills/responding-to-adversarial-review/SKILL.md:49`
- **C43** [sweep]: load_host_config caller census by `git grep -n "load_host_config(" -- plugins tests`: definition host.py:28, gate SKILL.md:36, post-merge-housekeeping SKILL.md:346, responding SKILL.md:48 and :196, tests/test_self_host.py:34, test_adr_host.py, test_adr_host_acceptance.py; the fixtures at test_adr_host.py:11 and test_adr_host_acceptance.py:31 and this repo's adr.yml gain max_full_runs. Precision.
  - spec citation: `tests/test_self_host.py:34`
- **C44** [mechanism_justification] [load-bearing]: D1's declared cap plus a mandatory owner decision is needed rather than hardening the producer, because the hm: authoring rule did not raise the clear rate.
  - spec citation: `hm:AGENTS.md:45`
- **C45** [mechanism_justification] [load-bearing]: At the limit the gate dispatches nothing and the owner decides (clear or one more full run); no reduced review runs first. Justified against a reduced re-review or a controller verification pass.
  - spec citation: `None`
- **C46** [mechanism_justification] [load-bearing]: D2 needs a new ledger model rather than widening LedgerRow's outcome Literal or extending LedgerAmendment.
  - spec citation: `None`
- **C47** [mechanism_justification] [load-bearing]: D2 needs a decision file in runs_dir in addition to the ledger row, because D1 must read decisions and the ledger must stay a measurement instrument nothing reads (ledger.py:4-6).
  - spec citation: `plugins/arch-compliance/python/acf/adr/ledger.py:4-6`
- **C48** [mechanism_justification] [load-bearing]: D3 rejects the alternatives in writing: making a restatement non-blocking would pass an unverified load-bearing claim; prompt text already carries the rule.
  - spec citation: `None`
- **C49** [mechanism_justification] [load-bearing]: D4 dedupes at the producer and adds a one-line summary, justified by the duplicate reasons and the missing one-line reason.
  - spec citation: `None`
- **C50** [mechanism_justification] [load-bearing]: D5 is a notice, not a failure, because a host may run acf-check-llm as a separate step.
  - spec citation: `None`
- **C51** [mechanism_justification] [load-bearing]: acf-doctor is a new local console script run by /acf-setup, not part of the check-diff action and not an extension of an existing command.
  - spec citation: `None`
- **C52** [mechanism_justification]: This repository moves soft.fail-loud to call_sites [audit] rather than adding a CI acf-check-llm step.
  - spec citation: `None`
- **C53** [implementability] [load-bearing]: prior_runs can tell full-run details, response records, decision files and CLEARED_BY_VERIFICATION_PASS run-detail-named files apart by name and Outcome line, parsing names through run_detail.py (run_detail_path plus a new decision_path), and read each run detail's `Outcome:` and `Spec: ... @ <sha>` lines (the lines write_run_detail writes) and each decision file's `Decision:` and `After run:` lines.
  - spec citation: `plugins/arch-compliance/python/acf/adr/run_detail.py:74-91`
- **C54** [implementability] [load-bearing]: The dispatch rule can run after step 2b-ii and before step 3 with cfg already loaded, and can match a decision to a run by the `After run:` commit_sha against the run detail's `Spec: ... @ <sha>` line.
  - spec citation: `None`
- **C55** [implementability] [load-bearing]: AdrHostConfig can gain a required `max_full_runs` (ge=1), and the validation message for adr.yml can name /acf-setup even though the loader (loader.py:74-77) is shared with other configs.
  - spec citation: `plugins/arch-compliance/python/acf/adr/host.py:19-25`
- **C56** [implementability] [load-bearing]: The private predicate can be exported as restated_citation_claims(claims, payload) returning claim ids, and the controller can apply it per payload after step 6 and before step 8.
  - spec citation: `plugins/arch-compliance/python/acf/adr/gate.py:87-115`
- **C57** [implementability] [load-bearing]: A replacement payload can replace the first whole for either trigger: parse_reviewer_payload validates it the same way, len(run.payloads) stays four, classify_outcome runs on the replacement unchanged, and the per-reviewer budget is enforceable by the controller.
  - spec citation: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:231-235`
- **C58** [implementability] [load-bearing]: classify_outcome can skip a rule-3/3b reason when rule 1 already added one for that claim, and GateResult (extra='forbid') can gain `summary: str = ""` set only by classify_outcome, its one producer, without breaking direct GateResult constructions in tests.
  - spec citation: `plugins/arch-compliance/python/acf/adr/contract.py:347-352`
- **C59** [implementability] [load-bearing]: format_rollup and render_run_detail both receive the GateResult and can print result.summary first.
  - spec citation: `None`
- **C60** [implementability] [load-bearing]: acf-check-diff can call registry.active(sites, detection='llm') before its existing refusal and print a notice per row to stderr without changing the exit code; acf-check-llm judges every llm row and takes the diff on stdin or --diff-file.
  - spec citation: `plugins/arch-compliance/python/acf/registry.py:130-142`
- **C61** [implementability] [load-bearing]: acf-doctor can obtain each active host row's detector file via parse_host_detector_ref, the installed version via importlib.metadata.version('acf') (distribution name 'acf' in pyproject.toml), and a workflow's pinned check-diff tag by reading the workflow text.
  - spec citation: `plugins/arch-compliance/python/acf/registry.py:34-47`
- **C62** [implementability] [load-bearing]: acf.repo (stdlib-only) can declare WORKFLOWS_REL and RepoTree can resolve it as a directory.
  - spec citation: `plugins/arch-compliance/python/acf/repo.py`
- **C63** [implementability] [load-bearing]: The registry allows an active llm row with call_sites [audit] only, so /acf-mandate can move soft.fail-loud to [audit].
  - spec citation: `plugins/arch-compliance/python/acf/registry.py`
- **C64** [implementability] [load-bearing]: /acf-setup can gain a step 6d that asks for runs_dir, ledger_path and max_full_runs and writes adr.yml.
  - spec citation: `plugins/arch-compliance/skills/acf-setup/SKILL.md:14-28`
- **C65** [implementability] [load-bearing]: GateDecision can be appended through the existing _append_json_line and dated through _validate_iso_date.
  - spec citation: `plugins/arch-compliance/python/acf/adr/ledger.py:188-220`
