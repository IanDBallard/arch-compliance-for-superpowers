# First-class Svelte 5 support (0.6.0)

**Status:** Draft v1, 2026-12-07. Ready for user review and `/arch-compliance:adversarial-design-review`.
**Date:** 2026-12-07
**Spec kinds:** `feature` (`svelte-app` starter profile, `llm_svelte_boundaries` Tier-2 prompt ID, `/acf-setup` Svelte detection, and Tier-1 `.svelte` `<script>` scanning via `svelte/compiler` v5).
**Repo:** `IanDBallard/arch-compliance-for-superpowers`, off `feat/coverage-adequacy-and-redundancy` at `10e3286` (release `0.5.0`).
**Governing mandates:** `config/architecture/ARCHITECTURE.md` sections `## Fail loud`, `## No shims`, `## Declared, never defaulted`, `## One owner for host paths`, `## Host detectors and call sites`, `## Prose names no host`, `## Declared text decoding`, `## POSIX paths`, `## Single point of definition`, `## Release discipline`, `## Live consumers`, `## No completeness claims`, `## One base exception`.
**No state-machine surface** in the sense of `## FSM transitions` (`config/architecture/ARCHITECTURE.md:88-94`): this design adds static AST scanning, a starter profile, and a judge prompt ID, persisting no state field.

---

## 0. Citation convention

Unprefixed paths are this repository at commit `10e3286`.

---

## 1. Problem

ACF already ships a Svelte 5 technology pack for Tier-3 `/architecture-review` (`plugins/arch-compliance/python/acf/review/packs/svelte.yml:1-9`), but Svelte 5 / SvelteKit hosts lack first-class support in three places:

1. **No `svelte-app` starter profile:** `plugins/arch-compliance/profiles/` ships only `python-service` and `react-app` (`plugins/arch-compliance/skills/acf-setup/SKILL.md:48-51`). A Svelte host running `/acf-setup` falls back to `react-app`, inheriting React-named mandates (`soft.react-boundaries`, `detector: llm_react_boundaries`, `## React boundaries`), missing `.svelte-kit/` in `ops.no-build-artifacts`, and omitting the companion soft-smell and opt-in audit rows (`soft.fail-loud`, `soft.no-shims`, `soft.single-owner`, `soft.state-machines`).
2. **No Svelte Tier-2 prompt ID:** `LLM_PROMPT_IDS` (`plugins/arch-compliance/python/acf/judge.py:29-36`) lists `llm_react_boundaries`, `llm_fail_loud`, `llm_no_shims`, and `llm_posix_paths`, with no `llm_svelte_boundaries`.
3. **No Tier-1 `.svelte` `<script>` scanning:** `TIER1_SUFFIX_LANGUAGES` (`plugins/arch-compliance/python/acf/registry.py:21-25`) maps only `.py`, `.ts`, and `.tsx`; `plugins/arch-compliance/hooks/posttooluse_gate.py:51` lists `_CODE_SUFFIXES = {".py", ".ts", ".tsx"}`; and `plugins/arch-compliance/detectors/typescript/src/scan.ts:62` hands the raw file path directly to `ts-morph` (`project.addSourceFileAtPath(abs)`), which cannot parse `.svelte` single-file components. As a result, `empty_catch`, `explicit_any`, `acf-check-diff`, `PostToolUse`, `acf-doctor --coverage`, and TypeScript host `ast` detectors all skip `.svelte` files.

---

## 2. Root cause

1. Starter profiles and `/acf-setup` language detection (`plugins/arch-compliance/skills/acf-setup/SKILL.md:48-69`) were authored before Svelte hosts were onboarded.
2. `scan.ts` (`plugins/arch-compliance/detectors/typescript/src/scan.ts:47-69`) assumes every scanned file is a plain TypeScript/TSX compilation unit and has no `.svelte` `<script>` extraction step.
3. `posttooluse_gate.py:51` maintains a local `_CODE_SUFFIXES` literal instead of consuming `TIER1_SUFFIX_LANGUAGES` inside the post-enabled path (`main()`).

---

## 3. Design

### D1. `svelte-app` starter profile (`plugins/arch-compliance/profiles/svelte-app/`)

Create `plugins/arch-compliance/profiles/svelte-app/mandates.yml` and `plugins/arch-compliance/profiles/svelte-app/ARCHITECTURE.md`:

- **`mandates.yml` (8 rows):**
  1. `fail-loud.empty-catch` — `ast`, `empty_catch`, `languages: typescript`, `call_sites: [ci, precommit, hook]`, `BLOCK`, `status: enforced`, `arch_anchor: "## Fail loud"`.
  2. `no-shims.explicit-any` — `ast`, `explicit_any`, `languages: typescript`, `call_sites: [ci, precommit, hook]`, `WARN`, `status: enforced`, `arch_anchor: "## No shims"`.
  3. `ops.no-build-artifacts` — `guard`, `no_build_artifacts`, `languages: both`, `call_sites: [ci, precommit, hook]`, `BLOCK`, `status: enforced`, `arch_anchor: "## Build artifacts"`, `params.path_prefixes: [dist/, build/, .svelte-kit/]`.
  4. `soft.svelte-boundaries` — `llm`, `llm_svelte_boundaries`, `languages: typescript`, `call_sites: [audit]`, `WARN`, `status: partial`, `arch_anchor: "## Svelte boundaries"`, `auditor: ui-logic-isolation`.
  5. `soft.fail-loud` — `llm`, `llm_fail_loud`, `languages: typescript`, `call_sites: [audit]`, `WARN`, `status: partial`, `arch_anchor: "## Soft fail-loud smells"`, `auditor: fail-loud`.
  6. `soft.no-shims` — `llm`, `llm_no_shims`, `languages: typescript`, `call_sites: [audit]`, `WARN`, `status: partial`, `arch_anchor: "## Soft no-shims smells"`, `auditor: no-shims`.
  7. `soft.single-owner` — `manual`, `config/architecture/ARCHITECTURE.md`, `languages: typescript`, `call_sites: [audit]`, `WARN`, `status: unenforced`, `arch_anchor: "## Single-owner browser storage"`, `auditor: single-owner`, `params: {target_literal_re: "localStorage|sessionStorage|indexedDB", allowlist_globs: ["**/services/**"]}` (matches `SingleOwnerSettings`, `plugins/arch-compliance/python/acf/review/rules.py:71-75`).
  8. `soft.state-machines` — `manual`, `config/architecture/ARCHITECTURE.md`, `languages: typescript`, `call_sites: [audit]`, `WARN`, `status: unenforced`, `arch_anchor: "## State machines"`, `auditor: state-machine-discipline`, `params: {state_field: state, validator_name: transition}` (matches `StateMachineDisciplineSettings`, `plugins/arch-compliance/python/acf/review/rules.py:108-111`).
- **`ARCHITECTURE.md`:** Defines matching `##` sections for all 8 anchors. `## Svelte boundaries` states Svelte 5 rune and component discipline: `.svelte` views render and wire UI; `$state` holds local UI state rather than domain models; `$derived` / `$derived.by` computes view projections without domain rules or side effects; `$effect` synchronizes external DOM/browser APIs rather than driving domain state or data fetching; services, persistence, and business rules live outside `.svelte` views.

### D2. Svelte Tier-2 prompt ID (`plugins/arch-compliance/python/acf/judge.py`)

Add `"llm_svelte_boundaries"` to `LLM_PROMPT_IDS` (`plugins/arch-compliance/python/acf/judge.py:29-36`). `llm_react_boundaries` remains unchanged for React hosts.

### D3. `/acf-setup` Svelte detection (`plugins/arch-compliance/skills/acf-setup/SKILL.md`)

- Extend the profile table and Step 3 language/framework detection (`plugins/arch-compliance/skills/acf-setup/SKILL.md:48-69`):
  - **Svelte / SvelteKit** — true when `package.json` lists `svelte` or `@sveltejs/kit` in `dependencies` / `devDependencies`, or non-trivial `*.svelte` files exist outside excluded dirs → select `profiles/svelte-app/`.
  - **TypeScript / React** — selected when TypeScript/JSX exists without Svelte (or merged alongside `svelte-app` if a monorepo carries both).
- In Step 6b (`config/architecture/review.yml` pack seeding), seed `packs: [ts-js, svelte]` when Svelte is detected.

### D4. Tier-1 `.svelte` `<script>` scanning (`detectors/typescript/` + Python wiring)

1. **Official Svelte 5 compiler dependency (`plugins/arch-compliance/detectors/typescript/package.json`):**
   - Add `"svelte": "^5.0.0"` to `dependencies` and update `package-lock.json`.
   - Target Svelte 5 syntax explicitly (`parse(source, { modern: true })` from `svelte/compiler`).
2. **Line-preserving `<script>` extraction in `plugins/arch-compliance/detectors/typescript/src/scan.ts`:**
   - When `abs.toLowerCase().endsWith(".svelte")`:
     - Read the file as UTF-8 (`fs.readFileSync(abs, "utf8")`) and parse with `parse(source, { modern: true })` from `svelte/compiler`.
     - If `parse` throws (malformed `.svelte` syntax), fail loud by printing the error to `stderr` and exiting non-zero (propagating as `DetectorPackError` in Python).
     - Collect `[ast.module, ast.instance]` (skipping nulls; markup-only `.svelte` files with no `<script>` blocks return `[]`). Note that `svelte/compiler` ignores `<script>` tags inside `<svelte:head>`, template markup, and HTML comments.
     - For each script node, locate the body substring inside `source` (`content.start`..`content.end`), count `\n` characters in `source.slice(0, content.start)` to compute `leadingNewlines`, prepend `"\n".repeat(leadingNewlines)` to the script body, and parse it in-memory via `project.createSourceFile("__svelte_script__.ts", padded, { overwrite: true })`. Because `padded` preserves the exact 1-based line number of every line in the `<script>` block, `findEmptyCatches` and `findExplicitAny` emit exact `.svelte` line numbers without manual offset math.
     - Filter combined findings by `--lines` and emit with the original POSIX `.svelte` path.
   - Non-`.svelte` files (`.ts`, `.tsx`) continue using `project.addSourceFileAtPath(abs)` unchanged.
3. **Python CLI, hook, and doctor wiring:**
   - `plugins/arch-compliance/python/acf/registry.py:21-25`: Add `".svelte": "typescript"` to `TIER1_SUFFIX_LANGUAGES`.
     - `acf-check-diff` (`plugins/arch-compliance/python/acf/cli_check_diff.py:160-195`) automatically routes `.svelte` files through `scan_typescript_file` and `scan_host_ast_file(..., language="typescript")`, and applies inline `// <token>: reason` exemptions on `.svelte` lines.
     - `acf-doctor --coverage` (`plugins/arch-compliance/python/acf/doctor/coverage.py:28,74-82`) automatically counts `.svelte` files in the `typescript` language bucket.
   - `plugins/arch-compliance/hooks/posttooluse_gate.py`: Replace module-scope `_CODE_SUFFIXES = {".py", ".ts", ".tsx"}` (`posttooluse_gate.py:51`) by importing `TIER1_SUFFIX_LANGUAGES` inside `main()` after the `.acf/enabled` check (preserving the hook's stdlib-only pre-enabled invariant enforced by `test_repo_paths.py`), and branch on `lang = TIER1_SUFFIX_LANGUAGES.get(suffix)` (`"python"` vs `"typescript"`).

---

## 4. Non-goals

- **No Svelte 4 compatibility bridge.** We target Svelte 5 (`svelte@^5` with `{ modern: true }`) explicitly.
- **No Svelte-specific Tier-1 AST detectors in this release.** Rune-specific AST rules (e.g., `$effect` or `$derived` complexity) remain in Tier-3 (`svelte.yml` hints + `ui-logic-isolation`) or host detectors; this spec adds the profile, prompt ID, and `.svelte` `<script>` scanning foundation.
- **No template expression scanning.** Only `<script>` and `<script module>` blocks in `.svelte` files are handed to `ts-morph`; HTML/Svelte template markup expressions are out of scope for `empty_catch` / `explicit_any`.

---

## 5. Release

- Bump version from `0.5.0` to `0.6.0` across `pyproject.toml`, `plugins/arch-compliance/.claude-plugin/plugin.json`, `plugins/arch-compliance/.antigravity-plugin/plugin.json`, and `plugins/arch-compliance/.cursor-plugin/plugin.json`.
- Document `svelte-app` and `.svelte` Tier-1 support in `README.md` and `docs/guides/SUPERPOWERS_COMPLEMENT.md`.

---

## 6. Tests

- **TypeScript self-test (`npm test` in `plugins/arch-compliance/detectors/typescript/`):**
  - Add `plugins/arch-compliance/tests/fixtures/typescript/bad.svelte` (containing `<script module>` with `explicit_any`, `<script lang="ts">` with `empty_catch` and `explicit_any` — each flagged line carrying its inline exemption token with a reason, matching `bad.tsx` per `config/architecture/ARCHITECTURE.md:34-38`, so this repo's own diff gate passes while `scan.ts --self-test` still sees the raw findings — plus `<svelte:head><script>/* ignored */</script></svelte:head>`) and `good.svelte` (clean Svelte 5 runes component).
  - Assert exact 1-based line numbers, `--lines` filtering, `<svelte:head>` ignored, and markup-only `.svelte` returning `[]`.
- **Python test suite:**
  - `plugins/arch-compliance/tests/test_profile_drift.py` automatically validates `profiles/svelte-app/` (`mandates.yml`, `ARCHITECTURE.md`, `LLM_PROMPT_IDS`, `check_auditors`).
  - `plugins/arch-compliance/tests/test_registry.py`: assert `TIER1_SUFFIX_LANGUAGES[".svelte"] == "typescript"`.
  - `plugins/arch-compliance/tests/test_cli_doctor.py`: add `"svelte-app"` to `test_a_host_set_up_from_each_profile_exits_0`.
  - `plugins/arch-compliance/tests/test_diff_cli.py`: test staged `.svelte` violation blocking (`empty_catch`), inline exemption (`// fail-loud.empty-catch-ok: reason`), and clean `.svelte` passing.
  - `plugins/arch-compliance/tests/test_hooks.py`: test `posttooluse_gate.py` blocking on a `.svelte` file with `empty_catch`, and verify `test_repo_paths.py::test_hooks_import_repo_without_pulling_third_party` still passes.
  - `plugins/arch-compliance/tests/test_antigravity_plugin.py` and `test_packaging.py`: verify `0.6.0` manifest parity and wheel contents.
