# Adversarial design review — full detail

Spec: `docs/design/COVERAGE_ADEQUACY_AND_REDUNDANCY.md` @ `900ec6215bfa0b27d64266219eb40ba898a5201e`
Kinds: feature
Outcome: **CLEARED_WITH_ABSORPTIONS**
Claims: 13 · Reviewers: 4 · Converged: 1

## Absorptions

- PARTIAL_OVERLAP: 'acf/doctor/redundancy.py and acf/doctor/coverage.py language expansion' shares responsibility "expand Mandate.languages ('both' -> {python, typescript}, 'none' -> empty)" with plugins/arch-compliance/python/acf/review/packs.py:21-26 — Extract expand_languages(language) (or Mandate.language_set) in acf.registry; collapse _ROW_LANGUAGES in acf/review/packs.py:21-26, the inline set check in acf/detectors/host.py:192, and acf/doctor/'s language expansion into consumers of it.
- PARTIAL_OVERLAP: 'acf/doctor/coverage.py extension-to-language bucketing' shares responsibility 'map source file extensions (.py, .ts, .tsx) to ACF Tier-1 language names' with plugins/arch-compliance/python/acf/cli_check_diff.py:154 — Define TIER1_SUFFIX_LANGUAGES (e.g., {'.py': 'python', '.ts': 'typescript', '.tsx': 'typescript'}) in acf.detectors (or acf.registry); collapse suffix branching in cli_check_diff.py:154-190, posttooluse_gate.py:51,317 (inside the post-enabled path), and acf/doctor/coverage.py into consumers of it.
- PARTIAL_OVERLAP: 'CI linter + host-detector overlap check (D1 wiring.py vs D3.4 redundancy.py)' shares responsibility 'match active host detector source text against declared pack lint_tools' with plugins/arch-compliance/python/acf/cli_doctor.py:97-113 — Extract a shared host_detector_lint_hits(repo, registry, tools) helper in acf/doctor/ (computing matched tools per active host row once), keep _lint_findings in wiring.py for default mode, place the CI-overlap check strictly in redundancy.py (--coverage only) so default mode stays unchanged, and avoid emitting redundant duplicate warnings for the same row when --coverage runs.

## Converged findings

- [3 reviewers: refuter, sweeper, hardening] D1 assigns the new CI linter + host-detector overlap check to acf/doctor/wiring.py (default mode) while D3 assigns it to acf/doctor/redundancy.py (--coverage only), contradicting D1's backwards-compatibility contract.
  - evidence: `docs/design/COVERAGE_ADEQUACY_AND_REDUNDANCY.md:58`
  - evidence: `docs/design/COVERAGE_ADEQUACY_AND_REDUNDANCY.md:71`
  - evidence: `docs/design/COVERAGE_ADEQUACY_AND_REDUNDANCY.md:94`
  - evidence: `docs/design/COVERAGE_ADEQUACY_AND_REDUNDANCY.md:107-109`

## refuter

### Claim verdicts

#### C1 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_doctor.py:77-113, plugins/arch-compliance/python/acf/cli_doctor.py:116-140, pyproject.toml:23`
- reasoning: Verified in plugins/arch-compliance/python/acf/cli_doctor.py that run_checks (lines 116-124) invokes only _pin_findings (lines 77-84), _llm_findings (lines 88-95), and _lint_findings (lines 97-113), with _ci_texts (lines 47-64) reading declared CI files. In main() (lines 127-140), argparse accepts only --repo (line 131), with no --coverage or --format flags, and prints each finding line-by-line (lines 138-139). pyproject.toml:23 confirms acf-doctor maps to acf.cli_doctor:main.

#### C2 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/registry.py:245-258, plugins/arch-compliance/python/acf/cli_doctor.py:23-30, plugins/arch-compliance/tests/test_registry.py:53-60`
- reasoning: Verified in plugins/arch-compliance/python/acf/registry.py:245-258 that missing_anchors iterates over registry.mandates and returns mandate IDs where anchor_line(doctrine_text, m.arch_anchor) is None; it never parses doctrine headings to check the reverse direction. plugins/arch-compliance/tests/test_registry.py:53-60 pins this one-way behavior. Grepping the repository for missing_anchors and inspecting imports at plugins/arch-compliance/python/acf/cli_doctor.py:23-30 confirms acf-doctor neither imports nor calls missing_anchors.

#### C3 — SURVIVED
- evidence: `plugins/arch-compliance/tests/test_cli_doctor.py:20-30, plugins/arch-compliance/tests/test_cli_doctor.py:42-66, plugins/arch-compliance/tests/test_cli_doctor.py:73-75, plugins/arch-compliance/tests/test_cli_doctor.py:147-163, plugins/arch-compliance/tests/test_cli_doctor.py:175-184`
- reasoning: Verified in plugins/arch-compliance/tests/test_cli_doctor.py that _host (lines 42-66) creates mandates.yml with ROW (lines 20-30, detection: ast, languages: python, arch_anchor: "## X") and never creates ARCHITECTURE.md, and tests at lines 73-75, 97-103, 120-123, and 138-144 assert capsys.readouterr().out == "". _with_llm_row (lines 160-163) appends LLM_ROW (lines 147-157, detection: llm, languages: python, arch_anchor: "## X"), sharing arch_anchor "## X" with ROW, and tests at lines 175-184 assert capsys.readouterr().out == "" on default acf-doctor --repo invocations.

#### C4 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_check_diff.py:91-95, plugins/arch-compliance/python/acf/registry.py:161-172, plugins/arch-compliance/tests/test_diff_cli.py:515-538`
- reasoning: Verified in plugins/arch-compliance/python/acf/cli_check_diff.py:91-95 that main() iterates over unrun_llm_rows(registry, sites) (for --call-site in DIFF_CALL_SITES, line 67) and prints unrun_llm_notice(row, site) to sys.stderr. Both helpers are defined in plugins/arch-compliance/python/acf/registry.py:161-172, and plugins/arch-compliance/tests/test_diff_cli.py:515-538 asserts the notice appears on capsys.readouterr().err.

### Unanchored findings

- **important**: Spec D1 assigns CI linter + host-detector overlap to wiring.py while claiming default acf-doctor runs only existing wiring checks in wiring.py with unchanged output, contradicting D3.4 which assigns the same check to redundancy.py under --coverage.
  - evidence: `docs/design/COVERAGE_ADEQUACY_AND_REDUNDANCY.md:58`

### Looked for but did not find

- Any test in plugins/arch-compliance/tests/ or tests/ asserting that DoctorHostConfig.ci_files rejects an empty list (Field(min_length=1) at plugins/arch-compliance/python/acf/cli_doctor.py:44) that would break under D5.1's default_factory=list change
- Any call site of acf.registry.missing_anchors under plugins/arch-compliance/python/ (all current callers are in skills/acf-mandate/SKILL.md and test files)
- Any hardcoded skill-directory allowlist in plugins/arch-compliance/tests/test_adr_skill_invariants.py that would reject adding skills/acf-coverage/SKILL.md

## compliance

### Claim verdicts

#### C5 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:220-228, plugins/arch-compliance/python/acf/cli_doctor.py:5-6, plugins/arch-compliance/python/acf/cli_doctor.py:44-50, docs/design/COVERAGE_ADEQUACY_AND_REDUNDANCY.md:129-134`
- reasoning: ## Declared, never defaulted (config/architecture/ARCHITECTURE.md:213-253) forbids silent defaults standing in for missing host declarations while allowing built-in meanings for absent/empty values when explicitly recorded in that section (as review.yml's built-in exclusion lists and optional rule settings are at lines 220-228). Making DoctorHostConfig.ci_files optional skips CI checks when omitted/empty rather than guessing .github/workflows (consistent with cli_doctor.py:5-6,49-50 skipping CI checks when doctor.yml is absent), and the three built-in ACF operational headings plus optional non_rule_headings are explicitly scheduled to be recorded under ## Declared, never defaulted (spec D5.2, line 134).

#### C6 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/repo.py:31-48, plugins/arch-compliance/python/acf/repo.py:122-171, config/architecture/ARCHITECTURE.md:117-130, config/architecture/ARCHITECTURE.md:209, config/architecture/ARCHITECTURE.md:296-297, plugins/arch-compliance/python/acf/cli_doctor.py:102-108, docs/design/COVERAGE_ADEQUACY_AND_REDUNDANCY.md:136-138`
- reasoning: acf.repo already owns MANDATES_REL, ARCH_REL, REVIEW_REL, DOCTOR_REL (repo.py:31-48) and RepoTree file/directory/files resolution (repo.py:122-171), satisfying ## One owner for host paths (ARCHITECTURE.md:115-139). Reading host detector files as UTF-8 text without importing them preserves the ## Host detectors and call sites trust boundary (ARCHITECTURE.md:183-209, matching cli_doctor.py:102-108) and satisfies ## Declared text decoding (ARCHITECTURE.md:296-297).

#### C7 — SURVIVED
- evidence: `plugins/arch-compliance/tests/test_adr_code_portability.py:11-18, plugins/arch-compliance/tests/test_adr_skill_prose.py:16-39, plugins/arch-compliance/tests/test_adr_skill_prose.py:73-79, config/architecture/ARCHITECTURE.md:255-266, docs/design/COVERAGE_ADEQUACY_AND_REDUNDANCY.md:135`
- reasoning: ## Prose names no host (config/architecture/ARCHITECTURE.md:255-266) requires skill prose and runtime messages to name no origin host, enforced by test_adr_code_portability.py (which currently scans acf/adr/*.py and cli_doctor.py at lines 11-18) and test_adr_skill_prose.py (which scans listed skills against FORBIDDEN at lines 16-39,73-79). Extending both tests to scan acf/doctor/*.py and skills/acf-coverage/SKILL.md and updating ## Prose names no host (spec D5.2, lines 135,172-173) conforms to the mandate.

#### C8 — SURVIVED
- evidence: `pyproject.toml:3, plugins/arch-compliance/.claude-plugin/plugin.json:3, plugins/arch-compliance/.antigravity-plugin/plugin.json:5, plugins/arch-compliance/.cursor-plugin/plugin.json:4, plugins/arch-compliance/tests/test_antigravity_plugin.py:53-59, config/architecture/ARCHITECTURE.md:309-312, docs/design/COVERAGE_ADEQUACY_AND_REDUNDANCY.md:154`
- reasoning: ## Release discipline (config/architecture/ARCHITECTURE.md:309-312,338-340) requires a skill-prose change to bump the version across pyproject.toml and all three plugin.json manifests, with parity pinned by test_antigravity_plugin.py:53-59. All four files currently declare 0.4.0, and spec section 5 (line 154) bumps all four to 0.5.0.

### Unanchored findings

- **advisory**: Spec D5.3 states encoding='utf-8' only for host detector file reads, whereas ## Declared text decoding requires every prose file read to declare its encoding, so acf/doctor/coverage.py reading ARCHITECTURE.md (D2.1) and acf/doctor/config.py reading CI files (D1, preserving cli_doctor.py:64) must also declare encoding='utf-8'.
  - evidence: `docs/design/COVERAGE_ADEQUACY_AND_REDUNDANCY.md:138`

### Looked for but did not find

- ## High-frequency misses (config/architecture/ARCHITECTURE.md:402-413): checked all six items — no unbacked tree-wide completeness claim, no unrecorded host default, no origin-host vocabulary, no new exception hierarchy, no subprocess calls in acf/doctor/, and existing package helpers (acf.registry.missing_anchors, acf.repo constants, acf.review.prepass.BUILTIN_EXCLUDES) are consumed rather than re-implemented.
- ## Build artifacts (config/architecture/ARCHITECTURE.md:68-70): read-only feature that generates no dist/ or build/ artifacts.
- ## Fail-loud ratchet (config/architecture/ARCHITECTURE.md:72-78): unenforced in this repo; /acf-coverage only suggests enabling it in hosts without modifying the ratchet detector.
- ## Façade sinks (config/architecture/ARCHITECTURE.md:80-86): unenforced in this repo and design performs no file writes.
- ## FSM transitions (config/architecture/ARCHITECTURE.md:88-94): explicitly cleared at spec line 8; read-only design with no state-machine field.
- ## React boundaries (config/architecture/ARCHITECTURE.md:101-107): unenforced in this repo and design adds no React or TypeScript code.
- ## Frozen ledger format (config/architecture/ARCHITECTURE.md:268-274): LedgerRow and LedgerAmendment are untouched by this design.
- ## Post-merge (config/architecture/ARCHITECTURE.md:415-426): host operational declarations for post-merge-housekeeping; only referenced by heading name in D2.1 as one of ACF's three built-in operational headings.

### Unstated mandates

- ## Fail loud — new Python modules under plugins/arch-compliance/python/acf/doctor/ parse host YAML and read host files (where fail-loud.bare-except is an enforced BLOCK mandate at config/architecture/mandates.yml:53-62) and D5.1 explicitly relies on failing loud on typos, but docs/design/COVERAGE_ADEQUACY_AND_REDUNDANCY.md:7 omits ## Fail loud from Governing mandates.
- ## No shims — new Python modules under plugins/arch-compliance/python/acf/doctor/ are governed by the enforced Python mandate no-shims.hasattr (config/architecture/mandates.yml:64-73) and the cli_doctor.py modularization must avoid compatibility shims, but docs/design/COVERAGE_ADEQUACY_AND_REDUNDANCY.md:7 omits ## No shims from Governing mandates.
- ## Scoped refactor — D1 (docs/design/COVERAGE_ADEQUACY_AND_REDUNDANCY.md:52-61) splits plugins/arch-compliance/python/acf/cli_doctor.py into six submodules under acf/doctor/ while keeping cli_doctor.py as a thin entry point, directly touching ## Scoped refactor (config/architecture/ARCHITECTURE.md:396-400), which the spec does not name.

## sweeper

### Claim verdicts

#### C9 — SURVIVED
- evidence: `pyproject.toml:18-23, plugins/arch-compliance/python/acf/cli_doctor.py:127-140, plugins/arch-compliance/skills/acf-setup/SKILL.md:331, plugins/arch-compliance/skills/acf-mandate/SKILL.md:123`
- reasoning: Inspected all console scripts in pyproject.toml:18-23 (acf-allow, acf-approval-status, acf-check-diff, acf-check-llm, acf-doctor) and the existing acf-doctor entry point at cli_doctor.py:127-140 plus its skill callers. acf-doctor is the sole host-diagnostics CLI, and keeping cli_doctor.py as a thin CLI entry point over acf/doctor/ with --coverage extends it without introducing a second diagnostics CLI.

#### C10 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/registry.py:254-258, plugins/arch-compliance/skills/acf-mandate/SKILL.md:102, plugins/arch-compliance/python/acf/review/prepass.py:14-26, plugins/arch-compliance/python/acf/review/prepass.py:39`
- reasoning: Verified acf.registry.missing_anchors exists at registry.py:254-258 (already consumed by acf-mandate/SKILL.md:102, test_profile_drift.py:33, and test_self_host.py:41) and acf.review.prepass.BUILTIN_EXCLUDES exists at prepass.py:14-26 (consumed by prepass.py:39). Reusing both avoids duplicating anchor checking and built-in directory exclusions.

#### C11 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_doctor.py:116-140, pyproject.toml:23, config/architecture/ARCHITECTURE.md:411-413, plugins/arch-compliance/skills/acf-mandate/SKILL.md:123`
- reasoning: Verified cli_doctor.py:116-140 is the deterministic host-diagnostics CLI entry point (registered as acf-doctor at pyproject.toml:23) and already consumed by acf-mandate, acf-setup, and post-merge-housekeeping. Having /acf-coverage invoke python -X utf8 -m acf.cli_doctor --repo . --coverage --format json aligns with ARCHITECTURE.md:411-413 (consuming package checks instead of re-implementing them in skill prose).

### Unanchored findings

- **important**: D1 assigns the CI linter + host-detector overlap check to acf/doctor/wiring.py while D3 assigns it to acf/doctor/redundancy.py (--coverage), and both it and _lint_findings scan active host detectors against pack lint_tools (risking default-mode output drift and double-flagging the same row).
  - evidence: `docs/design/COVERAGE_ADEQUACY_AND_REDUNDANCY.md:58, docs/design/COVERAGE_ADEQUACY_AND_REDUNDANCY.md:94, docs/design/COVERAGE_ADEQUACY_AND_REDUNDANCY.md:107-109, plugins/arch-compliance/python/acf/cli_doctor.py:97-113`
- **advisory**: D2.2 and D3.1-D3.2 expand Mandate.languages ('both' -> {python, typescript}) inside acf/doctor/, duplicating _ROW_LANGUAGES in acf/review/packs.py:21-26 and the inline check in acf/detectors/host.py:192; extract one canonical helper in acf.registry.
  - evidence: `plugins/arch-compliance/python/acf/review/packs.py:21-26, plugins/arch-compliance/python/acf/detectors/host.py:192, docs/design/COVERAGE_ADEQUACY_AND_REDUNDANCY.md:99`
- **advisory**: D2.2 maps .py and .ts/.tsx suffixes to Tier-1 language buckets in acf/doctor/coverage.py, creating a third copy beside acf/cli_check_diff.py:154 and hooks/posttooluse_gate.py:51; define one canonical Tier-1 suffix-to-language map in acf.detectors or acf.registry.
  - evidence: `plugins/arch-compliance/python/acf/cli_check_diff.py:154, plugins/arch-compliance/python/acf/cli_check_diff.py:190, plugins/arch-compliance/hooks/posttooluse_gate.py:51, docs/design/COVERAGE_ADEQUACY_AND_REDUNDANCY.md:85`

### Looked for but did not find

- Existing duplicate-detector or cross-tier (arch_anchor, language) overlap checks: searched git grep for arch_anchor, detection, and duplicate across plugins/arch-compliance/python/
- Existing CI check-diff invocation counter: searched git grep for check-diff and cli_check_diff across plugins/arch-compliance/python/
- Existing under-wired Tier-1 (hook without ci) check: searched git grep for HOOK_CALL_SITES and DIFF_CALL_SITES across plugins/arch-compliance/python/
- Prior rejected design or conflicting contract for coverage adequacy or gate redundancy: read docs/design/LEAN_GATE_AND_HOST_DOCTOR.md, config/architecture/ARCHITECTURE.md, README.md, and docs/guides/SUPERPOWERS_COMPLEMENT.md

### Relationships

- PARTIAL_OVERLAP: `acf/doctor/redundancy.py and acf/doctor/coverage.py language expansion` — responsibility `expand Mandate.languages ('both' -> {python, typescript}, 'none' -> empty)` — existing `plugins/arch-compliance/python/acf/review/packs.py:21-26`
  - resolution: Extract expand_languages(language) (or Mandate.language_set) in acf.registry; collapse _ROW_LANGUAGES in acf/review/packs.py:21-26, the inline set check in acf/detectors/host.py:192, and acf/doctor/'s language expansion into consumers of it.
- PARTIAL_OVERLAP: `acf/doctor/coverage.py extension-to-language bucketing` — responsibility `map source file extensions (.py, .ts, .tsx) to ACF Tier-1 language names` — existing `plugins/arch-compliance/python/acf/cli_check_diff.py:154`
  - resolution: Define TIER1_SUFFIX_LANGUAGES (e.g., {'.py': 'python', '.ts': 'typescript', '.tsx': 'typescript'}) in acf.detectors (or acf.registry); collapse suffix branching in cli_check_diff.py:154-190, posttooluse_gate.py:51,317 (inside the post-enabled path), and acf/doctor/coverage.py into consumers of it.
- PARTIAL_OVERLAP: `CI linter + host-detector overlap check (D1 wiring.py vs D3.4 redundancy.py)` — responsibility `match active host detector source text against declared pack lint_tools` — existing `plugins/arch-compliance/python/acf/cli_doctor.py:97-113`
  - resolution: Extract a shared host_detector_lint_hits(repo, registry, tools) helper in acf/doctor/ (computing matched tools per active host row once), keep _lint_findings in wiring.py for default mode, place the CI-overlap check strictly in redundancy.py (--coverage only) so default mode stays unchanged, and avoid emitting redundant duplicate warnings for the same row when --coverage runs.
- ADJACENT: `acf/doctor/coverage.py doctrine ## heading parser` — responsibility `parse Markdown headings in config/architecture/ARCHITECTURE.md` — existing `plugins/arch-compliance/python/acf/review/__init__.py:6-11`
  - resolution: Optional: place a small doctrine_headings(doctrine_text) helper beside anchor_line and missing_anchors in acf.registry, keeping doctrine_section in acf.review separate.
  - non-merge: acf/review/__init__.py:6-30 extracts the full prose body of a single anchor section by comparing heading levels, whereas D2.1 enumerates stripped top-level '## ' lines to detect unbacked doctrine headings.
- ADJACENT: `plugins/arch-compliance/skills/acf-coverage/SKILL.md Step 2` — responsibility `inspect repository manifests and source trees to recommend ACF rules` — existing `plugins/arch-compliance/skills/acf-setup/SKILL.md:55-69`
  - resolution: Keep separate skills; /acf-coverage remains read-only and post-setup.
  - non-merge: /acf-setup Step 3 runs once during initial bootstrap to pick stock profile templates (react-app/python-service) and write host config files, whereas /acf-coverage is a read-only post-setup diagnostic skill that starts from acf-doctor --coverage --format json and recommends optional built-ins and custom host mandates.
- ADJACENT: `acf/doctor/coverage.py missing_anchors WARN check` — responsibility `report mandate rows whose arch_anchor is missing from ARCHITECTURE.md` — existing `plugins/arch-compliance/skills/acf-mandate/SKILL.md:102-104`
  - resolution: Both consume acf.registry.missing_anchors directly (single owner preserved).
  - non-merge: /acf-mandate fails hard during registry edits (sys.exit) as a write-time validation gate, whereas acf-doctor --coverage emits a non-blocking WARN as part of a read-only setup audit.

### Two-owner counts

- expand Mandate.languages ('both' -> {python, typescript}): 3
- map file suffixes (.py/.ts/.tsx) to Tier-1 language: 3
- match host detector source against pack lint_tools: 2

### Document conflicts


## hardening

### Claim verdicts

#### C12 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/repo.py:150-171, plugins/arch-compliance/python/acf/review/prepass.py:14-26, plugins/arch-compliance/python/acf/review/prepass.py:54, plugins/arch-compliance/python/acf/review/host.py:27-34`
- reasoning: RepoTree.files(include, exclude) exists at plugins/arch-compliance/python/acf/repo.py:150-171 and imports only stdlib and acf.exceptions (repo.py:1-16). BUILTIN_EXCLUDES is a plain module-level tuple[str, ...] at plugins/arch-compliance/python/acf/review/prepass.py:14-26, already passed to RepoTree.files in target_tree at prepass.py:54. None of prepass.py's module-level imports (including acf.review.host, where load_review_config at host.py:27-34 is only called explicitly) read review.yml at import time, so acf/doctor/coverage.py can inventory non-excluded .py/.ts/.tsx files without review.yml being present.

#### C13 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_doctor.py:39-44, plugins/arch-compliance/python/acf/cli_doctor.py:47-64, plugins/arch-compliance/tests/test_cli_doctor.py:64-65, plugins/arch-compliance/tests/test_cli_doctor.py:73-184`
- reasoning: DoctorHostConfig at plugins/arch-compliance/python/acf/cli_doctor.py:39-44 declares model_config = ConfigDict(extra='forbid') and ci_files: list[PosixStr] = Field(min_length=1). Its only caller in the repo is _ci_texts at cli_doctor.py:51. None of the tests in plugins/arch-compliance/tests/test_cli_doctor.py:73-184 test rejecting an empty ci_files list or instantiate DoctorHostConfig directly; they either omit doctor.yml or supply non-empty ci_files via _host at test_cli_doctor.py:64-65. Relaxing ci_files to Field(default_factory=list) and adding optional non_rule_headings breaks no existing caller or test, provided _ci_texts returns None when cfg.ci_files is empty so _llm_findings at cli_doctor.py:88-95 is skipped as D5.1 specifies.

### Unanchored findings

- **important**: D1 assigns the new CI linter + host-detector overlap check to acf/doctor/wiring.py (which runs on default acf-doctor without --coverage), contradicting D1's backwards-compatibility contract and D3's placement of that same check in acf/doctor/redundancy.py (run only with --coverage).
  - evidence: `docs/design/COVERAGE_ADEQUACY_AND_REDUNDANCY.md:58, docs/design/COVERAGE_ADEQUACY_AND_REDUNDANCY.md:71, docs/design/COVERAGE_ADEQUACY_AND_REDUNDANCY.md:94, docs/design/COVERAGE_ADEQUACY_AND_REDUNDANCY.md:107-109`

### Looked for but did not find

- No recovery, repair, sanitizer, normalizer, retry, fallback, or defensive-check mechanism is added by this design (mechanism_traces is empty); both acf-doctor --coverage and /acf-coverage are strictly read-only diagnostic/reporting surfaces with no state mutation.
- Audited D2.1 absent-ARCHITECTURE.md skip and built-in/non_rule_headings skip list: these follow acf-doctor's existing absent-declaration skip contract (cli_doctor.py:5-6) and record doctrine_present: false explicitly rather than silently repairing state.
- Audited D3.2 duplicate active detector check against registry.py:126-134 and registry.py:232-236: built-in detectors are already single-id enforced at load time; only host detector callables can be shared across distinct mandate ids, making a read-only WARN rather than a load-time refusal appropriate.
- Checked RepoTree guard compatibility (test_repo_tree_guard.py:12-17,30-34,64-66) and packaging wheel discovery (pyproject.toml:33-34, test_packaging.py:71-117): no new non-.py runtime data files under acf/ and all host paths resolve through acf.repo constants and RepoTree.

### Mechanism traces


## Claims

- **C1** [premise] [load-bearing]: acf-doctor currently implements three wiring checks (_pin_findings, _llm_findings, _lint_findings) and outputs flat text lines with no --coverage report mode.
  - spec citation: `plugins/arch-compliance/python/acf/cli_doctor.py:116-124`
- **C2** [premise] [load-bearing]: acf.registry.missing_anchors checks only that mandate arch_anchor values appear in doctrine text (not the reverse) and is not currently called by acf-doctor.
  - spec citation: `plugins/arch-compliance/python/acf/registry.py:254-258`
- **C3** [premise] [load-bearing]: Existing test_cli_doctor.py fixtures expect default acf-doctor --repo . to print empty stdout on minimal hosts without ARCHITECTURE.md and on _with_llm_row hosts sharing arch_anchor: '## X' across ast and llm rows.
  - spec citation: `plugins/arch-compliance/tests/test_cli_doctor.py:73-184`
- **C4** [premise]: acf-check-diff prints a stderr notice for unrun llm rows at diff sites.
  - spec citation: `plugins/arch-compliance/python/acf/cli_check_diff.py:94-95`
- **C5** [mandate] [load-bearing]: Making ci_files optional in DoctorHostConfig (skipping CI checks when omitted/empty) and using a built-in set of three ACF operational headings (## Post-merge, ## Local verification, ## High-frequency misses) plus optional non_rule_headings in doctor.yml, recorded in config/architecture/ARCHITECTURE.md under ## Declared, never defaulted, conforms to ## Declared, never defaulted.
  - spec citation: `config/architecture/ARCHITECTURE.md`
- **C6** [mandate] [load-bearing]: Resolving all host paths (ARCH_REL, MANDATES_REL, REVIEW_REL, DOCTOR_REL) and repository file walks through acf.repo / RepoTree, and reading host detector files as UTF-8 text without importing them, conforms to ## One owner for host paths, ## Host detectors and call sites, and ## Declared text decoding.
  - spec citation: `plugins/arch-compliance/python/acf/repo.py`
- **C7** [mandate] [load-bearing]: Keeping acf/doctor/*.py and skills/acf-coverage/SKILL.md free of origin-host vocabulary and extending test_adr_code_portability.py and test_adr_skill_prose.py to scan them conforms to ## Prose names no host.
  - spec citation: `plugins/arch-compliance/tests/test_adr_code_portability.py`
- **C8** [mandate]: Bumping the version from 0.4.0 to 0.5.0 across pyproject.toml and all three plugin.json manifests conforms to ## Release discipline.
  - spec citation: `pyproject.toml`
- **C9** [shape_fit] [load-bearing]: Extending acf-doctor with an acf/doctor/ package and --coverage flag extends the single existing host-diagnostics CLI rather than introducing a second diagnostics CLI.
  - spec citation: `pyproject.toml:23`
- **C10** [shape_fit] [load-bearing]: Reusing acf.registry.missing_anchors and acf.review.prepass.BUILTIN_EXCLUDES avoids duplicating anchor checking or built-in exclusion lists.
  - spec citation: `plugins/arch-compliance/python/acf/review/prepass.py:14`
- **C11** [shape_fit] [load-bearing]: Having /acf-coverage run acf-doctor --repo . --coverage --format json as its deterministic baseline avoids re-implementing deterministic wiring/coverage checks in skill prose.
  - spec citation: `plugins/arch-compliance/python/acf/cli_doctor.py`
- **C12** [implementability] [load-bearing]: acf.repo.RepoTree.files and acf.review.prepass.BUILTIN_EXCLUDES exist and can be called by acf/doctor/coverage.py to inventory non-excluded .py and .ts/.tsx files without depending on review.yml being present.
  - spec citation: `plugins/arch-compliance/python/acf/review/prepass.py:14`
- **C13** [implementability] [load-bearing]: DoctorHostConfig in plugins/arch-compliance/python/acf/cli_doctor.py currently requires ci_files (min_length=1) with extra='forbid', and relaxing ci_files to default_factory=list plus adding optional non_rule_headings breaks no existing caller or test.
  - spec citation: `plugins/arch-compliance/python/acf/cli_doctor.py`
