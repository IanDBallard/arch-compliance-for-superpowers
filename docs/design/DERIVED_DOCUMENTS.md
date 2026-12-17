# Derived Documents: a Built-in Guard, Asked for at Setup, Reconciled After Merge

**Status:** v2, 2026-12-16. Approved by the owner 2026-12-16; revised for the adversarial review.
**Date:** 2026-12-16
**Spec kinds:** `feature`
**Repo:** `IanDBallard/arch-compliance-for-superpowers`, `main` at `1935f35` (release `0.6.0`),
branch `docs/derived-documents`.
**Governing mandates:** `config/architecture/ARCHITECTURE.md` sections `## Fail loud`,
`## Declared, never defaulted`, `## One owner for host paths`, `## One base exception`,
`## Host detectors and call sites`, `## Prose names no host`, `## Declared text decoding`,
`## POSIX paths`, `## Single point of definition`, `## No completeness claims`,
`## Release discipline`, `## Post-merge`.
**No state-machine surface.** The design adds a stateless guard, a setup step and a
housekeeping check; it persists no state field and adds no transition.

---

## 0. Citation convention

Unprefixed paths are this repository at `1935f35`. Paths prefixed `cy:` are the sibling
checkout of Cayenne, the host whose need prompted this design; they illustrate it, and no
plugin prose or runtime message names them (`## Prose names no host`).

## 1. Intent

Some documents in a host repository describe its code to people: an in-app help guide, a
user manual, a screen-by-screen walkthrough. They quote the code's on-screen words ("press
**Apply**"). When a pull request renames or removes one of those words and leaves the
document alone, the document goes stale silently, and nothing in ACF notices.

The prompting case: Cayenne's help guide (`cy:cayenne-web/src/lib/features/help/quickStart.ts`)
is both the in-app Quick Start and the only text its AI Help may answer from, and wrong
answers there came from button names used out of date or out of place.

**Goal.** A host declares, once, each document that describes its code. From then on:
1. every pull request is checked: each label a declared document quotes must still appear
   in the code it describes;
2. `/acf-setup` asks for these documents, so a new host does not have to know the feature
   exists;
3. `post-merge-housekeeping` considers each declared document when a merge changed the code
   it describes, so a *new* control the document should mention is weighed, which a label
   check cannot see.

**Non-goals.** Judging whether a document is accurate or complete (a judge's job, not a
Tier-1 guard's); running a host's own command (a host that wants that writes a host guard);
checking prose that does not quote; any one host's file layout.

**Anti-goal.** A rule that demands a document edit whenever the described code changes. Most
such changes alter no wording; that rule is noise and gets switched off.

## 2. Approaches considered

| Approach | Trade-off | Verdict |
| --- | --- | --- |
| A. A `## Post-merge` declaration naming the document, the code and a host command; housekeeping runs the command | Checks only after merge, when the stale text is already live; runs host commands outside the approval `docs/design/HOST_DETECTOR_LOCAL_APPROVAL.md` built for host code | Rejected |
| B. Each host writes its own host guard (`detector: <path>.py:<callable>`) | Possible today; every host re-derives the same check, and setup cannot offer it | Not the answer for this check; stays open for other needs |
| **C. A built-in guard, `derived_document_labels`, configured by `params`; setup writes its row; housekeeping is pointed at the same row** | One definition, checked at pull-request time, no host code run; limited to quoted labels | **Chosen** |
| D. The host makes stale labels impossible by having the document import the labels the screens render | The strongest fix where the document is code; impossible for Markdown or prose documents, and a per-host refactor ACF cannot perform | Named to hosts in the setup step as the better option where it applies; not ACF's mechanism |

The step 5 check of §3.4 runs after merge, the timing Approach A was rejected for. It is the
part a label check cannot do (judging whether a new control deserves a mention), and it files
an item rather than gating; the pull-request gate stays the label check.

## 3. Design

### 3.1 The guard

A new built-in `guard` detector, id `derived_document_labels`, mandate id
`docs.derived-document-labels`, in a new module
`plugins/arch-compliance/python/acf/detectors/derived_documents.py`. It is registered in
`KNOWN_DETECTORS` (`plugins/arch-compliance/python/acf/detectors/__init__.py:33-57`) with
`DIFF_CALL_SITES`, and modelled on `fail_loud_ratchet` (`:53-55`), the built-in that already
runs only at the diff sites and reads files beyond the changed list. It is wired beside the
ratchet in `acf.cli_check_diff` (`plugins/arch-compliance/python/acf/cli_check_diff.py:221-235`),
and not in the PostToolUse hook.

**It takes no changed-file list.** On each run of the row it checks every declared document
against the working tree, as the ratchet scans its roots. A deleted, renamed or untouched
described file is therefore covered by the same run, and no trigger or diff listing is
needed.

**One function does the check:** `check_documents(repo_root: Path, params) -> list[Finding]`.
The gate calls it and setup (§3.3) calls it.

**Per declared document:**
1. **Files.** The document and its described files are found through `acf.repo.RepoTree`
   (`plugins/arch-compliance/python/acf/repo.py:150`), with `describes` as `include` and every
   declared document's path as `exclude`, so matching uses `acf.repo.path_matches` (`:102`)
   and no other glob dialect (`## One owner for host paths`, `## Single point of definition`).
   Declared documents are left out because a document contains its own quotes: searched, it
   would pass every label.
2. **Labels.** The row's `label_pattern` is applied with `re.finditer` over the document's
   whole text, no flags. Each match's one capture group is a label, after removing
   surrounding whitespace and one trailing `.`, `,`, `;` or `:`. A label equal, after that
   trimming, to an entry of the document's `ignore` is skipped. A label quoted more than once
   is checked once, at its first occurrence.
3. **Search.** A label passes when it occurs, as an exact case-sensitive substring, in the
   text of at least one described file.
4. **Findings.** Each label that passes nowhere is one finding at the document's path and the
   line on which its first match starts, message
   `"<label>" is quoted by this document but appears in none of the files it describes`. An
   `ignore` entry that matches no label in the document is a finding on line 1, so the list
   cannot silently rot.

**Suppression.** `ignore` is the only way to excuse a label, and the row's `exemption_tokens`
is `[]`. ACF's inline exemption works through the gate's line lookup, which holds changed
code files and host-guard findings, so it cannot reach a finding in an untouched or non-code
document; this guard does not use it.

**Failures.** A declared document that does not exist, a `describes` list that matches no
file, or a described file that is not valid UTF-8 raises `AcfInputError`
(`plugins/arch-compliance/python/acf/exceptions.py:5`), which the gate reports as a failure
(`## Fail loud`, `## One base exception`). Files are read with `encoding="utf-8"`
(`## Declared text decoding`); paths are POSIX (`## POSIX paths`). At `precommit` the guard
reads the working tree, as the ratchet does, not the staged content.

### 3.2 The row and its `params`

One row per host, since a built-in mandate id is reserved for its built-in row. Every
`params` field is required, with no default (`## Declared, never defaulted`).

```yaml
- id: docs.derived-document-labels
  title: Documents that describe the code quote labels that still exist
  severity: WARN            # the host's choice
  detection: guard
  detector: derived_document_labels
  languages: none
  call_sites: [ci, precommit]
  exemption_tokens: []
  status: enforced
  arch_anchor: "## Documents that describe the code"
  params:
    label_pattern: '"([^"\n]{1,60})"'
    documents:
      - path: cayenne-web/src/lib/features/help/quickStart.ts
        describes: ["cayenne-web/src/**/*.svelte", "cayenne-web/src/**/*.ts"]
        ignore: ["Added to Christmas holiday 2026 · 3 recipes"]
```

`label_pattern` must compile and hold exactly one capture group; `documents` is a non-empty
list; each entry has `path`, a non-empty `describes`, and `ignore` (which may be empty).

**Validation is new.** `Mandate.params` exists (`plugins/arch-compliance/python/acf/registry.py:89`)
and loading checks only that it holds JSON values (`:103-112`). `BuiltinDetector` (`:42-44`)
gains an optional `params_validator`, called from `_check_builtin` (`:243`), the existing
per-built-in load check, for an active row of that detector; other built-ins leave it unset.
`acf-check-diff`, which loads through `load_gate_registry`, therefore refuses a bad row before
any check runs. Loaders that pass no detector table do not validate params, and none of them
runs this guard.

### 3.3 `/acf-setup`

A new step after Step 5 (merging the mandate files), "Documents that describe the code":
1. Ask the user which documents, if any, describe the code to people and quote its on-screen
   words. With none, write nothing and record `derived documents: none declared`.
2. Say that where a document is itself code, importing the labels the screens render makes a
   stale label impossible, and is better than this check where it is practical.
3. For each document, record its path and the globs of the code it describes, and agree the
   label pattern from how the document quotes.
4. Write the row, add `## Documents that describe the code` to the host's ARCHITECTURE.md as a
   whole line (the row's `arch_anchor`), and add the `## Post-merge` bullet of §3.4.
5. Run `check_documents` once, through a short Python snippet (as `acf-mandate` runs package
   helpers), and show the user every finding: each is a stale label to fix in the document or
   a label the code composes at run time, for `ignore`. Write `ignore` only with the user's
   answer.

The step's prose names no host.

### 3.4 `post-merge-housekeeping`

Housekeeping keeps its rule that a declaration is a bold-labelled bullet in `## Post-merge`
(`plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:30`). The host declares:

- **Derived documents:** the `docs.derived-document-labels` row of `mandates.yml`.

The bullet points to the row and holds no list of its own, so the documents have one home.
Housekeeping reads them from the row through `acf.detectors.load_gate_registry` and matches
paths with `acf.repo.path_matches`; it does not parse the YAML or match globs by eye.

Step 5 (tracking-doc reconciliation, `SKILL.md:292`) already sweeps for documents a merge may
have left stale. The declared documents join that sweep as named targets: when the merged pull
request changed a described file and not the document, read its diff for user-facing controls
or words it added; any the document should mention and does not is filed through step 6. The
diff is the merge commit against its first parent for a squash or merge commit, and the pull
request's own commits for a rebase merge. With the bullet absent, step 5 records
`derived documents: not declared in ## Post-merge, skipped`, the form the skill already uses
for an absent declaration (`SKILL.md:24`).

`SKILL.md`'s list of declarations (`:18-22`) gains "derived documents", and the host
declarations table in `plugins/arch-compliance/skills/post-merge-housekeeping/reference.md`
gains the row "Documents that describe the code | **derived documents** bullet, pointing to
the mandate row | step 5".

### 3.5 Tests

- The guard: a label present; absent; present only in an undescribed file; present only in
  the document (fails); present only in a deleted file (fails); trimmed of trailing
  punctuation; ignored; quoted twice (one finding); an unused `ignore` entry; a missing
  document, a `describes` list matching nothing and an undecodable file, each raising
  `AcfInputError`.
- Registry loading refuses each missing or ill-typed `params` field, and a pattern with zero
  or two groups.
- `acf.cli_check_diff` reports the guard's finding at `--call-site ci` and at `precommit`; the
  PostToolUse hook does not run it.
- `test_ratchet_runs_at_diff_sites_and_every_other_detector_at_tier1`
  (`plugins/arch-compliance/tests/test_builtin_detectors.py:33`) changes to check that the
  diff-only built-ins are the ratchet and this guard; a fixture that builds a row for each
  known detector gives this one valid `params`.
- `plugin.gate-prose-names-no-host` keeps covering `post-merge-housekeeping`.

### 3.6 Doctrine and release

In `config/architecture/ARCHITECTURE.md`, `## Host detectors and call sites` changes the
sentence "`fail_loud_ratchet` runs at `ci` and `precommit` only; every other built-in runs at
every Tier-1 site" to name both diff-only built-ins, and records the params validator. The
plugin version goes to `0.7.0` in the four manifests (`## Release discipline`). The README's
built-in detector list gains the guard.

## 4. Shape fit

The guard is a built-in `guard` row shaped like `fail_loud_ratchet`: registered at the diff
sites, wired beside it in the diff gate, reading files through `RepoTree`. Two things are new:
a load-time params validator on `BuiltinDetector`, and a `## Post-merge` declaration whose
value is a pointer to a mandate row. Housekeeping's step 5 sweep gains named targets rather
than a parallel check.

## 5. Definition of done

- The guard, its registration, its wiring and its validator, with §3.5's tests, pass on
  Windows and Linux CI.
- `/acf-setup` has the new step; `post-merge-housekeeping` step 5, its declaration list and its
  reference table carry the derived documents.
- Doctrine, README and version updated; `check_installed_skills.py` passes after reinstall.
- A host trial: Cayenne adds the row for its help guide, and the guard runs in its CI.

## 6. Risks

| Risk | Mitigation |
| --- | --- |
| Many labels on first run (composed text, examples) | Setup's one-off run and the user-approved `ignore` list; the unused-ignore finding keeps it honest |
| A label matches by chance inside unrelated code text | Accepted: such a stale label is missed |
| A label the code composes at run time is reported as stale | Listed in `ignore` at setup or when it appears |
| Large `describes` trees slow the diff gate | Read only at the diff sites, never in the hook |
| A host quotes with marks other than `"` | `label_pattern` is the host's own |

## 7. Left to the builder

The validator's error wording; the setup step's wording; how `check_documents` caches file
text within one run.
