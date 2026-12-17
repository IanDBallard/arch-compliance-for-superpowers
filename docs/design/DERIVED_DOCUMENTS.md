# Derived Documents: a Built-in Guard, Asked for at Setup, Reconciled After Merge

**Status:** v1, 2026-12-16. Approved by the owner 2026-12-16; awaiting the adversarial review.
**Date:** 2026-12-16
**Spec kinds:** `feature`
**Repo:** `IanDBallard/arch-compliance-for-superpowers`, `main` at `1935f35` (release `0.6.0`),
branch `docs/derived-documents`.
**Governing mandates:** `config/architecture/ARCHITECTURE.md` sections `## Fail loud`,
`## Declared, never defaulted`, `## Host detectors and call sites`, `## Prose names no host`,
`## Declared text decoding`, `## POSIX paths`, `## Single point of definition`,
`## Release discipline`, `## Post-merge`.
**No state-machine surface.** The design adds a stateless guard, a setup step and a
housekeeping check; it persists no state field and adds no transition.

---

## 0. Citation convention

Unprefixed paths are this repository at `1935f35`. Paths prefixed `cy:` are the sibling
checkout of Cayenne, the host whose need prompted this design; they illustrate it and no
plugin prose or runtime message names them (`## Prose names no host`).

## 1. Intent

Some documents in a host repository describe its code to people: an in-app help guide, a
user manual, a screen-by-screen walkthrough. They quote the code's on-screen words ("press
**Apply**"). When a pull request renames or removes one of those words and leaves the
document alone, the document goes stale silently, and nothing in ACF notices.

The prompting case: Cayenne's help guide (`cy:cayenne-web/src/lib/features/help/quickStart.ts`)
is both the in-app Quick Start and the only text its AI Help may answer from. Its answer
test showed that wrong answers come from button names used out of place or out of date.
No check ties the guide to the screens it describes.

**Goal.** A host declares, once, each document that describes its code. From then on:
1. every pull request that touches the document or the code it describes is checked: each
   label the document quotes must still appear in that code;
2. `/acf-setup` asks for these documents, so a new host does not have to know the feature
   exists;
3. `post-merge-housekeeping` reports a merge that changed described code without touching
   its document, so a *new* control the document should mention is considered, which a
   label check cannot see.

**Non-goals.** Judging whether a document is accurate or complete (an LLM's job, not a
Tier-1 guard's); running a host's own command (a host that wants that writes a host guard,
which `## Host detectors and call sites` already provides); checking prose that does not
quote; any one host's file layout.

**Anti-goal.** A rule that fires on every change to the described code. Most such changes
alter no wording; a check that demands a document edit each time is noise and gets
switched off.

## 2. Approaches considered

| Approach | Trade-off | Verdict |
| --- | --- | --- |
| A. A new `## Post-merge` declaration naming the document, the code and a host command; housekeeping runs the command | Checks only after merge, when the stale text is already live; runs host commands outside the approval that `docs/design/HOST_DETECTOR_LOCAL_APPROVAL.md` built for host code | Rejected |
| B. Each host writes its own host guard (`detector: <path>.py:<callable>`) | Already possible today; but every host re-derives the same check, and setup cannot offer it | Rejected as the only answer; remains open to hosts with other needs |
| **C. A built-in guard, `derived_document_labels`, configured by `params`; setup writes its row; housekeeping reads the same row** | One definition, checked at pull-request time, no host code run; limited to quoted labels | **Chosen** |

## 3. Design

### 3.1 The guard

A new built-in `guard` detector, id `derived_document_labels`, mandate id
`docs.derived-document-labels`, in a new module
`plugins/arch-compliance/python/acf/detectors/derived_documents.py`, registered in
`KNOWN_DETECTORS` (`plugins/arch-compliance/python/acf/detectors/__init__.py:33-57`) with
`DIFF_CALL_SITES`, as `fail_loud_ratchet` is (`:53-55`). It does not run in the PostToolUse
hook: it reads every described file, which is too slow for every edit.

It is wired where the other built-in guards are, in `acf.cli_check_diff` beside
`scan_build_artifact_paths` (`plugins/arch-compliance/python/acf/cli_check_diff.py:219`),
with an args helper in the pattern of `build_artifact_args`
(`plugins/arch-compliance/python/acf/detectors/build_artifacts.py:15-18`).

**Behaviour, per declared document:**
1. **Changed files.** The guard takes the changed-file list the gate already hands every
   built-in guard at that call site (`--base` range at `ci`, the staged or worktree diff at
   `precommit`), deletions and both sides of a rename included.
2. **Trigger.** The document is checked when that list includes the document itself or any
   path matching one of its `describes` globs. A deleted described file triggers too: that
   is the commonest way a label goes stale.
3. **Labels.** The row's `label_pattern` is applied with `re.finditer` over the document's
   whole text, no flags. Each match's one capture group is a label, after removing
   surrounding whitespace and one trailing `.`, `,`, `;` or `:`. A label equal, after that
   trimming, to an entry of the document's `ignore` is skipped. A label quoted more than
   once is checked once, at its first occurrence.
4. **Search set.** The files on disk in the working tree that are tracked by git or are in
   the changed-file list, that match a `describes` glob, and that are not themselves a
   declared document. Declared documents are left out because a document always contains
   its own quotes: searched, it would pass every label.
5. **Search.** A label passes when it occurs, as an exact case-sensitive substring, in the
   text of at least one file in the search set.
6. **Finding.** Each label that passes nowhere is one finding at the document's path and the
   line on which its first match starts, message
   `"<label>" is quoted by this document but appears in none of the files it describes`.
   On a triggered document, an `ignore` entry that matches no label is also a finding, on
   line 1, so the list cannot silently rot.

Findings go through the registry as every guard's do: the row's `status` and `severity`
apply, and the row's `exemption_tokens` on a quote's line suppress that finding. `ignore`
is the per-label escape that needs no marker in the document.

Files are read with `encoding="utf-8"` (`## Declared text decoding`); paths are POSIX
(`## POSIX paths`). On every run of the row, triggered or not, a declared document that does
not exist, or a `describes` glob that matches no file, fails the gate loud (`## Fail loud`):
a broken declaration is reported the day it breaks, not on the next pull request that
happens to touch it.

The module also exposes `check_documents(repo_root, params) -> list[Finding]`, which checks
every declared document without a trigger. The gate's path and setup's one-off run (§3.3)
both call it, so there is one implementation of the check.

### 3.2 The row and its `params`

One row per host, since a built-in mandate id is reserved for its built-in row
(`## Host detectors and call sites`). Every field below is required, with no default
(`## Declared, never defaulted`); a missing or ill-typed field fails registry loading.
`params` already exists on `Mandate` (`plugins/arch-compliance/python/acf/registry.py:89`),
where loading checks only that it holds JSON values (`:103-112`). This guard's shape is new
work: it is checked when the registry loads, so a bad row fails before any gate runs, unlike
`fsm_guard_args`, which substitutes `""` for a missing key
(`plugins/arch-compliance/python/acf/detectors/fsm_guard.py:18-23`). The place for it is the
built-in detector record, `BuiltinDetector` (`plugins/arch-compliance/python/acf/registry.py:42-44`),
which gains an optional params validator that registry loading calls for an active row of
that detector. Other built-ins leave it unset and behave as today.

```yaml
- id: docs.derived-document-labels
  title: Documents that describe the code quote labels that still exist
  severity: WARN            # the host's choice
  detection: guard
  detector: derived_document_labels
  call_sites: [ci, precommit]
  status: enforced
  params:
    label_pattern: '"([^"\n]{1,60})"'
    documents:
      - path: cayenne-web/src/lib/features/help/quickStart.ts
        describes: ["cayenne-web/src/**/*.svelte", "cayenne-web/src/**/*.ts"]
        ignore: ["Added to Christmas holiday 2026 · 3 recipes"]
```

`label_pattern` must compile and hold exactly one capture group. `documents` is a non-empty
list; `ignore` may be empty.

### 3.3 `/acf-setup`

A new step after Step 5 (merging the mandate files), "Documents that describe the code":
ask the user which documents, if any, describe the code to people and quote its on-screen
words. For each, record its path and the globs of the code it describes, and agree the
label pattern from how the document quotes. Write the row, run `check_documents` once
(a short Python snippet in the step, as the gate skills call package helpers), and show the
user every finding: each is either a stale label to fix in the
document or a label the code composes at run time, to go in `ignore`. Write `ignore` only
with the user's answer. A user with no such documents writes no row, and the step records
`derived documents: none declared`.

The step's prose names no host (`## Prose names no host`).

### 3.4 `post-merge-housekeeping`

Step 5 (tracking-doc reconciliation,
`plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:292`) gains one check, read
from the same row, so the declaration has one home (`## Single point of definition`):

- For each document in an active `docs.derived-document-labels` row: if the merge changed a
  file its `describes` globs match and did not change the document, read the merge's diff
  (the merged pull request's range, which for a squash merge is the merge commit against its
  first parent)
  for user-facing controls or words it *added*. If any is one the document should mention
  and does not, file it through the tracking target (step 6's filing rule); otherwise
  record `derived document <path>: described code changed, nothing to add`. Filing follows
  step 6 exactly, including its record when no tracking target is declared.
- With no such row, record `derived documents: no docs.derived-document-labels row, skipped`.

The host declarations table in
`plugins/arch-compliance/skills/post-merge-housekeeping/reference.md` gains a row: concern
"Documents that describe the code"; declaration "the `docs.derived-document-labels` mandate
row, not `## Post-merge`"; read by step 5.

### 3.5 Tests

- The guard: a label present, absent, present only in an undescribed file, present only in
  the document itself (fails), trimmed of trailing punctuation, ignored, quoted twice
  (one finding); an unused `ignore` entry; the trigger skipping an unrelated change and
  firing on a deleted described file; a glob matching nothing and a missing document, each
  failing an untriggered run; a pattern with zero or two groups; an exemption token on a
  quote's line.
- Registry loading refuses each missing `params` field.
- `acf.cli_check_diff` reports the guard's finding at `--call-site ci` and runs nothing at
  the hook.
- `plugin.gate-prose-names-no-host` keeps covering `post-merge-housekeeping`.

### 3.6 Doctrine and release

`config/architecture/ARCHITECTURE.md` `## Host detectors and call sites` lists the new
built-in and its sites. The plugin version goes to `0.7.0` in the four manifests
(`## Release discipline`). The README's built-in detector list gains the guard.

## 4. Shape fit

The guard is a built-in `guard` row like `ops.no-build-artifacts`: same registry, same
`params`, same diff gate, so no new gate, file or declaration form is added. Housekeeping
reads a mandate row rather than a new `## Post-merge` bullet because the document list
already lives in that row; a second copy in `## Post-merge` would drift from it.

## 5. Definition of done

- The guard, its registration and its wiring, with the tests in §3.5, pass on Windows and
  Linux CI.
- `/acf-setup` asks for derived documents and writes the row.
- `post-merge-housekeeping` step 5 and its reference table carry the check.
- Doctrine, README and version updated; `check_installed_skills.py` passes after reinstall.
- A host trial: Cayenne adds the row for its help guide and the guard runs clean in its CI.

## 6. Risks

| Risk | Mitigation |
| --- | --- |
| Many labels on first run (composed text, examples) | Setup's one-off run and the user-approved `ignore` list; the unused-ignore finding keeps it honest |
| A label matches by chance inside unrelated code text | Accepted: the guard can miss a stale label, never invent one |
| Large `describes` trees slow the diff gate | Read only when triggered; not run in the hook |
| A host quotes with marks other than `"` | `label_pattern` is the host's own |

## 7. Left to the builder

Glob matching over tracked files (`git ls-files` or the existing repo-tree helper); the
exact args-helper shape; the setup step's wording.
