# Adversarial design review — full detail

Spec: `docs/design/DERIVED_DOCUMENTS.md` @ `1859804723090f676757f6e04e8277ca35457816`
Kinds: feature
Outcome: **BLOCKED**
BLOCKED on 3 claim verdicts; no blocking finding
Claims: 29 · Reviewers: 4 · Converged: 4

## Blocking reasons

- load-bearing claim C4 (premise) is REFUTED: Load-time half holds (only _json_params). 'No per-detector params check exists today' is false: forbid_facade_sink raises DetectorPackError for a missing/invalid target_literal_re (facade_sinks.py:44-55), fsm_transition_guard for missing state_field/validator_name (fsm_guard.py:42-43), at scan time. The load-time validator is a second params-checking mechanism; the spec should say so and whether existing scan-time checks stay or move.
- load-bearing claim C17 (shape_fit) is REFUTED: Registration and wiring confirmed. The ratchet lists files with Path.rglob + fnmatch (the second glob dialect), not RepoTree.files; raises DetectorPackError; defaults params. Built-in params are already checked at scan time in fsm_guard and facade_sinks (DetectorPackError); a load-time validator is a second mechanism. Setup step and step-5 diff procedure are further new elements.
- load-bearing claim C19 (shape_fit) is REFUTED: reference.md:14 gives 'which documents step 5 reconciles beyond its Markdown grep' to the tracking documents bullet with a per-document closing rule; a separate derived documents bullet is a second owner ('Each concern has one owner'). The diff-reading procedure is new, not a re-aim of the keyword sweep.

## Absorptions

- PARTIAL_OVERLAP: '## Post-merge **derived documents** bullet' shares responsibility 'declare which documents step 5 reconciles beyond its Markdown grep, and how' with plugins/arch-compliance/skills/post-merge-housekeeping/reference.md:14 — Keep one declaration, the tracking documents bullet; a derived document becomes a tracking document whose closing rule points to the docs.derived-document-labels row.
- PARTIAL_OVERLAP: 'BuiltinDetector.params_validator' shares responsibility "validate a built-in row's params" with plugins/arch-compliance/python/acf/detectors/fsm_guard.py:41-43 — Make params_validator the one place, moving fsm and facade required-key checks into validators, or record the split as a breach kept apart under ## Single point of definition.
- SUBSUMED: 'check_documents file listing' shares responsibility 'list repository files by include/exclude globs' with plugins/arch-compliance/python/acf/repo.py:150 — Consume RepoTree.files as the spec says.

## Converged findings

- [2 reviewers: refuter, compliance] The load-time params_validator also runs in the PostToolUse hook, which loads with KNOWN_DETECTORS; a bad derived-documents row fails every hook run though the hook never runs the guard, and the spec names only acf-check-diff.
  - evidence: `plugins/arch-compliance/hooks/posttooluse_gate.py:152`
- [2 reviewers: refuter, sweeper] A load-time params_validator is a second params-checking mechanism beside the existing scan-time required-key checks in fsm_guard and facade_sinks (DetectorPackError); the spec neither names nor consolidates them.
  - evidence: `plugins/arch-compliance/python/acf/detectors/fsm_guard.py:41-43`
  - evidence: `plugins/arch-compliance/python/acf/detectors/facade_sinks.py:44-55`
- [2 reviewers: compliance, hardening] Declared document paths passed as RepoTree.files exclude globs: a path with no '/' matches that basename at any depth and glob metacharacters are interpreted; compare as literal keys or refuse such paths.
  - evidence: `plugins/arch-compliance/python/acf/repo.py:117-118`
- [2 reviewers: compliance, hardening] RepoTree.files walks the whole working tree (untracked, gitignored, .git, node_modules); the search set's scope and cost are unstated.
  - evidence: `plugins/arch-compliance/python/acf/repo.py:161-177`

## refuter

### Claim verdicts

#### C1 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/detectors/__init__.py:53-55; plugins/arch-compliance/python/acf/registry.py:254-258; plugins/arch-compliance/hooks/posttooluse_gate.py:302-380; plugins/arch-compliance/tests/test_builtin_detectors.py:33-37`
- reasoning: fail_loud_ratchet alone has DIFF_CALL_SITES (test pins it); _check_builtin refuses a row declaring an unserved Tier-1 site; the hook's _scan_paths never calls the ratchet, so a diff-only built-in is not run there.

#### C2 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_check_diff.py:221-235; plugins/arch-compliance/python/acf/cli_check_diff.py:143-145`
- reasoning: The ratchet loop calls scan_ratchet(repo, ...) from the row's params without the changed list; a check_documents(repo, mandate.params) loop fits beside it.

#### C3 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/registry.py:249-253; plugins/arch-compliance/python/acf/registry.py:143-151; plugins/arch-compliance/python/acf/registry.py:207-216; config/architecture/ARCHITECTURE.md:178-180`
- reasoning: Built-in row id must equal its contract mandate id; ids unique across rows; built-in ids reserved; so at most one row per built-in detector.

#### C4 — REFUTED
- evidence: `plugins/arch-compliance/python/acf/registry.py:89; plugins/arch-compliance/python/acf/registry.py:102-115; plugins/arch-compliance/python/acf/detectors/facade_sinks.py:44-55; plugins/arch-compliance/python/acf/detectors/fsm_guard.py:18-43`
- reasoning: Load-time half holds (only _json_params). 'No per-detector params check exists today' is false: forbid_facade_sink raises DetectorPackError for a missing/invalid target_literal_re (facade_sinks.py:44-55), fsm_transition_guard for missing state_field/validator_name (fsm_guard.py:42-43), at scan time. The load-time validator is a second params-checking mechanism; the spec should say so and whether existing scan-time checks stay or move.

#### C5 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_check_diff.py:160-215; plugins/arch-compliance/python/acf/detectors/host.py:233-242; plugins/arch-compliance/python/acf/enforcement.py:38-47; plugins/arch-compliance/python/acf/enforcement.py:64-66`
- reasoning: file_lines filled only for changed code files and host-guard flagged files; an untouched or non-code document gets no exemption. Qualifications: a changed .ts document would be present; host.py shows loading lines is a one-step addition.

#### C6 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_check_diff.py:82-88; plugins/arch-compliance/python/acf/cli_check_diff.py:110; plugins/arch-compliance/python/acf/detectors/host.py:217-231; config/architecture/ARCHITECTURE.md:184-187`
- reasoning: Host guards run under require_approval unless --trusted-checkout; a host can run its own command through one.

#### C7 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_check_diff.py:98-116; plugins/arch-compliance/python/acf/exceptions.py:5`
- reasoning: _scan_changed runs inside the try at :98-113; AcfInputError is caught, printed as 'acf: <message>', exit 1.

#### C8 — SURVIVED
- evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:18-26; plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:30-32`
- reasoning: SKILL.md:30 declaration rule and :24 absent form confirmed; step 5 recording and step 8 reporting are consistent.

#### C9 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/registry.py:16; plugins/arch-compliance/python/acf/registry.py:85; plugins/arch-compliance/python/acf/registry.py:117-136; plugins/arch-compliance/tests/test_diff_cli.py:325-334; plugins/arch-compliance/tests/test_builtin_detectors.py:126`
- reasoning: Language literal includes 'none'; _row_shape requires languages only for host ast rows; a fixture has an active guard row with languages: none; exemption_tokens: [] loads in fixtures.

### Unanchored findings

- **advisory**: The load-time params_validator also runs in the PostToolUse hook, which loads with known_detectors; a bad derived-documents row makes the hook fail on every edit though the guard never runs there; the spec mentions only acf-check-diff.
  - evidence: `plugins/arch-compliance/hooks/posttooluse_gate.py:152`
- **advisory**: A validator on BuiltinDetector means acf.detectors (imported by the hook) must import the new module or its validator; the spec does not say it stays free of heavy imports.
  - evidence: `plugins/arch-compliance/python/acf/detectors/__init__.py:9-31`
- **advisory**: exemption_tokens: [] should be presented as a decision, not a necessity: scan_host_guards already loads flagged files' lines.
  - evidence: `plugins/arch-compliance/python/acf/detectors/host.py:233-242`

### Looked for but did not find

- a call to scan_ratchet or any DIFF_CALL_SITES-only scanner in hooks/posttooluse_gate.py
- any per-detector params check inside registry loading beyond _json_params
- a path by which apply_registry reads a source line for a finding whose file is not in file_lines
- a uniqueness exception allowing two rows with the same mandate id
- an except clause in cli_check_diff.main that lets AcfInputError from _scan_changed escape as a traceback

## compliance

### Claim verdicts

#### C10 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:214-217; docs/design/DERIVED_DOCUMENTS.md:119-120; docs/design/DERIVED_DOCUMENTS.md:141-142; plugins/arch-compliance/python/acf/registry.py:243`
- reasoning: Every params field required, ignore declared not defaulted, validation on the _check_builtin load path; no fallback wired.

#### C11 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:304-305; config/architecture/ARCHITECTURE.md:60-61; plugins/arch-compliance/python/acf/repo.py:93-95; plugins/arch-compliance/python/acf/repo.py:146-148`
- reasoning: utf-8 reads; finding paths from RepoTree.key as_posix; _check_pattern refuses backslashes.

#### C12 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/exceptions.py:5; plugins/arch-compliance/python/acf/cli_check_diff.py:114; config/architecture/ARCHITECTURE.md:112-113`
- reasoning: AcfInputError subclasses AcfError only; acf-check-diff catches it at :114. Gaps (validator exception type, undecodable document) filed separately.

#### C13 — SURVIVED
- evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:24; plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:30; config/architecture/ARCHITECTURE.md:232-237`
- reasoning: A pointer bullet keeps one home; absence uses the existing skip form, not a 'portable rule applied' meaning, so no new built-in meaning.

#### C14 — SURVIVED
- evidence: `docs/design/DERIVED_DOCUMENTS.md:168; docs/design/DERIVED_DOCUMENTS.md:210; config/architecture/ARCHITECTURE.md:263-274`
- reasoning: Setup names no host; housekeeping stays under plugin.gate-prose-names-no-host; acf-setup held by review only.

#### C15 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:317-320; pyproject.toml:3; plugins/arch-compliance/.claude-plugin/plugin.json:3`
- reasoning: All four at 0.6.0; design bumps to 0.7.0 with the byte check.

#### C16 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/repo.py:150-178; plugins/arch-compliance/python/acf/repo.py:102; config/architecture/ARCHITECTURE.md:127-131; config/architecture/ARCHITECTURE.md:362-366`
- reasoning: RepoTree.files matches only through path_matches (repo.py:173); keeps runtime path resolution in RepoTree; no third dialect.

### Unanchored findings

- **advisory**: The spec does not say which exception the params validator raises; a bare re.error or ValueError would escape the typed catches as a traceback.
  - evidence: `plugins/arch-compliance/python/acf/cli_check_diff.py:114`
- **advisory**: Only an undecodable described file is named; an undecodable declared document would raise UnicodeDecodeError, not caught.
  - evidence: `docs/design/DERIVED_DOCUMENTS.md:110-113`
- **advisory**: The PostToolUse hook also loads with KNOWN_DETECTORS, so a bad row fails every hook run (exit 2) though the hook never runs the guard; unstated.
  - evidence: `plugins/arch-compliance/hooks/posttooluse_gate.py:152`
- **advisory**: Built-ins are validated only for active rows; housekeeping would read unvalidated params from an unenforced row; bullet present but row missing is unstated.
  - evidence: `plugins/arch-compliance/python/acf/registry.py:208-220`
- **advisory**: Document paths as exclude globs: a path with no '/' matches that basename at any depth; metacharacters are interpreted.
  - evidence: `plugins/arch-compliance/python/acf/repo.py:117-118`
- **advisory**: 'Loaders that pass no detector table ... none of them runs this guard' is a quantified claim with no recipe (## No completeness claims); it holds today.
  - evidence: `docs/design/DERIVED_DOCUMENTS.md:149-150`
- **advisory**: RepoTree.files walks the whole tree (.git, node_modules) unless an exclude ends in '/'; each run walks every directory.
  - evidence: `plugins/arch-compliance/python/acf/repo.py:161-168`

### Looked for but did not find

- ## No shims: params_validator is a typed field, not a probe. Cleared.
- ## Build artifacts: not touched.
- ## Frozen ledger format: not touched.
- ## Fail-loud ratchet / ## Façade sinks / ## FSM transitions: not changed beyond the KNOWN_DETECTORS test.
- ## Host detectors and call sites: DIFF_CALL_SITES registration satisfies _check_builtin; §3.6 updates the sentence. Cleared.
- ## High-frequency misses: no stdlib exception mixin, no subprocess; housekeeping consumes package loaders.
- ## Scoped refactor: changes stay in scope.

### Unstated mandates

- ## Live consumers — check_documents and params_validator each have live call sites; satisfied, listed for completeness.

## sweeper

### Claim verdicts

#### C17 — REFUTED
- evidence: `plugins/arch-compliance/python/acf/detectors/fail_loud_ratchet.py:66-68; plugins/arch-compliance/python/acf/detectors/__init__.py:53-55; plugins/arch-compliance/python/acf/cli_check_diff.py:221-235; plugins/arch-compliance/python/acf/detectors/fsm_guard.py:41-43; plugins/arch-compliance/python/acf/detectors/facade_sinks.py:44-46; config/architecture/ARCHITECTURE.md:362-366`
- reasoning: Registration and wiring confirmed. The ratchet lists files with Path.rglob + fnmatch (the second glob dialect), not RepoTree.files; raises DetectorPackError; defaults params. Built-in params are already checked at scan time in fsm_guard and facade_sinks (DetectorPackError); a load-time validator is a second mechanism. Setup step and step-5 diff procedure are further new elements.

#### C18 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/adr/citations.py:38-40; plugins/arch-compliance/python/acf/registry.py:271-275; plugins/arch-compliance/python/acf/doctor/coverage.py:55-68`
- reasoning: Nearest mechanisms check cited paths or arch_anchor lines, not a document's quoted labels against code.

#### C19 — REFUTED
- evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/reference.md:14; plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:30-32; plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:294-296`
- reasoning: reference.md:14 gives 'which documents step 5 reconciles beyond its Markdown grep' to the tracking documents bullet with a per-document closing rule; a separate derived documents bullet is a second owner ('Each concern has one owner'). The diff-reading procedure is new, not a re-aim of the keyword sweep.

#### C20 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/enforcement.py:60-67; plugins/arch-compliance/python/acf/cli_check_diff.py:118-120`
- reasoning: Findings pass only through apply_registry; with exemption_tokens [] only status/call-site and severity apply.

### Unanchored findings

- **important**: The derived documents bullet is a second owner of 'which documents step 5 reconciles beyond its Markdown grep' (reference.md:14, tracking documents with a closing rule); express a derived document as a tracking document whose closing rule points to the mandate row.
  - evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/reference.md:14`
- **advisory**: The load-time params_validator overlaps the scan-time required-param checks in fsm_guard and facade_sinks; two mechanisms, unnamed.
  - evidence: `plugins/arch-compliance/python/acf/detectors/fsm_guard.py:41-43`
- **advisory**: The ratchet lists files with rglob + fnmatch, not RepoTree; cite the RepoTree.files consumers (doctor/coverage.py:77, review/prepass.py:91-96) as the model.
  - evidence: `plugins/arch-compliance/python/acf/detectors/fail_loud_ratchet.py:66-68`

### Looked for but did not find

- An existing check that a document's quoted strings occur in code
- An existing load-time validator for built-in params
- A post-detection filter on diff-gate findings other than apply_registry
- A prior design of derived-document checking rejected on the record

### Relationships

- PARTIAL_OVERLAP: `## Post-merge **derived documents** bullet` — responsibility `declare which documents step 5 reconciles beyond its Markdown grep, and how` — existing `plugins/arch-compliance/skills/post-merge-housekeeping/reference.md:14`
  - resolution: Keep one declaration, the tracking documents bullet; a derived document becomes a tracking document whose closing rule points to the docs.derived-document-labels row.
- PARTIAL_OVERLAP: `BuiltinDetector.params_validator` — responsibility `validate a built-in row's params` — existing `plugins/arch-compliance/python/acf/detectors/fsm_guard.py:41-43`
  - resolution: Make params_validator the one place, moving fsm and facade required-key checks into validators, or record the split as a breach kept apart under ## Single point of definition.
- SUBSUMED: `check_documents file listing` — responsibility `list repository files by include/exclude globs` — existing `plugins/arch-compliance/python/acf/repo.py:150`
  - resolution: Consume RepoTree.files as the spec says.
- ADJACENT: `derived_document_labels guard` — responsibility `check that a document's references still exist in the tree` — existing `plugins/arch-compliance/python/acf/adr/citations.py:38-40`
  - resolution: None.
  - non-merge: citations classifies cited file paths for the review gate; the guard checks free-text labels against file contents.
- ADJACENT: `derived_document_labels guard` — responsibility `run a whole-tree scan at the diff sites only` — existing `plugins/arch-compliance/python/acf/cli_check_diff.py:221-235`
  - resolution: None.
  - non-merge: The ratchet counts excepts against a baseline; the guard compares labels with file text; only registration and wiring are shared.

### Two-owner counts

- declare which documents step 5 reconciles beyond its Markdown grep: 2
- validate a built-in row's params: 3
- match repository path globs (path_matches vs fnmatch, pre-existing): 2

### Document conflicts

- `plugins/arch-compliance/skills/post-merge-housekeeping/reference.md:14` (contradicts): Which documents step 5 reconciles beyond its Markdown grep, and how items in them are closed | **tracking documents** bullet, refined with a **closing rule** per document | step 5
- `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:30` (contradicts): Each concern has one owner. A declaration is a bold-labelled bullet in `## Post-merge`; a refinement is a labelled sentence or sub-bullet inside its owner's bullet.

## hardening

### Claim verdicts

#### C21 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/registry.py:18-20; plugins/arch-compliance/python/acf/detectors/__init__.py:33-57; plugins/arch-compliance/python/acf/cli_check_llm.py:54-66`
- reasoning: Tier-1 runs deterministic built-ins; the judge is a separate CLI; the anti-goal and Approach D are reasoned.

#### C22 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/repo.py:117-119; plugins/arch-compliance/python/acf/repo.py:173`
- reasoning: The example document matches its own describes glob; files() drops excluded keys, so exclusion is needed and real.

#### C23 — SURVIVED
- evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:292-309; plugins/arch-compliance/python/acf/cli_check_llm.py:54-66`
- reasoning: A label check cannot see an unmentioned control; step 5 exists; the justification is present. The PR-time llm alternative is not weighed (advisory).

#### C24 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_check_diff.py:150-163; plugins/arch-compliance/python/acf/enforcement.py:41-45; plugins/arch-compliance/python/acf/enforcement.py:64-65; plugins/arch-compliance/python/acf/cli_check_diff.py:221-235`
- reasoning: Inline exemption cannot reach an untouched or Markdown document; the ratchet precedent scans regardless of the changed list; whole-check avoids the deletion gap.

#### C25 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/registry.py:42-44; plugins/arch-compliance/python/acf/detectors/__init__.py:35-55; plugins/arch-compliance/python/acf/registry.py:206-221; plugins/arch-compliance/python/acf/cli_check_diff.py:99-111`
- reasoning: All constructions are two-positional; an optional field changes no other built-in; acf-check-diff loads through load_gate_registry before scanning; the hook also validates.

#### C26 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/repo.py:150-178; plugins/arch-compliance/python/acf/repo.py:102-119`
- reasoning: RepoTree.files(include, exclude) matches through path_matches and returns sorted keys.

#### C27 — SURVIVED
- evidence: `plugins/arch-compliance/skills/acf-setup/SKILL.md:76; plugins/arch-compliance/skills/acf-mandate/SKILL.md:89-94`
- reasoning: Setup Step 4 requires import acf; acf-mandate already runs helper snippets.

#### C28 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/detectors/__init__.py:59-72; plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:105; plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:114-117`
- reasoning: load_gate_registry is public; step 1 gets the merge SHA; first-parent diff is plain git. Rebase range has no recipe (advisory).

#### C29 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/enforcement.py:60-67; plugins/arch-compliance/python/acf/cli_check_diff.py:111-120; plugins/arch-compliance/python/acf/enforcement.py:41-45`
- reasoning: Findings pass whole to apply_registry; missing file_lines returns ''; exemption skipped with []; AcfInputError caught, exit 1.

### Unanchored findings

- **advisory**: Document paths as exclude globs: a root-level path with no '/' excludes same-named files at any depth; '*'/'?' read as globs. Compare as literal keys or refuse such paths.
  - evidence: `plugins/arch-compliance/python/acf/repo.py:117-118`
- **advisory**: RepoTree.files walks untracked and gitignored directories; a broad describes could find a stale label in build output. Unstated whether the search set is tracked files only.
  - evidence: `plugins/arch-compliance/python/acf/repo.py:163-177`
- **advisory**: The added-controls check runs after merge; the PR-time acf-check-llm path is not weighed.
  - evidence: `plugins/arch-compliance/python/acf/cli_check_llm.py:54-66`
- **advisory**: Step 5's rebase-merge range has no recipe; name how it is found or ask the user as SKILL.md:117 does.
  - evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:105`

### Looked for but did not find

- A BuiltinDetector constructor passing keyword or three arguments
- A loader without a detector table that runs guard rows
- A path by which an AcfInputError from a guard is swallowed in acf-check-diff
- Any repair-on-load, normalizer or silent default in the design
- A reachable inline-exemption path for a finding on an untouched document

### Mechanism traces

- **derived_document_labels guard (check_documents)**
  - invalid state: A label L captured by label_pattern in declared document D, not in D.ignore, not a substring of any file matching D.describes minus the declared documents
  - producer: `cy:cayenne-web/src/lib/features/help/quickStart.ts:32`
  - rung 3 (highest applicable 1); repairs=False
  - hardening rejected because: D. The host makes stale labels impossible by having the document import the labels the screens render: The strongest fix where the document is code; impossible for Markdown or prose documents, and a per-host refactor ACF cannot perform
  - spec citation: `docs/design/DERIVED_DOCUMENTS.md:66-115`
- **params_validator on BuiltinDetector, called from _check_builtin**
  - invalid state: An active derived_document_labels row with missing or ill-typed params
  - producer: `plugins/arch-compliance/python/acf/registry.py:89`
  - rung 3 (highest applicable 3); repairs=False
  - spec citation: `docs/design/DERIVED_DOCUMENTS.md:144-150`
- **Exclusion of declared documents from the search set**
  - invalid state: A file matching D.describes is itself a declared document
  - producer: `plugins/arch-compliance/python/acf/repo.py:119`
  - rung 1 (highest applicable 1); repairs=False
  - spec citation: `docs/design/DERIVED_DOCUMENTS.md:86-91`
- **Unused ignore-entry finding**
  - invalid state: An entry of D.ignore equal to no trimmed label captured in D
  - producer: `cy:cayenne-web/src/lib/features/help/quickStart.ts:32`
  - rung 3 (highest applicable 3); repairs=False
  - spec citation: `docs/design/DERIVED_DOCUMENTS.md:102-103`
- **post-merge-housekeeping step 5 added-controls check on declared documents**
  - invalid state: A merged diff adds a user-facing control in a described file, the PR does not change D, and D does not mention it
  - producer: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:292`
  - rung 5 (highest applicable 3); repairs=False
  - hardening rejected because: It is the part a label check cannot do (judging whether a new control deserves a mention), and it files an item rather than gating; the pull-request gate stays the label check.
  - spec citation: `docs/design/DERIVED_DOCUMENTS.md:181-188`

## Claims

- **C1** [premise] [load-bearing]: KNOWN_DETECTORS registers each built-in with its mandate id and call sites; fail_loud_ratchet is registered with DIFF_CALL_SITES only, so a built-in registered the same way is refused at the hook sites and is not run by the PostToolUse hook.
  - spec citation: `plugins/arch-compliance/python/acf/detectors/__init__.py:33-57`
- **C2** [premise] [load-bearing]: fail_loud_ratchet is wired in acf.cli_check_diff with the repository root and its own params, not the changed-file list, and a new built-in guard can be wired beside it the same way, receiving the repository root.
  - spec citation: `plugins/arch-compliance/python/acf/cli_check_diff.py:221-235`
- **C3** [premise] [load-bearing]: A built-in mandate id is reserved for its built-in row, so a host has at most one active row per built-in detector; hence every document sits in one row's params list.
  - spec citation: `config/architecture/ARCHITECTURE.md`
- **C4** [premise] [load-bearing]: Mandate.params exists and registry loading checks only that it holds JSON values; no per-detector params check exists today.
  - spec citation: `plugins/arch-compliance/python/acf/registry.py:103-112`
- **C5** [premise] [load-bearing]: ACF's inline exemption works through the gate's line lookup, which holds only changed code files and host-guard findings, so it cannot reach a finding located in an untouched or non-code document. The spec offers no citation.
  - spec citation: `None`
- **C6** [premise] [load-bearing]: Deferral: a host that wants its own command run can write a host guard (detector: <path>.py:<callable>), which runs host code under the local approval or a declared trusted checkout; running host commands is therefore out of scope.
  - spec citation: `docs/design/HOST_DETECTOR_LOCAL_APPROVAL.md`
- **C7** [premise] [load-bearing]: An AcfInputError raised while the diff gate runs a built-in guard is reported by acf-check-diff as a failure (non-zero exit with a message), not a traceback or a skipped check.
  - spec citation: `plugins/arch-compliance/python/acf/exceptions.py:5`
- **C8** [premise] [load-bearing]: post-merge-housekeeping reads a host declaration only as a bold-labelled bullet in ## Post-merge, and records an absent declaration as '<declaration>: not declared in ## Post-merge, skipped'.
  - spec citation: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:30`
- **C9** [premise]: languages: none is a legal value for an active built-in guard row, and a row with exemption_tokens: [] loads.
  - spec citation: `None`
- **C10** [mandate] [load-bearing]: Every params field (label_pattern, documents, each path, describes, ignore) is required with no default, satisfying ## Declared, never defaulted.
  - spec citation: `config/architecture/ARCHITECTURE.md`
- **C11** [mandate]: Reading with encoding utf-8 and using POSIX paths satisfies ## Declared text decoding and ## POSIX paths.
  - spec citation: `config/architecture/ARCHITECTURE.md`
- **C12** [mandate] [load-bearing]: Raising AcfInputError for a missing document, a describes list matching no file, and an undecodable described file satisfies ## Fail loud and ## One base exception.
  - spec citation: `config/architecture/ARCHITECTURE.md`
- **C13** [mandate] [load-bearing]: A ## Post-merge bullet, **Derived documents:**, whose value points to the docs.derived-document-labels mandate row (holding no list of its own) satisfies housekeeping's declaration rule and ## Single point of definition, and an absent bullet recorded in the existing skipped form gives no absence a new built-in meaning under ## Declared, never defaulted.
  - spec citation: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:30`
- **C14** [mandate]: The new acf-setup step and the housekeeping prose name no host, satisfying ## Prose names no host.
  - spec citation: `config/architecture/ARCHITECTURE.md`
- **C15** [mandate]: Bumping to 0.7.0 in the four manifests satisfies ## Release discipline.
  - spec citation: `config/architecture/ARCHITECTURE.md`
- **C16** [mandate] [load-bearing]: Finding documents and described files through acf.repo.RepoTree and acf.repo.path_matches, in the guard and in housekeeping, satisfies ## One owner for host paths and adds no glob dialect under ## Single point of definition.
  - spec citation: `plugins/arch-compliance/python/acf/repo.py:150`
- **C17** [shape_fit] [load-bearing]: The guard extends the fail_loud_ratchet shape (registered at the diff sites, wired beside it, reading files through RepoTree); the only new elements are a load-time params validator on BuiltinDetector and a ## Post-merge declaration whose value points to a mandate row.
  - spec citation: `plugins/arch-compliance/python/acf/detectors/__init__.py:33-57`
- **C18** [shape_fit] [load-bearing]: No existing ACF mechanism checks that a host document's quoted labels exist in its code, so the built-in creates no second way to do it.
  - spec citation: `None`
- **C19** [shape_fit] [load-bearing]: Housekeeping step 5's existing sweep gains the declared documents as named targets rather than a parallel check.
  - spec citation: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:292`
- **C20** [sweep]: check_documents is the one implementation of the check, called by the diff gate and by setup with the same inputs; no suppression or filtering of its findings lives elsewhere except the registry's status and severity.
  - spec citation: `None`
- **C21** [mechanism_justification] [load-bearing]: A Tier-1 label-existence guard is the right mechanism; demanding a document edit whenever described code changes is rejected as noise, and a judge is out of Tier-1 scope.
  - spec citation: `None`
- **C22** [mechanism_justification] [load-bearing]: Declared documents must be excluded from the search set because a document contains its own quotes.
  - spec citation: `None`
- **C23** [mechanism_justification] [load-bearing]: The step 5 added-controls check is needed because a label check cannot see a new control, and running it after merge is acceptable because it files an item rather than gating.
  - spec citation: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:292`
- **C24** [mechanism_justification] [load-bearing]: Checking every declared document on every run, instead of triggering on changed files, is the right way to cover deleted, renamed and untouched described files without a second diff lister; and dropping inline exemption for a declared ignore list is the right suppression.
  - spec citation: `None`
- **C25** [implementability] [load-bearing]: BuiltinDetector can gain an optional params_validator, called from _check_builtin for an active row of that detector, without changing other built-ins; acf-check-diff loads through load_gate_registry, which passes the detector table, so a bad row is refused before any check runs.
  - spec citation: `plugins/arch-compliance/python/acf/registry.py:243`
- **C26** [implementability] [load-bearing]: RepoTree.files(include, exclude) with describes as include and the declared document paths as exclude enumerates the search set, using path_matches semantics.
  - spec citation: `plugins/arch-compliance/python/acf/repo.py:150`
- **C27** [implementability] [load-bearing]: acf-setup can run check_documents once through a Python snippet, the package being importable after setup Step 4.
  - spec citation: `None`
- **C28** [implementability] [load-bearing]: Housekeeping step 5 can load the row through acf.detectors.load_gate_registry and obtain the merged pull request's diff (merge commit vs first parent for squash or merge commits; the PR's commits for a rebase merge).
  - spec citation: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:292`
- **C29** [implementability] [load-bearing]: check_documents' Findings, returned into _scan_changed's findings list, pass through apply_registry so the row's status and severity apply, with no file_lines entry needed.
  - spec citation: `plugins/arch-compliance/python/acf/cli_check_diff.py:221-235`
