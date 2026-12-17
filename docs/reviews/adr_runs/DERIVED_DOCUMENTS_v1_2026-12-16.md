# Adversarial design review — full detail

Spec: `docs/design/DERIVED_DOCUMENTS.md` @ `b4f85ed99ffc0de0208b0bd8ff0dd68f2adbe275`
Kinds: feature
Outcome: **BLOCKED**
BLOCKED on 5 claim verdicts and 3 blocking findings
Claims: 26 · Reviewers: 4 · Converged: 3

## Blocking reasons

- load-bearing claim C8 (premise) is REFUTED: changed_files runs git diff <scope> --name-only --diff-filter=ACMR (diff.py:109): deletions excluded, a rename reports only the new path. This one list is what cli_check_diff hands built-in guards in both ci and precommit modes. The deleted-file trigger cannot fire from it.
- load-bearing claim C9 (premise) is REFUTED: Status and severity apply (enforcement.py:62, :67), but the exemption line lookup reads only file_lines, filled only for changed .py/.ts/.tsx/.svelte files (cli_check_diff.py:160-163, :197-199); a .md document or an unchanged .ts document is absent, so a token on the quote's line is never seen. Host guards back-fill file_lines (host.py:233-242); the built-in path does not. token_exempted recognises only '# token: reason' or '// token: reason' (enforcement.py:32).
- load-bearing claim C13 (mandate) is REFUTED: Housekeeping reads host declarations from ## Post-merge (SKILL.md:18-19), 'A declaration is a bold-labelled bullet in ## Post-merge' (SKILL.md:30), three record forms (SKILL.md:23-26), and the table column is 'Declaration in ## Post-merge' (reference.md:5). The spec adds a declaration outside ## Post-merge and a fourth record form without amending these lines, nor ## Declared, never defaulted (ARCHITECTURE.md:232-237). Single point of definition is sound, but consistency with the ## Post-merge rule does not hold as written.
- load-bearing claim C16 (shape_fit) is REFUTED: Same registry and diff gate hold. Not the nearest shape: build_artifact_args defaults params; fail_loud_ratchet (DIFF_CALL_SITES, reads beyond the changed list, cli_check_diff.py:221-235) is nearer. It forks the diff input: changed_files uses --diff-filter=ACMR --name-only (diff.py:109), so the deletion trigger needs a second lister. 'No new declaration form' is wrong: BuiltinDetector has no params validator (registry.py:42-44). Exemptions need file_lines, filled only for changed code files (enforcement.py:38-47, cli_check_diff.py:160-163).
- load-bearing claim C26 (implementability) is REFUTED: make_line_lookup reads only file_lines; the gate fills it for scanned code files and host-guard findings only, not built-in guards; an untouched or .md document's tokens are never honored. token_exempted accepts only # or // comments (enforcement.py:32).
- [refuter] A deleted described file cannot reach the guard: _scan_changed skips any changed path not on disk, and changed_files already excludes deletions, so section 3.1 steps 1-2 (trigger on deletion) have no input. (plugins/arch-compliance/python/acf/cli_check_diff.py:153-155)
- [compliance] §3.1 steps 1-2 rely on a changed-file list including deletions and both sides of a rename; the gate builds it with git diff --name-only --diff-filter=ACMR, so the deletion trigger cannot fire and the §3.5 test cannot pass. (plugins/arch-compliance/python/acf/diff.py:109)
- [hardening] The changed-file list the gate hands built-in guards is git diff --name-only --diff-filter=ACMR: no deletions, only a rename's new path; the deleted-described-file trigger never fires and the §3.5 test cannot pass as designed. (plugins/arch-compliance/python/acf/diff.py:109)

## Absorptions

- PARTIAL_OVERLAP: 'guard trigger over changed files, deletions and rename sides included (§3.1 step 1-2)' shares responsibility 'list the paths a diff scope changed' with plugins/arch-compliance/python/acf/diff.py:104-110 — Extend acf.diff.changed_files with a status filter, or add one acf.diff function returning name-status with D and both rename sides, so every guard consumes one diff lister.
- SUBSUMED: '`describes` glob matching and search-set enumeration (§3.1 step 4, §7)' shares responsibility 'match repository-relative POSIX paths against host globs' with plugins/arch-compliance/python/acf/repo.py:102 — Consume acf.repo.path_matches / RepoTree.files; no fnmatch or git pathspec.
- PARTIAL_OVERLAP: 'post-merge-housekeeping step 5 derived-document check (§3.4)' shares responsibility 'find documents a merge left describing old or incomplete behaviour' with plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:298-304 — Fold the declared documents into step 5's existing sweep as declared targets read from the row, rather than a parallel bullet.

## Converged findings

- [4 reviewers: refuter, hardening, compliance, sweeper] The changed-file list the gate hands built-in guards (git diff --name-only --diff-filter=ACMR) has no deletions and only a rename's new side, so the deleted-described-file trigger in section 3.1 cannot fire and its test cannot pass.
  - evidence: `plugins/arch-compliance/python/acf/diff.py:109`
  - evidence: `plugins/arch-compliance/python/acf/cli_check_diff.py:153-155`
- [4 reviewers: refuter, hardening, compliance, sweeper] Exemption tokens cannot suppress this guard's findings: the line lookup reads only file_lines, filled for changed .py/.ts/.tsx/.svelte files and host-guard findings, never for a built-in guard's document; token_exempted accepts only # or // forms.
  - evidence: `plugins/arch-compliance/python/acf/enforcement.py:41-45`
  - evidence: `plugins/arch-compliance/python/acf/cli_check_diff.py:160-163`
  - evidence: `plugins/arch-compliance/python/acf/detectors/host.py:233-242`
- [3 reviewers: refuter, compliance, sweeper] The section 3.2 example row omits the required Mandate fields languages, exemption_tokens and arch_anchor, so it fails registry loading as written.
  - evidence: `plugins/arch-compliance/python/acf/registry.py:83-87`

## refuter

### Claim verdicts

#### C1 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_check_diff.py:143, plugins/arch-compliance/python/acf/cli_check_diff.py:217-219, plugins/arch-compliance/python/acf/cli_check_diff.py:132-133, plugins/arch-compliance/python/acf/cli_check_diff.py:97`
- reasoning: _scan_changed receives repo (:133) and computes changed = changed_files(...) (:143). It then loops registry.active(sites, detector=BUILD_ARTIFACT_DETECTOR_ID) and calls scan_build_artifact_paths(changed, **build_artifact_args(params)) (:217-219). A new built-in can sit beside this loop. 'Both diff call sites' is not two code locations: it is the one function, run with sites = {args.call_site} for ci or precommit (:97). Wiring it once covers both. Caveat: 'changed' is narrower than the spec assumes (see C8).

#### C2 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/registry.py:249-253, plugins/arch-compliance/python/acf/registry.py:144-150, plugins/arch-compliance/python/acf/registry.py:207-216, config/architecture/ARCHITECTURE.md:178-180`
- reasoning: _check_builtin refuses an active built-in row whose id differs from the detector's contract mandate_id (:249-253). MandateRegistry._unique_ids refuses any repeated id, active or not (:144-150). Together these allow at most one row per built-in detector. load_mandates also reserves built-in ids against other kinds of rows (:207-216). The doctrine states the same rule at ARCHITECTURE.md:178-180.

#### C3 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/registry.py:89, plugins/arch-compliance/python/acf/registry.py:102-115, plugins/arch-compliance/python/acf/registry.py:42-44, plugins/arch-compliance/python/acf/registry.py:243-259`
- reasoning: Mandate.params is an optional dict[str, Any] (:89). The only validator on it, _json_params (:102-115), checks that it round-trips through JSON. BuiltinDetector holds only mandate_id and call_sites (:42-44). _check_builtin checks detector existence, mandate id and call sites, and never reads params (:243-259). No per-detector shape check exists today.

#### C4 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/detectors/fsm_guard.py:18-23, plugins/arch-compliance/python/acf/detectors/fsm_guard.py:39-40, plugins/arch-compliance/python/acf/cli_check_diff.py:176-182`
- reasoning: fsm_guard_args uses params.get(key, "") for both keys (:18-23). scan_fsm_writes strips them with no failure (:39-40). cli_check_diff passes mandate.params or {} through this helper (:176-182), so a missing key becomes an empty string, not an error.

#### C5 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/detectors/__init__.py:33-57, plugins/arch-compliance/python/acf/registry.py:254-259, plugins/arch-compliance/hooks/posttooluse_gate.py:372`
- reasoning: KNOWN_DETECTORS maps each detector id to BuiltinDetector(mandate_id, call_sites). fail_loud_ratchet alone carries DIFF_CALL_SITES (__init__.py:53-55). _check_builtin refuses a row that declares a Tier-1 site its detector does not serve (registry.py:254-259), so a hook site is refused for such a detector. The PostToolUse hook wires each built-in explicitly (posttooluse_gate.py:372 calls scan_build_artifact_paths), so a new guard is absent from the hook unless someone adds it there.

#### C6 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/detectors/host.py:217-231, plugins/arch-compliance/python/acf/cli_check_diff.py:110, config/architecture/ARCHITECTURE.md:144-154, docs/design/HOST_DETECTOR_LOCAL_APPROVAL.md:74`
- reasoning: Host guards run through scan_host_guards with approved digests (host.py:217-231); cli_check_diff gets the digests from require_approval unless --trusted-checkout is passed (:110). The deferral holds; 'only under the local approval' is strictly 'under the approval or a declared trusted checkout' (HOST_DETECTOR_LOCAL_APPROVAL.md:74).

#### C7 — UNPROVEN
- evidence: `searched docs/design/DERIVED_DOCUMENTS.md and plugins/arch-compliance/hooks/posttooluse_gate.py for any timing measurement or hook time budget`
- reasoning: No measurement or hook time budget supports 'too slow'; exclusion is mechanically possible (C5), the reason is asserted, not shown.

#### C8 — REFUTED
- evidence: `plugins/arch-compliance/python/acf/diff.py:109, plugins/arch-compliance/python/acf/diff.py:104-110, plugins/arch-compliance/python/acf/cli_check_diff.py:143`
- reasoning: changed_files runs git diff <scope> --name-only --diff-filter=ACMR (diff.py:109): deletions excluded, a rename reports only the new path. This one list is what cli_check_diff hands built-in guards in both ci and precommit modes. The deleted-file trigger cannot fire from it.

#### C9 — REFUTED
- evidence: `plugins/arch-compliance/python/acf/enforcement.py:41-45, plugins/arch-compliance/python/acf/enforcement.py:62-67, plugins/arch-compliance/python/acf/enforcement.py:32, plugins/arch-compliance/python/acf/cli_check_diff.py:160-163, plugins/arch-compliance/python/acf/cli_check_diff.py:197-199, plugins/arch-compliance/python/acf/detectors/host.py:233-242`
- reasoning: Status and severity apply (enforcement.py:62, :67), but the exemption line lookup reads only file_lines, filled only for changed .py/.ts/.tsx/.svelte files (cli_check_diff.py:160-163, :197-199); a .md document or an unchanged .ts document is absent, so a token on the quote's line is never seen. Host guards back-fill file_lines (host.py:233-242); the built-in path does not. token_exempted recognises only '# token: reason' or '// token: reason' (enforcement.py:32).

### Unanchored findings

- **important**: The spec's example row (section 3.2) omits the required Mandate fields languages, exemption_tokens and arch_anchor, so that YAML would fail registry loading as written.
  - evidence: `plugins/arch-compliance/python/acf/registry.py:83-87`
- **blocking**: A deleted described file cannot reach the guard: _scan_changed skips any changed path not on disk, and changed_files already excludes deletions, so section 3.1 steps 1-2 (trigger on deletion) have no input.
  - evidence: `plugins/arch-compliance/python/acf/cli_check_diff.py:153-155`
- **important**: A document whose findings must honor exemption tokens needs its lines put into file_lines as scan_host_guards does; the spec leaves this unstated and the built-in guard loop never does it.
  - evidence: `plugins/arch-compliance/python/acf/detectors/host.py:233-242`

### Looked for but did not find

- any --diff-filter that includes D, or rename-old-side handling, in acf/diff.py changed_files
- any per-detector params validation in registry.py _check_builtin or BuiltinDetector
- any code in cli_check_diff that loads file_lines for non-.py/.ts/.svelte paths or for built-in guard findings
- a hook timing budget or benchmark supporting the claim that the guard is too slow for PostToolUse
- a second built-in row per detector being allowed anywhere (duplicate ids are refused at registry.py:144-150)

## compliance

### Claim verdicts

#### C10 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:216-218; plugins/arch-compliance/python/acf/registry.py:89-115; plugins/arch-compliance/python/acf/registry.py:42-44; plugins/arch-compliance/python/acf/detectors/fsm_guard.py:18-23; docs/design/DERIVED_DOCUMENTS.md:117-127`
- reasoning: Missing declarations fail loud per doctrine; the new BuiltinDetector validator makes every params field required at load; an empty ignore is declared, not defaulted. Separate problem: the example row omits Mandate's required fields (unanchored).

#### C11 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:304-306; config/architecture/ARCHITECTURE.md:60-61; docs/design/DERIVED_DOCUMENTS.md:105-106; plugins/arch-compliance/python/acf/cli_check_diff.py:162`
- reasoning: utf-8 reads as the gate already does (cli_check_diff.py:162); run_git decodes UTF-8; POSIX paths used. Gap: non-UTF-8 described files (advisory).

#### C12 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:28-32; plugins/arch-compliance/python/acf/cli_check_diff.py:114-116; docs/design/DERIVED_DOCUMENTS.md:106-109`
- reasoning: Missing document / empty glob fail the gate; the gate turns typed ACF errors into exit 1 (cli_check_diff.py:114-116). Holds provided a typed AcfError subclass is raised; spec names none.

#### C13 — REFUTED
- evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:18-26; plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:30-32; plugins/arch-compliance/skills/post-merge-housekeeping/reference.md:5; config/architecture/ARCHITECTURE.md:232-237; docs/design/DERIVED_DOCUMENTS.md:176-181`
- reasoning: Housekeeping reads host declarations from ## Post-merge (SKILL.md:18-19), 'A declaration is a bold-labelled bullet in ## Post-merge' (SKILL.md:30), three record forms (SKILL.md:23-26), and the table column is 'Declaration in ## Post-merge' (reference.md:5). The spec adds a declaration outside ## Post-merge and a fourth record form without amending these lines, nor ## Declared, never defaulted (ARCHITECTURE.md:232-237). Single point of definition is sound, but consistency with the ## Post-merge rule does not hold as written.

#### C14 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:263-274; docs/design/DERIVED_DOCUMENTS.md:150-160; docs/design/DERIVED_DOCUMENTS.md:168-176`
- reasoning: Setup and housekeeping prose are generic; host paths only under cy:. acf-setup has no test row (ARCHITECTURE.md:274).

#### C15 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:317-320; plugins/arch-compliance/.claude-plugin/plugin.json:3; plugins/arch-compliance/.cursor-plugin/plugin.json:4; plugins/arch-compliance/.antigravity-plugin/plugin.json:5; pyproject.toml:3`
- reasoning: All four manifests read 0.6.0; spec moves all to 0.7.0 with the installed-skills check. Tag duty is a merger process rule.

### Unanchored findings

- **blocking**: §3.1 steps 1-2 rely on a changed-file list including deletions and both sides of a rename; the gate builds it with git diff --name-only --diff-filter=ACMR, so the deletion trigger cannot fire and the §3.5 test cannot pass.
  - evidence: `plugins/arch-compliance/python/acf/diff.py:109`
- **important**: Exemption-token suppression does not work for most declared documents: file_lines is filled only for changed .py/.ts/.tsx/.svelte files, and token_exempted accepts only # or // forms.
  - evidence: `plugins/arch-compliance/python/acf/cli_check_diff.py:160-203`
- **important**: The §3.2 example row omits languages, exemption_tokens and arch_anchor (required Mandate fields) and never says which doctrine heading arch_anchor names or that setup must add it.
  - evidence: `plugins/arch-compliance/python/acf/registry.py:83-87`
- **important**: Housekeeping's absent-row 'skipped' record gives an absent declaration a built-in meaning; neither ## Declared, never defaulted nor SKILL.md's record forms is amended.
  - evidence: `config/architecture/ARCHITECTURE.md:232-237`
- **advisory**: §3.4 does not name the package loaders and path_matches for the housekeeping step, leaving room for a by-eye re-implementation in skill prose.
  - evidence: `config/architecture/ARCHITECTURE.md:419-421`
- **advisory**: check_documents resolves paths against a root without saying it goes through acf.repo.RepoTree, which test_repo_tree_guard.py enforces.
  - evidence: `config/architecture/ARCHITECTURE.md:127-133`
- **advisory**: A non-UTF-8 described file raises UnicodeDecodeError, which cli_check_diff does not catch; the spec does not say how undecodable files are handled.
  - evidence: `plugins/arch-compliance/python/acf/cli_check_diff.py:114`
- **advisory**: At precommit the default mode is staged, but §3.1 step 4 searches files on disk; the spec does not say which content a precommit run checks.
  - evidence: `plugins/arch-compliance/python/acf/diff.py:95-101`

### Looked for but did not find

- ## Build artifacts: not touched by this design.
- ## Fail-loud ratchet: the guard follows the ratchet's diff-sites-only shape (detectors/__init__.py:53-55).
- ## Façade sinks / ## FSM transitions: no sink or state field involved.
- ## React boundaries / ## Soft fail-loud smells: no such surface involved.
- ## Frozen ledger format: no ledger field changes.
- ## Live consumers: check_documents has two live consumers.
- ## Host detectors and call sites: consistent with ARCHITECTURE.md:175-182.
- ## Scoped refactor: the BuiltinDetector change is within scope.

### Unstated mandates

- ## One owner for host paths — check_documents must resolve paths through RepoTree; the spec leaves it to the builder.
- ## One base exception — the fail-loud path must raise an AcfError subclass; the spec names none.
- ## High-frequency misses — the housekeeping step matches globs in skill prose without naming the package loaders or matchers.
- ## No completeness claims — 'the changed-file list the gate already hands every built-in guard' is false for the ratchet; risk row 2's 'never' is contradicted by run-time-composed labels.

## sweeper

### Claim verdicts

#### C16 — REFUTED
- evidence: `plugins/arch-compliance/python/acf/diff.py:109; plugins/arch-compliance/python/acf/registry.py:42-44; plugins/arch-compliance/python/acf/registry.py:243-258; plugins/arch-compliance/python/acf/enforcement.py:38-47; plugins/arch-compliance/python/acf/cli_check_diff.py:160-163; plugins/arch-compliance/python/acf/cli_check_diff.py:221-235; plugins/arch-compliance/python/acf/detectors/build_artifacts.py:15-18`
- reasoning: Same registry and diff gate hold. Not the nearest shape: build_artifact_args defaults params; fail_loud_ratchet (DIFF_CALL_SITES, reads beyond the changed list, cli_check_diff.py:221-235) is nearer. It forks the diff input: changed_files uses --diff-filter=ACMR --name-only (diff.py:109), so the deletion trigger needs a second lister. 'No new declaration form' is wrong: BuiltinDetector has no params validator (registry.py:42-44). Exemptions need file_lines, filled only for changed code files (enforcement.py:38-47, cli_check_diff.py:160-163).

#### C17 — SURVIVED
- evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:298-304; plugins/arch-compliance/python/acf/registry.py:271; plugins/arch-compliance/python/acf/judge.py:29-37; plugins/arch-compliance/tests/test_builtin_detectors.py:233-248`
- reasoning: No mechanism checks document-to-code label existence for hosts. Near: missing_anchors (other direction), a README repo test, and housekeeping step 5's *.md grep (overlapping purpose, recorded as a relationship).

#### C18 — UNPROVEN
- evidence: `plugins/arch-compliance/python/acf/cli_check_diff.py:118-120; plugins/arch-compliance/python/acf/enforcement.py:65`
- reasoning: check_documents(repo_root, params) cannot receive the changed-file list the search set and trigger need; exemption suppression lives in apply_registry outside it, so setup's run shows findings the gate would suppress.

### Unanchored findings

- **important**: The deleted-described-file trigger cannot fire: changed list built with --diff-filter=ACMR --name-only, no deletions, only a rename's new side.
  - evidence: `plugins/arch-compliance/python/acf/diff.py:109`
- **important**: Exemption tokens do not reach findings on .md or untouched documents: line lookup knows only changed .py/.ts/.tsx/.svelte files; token_exempted needs # or //.
  - evidence: `plugins/arch-compliance/python/acf/cli_check_diff.py:160-163`
- **advisory**: §7 leaves glob matching open; the doctrine already records two glob dialects; the spec should name acf.repo.path_matches / RepoTree.files as the one matcher, including for housekeeping.
  - evidence: `plugins/arch-compliance/python/acf/repo.py:102`
- **advisory**: A second diff-only built-in breaks the test asserting fail_loud_ratchet is the only one; the dispatch-contract fixture builds rows with no params for every detector, which a required-params validator fails. Neither test named in §3.5.
  - evidence: `plugins/arch-compliance/tests/test_builtin_detectors.py:33-37`
- **advisory**: The §3.2 example row omits languages, exemption_tokens and arch_anchor.
  - evidence: `plugins/arch-compliance/python/acf/registry.py:83-87`

### Looked for but did not find

- An existing mechanism that checks a document's quoted strings exist in code
- An existing load-time per-built-in params validator
- A second owner of 'run the label check for setup'

### Relationships

- PARTIAL_OVERLAP: `guard trigger over changed files, deletions and rename sides included (§3.1 step 1-2)` — responsibility `list the paths a diff scope changed` — existing `plugins/arch-compliance/python/acf/diff.py:104-110`
  - resolution: Extend acf.diff.changed_files with a status filter, or add one acf.diff function returning name-status with D and both rename sides, so every guard consumes one diff lister.
- SUBSUMED: ``describes` glob matching and search-set enumeration (§3.1 step 4, §7)` — responsibility `match repository-relative POSIX paths against host globs` — existing `plugins/arch-compliance/python/acf/repo.py:102`
  - resolution: Consume acf.repo.path_matches / RepoTree.files; no fnmatch or git pathspec.
- ADJACENT: `derived_document_labels guard (whole-tree read at diff sites only)` — responsibility `a built-in guard that runs only at ci/precommit and reads files beyond the changed list` — existing `plugins/arch-compliance/python/acf/cli_check_diff.py:221-235`
  - resolution: Model wiring and registration on fail_loud_ratchet; the ratchet-only test becomes a set.
  - non-merge: They share only the diff-only, read-the-tree execution shape, not a check.
- ADJACENT: `params validator on BuiltinDetector (§3.2)` — responsibility `validate a built-in row at registry load` — existing `plugins/arch-compliance/python/acf/registry.py:243`
  - resolution: Call the new validator from _check_builtin.
  - non-merge: _check_builtin validates id and call sites; params shape is a new responsibility at the same entry point.
- PARTIAL_OVERLAP: `post-merge-housekeeping step 5 derived-document check (§3.4)` — responsibility `find documents a merge left describing old or incomplete behaviour` — existing `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:298-304`
  - resolution: Fold the declared documents into step 5's existing sweep as declared targets read from the row, rather than a parallel bullet.
- ADJACENT: `derived_document_labels label existence check` — responsibility `check that names one artifact quotes exist in another` — existing `plugins/arch-compliance/python/acf/registry.py:271`
  - resolution: None. They stay separate.
  - non-merge: missing_anchors checks doctrine headings in the other direction with a whole-line match; inputs, rule and surface differ.

### Two-owner counts

- match repository paths against globs: 4
- list a diff scope's changed paths: 2
- list tracked files via git ls-files: 2
- sweep documents a merge left stale: 3
- apply the label check's findings with suppression: 2

### Document conflicts

- `config/architecture/ARCHITECTURE.md:177` (contradicts): `fail_loud_ratchet` runs at `ci` and `precommit` only; every other built-in runs at every Tier-1 site.
- `config/architecture/ARCHITECTURE.md:362` (restates): two path-glob dialects, `acf.repo.path_matches` (the review's target tree) and `fnmatch` ... kept apart

## hardening

### Claim verdicts

#### C19 — SURVIVED
- evidence: `docs/design/DERIVED_DOCUMENTS.md:49, plugins/arch-compliance/python/acf/registry.py:178, plugins/arch-compliance/python/acf/cli_check_llm.py:1`
- reasoning: Rejection reasons are written (anti-goal, non-goals); unrun_llm_rows (registry.py:178-185) shows acf-check-diff runs only ast and guard rows, LLM judgment is the separate Tier-2 CLI. Guard sits at rung 3. Advisory: rung 1 never considered.

#### C20 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/repo.py:102, docs/design/DERIVED_DOCUMENTS.md:140`
- reasoning: Labels come from the document's own text; path_matches (repo.py:102-119, '**/' at :69-75) matches the example document against its own describes glob, so without exclusion every label passes.

#### C21 — SURVIVED
- evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:299, docs/design/DERIVED_DOCUMENTS.md:84`
- reasoning: An unquoted control produces no match by construction; today's step 5 git grep over *.md (SKILL.md:299) skips a .ts guide, so a new check is needed. Its post-merge placement is advisory.

#### C22 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/registry.py:41, plugins/arch-compliance/python/acf/registry.py:220, plugins/arch-compliance/python/acf/registry.py:243`
- reasoning: Frozen two-field dataclass; a trailing optional field keeps existing constructions valid; load_mandates routes active built-in rows through _check_builtin (registry.py:220-221, 243-260), the seam for a validator. Caveat: loaders without known_detectors (inject_constraints.py:104, cli_check_llm.py:54) skip it; none runs the guard.

#### C23 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/repo.py:150, plugins/arch-compliance/python/acf/diff.py:86, plugins/arch-compliance/python/acf/adr/citations.py:95`
- reasoning: RepoTree.files(include, exclude) walks with the same glob semantics; tracked filter via git ls-files through existing wrappers, used elsewhere (citations.py:95); reachable from _scan_changed. The changed-file half omits deletions (filed separately).

#### C24 — SURVIVED
- evidence: `plugins/arch-compliance/skills/acf-setup/SKILL.md:70, plugins/arch-compliance/skills/acf-mandate/SKILL.md:89`
- reasoning: Setup Step 4 installs and verifies import acf before Step 5; acf-mandate runs package helpers in inline python snippets (:89-103).

#### C25 — SURVIVED
- evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:105, plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:116`
- reasoning: Step 1 obtains the merge commit (gh pr view, or git log --grep fallback); <sha>^1..<sha> gives the PR diff. Caveats: step 5 must carry the SHA forward; a rebase merge is not covered by the first-parent rule.

#### C26 — REFUTED
- evidence: `plugins/arch-compliance/python/acf/cli_check_diff.py:217, plugins/arch-compliance/python/acf/detectors/host.py:232, plugins/arch-compliance/python/acf/enforcement.py:41`
- reasoning: make_line_lookup reads only file_lines; the gate fills it for scanned code files and host-guard findings only, not built-in guards; an untouched or .md document's tokens are never honored. token_exempted accepts only # or // comments (enforcement.py:32).

### Unanchored findings

- **blocking**: The changed-file list the gate hands built-in guards is git diff --name-only --diff-filter=ACMR: no deletions, only a rename's new path; the deleted-described-file trigger never fires and the §3.5 test cannot pass as designed.
  - evidence: `plugins/arch-compliance/python/acf/diff.py:109`
- **important**: Exemption tokens cannot work for this guard as wired: the built-in call site never puts the document's lines in file_lines; the spec also never says what comment form a token takes in a prose document.
  - evidence: `plugins/arch-compliance/python/acf/cli_check_diff.py:217`
- **advisory**: The added-control check runs after merge, the timing the spec used to reject Approach A, and the spec does not say why a PR-time Tier-2 LLM check was not used.
  - evidence: `plugins/arch-compliance/python/acf/cli_check_llm.py:1`
- **advisory**: Rung 1 never considered: when a declared document is code, it could import its labels from the constants the screens render, making a stale label impossible.
  - evidence: `docs/design/DERIVED_DOCUMENTS.md:30`
- **advisory**: The params validator runs only on loads passing known_detectors; other loaders load a malformed row cleanly; acceptable only because none runs the guard.
  - evidence: `plugins/arch-compliance/hooks/inject_constraints.py:104`

### Looked for but did not find

- An existing seam that fills file_lines for built-in guard findings (only scan_host_guards does, host.py:232-246)
- Any caller of changed_files other than cli_check_diff._scan_changed that includes deletions
- A git-tracked file enumerator on RepoTree
- A repair-on-load, normalizer or silent fallback in the design
- A spec justification for running the added-control check after merge rather than at PR time

### Mechanism traces

- **derived_document_labels guard (label-existence check)**
  - invalid state: exists label L captured by label_pattern in declared document D such that L is not a substring of any tracked file matching D.describes, other than a declared document
  - producer: `plugins/arch-compliance/python/acf/cli_check_diff.py:143`
  - rung 3 (highest applicable 3); repairs=False
  - hardening rejected because: Most such changes alter no wording; a check that demands a document edit each time is noise and gets switched off.
  - spec citation: `docs/design/DERIVED_DOCUMENTS.md:63`
- **params validator on BuiltinDetector, called at registry load**
  - invalid state: row.detector == 'derived_document_labels' and params malformed
  - producer: `plugins/arch-compliance/python/acf/registry.py:89`
  - rung 3 (highest applicable 3); repairs=False
  - spec citation: `docs/design/DERIVED_DOCUMENTS.md:117`
- **unused-ignore finding**
  - invalid state: exists entry e in D.ignore such that no label captured from D equals e after trimming
  - producer: `plugins/arch-compliance/python/acf/cli_check_diff.py:143`
  - rung 3 (highest applicable 3); repairs=False
  - spec citation: `docs/design/DERIVED_DOCUMENTS.md:98`
- **broken-declaration fail-loud (missing document, glob matching no file)**
  - invalid state: D.path is not an existing file, or a describes glob matches nothing
  - producer: `plugins/arch-compliance/python/acf/diff.py:109`
  - rung 3 (highest applicable 3); repairs=False
  - spec citation: `docs/design/DERIVED_DOCUMENTS.md:106`
- **post-merge-housekeeping step 5 derived-document check for added controls**
  - invalid state: merge diff adds a user-facing control in a described file, D unchanged, and D does not mention it
  - producer: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:105`
  - rung 5 (highest applicable 3); repairs=False
  - hardening rejected because: so a *new* control the document should mention is considered, which a label check cannot see.
  - spec citation: `docs/design/DERIVED_DOCUMENTS.md:168`
- **/acf-setup one-off check_documents run**
  - invalid state: at declaration time, exists label L in D not found in D's search set
  - producer: `plugins/arch-compliance/skills/acf-setup/SKILL.md:70`
  - rung 3 (highest applicable 3); repairs=False
  - spec citation: `docs/design/DERIVED_DOCUMENTS.md:153`

## Claims

- **C1** [premise] [load-bearing]: acf.cli_check_diff already hands each built-in guard the changed-file list and has the repository root available, and a new built-in guard can be wired beside scan_build_artifact_paths at both diff call sites (ci and precommit).
  - spec citation: `plugins/arch-compliance/python/acf/cli_check_diff.py:219`
- **C2** [premise] [load-bearing]: A built-in mandate id is reserved for its built-in row, so a host can have at most one active row per built-in detector; this is why the design puts every document in one row's params list.
  - spec citation: `config/architecture/ARCHITECTURE.md`
- **C3** [premise] [load-bearing]: Mandate already has an optional params field, and registry loading checks only that params holds JSON values; no per-detector shape check exists today.
  - spec citation: `plugins/arch-compliance/python/acf/registry.py:103-112`
- **C4** [premise]: fsm_guard_args substitutes an empty string for a missing params key rather than failing.
  - spec citation: `plugins/arch-compliance/python/acf/detectors/fsm_guard.py:18-23`
- **C5** [premise] [load-bearing]: KNOWN_DETECTORS registers each built-in with its mandate id and call sites, and fail_loud_ratchet is registered with DIFF_CALL_SITES only, so a built-in can be kept out of the PostToolUse hook.
  - spec citation: `plugins/arch-compliance/python/acf/detectors/__init__.py:33-57`
- **C6** [premise] [load-bearing]: Deferral: a host that wants its own command run already can, by writing a host guard (detector: <path>.py:<callable>), and that path runs host code only under the local approval; so running a host command is out of scope for this design.
  - spec citation: `config/architecture/ARCHITECTURE.md`
- **C7** [premise]: Deferral: the guard is excluded from the PostToolUse hook because reading every described file on each edit is too slow. The spec offers no measurement.
  - spec citation: `None`
- **C8** [premise] [load-bearing]: The changed-file list the gate computes includes deleted paths and both sides of a rename, at ci (--base) and at precommit (staged / worktree). The spec offers no citation.
  - spec citation: `None`
- **C9** [premise] [load-bearing]: Findings from a built-in guard pass through the registry, so the row's status and severity apply and the row's exemption_tokens on the finding's source line suppress it, also for a finding located in a non-code document such as a .ts or .md file. The spec offers no citation.
  - spec citation: `None`
- **C10** [mandate] [load-bearing]: Every params field (label_pattern, documents, each document's path, describes, ignore) is required with no default, satisfying ## Declared, never defaulted.
  - spec citation: `config/architecture/ARCHITECTURE.md`
- **C11** [mandate]: Reading files with encoding utf-8 and using POSIX paths satisfies ## Declared text decoding and ## POSIX paths for the new guard.
  - spec citation: `config/architecture/ARCHITECTURE.md`
- **C12** [mandate] [load-bearing]: Failing the gate on every run of the row when a declared document is missing or a describes glob matches no file satisfies ## Fail loud.
  - spec citation: `config/architecture/ARCHITECTURE.md`
- **C13** [mandate] [load-bearing]: Housekeeping reading the derived-document list from the mandate row rather than a ## Post-merge bullet is consistent with ## Single point of definition and with ## Post-merge's rule for host declarations, and the reference.md host declarations table may record a concern whose declaration lives outside ## Post-merge.
  - spec citation: `plugins/arch-compliance/skills/post-merge-housekeeping/reference.md`
- **C14** [mandate]: The new acf-setup step and the housekeeping step 5 prose name no host, satisfying ## Prose names no host.
  - spec citation: `config/architecture/ARCHITECTURE.md`
- **C15** [mandate]: Bumping to 0.7.0 in the four manifests satisfies ## Release discipline for the skill prose changes.
  - spec citation: `config/architecture/ARCHITECTURE.md`
- **C16** [shape_fit] [load-bearing]: The guard extends the existing built-in guard shape (like ops.no-build-artifacts): same registry, same params field, same diff gate; it adds no new gate, file kind or declaration form.
  - spec citation: `plugins/arch-compliance/python/acf/detectors/build_artifacts.py:15-18`
- **C17** [shape_fit] [load-bearing]: No existing ACF mechanism (built-in detector, LLM prompt id, review rule, doctor check or housekeeping step) already checks that a document's quoted labels exist in code, so the built-in creates no second way to do it.
  - spec citation: `None`
- **C18** [sweep]: check_documents is the one implementation of the check, used by both the diff gate and setup's one-off run; setup adds no second checking path.
  - spec citation: `None`
- **C19** [mechanism_justification] [load-bearing]: A Tier-1 label-existence guard is the right mechanism; requiring a document edit whenever described code changes is rejected as noise, and an LLM judge as out of Tier-1 scope.
  - spec citation: `None`
- **C20** [mechanism_justification] [load-bearing]: Declared documents must be left out of the search set because a document always contains its own quotes and would pass every label.
  - spec citation: `None`
- **C21** [mechanism_justification] [load-bearing]: The housekeeping step 5 check for added controls is needed because a label-existence check cannot see a new control the document fails to mention.
  - spec citation: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:292`
- **C22** [implementability] [load-bearing]: BuiltinDetector (a dataclass of mandate_id and call_sites) can gain an optional params validator that registry loading calls for an active row of that detector, without changing other built-ins.
  - spec citation: `plugins/arch-compliance/python/acf/registry.py:42-44`
- **C23** [implementability] [load-bearing]: The search set (working-tree files tracked by git or in the changed-file list, matching describes globs, excluding declared documents) can be enumerated with an existing repo-tree helper or git ls-files from where built-in guards run.
  - spec citation: `None`
- **C24** [implementability] [load-bearing]: acf-setup can run check_documents once through a short Python snippet, as the gate skills call package helpers, with the package importable at setup time.
  - spec citation: `None`
- **C25** [implementability] [load-bearing]: Housekeeping step 5 can obtain the merged pull request's diff range, which for a squash merge is the merge commit against its first parent, from what step 1 already records.
  - spec citation: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:292`
- **C26** [implementability] [load-bearing]: Exemption-token suppression can read the source line of a finding located in the document (a non-code file), since the gate fills file_lines for paths it did not scan as code.
  - spec citation: `None`
