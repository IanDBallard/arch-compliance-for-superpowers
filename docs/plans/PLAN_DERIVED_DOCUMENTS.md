# Derived Documents Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ship the built-in guard `derived_document_labels`, which fails a pull request when a host document that describes its code quotes a label that no longer appears in that code, plus the `/acf-setup` step that declares such documents.

**Architecture:** A new module `acf/detectors/derived_documents.py` holds `check_documents(repo_root, params)`. It checks its own params when it runs, lists described files through `RepoTree.files`, and returns `Finding`s. It is registered in `KNOWN_DETECTORS` at `DIFF_CALL_SITES` and wired in `acf.cli_check_diff._scan_changed` beside the ratchet's loop, with the repository root and the row's params, never the changed list. Post-merge housekeeping is unchanged: setup declares each document as a tracking document whose closing rule points to the row.

**Merged:** PR #95, squash `24a485f`, 2026-12-17; tagged `v0.7.0`. Tasks 1-4 shipped as planned (`e709fa6`, `d0cba30`, `c2212db`, `29195db`). One review-round commit outside the plan, `3734eda` (canonical document paths, sharper tests, 0.7.0 setup notes), shipped with them.

**Tech Stack:** Python 3.11+, pydantic `Finding`, pytest.

**Spec:** `docs/design/DERIVED_DOCUMENTS.md` (v3, cleared by the owner 2026-12-16, decision `docs/reviews/adr_runs/DERIVED_DOCUMENTS_v3_decision_2026-12-16.md`; v4 adds `exclude` and un-escaping on the owner's ruling of 2026-12-16, built by Task 4).

## Global Constraints

- Detector id `derived_document_labels`; mandate id `docs.derived-document-labels`; registered with `DIFF_CALL_SITES`; never run by the PostToolUse hook.
- Every `params` field is required, with no default: `label_pattern` (compiles, exactly one capture group), `documents` (non-empty list), each entry `path` (string), `describes` (non-empty list of strings), `ignore` (list of strings, may be empty). A bad field raises `DetectorPackError`, checked when the guard runs. No load-time params check is added, and `BuiltinDetector` is not changed.
- Described files: `RepoTree(repo_root).files(describes, [])`, then every declared document's path removed by literal string comparison with the file's key (never as a glob).
- Labels: `re.finditer(label_pattern, text)`, no flags; group 1, stripped of surrounding whitespace and then one trailing `.`, `,`, `;` or `:`. A label equal to an `ignore` entry is skipped; a label is checked once, at its first occurrence.
- A label passes when it is an exact, case-sensitive substring of at least one described file's text.
- Finding message, verbatim: `"<label>" is quoted by this document but appears in none of the files it describes`, at the document's path and the 1-based line on which the match starts. An unused `ignore` entry is a finding on line 1 with the message `ignore entry "<entry>" matches no label in this document`.
- A missing declared document, a `describes` that matches no file, or a declared document or described file that is not valid UTF-8 raises `AcfInputError`. Files are read with `encoding="utf-8"`; paths are POSIX.
- The row's `exemption_tokens` is `[]`; the guard does not use inline exemption.
- Version `0.6.0` → `0.7.0` in `pyproject.toml` and the three `plugin.json` manifests (`.claude-plugin`, `.cursor-plugin`, `.antigravity-plugin`).
- Skill prose names no host (`## Prose names no host`).
- On Windows, run `pytest` and CLI commands with `python -X utf8`.

## Review Focus

1. **A label one document quotes appears only in another declared document.** Every declared document is out of every document's search set, so it fails. (Pinned in Task 1.)
2. **A document saved with CRLF line endings.** The finding's line number counts lines the same as with LF, and no label keeps a trailing `\r`. (Pinned in Task 1.)
3. **A label holding regex characters or non-ASCII text** (`Open (beta)`, `3 recipes · Undo`). It is searched as plain text, never as a pattern. (Pinned in Task 1.)
4. **A match whose group is empty after trimming** (`"."`). It is skipped and reports nothing, rather than passing everything or raising. (Pinned in Task 1.)
5. **A declared `path` that names a directory.** It raises `AcfInputError` as a missing document, rather than a traceback. (Pinned in Task 1.)

---

### Task 1: The guard

**Files:**
- Create: `plugins/arch-compliance/python/acf/detectors/derived_documents.py`
- Test: `plugins/arch-compliance/tests/test_derived_documents.py`

**Interfaces:**
- Consumes: `acf.repo.RepoTree` (`files(include, exclude)`, `key(path)`), `acf.finding.Finding`, `acf.finding.Severity`, `acf.exceptions.AcfInputError`, `acf.exceptions.DetectorPackError`.
- Produces: `DERIVED_DOCUMENTS_DETECTOR_ID = "derived_document_labels"`, `DERIVED_DOCUMENTS_MANDATE_ID = "docs.derived-document-labels"`, `check_documents(repo_root: Path, params: Mapping[str, Any] | None) -> list[Finding]`. Findings carry `mandate_id=DERIVED_DOCUMENTS_MANDATE_ID`, `severity=Severity.BLOCK` (the registry sets the row's severity later), `detector=DERIVED_DOCUMENTS_DETECTOR_ID`, `detection="guard"`.

- [x] **Step 1: Write the failing tests.** Helper `_repo(tmp_path, files: dict[str, str | bytes])` writes files (bytes written raw). `_params(**over)` returns `{"label_pattern": '"([^"\\n]{1,60})"', "documents": [{"path": "docs/guide.md", "describes": ["src/**/*.py"], "ignore": []}]}` with overrides. Tests:
  - `test_label_present_passes`: guide `Press "Apply".`, `src/a.py` holds `"Apply"` → `[]`.
  - `test_label_absent_reports_line`: guide `intro\nPress "Gone".` → one finding, `path == "docs/guide.md"`, `line == 2`, `message == '"Gone" is quoted by this document but appears in none of the files it describes'`.
  - `test_label_only_in_undescribed_file_fails`: `"Gone"` only in `other/b.py` → one finding.
  - `test_label_only_in_the_document_fails`: `describes: ["docs/**/*.md", "src/**/*.py"]`, label only in the guide → one finding.
  - `test_label_only_in_another_declared_document_fails` (Review Focus 1): two documents, `docs/a.md` quotes `"Shared"`, `docs/b.md` holds `Shared`, both describe `["docs/**/*.md", "src/**/*.py"]` → a finding for `docs/a.md`.
  - `test_deleted_described_file_fails`: the label's only holder is removed from disk before the call → one finding.
  - `test_trailing_punctuation_trimmed`: guide `"Apply."` and code holds `Apply` → `[]`.
  - `test_ignored_label_skipped` and `test_unused_ignore_entry_reports_line_1` (message `ignore entry "Old" matches no label in this document`, `line == 1`).
  - `test_label_quoted_twice_reports_once_at_first_line`.
  - `test_crlf_document_line_numbers` (Review Focus 2): bytes `b'a\r\nb\r\nPress "Gone".\r\n'` → `line == 3`; and `b'"Apply"\r\n'` with code holding `Apply` → `[]`.
  - `test_regex_and_non_ascii_labels_are_plain_text` (Review Focus 3): `"Open (beta)"` and `"3 recipes · Undo"` present in code → `[]`; `"Open (bet.)"` absent → one finding.
  - `test_empty_label_after_trimming_is_skipped` (Review Focus 4): guide `"."` → `[]`.
  - `test_root_document_does_not_remove_nested_namesake`: document `GUIDE.md` at the root, `docs/GUIDE.md` holds the label, `describes: ["**/*.md"]` → `[]`.
  - `test_missing_document_raises`, `test_document_path_is_a_directory_raises` (Review Focus 5), `test_describes_matching_nothing_raises`, `test_undecodable_described_file_raises`, `test_undecodable_document_raises`: each `pytest.raises(AcfInputError)`.
  - `test_bad_params_raise` parametrized over: `None`; `{}`; missing `label_pattern`; `label_pattern` `"("` (does not compile); `'"[^"]+"'` (zero groups); `'"(a)(b)"'` (two groups); `documents: []`; an entry missing `path`, `describes`, or `ignore`; `describes: []`; `ignore: "x"` (not a list) → each `pytest.raises(DetectorPackError)`.

- [x] **Step 2: Run them to see them fail.** Run: `python -X utf8 -m pytest plugins/arch-compliance/tests/test_derived_documents.py -q`. Expected: collection error, no module `acf.detectors.derived_documents`.

- [x] **Step 3: Implement `check_documents`.** Params check first, then per document: the document must be a file (`AcfInputError` otherwise); read text as UTF-8, converting `UnicodeDecodeError` to `AcfInputError` naming the path; line of a match = `text.count("\n", 0, m.start()) + 1`; strip `\r` with the whitespace when trimming. Read each described file once per call.

- [x] **Step 4: Run the tests.** Same command. Expected: all pass.

- [x] **Step 5: Commit.** `git add` both files; message `feat(detectors): derived_document_labels guard`.

### Task 2: Register, wire, document

**Files:**
- Modify: `plugins/arch-compliance/python/acf/detectors/__init__.py` (the `KNOWN_DETECTORS` table)
- Modify: `plugins/arch-compliance/python/acf/cli_check_diff.py` (`_scan_changed`, after the `FAIL_LOUD_RATCHET_DETECTOR_ID` loop at :221-235)
- Modify: `plugins/arch-compliance/tests/test_builtin_detectors.py` (`_GUARDS`, `_PARAMS`, `_row`, `_fixture_repo`, `test_ratchet_runs_at_diff_sites_and_every_other_detector_at_tier1`)
- Modify: `plugins/arch-compliance/tests/test_diff_cli.py`
- Modify: `README.md` (built-in detector table, beside the `fail_loud_ratchet` row at :106)
- Modify: `config/architecture/ARCHITECTURE.md` (`## Host detectors and call sites`, the sentence "`fail_loud_ratchet` runs at `ci` and `precommit` only; every other built-in runs at every Tier-1 site.")

**Interfaces:**
- Consumes: Task 1's ids and `check_documents`.

- [x] **Step 1: Write the failing tests.**
  - Rename `test_ratchet_runs_at_diff_sites_and_every_other_detector_at_tier1` to `test_diff_only_builtins_and_every_other_detector_at_tier1`: `{d for d, c in KNOWN_DETECTORS.items() if c.call_sites == DIFF_CALL_SITES} == {"fail_loud_ratchet", "derived_document_labels"}`, and every other detector at `TIER1_CALL_SITES`.
  - In `test_builtin_detectors.py`: add the guard to `_GUARDS`, `languages` `none` for it in `_row`, and `_PARAMS[DERIVED_DOCUMENTS_DETECTOR_ID] = {"label_pattern": '"([^"\\n]{1,60})"', "documents": [{"path": "docs/guide.md", "describes": ["src/**/*.py"], "ignore": []}]}`. `_fixture_repo` writes `docs/guide.md` as `Press "Gone".\n`, so `test_contract_against_dispatch` expects the guard's mandate id at `ci` and `precommit` and not at `hook`. The README-table test then requires the new README row.
  - In `test_diff_cli.py`: `test_derived_document_label_reports_at_ci_and_precommit` (a staged change to any file, the guard row at `[ci, precommit]`, a stale quoted label → exit 1 and the message on stdout at each site); `test_derived_document_bad_params_exit_1` (`label_pattern: "("` → exit 1, stderr starts `acf:`); `test_derived_document_missing_document_exit_1`.

- [x] **Step 2: Run them to see them fail.** Run: `python -X utf8 -m pytest plugins/arch-compliance/tests/test_builtin_detectors.py plugins/arch-compliance/tests/test_diff_cli.py -q`. Expected: failures naming `derived_document_labels`.

- [x] **Step 3: Implement.** Register `DERIVED_DOCUMENTS_DETECTOR_ID: BuiltinDetector(DERIVED_DOCUMENTS_MANDATE_ID, DIFF_CALL_SITES)`. In `_scan_changed`, `for mandate in registry.active(sites, detector=DERIVED_DOCUMENTS_DETECTOR_ID): findings.extend(check_documents(repo, mandate.params))`. Do not default the params. README row: `` | `derived_document_labels` | `docs.derived-document-labels` | `ci`, `precommit` | Guard; `params.label_pattern`, `params.documents`; never runs at the hook | ``. Doctrine sentence: "`fail_loud_ratchet` and `derived_document_labels` run at `ci` and `precommit` only; every other built-in runs at every Tier-1 site."

- [x] **Step 4: Run the full suite.** Run: `python -X utf8 -m pytest -q`. Expected: all pass.

- [x] **Step 5: Run this repository's own diff gate.** Run: `python -X utf8 -m acf.cli_check_diff --call-site ci --base origin/main` (the `acf-check-diff` entry point; `PYTHONPATH=plugins/arch-compliance/python` when not installed). Expected: exit 0.

- [x] **Step 6: Commit.** Message `feat(diff-gate): run derived_document_labels at ci and precommit`.

### Task 3: `/acf-setup` step and release

**Files:**
- Modify: `plugins/arch-compliance/skills/acf-setup/SKILL.md` (a new `## Step 5b — Documents that describe the code` after `## Step 5`, and a line in `## Checklist`)
- Modify: `pyproject.toml`, `plugins/arch-compliance/.claude-plugin/plugin.json`, `plugins/arch-compliance/.cursor-plugin/plugin.json`, `plugins/arch-compliance/.antigravity-plugin/plugin.json`

- [x] **Step 1: Write Step 5b.** It follows spec §3.3 items 1-5 in order. Its prose names no host and quotes no host path. It covers:
  - the question, and `derived documents: none declared` when there are none;
  - the import-the-labels advice;
  - asking for source folders only in `describes`;
  - writing the row as spec §3.2's shape, with `languages: none`, `call_sites: [ci, precommit]`, `exemption_tokens: []` and `arch_anchor: "## Documents that describe the code"`;
  - adding that heading as a whole line to the host's ARCHITECTURE.md;
  - adding each document under a **tracking documents** bullet in the host's `## Post-merge` (creating the bullet, and the section, when absent), with spec §3.4's closing rule verbatim;
  - running the snippet `python -X utf8 -c "from pathlib import Path; from acf.detectors import load_gate_registry; from acf.detectors.derived_documents import check_documents, DERIVED_DOCUMENTS_MANDATE_ID; reg = load_gate_registry(Path('.'), Path('config/architecture/mandates.yml')); [print(f.path, f.line, f.message) for f in check_documents(Path('.'), reg.by_id[DERIVED_DOCUMENTS_MANDATE_ID].params)]"`;
  - writing `ignore` only with the user's answer.

- [x] **Step 2: Bump the version** to `0.7.0` in the four manifests.

- [x] **Step 3: Verify.** Run: `python -X utf8 -m pytest -q`. Expected: all pass, the prose-names-no-host tests included. Then reinstall the plugin, run `python scripts/check_installed_skills.py <INSTALL_PATH>` and expect it to pass.

- [x] **Step 4: Commit.** Message `feat(acf-setup): declare documents that describe the code; 0.7.0`.

---

After merge, the host trial (spec §5) is Cayenne's own work: it adds the row for its help guide, the anchor heading and the tracking-document closing rule.

### Task 4: Folder excludes and un-escaped labels (spec v4)

**Files:**
- Modify: `plugins/arch-compliance/python/acf/detectors/derived_documents.py`
- Modify: `plugins/arch-compliance/tests/test_derived_documents.py`, `plugins/arch-compliance/tests/test_builtin_detectors.py`, `plugins/arch-compliance/tests/test_diff_cli.py` (every params fixture gains `exclude`)
- Modify: `plugins/arch-compliance/skills/acf-setup/reference.md` (the row and Step 5b item 3), `README.md` (the guard's row names `params.documents` entries' fields if it lists them)

**Interfaces:**
- Consumes: `check_documents(repo_root, params)` from Task 1; `RepoTree.files(include, exclude)`.
- Produces: each `documents` entry requires `exclude`, a list of strings that may be empty, in the `path_matches` dialect; `_Document` gains `exclude`.

- [x] **Step 1: Write the failing tests.** `_params` gains `"exclude": []` in its entry. New tests: `test_label_only_under_excluded_folder_fails` (`exclude: ["vendor/"]`, the label only in `src/vendor/x.py`, one finding); `test_escaped_apostrophe_passes` (the document's text is `Press "Time` + one backslash + `'s up".`; `src/a.py` holds `Time's up`; no finding); `test_escaped_backslash_and_quote` (two backslashes in the document become one; a backslash before `"` becomes `"`, using a label pattern with single-quote delimiters); `test_ignore_matches_unescaped_label`; bad-params cases: `exclude` missing, `exclude` not a list, `exclude` holding a non-string → `DetectorPackError`.
- [x] **Step 2: Run them to see them fail.** Run: `python -X utf8 -m pytest plugins/arch-compliance/tests/test_derived_documents.py -q`. Expected: the new tests fail.
- [x] **Step 3: Implement.** Read `exclude` with `_string_list`; pass it to `tree.files(doc.describes, doc.exclude)`. Un-escape in one left-to-right pass before trimming: a backslash followed by a backslash, `'` or `"` becomes that second character (one `re.sub` whose pattern is a backslash then a class of those three characters). Update every other params fixture so the suite passes.
- [x] **Step 4: Setup prose.** In acf-setup `reference.md`, the row example gains `exclude: ["<dependency folder>/", "<build folder>/", ".git/"]` (names no host), and item 3 asks for the folders to leave out of the walk.
- [x] **Step 5: Verify.** `python -X utf8 -m pytest -q` (one known failure, `test_hooks.py::test_inject_prints_constraint_block`, fails on `origin/main` too); `ruff check` on the guard; the diff gate `--call-site ci --base origin/main` exits 0.
- [x] **Step 6: Commit.** Message `feat(detectors): per-document exclude and un-escaped labels (spec v4)`.
