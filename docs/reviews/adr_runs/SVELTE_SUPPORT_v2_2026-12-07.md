# Adversarial design review — full detail

Spec: `docs/design/SVELTE_SUPPORT.md` @ `4be68f9cceead921d801ac070565f63c721ea7bd`
Kinds: feature
Outcome: **CLEARED_WITH_ABSORPTIONS**
Claims: 13 · Reviewers: 4 · Converged: 1

## Absorptions

- PARTIAL_OVERLAP: 'test_profile_drift.py direct RULES[auditor].model_validate(params or {}) check for unenforced rows (spec section 6)' shares responsibility "validate a mandate row's auditor rule ID and params keys against RULES" with plugins/arch-compliance/python/acf/review/rules.py:149-186 — Add an include_unenforced: bool = False parameter to check_auditors() in acf.review.rules and call check_auditors(regs, profile_dir, include_unenforced=True) from test_profile_drift.py so both active and unenforced rows share the exact same model_validate plus undeclared-key check.

## Converged findings

- [3 reviewers: compliance, sweeper, hardening] Validating unenforced profile rows directly via RULES[auditor].model_validate(params or {}) in test_profile_drift.py duplicates rules.py:_rule_row() and bypasses undeclared-key rejection (RuleSettings sets extra='ignore'); add include_unenforced: bool = False to check_auditors() instead.
  - evidence: `plugins/arch-compliance/python/acf/review/rules.py:20-21`
  - evidence: `plugins/arch-compliance/python/acf/review/rules.py:149-161`

## refuter

### Claim verdicts

#### C1 — SURVIVED
- evidence: `plugins/arch-compliance/tests/test_cli_doctor.py:138, plugins/arch-compliance/tests/test_profile_drift.py:12-17, plugins/arch-compliance/skills/acf-setup/SKILL.md:44-51`
- reasoning: Listed plugins/arch-compliance/profiles/ directly and confirmed only two subdirectories exist: python-service and react-app (no svelte-app). Independently corroborated in plugins/arch-compliance/tests/test_cli_doctor.py:138 and plugins/arch-compliance/skills/acf-setup/SKILL.md:44-51.

#### C2 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/judge.py:29-36, plugins/arch-compliance/python/acf/detectors/__init__.py:65-72, plugins/arch-compliance/tests/test_judge.py:66-68`
- reasoning: Opened plugins/arch-compliance/python/acf/judge.py:29-36 and confirmed LLM_PROMPT_IDS is frozenset({'llm_react_boundaries', 'llm_fail_loud', 'llm_no_shims', 'llm_posix_paths'}) with no llm_svelte_boundaries. Corroborated via detectors/__init__.py:65-72 and test_judge.py:66-68.

#### C3 — SURVIVED
- evidence: `plugins/arch-compliance/detectors/typescript/src/scan.ts:47-69, plugins/arch-compliance/detectors/typescript/package.json:9-13, plugins/arch-compliance/python/acf/registry.py:21-25, plugins/arch-compliance/tests/test_registry.py:68-72, plugins/arch-compliance/hooks/posttooluse_gate.py:51, plugins/arch-compliance/hooks/posttooluse_gate.py:312`
- reasoning: Verified scan.ts:47-69 passes abs directly to project.addSourceFileAtPath(abs) with no .svelte extraction, registry.py:21-25 and posttooluse_gate.py:51 cover only .py, .ts, and .tsx.

#### C4 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/review/prepass.py:14-26, plugins/arch-compliance/python/acf/review/prepass.py:37-39, plugins/arch-compliance/python/acf/doctor/coverage.py:18, plugins/arch-compliance/python/acf/doctor/coverage.py:72-77, plugins/arch-compliance/tests/test_review_prepass.py:67-68`
- reasoning: Verified BUILTIN_EXCLUDES includes dist/ and build/ and omits .svelte-kit/, consumed by prepass.py:39 and doctor/coverage.py:72-77.

### Unanchored findings


### Looked for but did not find

- Any third runtime Tier-1 suffix allowlist besides registry.py:TIER1_SUFFIX_LANGUAGES and posttooluse_gate.py:_CODE_SUFFIXES
- Any file-extension restriction in plugins/arch-compliance/python/acf/enforcement.py
- Any pre-existing svelte-app profile directory or llm_svelte_boundaries prompt ID
- Any mismatch between D1 params and SingleOwnerSettings / StateMachineDisciplineSettings

## compliance

### Claim verdicts

#### C5 — SURVIVED
- evidence: `plugins/arch-compliance/hooks/posttooluse_gate.py:46-51,104-113,174,297; plugins/arch-compliance/python/acf/registry.py:21-25; plugins/arch-compliance/tests/test_repo_paths.py:81-109; config/architecture/ARCHITECTURE.md:115-120,349-353`
- reasoning: _gate() returns 0 at :104-113 when .acf/enabled is absent and only invokes _scan_paths() at :174. Deleting _CODE_SUFFIXES and importing TIER1_SUFFIX_LANGUAGES inside _scan_paths() preserves the stdlib-only pre-enabled invariant and satisfies ## Single point of definition.

#### C6 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:10,26-38,45-48; config/architecture/mandates.yml:5-25; plugins/arch-compliance/tests/fixtures/typescript/bad.tsx:4`
- reasoning: Carrying inline exemption tokens with reasons on bad.svelte and updating ARCHITECTURE.md:10 and :34-36 conforms to ## Fail loud and ## No shims.

#### C7 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:213-220; plugins/arch-compliance/skills/acf-setup/SKILL.md:148-158,199; plugins/arch-compliance/python/acf/review/packs/svelte.yml:1-3`
- reasoning: Suggesting packs: [ts-js, svelte] for explicit user confirmation in Step 6b conforms to ## Declared, never defaulted.

#### C8 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:314-320,345-347; pyproject.toml:3; plugins/arch-compliance/.claude-plugin/plugin.json:3; plugins/arch-compliance/.antigravity-plugin/plugin.json:5; plugins/arch-compliance/.cursor-plugin/plugin.json:4; plugins/arch-compliance/tests/test_antigravity_plugin.py:53-59`
- reasoning: Bumping all four files from 0.5.0 to 0.6.0 satisfies ## Release discipline.

### Unanchored findings

- **important**: Spec §6 proposes re-implementing unenforced-row auditor validation in test_profile_drift.py via RULES[auditor].model_validate(params or {}), which duplicates package validation (## Single point of definition / ## High-frequency misses) and silently ignores undeclared params keys because RuleSettings sets extra='ignore' while undeclared-key rejection for manual rows lives in _rule_row.
  - evidence: `plugins/arch-compliance/python/acf/review/rules.py:20-21,149-161; config/architecture/ARCHITECTURE.md:349-353,418-420`

### Looked for but did not find

- Unstated mandates: all governing doctrine sections are named in docs/design/SVELTE_SUPPORT.md:7; returning unstated_mandates as [].
- Checked all remaining doctrine sections and found no breaches.

## sweeper

### Claim verdicts

#### C9 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/registry.py:21-25, plugins/arch-compliance/python/acf/cli_check_diff.py:160, plugins/arch-compliance/python/acf/doctor/coverage.py:28, plugins/arch-compliance/python/acf/doctor/coverage.py:78, plugins/arch-compliance/hooks/posttooluse_gate.py:51, plugins/arch-compliance/hooks/posttooluse_gate.py:297`
- reasoning: TIER1_SUFFIX_LANGUAGES is the single canonical Tier-1 suffix map; deleting _CODE_SUFFIXES in posttooluse_gate.py collapses Tier-1 suffix routing to one owner.

#### C10 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/review/rules.py:71-75, plugins/arch-compliance/python/acf/review/rules.py:108-111, plugins/arch-compliance/python/acf/review/rules.py:125-138, plugins/arch-compliance/python/acf/judge.py:29-36, plugins/arch-compliance/python/acf/judge_prompt.md:5, plugins/arch-compliance/python/acf/detectors/__init__.py:65-70`
- reasoning: All five auditors exist in RULES and judge_prompt.md is parameterized by {{DETECTOR}}, so adding llm_svelte_boundaries introduces no duplicate auditor rules.

#### C11 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/review/prepass.py:14-26, plugins/arch-compliance/python/acf/review/prepass.py:39, plugins/arch-compliance/python/acf/doctor/coverage.py:73, plugins/arch-compliance/profiles/react-app/mandates.yml:1-34, plugins/arch-compliance/profiles/python-service/mandates.yml:34-45, plugins/arch-compliance/profiles/python-service/mandates.yml:91-101, plugins/arch-compliance/skills/acf-setup/SKILL.md:114-116`
- reasoning: Adding '.svelte-kit/' to BUILTIN_EXCLUDES aligns both consumers, and D3 Step 5 explicitly resolves all four shared stock-profile IDs.

### Unanchored findings

- **important**: Spec section 6 proposes validating unenforced profile rows in test_profile_drift.py by calling RULES[auditor].model_validate(params or {}) directly, which partially duplicates rules.py:_rule_row() while bypassing its undeclared-key rejection because RuleSettings declares extra='ignore'.
  - evidence: `plugins/arch-compliance/python/acf/review/rules.py:21, plugins/arch-compliance/python/acf/review/rules.py:155-160`
- **advisory**: acf-setup/SKILL.md Step 2 (:44) still lists only profiles/react-app/ and profiles/python-service/, Step 3 (:57) omits .svelte-kit from the repo-scan ignore list, and Step 3 (:67) says 'do not invent a third profile'.
  - evidence: `plugins/arch-compliance/skills/acf-setup/SKILL.md:44, plugins/arch-compliance/skills/acf-setup/SKILL.md:57, plugins/arch-compliance/skills/acf-setup/SKILL.md:67`
- **advisory**: acf-coverage/SKILL.md Step 2 lists soft.react-boundaries as an optional built-in rule to recommend for React hosts, but omits the parallel soft.svelte-boundaries rule for Svelte hosts.
  - evidence: `plugins/arch-compliance/skills/acf-coverage/SKILL.md:37`

### Looked for but did not find

- Additional Python-side Tier-1 file-suffix maps or extension branches
- Duplicate LLM prompt ID registries or per-ID prompt template files
- Other hardcoded stock-profile name lists in runtime code
- Approved design docs rejecting Svelte 5 Tier-1 scanning

### Relationships

- PARTIAL_OVERLAP: `test_profile_drift.py direct RULES[auditor].model_validate(params or {}) check for unenforced rows (spec section 6)` — responsibility `validate a mandate row's auditor rule ID and params keys against RULES` — existing `plugins/arch-compliance/python/acf/review/rules.py:149-186`
  - resolution: Add an include_unenforced: bool = False parameter to check_auditors() in acf.review.rules and call check_auditors(regs, profile_dir, include_unenforced=True) from test_profile_drift.py so both active and unenforced rows share the exact same model_validate plus undeclared-key check.

### Two-owner counts

- validate a mandate row's auditor rule ID and params keys against RULES: 2

### Document conflicts


## hardening

### Claim verdicts

#### C12 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/review/rules.py:71-75, plugins/arch-compliance/python/acf/review/rules.py:108-111, plugins/arch-compliance/python/acf/review/rules.py:125-138, plugins/arch-compliance/python/acf/review/rules.py:170, plugins/arch-compliance/tests/test_profile_drift.py:31`
- reasoning: SingleOwnerSettings and StateMachineDisciplineSettings are registered in RULES and accept the proposed params.

#### C13 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_check_diff.py:160-215, plugins/arch-compliance/python/acf/doctor/coverage.py:27-28, plugins/arch-compliance/python/acf/doctor/coverage.py:76-81, plugins/arch-compliance/python/acf/detectors/typescript_bridge.py:90-115, plugins/arch-compliance/python/acf/detectors/host.py:195-214, plugins/arch-compliance/python/acf/enforcement.py:27-35`
- reasoning: Both cli_check_diff.py and doctor/coverage.py consume TIER1_SUFFIX_LANGUAGES with no extra language-branching changes needed.

### Unanchored findings

- **advisory**: RuleSettings configures ConfigDict(extra='ignore') (rules.py:21), so calling RULES[m.auditor].model_validate(m.params or {}) alone in test_profile_drift.py will silently ignore unknown or misspelled params keys on unenforced rows unless the test also rejects undeclared keys as _rule_row does at rules.py:155-160.
  - evidence: `plugins/arch-compliance/python/acf/review/rules.py:20-21, plugins/arch-compliance/python/acf/review/rules.py:149-161`

### Looked for but did not find

- No runtime recovery, fallback, normalizer, sanitizer, or repair-on-load mechanism is added by this design (mechanism_traces is empty).
- Grepped plugins/arch-compliance/ for TIER1_SUFFIX_LANGUAGES, .tsx, and _CODE_SUFFIXES; found no additional suffix-filtering sites.

### Mechanism traces


## Claims

- **C1** [premise] [load-bearing]: plugins/arch-compliance/profiles/ currently ships only python-service and react-app, with no svelte-app profile.
  - spec citation: `plugins/arch-compliance/skills/acf-setup/SKILL.md:48-51`
- **C2** [premise] [load-bearing]: LLM_PROMPT_IDS currently contains llm_react_boundaries, llm_fail_loud, llm_no_shims, and llm_posix_paths, with no llm_svelte_boundaries.
  - spec citation: `plugins/arch-compliance/python/acf/judge.py:29-36`
- **C3** [premise] [load-bearing]: scan.ts currently passes every file path directly to project.addSourceFileAtPath(abs) with no .svelte <script> extraction step, and TIER1_SUFFIX_LANGUAGES plus posttooluse_gate.py:51 currently cover only .py, .ts, and .tsx.
  - spec citation: `plugins/arch-compliance/detectors/typescript/src/scan.ts:62`
- **C4** [premise]: BUILTIN_EXCLUDES currently excludes dist/ and build/ for /architecture-review and acf-doctor --coverage, and omits .svelte-kit/.
  - spec citation: `plugins/arch-compliance/python/acf/review/prepass.py:14-26`
- **C5** [mandate] [load-bearing]: Importing TIER1_SUFFIX_LANGUAGES inside _scan_paths() (invoked only after _gate() confirms .acf/enabled at :104-113) preserves the hook's stdlib-only pre-enabled invariant while eliminating the duplicate _CODE_SUFFIXES literal.
  - spec citation: `plugins/arch-compliance/hooks/posttooluse_gate.py:297-317`
- **C6** [mandate] [load-bearing]: Carrying inline exemption tokens with a reason on the flagged lines of bad.svelte and updating ARCHITECTURE.md:10 and :34-36 conforms to ## Fail loud and ## No shims while keeping doctrine accurate.
  - spec citation: `config/architecture/ARCHITECTURE.md:34-38`
- **C7** [mandate] [load-bearing]: Suggesting packs: [ts-js, svelte] for user confirmation in /acf-setup Step 6b rather than silently defaulting it conforms to ## Declared, never defaulted.
  - spec citation: `plugins/arch-compliance/skills/acf-setup/SKILL.md:148-150`
- **C8** [mandate]: Bumping the version from 0.5.0 to 0.6.0 across pyproject.toml and all three plugin.json manifests conforms to ## Release discipline.
  - spec citation: `pyproject.toml`
- **C9** [shape_fit] [load-bearing]: Adding '.svelte': 'typescript' to TIER1_SUFFIX_LANGUAGES and having posttooluse_gate.py consume it inside _scan_paths() extends the single canonical Tier-1 suffix map used by cli_check_diff.py and acf/doctor/coverage.py rather than introducing a second suffix list.
  - spec citation: `plugins/arch-compliance/python/acf/registry.py:21-25`
- **C10** [shape_fit] [load-bearing]: svelte-app/mandates.yml reuses existing acf.review.rules auditors and existing LLM_PROMPT_IDS plus one new llm_svelte_boundaries ID rather than introducing duplicate auditor rules.
  - spec citation: `plugins/arch-compliance/python/acf/review/rules.py:71-75`
- **C11** [shape_fit] [load-bearing]: Adding '.svelte-kit/' to BUILTIN_EXCLUDES keeps /architecture-review and acf-doctor --coverage aligned with svelte-app's ops.no-build-artifacts guard, and updating /acf-setup Step 5 resolves shared stock-profile IDs explicitly.
  - spec citation: `plugins/arch-compliance/python/acf/review/prepass.py:14-26`
- **C12** [implementability] [load-bearing]: SingleOwnerSettings and StateMachineDisciplineSettings are registered in acf.review.rules.RULES and accept the proposed params, so extending test_profile_drift.py to call RULES[m.auditor].model_validate(m.params or {}) validates soft.single-owner and soft.state-machines even when status: unenforced.
  - spec citation: `plugins/arch-compliance/python/acf/review/rules.py:71-75`
- **C13** [implementability] [load-bearing]: Once '.svelte': 'typescript' is in TIER1_SUFFIX_LANGUAGES, cli_check_diff.py and acf/doctor/coverage.py automatically process .svelte files with no extra language-branching changes needed in either module.
  - spec citation: `plugins/arch-compliance/python/acf/cli_check_diff.py:160-215`
