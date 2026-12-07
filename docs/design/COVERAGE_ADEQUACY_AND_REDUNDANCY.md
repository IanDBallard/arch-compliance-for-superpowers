# Coverage adequacy and gate redundancy (0.5.0)

**Status:** Draft v1, 2026-12-07. Cleared with absorptions folded in; ready for implementation plan.
**Adversarial review:** v1 — 2026-12-07, 4 reviewers, CLEARED_WITH_ABSORPTIONS (repo @ 900ec6215bfa0b27d64266219eb40ba898a5201e)
**Date:** 2026-12-07
**Spec kinds:** `feature` (`acf-doctor` deterministic coverage & redundancy checks + `--coverage` report; `/acf-coverage` on-demand skill).
**Repo:** `IanDBallard/arch-compliance-for-superpowers`, off `main` at `a3a87d0` (release `0.4.0`).
**Governing mandates:** `config/architecture/ARCHITECTURE.md` sections `## Fail loud`, `## No shims`, `## Declared, never defaulted`, `## One owner for host paths`, `## Host detectors and call sites`, `## Prose names no host`, `## Declared text decoding`, `## POSIX paths`, `## Single point of definition`, `## Scoped refactor`, `## Release discipline`, `## Live consumers`, `## No completeness claims`, `## One base exception`.
**No state-machine surface** in the sense of `## FSM transitions` (`config/architecture/ARCHITECTURE.md:88-94`): both `acf-doctor` and `/acf-coverage` are read-only and persist no state field.

---

## 0. Citation convention

Unprefixed paths are this repository at commit `a3a87d0`.

---

## 1. Problem

ACF prevents declared gates from failing silently (`acf-check-diff` refuses a call site that selects zero active `ast`/`guard` rows and prints a stderr notice for unrun `llm` rows at `plugins/arch-compliance/python/acf/cli_check_diff.py:94-95`; `acf-doctor` catches stale `check-diff` action pins, dead `llm` diff rows, and host detectors naming pack lint tools at `plugins/arch-compliance/python/acf/cli_doctor.py:77-113`).

However, a host repository operator has no built-in way to answer three questions about their compliance setup:

1. **Structural & enforcement coverage gaps:**
   - Which `##` rule headings in `config/architecture/ARCHITECTURE.md` have no corresponding row in `config/architecture/mandates.yml` (today `missing_anchors` at `plugins/arch-compliance/python/acf/registry.py:254-258` checks only the reverse direction, and `acf-doctor` does not call it)?
   - Which source languages present in the repository have zero active Tier-1 (`ast`/`guard`) and zero active Tier-3 (`auditor`) rules?
   - Which active Tier-1 rows run only at edit time (`hook`/`posttooluse`) without `ci`, or are sitting in `partial`/`unenforced`?
2. **Gate redundancy & over-testing:**
   - **Cross-tier overlap:** Does an `arch_anchor` have both an active Tier-1 (`ast`/`guard`) detector and an active `llm` row or `auditor` rule on overlapping languages?
   - **Mandate & test duplication:** Do multiple active rows invoke the same detector on overlapping languages, or does an active `detection: manual` test row duplicate an active Tier-1 detector on the same `arch_anchor`?
   - **Call-site / CI over-execution:** Do declared CI workflows invoke `acf-check-diff` / `actions/check-diff` redundantly across jobs or workflows?
   - **External tooling overlap:** Do active ACF mandates or host detectors duplicate lint/typecheck rules already enforced by the host's own tools (`ruff`, `eslint`, `tsc`, `mypy`) in CI?
3. **Codebase-driven rule discovery:**
   - Beyond `/acf-setup`'s initial language detection, nothing inspects a host repo's actual structure and dependencies to suggest enabling optional built-ins (`fail-loud.ratchet`, `facade.forbid-sink`, `fsm.transition-guard`, `soft.react-boundaries`) or adding custom mandates for recurring patterns.

---

## 2. Root cause

1. `acf-doctor` (`plugins/arch-compliance/python/acf/cli_doctor.py:116-124`) currently implements only three wiring checks (`_pin_findings`, `_llm_findings`, `_lint_findings`) and outputs flat text lines with no coverage breakdown.
2. `acf.registry.missing_anchors` (`plugins/arch-compliance/python/acf/registry.py:254-258`) has no `acf-doctor` caller, and no helper parses doctrine headings to detect unbacked rules.
3. No on-demand skill exists to combine deterministic setup facts with semantic inspection of linter configs, test suites, prompts, and codebase patterns; `/architecture-review` audits *source code compliance against existing mandates* rather than the adequacy and efficiency of the compliance setup itself.

---

## 3. Design

A **two-layer, read-only** design:
- **Layer 1 (Deterministic CLI):** Modularize `acf-doctor` into `plugins/arch-compliance/python/acf/doctor/` and add read-only coverage and mechanical-redundancy checks (all `WARN`, preserving `ERROR` exclusively for broken wiring) plus a `--coverage [--format markdown|json]` report mode.
- **Layer 2 (On-demand Agent Skill):** Add `/acf-coverage` (`plugins/arch-compliance/skills/acf-coverage/SKILL.md`), which runs `acf-doctor --repo . --coverage --format json` as its deterministic ground truth and performs codebase-driven rule discovery and semantic redundancy analysis.

### D1. `acf/doctor/` package structure & CLI interface

Split `plugins/arch-compliance/python/acf/cli_doctor.py` into focused submodules under `plugins/arch-compliance/python/acf/doctor/`, keeping `acf/cli_doctor.py` as the thin CLI entry point (`pyproject.toml:23`, `acf-doctor = "acf.cli_doctor:main"`):

- `acf/doctor/__init__.py` — Re-exports `run_checks` and `run_doctor` (structured result used by both line and `--coverage` renderers).
- `acf/doctor/config.py` — `DoctorHostConfig` loader (`config/architecture/doctor.yml`) and CI file text reader via `acf.repo.RepoTree`.
- `acf/doctor/wiring.py` — Existing wiring checks (`_pin_findings`, `_llm_findings`, `_lint_findings`) and shared `host_detector_lint_hits(repo, registry, tools)` helper.
- `acf/doctor/coverage.py` — Deterministic coverage checks and structured coverage summary data.
- `acf/doctor/redundancy.py` — Deterministic mechanical-redundancy checks (including CI linter + host-detector overlap via `host_detector_lint_hits`, avoiding duplicate warnings for rows already flagged by `_lint_findings`).
- `acf/doctor/report.py` — Line-by-line renderer (default) and `--coverage` Markdown / JSON renderer.

**CLI flags (`acf-doctor`):**
- `--repo PATH` — Host repository root (resolved via `acf.repo.resolve_repo`, unchanged).
- `--coverage` — Run the coverage adequacy and mechanical-redundancy checks in addition to wiring checks, and emit the structured coverage & overlap report.
- `--format {markdown,json}` — Output format when `--coverage` is passed (default: `markdown`). Passing `--format` without `--coverage` exits `2` (usage error).

**Exit code & backwards-compatibility contract:**
- Exits `1` only when at least one finding starts with `ERROR` (or on `AcfInputError`, `UnknownDetectorError`, `OSError`).
- All new coverage and redundancy findings are `WARN` (never `ERROR`), so they never break CI or hook invocations.
- Default `acf-doctor --repo .` (without `--coverage`) runs only the existing wiring checks (`wiring.py`) and preserves exact line-by-line output, so `/acf-setup`, `/acf-mandate`, `/post-merge-housekeeping`, and existing `test_cli_doctor.py` assertions (`plugins/arch-compliance/tests/test_cli_doctor.py:73-184`) remain quiet and backwards-compatible.

### D2. Deterministic coverage checks (`acf/doctor/coverage.py`, run with `--coverage`)

All findings below emit `WARN`:

1. **Doctrine ↔ Registry sync:**
   - If `config/architecture/ARCHITECTURE.md` (`acf.repo.ARCH_REL`) is absent, skip anchor/heading checks (matching `acf-doctor`'s "a check whose declaration is absent is skipped" contract, `plugins/arch-compliance/python/acf/cli_doctor.py:5-6`) and record `doctrine_present: false` in the `--coverage` report.
   - When `ARCHITECTURE.md` is present, call `acf.registry.missing_anchors(registry, doctrine_text)` (`plugins/arch-compliance/python/acf/registry.py:254-258`) and emit `WARN <mandate_id>: arch_anchor <anchor!r> not found in ARCHITECTURE.md` for each missing anchor.
   - Parse top-level `## ` headings in `ARCHITECTURE.md` (stripped lines starting with `"## "`). Emit `WARN doctrine heading <heading!r> has no mandate row in mandates.yml` for any heading not referenced by any row's `arch_anchor`, skipping:
     - ACF's three built-in operational headings: `## Post-merge`, `## Local verification`, `## High-frequency misses`, and
     - Any additional headings declared by the host in `doctor.yml` under `non_rule_headings` (see D5).
2. **Uncovered repository languages:**
   - Inventory repository source files through `RepoTree.files` using `acf.review.prepass.BUILTIN_EXCLUDES` (`plugins/arch-compliance/python/acf/review/prepass.py:14`), plus `review.yml`'s `exclude` patterns when `review.yml` exists, so `.git/`, `node_modules/`, `.venv/`, etc. are never counted.
   - Map extensions to ACF's Tier-1 language buckets using a single canonical `TIER1_SUFFIX_LANGUAGES` map (`{".py": "python", ".ts": "typescript", ".tsx": "typescript"}`) defined in `acf.registry` (collapsing the duplicate suffix branching in `acf/cli_check_diff.py:154-190`, `hooks/posttooluse_gate.py:51` inside the post-enabled path, and `acf/doctor/coverage.py`).
   - Expand `Mandate.languages` (`"both"` → `{"python", "typescript"}`, `"none"` → empty set) via a single canonical `expand_languages(language)` helper in `acf.registry` (collapsing `_ROW_LANGUAGES` in `acf/review/packs.py:21-26`, the inline set check in `acf/detectors/host.py:192`, and `acf/doctor/`).
   - For each bucket with `>= 1` non-excluded source file, check whether at least one active (`enforced` or `partial`) mandate covers that language via Tier-1 (`ast`/`guard`) or Tier-3 (`auditor` set). If neither exists, emit `WARN language <lang> has <N> source files but no active Tier-1 or Tier-3 mandate`.
3. **Under-wired Tier-1 call sites:**
   - For each active `ast`/`guard` row declaring an edit-time site (`hook` or `posttooluse`) without `ci`, emit `WARN <id>: active Tier-1 row declares edit-time hook without ci`.
4. **Structured coverage summary:**
   - Counts mandates by `status` (`enforced`, `partial`, `unenforced`), `detection` (`ast`, `guard`, `llm`, `manual`, `grep`), `call_site`, and `languages`.
   - Lists `partial` and `unenforced` rows explicitly in the report without emitting per-row `WARN` findings.
   - Reports source file counts per language bucket alongside active Tier-1 / Tier-2 / Tier-3 rule counts.

### D3. Deterministic redundancy & over-testing checks (`acf/doctor/redundancy.py`, run with `--coverage`)

All findings below emit `WARN`:

1. **Cross-tier overlap:**
   - Group active rows by `(arch_anchor, language)` (expanding `both` to `{python, typescript}`).
   - When the same `(arch_anchor, language)` has both an active `ast`/`guard` row and an active `llm` row (or an active row with `auditor` set), emit `WARN <tier2_or_3_id>: shares arch_anchor <anchor!r> (<lang>) with Tier-1 row <tier1_id>; verify it checks soft smells only`.
2. **Mandate & test duplication:**
   - **Duplicate detector:** When two or more active `ast`/`guard` rows reference the same `detector` on overlapping languages, emit `WARN <id_a>, <id_b>: duplicate active detector <detector!r> for <lang>`.
   - **Manual vs. Tier-1 overlap:** When an active `detection: manual` row shares `(arch_anchor, language)` with an active `ast`/`guard` row, emit `WARN <manual_id>: manual row shares arch_anchor <anchor!r> (<lang>) with active Tier-1 row <tier1_id>; verify no duplicate test coverage`.
3. **CI over-execution (when `doctor.yml` declares `ci_files`):**
   - Scan declared CI YAML texts for invocations of `actions/check-diff@` or `acf-check-diff` with `--call-site ci` (or `-m acf.cli_check_diff`).
   - If the total count across declared CI files exceeds 1, emit `WARN CI invokes check-diff <N> times across <files>; verify triggers do not overlap redundantly`.
4. **External tooling overlap:**
   - Retain existing `_lint_findings` (`plugins/arch-compliance/python/acf/cli_doctor.py:97-113`), which flags active host detectors naming a declared pack's `lint_tools` when they lack an edit-time site.
   - When `doctor.yml` declares `ci_files` and `review.yml` declares `packs`, if an active host detector names a pack lint tool *and* a declared CI file also invokes that same lint tool directly, emit `WARN <id>: host detector <rel_path> and CI (<ci_key>) both invoke <tool>; consider keeping the detector edit-time only or removing duplication`.

### D4. On-demand agent skill (`/acf-coverage`)

Add `plugins/arch-compliance/skills/acf-coverage/SKILL.md`:
- **Bounded size & portability:** Under 24,000 CRLF bytes, zero origin-host vocabulary, works across Claude Code, Antigravity, Cursor, and generic Agent-Skills harnesses.
- **Read-only contract:** Never modifies repository files.
- **Procedure:**
  1. **Run deterministic baseline:** Execute `python -X utf8 -m acf.cli_doctor --repo . --coverage --format json` and parse its JSON payload as ground truth. Never re-implement deterministic checks by eye.
  2. **Codebase-driven rule discovery:** Inspect repo manifests (`pyproject.toml`, `package.json`, etc.), directory structure, and representative source files to recommend:
     - Optional built-in detectors to enable (`fail-loud.ratchet`, `facade.forbid-sink`, `fsm.transition-guard`, `soft.react-boundaries`) when matching patterns exist in the repo.
     - Candidate custom host mandates for recurring architectural patterns not yet in `ARCHITECTURE.md` / `mandates.yml`.
  3. **Semantic redundancy & over-testing pass:**
     - **Linter/typechecker config overlap:** Inspect the host's linter/typechecker configs (`pyproject.toml`, `ruff.toml`, `eslint.config.*`/`.eslintrc*`, `tsconfig.json`, `mypy.ini`) and compare enabled rules against active mandates. Distinguish intentional edit-time feedback (`hook`) from redundant CI-only duplication.
     - **Cross-tier prompt overlap:** For any cross-tier overlap flagged in Step 1, read the `llm` or `auditor` prompt to verify whether it checks soft smells beyond the Tier-1 detector.
     - **Test-suite over-testing:** Inspect `detection: manual` targets and architecture-style tests for overlap with active Tier-1 detectors.
  4. **Evidence-backed Markdown report:** Present five sections in chat — (1) Coverage Matrix, (2) Setup & Mechanical Findings, (3) Recommended Rules to Add or Enable, (4) Semantic Redundancy & Over-Testing, and (5) Concrete Next Steps (`/acf-mandate`, CI, or `ARCHITECTURE.md` edits). Every recommendation or redundancy finding must cite concrete file paths and lines/rules observed.

### D5. Host declarations & doctrine alignment

1. **`DoctorHostConfig` (`config/architecture/doctor.yml`):**
   - `ci_files: list[PosixStr] = Field(default_factory=list)` (optional when a host only wants `non_rule_headings`; if `ci_files` is empty/omitted, CI checks are skipped cleanly rather than scanning `.github/workflows` by guess).
   - `non_rule_headings: list[str] = Field(default_factory=list)` — optional list of `## ...` headings in `ARCHITECTURE.md` that are operational/informational rather than mandates (added to the built-in operational set).
   - Keeps `model_config = ConfigDict(extra="forbid")` so typos fail loud.
2. **Doctrine updates (`config/architecture/ARCHITECTURE.md`):**
   - Under `## Declared, never defaulted`, record the built-in operational heading skip list (`## Post-merge`, `## Local verification`, `## High-frequency misses`) and `doctor.yml`'s optional `non_rule_headings` / `ci_files` fields.
   - Under `## Prose names no host`, add `acf-coverage` and `plugins/arch-compliance/python/acf/doctor/` to the tested portability scope.
3. **Safety & single-owner invariants:**
   - All host paths resolve through `acf.repo` (`ARCH_REL`, `MANDATES_REL`, `REVIEW_REL`, `DOCTOR_REL`, `RepoTree`).
   - Every prose, CI, and host detector file read in `acf/doctor/` declares `encoding="utf-8"`, and host detector files are never imported.
   - No new exception hierarchy; any input validation error raises `AcfInputError`.

---

## 4. Non-goals

- **No numeric "adequacy score" (0–100%).** Scores obscure actionable gaps and encourage gaming; concrete findings and a tier × language matrix are clearer.
- **No auto-remediation.** Neither `acf-doctor` nor `/acf-coverage` mutates `mandates.yml`, `ARCHITECTURE.md`, or CI files.
- **No `ERROR` promotion for coverage or redundancy warnings.** Exit `1` remains strictly for provably broken wiring or invalid configuration.
- **No AST parsing of non-Python/TS languages in Tier 1.** Language inventory in `acf-doctor` tracks ACF's supported Tier-1 buckets (`python`, `typescript`) without adding new language parsers.

---

## 5. Release

- Bump plugin version from `0.4.0` to `0.5.0` across `pyproject.toml`, `plugins/arch-compliance/.claude-plugin/plugin.json`, `plugins/arch-compliance/.antigravity-plugin/plugin.json`, and `plugins/arch-compliance/.cursor-plugin/plugin.json`.
- Add `/acf-coverage` to the skill tables in `README.md` and `docs/guides/SUPERPOWERS_COMPLEMENT.md`, and add an `0.5.0` upgrade note in `README.md`.

---

## 6. Tests

- **Deterministic fixture suite** (extending `plugins/arch-compliance/tests/test_cli_doctor.py` and/or adding `test_doctor_coverage.py` and `test_doctor_redundancy.py`):
  - One isolated fixture per new check verifying it emits the expected `WARN` line and exits `0`, plus clean fixtures emitting zero warnings.
  - `missing_anchors`, unbacked `##` heading, built-in operational heading skip, `non_rule_headings` opt-out, and absent `ARCHITECTURE.md` skipped (`doctrine_present: false`).
  - Uncovered language bucket (`.py` present with only TS rules active) and `review.yml` exclusion handling.
  - Under-wired Tier-1 row (`hook` without `ci`).
  - Cross-tier overlap (`ast` + `llm` and `ast` + `auditor` on same anchor/language).
  - Duplicate detector rows and `manual` + `ast` overlap.
  - Duplicate `check-diff` CI invocations and CI linter + host-detector overlap.
  - `--coverage --format markdown` and `--coverage --format json` output schema validation, plus `--format` without `--coverage` exiting `2`.
  - Self-host check: `acf-doctor --repo .` on this repository exits `0`.
- **Doctrine & packaging checks:**
  - Extend `plugins/arch-compliance/tests/test_adr_code_portability.py` to scan `acf/doctor/*.py`.
  - Extend `plugins/arch-compliance/tests/test_adr_skill_prose.py` to scan `skills/acf-coverage/SKILL.md`.
  - Verify `test_repo_tree_guard.py`, `test_antigravity_plugin.py`, and `test_packaging.py` pass.
