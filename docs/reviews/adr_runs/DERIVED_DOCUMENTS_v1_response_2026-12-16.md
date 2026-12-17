# Author Response — `docs/design/DERIVED_DOCUMENTS.md` (v1 → v2)

**Blocked run:** `docs/reviews/adr_runs/DERIVED_DOCUMENTS_v1_2026-12-16.md` (`b4f85ed99ffc0de0208b0bd8ff0dd68f2adbe275`)
**Spec:** `docs/design/DERIVED_DOCUMENTS.md`
**Date:** 2026-12-16
**Revision class:** mechanism (the guard's input, its suppression and its housekeeping declaration change).

## Blocking reason resolutions

### `C8` (premise, REFUTED), and the three deletion findings ([refuter], [compliance], [hardening])

- **Class:** Mechanism.
- **Finding:** the gate's changed-file list is `git diff --name-only --diff-filter=ACMR`: no deletions, only a rename's new side, and `_scan_changed` skips paths not on disk. The v1 trigger on a deleted described file could not fire.
- **Resolution:** v2 removes the trigger. The guard takes no changed-file list; on every run of the row it checks every declared document against the working tree, as `fail_loud_ratchet` scans its roots. A deleted described file simply is not in the search set, so its labels fail. No second diff lister is added.
- **Verification command and output:**

```bash
sed -n 109p plugins/arch-compliance/python/acf/diff.py
sed -n 225,229p plugins/arch-compliance/python/acf/cli_check_diff.py
grep -n "takes no changed-file list\|no trigger or diff listing\|present only in a deleted file" docs/design/DERIVED_DOCUMENTS.md
```

```text
    out = _git(repo, "diff", *_diff_args(mode, base), "--name-only", "--diff-filter=ACMR")
            scan_ratchet(
                repo,
                baseline_path=str(baseline),
                roots=list(params["roots"]) if params.get("roots") else None,
                exclude_globs=(
77:**It takes no changed-file list.** On each run of the row it checks every declared document
79:described file is therefore covered by the same run, and no trigger or diff listing is
198:  the document (fails); present only in a deleted file (fails); trimmed of trailing
```

The ratchet is called with `repo` and its own roots, not `changed`: the precedent v2 follows.

### `C9` (premise, REFUTED) and `C26` (implementability, REFUTED)

- **Class:** Mechanism.
- **Finding:** inline exemption tokens are read through `file_lines`, which the gate fills only for changed code files and host-guard findings; a built-in guard's document is never there, and `token_exempted` needs `#` or `//`.
- **Resolution:** v2 drops inline exemption for this guard. The row declares `exemption_tokens: []`; the per-document `ignore` list is the one way to excuse a label. No change to `file_lines` is made.
- **Verification command and output:**

```bash
sed -n 41,45p plugins/arch-compliance/python/acf/enforcement.py
grep -n "exemption_tokens" docs/design/DERIVED_DOCUMENTS.md
```

```text
    def _lookup(posix: str, line: int) -> str:
        lines = file_lines.get(posix)
        if not lines or not (0 < line <= len(lines)):
            return ""
        return lines[line - 1]
105:**Suppression.** `ignore` is the only way to excuse a label, and the row's `exemption_tokens`
130:  exemption_tokens: []
```

### `C13` (mandate, REFUTED)

- **Class:** Mechanism.
- **Finding:** housekeeping reads declarations only as bold-labelled bullets in `## Post-merge` and records an absent one in a fixed form; v1 put the declaration in the mandate row and added a fourth record form.
- **Resolution:** v2 keeps the rule. The host declares a `## Post-merge` bullet, **Derived documents:**, whose value points to the mandate row (the bullet holds no list, so the documents keep one home). An absent bullet is recorded in the existing form `<declaration>: not declared in ## Post-merge, skipped`. SKILL.md's declaration list and reference.md's table gain the entry; no new record form and no new built-in meaning for an absence.
- **Verification command and output:**

```bash
sed -n 24p plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md
sed -n 30p plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md
grep -n "Derived documents:\*\*\|not declared in ## Post-merge, skipped" docs/design/DERIVED_DOCUMENTS.md
```

```text
`<declaration>: not declared in ## Post-merge, skipped`,
Each concern has one owner. A declaration is a bold-labelled bullet in `## Post-merge`;
175:- **Derived documents:** the `docs.derived-document-labels` row of `mandates.yml`.
187:`derived documents: not declared in ## Post-merge, skipped`, the form the skill already uses
```

### `C16` (shape_fit, REFUTED)

- **Class:** Mechanism + precision.
- **Finding:** `build_artifacts` was the wrong model (it defaults params and reads only the changed list); `fail_loud_ratchet` is the nearest shape; the diff input forked; "no new declaration form" was false.
- **Resolution:** v2 models the guard on `fail_loud_ratchet` (diff sites only, reads files beyond the changed list, wired beside it). The diff input no longer forks (see C8). §4 now names the two new things outright: the load-time params validator on `BuiltinDetector`, called from `_check_builtin`, and a `## Post-merge` declaration whose value points to a mandate row. Glob matching is pinned to `RepoTree` and `path_matches`; the ratchet-only test is named in §3.5.
- **Verification command and output:**

```bash
sed -n 42,44p plugins/arch-compliance/python/acf/registry.py
sed -n 53,55p plugins/arch-compliance/python/acf/detectors/__init__.py
grep -n "modelled on\|Two things are new" docs/design/DERIVED_DOCUMENTS.md
```

```text
class BuiltinDetector:
    mandate_id: str
    call_sites: frozenset[str]
        FAIL_LOUD_RATCHET_DETECTOR_ID: BuiltinDetector(
            FAIL_LOUD_RATCHET_MANDATE_ID, DIFF_CALL_SITES
        ),
72:`DIFF_CALL_SITES`, and modelled on `fail_loud_ratchet` (`:53-55`), the built-in that already
223:sites, wired beside it in the diff gate, reading files through `RepoTree`. Two things are new:
```

## Additional v1 findings absorbed in v2

- Example row missing `languages`, `exemption_tokens`, `arch_anchor` (three reviewers): v2's row carries all three; setup writes the anchor heading.
- Glob dialect (sweeper, compliance): pinned to `acf.repo.RepoTree` / `path_matches`, in the guard and in housekeeping.
- Exception type (compliance): `AcfInputError` for a missing document, an empty `describes` match and an undecodable file.
- Precommit content (compliance): the guard reads the working tree, as the ratchet does.
- Rebase merges (hardening): step 5's range covers squash, merge and rebase merges.
- Post-merge timing (hardening): §2 says why the step 5 check runs after merge.
- Rung 1 (hardening): Approach D, and setup step 3.3 item 2, name importing labels as the better fix where the document is code.
- `test_builtin_detectors.py:33` and the per-detector fixture (sweeper): named in §3.5.
- Doctrine sentence at `ARCHITECTURE.md:177` (sweeper): §3.6 changes it.
- `check_documents` signature (sweeper C18): it needs no changed-file list now; the gate and setup call the same function with the same inputs, and no suppression lives outside it.

## Sentence-type sweep

Swept the whole v2 spec for the seven types.

| # | Hits | Disposition |
| --- | --- | --- |
| T1 population claim | §3.2 "Loaders that pass no detector table … none of them runs this guard" | Stands: the hardening reviewer listed them (`hooks/inject_constraints.py:104`, `cli_check_llm.py:54`, the review skill); none calls `cli_check_diff`'s scan. |
| T2 aggregate count | none | — |
| T3 universal quantifier | §3.1 "`ignore` is the only way to excuse a label"; §3.1 "every declared document" | Stand: both are rules the design sets, not claims about code. v1's "the list the gate already hands every built-in guard" is gone. Risk row "the guard can never invent" is gone (replaced by the composed-label row). |
| T4 prose-only tool measurement | none; v1's "too slow for the hook" now reads "Read only at the diff sites" with no speed claim | — |
| T5 named hook without receipt | `_check_builtin` (`registry.py:243`), `RepoTree.files` (`repo.py:150`), `path_matches` (`repo.py:102`), `AcfInputError` (`exceptions.py:5`), `load_gate_registry` | Each cited with its line; `load_gate_registry` is at `detectors/__init__.py:59`. |
| T6 mandate attribution | `SKILL.md:30` and `:24` quoted above | Quoted in this record. |
| T7 completeness by recipe | none | — |
