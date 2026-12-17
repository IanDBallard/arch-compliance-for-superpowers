# Author Response — `docs/design/DERIVED_DOCUMENTS.md` (v2 → v3)

**Blocked run:** `docs/reviews/adr_runs/DERIVED_DOCUMENTS_v2_2026-12-16.md` (`1859804723090f676757f6e04e8277ca35457816`)
**Spec:** `docs/design/DERIVED_DOCUMENTS.md`
**Date:** 2026-12-16
**Revision class:** mechanism (params checking moves from load time to run time; the after-merge declaration becomes a tracking document's closing rule).

## Blocking reason resolutions

### `C4` (premise, REFUTED)

- **Class:** Mechanism.
- **Finding:** "no per-detector params check exists today" is false: `forbid_facade_sink` and `fsm_transition_guard` check their params when they run, raising `DetectorPackError`; a load-time validator would be a second mechanism.
- **Resolution:** v3 drops the load-time `params_validator`. `check_documents` checks its params when it runs and raises `DetectorPackError`, as `forbid_facade_sink` does. This also removes the PostToolUse-hook effect two reviewers raised, since the hook never runs the guard.
- **Verification command and output:**

```bash
sed -n 44,48p plugins/arch-compliance/python/acf/detectors/facade_sinks.py
grep -n "Params are checked when the guard runs\|No load-time params check" docs/design/DERIVED_DOCUMENTS.md
grep -nE "params_validator|_check_builtin" docs/design/DERIVED_DOCUMENTS.md
```

```text
    pattern = (target_literal_re or "").strip()
    if not pattern:
        raise DetectorPackError(
            "forbid_facade_sink requires params.target_literal_re "
            "(regex matching the protected filename/path fragment)"
88:**Params are checked when the guard runs**, as `forbid_facade_sink` checks its
93:`describes` and `ignore`. No load-time params check is added.
```

The third grep prints nothing.

### `C17` (shape_fit, REFUTED)

- **Class:** Mechanism + precision.
- **Finding:** the ratchet lists files with `rglob` and `fnmatch`, not `RepoTree.files`; it is the model for registration and wiring only; the validator was a further new element.
- **Resolution:** §3.1 and §4 now name a model per part: registration and wiring as the ratchet; file listing as `acf.doctor.coverage` (`RepoTree.files`); params checked at run time as `forbid_facade_sink`; the after-merge check as a closing rule. The new elements are the guard and the setup step. Declared documents are removed by literal key comparison, not as exclude globs.
- **Verification command and output:**

```bash
sed -n 77p plugins/arch-compliance/python/acf/doctor/coverage.py
sed -n 66,68p plugins/arch-compliance/python/acf/detectors/fail_loud_ratchet.py
grep -n "as \`acf.doctor.coverage\`\|The new elements are" docs/design/DERIVED_DOCUMENTS.md
```

```text
    for path in RepoTree(repo).files(_SOURCE_INCLUDES, excludes):
        for path in search.rglob("*.py"):
            rel = tree.key(path)
            if any(fnmatch.fnmatch(rel, g) for g in excludes):
97:   (`plugins/arch-compliance/python/acf/repo.py:150`), as `acf.doctor.coverage` lists source
222:`fail_loud_ratchet`; file listing through `RepoTree.files`, as `acf.doctor.coverage` does;
224:a tracking document's closing rule. The new elements are the guard and the setup step.
```

### `C19` (shape_fit, REFUTED)

- **Class:** Mechanism.
- **Finding:** "which documents step 5 reconciles beyond its Markdown grep" is owned by the tracking documents bullet with a per-document closing rule; a separate derived documents bullet is a second owner.
- **Resolution:** v3 drops the derived documents bullet and every housekeeping skill change. A derived document is a tracking document; setup writes its closing rule, which points to the mandate row and says how to find the range (asking when it cannot be found).
- **Verification command and output:**

```bash
sed -n 14p plugins/arch-compliance/skills/post-merge-housekeeping/reference.md
sed -n 306,307p plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md
grep -n "A derived document is declared there" docs/design/DERIVED_DOCUMENTS.md
grep -n "Derived documents:\*\*" docs/design/DERIVED_DOCUMENTS.md
```

```text
| Which documents step 5 reconciles beyond its Markdown grep, and how items in them are closed | **tracking documents** bullet, refined with a **closing rule** per document | step 5 |
Where a tracking document declares a closing rule, apply it to that document. Take
step 2.2's carry facts into account. With no tracking documents declared, record
182:`reference.md:14`). A derived document is declared there, so the skill gains no declaration
```

The fourth grep prints nothing.

## Additional v2 findings absorbed in v3

- Document paths as exclude globs (two reviewers): removed by literal key comparison; a test pins a root `GUIDE.md` not removing `docs/GUIDE.md`.
- Whole-tree walk and build output (two reviewers): two risk rows; setup asks for source folders.
- Undecodable declared document: now `AcfInputError` too.
- "Loaders that pass no detector table" (no-completeness): sentence removed with the validator.
- Exemption as a decision, not a necessity: §3.1 says so.
- PR-time `acf-check-llm` alternative: §2 says why not.
- Rebase-merge range: the closing rule finds it from step 1's record or asks.

## Sentence-type sweep

| # | Hits | Disposition |
| --- | --- | --- |
| T1 population claim | none; the loader sentence is gone | — |
| T2 aggregate count | none | — |
| T3 universal quantifier | "`ignore` is the only way to excuse a label"; "every declared document" | Rules the design sets, not claims about code. |
| T4 prose-only tool measurement | none | — |
| T5 named hook without receipt | `facade_sinks.py:44-55`, `exceptions.py:29`, `coverage.py:77`, `repo.py:150`, `:102`, `cli_check_diff.py:114`, `:221-235`, `cli_check_llm.py:54-66`, `SKILL.md:294-309`, `reference.md:14` | Each cited with its line. |
| T6 mandate attribution | `reference.md:14` and `SKILL.md:306-307` quoted above | Quoted. |
| T7 completeness by recipe | none | — |
