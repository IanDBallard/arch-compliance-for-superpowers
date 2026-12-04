# Delta review: docs/design/LEAN_GATE_AND_HOST_DOCTOR.md v3

**Spec:** `docs/design/LEAN_GATE_AND_HOST_DOCTOR.md` @ `587df6c0e6ab8cffe206fc5d297e4bc707fa483a`  
**Date:** 2026-12-04  
**Kind:** AGENTS.md two-run limit delta review: a refuter and a sweeper on the sections changed after the second BLOCKED full run (v2). Not a gate run: no `classify_outcome`, no ledger row. The owner clears the spec or names the reason for one more full run.  
**Reviewers:** refuter (11 claims), sweeper (5 claims), blind, read-only. Tokens: 272,073 (118,813 + 153,260), excluding a first pair that stalled on an infrastructure watchdog without returning a payload.

## Result

Refuted load-bearing claims: C5, C11, C12, C15. Refuted non-load-bearing: C7. Blocking findings: 2 (refuter). Important: 4. Advisory: 4.

## Claims and verdicts

- **C1** (premise, load-bearing) SURVIVED: Exactly two files in hm:docs/reviews/adr_runs carry an Outcome line of CLEARED_BY_VERIFICATION_PASS (MARGIN_WRAP_FOOTNOTE_COLLISION_v3 and SLUG_AUTHORITY_AND_PROTECTED_BOOK_ROOT_v4), their layouts differ from each other and from write_run_detail's output, and cy: and this repository have none.
  - Evidence: hm:docs/reviews/adr_runs/MARGIN_WRAP_FOOTNOTE_COLLISION_v3_2026-08-19.md:12; hm:docs/reviews/adr_runs/SLUG_AUTHORITY_AND_PROTECTED_BOOK_ROOT_v4_2026-09-02.md:3; plugins/arch-compliance/python/acf/adr/run_detail.py:85
  - Reasoning: I ran the spec's anchored grep `^\**Outcome:\**.*CLEARED_BY_VERIFICATION_PASS` from each root. hm returned exactly those two files. cy returned nothing, and so did this repository: its two unanchored hits in LEAN_GATE_AND_HOST_DOCTOR_v2 records are quotations, not Outcome lines. The layouts differ. MARGIN has a bolded outcome at :12, `Spec:` with no `@ sha` at :3, and its commit on an `Over:` line at :4. SLUG has an unbolded outcome at :3, a bold `**Spec:**` with no sha at :5, and its commit in prose at :7. render_run_detail emits ``Spec: `p` @ `sha` `` (:85) and `Outcome: **X**` (:87), and neither hm file matches that. The narrow claim holds. But see the unanchored finding on cy's other unparseable run-detail files.
- **C2** (premise, load-bearing) SURVIVED: write_run_detail emits the two lines prior_runs parses for a full run: `Spec: <path> @ <sha>` and `Outcome: **<OUTCOME>**`.
  - Evidence: plugins/arch-compliance/python/acf/adr/run_detail.py:85; plugins/arch-compliance/python/acf/adr/run_detail.py:87; plugins/arch-compliance/python/acf/adr/run_detail.py:179-186
  - Reasoning: write_run_detail (:179) writes render_run_detail(run, result) (:186), which emits ``Spec: `{spec_path}` @ `{commit_sha}` `` at :85 and ``Outcome: **{outcome}**`` at :87. The literal line wraps path and sha in backticks, which the claim's `Spec: <path> @ <sha>` paraphrase leaves out; a parser must strip them. post-merge-housekeeping reference.md:33 already documents the backticked form.
- **C3** (premise, load-bearing) SURVIVED: classify_outcome rule 1 blocks on a load-bearing claim that received no verdict from any reviewer, so a two-reviewer dispatch over the full claim set cannot produce a non-BLOCKED outcome when the other families hold load-bearing claims.
  - Evidence: plugins/arch-compliance/python/acf/adr/gate.py:157-165; plugins/arch-compliance/python/acf/adr/gate.py:288-289
  - Reasoning: Rule 1 loops over every load-bearing claim. When verdicts.get(claim.id) is None it appends a 'received no verdict from any reviewer' blocking reason (:157-165). Any blocking entry sets outcome BLOCKED (:288-289). So with the full claim set extracted and only two reviewers' payloads, any load-bearing claim in the other two families has no verdict, and the run is BLOCKED.
- **C4** (premise, load-bearing) SURVIVED: The companion skill's delta pre-flight dispatches the sweeper (and the refuter when premises changed) on only the added or changed claims and writes no ledger row, so the reduced review already exists outside the gate.
  - Evidence: plugins/arch-compliance/skills/responding-to-adversarial-review/SKILL.md:83-87
  - Reasoning: §2 (heading at :57) defines the delta pre-flight. It dispatches one fresh agent with reviewers/sweeper.md, adds refuter.md when the revision changed premises, and passes only the claims the revision added or changed. :87 says it 'writes no ledger row and its verdicts never travel to the real reviewers.'
- **C5** (premise, load-bearing) REFUTED: In cy:'s history each §1 drift instance arrived by a route the doctor now runs at: the llm row with the profile at setup, the ESLint host rows as later registry row additions, and the v0.3.4 pin in an ordinary commit (a983c365, 2026-11-24).
  - Evidence: cy:.github/workflows/arch-compliance.yml:18; git -C Cayenne log -- .github/workflows/arch-compliance.yml (only a983c365, 2026-11-24); this repo tags v0.3.4 2026-11-21, v0.3.5 2026-11-27
  - Reasoning: Two links hold. The llm row soft.react-boundaries at [ci, audit] arrived in bootstrap commit 30de27b6 (2026-11-19). The ESLint host rows arrived in later commits c01f3270, e0e36e0b, 5e501271, 8e683eb5 and 775a97c0. The pin link fails. a983c365 created the workflow, and its own comment calls it '/acf-setup step 8'. It pinned @v0.3.4, which was the current release that day: v0.3.4 was tagged 2026-11-21 and v0.3.5 not until 2026-11-27. The workflow has no other commit. So the drift §1 reports (pin v0.3.4 against plugin 0.3.8) was not introduced by any host commit, setup run or row change. It arose from upstream plugin releases, and a doctor run at a983c365's merge would have found nothing. Post-merge doctor runs on later merges would still catch it once the installed plugin updated, so the mechanism may work, but the history premise is false.
- **C6** (premise, load-bearing) SURVIVED: acf-check-llm ignores call_sites and judges every llm row, so moving the profiles' llm rows and this repository's soft.fail-loud from [ci, audit] to [audit] changes no row any host judges.
  - Evidence: plugins/arch-compliance/python/acf/judge.py:214; plugins/arch-compliance/python/acf/judge.py:230; plugins/arch-compliance/python/acf/cli_check_llm.py:61-63
  - Reasoning: cli_check_llm passes registry.mandates, every row, to run_judge (:61-63). run_judge filters only on detection == 'llm' (:214) and reviews each such mandate (:230). It never reads call_sites or runs_at, and it does not even filter on status. Changing call_sites from [ci, audit] to [audit] therefore changes no row acf-check-llm judges. acf-check-diff never selects llm rows (cli_check_diff.py:93-95).
- **C7** (premise, not load-bearing) REFUTED: An llm row at ci is correct on a host whose workflow runs acf-check-llm, so the registry cannot refuse llm rows at diff sites without reading workflows.
  - Evidence: plugins/arch-compliance/python/acf/judge.py:214; plugins/arch-compliance/python/acf/cli_check_diff.py:93-95; config/architecture/ARCHITECTURE.md:155-169
  - Reasoning: Nothing consumes `ci` on an llm row. acf-check-llm ignores call_sites (judge.py:214). acf-check-diff selects only ast and guard rows (cli_check_diff.py:93-95). Doctrine says call_sites select Tier-1 gate sites and nothing else, and requires a Tier-1 site only of ast and guard rows (ARCHITECTURE.md:164-169). An llm row on a host that runs acf-check-llm is judged identically at [audit], which the spec's own D6 relies on. So the registry could refuse llm rows at diff sites without reading workflows and lose nothing. The 'cannot refuse without reading workflows' rationale does not hold (non-load-bearing).
- **C8** (premise, not load-bearing) SURVIVED: The action runs at the version its workflow pins, so a stale pin cannot report its own staleness against the installed plugin.
  - Evidence: .github/actions/check-diff/action.yml:44-53; .github/actions/check-diff/action.yml:100; plugins/arch-compliance/skills/acf-setup/SKILL.md:246-249
  - Reasoning: The composite action resolves ACF_PLUGIN_ROOT from $GITHUB_ACTION_PATH/../../.., which is the checkout at the pinned ref (:44-53). It pip-installs from there (:100), so it runs the code of the pinned tag. The CI runner has no 'installed plugin' to compare against.
- **C9** (premise, not load-bearing) SURVIVED: soft.react-boundaries in this repository's registry is status: unenforced and so is excluded from registry.active, because Mandate.runs_at requires is_active.
  - Evidence: config/architecture/mandates.yml:41-50; plugins/arch-compliance/python/acf/registry.py:64-69; plugins/arch-compliance/python/acf/registry.py:130-142
  - Reasoning: soft.react-boundaries here is detection llm, call_sites [ci, audit], status: unenforced (:41-50). is_active is status != 'unenforced' (registry.py:64-65). runs_at requires is_active (:68-69). active() filters on runs_at (:130-142). I also ran the producers recipe: exactly four llm hits, at mandates.yml:44, mandates.yml:135, python-service:94 and react-app:39.
- **C10** (premise, load-bearing) SURVIVED: The ledger-reader recipe's hits that open the ledger or act on its rows are only: ledger.py's model, tests that read rows they wrote or compare the path string, post-merge-housekeeping's amendment append, and the gate/companion skill snippets D2 lists.
  - Evidence: plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:323; plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:366; plugins/arch-compliance/skills/responding-to-adversarial-review/SKILL.md:49; plugins/arch-compliance/skills/responding-to-adversarial-review/SKILL.md:197; plugins/arch-compliance/tests/test_adr_host_acceptance.py:90; tests/test_self_host.py:36
  - Reasoning: I ran the recipe. Its hits that open the file or act on rows are:
- the ledger.py:89 model field;
- test_adr_host_acceptance.py:90 and test_adr_ledger.py rows the tests built themselves;
- the path-string comparisons in test_self_host.py:36 and test_adr_host.py:28;
- the gate's append at SKILL.md:323, with its re-read at :335-339;
- housekeeping's append at :366;
- the companion skill's readers at :49/:52 and :197.
The gate SKILL.md:209/:319/:348/:413 and reference.md:21 hits are prose. No python module reads the ledger. A wider grep for 'ledger' under skills/scripts/.github/python found no other reader. hm and cy have no script reading the ledger; only their adr.yml names it.
- **C11** (deletion, load-bearing) REFUTED: Removing the reading of hand-written CLEARED_BY_VERIFICATION_PASS files as decisions, in favour of a refusal with a one-time decision-file remedy, leaves no consumer that needed that reading.
  - Evidence: plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:350-354; plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:128-143; hm:docs/reviews/adr_runs/MARGIN_WRAP_FOOTNOTE_COLLISION_v3_2026-08-19.md:3
  - Reasoning: Two consumers read those files today: gate step 2b-ii's 'Any cleared variant (including ... CLEARED_BY_VERIFICATION_PASS)' branch (SKILL.md:142-143), and housekeeping's dispatch_commit_sha selection by highest (int(N), date) (SKILL.md:350-354). The spec reroutes both through prior_runs. But its replacement does not serve them. D1 says any run-detail-named file for the stem that does not parse 'makes prior_runs raise' and names the remedy 'write a decision file'. Nothing in D1 makes a decision file exempt the hand-written file, which stays in runs_dir and still fails to parse. So after the remedy, prior_runs still raises for those specs, and both the gate and post-merge-housekeeping stay refused on them permanently. The deletion leaves its live consumers with no working path.
- **C12** (shape_fit, load-bearing) REFUTED: acf.adr.history (prior_runs and dispatch) is the one owner of run-history selection and the dispatch decision; gate steps 2b-ii, 3, 11 and post-merge-housekeeping's dispatch_commit_sha consume prior_runs, and the gate applies dispatch after step 2b and before 2b-ii, so no second selector or prose copy of the rule remains.
  - Evidence: plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:374-378
  - Reasoning: Searched the skills by behaviour for run-history selection: 'highest', '(int(N)', 'latest', 'most recent', '_v<N>' and '_response_'. Real selectors were found in three places: gate step 2b-ii (SKILL.md:128-131), step 3's anchor and fallback (SKILL.md:179-186), and post-merge-housekeeping's dispatch_commit_sha (post-merge-housekeeping/SKILL.md:350-354 and reference.md:30-34). prior_runs does take over those three. Step 11 is not a fourth. Its 'version fallback' (SKILL.md:374-378) counts `**Adversarial review:**` header lines in the spec and selects no run detail. The spec's claim that 'the latest run detail' in that step 'becomes the latest full run from prior_runs' therefore describes text that does not exist. If step 11 were rewired to prior_runs, the version-numbering rule would change silently, from a count of header lines to a count of full-run files. A prose copy of the exit rule also stays outside acf.adr.history. AGENTS.md:15-19 still lists CLEARED_BY_VERIFICATION_PASS as an outcome that proceeds to plan-writing. It lists no owner_cleared exit, which the dispatch rule's `cleared` result introduces. D1 removes only AGENTS.md:22-25. Gate 2b-ii's branch 'no run detail, but a response record exists' (SKILL.md:144-146) keeps its own selection over runs_dir, outside prior_runs. That is a narrower, separate job and is acceptable. The claim's 'no second selector or prose copy remains' does not hold as written.
- **C13** (shape_fit, load-bearing) SURVIVED: unrun_llm_rows(registry, sites) in the registry module is the one owner of selecting active llm rows at diff sites and of the notice wording; D5 and D6 both call it.
  - Evidence: plugins/arch-compliance/python/acf/registry.py:130-142 plugins/arch-compliance/python/acf/cli_check_diff.py:94-96 plugins/arch-compliance/python/acf/judge.py:214
  - Reasoning: Searched acf/ for every caller of `.active(` and every `detection` filter. The only `registry.active` callers are in cli_check_diff (ast/guard at :95, and by detector at :139-140, :208, :212) and in registry.host_rows (:147, which keeps ast/guard host rows only). Today no code selects active llm rows at given call sites, so unrun_llm_rows would be the first and only owner of that selection and of the notice wording. The nearest other llm-row selector is judge.run_judge at judge.py:214 (`m.detection == "llm"`). It ignores call sites and status, and its job differs: choosing what to judge, not what goes unrun. That is ADJACENT, not a second owner of this responsibility. One caveat: the D5 test recipe `git grep -n 'detection="llm"'` also matches judge.py:254, a Finding constructor keyword argument that is not a selector. The test as specified sweeps by name, and the next selector written as `m.detection == "llm"` will escape it (see the advisory finding).
- **C14** (shape_fit, load-bearing) SURVIVED: located_detector_files(repo, rows), extracted from approval.file_digests, is shared by approval (hash) and the doctor (read), so the doctor adds no detector locator of its own.
  - Evidence: plugins/arch-compliance/python/acf/approval.py:127-143 plugins/arch-compliance/python/acf/registry.py:185-197 plugins/arch-compliance/python/acf/detectors/host.py:78-95
  - Reasoning: Searched for every caller of parse_host_detector_ref and of RepoTree(...).file(rel_path) on a detector reference. file_digests (approval.py:131-140) locates and reads every host row's file, which is what the doctor needs, so it is the nearest shape. Extracting located_detector_files from it does not fork it, and the doctor adds no locator of its own, so the literal claim holds. But file_digests is not the only locator. load_mandates locates host detector files at registry.py:185-197, and load_host_detector locates them again at detectors/host.py:78-95. After the change three implementations of 'locate a host detector file under the repo' remain. The extraction would be the natural point to collapse them (see relationships and two_owner_counts).
- **C15** (sweep, load-bearing) REFUTED: The spec lists every tracked statement and test the change must update: test_adr_skill_invariants.py:122-128 and :173, test_adr_import_graph.py:51 (EXPECTED_SURFACE), README.md:121, the gate's failure-mode table (reference.md:40-48), ARCHITECTURE.md's Frozen ledger format sentence, the gate SKILL.md verification-pass paragraph and its 2b-ii cleared-variant branch, AGENTS.md:22-25, and both shipped profiles' llm rows.
  - Evidence: AGENTS.md:15-19 plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:184-186 pyproject.toml:18-22
  - Reasoning: I re-did the sweep by behaviour rather than by the listed names. The listed items are real: test_adr_skill_invariants.py:126-127 and :173, README.md:121, ARCHITECTURE.md:268, SKILL.md:142-143 and :410, and both profiles' llm rows at python-service/mandates.yml:97 and react-app/mandates.yml:42. These tracked statements change with the design but are absent from the list. (1) AGENTS.md:15-19 names CLEARED_BY_VERIFICATION_PASS as a gate outcome that proceeds to plan-writing, with approval 'minted in the spec header'. Under D1 and D2 that is a `verification_pass` decision, and the new owner_cleared exit is missing from it. (2) Gate step 3's fallback (SKILL.md:184-186) names 'a verification-pass record' as a possible latest detail; under prior_runs a full run can no longer be one. (3) pyproject.toml [project.scripts] (:18-22) needs an acf-doctor entry for the 'console script' D6 promises. (4) The acf-mandate and post-merge-housekeeping skill prose gains doctor steps, and acf-setup step 10's list of written paths (acf-setup/SKILL.md:323) is named only for adr.yml. Those are implied by D6 and D7 but are not in the enumerated list. (5) responding-to-adversarial-review/SKILL.md:144-145 says a verification pass 'owes no record'. That now coexists with D2's decision file and GateDecision row, and should say it owes no response record. The claim's 'every' does not survive.
- **C16** (shape_fit, load-bearing) SURVIVED: Running acf-doctor at the end of /acf-setup, after /acf-mandate row changes and as a post-merge-housekeeping step adds call sites to one command and duplicates no existing check in those skills.
  - Evidence: plugins/arch-compliance/skills/acf-mandate/SKILL.md:107-114 plugins/arch-compliance/skills/acf-setup/SKILL.md:229 plugins/arch-compliance/skills/acf-setup/SKILL.md:246-249
  - Reasoning: Searched acf-setup, acf-mandate and post-merge-housekeeping for 'llm', 'workflow', '@v', 'pin', 'lint', 'eslint', 'stale' and 'drift'. acf-mandate's validation snippet (:107-114) refuses schema, contract, prompt-id, auditor and anchor faults; it reads no workflow and does not check call-site reachability of llm rows. acf-setup step 8 (:229) probes whether ci or precommit selects any active ast or guard row via acf-check-diff. That is a different question from 'is an llm row at ci run by any workflow'. Step 8 also prints the `@v<version>` pin (:246-249), which the doctor later verifies: producer and verifier, not two checks. post-merge-housekeeping has no workflow-pin or registry check, and its only CI interaction is the post-merge run check (:131-144). scripts/check_installed_skills.py byte-checks installed skills against the clone, not workflow pins. The new call sites duplicate no existing check.

## Unanchored findings

- [refuter, blocking] prior_runs's raise condition hits more than the two hm files: cy holds 8 run-detail-named files for the SvelteKit spec in an older hand layout with no `Outcome: **X**` line and no ``Spec: `p` @ `sha` `` line, so the gate and housekeeping would refuse that spec. The prescribed remedy (a decision file) does not fit BLOCKED full runs, and the §1 claim that cy has none of these files is false. (cy:docs/reviews/adr_runs/2026-09-01-sveltekit-migration-design_v1_2026-09-01.md:3)
- [refuter, blocking] D1 gives no rule by which a decision file makes prior_runs stop raising on the unparseable hand-written file it remedies, so the 'one-time decision file' cannot clear the refusal as written. (hm:docs/reviews/adr_runs/SLUG_AUTHORITY_AND_PROTECTED_BOOK_ROOT_v4_2026-09-02.md:3)
- [refuter, important] The stale-pin drift in §1 came from upstream releases (v0.3.5 on 2026-11-27 onward), after cy's pin was current. So the doctor's post-merge placement catches it only on a later unrelated host merge after the installed plugin updates, not 'where it is introduced'. (cy:.github/workflows/arch-compliance.yml:18)
- [refuter, advisory] AGENTS.md:15-20 still names CLEARED_BY_VERIFICATION_PASS as a gate outcome that proceeds to plan-writing. D2's prose-change list touches only AGENTS.md:22-25, so the repository doctrine keeps describing the old outcome vocabulary. (AGENTS.md:17)
- [sweeper, important] AGENTS.md:15-19 still names CLEARED_BY_VERIFICATION_PASS as a gate outcome that proceeds to plan-writing, with the header as the record, and has no owner_cleared exit. D1 removes only lines 22-25, so after the change this repository's own doctrine contradicts the dispatch rule's `cleared` stop and D2's decision record. (AGENTS.md:15-19)
- [sweeper, important] D1 lists gate step 11's 'version fallback' as a consumer whose latest run detail becomes prior_runs' latest full run, but step 11 counts header lines in the spec and selects no run detail. Following the spec literally would silently change how the header version N is derived. (plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:374-378)
- [sweeper, advisory] Gate step 3's fallback still says the most recent detail may be 'a verification-pass record'. Under prior_runs a full run cannot be one, and hand-written ones now raise, yet the spec does not list this sentence among the prose that changes. (plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:184-186)
- [sweeper, advisory] D5's test recipe `git grep -n 'detection="llm"' -- plugins/arch-compliance/python` already matches judge.py:254, a Finding constructor argument and not a registry.active call. The 'only caller' test is a name sweep that will either fail spuriously or miss a selector written as `m.detection == "llm"`, such as judge.py:214. (plugins/arch-compliance/python/acf/judge.py:254)
- [sweeper, advisory] Host-detector file location is implemented three times. Extracting located_detector_files from approval.file_digests leaves registry.load_mandates and detectors/host.load_host_detector with their own RepoTree.file(parse_host_detector_ref(...)) locators, so the 'one locator' framing covers one of three owners. (plugins/arch-compliance/python/acf/registry.py:185-197)
- [sweeper, important] The D6 'console script' needs a [project.scripts] entry in pyproject.toml, which the spec's list of changed surfaces never names, even though §2 cites this table as the console-script inventory. (pyproject.toml:18-22)

## Raw payloads

### refuter

```json
{
 "reviewer": "refuter",
 "claim_verdicts": [
  {
   "id": "C1",
   "verdict": "SURVIVED",
   "evidence": "hm:docs/reviews/adr_runs/MARGIN_WRAP_FOOTNOTE_COLLISION_v3_2026-08-19.md:12; hm:docs/reviews/adr_runs/SLUG_AUTHORITY_AND_PROTECTED_BOOK_ROOT_v4_2026-09-02.md:3; plugins/arch-compliance/python/acf/adr/run_detail.py:85",
   "reasoning": "I ran the spec's anchored grep `^\\**Outcome:\\**.*CLEARED_BY_VERIFICATION_PASS` from each root. hm returned exactly those two files. cy returned nothing, and so did this repository: its two unanchored hits in LEAN_GATE_AND_HOST_DOCTOR_v2 records are quotations, not Outcome lines. The layouts differ. MARGIN has a bolded outcome at :12, `Spec:` with no `@ sha` at :3, and its commit on an `Over:` line at :4. SLUG has an unbolded outcome at :3, a bold `**Spec:**` with no sha at :5, and its commit in prose at :7. render_run_detail emits ``Spec: `p` @ `sha` `` (:85) and `Outcome: **X**` (:87), and neither hm file matches that. The narrow claim holds. But see the unanchored finding on cy's other unparseable run-detail files."
  },
  {
   "id": "C2",
   "verdict": "SURVIVED",
   "evidence": "plugins/arch-compliance/python/acf/adr/run_detail.py:85; plugins/arch-compliance/python/acf/adr/run_detail.py:87; plugins/arch-compliance/python/acf/adr/run_detail.py:179-186",
   "reasoning": "write_run_detail (:179) writes render_run_detail(run, result) (:186), which emits ``Spec: `{spec_path}` @ `{commit_sha}` `` at :85 and ``Outcome: **{outcome}**`` at :87. The literal line wraps path and sha in backticks, which the claim's `Spec: <path> @ <sha>` paraphrase leaves out; a parser must strip them. post-merge-housekeeping reference.md:33 already documents the backticked form."
  },
  {
   "id": "C3",
   "verdict": "SURVIVED",
   "evidence": "plugins/arch-compliance/python/acf/adr/gate.py:157-165; plugins/arch-compliance/python/acf/adr/gate.py:288-289",
   "reasoning": "Rule 1 loops over every load-bearing claim. When verdicts.get(claim.id) is None it appends a 'received no verdict from any reviewer' blocking reason (:157-165). Any blocking entry sets outcome BLOCKED (:288-289). So with the full claim set extracted and only two reviewers' payloads, any load-bearing claim in the other two families has no verdict, and the run is BLOCKED."
  },
  {
   "id": "C4",
   "verdict": "SURVIVED",
   "evidence": "plugins/arch-compliance/skills/responding-to-adversarial-review/SKILL.md:83-87",
   "reasoning": "§2 (heading at :57) defines the delta pre-flight. It dispatches one fresh agent with reviewers/sweeper.md, adds refuter.md when the revision changed premises, and passes only the claims the revision added or changed. :87 says it 'writes no ledger row and its verdicts never travel to the real reviewers.'"
  },
  {
   "id": "C5",
   "verdict": "REFUTED",
   "evidence": "cy:.github/workflows/arch-compliance.yml:18; git -C Cayenne log -- .github/workflows/arch-compliance.yml (only a983c365, 2026-11-24); this repo tags v0.3.4 2026-11-21, v0.3.5 2026-11-27",
   "reasoning": "Two links hold. The llm row soft.react-boundaries at [ci, audit] arrived in bootstrap commit 30de27b6 (2026-11-19). The ESLint host rows arrived in later commits c01f3270, e0e36e0b, 5e501271, 8e683eb5 and 775a97c0. The pin link fails. a983c365 created the workflow, and its own comment calls it '/acf-setup step 8'. It pinned @v0.3.4, which was the current release that day: v0.3.4 was tagged 2026-11-21 and v0.3.5 not until 2026-11-27. The workflow has no other commit. So the drift §1 reports (pin v0.3.4 against plugin 0.3.8) was not introduced by any host commit, setup run or row change. It arose from upstream plugin releases, and a doctor run at a983c365's merge would have found nothing. Post-merge doctor runs on later merges would still catch it once the installed plugin updated, so the mechanism may work, but the history premise is false."
  },
  {
   "id": "C6",
   "verdict": "SURVIVED",
   "evidence": "plugins/arch-compliance/python/acf/judge.py:214; plugins/arch-compliance/python/acf/judge.py:230; plugins/arch-compliance/python/acf/cli_check_llm.py:61-63",
   "reasoning": "cli_check_llm passes registry.mandates, every row, to run_judge (:61-63). run_judge filters only on detection == 'llm' (:214) and reviews each such mandate (:230). It never reads call_sites or runs_at, and it does not even filter on status. Changing call_sites from [ci, audit] to [audit] therefore changes no row acf-check-llm judges. acf-check-diff never selects llm rows (cli_check_diff.py:93-95)."
  },
  {
   "id": "C7",
   "verdict": "REFUTED",
   "evidence": "plugins/arch-compliance/python/acf/judge.py:214; plugins/arch-compliance/python/acf/cli_check_diff.py:93-95; config/architecture/ARCHITECTURE.md:155-169",
   "reasoning": "Nothing consumes `ci` on an llm row. acf-check-llm ignores call_sites (judge.py:214). acf-check-diff selects only ast and guard rows (cli_check_diff.py:93-95). Doctrine says call_sites select Tier-1 gate sites and nothing else, and requires a Tier-1 site only of ast and guard rows (ARCHITECTURE.md:164-169). An llm row on a host that runs acf-check-llm is judged identically at [audit], which the spec's own D6 relies on. So the registry could refuse llm rows at diff sites without reading workflows and lose nothing. The 'cannot refuse without reading workflows' rationale does not hold (non-load-bearing)."
  },
  {
   "id": "C8",
   "verdict": "SURVIVED",
   "evidence": ".github/actions/check-diff/action.yml:44-53; .github/actions/check-diff/action.yml:100; plugins/arch-compliance/skills/acf-setup/SKILL.md:246-249",
   "reasoning": "The composite action resolves ACF_PLUGIN_ROOT from $GITHUB_ACTION_PATH/../../.., which is the checkout at the pinned ref (:44-53). It pip-installs from there (:100), so it runs the code of the pinned tag. The CI runner has no 'installed plugin' to compare against."
  },
  {
   "id": "C9",
   "verdict": "SURVIVED",
   "evidence": "config/architecture/mandates.yml:41-50; plugins/arch-compliance/python/acf/registry.py:64-69; plugins/arch-compliance/python/acf/registry.py:130-142",
   "reasoning": "soft.react-boundaries here is detection llm, call_sites [ci, audit], status: unenforced (:41-50). is_active is status != 'unenforced' (registry.py:64-65). runs_at requires is_active (:68-69). active() filters on runs_at (:130-142). I also ran the producers recipe: exactly four llm hits, at mandates.yml:44, mandates.yml:135, python-service:94 and react-app:39."
  },
  {
   "id": "C10",
   "verdict": "SURVIVED",
   "evidence": "plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:323; plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:366; plugins/arch-compliance/skills/responding-to-adversarial-review/SKILL.md:49; plugins/arch-compliance/skills/responding-to-adversarial-review/SKILL.md:197; plugins/arch-compliance/tests/test_adr_host_acceptance.py:90; tests/test_self_host.py:36",
   "reasoning": "I ran the recipe. Its hits that open the file or act on rows are:\n- the ledger.py:89 model field;\n- test_adr_host_acceptance.py:90 and test_adr_ledger.py rows the tests built themselves;\n- the path-string comparisons in test_self_host.py:36 and test_adr_host.py:28;\n- the gate's append at SKILL.md:323, with its re-read at :335-339;\n- housekeeping's append at :366;\n- the companion skill's readers at :49/:52 and :197.\nThe gate SKILL.md:209/:319/:348/:413 and reference.md:21 hits are prose. No python module reads the ledger. A wider grep for 'ledger' under skills/scripts/.github/python found no other reader. hm and cy have no script reading the ledger; only their adr.yml names it."
  },
  {
   "id": "C11",
   "verdict": "REFUTED",
   "evidence": "plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:350-354; plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:128-143; hm:docs/reviews/adr_runs/MARGIN_WRAP_FOOTNOTE_COLLISION_v3_2026-08-19.md:3",
   "reasoning": "Two consumers read those files today: gate step 2b-ii's 'Any cleared variant (including ... CLEARED_BY_VERIFICATION_PASS)' branch (SKILL.md:142-143), and housekeeping's dispatch_commit_sha selection by highest (int(N), date) (SKILL.md:350-354). The spec reroutes both through prior_runs. But its replacement does not serve them. D1 says any run-detail-named file for the stem that does not parse 'makes prior_runs raise' and names the remedy 'write a decision file'. Nothing in D1 makes a decision file exempt the hand-written file, which stays in runs_dir and still fails to parse. So after the remedy, prior_runs still raises for those specs, and both the gate and post-merge-housekeeping stay refused on them permanently. The deletion leaves its live consumers with no working path."
  }
 ],
 "unanchored_findings": [
  {
   "summary": "prior_runs's raise condition hits more than the two hm files: cy holds 8 run-detail-named files for the SvelteKit spec in an older hand layout with no `Outcome: **X**` line and no ``Spec: `p` @ `sha` `` line, so the gate and housekeeping would refuse that spec. The prescribed remedy (a decision file) does not fit BLOCKED full runs, and the §1 claim that cy has none of these files is false.",
   "evidence": "cy:docs/reviews/adr_runs/2026-09-01-sveltekit-migration-design_v1_2026-09-01.md:3",
   "severity": "blocking"
  },
  {
   "summary": "D1 gives no rule by which a decision file makes prior_runs stop raising on the unparseable hand-written file it remedies, so the 'one-time decision file' cannot clear the refusal as written.",
   "evidence": "hm:docs/reviews/adr_runs/SLUG_AUTHORITY_AND_PROTECTED_BOOK_ROOT_v4_2026-09-02.md:3",
   "severity": "blocking"
  },
  {
   "summary": "The stale-pin drift in §1 came from upstream releases (v0.3.5 on 2026-11-27 onward), after cy's pin was current. So the doctor's post-merge placement catches it only on a later unrelated host merge after the installed plugin updates, not 'where it is introduced'.",
   "evidence": "cy:.github/workflows/arch-compliance.yml:18",
   "severity": "important"
  },
  {
   "summary": "AGENTS.md:15-20 still names CLEARED_BY_VERIFICATION_PASS as a gate outcome that proceeds to plan-writing. D2's prose-change list touches only AGENTS.md:22-25, so the repository doctrine keeps describing the old outcome vocabulary.",
   "evidence": "AGENTS.md:17",
   "severity": "advisory"
  }
 ],
 "looked_for_but_did_not_find": [
  "any other run-detail-named file in hm or in this repository whose Outcome/Spec lines fail the write_run_detail layout (only the two hm files fail; cy has 8)",
  "a python module under plugins/arch-compliance/python that opens the ledger file",
  "a script in hm or cy that reads adversarial_design_ledger.jsonl",
  "any use of call_sites or runs_at in judge.py or cli_check_llm.py",
  "any commit after a983c365 touching cy:.github/workflows/arch-compliance.yml",
  "a test or package code consuming CLEARED_BY_VERIFICATION_PASS outside skill prose and AGENTS.md"
 ]
}
```

### sweeper

```json
{
 "reviewer": "sweeper",
 "claim_verdicts": [
  {
   "id": "C12",
   "verdict": "REFUTED",
   "evidence": "plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:374-378",
   "reasoning": "Searched the skills by behaviour for run-history selection: 'highest', '(int(N)', 'latest', 'most recent', '_v<N>' and '_response_'. Real selectors were found in three places: gate step 2b-ii (SKILL.md:128-131), step 3's anchor and fallback (SKILL.md:179-186), and post-merge-housekeeping's dispatch_commit_sha (post-merge-housekeeping/SKILL.md:350-354 and reference.md:30-34). prior_runs does take over those three. Step 11 is not a fourth. Its 'version fallback' (SKILL.md:374-378) counts `**Adversarial review:**` header lines in the spec and selects no run detail. The spec's claim that 'the latest run detail' in that step 'becomes the latest full run from prior_runs' therefore describes text that does not exist. If step 11 were rewired to prior_runs, the version-numbering rule would change silently, from a count of header lines to a count of full-run files. A prose copy of the exit rule also stays outside acf.adr.history. AGENTS.md:15-19 still lists CLEARED_BY_VERIFICATION_PASS as an outcome that proceeds to plan-writing. It lists no owner_cleared exit, which the dispatch rule's `cleared` result introduces. D1 removes only AGENTS.md:22-25. Gate 2b-ii's branch 'no run detail, but a response record exists' (SKILL.md:144-146) keeps its own selection over runs_dir, outside prior_runs. That is a narrower, separate job and is acceptable. The claim's 'no second selector or prose copy remains' does not hold as written."
  },
  {
   "id": "C13",
   "verdict": "SURVIVED",
   "evidence": "plugins/arch-compliance/python/acf/registry.py:130-142 plugins/arch-compliance/python/acf/cli_check_diff.py:94-96 plugins/arch-compliance/python/acf/judge.py:214",
   "reasoning": "Searched acf/ for every caller of `.active(` and every `detection` filter. The only `registry.active` callers are in cli_check_diff (ast/guard at :95, and by detector at :139-140, :208, :212) and in registry.host_rows (:147, which keeps ast/guard host rows only). Today no code selects active llm rows at given call sites, so unrun_llm_rows would be the first and only owner of that selection and of the notice wording. The nearest other llm-row selector is judge.run_judge at judge.py:214 (`m.detection == \"llm\"`). It ignores call sites and status, and its job differs: choosing what to judge, not what goes unrun. That is ADJACENT, not a second owner of this responsibility. One caveat: the D5 test recipe `git grep -n 'detection=\"llm\"'` also matches judge.py:254, a Finding constructor keyword argument that is not a selector. The test as specified sweeps by name, and the next selector written as `m.detection == \"llm\"` will escape it (see the advisory finding)."
  },
  {
   "id": "C14",
   "verdict": "SURVIVED",
   "evidence": "plugins/arch-compliance/python/acf/approval.py:127-143 plugins/arch-compliance/python/acf/registry.py:185-197 plugins/arch-compliance/python/acf/detectors/host.py:78-95",
   "reasoning": "Searched for every caller of parse_host_detector_ref and of RepoTree(...).file(rel_path) on a detector reference. file_digests (approval.py:131-140) locates and reads every host row's file, which is what the doctor needs, so it is the nearest shape. Extracting located_detector_files from it does not fork it, and the doctor adds no locator of its own, so the literal claim holds. But file_digests is not the only locator. load_mandates locates host detector files at registry.py:185-197, and load_host_detector locates them again at detectors/host.py:78-95. After the change three implementations of 'locate a host detector file under the repo' remain. The extraction would be the natural point to collapse them (see relationships and two_owner_counts)."
  },
  {
   "id": "C15",
   "verdict": "REFUTED",
   "evidence": "AGENTS.md:15-19 plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:184-186 pyproject.toml:18-22",
   "reasoning": "I re-did the sweep by behaviour rather than by the listed names. The listed items are real: test_adr_skill_invariants.py:126-127 and :173, README.md:121, ARCHITECTURE.md:268, SKILL.md:142-143 and :410, and both profiles' llm rows at python-service/mandates.yml:97 and react-app/mandates.yml:42. These tracked statements change with the design but are absent from the list. (1) AGENTS.md:15-19 names CLEARED_BY_VERIFICATION_PASS as a gate outcome that proceeds to plan-writing, with approval 'minted in the spec header'. Under D1 and D2 that is a `verification_pass` decision, and the new owner_cleared exit is missing from it. (2) Gate step 3's fallback (SKILL.md:184-186) names 'a verification-pass record' as a possible latest detail; under prior_runs a full run can no longer be one. (3) pyproject.toml [project.scripts] (:18-22) needs an acf-doctor entry for the 'console script' D6 promises. (4) The acf-mandate and post-merge-housekeeping skill prose gains doctor steps, and acf-setup step 10's list of written paths (acf-setup/SKILL.md:323) is named only for adr.yml. Those are implied by D6 and D7 but are not in the enumerated list. (5) responding-to-adversarial-review/SKILL.md:144-145 says a verification pass 'owes no record'. That now coexists with D2's decision file and GateDecision row, and should say it owes no response record. The claim's 'every' does not survive."
  },
  {
   "id": "C16",
   "verdict": "SURVIVED",
   "evidence": "plugins/arch-compliance/skills/acf-mandate/SKILL.md:107-114 plugins/arch-compliance/skills/acf-setup/SKILL.md:229 plugins/arch-compliance/skills/acf-setup/SKILL.md:246-249",
   "reasoning": "Searched acf-setup, acf-mandate and post-merge-housekeeping for 'llm', 'workflow', '@v', 'pin', 'lint', 'eslint', 'stale' and 'drift'. acf-mandate's validation snippet (:107-114) refuses schema, contract, prompt-id, auditor and anchor faults; it reads no workflow and does not check call-site reachability of llm rows. acf-setup step 8 (:229) probes whether ci or precommit selects any active ast or guard row via acf-check-diff. That is a different question from 'is an llm row at ci run by any workflow'. Step 8 also prints the `@v<version>` pin (:246-249), which the doctor later verifies: producer and verifier, not two checks. post-merge-housekeeping has no workflow-pin or registry check, and its only CI interaction is the post-merge run check (:131-144). scripts/check_installed_skills.py byte-checks installed skills against the clone, not workflow pins. The new call sites duplicate no existing check."
  }
 ],
 "unanchored_findings": [
  {
   "summary": "AGENTS.md:15-19 still names CLEARED_BY_VERIFICATION_PASS as a gate outcome that proceeds to plan-writing, with the header as the record, and has no owner_cleared exit. D1 removes only lines 22-25, so after the change this repository's own doctrine contradicts the dispatch rule's `cleared` stop and D2's decision record.",
   "evidence": "AGENTS.md:15-19",
   "severity": "important"
  },
  {
   "summary": "D1 lists gate step 11's 'version fallback' as a consumer whose latest run detail becomes prior_runs' latest full run, but step 11 counts header lines in the spec and selects no run detail. Following the spec literally would silently change how the header version N is derived.",
   "evidence": "plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:374-378",
   "severity": "important"
  },
  {
   "summary": "Gate step 3's fallback still says the most recent detail may be 'a verification-pass record'. Under prior_runs a full run cannot be one, and hand-written ones now raise, yet the spec does not list this sentence among the prose that changes.",
   "evidence": "plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:184-186",
   "severity": "advisory"
  },
  {
   "summary": "D5's test recipe `git grep -n 'detection=\"llm\"' -- plugins/arch-compliance/python` already matches judge.py:254, a Finding constructor argument and not a registry.active call. The 'only caller' test is a name sweep that will either fail spuriously or miss a selector written as `m.detection == \"llm\"`, such as judge.py:214.",
   "evidence": "plugins/arch-compliance/python/acf/judge.py:254",
   "severity": "advisory"
  },
  {
   "summary": "Host-detector file location is implemented three times. Extracting located_detector_files from approval.file_digests leaves registry.load_mandates and detectors/host.load_host_detector with their own RepoTree.file(parse_host_detector_ref(...)) locators, so the 'one locator' framing covers one of three owners.",
   "evidence": "plugins/arch-compliance/python/acf/registry.py:185-197",
   "severity": "advisory"
  },
  {
   "summary": "The D6 'console script' needs a [project.scripts] entry in pyproject.toml, which the spec's list of changed surfaces never names, even though §2 cites this table as the console-script inventory.",
   "evidence": "pyproject.toml:18-22",
   "severity": "important"
  }
 ],
 "looked_for_but_did_not_find": [
  "An existing workflow-pin staleness check in skills, scripts or tests (searched '@v', 'check-diff@', 'version' in tests/, the acf-setup and post-merge-housekeeping skills, and scripts/check_installed_skills.py). Only tests/test_acf_setup_wiring.py:53 checks the printed snippet shape.",
  "An existing check that an llm row at ci or precommit has a runner (searched 'no gate runs', 'llm.*call.site' and 'call_sites.*llm' in acf/). None; the 'no gate runs it' rule in acf-mandate covers built-in ast/guard rows only.",
  "An existing lint-duplication detector for host rows (searched 'eslint', 'lint' in skills and acf/). None.",
  "A prior on-record rejection of a full-run cap (searched 'run cap', 'cap on runs', 'limit on full runs', 'max_runs', 'retire the spec' in docs/ outside docs/reviews). None in the corpus.",
  "An existing acf-doctor or doctor command (searched 'doctor' across the tracked tree outside docs/reviews and the spec). None.",
  "Other code parsers of run-detail filenames (searched '_response_', '_v{', 'runs_dir' in plugins/arch-compliance/python). Only run_detail_path at run_detail.py:44 builds names; nothing parses them in code."
 ],
 "relationships": [
  {
   "new_element": "acf.adr.history.prior_runs",
   "responsibility": "select a spec's latest full run from runs_dir by highest (int(N), date), excluding _response_",
   "existing_site": "plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:128-131",
   "relationship": "SUBSUMED",
   "required_resolution": "prior_runs becomes the container. Gate 2b-ii, step 3's anchor (SKILL.md:179-186) and post-merge-housekeeping's dispatch_commit_sha (post-merge-housekeeping/SKILL.md:350-354, reference.md:30-34) all become calls to it. Step 11 is not part of this set.",
   "non_merge_justification": null
  },
  {
   "new_element": "acf.adr.history.prior_runs",
   "responsibility": "derive the spec version N for the step-11 header line",
   "existing_site": "plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:374-378",
   "relationship": "ADJACENT",
   "required_resolution": "Keep step 11's header-line count. Delete step 11 from D1's consumer list, or state explicitly that N's fallback changes from a header-line count to a full-run count.",
   "non_merge_justification": "Step 11 counts `**Adversarial review:**` header lines inside the spec (Status-line version wins); it never reads runs_dir. Merging it into prior_runs would change a numbering rule, not remove a duplicate selector."
  },
  {
   "new_element": "acf.adr.history.dispatch",
   "responsibility": "decide when a spec's run series should stop and escalate",
   "existing_site": "plugins/arch-compliance/skills/responding-to-adversarial-review/SKILL.md:208-217",
   "relationship": "ADJACENT",
   "required_resolution": "dispatch owns the gate-side stop. The companion skill's §5 stays author-side guidance and should point to dispatch's ask_owner rather than imply a separate count.",
   "non_merge_justification": "§5's stop conditions are qualitative author heuristics (harm refuted twice, rising blocking findings) that read no file and gate nothing; dispatch is a mechanical allowance over committed run files. They share vocabulary, not a decision."
  },
  {
   "new_element": "acf.adr.history.dispatch (cleared result) and the decision file",
   "responsibility": "state which gate exits proceed to plan-writing",
   "existing_site": "AGENTS.md:15-19",
   "relationship": "BOUNDARY_CUT",
   "required_resolution": "AGENTS.md's terminal-state bullet should defer to the gate's dispatch result: CLEARED, CLEARED_WITH_ABSORPTIONS, or a `verification_pass` / `owner_cleared` decision. Drop CLEARED_BY_VERIFICATION_PASS as an outcome name.",
   "non_merge_justification": "Not merged because the spec does not list this bullet; it is a second, stale statement of the exit rule that must be redrawn, not kept."
  },
  {
   "new_element": "unrun_llm_rows(registry, sites)",
   "responsibility": "select llm-detection rows from the registry",
   "existing_site": "plugins/arch-compliance/python/acf/judge.py:214",
   "relationship": "ADJACENT",
   "required_resolution": "None needed. unrun_llm_rows owns 'active llm rows at sites'; run_judge keeps 'all llm rows to judge'. The D5 test should assert on registry.active callers via AST, not a text grep.",
   "non_merge_justification": "run_judge deliberately ignores call_sites and status (it judges unenforced rows too) and runs per diff; unrun_llm_rows filters by active and sites to report reachability. Collapsing them would make the judge respect call_sites, which the spec explicitly preserves (D6: acf-check-llm ignores call_sites)."
  },
  {
   "new_element": "located_detector_files(repo, rows)",
   "responsibility": "locate a host detector file in the repository from its detector reference",
   "existing_site": "plugins/arch-compliance/python/acf/registry.py:185-197",
   "relationship": "PARTIAL_OVERLAP",
   "required_resolution": "Shared responsibility R is resolving `<path>.py:<callable>` to a located file via RepoTree.file(parse_host_detector_ref(...)), failing loud when missing. Abstraction: one per-reference locator (for example located_detector_file(tree, ref)) that located_detector_files maps over. load_mandates (registry.py:185-197) and load_host_detector (detectors/host.py:89-95) also call it, keeping only their own error class (UnknownDetectorError) and their private duties: the existence refusal at load, and import with a digest check.",
   "non_merge_justification": "The spec extracts only from approval.file_digests; the registry's load-time existence check and the host loader's import path each keep a private copy of the same locate step, with different exception types."
  },
  {
   "new_element": "located_detector_files(repo, rows)",
   "responsibility": "locate a host detector file in the repository from its detector reference",
   "existing_site": "plugins/arch-compliance/python/acf/detectors/host.py:78-95",
   "relationship": "PARTIAL_OVERLAP",
   "required_resolution": "Same abstraction as above. load_host_detector consumes the per-reference locator, then keeps its import, cache and digest check private.",
   "non_merge_justification": "The spec does not touch the host loader; its locate step stays duplicated after the extraction."
  },
  {
   "new_element": "acf-doctor workflow pin check",
   "responsibility": "relate the CI action pin to the installed plugin version",
   "existing_site": "plugins/arch-compliance/skills/acf-setup/SKILL.md:246-249",
   "relationship": "ADJACENT",
   "required_resolution": "acf-setup step 8 produces the pin and the doctor verifies it. Both should name the same source, and the doctor uses importlib.metadata.version('acf'), which test_antigravity_plugin.py:54-59 keeps equal to plugin.json.",
   "non_merge_justification": "Step 8 prints a snippet once at setup; the doctor re-reads committed workflows later. Producer and verifier of one form, not two checks."
  },
  {
   "new_element": "acf-doctor unrun-llm-row check",
   "responsibility": "verify that a configured call site actually gates something",
   "existing_site": "plugins/arch-compliance/skills/acf-setup/SKILL.md:229",
   "relationship": "ADJACENT",
   "required_resolution": "Keep both. Step 8 asks whether a site selects any active ast/guard row (via acf-check-diff's refusal); the doctor asks whether an active llm row at a diff site has any workflow running acf-check-llm.",
   "non_merge_justification": "Different row classes and a different source of truth: registry selection versus workflow contents."
  },
  {
   "new_element": "acf-doctor (as a post-merge-housekeeping step)",
   "responsibility": "check installed plugin consistency before or after a merge",
   "existing_site": "scripts/check_installed_skills.py:1",
   "relationship": "ADJACENT",
   "required_resolution": "None. check_installed_skills byte-compares installed skills against the clone; the doctor reads the host setup (registry, workflows, detector files).",
   "non_merge_justification": "Different subjects: plugin install integrity versus host configuration drift. Neither reads the other's inputs."
  },
  {
   "new_element": "D3 re-dispatch rule (budget of one per reviewer, two triggers)",
   "responsibility": "bound re-dispatch of a reviewer subagent whose payload is unusable",
   "existing_site": "plugins/arch-compliance/tests/test_adr_skill_prose.py:200-205",
   "relationship": "ADJACENT",
   "required_resolution": "None required. The architecture-review step 5 rule ('Re-dispatch a partial group once') stays separate. A shared prose pattern could be named, but the payload contracts differ.",
   "non_merge_justification": "architecture-review re-dispatches on partial surface coverage and then splits into slices; the gate re-dispatches on a contract violation or restated citation with a whole-payload replacement. Different triggers, different recovery, different skills."
  },
  {
   "new_element": "GateDecision ledger model",
   "responsibility": "persist a gate record in the ledger",
   "existing_site": "plugins/arch-compliance/python/acf/adr/ledger.py:64-171",
   "relationship": "ADJACENT",
   "required_resolution": "A third model beside LedgerRow and LedgerAmendment, appended through the shared _append_json_line.",
   "non_merge_justification": "LedgerRow needs dispatch measurements and a commit_sha; LedgerAmendment carries counters keyed on spec_path+commit_sha. A decision has neither shape, and the spec reuses the shared append and date validators rather than forking them."
  }
 ],
 "two_owner_counts": {
  "locate a host detector file from its detector reference": 3,
  "select llm-detection rows from the registry": 2,
  "state which gate exits proceed to plan-writing (gate dispatch vs AGENTS.md:15-19)": 2,
  "select files for a spec under runs_dir (prior_runs vs gate 2b-ii response-record branch)": 2,
  "bounded reviewer re-dispatch rule (gate D3 vs architecture-review step 5)": 2,
  "relate the CI action pin to the installed version (acf-setup step 8 producer vs acf-doctor verifier)": 2
 },
 "document_conflicts": [
  {
   "doc_path": "AGENTS.md",
   "doc_line": 17,
   "contract_quote": "Only `CLEARED`, `CLEARED_WITH_ABSORPTIONS` (absorptions folded in) or `CLEARED_BY_VERIFICATION_PASS` proceeds to plan-writing.",
   "conflict_kind": "contradicts"
  },
  {
   "doc_path": "config/architecture/ARCHITECTURE.md",
   "doc_line": 268,
   "contract_quote": "A verification pass writes no ledger record; the spec's header line is its record",
   "conflict_kind": "contradicts"
  },
  {
   "doc_path": "plugins/arch-compliance/skills/responding-to-adversarial-review/SKILL.md",
   "doc_line": 144,
   "contract_quote": "A revision that is precision-only end-to-end takes the controller verification pass instead and owes no record.",
   "conflict_kind": "contradicts"
  },
  {
   "doc_path": "docs/design/ADR_GATE_HOST_CONTRACT.md",
   "doc_line": 248,
   "contract_quote": "adr.yml declares runs_dir and ledger_path (the two host values)",
   "conflict_kind": "restates"
  }
 ]
}
```

