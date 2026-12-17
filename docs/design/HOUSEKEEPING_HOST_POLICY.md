# Housekeeping policy is the host's: a filing bar and a books cadence

**Status:** Draft v1, 2026-12-04. Written for the owner's review. Not yet through the gate.
**Adversarial review:** not run.
**Date:** 2026-12-04
**Spec kinds:** `feature`
**Repo:** `IanDBallard/arch-compliance-for-superpowers`, off `main` at `a3a87d0` (release `0.4.0`).
**Governing mandates:** `config/architecture/ARCHITECTURE.md` sections `## Declared, never
defaulted`, `## Prose names no host`, `## Release discipline`, `## Single point of definition`
and `## Post-merge`.
**Builds on:** `docs/design/POST_MERGE_HOST_STEPS.md` (v4, cleared 2026-11-19), which gave each
`## Post-merge` concern one owning step and three report forms. That spec is not edited.
**No state-machine surface.**

---

## 0. Citation convention

Unprefixed paths are this repository at `a3a87d0`. `cy:` is Cayenne at `main` `ae79d09`
(2026-12-04). Every `cy:` figure in §1 was taken with `git log` and `wc -c` on that commit.

## 1. Problem

Two policy decisions are hard-coded in `post-merge-housekeeping`, and the plugin should not own
them:

1. **Everything deferred is filed.** Step 6: "Each item gets **written into the durable tracking
   target**" (`plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:318`). The
   reference table backs it up: "Nobody remembered. File it or do it now."
   (`plugins/arch-compliance/skills/post-merge-housekeeping/reference.md:53`). A host can
   declare *how* an item is filed (the filing rule) but not *whether*.
2. **The books are written after the merge.** Steps 4, 5 and 6 each write their document after
   the merge (`SKILL.md:278-330`). Run once per merge, that is one more pull request per merge
   whenever the host's books live in the repository.

The cost is measured in `cy:`. Between 2026-11-01 and 2026-12-04, `cy:` filed 465 Fix Roadmap
items and closed 215 (`F-507` to `F-972` on `cy:SpecificationDocumentation/FIX_ROADMAP.md`,
whose *Closed* list grew from 360 to 575 IDs). 45 of its 290 commits changed only the books, and
the two books grew from 917 KB to 1,520 KB. On 2026-12-04 the owner decided that `cy:` files
only defects that clear a bar, and that a pull request carries its own books
(`cy:config/architecture/ARCHITECTURE.md`, `## Post-merge`, Cayenne#716). Today that host
declaration contradicts step 6's text, and the skill has no way to read it.

`hm:` (HistoricMansionsV3) runs the same skill. Its Guardrail-gap backlog went from G306 to G752
in November 2026. This spec does not measure `hm:` further. It gives that host the same two
declarations to use or ignore.

## 2. Design

The plugin keeps the mechanics: read every review note, apply the host's rules, report every
item. The host declares the policy. Both new declarations are refinements in the existing
`## Post-merge` table (`reference.md:5-16`). Each has one owning step. Each has a recorded
built-in meaning for when it is absent, which is today's behaviour, so no host changes unless
it opts in.

### D1. Filing bar

The tracking-target bullet gains an optional refinement, **filing bar**: one sentence saying
which deferred items are filed. Step 6 still collects every item. It applies the bar to each,
files the items that clear it by the filing rule, and passes every other item to step 8 as
`not filed (below the filing bar): <one line>`. An item is never dropped silently. The report
is the record of the decision.

- Step 6.5's guard escapes are not subject to the bar. A guard escape is a defect class
  recurring, and it is always filed.
- Absent: every item is filed (today's rule), reported as
  `filing bar: not declared in ## Post-merge, portable rule applied`.
- `reference.md:53` becomes: "File it, or record it below the host's filing bar; never leave it
  in chat."

### D2. Books cadence

A new optional bullet, **books cadence**, with one of two values:

- `after the merge`: steps 4, 5 and 6 write the plan record, the closing-rule edits and the
  filings, as today.
- `in the pull request`: steps 4, 5 and 6 read the merged diff (step 1 already resolves the
  merge commit) and check that it carries the plan record, the closing-rule edits for every
  item the pull request cites, and the filings for the review notes it answered. Each step
  writes only what is **missing**, plus what only post-merge evidence can settle: a CI or
  deploy verdict, or review notes posted after the last push. With nothing to write, no pull
  request is opened.

Step 8 adds one line: `books: carried by the pull request | residue written: <what> | missing
and added: <what>`. Absent: `after the merge`, reported as `books cadence: not declared in
## Post-merge, portable rule applied`.

The cadence does not check a pull request *before* it merges. A pre-merge check would be a CI
step or a hook, and it is out of scope (§3).

### D3. Where the text goes

`post-merge-housekeeping/SKILL.md` has 22 bytes of headroom under the 24,000-byte CRLF limit
(body 23,526 LF bytes, 23,978 CRLF; `README.md:150`). The two rules therefore go in
`reference.md`, under a new `## Host policy refinements` heading, plus two rows in the
declarations table. Steps 4, 5, 6 and 8 each gain at most one clause that points there. Any
growth in `SKILL.md` is offset by moving an existing passage to `reference.md`, and the plan
names that passage.

`## Declared, never defaulted` in `config/architecture/ARCHITECTURE.md` lists the absent
refinements that have a built-in meaning: plan record, filing rule and closing rule. It gains
two more, filing bar and books cadence, with their built-in meanings as above.

## 3. Non-goals

- **A pre-merge check that a pull request carries its books.** Hosts that want one add a CI
  step. A later spec can add a check-diff call site for it, once one host has run the cadence
  for a while.
- **Moving a host's tracking document to an issue tracker.** The filing rule already allows
  that (this repository files to GitHub Issues, `config/architecture/ARCHITECTURE.md`,
  `## Post-merge`).
- **Re-triaging items already filed.** That is host work.
- **Host document hygiene,** such as status logs prepended at every merge and archive files.
  That is host work too (Cayenne#716 did it for `cy:`).

## 4. Release

`0.5.0`. Skill prose and a new host declaration, so every manifest bumps
(`## Release discipline`). Upgrade note: nothing is required. A host that wants either
behaviour adds the declaration to `## Post-merge`.

## 5. Tests

- Skill prose: both refinements appear in the `reference.md` declarations table with their
  owning step, and each new report form appears once.
- `SKILL.md` stays under 24,000 CRLF bytes (the existing bounded-body test).
- `## Declared, never defaulted` names five absent `## Post-merge` refinements, each with its
  built-in meaning.

## 6. Open questions for the owner

1. Should guard escapes (step 6.5) really sit outside the bar? This draft says yes.
2. Should `in the pull request` also stop step 5's out-of-branch Markdown grep? This draft keeps
   the grep, because it finds documents the pull request did not know about.
