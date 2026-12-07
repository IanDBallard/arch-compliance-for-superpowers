# Adversarial design review — full detail

Spec: `docs/design/SVELTE_SUPPORT.md` @ `9068b6f1d357437585680297fd9b40a3bb2aa416`
Kinds: feature
Outcome: **BLOCKED**
BLOCKED on 1 claim verdict; no blocking finding
Claims: 12 · Reviewers: 4 · Converged: 2

## Blocking reasons

- load-bearing claim C11 (implementability) is REFUTED: SingleOwnerSettings (plugins/arch-compliance/python/acf/review/rules.py:71-75) does declare target_literal_re and allowlist_globs, and StateMachineDisciplineSettings (plugins/arch-compliance/python/acf/review/rules.py:108-111) does declare state_field and validator_name. However, check_auditors (plugins/arch-compliance/python/acf/review/rules.py:164-174) explicitly skips inactive rows at line 170 (`if not mandate.is_active or auditor is None: continue`), and Mandate.is_active (plugins/arch-compliance/python/acf/registry.py:90-92) returns `self.status != "unenforced"`. Because soft.single-owner and soft.state-machines in svelte-app/mandates.yml are declared with `status: unenforced`, test_profile_drift.py:31 (`check_auditors(regs, profile_dir)`) skips both rows and does not validate their auditor names or params.

## Absorptions

- IDENTICAL: "TIER1_SUFFIX_LANGUAGES['.svelte'] + posttooluse_gate.py consumption" shares responsibility 'Map source file suffixes to Tier-1 detector language buckets' with plugins/arch-compliance/python/acf/registry.py:21 — Extend TIER1_SUFFIX_LANGUAGES in acf/registry.py with '.svelte': 'typescript' and delete _CODE_SUFFIXES in hooks/posttooluse_gate.py:51 so cli_check_diff.py, doctor/coverage.py, and posttooluse_gate.py all consume the one map.
- PARTIAL_OVERLAP: 'svelte-app/mandates.yml ops.no-build-artifacts path_prefixes ([dist/, build/, .svelte-kit/])' shares responsibility 'Declare generated build-output directories to ignore or forbid' with plugins/arch-compliance/python/acf/review/prepass.py:14 — Add '.svelte-kit/' to BUILTIN_EXCLUDES in acf/review/prepass.py:14-26 so build-artifact guards and tree-walk exclusions agree on SvelteKit build output.
- PARTIAL_OVERLAP: 'svelte-app/mandates.yml soft.fail-loud (languages: typescript)' shares responsibility 'Declare the stock soft.fail-loud starter mandate row' with plugins/arch-compliance/profiles/python-service/mandates.yml:91 — Update /acf-setup Step 5 (SKILL.md:114-116) to specify merging colliding stock IDs across profiles (combining soft.fail-loud languages to 'both' and taking the union of ops.no-build-artifacts path_prefixes).
- SUBSUMED: "test_cli_doctor.py adding 'svelte-app' to parametrize list" shares responsibility 'Enumerate bundled starter profiles for test validation' with plugins/arch-compliance/tests/test_profile_drift.py:16 — Derive the profile list in test_cli_doctor.py:138 dynamically from PROFILES.iterdir() instead of maintaining a second hardcoded profile list.

## Converged findings

- [2 reviewers: refuter, hardening] Spec D4.3 says to import TIER1_SUFFIX_LANGUAGES inside main() after .acf/enabled in posttooluse_gate.py, but .acf/enabled lives in _gate() and suffix dispatch lives in _scan_paths().
  - evidence: `plugins/arch-compliance/hooks/posttooluse_gate.py:104-113`
  - evidence: `plugins/arch-compliance/hooks/posttooluse_gate.py:297-317`
- [2 reviewers: compliance, sweeper] Adding .svelte to TIER1_SUFFIX_LANGUAGES and bad.svelte as a third exempted fixture requires updating config/architecture/ARCHITECTURE.md:10 and :34-36.
  - evidence: `config/architecture/ARCHITECTURE.md:10`
  - evidence: `config/architecture/ARCHITECTURE.md:34-36`

## refuter

### Claim verdicts

#### C1 — SURVIVED
- evidence: `plugins/arch-compliance/skills/acf-setup/SKILL.md:48-51; plugins/arch-compliance/tests/test_cli_doctor.py:138; plugins/arch-compliance/profiles/react-app/mandates.yml:1-46; plugins/arch-compliance/profiles/python-service/mandates.yml:1-10`
- reasoning: Listed plugins/arch-compliance/profiles/ directly and confirmed it contains only python-service and react-app (no svelte-app directory). Cross-checked SKILL.md:48-51 (lists only profiles/react-app/ and profiles/python-service/) and test_cli_doctor.py:138 (parametrizes profile over ['python-service', 'react-app']).

#### C2 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/judge.py:29-36; plugins/arch-compliance/tests/test_judge.py:66-68; plugins/arch-compliance/tests/test_profile_drift.py:26-28`
- reasoning: Opened judge.py:29-36 and confirmed LLM_PROMPT_IDS is frozenset({'llm_react_boundaries', 'llm_fail_loud', 'llm_no_shims', 'llm_posix_paths'}) with no llm_svelte_boundaries. Corroborated via test_judge.py:66-68 and test_profile_drift.py:26-28 (which validates profile llm detectors against LLM_PROMPT_IDS).

#### C3 — SURVIVED
- evidence: `plugins/arch-compliance/detectors/typescript/src/scan.ts:47-69; plugins/arch-compliance/detectors/typescript/package.json:9-13; plugins/arch-compliance/python/acf/registry.py:21-25; plugins/arch-compliance/tests/test_registry.py:68-72; plugins/arch-compliance/hooks/posttooluse_gate.py:51,312`
- reasoning: Opened scan.ts:47-69 and confirmed scanFile passes abs directly to project.addSourceFileAtPath(abs) at line 62 with no .svelte extraction, and package.json:9-13 lists only ts-morph, tsx, and typescript. Confirmed TIER1_SUFFIX_LANGUAGES in registry.py:21-25 (pinned by test_registry.py:68-72) and _CODE_SUFFIXES in posttooluse_gate.py:51,312 cover only .py, .ts, and .tsx.

#### C4 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/review/packs/svelte.yml:1-9; plugins/arch-compliance/tests/test_review_packs.py:16,73,142-145; pyproject.toml:42`
- reasoning: Opened svelte.yml:1-9 and confirmed it defines the Svelte 5 pack (id: svelte, extends: ts-js, files: ['**/*.svelte'], hints for $derived/$state/$effect under ui-logic-isolation). Corroborated via test_review_packs.py:16,73,142-145 (lists 'svelte' in SHIPPED and tests its $derived hint) and pyproject.toml:42 (ships review/packs/*.yml).

### Unanchored findings

- **advisory**: Spec §2 and D4.3 say to import TIER1_SUFFIX_LANGUAGES inside main() after the .acf/enabled check in posttooluse_gate.py, but the .acf/enabled check is in _gate() and _CODE_SUFFIXES is consumed in _scan_paths() (which already imports HOOK_CALL_SITES from acf.registry).
  - evidence: `plugins/arch-compliance/hooks/posttooluse_gate.py:104-113,297,312,317`
- **advisory**: Spec §6 says test_profile_drift.py automatically validates profiles/svelte-app/ via check_auditors, but check_auditors skips status: unenforced rows, so the params on soft.single-owner and soft.state-machines (D1 rows 7-8) will not be schema-checked by test_profile_drift.py unless tested separately.
  - evidence: `plugins/arch-compliance/python/acf/review/rules.py:164-173; plugins/arch-compliance/tests/test_profile_drift.py:31`

### Looked for but did not find

- Other hardcoded .ts/.tsx suffix maps in plugins/arch-compliance/python/acf/ or plugins/arch-compliance/hooks/ beyond TIER1_SUFFIX_LANGUAGES (registry.py:21-25) and _CODE_SUFFIXES (posttooluse_gate.py:51).
- Hardcoded profile-directory lists in plugins/arch-compliance/tests/ outside test_cli_doctor.py:138 that would fail when profiles/svelte-app/ is added.
- Schema mismatches between D1's proposed params for soft.single-owner / soft.state-machines and SingleOwnerSettings / StateMachineDisciplineSettings in plugins/arch-compliance/python/acf/review/rules.py:71-75,108-111.
- Suffix-specific comment logic in plugins/arch-compliance/python/acf/enforcement.py:27-35 that would block inline '// <token>: reason' exemptions on .svelte lines.

## compliance

### Claim verdicts

#### C5 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:349-353, plugins/arch-compliance/hooks/posttooluse_gate.py:104-113, plugins/arch-compliance/tests/test_repo_paths.py:81-109, plugins/arch-compliance/python/acf/registry.py:21-25`
- reasoning: acf.registry imports pydantic (registry.py:8) and defines TIER1_SUFFIX_LANGUAGES (registry.py:21-25). Deferring the TIER1_SUFFIX_LANGUAGES import until after the .acf/enabled check in posttooluse_gate.py (_gate at lines 104-113 / _scan_paths at line 297, invoked from main()) keeps module-scope imports stdlib + acf.repo only, preserving the invariant pinned by test_repo_paths.py:81-109 under ## One owner for host paths, while removing the duplicate _CODE_SUFFIXES literal at posttooluse_gate.py:51 in conformance with ## Single point of definition (ARCHITECTURE.md:349-353).

#### C6 — SURVIVED
- evidence: `plugins/arch-compliance/tests/fixtures/typescript/bad.tsx:4, plugins/arch-compliance/python/acf/enforcement.py:27-35, plugins/arch-compliance/detectors/typescript/src/scan.ts:63-68, config/architecture/mandates.yml:12-23`
- reasoning: ARCHITECTURE.md:34-38 explicitly prescribes that detector fixtures containing forbidden fail-loud/no-shims patterns carry the row's exemption token with a reason on the flagged line, matching bad.tsx:4. Exemption filtering runs only in Python's apply_registry (enforcement.py:27-35,64-66) against the tokens declared in config/architecture/mandates.yml:12,23, whereas scan.ts:63-68 emits raw AST findings without reading exemption comments, so scan.ts --self-test still observes every finding while this repository's diff gate passes.

#### C7 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:26-29, config/architecture/ARCHITECTURE.md:45-55, plugins/arch-compliance/python/acf/detectors/typescript_bridge.py:130-134, docs/design/SVELTE_SUPPORT.md:72`
- reasoning: ## Fail loud (ARCHITECTURE.md:26-29) requires errors to surface rather than be swallowed, and ## No shims (ARCHITECTURE.md:45-55) forbids silent degradation or compatibility bridges. Printing the svelte/compiler parse error to stderr and exiting non-zero in scan.ts (SVELTE_SUPPORT.md:72) is caught by typescript_bridge.py:130-134 and raised as DetectorPackError, surfacing malformed .svelte syntax loudly through both acf-check-diff and posttooluse_gate.py.

#### C8 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:316-319, plugins/arch-compliance/.claude-plugin/plugin.json:3, plugins/arch-compliance/.antigravity-plugin/plugin.json:5, plugins/arch-compliance/.cursor-plugin/plugin.json:4, plugins/arch-compliance/tests/test_antigravity_plugin.py:53-59`
- reasoning: ## Release discipline (ARCHITECTURE.md:316-319,345-347) requires bumping the version across pyproject.toml and all three plugin.json manifests whenever skill prose changes (D3 modifies skills/acf-setup/SKILL.md). All four files currently carry 0.5.0 and test_antigravity_plugin.py:53-59 pins their parity, so bumping all four to 0.6.0 satisfies the rule.

### Unanchored findings

- **important**: D3 directs Step 6b to 'seed packs: [ts-js, svelte]' when Svelte is detected, which conflicts with ## Declared, never defaulted and SKILL.md Step 6b's requirement to ask the user for every review.yml field rather than silently defaulting it (it should suggest [ts-js, svelte] for confirmation, as Step 6d does for max_full_runs).
  - evidence: `docs/design/SVELTE_SUPPORT.md:62, plugins/arch-compliance/skills/acf-setup/SKILL.md:148-150, config/architecture/ARCHITECTURE.md:217-220`
- **advisory**: Adding .svelte to TIER1_SUFFIX_LANGUAGES and adding bad.svelte as a third exempted detector fixture leaves this repository's own doctrine prose stale at ARCHITECTURE.md:10 ('.py, .ts and .tsx') and ARCHITECTURE.md:34-36 ('The two detector fixtures') unless updated alongside README.md and docs/guides/SUPERPOWERS_COMPLEMENT.md.
  - evidence: `config/architecture/ARCHITECTURE.md:10, config/architecture/ARCHITECTURE.md:34-36, docs/design/SVELTE_SUPPORT.md:95-96`

### Looked for but did not find

- Unstated governing mandates: every governing doctrine section was named in docs/design/SVELTE_SUPPORT.md:7-8; checked all remaining sections and found none unstated or breached.
- ## Prose names no host (ARCHITECTURE.md:260-273): checked proposed skill prose, svelte-app profile prose, and runtime messages — no origin-host vocabulary introduced.
- ## One base exception (ARCHITECTURE.md:109-113): no new exception classes added; reuses DetectorPackError.
- ## Declared text decoding (ARCHITECTURE.md:301-312): no new Python subprocess text calls added; scan.ts specifies explicit utf8 encoding (SVELTE_SUPPORT.md:71).
- ## POSIX paths (ARCHITECTURE.md:57-66): scan.ts emits POSIX paths via toPosix (SVELTE_SUPPORT.md:75) and svelte-app profile params use forward slashes.
- ## Host detectors and call sites (ARCHITECTURE.md:141-211): all 8 proposed svelte-app/mandates.yml rows match KNOWN_DETECTORS, LLM_PROMPT_IDS (with D2), and check_auditors settings schemas in rules.py.
- ## No completeness claims (ARCHITECTURE.md:289-299): no unbacked universally quantified tree claims found in the spec.
- ## Live consumers (ARCHITECTURE.md:283-287): llm_svelte_boundaries and .svelte in TIER1_SUFFIX_LANGUAGES both have live package/profile consumers.

## sweeper

### Claim verdicts

#### C9 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/registry.py:21, plugins/arch-compliance/python/acf/cli_check_diff.py:160, plugins/arch-compliance/python/acf/doctor/coverage.py:28, plugins/arch-compliance/python/acf/doctor/coverage.py:78, plugins/arch-compliance/hooks/posttooluse_gate.py:51, plugins/arch-compliance/hooks/posttooluse_gate.py:312`
- reasoning: Searched all tracked Python, hook, detector, and script files for .tsx, .ts, .py, .svelte, TIER1_SUFFIX_LANGUAGES, _CODE_SUFFIXES, and suffix handling. TIER1_SUFFIX_LANGUAGES at registry.py:21-25 is the single canonical Tier-1 suffix map already consumed by cli_check_diff.py:160 and doctor/coverage.py:28,78; posttooluse_gate.py:51 (_CODE_SUFFIXES, used at :312 and :317 inside _scan_paths) is the only remaining duplicate Tier-1 suffix list in runtime code. Replacing _CODE_SUFFIXES with a post-enabled import of TIER1_SUFFIX_LANGUAGES collapses the two-owner split to one without introducing a second suffix list.

#### C10 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/review/rules.py:71, plugins/arch-compliance/python/acf/review/rules.py:108, plugins/arch-compliance/python/acf/review/rules.py:125, plugins/arch-compliance/python/acf/judge.py:29, plugins/arch-compliance/python/acf/review/packs/svelte.yml:6`
- reasoning: Verified acf.review.rules.RULES (rules.py:125-138) contains all five auditors referenced by D1 (fail-loud, no-shims, ui-logic-isolation, single-owner with settings at :71-75, and state-machine-discipline with settings at :108-111) and svelte.yml:6-9 already binds Svelte 5 rune hints to ui-logic-isolation. Verified acf.judge.LLM_PROMPT_IDS (judge.py:29-36) contains llm_fail_loud, llm_no_shims, llm_react_boundaries, and llm_posix_paths; adding llm_svelte_boundaries mirrors llm_react_boundaries without duplicating any auditor rule.

### Unanchored findings

- **important**: BUILTIN_EXCLUDES excludes dist/ and build/ for both /architecture-review and acf-doctor --coverage but omits .svelte-kit/, so generated .svelte-kit/ TypeScript/Svelte files will be scanned and counted on SvelteKit hosts unless .svelte-kit/ is added to BUILTIN_EXCLUDES or seeded into review.yml exclude by /acf-setup Step 6b.
  - evidence: `plugins/arch-compliance/python/acf/review/prepass.py:14`
- **important**: Adding soft.fail-loud (languages: typescript) and ops.no-build-artifacts (with .svelte-kit/) to svelte-app/mandates.yml creates stock-profile ID collisions when merging svelte-app with python-service (soft.fail-loud has languages: python; ops.no-build-artifacts lacks .svelte-kit/) or react-app (empty-catch, explicit-any, no-build-artifacts), contradicting /acf-setup Step 5's claim that stock profiles do not share IDs.
  - evidence: `plugins/arch-compliance/skills/acf-setup/SKILL.md:115`
- **advisory**: /acf-setup Step 4 gates TypeScript detector npm ci on '(only when TypeScript was detected)', which can be skipped on a Svelte-only host once Step 3 splits Svelte / SvelteKit from TypeScript / React detection.
  - evidence: `plugins/arch-compliance/skills/acf-setup/SKILL.md:85`
- **advisory**: This repository's doctrine states that gates scan .py, .ts, and .tsx and names only two exempted detector fixtures (bad_except.py, bad.tsx); adding .svelte to TIER1_SUFFIX_LANGUAGES and bad.svelte with exemption tokens leaves those doctrine lines stale unless updated.
  - evidence: `config/architecture/ARCHITECTURE.md:10`

### Looked for but did not find

- Second Svelte <script> extractor or svelte/compiler consumer
- Hidden Tier-1 file-extension map outside registry.py and posttooluse_gate.py
- Duplicate LLM prompt ID registry outside acf.judge.LLM_PROMPT_IDS
- On-the-record prior rejection of Svelte Tier-1 scanning in docs/design/

### Relationships

- IDENTICAL: `TIER1_SUFFIX_LANGUAGES['.svelte'] + posttooluse_gate.py consumption` — responsibility `Map source file suffixes to Tier-1 detector language buckets` — existing `plugins/arch-compliance/python/acf/registry.py:21`
  - resolution: Extend TIER1_SUFFIX_LANGUAGES in acf/registry.py with '.svelte': 'typescript' and delete _CODE_SUFFIXES in hooks/posttooluse_gate.py:51 so cli_check_diff.py, doctor/coverage.py, and posttooluse_gate.py all consume the one map.
- PARTIAL_OVERLAP: `svelte-app/mandates.yml ops.no-build-artifacts path_prefixes ([dist/, build/, .svelte-kit/])` — responsibility `Declare generated build-output directories to ignore or forbid` — existing `plugins/arch-compliance/python/acf/review/prepass.py:14`
  - resolution: Add '.svelte-kit/' to BUILTIN_EXCLUDES in acf/review/prepass.py:14-26 so build-artifact guards and tree-walk exclusions agree on SvelteKit build output.
- PARTIAL_OVERLAP: `svelte-app/mandates.yml soft.fail-loud (languages: typescript)` — responsibility `Declare the stock soft.fail-loud starter mandate row` — existing `plugins/arch-compliance/profiles/python-service/mandates.yml:91`
  - resolution: Update /acf-setup Step 5 (SKILL.md:114-116) to specify merging colliding stock IDs across profiles (combining soft.fail-loud languages to 'both' and taking the union of ops.no-build-artifacts path_prefixes).
- SUBSUMED: `test_cli_doctor.py adding 'svelte-app' to parametrize list` — responsibility `Enumerate bundled starter profiles for test validation` — existing `plugins/arch-compliance/tests/test_profile_drift.py:16`
  - resolution: Derive the profile list in test_cli_doctor.py:138 dynamically from PROFILES.iterdir() instead of maintaining a second hardcoded profile list.

### Two-owner counts

- build-output directory exclusion list: 3
- bundled starter profile enumeration in tests: 2
- plugin version declaration: 4

### Document conflicts

- `plugins/arch-compliance/skills/acf-setup/SKILL.md:115` (contradicts): Keep every mandate `id` unique. If the same `id` appears in both (should not for stock profiles), stop and ask; never silently drop a row.
- `config/architecture/ARCHITECTURE.md:10` (contradicts): they run the registry's detectors on changed `.py`, `.ts` and `.tsx` files anywhere in the repository
- `config/architecture/ARCHITECTURE.md:34` (contradicts): The two detector fixtures that exist to contain these patterns (`plugins/arch-compliance/tests/fixtures/python/bad_except.py`, `plugins/arch-compliance/tests/fixtures/typescript/bad.tsx`) carry the row's exemption token with a reason on the flagged line

## hardening

### Claim verdicts

#### C11 — REFUTED
- evidence: `plugins/arch-compliance/python/acf/review/rules.py:164-174, plugins/arch-compliance/python/acf/registry.py:90-92, plugins/arch-compliance/tests/test_profile_drift.py:31`
- reasoning: SingleOwnerSettings (plugins/arch-compliance/python/acf/review/rules.py:71-75) does declare target_literal_re and allowlist_globs, and StateMachineDisciplineSettings (plugins/arch-compliance/python/acf/review/rules.py:108-111) does declare state_field and validator_name. However, check_auditors (plugins/arch-compliance/python/acf/review/rules.py:164-174) explicitly skips inactive rows at line 170 (`if not mandate.is_active or auditor is None: continue`), and Mandate.is_active (plugins/arch-compliance/python/acf/registry.py:90-92) returns `self.status != "unenforced"`. Because soft.single-owner and soft.state-machines in svelte-app/mandates.yml are declared with `status: unenforced`, test_profile_drift.py:31 (`check_auditors(regs, profile_dir)`) skips both rows and does not validate their auditor names or params.

#### C12 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_check_diff.py:160-215, plugins/arch-compliance/python/acf/doctor/coverage.py:27-28, plugins/arch-compliance/python/acf/doctor/coverage.py:72-81, plugins/arch-compliance/python/acf/enforcement.py:27-35`
- reasoning: In cli_check_diff.py, _scan_changed looks up `lang = TIER1_SUFFIX_LANGUAGES.get(suffix)` at line 160 and routes `lang == "typescript"` at lines 197-215 to read UTF-8 text into `file_lines[posix]`, call `scan_typescript_file(abs_path, added_lines=lines)`, and call `scan_host_ast_file(..., language="typescript")`. Inline `// <token>: reason` exemptions in enforcement.py:27-35 operate on `file_lines[posix]` with no suffix check. In acf/doctor/coverage.py, `_SOURCE_INCLUDES` (line 28) is derived directly from `TIER1_SUFFIX_LANGUAGES`, and `_source_file_counts` (lines 72-81) maps each matched file via `TIER1_SUFFIX_LANGUAGES.get(path.suffix.lower())` into `counts["typescript"]` with no hardcoded suffix checks anywhere in either module.

### Unanchored findings

- **advisory**: Spec D4.3 states that `TIER1_SUFFIX_LANGUAGES` should be imported inside `main()` after the `.acf/enabled` check in `posttooluse_gate.py`, but the `.acf/enabled` check lives in `_gate()` and the suffix dispatch lives in `_scan_paths()`; importing inside `main()` would execute before `.acf/enabled` is checked and violate the stdlib-only pre-enabled invariant tested by `test_repo_paths.py`.
  - evidence: `plugins/arch-compliance/hooks/posttooluse_gate.py:54-113, plugins/arch-compliance/hooks/posttooluse_gate.py:297-317, plugins/arch-compliance/tests/test_repo_paths.py:81-108`

### Looked for but did not find

- No recovery, fallback, repair-on-load, sanitizer, normalizer, or defensive-shim mechanisms are added by this spec (`mechanism_traces` is intentionally empty).
- Searched `plugins/arch-compliance/` for any other hardcoded suffix lists (`_CODE_SUFFIXES`, `.tsx`, `TIER1_SUFFIX_LANGUAGES`) that would silently skip `.svelte` files in Tier-1 scanning or coverage reporting; none found outside `registry.py` and `posttooluse_gate.py`.
- Checked `plugins/arch-compliance/python/acf/detectors/host.py` and `plugins/arch-compliance/python/acf/detectors/typescript_bridge.py` for any file-extension guards that would reject `.svelte` paths; none found.

### Mechanism traces


## Claims

- **C1** [premise] [load-bearing]: plugins/arch-compliance/profiles/ currently ships only python-service and react-app, with no svelte-app profile.
  - spec citation: `plugins/arch-compliance/skills/acf-setup/SKILL.md:48-51`
- **C2** [premise] [load-bearing]: LLM_PROMPT_IDS currently contains llm_react_boundaries, llm_fail_loud, llm_no_shims, and llm_posix_paths, with no llm_svelte_boundaries.
  - spec citation: `plugins/arch-compliance/python/acf/judge.py:29-36`
- **C3** [premise] [load-bearing]: scan.ts currently passes every file path directly to project.addSourceFileAtPath(abs) with no .svelte <script> extraction step, and TIER1_SUFFIX_LANGUAGES plus posttooluse_gate.py:51 currently cover only .py, .ts, and .tsx.
  - spec citation: `plugins/arch-compliance/detectors/typescript/src/scan.ts:62`
- **C4** [premise]: ACF already ships a Svelte 5 technology pack (svelte.yml) for Tier-3 /architecture-review.
  - spec citation: `plugins/arch-compliance/python/acf/review/packs/svelte.yml:1-9`
- **C5** [mandate] [load-bearing]: Deferring the TIER1_SUFFIX_LANGUAGES import inside posttooluse_gate.py's main() (after .acf/enabled is checked) preserves the hook's stdlib-only pre-enabled invariant while eliminating the duplicate _CODE_SUFFIXES literal.
  - spec citation: `plugins/arch-compliance/hooks/posttooluse_gate.py:51`
- **C6** [mandate] [load-bearing]: Carrying inline exemption tokens with a reason on the flagged lines of bad.svelte conforms to ## Fail loud and ## No shims while allowing scan.ts --self-test to observe raw findings.
  - spec citation: `config/architecture/ARCHITECTURE.md:34-38`
- **C7** [mandate] [load-bearing]: Failing loud (printing to stderr and exiting non-zero) when svelte/compiler throws a syntax error on a malformed .svelte file conforms to ## Fail loud and ## No shims.
  - spec citation: `plugins/arch-compliance/detectors/typescript/src/scan.ts:47-69`
- **C8** [mandate]: Bumping the version from 0.5.0 to 0.6.0 across pyproject.toml and all three plugin.json manifests conforms to ## Release discipline.
  - spec citation: `pyproject.toml`
- **C9** [shape_fit] [load-bearing]: Adding '.svelte': 'typescript' to TIER1_SUFFIX_LANGUAGES and having posttooluse_gate.py consume it inside main() extends the single canonical Tier-1 suffix map used by cli_check_diff.py and acf/doctor/coverage.py rather than introducing a second suffix list.
  - spec citation: `plugins/arch-compliance/python/acf/registry.py:21-25`
- **C10** [shape_fit] [load-bearing]: svelte-app/mandates.yml reuses existing acf.review.rules auditors and existing LLM_PROMPT_IDS plus one new llm_svelte_boundaries ID rather than introducing duplicate auditor rules.
  - spec citation: `plugins/arch-compliance/python/acf/review/rules.py:71-75`
- **C11** [implementability] [load-bearing]: SingleOwnerSettings accepts target_literal_re and allowlist_globs, and StateMachineDisciplineSettings accepts state_field and validator_name, so test_profile_drift.py (check_auditors) validates both unenforced rows in svelte-app/mandates.yml.
  - spec citation: `plugins/arch-compliance/python/acf/review/rules.py:71-75`
- **C12** [implementability] [load-bearing]: Once '.svelte': 'typescript' is in TIER1_SUFFIX_LANGUAGES, cli_check_diff.py and acf/doctor/coverage.py automatically process .svelte files with no extra language-branching changes needed in either module.
  - spec citation: `plugins/arch-compliance/python/acf/cli_check_diff.py:160-195`
