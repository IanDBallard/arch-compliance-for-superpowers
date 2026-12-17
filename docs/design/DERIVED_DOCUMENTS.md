# Derived Documents: a Built-in Guard, Asked for at Setup, Reconciled After Merge

**Status:** v4, 2026-12-16. v3 was cleared by the owner 2026-12-16; v4 adds the per-document
`exclude` list and label un-escaping on the owner's ruling of 2026-12-16, after a trial run on the
first host.
**Adversarial review:** v3 — 2026-12-16, owner cleared after the v2 full run (BLOCKED), decision `DERIVED_DOCUMENTS_v3_decision_2026-12-16.md` (repo @ 582fb23)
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
   check cannot see. It does so through the tracking documents declaration it already reads.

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
| **C. A built-in guard, `derived_document_labels`, configured by `params`; setup writes its row and a tracking-document closing rule that points to it** | One definition, checked at pull-request time, no host code run; limited to quoted labels | **Chosen** |
| D. The host makes stale labels impossible by having the document import the labels the screens render | The strongest fix where the document is code; impossible for Markdown or prose documents, and a per-host refactor ACF cannot perform | Named to hosts in the setup step as the better option where it applies; not ACF's mechanism |

The step 5 check of §3.4 runs after merge, the timing Approach A was rejected for. It is the
part a label check cannot do (judging whether a new control deserves a mention), and it files
an item rather than gating; the pull-request gate stays the label check. Doing that judgement
at pull-request time through `acf-check-llm` would mean giving the judge the unchanged
document as well as the diff (`plugins/arch-compliance/python/acf/cli_check_llm.py:54-66`), a
change to that tool this design does not make.

## 3. Design

### 3.1 The guard

A new built-in `guard` detector, id `derived_document_labels`, mandate id
`docs.derived-document-labels`, in a new module
`plugins/arch-compliance/python/acf/detectors/derived_documents.py`. It is registered in
`KNOWN_DETECTORS` (`plugins/arch-compliance/python/acf/detectors/__init__.py:33-57`) with
`DIFF_CALL_SITES`, as `fail_loud_ratchet` is (`:53-55`), and wired beside the ratchet's loop
in `acf.cli_check_diff` (`plugins/arch-compliance/python/acf/cli_check_diff.py:221-235`), which
calls the ratchet with the repository root and its row's params, not the changed list. It is
not run in the PostToolUse hook.

**It takes no changed-file list.** On each run of the row it checks every declared document
against the working tree, as the ratchet scans its roots. A deleted, renamed or untouched
described file is therefore covered by the same run, and no trigger or diff listing is
needed.

**One function does the check:** `check_documents(repo_root: Path, params) -> list[Finding]`.
The gate calls it and setup (§3.3) calls it.

**Params are checked when the guard runs**, as `forbid_facade_sink` checks its
`target_literal_re` (`plugins/arch-compliance/python/acf/detectors/facade_sinks.py:44-55`):
`check_documents` raises `DetectorPackError` (`plugins/arch-compliance/python/acf/exceptions.py:29`)
for a missing or ill-typed field, a `label_pattern` that does not compile or does not hold
exactly one capture group, an empty `documents`, or an entry without `path`, a non-empty
`describes`, `exclude` and `ignore`. No load-time params check is added.

**Per declared document:**
1. **Files.** The described files are `RepoTree(repo).files(describes, exclude)`
   (`plugins/arch-compliance/python/acf/repo.py:150`), as `acf.doctor.coverage` lists source
   files (`plugins/arch-compliance/python/acf/doctor/coverage.py:77`), so globs match through
   `acf.repo.path_matches` (`:102`) and no other dialect (`## One owner for host paths`,
   `## Single point of definition`). `exclude` holds the same dialect; a directory pattern
   (`node_modules/`) is pruned from the walk, so a host keeps large folders out of every run.
   Each declared document's path is then removed from that
   list by comparing it with the file's key as a literal string, not as a glob. Declared
   documents are left out because a document contains its own quotes: searched, it would pass
   every label.
2. **Labels.** The row's `label_pattern` is applied with `re.finditer` over the document's
   whole text, no flags. Each match's one capture group is a label, after replacing each
   escaped `\\`, `\'` or `\"` by the character it escapes, in one left-to-right pass (a
   document that is source code writes `Time\'s up` for the label `Time's up`), then removing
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
is `[]`. This is a choice: ACF's inline exemption works through the gate's line lookup, which
today holds changed code files and host-guard findings, so it would reach a document only if
the guard also loaded its lines; one declared list per document is simpler to review.

**Failures.** A declared document that does not exist, a `describes` list that matches no
file, or a declared document or described file that is not valid UTF-8 raises `AcfInputError`
(`plugins/arch-compliance/python/acf/exceptions.py:5`). The gate reports it, and a params
`DetectorPackError`, as a failure, exit 1 (`cli_check_diff.py:114`; `## Fail loud`,
`## One base exception`). Files are read with `encoding="utf-8"`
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
        exclude: ["node_modules/", ".git/"]
        ignore: ["Added to Christmas holiday 2026 · 3 recipes"]
```

`label_pattern` must compile and hold exactly one capture group; `documents` is a non-empty
list; each entry has `path`, a non-empty `describes`, and `exclude` and `ignore` (each of
which may be empty). The
guard checks them when it runs (§3.1).

### 3.3 `/acf-setup`

A new step after Step 5 (merging the mandate files), "Documents that describe the code":
1. Ask the user which documents, if any, describe the code to people and quote its on-screen
   words. With none, write nothing and record `derived documents: none declared`.
2. Say that where a document is itself code, importing the labels the screens render makes a
   stale label impossible, and is better than this check where it is practical.
3. For each document, record its path, the globs of the code it describes and the folders to
   leave out of the walk (dependency, build and version-control folders), and agree the label
   pattern from how the document quotes.
4. Write the row, add `## Documents that describe the code` to the host's ARCHITECTURE.md as a
   whole line (the row's `arch_anchor`), and list each document under the host's tracking
   documents bullet in `## Post-merge` with the closing rule of §3.4.
5. Run `check_documents` once, through a short Python snippet (as `acf-mandate` runs package
   helpers), and show the user every finding: each is a stale label to fix in the document or
   a label the code composes at run time, for `ignore`. Write `ignore` only with the user's
   answer.

The step's prose names no host.

### 3.4 `post-merge-housekeeping`

Housekeeping's step 5 already reconciles the documents a host declares under its **tracking
documents** bullet, applying each one's **closing rule**
(`plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:294-309`;
`reference.md:14`). A derived document is declared there, so the skill gains no declaration
and no step. Setup (§3.3) writes, for each document, a closing rule of this form:

> When the merged pull request changed a file that the `docs.derived-document-labels` row says
> this document describes, and did not change the document, read that pull request's diff for
> user-facing controls or words it added; file any the document should mention and does not,
> through step 6. Find the range from step 1's merge record; when it cannot be found, ask.

The rule names the row rather than repeating its globs, so the documents keep one home. The
skill's absent-declaration records already cover a host with no tracking documents or no
closing rule (`SKILL.md:307-309`).

### 3.5 Tests

- The guard: a label present; absent; present only in an undescribed file; present only in
  the document (fails); present only in a deleted file (fails); trimmed of trailing
  punctuation; un-escaped (`Time\'s up` passes against `Time's up`, and `\\` against `\`);
  excluded (a label present only under an `exclude` folder fails); ignored; quoted twice (one finding); an unused `ignore` entry; a missing
  document, a `describes` list matching nothing and an undecodable file, each raising
  `AcfInputError`.
- `check_documents` raises `DetectorPackError` for each missing or ill-typed `params` field,
  and a pattern with zero or two groups; a declared document named `GUIDE.md` at the root does
  not remove a described `docs/GUIDE.md`.
- `acf.cli_check_diff` reports the guard's finding at `--call-site ci` and at `precommit`; the
  PostToolUse hook does not run it.
- `test_ratchet_runs_at_diff_sites_and_every_other_detector_at_tier1`
  (`plugins/arch-compliance/tests/test_builtin_detectors.py:33`) changes to check that the
  diff-only built-ins are the ratchet and this guard; a fixture that builds a row for each
  known detector gives this one valid `params`.

### 3.6 Doctrine and release

In `config/architecture/ARCHITECTURE.md`, `## Host detectors and call sites` changes the
sentence "`fail_loud_ratchet` runs at `ci` and `precommit` only; every other built-in runs at
every Tier-1 site" to name both diff-only built-ins. The
plugin version goes to `0.7.0` in the four manifests (`## Release discipline`). The README's
built-in detector list gains the guard.

## 4. Shape fit

Each part follows an existing shape: registration at the diff sites and wiring beside
`fail_loud_ratchet`; file listing through `RepoTree.files`, as `acf.doctor.coverage` does;
params checked when the detector runs, as `forbid_facade_sink` does; the after-merge check as
a tracking document's closing rule. The new elements are the guard and the setup step.

## 5. Definition of done

- The guard, its registration, its wiring and its validator, with §3.5's tests, pass on
  Windows and Linux CI.
- `/acf-setup` has the new step, writing the row, the anchor heading and the closing rule.
- Doctrine, README and version updated; `check_installed_skills.py` passes after reinstall.
- A host trial: Cayenne adds the row for its help guide, and the guard runs in its CI.

## 6. Risks

| Risk | Mitigation |
| --- | --- |
| Many labels on first run (composed text, examples) | Setup's one-off run and the user-approved `ignore` list; the unused-ignore finding keeps it honest |
| A label matches by chance inside unrelated code text | Accepted: such a stale label is missed |
| A label the code composes at run time is reported as stale | Listed in `ignore` at setup or when it appears |
| `RepoTree.files` walks the whole working tree on every diff-gate run | Each document's `exclude` prunes folders from the walk; it runs only at the diff sites, never in the hook |
| A broad `describes` reaches build output, where a stale label still appears | Setup asks for the source folders only; the host keeps `describes` narrow |
| A host quotes with marks other than `"` | `label_pattern` is the host's own |

## 7. Left to the builder

The error wording; the setup step's wording; how `check_documents` caches file text within
one run.
