# Coverage Adequacy and Gate Redundancy Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add deterministic coverage-adequacy and mechanical-redundancy checks (`acf-doctor --coverage [--format markdown|json]`) plus an on-demand read-only `/acf-coverage` agent skill for codebase-driven rule discovery and semantic redundancy analysis.

**Architecture:** Modularize `plugins/arch-compliance/python/acf/cli_doctor.py` into a focused `acf/doctor/` package (`config.py`, `wiring.py`, `coverage.py`, `redundancy.py`, `report.py`, `__init__.py`), keeping default `acf-doctor --repo .` strictly backwards-compatible (wiring checks only) while `--coverage` runs wiring + coverage + mechanical-redundancy checks and renders a structured Markdown or JSON report. Add `plugins/arch-compliance/skills/acf-coverage/SKILL.md`, which consumes `acf-doctor --repo . --coverage --format json` as its deterministic ground truth and layers on codebase rule discovery and semantic linter/prompt/test overlap analysis.

**Tech Stack:** Python 3.11+, Pydantic v2, PyYAML, pytest, Markdown skills.

**Spec:** `docs/design/COVERAGE_ADEQUACY_AND_REDUNDANCY.md` (v1, `CLEARED_WITH_ABSORPTIONS` at `900ec621`, absorptions folded in at `16e2093`).

## Global Constraints

- All new coverage and redundancy checks emit `WARN` only, never `ERROR`; exit `1` remains reserved for `ERROR` findings and input/config failures (`AcfInputError`, `UnknownDetectorError`, `OSError`).
- Default `acf-doctor --repo .` (without `--coverage`) runs only existing wiring checks (`wiring.py`) with exact backwards-compatible stdout.
- All host paths (`MANDATES_REL`, `ARCH_REL`, `REVIEW_REL`, `DOCTOR_REL`) and file walks go through `acf.repo` / `RepoTree` (`## One owner for host paths`).
- Every file read in `acf/doctor/` declares `encoding="utf-8"`, and host detector files are read as text only — never imported (`## Declared text decoding`, `## Host detectors and call sites`).
- Zero origin-host vocabulary in `acf/doctor/*.py` or `skills/acf-coverage/SKILL.md` (`## Prose names no host`).
- `skills/acf-coverage/SKILL.md` body must stay under `24,000` CRLF bytes.
- Version bump `0.4.0` → `0.5.0` across `pyproject.toml`, `.claude-plugin/plugin.json`, `.antigravity-plugin/plugin.json`, and `.cursor-plugin/plugin.json` (`## Release discipline`).
- On Windows, run CLI and diff-gate commands with `python -X utf8`.

## Review Focus

1. **`doctor.yml` with `non_rule_headings` only (no `ci_files`)** — `DoctorHostConfig` must accept omitted/empty `ci_files`, return `None` from `ci_texts` so `_llm_findings` and CI checks skip cleanly rather than treating `[]` as "CI declared with no `acf-check-llm`". (Pinned in Task 2.)
2. **Absent `ARCHITECTURE.md` under `--coverage`** — must skip doctrine-heading checks cleanly (no crash, no spurious `WARN`) and report `doctrine_present: false` in JSON/Markdown output. (Pinned in Task 3.)
3. **Host detector without hook site AND matching a CI linter** — when `--coverage` runs both `_lint_findings` (wiring) and CI linter overlap (redundancy), the same row must not emit two redundant warnings saying essentially the same thing. (Pinned in Task 4.)
4. **`--format` passed without `--coverage`** — must exit `2` with an argparse usage error rather than silently ignoring `--format`. (Pinned in Task 5.)
5. **Repo with only excluded/vendor files (e.g. `node_modules/a.ts`)** — must not report `typescript` as an uncovered language because `BUILTIN_EXCLUDES` filters `node_modules/`. (Pinned in Task 3.)

---

### Task 1: Canonical language & suffix helpers in `acf.registry`

**Files:**
- Modify: `plugins/arch-compliance/python/acf/registry.py:14-24`
- Modify: `plugins/arch-compliance/python/acf/review/packs.py:16-27`
- Modify: `plugins/arch-compliance/python/acf/detectors/host.py:189-194`
- Modify: `plugins/arch-compliance/python/acf/cli_check_diff.py:145-195`
- Test: `plugins/arch-compliance/tests/test_registry.py`

**Interfaces:**
- Produces in `acf.registry`:
  - `TIER1_SUFFIX_LANGUAGES: dict[str, str] = {".py": "python", ".ts": "typescript", ".tsx": "typescript"}`
  - `expand_languages(language: Language) -> frozenset[str]` (`"python"` → `{"python"}`, `"typescript"` → `{"typescript"}`, `"both"` → `{"python", "typescript"}`, `"none"` → `frozenset()`)

- [ ] **Step 1: Write the failing test in `plugins/arch-compliance/tests/test_registry.py`**

```python
from acf.registry import TIER1_SUFFIX_LANGUAGES, expand_languages


def test_expand_languages_and_tier1_suffix_map():
    assert expand_languages("python") == frozenset({"python"})
    assert expand_languages("typescript") == frozenset({"typescript"})
    assert expand_languages("both") == frozenset({"python", "typescript"})
    assert expand_languages("none") == frozenset()
    assert TIER1_SUFFIX_LANGUAGES == {
        ".py": "python",
        ".ts": "typescript",
        ".tsx": "typescript",
    }
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest plugins/arch-compliance/tests/test_registry.py -k test_expand_languages -v`
Expected: FAIL with `ImportError`

- [ ] **Step 3: Implement `TIER1_SUFFIX_LANGUAGES` and `expand_languages` in `acf/registry.py` and collapse consumers**

In `plugins/arch-compliance/python/acf/registry.py`:
```python
TIER1_SUFFIX_LANGUAGES: dict[str, str] = {
    ".py": "python",
    ".ts": "typescript",
    ".tsx": "typescript",
}
_LANGUAGE_SETS: dict[str, frozenset[str]] = {
    "python": frozenset({"python"}),
    "typescript": frozenset({"typescript"}),
    "both": frozenset({"python", "typescript"}),
    "none": frozenset(),
}


def expand_languages(language: Language) -> frozenset[str]:
    return _LANGUAGE_SETS[language]
```

Then update:
- `plugins/arch-compliance/python/acf/review/packs.py`: import `expand_languages` from `acf.registry`, remove `_ROW_LANGUAGES`, and replace `_ROW_LANGUAGES[row.languages]` with `expand_languages(row.languages)`.
- `plugins/arch-compliance/python/acf/detectors/host.py:192`: replace `m.languages in {language, "both"}` with `language in expand_languages(m.languages)`.
- `plugins/arch-compliance/python/acf/cli_check_diff.py:154,190`: import `TIER1_SUFFIX_LANGUAGES` from `acf.registry`, compute `lang = TIER1_SUFFIX_LANGUAGES.get(suffix)`, and branch on `lang == "python"` / `lang == "typescript"`.

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest plugins/arch-compliance/tests/test_registry.py plugins/arch-compliance/tests/test_review_packs.py plugins/arch-compliance/tests/test_host_detectors.py plugins/arch-compliance/tests/test_diff_cli.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add plugins/arch-compliance/python/acf/registry.py plugins/arch-compliance/python/acf/review/packs.py plugins/arch-compliance/python/acf/detectors/host.py plugins/arch-compliance/python/acf/cli_check_diff.py plugins/arch-compliance/tests/test_registry.py
git commit -m "refactor(registry): add canonical expand_languages and TIER1_SUFFIX_LANGUAGES"
```

---

### Task 2: Modularize `acf-doctor` into `acf/doctor/` (`config.py`, `wiring.py`, `__init__.py`)

**Files:**
- Create: `plugins/arch-compliance/python/acf/doctor/__init__.py`
- Create: `plugins/arch-compliance/python/acf/doctor/config.py`
- Create: `plugins/arch-compliance/python/acf/doctor/wiring.py`
- Modify: `plugins/arch-compliance/python/acf/cli_doctor.py`
- Test: `plugins/arch-compliance/tests/test_cli_doctor.py`

**Interfaces:**
- Produces in `acf.doctor.config`:
  - `class DoctorHostConfig(BaseModel)` with `extra="forbid"`, `ci_files: list[PosixStr] = Field(default_factory=list)`, `non_rule_headings: list[str] = Field(default_factory=list)`
  - `load_doctor_config(repo: Path) -> DoctorHostConfig | None`
  - `ci_texts(repo: Path, cfg: DoctorHostConfig | None, findings: list[str]) -> list[tuple[str, str]] | None` (returns `None` when `cfg is None` or `not cfg.ci_files`)
  - `lint_tools(repo: Path) -> list[str]`
- Produces in `acf.doctor.wiring`:
  - `host_detector_lint_hits(repo: Path, registry: MandateRegistry, tools: list[str]) -> list[tuple[Mandate, str, list[str]]]` (returns `(row, rel_path, matched_tools)` for active host rows matching any pack lint tool; reads detector files as UTF-8 text only, never imports)
  - `pin_findings(ci: list[tuple[str, str]]) -> list[str]`
  - `llm_findings(registry: MandateRegistry, ci: list[tuple[str, str]]) -> list[str]`
  - `lint_findings(hits: list[tuple[Mandate, str, list[str]]]) -> list[str]`
- Produces in `acf.doctor`:
  - `run_checks(repo: Path) -> list[str]`

- [ ] **Step 1: Write the failing test in `plugins/arch-compliance/tests/test_cli_doctor.py`**

Add test pinning Review Focus #1 (`doctor.yml` with `non_rule_headings` only and no `ci_files` skips CI checks cleanly):

```python
def test_doctor_yml_without_ci_files_skips_ci_checks(tmp_path, capsys):
    host = _with_llm_row(_host(tmp_path))
    (host / "config" / "architecture" / "doctor.yml").write_text(
        "non_rule_headings:\n  - '## Notes'\n", encoding="utf-8"
    )
    assert main(["--repo", str(host)]) == 0
    assert capsys.readouterr().out == ""
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest plugins/arch-compliance/tests/test_cli_doctor.py::test_doctor_yml_without_ci_files_skips_ci_checks -v`
Expected: FAIL (`ci_files` currently required)

- [ ] **Step 3: Create `acf/doctor/config.py`, `acf/doctor/wiring.py`, `acf/doctor/__init__.py` and thin out `acf/cli_doctor.py`**

Move existing logic from `cli_doctor.py` into `acf/doctor/config.py` and `acf/doctor/wiring.py`, making `ci_files: list[PosixStr] = Field(default_factory=list)` and adding `non_rule_headings: list[str] = Field(default_factory=list)`. Ensure `ci_texts` returns `None` when `cfg is None or not cfg.ci_files`. Extract `host_detector_lint_hits(repo, registry, tools)` in `wiring.py` so both `lint_findings` and Task 4's CI-overlap check consume it. Keep `cli_doctor.py` delegating to `acf.doctor.run_checks`.

- [ ] **Step 4: Run tests to verify all existing and new doctor tests pass**

Run: `pytest plugins/arch-compliance/tests/test_cli_doctor.py plugins/arch-compliance/tests/test_repo_tree_guard.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add plugins/arch-compliance/python/acf/doctor/__init__.py plugins/arch-compliance/python/acf/doctor/config.py plugins/arch-compliance/python/acf/doctor/wiring.py plugins/arch-compliance/python/acf/cli_doctor.py plugins/arch-compliance/tests/test_cli_doctor.py
git commit -m "refactor(doctor): modularize acf-doctor into acf/doctor package"
```

---

### Task 3: Deterministic coverage checks (`acf/doctor/coverage.py`)

**Files:**
- Create: `plugins/arch-compliance/python/acf/doctor/coverage.py`
- Create: `plugins/arch-compliance/tests/test_doctor_coverage.py`

**Interfaces:**
- Consumes: `acf.repo.ARCH_REL`, `acf.repo.REVIEW_REL`, `acf.repo.RepoTree`, `acf.registry.HOOK_CALL_SITES`, `acf.registry.TIER1_SUFFIX_LANGUAGES`, `acf.registry.expand_languages`, `acf.registry.missing_anchors`, `acf.review.host.load_review_config`, `acf.review.prepass.BUILTIN_EXCLUDES`, `acf.doctor.config.DoctorHostConfig`
- Produces in `acf.doctor.coverage`:
  - `BUILTIN_NON_RULE_HEADINGS: frozenset[str] = frozenset({"## Post-merge", "## Local verification", "## High-frequency misses"})`
  - `@dataclass(frozen=True) class CoverageSummary` (`doctrine_present: bool`, `mandates_by_status: dict[str, int]`, `mandates_by_detection: dict[str, int]`, `mandates_by_call_site: dict[str, int]`, `source_files_by_language: dict[str, int]`, `active_rules_by_language: dict[str, dict[str, int]]`, `partial_ids: list[str]`, `unenforced_ids: list[str]`)
  - `coverage_checks(repo: Path, registry: MandateRegistry, cfg: DoctorHostConfig | None) -> tuple[list[str], CoverageSummary]`

- [ ] **Step 1: Write failing tests in `plugins/arch-compliance/tests/test_doctor_coverage.py`**

Cover:
1. Missing anchor in `ARCHITECTURE.md` emits `WARN <id>: arch_anchor ... not found in ARCHITECTURE.md`.
2. Unbacked `## ` heading in `ARCHITECTURE.md` emits `WARN doctrine heading '## Unbacked' has no mandate row in mandates.yml`; built-in operational headings (`## Post-merge`, `## Local verification`, `## High-frequency misses`) and `doctor.yml` `non_rule_headings` are skipped.
3. Absent `ARCHITECTURE.md` skips doctrine checks cleanly with `summary.doctrine_present is False` and zero doctrine warnings (Review Focus #2).
4. Uncovered language (`.py` present with only TS rules active) emits `WARN language python has 1 source files but no active Tier-1 or Tier-3 mandate`.
5. Excluded/vendor files (`node_modules/a.ts` or `review.yml` `exclude`) do not trigger uncovered language warnings (Review Focus #5).
6. Under-wired Tier-1 row (`hook` without `ci`) emits `WARN <id>: active Tier-1 row declares edit-time hook without ci`.
7. `CoverageSummary` accurately counts statuses, detections, call sites, source files, and lists `partial_ids` / `unenforced_ids` without emitting per-row `WARN`s for `unenforced`.

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest plugins/arch-compliance/tests/test_doctor_coverage.py -v`
Expected: FAIL with `ModuleNotFoundError`

- [ ] **Step 3: Implement `plugins/arch-compliance/python/acf/doctor/coverage.py`**

Implement `coverage_checks(repo, registry, cfg)` using `RepoTree(repo)` (all reads with `encoding="utf-8"`), `missing_anchors`, `BUILTIN_EXCLUDES` (+ `load_review_config(repo).exclude` when `(repo / REVIEW_REL).is_file()`), `TIER1_SUFFIX_LANGUAGES`, and `expand_languages`.

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest plugins/arch-compliance/tests/test_doctor_coverage.py plugins/arch-compliance/tests/test_repo_tree_guard.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add plugins/arch-compliance/python/acf/doctor/coverage.py plugins/arch-compliance/tests/test_doctor_coverage.py
git commit -m "feat(doctor): add deterministic coverage adequacy checks"
```

---

### Task 4: Deterministic redundancy & over-testing checks (`acf/doctor/redundancy.py`)

**Files:**
- Create: `plugins/arch-compliance/python/acf/doctor/redundancy.py`
- Create: `plugins/arch-compliance/tests/test_doctor_redundancy.py`

**Interfaces:**
- Consumes: `acf.registry.HOOK_CALL_SITES`, `acf.registry.Mandate`, `acf.registry.MandateRegistry`, `acf.registry.expand_languages`
- Produces in `acf.doctor.redundancy`:
  - `redundancy_checks(registry: MandateRegistry, ci: list[tuple[str, str]] | None, lint_hits: list[tuple[Mandate, str, list[str]]]) -> list[str]`

- [ ] **Step 1: Write failing tests in `plugins/arch-compliance/tests/test_doctor_redundancy.py`**

Cover:
1. Cross-tier overlap: active `ast` + active `llm` (or `auditor`) sharing `(arch_anchor, language)` emits `WARN <id>: shares arch_anchor ... with Tier-1 row <tier1_id>; verify it checks soft smells only`.
2. Duplicate active detector: two active `ast` rows naming the same host detector on overlapping languages emits `WARN <id_a>, <id_b>: duplicate active detector ...`.
3. Manual vs Tier-1 overlap: active `manual` row sharing `(arch_anchor, language)` with active `ast`/`guard` emits `WARN <manual_id>: manual row shares arch_anchor ... with active Tier-1 row <tier1_id>; verify no duplicate test coverage`.
4. CI over-execution: declared `ci_files` invoking `actions/check-diff@` or `acf-check-diff` / `acf.cli_check_diff` with `--call-site ci` more than once emits `WARN CI invokes check-diff <N> times across ...`.
5. CI linter + host-detector overlap: active host detector naming a pack lint tool AND a declared CI file invoking that same lint tool emits `WARN <id>: host detector <rel_path> and CI (<ci_key>) both invoke <tool>; ...` — and when the row has NO edit-time hook site (so `lint_findings` already warned on it), `redundancy_checks` does NOT double-flag the same row (Review Focus #3).

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest plugins/arch-compliance/tests/test_doctor_redundancy.py -v`
Expected: FAIL with `ModuleNotFoundError`

- [ ] **Step 3: Implement `plugins/arch-compliance/python/acf/doctor/redundancy.py`**

Implement `redundancy_checks(registry, ci, lint_hits)` cleanly with deterministic sorted output and zero mutations. For CI linter overlap, iterate over `lint_hits` whose row declares an edit-time hook site (rows without a hook site are already flagged by `wiring.lint_findings`), and check declared `ci` texts for word-boundary occurrences of each matched lint tool.

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest plugins/arch-compliance/tests/test_doctor_redundancy.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add plugins/arch-compliance/python/acf/doctor/redundancy.py plugins/arch-compliance/tests/test_doctor_redundancy.py
git commit -m "feat(doctor): add deterministic gate redundancy and over-testing checks"
```

---

### Task 5: `--coverage [--format markdown|json]` report & CLI integration

**Files:**
- Create: `plugins/arch-compliance/python/acf/doctor/report.py`
- Modify: `plugins/arch-compliance/python/acf/doctor/__init__.py`
- Modify: `plugins/arch-compliance/python/acf/cli_doctor.py`
- Modify: `plugins/arch-compliance/tests/test_cli_doctor.py`

**Interfaces:**
- Consumes: `acf.doctor.config`, `acf.doctor.wiring`, `acf.doctor.coverage.CoverageSummary`, `acf.doctor.coverage.coverage_checks`, `acf.doctor.redundancy.redundancy_checks`
- Produces in `acf.doctor.report`:
  - `@dataclass(frozen=True) class DoctorReport` (`wiring_findings: list[str]`, `coverage_findings: list[str]`, `redundancy_findings: list[str]`, `summary: CoverageSummary`)
  - `render_markdown(report: DoctorReport) -> str`
  - `render_json(report: DoctorReport) -> str`
- Produces in `acf.doctor`:
  - `run_doctor(repo: Path) -> DoctorReport`

- [ ] **Step 1: Write failing tests in `plugins/arch-compliance/tests/test_cli_doctor.py`**

Cover:
1. `acf-doctor --repo <host> --coverage --format json` outputs valid JSON with keys `wiring_findings`, `coverage_findings`, `redundancy_findings`, `summary` (including `doctrine_present`, `mandates_by_status`, `source_files_by_language`), and exits `0` when only `WARN`s are present and `1` when an `ERROR` is present.
2. `acf-doctor --repo <host> --coverage` (default `--format markdown`) outputs Markdown headings (`## Coverage Summary`, `## Findings`) and exits `0`.
3. `acf-doctor --repo <host> --format json` (without `--coverage`) exits `2` (Review Focus #4).
4. Self-host check: `main(["--repo", str(REPO_ROOT)]) == 0` and `main(["--repo", str(REPO_ROOT), "--coverage", "--format", "json"]) == 0` with valid JSON output.

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest plugins/arch-compliance/tests/test_cli_doctor.py -k "coverage or format" -v`
Expected: FAIL (unrecognized arguments)

- [ ] **Step 3: Implement `acf/doctor/report.py`, `run_doctor` in `acf/doctor/__init__.py`, and CLI flags in `acf/cli_doctor.py`**

In `acf/cli_doctor.py`:
- Add `--coverage` (`action="store_true"`) and `--format` (`choices=("markdown", "json")`, `default=None`).
- If `args.format is not None and not args.coverage`: `parser.error("--format requires --coverage")` (exits `2`).
- When `args.coverage`: call `report = run_doctor(resolve_repo(args.repo))`, print `render_json(report)` or `render_markdown(report)`, and exit `1` if any finding in `report.wiring_findings` starts with `"ERROR"`, else `0`.
- When not `args.coverage`: call `run_checks(resolve_repo(args.repo))` (unchanged default behavior).

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest plugins/arch-compliance/tests/test_cli_doctor.py plugins/arch-compliance/tests/test_doctor_coverage.py plugins/arch-compliance/tests/test_doctor_redundancy.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add plugins/arch-compliance/python/acf/doctor/report.py plugins/arch-compliance/python/acf/doctor/__init__.py plugins/arch-compliance/python/acf/cli_doctor.py plugins/arch-compliance/tests/test_cli_doctor.py
git commit -m "feat(doctor): add --coverage markdown/json reporting mode"
```

---

### Task 6: `/acf-coverage` skill, doctrine updates, portability tests, and `0.5.0` release bump

**Files:**
- Create: `plugins/arch-compliance/skills/acf-coverage/SKILL.md`
- Modify: `config/architecture/ARCHITECTURE.md` (`## Declared, never defaulted`, `## Prose names no host`)
- Modify: `plugins/arch-compliance/tests/test_adr_code_portability.py`
- Modify: `plugins/arch-compliance/tests/test_adr_skill_prose.py`
- Modify: `pyproject.toml`, `plugins/arch-compliance/.claude-plugin/plugin.json`, `plugins/arch-compliance/.antigravity-plugin/plugin.json`, `plugins/arch-compliance/.cursor-plugin/plugin.json`
- Modify: `README.md`, `docs/guides/SUPERPOWERS_COMPLEMENT.md`

- [ ] **Step 1: Extend portability tests first (`test_adr_code_portability.py` and `test_adr_skill_prose.py`)**

- In `test_adr_code_portability.py`: scan `*sorted((ADR.parent / "doctor").glob("*.py"))` alongside `ADR.glob("*.py")` and `cli_doctor.py`.
- In `test_adr_skill_prose.py`: add `COVERAGE = SKILLS / "acf-coverage" / "SKILL.md"` to `FILES` (so `test_the_gated_prose_files_exist` and `test_the_prose_names_no_origin_host` pin it).

- [ ] **Step 2: Run portability tests to verify `test_the_gated_prose_files_exist` fails before skill creation**

Run: `pytest plugins/arch-compliance/tests/test_adr_skill_prose.py::test_the_gated_prose_files_exist -v`
Expected: FAIL (`skills/acf-coverage/SKILL.md` missing)

- [ ] **Step 3: Write `plugins/arch-compliance/skills/acf-coverage/SKILL.md`, update doctrine, bump version to `0.5.0`, and update docs**

- Create `plugins/arch-compliance/skills/acf-coverage/SKILL.md` implementing the four-step read-only workflow in Spec D4 (deterministic `python -X utf8 -m acf.cli_doctor --repo . --coverage --format json` baseline → codebase-driven rule discovery → semantic linter/prompt/test redundancy analysis → 5-section evidence-backed Markdown report), under `24,000` CRLF bytes and free of origin-host names.
- Update `config/architecture/ARCHITECTURE.md`:
  - Under `## Declared, never defaulted`, record `doctor.yml`'s optional `ci_files` / `non_rule_headings` and the built-in operational heading skip set (`## Post-merge`, `## Local verification`, `## High-frequency misses`).
  - Under `## Prose names no host`, include `acf-coverage` and `plugins/arch-compliance/python/acf/doctor/`.
- Bump version from `0.4.0` to `0.5.0` in `pyproject.toml` and all three `plugin.json` manifests.
- Add `/acf-coverage` to the skill tables in `README.md` and `docs/guides/SUPERPOWERS_COMPLEMENT.md`, and add an `0.5.0` upgrade note in `README.md`.

- [ ] **Step 4: Run full verification suite**

Run:
```bash
pytest
python -X utf8 -m acf.cli_check_diff --repo . --base origin/main --call-site precommit
python -X utf8 -m acf.cli_check_diff --repo . --base origin/main --call-site ci
python -X utf8 -m acf.cli_doctor --repo . --coverage --format markdown
```
Expected: all pytest tests PASS, both `acf-check-diff` call sites exit `0`, and `acf-doctor --coverage` exits `0`.

- [ ] **Step 5: Commit**

```bash
git add plugins/arch-compliance/skills/acf-coverage/SKILL.md config/architecture/ARCHITECTURE.md plugins/arch-compliance/tests/test_adr_code_portability.py plugins/arch-compliance/tests/test_adr_skill_prose.py pyproject.toml plugins/arch-compliance/.claude-plugin/plugin.json plugins/arch-compliance/.antigravity-plugin/plugin.json plugins/arch-compliance/.cursor-plugin/plugin.json README.md docs/guides/SUPERPOWERS_COMPLEMENT.md
git commit -m "feat: add /acf-coverage skill, portability coverage, and bump to 0.5.0"
```
