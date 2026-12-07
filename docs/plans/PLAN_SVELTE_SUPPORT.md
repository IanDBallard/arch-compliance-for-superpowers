# First-Class Svelte 5 Support Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ship first-class Svelte 5 support across ACF: a `svelte-app` starter profile, `llm_svelte_boundaries` Tier-2 prompt ID, `/acf-setup` Svelte detection & merge rules, `.svelte-kit/` in `BUILTIN_EXCLUDES`, and Tier-1 `.svelte` `<script>` scanning via `svelte/compiler` v5.

**Architecture:** Extend `plugins/arch-compliance/detectors/typescript/src/scan.ts` with `svelte/compiler` v5 `parse(source, { modern: true })` to extract `<script module>` and `<script>` blocks while preserving exact 1-based `.svelte` line numbers via newline padding. Add `".svelte": "typescript"` to `acf.registry.TIER1_SUFFIX_LANGUAGES` and collapse `hooks/posttooluse_gate.py`'s local `_CODE_SUFFIXES` onto it inside `_scan_paths()` (post-enabled). Add `profiles/svelte-app/`, `llm_svelte_boundaries`, `".svelte-kit/"` in `BUILTIN_EXCLUDES`, `include_unenforced` in `check_auditors()`, and `/acf-setup` + `/acf-coverage` updates.

**Tech Stack:** Python 3.11+, TypeScript, Node 22, `ts-morph`, `svelte` (`^5.0.0`), pytest.

**Spec:** `docs/design/SVELTE_SUPPORT.md` (v2, `CLEARED_WITH_ABSORPTIONS` at `4be68f9c`, absorptions folded in).

## Global Constraints

- Target Svelte 5 (`svelte@^5`, `{ modern: true }`) explicitly — no Svelte 4 compatibility bridge.
- `hooks/posttooluse_gate.py` must remain stdlib-only + `acf.repo` at module scope (`test_repo_paths.py::test_hooks_import_repo_without_pulling_third_party`).
- Malformed `.svelte` syntax fails loud (stderr + non-zero exit → `DetectorPackError`).
- Flagged lines in `plugins/arch-compliance/tests/fixtures/typescript/bad.svelte` must carry inline exemption tokens with reasons (`// fail-loud.empty-catch-ok: ...`, `// no-shims.explicit-any-ok: ...`) so this repo's own diff gate passes while `scan.ts --self-test` still sees raw findings.
- Version bump `0.5.0` → `0.6.0` across `pyproject.toml` and all three `plugin.json` manifests.
- On Windows, run CLI and diff-gate commands with `python -X utf8`.

## Review Focus

1. **`<svelte:head><script>` and HTML comments inside `.svelte` files** — must never be scanned as component `<script>` blocks. (Pinned in Task 3.)
2. **Markup-only `.svelte` file (no `<script>` block)** — must return `[]` cleanly, not crash. (Pinned in Task 3.)
3. **Malformed `.svelte` file** — `scan.ts` must fail loud (non-zero exit + stderr) and propagate as `DetectorPackError` in Python. (Pinned in Task 3.)
4. **Unenforced profile row with misspelled `params` key** — `check_auditors(..., include_unenforced=True)` must reject undeclared keys via `_rule_row`. (Pinned in Task 1.)
5. **Pre-enabled stdlib-only invariant in `posttooluse_gate.py`** — removing `_CODE_SUFFIXES` and importing `TIER1_SUFFIX_LANGUAGES` inside `_scan_paths()` must keep `test_repo_paths.py` green. (Pinned in Task 4.)

---

### Task 1: `llm_svelte_boundaries`, `BUILTIN_EXCLUDES` `.svelte-kit/`, `check_auditors(include_unenforced=True)`, and `profiles/svelte-app/`

**Files:**
- Modify: `plugins/arch-compliance/python/acf/judge.py:29-36`
- Modify: `plugins/arch-compliance/python/acf/review/prepass.py:14-26`
- Modify: `plugins/arch-compliance/python/acf/review/rules.py:164-174`
- Create: `plugins/arch-compliance/profiles/svelte-app/mandates.yml`
- Create: `plugins/arch-compliance/profiles/svelte-app/ARCHITECTURE.md`
- Modify: `plugins/arch-compliance/tests/test_profile_drift.py`
- Modify: `plugins/arch-compliance/tests/test_cli_doctor.py:138`

- [ ] **Step 1: Update `test_profile_drift.py` to call `check_auditors(regs, profile_dir, include_unenforced=True)` and update `test_cli_doctor.py:138` to derive profiles dynamically from `PROFILES.iterdir()`**
- [ ] **Step 2: Run `pytest plugins/arch-compliance/tests/test_profile_drift.py -v` to verify RED**
- [ ] **Step 3: Implement `llm_svelte_boundaries` in `judge.py`, `".svelte-kit/"` in `prepass.py:BUILTIN_EXCLUDES`, `include_unenforced: bool = False` in `rules.py:check_auditors`, and create `profiles/svelte-app/mandates.yml` (8 rows per Spec D1) + `profiles/svelte-app/ARCHITECTURE.md`**
- [ ] **Step 4: Run `pytest plugins/arch-compliance/tests/test_profile_drift.py plugins/arch-compliance/tests/test_cli_doctor.py plugins/arch-compliance/tests/test_judge.py plugins/arch-compliance/tests/test_review_prepass.py -v` to verify GREEN**
- [ ] **Step 5: Commit**

---

### Task 2: Add `".svelte": "typescript"` to `TIER1_SUFFIX_LANGUAGES` and collapse `posttooluse_gate.py` onto it

**Files:**
- Modify: `plugins/arch-compliance/python/acf/registry.py:21-25`
- Modify: `plugins/arch-compliance/hooks/posttooluse_gate.py:51,297-360`
- Modify: `plugins/arch-compliance/tests/test_registry.py`

- [ ] **Step 1: Update `test_registry.py` to assert `TIER1_SUFFIX_LANGUAGES[".svelte"] == "typescript"`**
- [ ] **Step 2: Run `pytest plugins/arch-compliance/tests/test_registry.py -k test_expand_languages -v` to verify RED**
- [ ] **Step 3: Add `".svelte": "typescript"` to `TIER1_SUFFIX_LANGUAGES` in `registry.py`; delete `_CODE_SUFFIXES` at `posttooluse_gate.py:51` and import `TIER1_SUFFIX_LANGUAGES` inside `_scan_paths()` (`:297`), branching on `lang = TIER1_SUFFIX_LANGUAGES.get(suffix)`**
- [ ] **Step 4: Run `pytest plugins/arch-compliance/tests/test_registry.py plugins/arch-compliance/tests/test_repo_paths.py plugins/arch-compliance/tests/test_hooks.py -v` to verify GREEN**
- [ ] **Step 5: Commit**

---

### Task 3: Add `svelte` (`^5.0.0`) and `.svelte` `<script>` scanning in `detectors/typescript/src/scan.ts`

**Files:**
- Modify: `plugins/arch-compliance/detectors/typescript/package.json` & `package-lock.json`
- Modify: `plugins/arch-compliance/detectors/typescript/src/scan.ts`
- Create: `plugins/arch-compliance/tests/fixtures/typescript/bad.svelte`
- Create: `plugins/arch-compliance/tests/fixtures/typescript/good.svelte`

- [ ] **Step 1: Install `svelte@^5` in `plugins/arch-compliance/detectors/typescript/` (`npm install --save svelte@^5`)**
- [ ] **Step 2: Create `bad.svelte` (with `<script module>`, `<script lang="ts">`, `<svelte:head><script>`, and inline exemption tokens on flagged lines) and `good.svelte` (clean Svelte 5 runes component), and add `.svelte` assertions to `scan.ts --self-test` (including markup-only `.svelte` and `--lines` filter)**
- [ ] **Step 3: Run `npm test` in `plugins/arch-compliance/detectors/typescript/` to verify RED**
- [ ] **Step 4: Implement `svelte/compiler` `parse(source, { modern: true })` extraction with newline-padded exact 1-based line numbers and fail-loud parse error handling in `scan.ts`**
- [ ] **Step 5: Run `npm test` in `plugins/arch-compliance/detectors/typescript/` to verify GREEN and commit**

---

### Task 4: End-to-end Python tests for `.svelte` in `acf-check-diff` and `posttooluse_gate.py`

**Files:**
- Modify: `plugins/arch-compliance/tests/test_diff_cli.py`
- Modify: `plugins/arch-compliance/tests/test_hooks.py`

- [ ] **Step 1: Add tests in `test_diff_cli.py` (staged `.svelte` `empty_catch` exits 1, inline `// fail-loud.empty-catch-ok: reason` exempts it, clean `.svelte` exits 0, malformed `.svelte` fails loud with `DetectorPackError`/exit 1) and `test_hooks.py` (`posttooluse_gate.py` blocks on `.svelte` `empty_catch`)**
- [ ] **Step 2: Run `pytest plugins/arch-compliance/tests/test_diff_cli.py plugins/arch-compliance/tests/test_hooks.py -k svelte -v` to verify GREEN**
- [ ] **Step 3: Commit**

---

### Task 5: Update `/acf-setup`, `/acf-coverage`, doctrine, docs, and bump version to `0.6.0`

**Files:**
- Modify: `plugins/arch-compliance/skills/acf-setup/SKILL.md` (Steps 2, 3, 4, 5, 6b per Spec D3)
- Modify: `plugins/arch-compliance/skills/acf-coverage/SKILL.md:37` (add `soft.svelte-boundaries`)
- Modify: `config/architecture/ARCHITECTURE.md` (lines 10 and 34-36 for `.svelte` and `bad.svelte`)
- Modify: `pyproject.toml`, `plugins/arch-compliance/.claude-plugin/plugin.json`, `plugins/arch-compliance/.antigravity-plugin/plugin.json`, `plugins/arch-compliance/.cursor-plugin/plugin.json` (`0.5.0` → `0.6.0`)
- Modify: `README.md`, `docs/guides/SUPERPOWERS_COMPLEMENT.md`

- [ ] **Step 1: Apply all skill, doctrine, doc, and `0.6.0` manifest updates**
- [ ] **Step 2: Run full plugin pytest suite, `npm test` in `detectors/typescript/`, and both `acf-check-diff` call sites (`precommit` and `ci`)**
- [ ] **Step 3: Commit**
