---
name: acf-coverage
description: Use when auditing a host repository's ACF coverage adequacy, checking for gate redundancy or over-testing, or discovering built-in or custom mandates the repo should enable. Read-only.
---

# /acf-coverage

Audit how well a host repository's ACF setup covers its codebase, and identify gate redundancy or over-testing. **Read-only:** never edit `mandates.yml`, `ARCHITECTURE.md`, CI workflows, or source files; present concrete recommended actions for the user to apply.

## Procedure

### Step 1 — Run the deterministic baseline

Run from the host repository root:

```bash
python -X utf8 -m acf.cli_doctor --repo . --coverage --format json
```

Parse the JSON output (`wiring_findings`, `coverage_findings`, `redundancy_findings`, `summary`). Treat this payload as the single source of truth for:
- setup and CI wiring drift (`ERROR` / `WARN`),
- doctrine-to-registry heading/anchor gaps,
- source file counts and uncovered language buckets,
- under-wired Tier-1 call sites (`hook` without `ci`),
- mechanical cross-tier overlap, duplicate active detectors, manual-vs-Tier-1 overlap, duplicate CI `check-diff` invocations, and CI linter + host-detector overlap.

Do **not** re-implement these deterministic checks by hand. If `acf-doctor` exits non-zero because `mandates.yml` or a host config is malformed, report the error verbatim and stop.

### Step 2 — Codebase-driven rule discovery

Inspect the host repository's manifests (`pyproject.toml`, `package.json`, `tsconfig.json`, etc.), top-level directory layout, and a representative sample of source files to spot concrete opportunities:

1. **Optional built-in detectors worth enabling** (only recommend when you can cite real files in the repo):
   - `fail-loud.ratchet` — when the repo has legacy bare/broad `except` handlers that cannot all be fixed at once and should be frozen against growth.
   - `facade.forbid-sink` — when a protected manifest, registry, or state file is meant to be written only through one allowlisted service module.
   - `fsm.transition-guard` — when domain models mutate an explicit state field that should pass through a transition validator.
   - `soft.react-boundaries` / `soft.svelte-boundaries` — when React or Svelte view components contain direct network calls, data fetching, or domain aggregation logic.
2. **Custom mandate candidates:**
   - Look for recurring architectural invariants or repeated error-prone patterns in the repo that have no rule in `config/architecture/ARCHITECTURE.md` or `config/architecture/mandates.yml` yet.
   - Every candidate must cite at least two concrete `file:line` sites observed in the repo. Do not emit generic filler recommendations.

### Step 3 — Semantic redundancy and over-testing analysis

Inspect the repo's active linter/typechecker configs, CI workflows, LLM/auditor prompts, and architecture tests:

1. **Linter / typechecker config overlap:**
   - Read configured tools (`pyproject.toml` `[tool.ruff]`/`[tool.mypy]`, `ruff.toml`, `eslint.config.*`, `.eslintrc*`, `tsconfig.json`, `mypy.ini`).
   - Compare enabled tool rules against active ACF mandates (for example, Ruff `B001`/`BLE001` vs. `fail_loud_bare_except`, ESLint `no-empty` vs. `empty_catch`, `@typescript-eslint/no-explicit-any` vs. `explicit_any`).
   - Distinguish **intentional edit-time feedback** (keeping an ACF check at `hook` for fast agent feedback while the linter gates CI) from **redundant CI-only duplication** (running both in CI with identical scope).
2. **Cross-tier semantic overlap:**
   - For any cross-tier overlap flagged in Step 1 (`redundancy_findings`), read the `llm` or `auditor` prompt alongside the Tier-1 detector to verify whether the Tier-2/Tier-3 rule checks genuinely softer smells beyond what the deterministic AST/guard already blocks.
3. **Test-suite and CI over-testing:**
   - Inspect `detection: manual` targets and architecture-style tests under `tests/` to spot tests duplicating an active Tier-1 detector.
   - Review declared CI files (when present) for overlapping triggers or redundant runs of the same compliance gate.

### Step 4 — Print the evidence-backed report

Print a concise Markdown report in chat with these five sections:

1. **Coverage Matrix** — Render the language × tier table and status/call-site counts from Step 1's `summary`.
2. **Setup & Mechanical Findings** — List `wiring_findings`, `coverage_findings`, and `redundancy_findings` verbatim from Step 1 (or `None`).
3. **Recommended Rules to Add or Enable** — Optional built-ins and custom mandate candidates from Step 2, each with concrete `file:line` evidence.
4. **Semantic Redundancy & Over-Testing** — Linter config overlap, cross-tier overlap, and test/CI duplication from Step 3, each citing the exact config key, prompt, test, or workflow line.
5. **Concrete Next Steps** — Actionable commands or edits the user can run (for example `/acf-mandate` changes, `doctor.yml` `non_rule_headings`, or CI simplifications).
