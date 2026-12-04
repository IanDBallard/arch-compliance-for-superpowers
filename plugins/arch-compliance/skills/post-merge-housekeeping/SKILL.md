---
name: post-merge-housekeeping
description: Use when a PR has just merged or a branch is otherwise finished, before starting the next task — and when noticing stale worktrees, orphaned/zombie test servers still listening after a worktree was pruned, merged plans whose status the plan record (step 4) has not recorded, or tracking docs that contradict merged code.
---

# Post-Merge Housekeeping

## Overview

Merged is not finished. Every step below exists because skipping it once cost a
false-alarm investigation. This checklist is the looking.

**Core principle: run the discovery checks even though everything *seems* done —
"found nothing" is a valid result, silence is not.**

**Platform & host declarations.** A step with one fence runs that fence in the current shell. A step with a bash fence and a PowerShell fence runs the one that matches the host shell. Default-branch, content-presence, stranded-commit, worktree-prune, and checkout have both spellings; the PowerShell spelling is in `reference.md` under `## PowerShell spelling`. Step 2.5 already has both spellings in this file.
`gh` is not present in every environment; steps 1, 2, and 6 name the
fallbacks. Host declarations are read from the `## Post-merge` section of the host's
doctrine (`acf.repo.ARCH_REL`, or a document it points to): the branch lock, the
daemon probe, post-merge CI with its post-deploy actions, the tracking target with its
filing rule, tracking documents with their closing rules, pre-flight checks, the plan
record and report fields. Each is read by one step (see `## Host declarations`). Every
declaration step 8 reports is recorded in one of three forms:
`<declaration>: not declared in ## Post-merge, skipped`,
`<rule>: not declared in ## Post-merge, portable rule applied`, or
`<what>: … not run`.

## Host declarations

Each concern has one owner. A declaration is a bold-labelled bullet in `## Post-merge`;
a refinement is a labelled sentence or sub-bullet inside its owner's bullet. The step
named in `reference.md` is the only place its rule is stated and applied.

Read `reference.md` for the per-declaration owner table.

## The Checklist (run from the main checkout root, in order)

**Steps 1–2 are read-only. Do not move the main checkout's HEAD to run them** — see
step 0.

**Multi-item runs — parallelize the reads only.** For a single just-merged PR, run
steps 1–2 inline; a subagent is pure overhead there. When more than one branch/plan
needs steps 1–2, or step 5's discovery grep spans many docs, dispatch one read-only
subagent per item in parallel, giving each the exact commands to run. Each subagent
must return **raw command output**, not summaries — the no-silencing rule (step 0)
applies to subagents too. Only reads delegate, and only in the pre-checkout phase:
dispatch the step-5 discovery alongside steps 1–2 — none of it needs a checkout — and
collect every subagent result before step 3.5. The doc edits that discovery feeds are
main-session work like the rest. Teardown (step 3) and everything from step 3.5
onward stay in the main session, sequential, with no subagents in flight: the
branch-lock STOP gate must be able to ask the user, and no agent — reader or writer —
may touch the shared main checkout while the main session is mutating it.

### 0. The main checkout may be shared — check before you mutate it

The main checkout is shared by every worktree and, on some hosts, by another live
session. `git checkout` / `git pull` there are **side effects on someone else's
workspace**, and they are not needed for any verification in steps 1–2.

The line is *whose* state you are changing. Deleting the branch and worktree you
just merged (step 3) is your own work and needs no permission. Moving the main
checkout's HEAD, or committing to it (step 3.5 onward), affects the shared workspace.

So: before the first command that moves or commits to the main checkout — i.e.
before step 3.5:

```bash
git -C <main-checkout> branch --show-current
git -C <main-checkout> status --short
```

Also inspect any shared-checkout branch lock or branch-guard hook declared under
`## Post-merge` in the host's doctrine (if none is declared, record `branch lock: not
declared in ## Post-merge, skipped` in step 8). If the checkout is on an unexpected
in-flight branch, has uncommitted work that is not yours, or a declared branch lock
names another branch, **STOP and ask the user.** Another workstream owns the
checkout. Never bypass a host branch guard via an environment variable or `--no-verify`
and never rewrite another session's lock file yourself.

Also: never suppress these commands' output (`-q`, `2>/dev/null` on the checkout
itself). A silenced `git checkout` cannot be reconstructed afterwards when someone
asks what you changed.

### 1. Resolve default branch, verify content landed, & check post-merge CI — read-only, no checkout (squash-aware)

Fetch from `origin` and resolve the remote default branch once without writing any
local ref:

```bash
git fetch origin
default_branch=$(git symbolic-ref --short refs/remotes/origin/HEAD 2>/dev/null | sed 's|^origin/||')
if [ -z "$default_branch" ]; then
  default_branch=$(git ls-remote --symref origin HEAD | awk '/^ref:/ {sub("refs/heads/", "", $2); print $2}')
fi
```

When the shell is PowerShell, run the powershell block in `reference.md` under `## PowerShell spelling`. When the shell is bash, run the bash block.

If `$default_branch` is still empty, **STOP and ask the user** — never guess `main`.

Verify the merge and content presence straight off `origin/$default_branch` without
touching HEAD:

```bash
gh pr view <N> --json mergedAt,mergeCommit,headRefOid

# content presence, straight off the remote ref — no working-tree change:
git show "origin/$default_branch:<path/to/file>" | grep -q '<line the branch added>' && echo PRESENT || echo MISSING
git grep '<symbol the branch added>' "origin/$default_branch" -- <path>
```

When the shell is PowerShell, run the powershell block in `reference.md` under `## PowerShell spelling`. When the shell is bash, run the bash block.

**No `gh` on this host?** Take `mergedAt` and the merge/squash SHA from the commit on
`origin/$default_branch`:
`git log --format='%H %cI %s' -1 --grep='(#<N>)' "origin/$default_branch"`. If that
finds nothing, ask the user for the PR's merge commit rather than guessing.

Verify by **content presence** (a function, route, test, or doc line the branch
added), never by SHA ancestry — squash merges make `git branch --merged` and ancestry
checks lie.

`git show "origin/$default_branch:<path>"` and `git grep ... "origin/$default_branch"`
answer this without touching HEAD. **A checkout here buys nothing** — if you find
yourself running one to "verify the merge", you are mutating shared state for a read.

**Do NOT use `git diff "$default_branch" <branch>` "expect empty" as the merged-proof**
— it is non-empty whenever `$default_branch` contains *other* merged work, and "empty"
tells you nothing either way.

**Post-merge CI check:** Verify the post-merge workflow on `$default_branch`:

```bash
gh run list --branch "$default_branch" --limit 5
```

Also run every post-merge CI or deploy verification declared under `## Post-merge` in
the host's doctrine. Record one result for steps 6.7 and 8,
`post-merge verification: <value>`: `passed` when at least one verification is
declared and every declared verification succeeded; `failed`; `in progress`; or
`not declared in ## Post-merge, skipped` when none is declared. A CI workflow named on
the post-merge CI bullet is a declared verification, and its run for the merge commit
counts toward passed. When `gh` is present, the same record also carries the
`gh run list` result for the merge commit; runs of workflows the bullet does not name
never make it `passed`.

### 2. Stranded-commit check (the one everyone skips)

```bash
head=$(gh pr view <N> --json headRefOid --jq .headRefOid)   # the commit the forge merged
git log --format='%h %cI %s' "$head"..<branch>              # read-only; no checkout needed
```

When the shell is PowerShell, run the powershell block in `reference.md` under `## PowerShell spelling`. When the shell is bash, run the bash block.

Any commit listed is stranded — it exists nowhere but the branch, unless its content
reached `origin/$default_branch` some other way (prove that by the commit's **whole**
diff, every added line, not a sampled phrase: later edits reword rows, so a phrase can
match while the change it belonged to is missing). A post-merge push also silently
**recreates the just-deleted remote branch**. Cherry-pick doc-only strays onto
`$default_branch` once step 2.2 has run; anything with code goes through a follow-up PR.

**Compare against `headRefOid`, never against `mergedAt`.** A commit's timestamp
records when it was made, not when it was pushed. A commit made before the merge but
pushed after it, or never pushed, predates `mergedAt` yet is not in the merge. On
2026-10-28 the timestamp check passed three branches whose extra commits never reached
the default branch.

**No `gh`?** The merged head is not recoverable from a squash commit. Treat every
`"origin/$default_branch"..<branch>` commit as stranded until its whole diff is shown
on `origin/$default_branch`.

A branch with **no PR** has no merged head: every commit in
`"origin/$default_branch"..<branch>` is a candidate, checked the same way.

### 2.2 Host pre-flight checks

Run this in the main session once every step 1–2 result is collected, subagents
included, and before step 2.5. Read the pre-flight checks bullet under `## Post-merge`.
If it is absent, record `pre-flight: not declared in ## Post-merge, skipped`. Otherwise
run each check in order, once per run, against every merged item:

- a **stop** outcome ends the run for every item before step 2.5, naming the item and
  the check and saying what the user should do;
- a **carry** outcome is recorded for steps 4, 5 and 8;
- a check whose concern `## Host declarations` gives to another step is not run, and is
  recorded as `pre-flight: restates <owner>, not run`.

A remedy that would change anything is reported to the user, never performed here.

### 2.3 Host doctor

Run `acf-doctor --repo .` (read-only; a pin goes stale in an ordinary commit) and
carry every line it prints to step 8.

### 2.5 Worktree process & resource sweep — REQUIRED before any `git worktree remove`

`git worktree remove` does not kill processes launched from that worktree. A background
test server, simulator, or watcher survives with its working tree deleted out from
under it: an in-memory `/health` endpoint can still answer 200 while every data
endpoint fails, and test runners that reuse an existing server port adopt the zombie
and fail deterministically across every checkout.

First, check for any lingering process whose command line or working directory
references the worktree path or slug being removed:

**Windows (PowerShell):**

```powershell
Get-CimInstance Win32_Process |
  Where-Object { $_.CommandLine -and $_.CommandLine.Contains('<worktree-slug>') } |
  Select-Object ProcessId, Name, CreationDate, CommandLine
```

**POSIX (Linux, macOS, Docker, cloud sessions):**

```bash
pgrep -af '<worktree-slug>'
```

Second, check whether `## Post-merge` in the host's doctrine declares a **worktree
daemon probe** (process filter and functional/data readiness endpoint). If declared,
run that probe for every candidate listener; if not declared, report
`worktree daemon probe: not declared in ## Post-merge, skipped` in step 8 (still
reporting the result of the worktree-slug process check above).

| Verdict | Predicate | Action |
| --- | --- | --- |
| **Zombie** | Its command line or working directory (`readlink /proc/<pid>/cwd` on POSIX) belongs to a worktree being removed in step 3 or no longer listed in `git worktree list`, OR its `/health` port answers while the host's declared functional data endpoint fails | Windows: `Stop-Process -Id <pid>` (add `-Force` only if the plain stop fails). POSIX: `kill <pid>`, then `kill -9 <pid>` only if it survives. Re-run the query and confirm the PID is gone |
| **Healthy** | Belongs to a live checkout and the host's declared functional data endpoint succeeds | Leave it — it may belong to a live session. Name it in the step-8 report |

An in-memory health flag is NOT evidence of health when its backing directory was
deleted with a worktree. Always probe a functional data endpoint when the host
declares one. State the sweep result in the step-8 report either way.

### 3. Teardown

```bash
git ls-remote --heads origin <branch>          # exists again? see step 2
git push origin --delete <branch>              # after step 2 is clear
git worktree remove <worktree-path>            # from main checkout, never from inside the worktree
git branch -D <branch>                         # -d refuses on squash merges; -D only AFTER step 1+2 verification
git fetch --prune origin                       # REQUIRED — see below
git worktree prune && git worktree list
git branch -a                                  # must show no dead branches
```

When the shell is PowerShell, run the powershell block in `reference.md` under `## PowerShell spelling`. When the shell is bash, run the bash block.

**`git fetch --prune` is not optional.** When the forge auto-deletes the branch on
merge, `git push origin --delete` is a **no-op** — the remote branch is already gone —
and *nothing* removes the local `remotes/origin/<branch>` ref. `git branch -a` then
keeps listing branches that do not exist, and dead branches get re-reported as live
unmerged work. `ls-remote` saying "gone" is not the same as pruning the local view.

### 3.5 Now — and only now — take the checkout

Steps 4–6 edit tracked docs and commit them, so this is the first point that
genuinely needs `$default_branch` checked out on the main checkout. Re-run step 0's
checks, then:

```bash
git -C <main-checkout> checkout "$default_branch" && git -C <main-checkout> pull --ff-only   # NOT -q; you must be able to say what moved
```

When the shell is PowerShell, run the powershell block in `reference.md` under `## PowerShell spelling`. When the shell is bash, run the bash block.

Watch for `checkout: moving from <X> to <default_branch>` where `<X>` is not
`$default_branch` — you have just moved someone's workspace. If a host branch guard
blocks you here, that is the guard **working**: return to step 0 and ask, do not
bypass.

If a declared lock is held by another workstream and the user has not released it,
stop here. Steps 1–3 are already done and are the time-critical half (stranded
commits, ghost branches). Steps 4–7 are bookkeeping and can wait for the checkout —
say so and leave the changes unstaged rather than forcing them in.

### 4. Plan truthfulness — record it NOW

If the branch executed a tracked implementation plan, open the plan, mark completed
steps as the plan record under `## Post-merge` declares, or, if none is declared, tick
every completed step `[x]`. Whatever the plan record says, add a merge annotation (PR #,
merge/squash SHA, date). If
review rounds changed the approach, fix the plan text or excise stale code blocks (a
stale block that contradicts shipped code is worse than none). Record any override
rows that changed.

Take step 2.2's carry facts into account (a stage recorded in flight is not marked
complete). With no plan record declared, record
`plan record: not declared in ## Post-merge, portable rule applied`.

### 5. Tracking-doc reconciliation (out-of-branch residue)

The in-branch doc ripple covers docs you edited. This step finds the ones you didn't
across all tracked Markdown files, plus the
tracking documents declared under ## Post-merge in the host's doctrine:

```bash
git grep -il "<changed-surface-keyword>" -- '*.md'
```

For each hit, check: status cells and tables that describe the old behavior ("not
atomic", "pending", "in flight"), counts your change moved, and revision histories.
Update them, with dates.

Where a tracking document declares a closing rule, apply it to that document. Take
step 2.2's carry facts into account. With no tracking documents declared, record
`tracking documents: not declared in ## Post-merge, skipped`; with no closing rule
declared, record `closing rule: not declared in ## Post-merge, portable rule applied`.

### 6. Review-round sweep — file every deferred item & amend the ADR ledger

Re-read the review verdicts — PR comments (`gh pr view <N> --comments`) AND
in-session reviewer reports if reviews ran via subagents — for anything tagged
"follow-up", "out of scope", "pre-existing", or "not a blocker". **No `gh` or
non-GitHub host?** Sweep in-session subagent review reports and branch commit
messages, and ask the user for any external PR/MR review notes rather than skipping.
Each item gets **written into the durable tracking target declared under
`## Post-merge` in the host's doctrine** (or plan / project memory if appropriate),
following its declared filing rule (for example how an item's ID is allocated), before
you move on. With no filing rule declared, record
`filing rule: not declared in ## Post-merge, portable rule applied`. If `## Post-merge` declares no tracking target and deferred items
exist, **STOP and ask the user** where to file them — chat history is not a filing
system; unfiled follow-ups evaporate.

**Spec filing-claims audit.** If the merged branch shipped or implemented a spec,
grep the spec for "filed", "recorded in", "to be written", and "follow-up" claims and
verify each one resolves — the named doc exists, the named table has the row. Derive
the rows to add from the **spec's** own filing statements, never from the plan's
transcription of them.

**Spec-stage attribution (adversarial-review ledger input).** When filing a review
follow-up or a defect found in CI or production, record whether a spec-stage lens
could have caught it, and which one: `refuter` (a false claim about the current
system), `compliance` (an unnamed or misstated mandate), `sweeper` (partial
duplication of an existing responsibility), `hardening` (a recovery mechanism where
the producer should have been hardened), or `none`. Record that lens name in the
tracking entry itself (neither `LedgerRow` nor `LedgerAmendment` has a prose lens
field, and both models enforce `extra="forbid"`).

When the merged work had a spec-stage review under `adversarial-design-review` and
`(repo / ADR_REL).is_file()` is true, append a `LedgerAmendment` from the checkout
root:

```python
from acf.adr import LedgerAmendment, append_amendment, load_host_config, prior_runs
from acf.repo import ADR_REL, resolve_repo

repo = resolve_repo(None)
if (repo / ADR_REL).is_file():
    cfg = load_host_config(repo)
    history = prior_runs(repo, cfg, spec_path)
    # A legacy latest entry (not in full_runs): report it, do not amend.
    dispatch_commit_sha = history.full_runs[-1].commit_sha
    append_amendment(
        LedgerAmendment(
            spec_path=spec_path,
            commit_sha=dispatch_commit_sha,
            date=today_iso,
            # From the spec's absorption or `_response_` record when the merged work
            # had a spec-stage review; pass None for any counter not measured here:
            absorbed=...,
            rejected=...,
            blocks_overturned=...,
            # Count of review follow-ups or CI/production defects from this merge
            # attributed to a spec-stage lens (refuter/compliance/sweeper/hardening):
            escapes=...,
        ),
        repo / cfg.ledger_path,
    )
```

Read `reference.md` for single-source `dispatch_commit_sha` and counter-provenance rules.

### 6.5 Guard escape check — only if this slice retired a defect class

Skip when the slice shipped no guard and retired no defect class (docs, plan-only,
measurement slices). Otherwise ask exactly one question:

> **What ALREADY gets through the guard we just shipped? Name one live instance —
> file and line — or state, after actually searching, that you found none.**

Not "what *would* get through" — that phrasing yields categories and hypotheticals,
and every gap filed as a hypothetical so far was materially wrong until someone
hunted a live instance. The searched-for-and-found-none answer is recorded with the
search you ran, so the next reader can re-run it. File any live finding in the
durable tracking target declared under `## Post-merge` in the host's doctrine,
following its declared filing rule (for example how an item's ID is allocated); with
none declared, record the `filing rule` absence as step 6 does (if no tracking target
is declared, stop and ask the user where to file it). "Nothing — it checks the
behaviour, not a code shape" is a valid and valuable answer; write that down too, with
the evidence.

**A filed gap is a hypothesis, not a finding.** Whoever picks a gap up must re-derive
it against the live code before building on it.

Bias the answer toward **behaviour over shape**: a guard reasoning about a *value's
provenance* can assert harm; a guard reasoning about *code shape* can only assert
suspicion, and a new spelling walks straight past it. A guard that checks
declarations does not see the same defect hand-rolled in a helper body.

**A guard whose claimed scope exceeds its real scope is worse than no guard** — it
tells the next reader the question is settled. Check the guard's announced scope
against what it can actually see.

### 6.7 Post-deploy actions

Read the post-deploy actions on the post-merge CI bullet under `## Post-merge`. If
there are none, record `post-deploy actions: not declared in ## Post-merge, skipped`.
Otherwise read step 1's `post-merge verification` record.
A run of step 6.7 after an earlier one first re-runs step 1's verification and reads the new record.
Then:

- if it is not `passed`, record `post-deploy actions: verification <value>, not run`,
  and tell the user that a later run of step 6.7 re-runs step 1's verification first;
- if it is `passed`, run the actions in declared order. An action that fails is
  reported, and each action after it is recorded as
  `<action>: not run (an earlier post-deploy action failed)`.

These run in the main session with no subagents in flight, like everything from step
3.5 on.

### 7. Memory / status notes

Update project memory entries whose status this merge changed (roadmap progress,
"in flight on node X", environment facts learned).

### 8. Report before moving on

Tell the user in one or two sentences what housekeeping found — including "nothing
stranded, docs clean", which step-2.5 process-sweep branch ran, and any host-specific
check reported as `<check>: not declared in ## Post-merge, skipped` — *then* start the
next task. The report also lists:

- step 1's `post-merge verification` record;
- every carry fact from step 2.2, and every `acf-doctor` line from step 2.3;
- every `not run` and `portable rule applied` record from steps 2.2, 4, 5, 6, 6.5 and
  6.7;
- each post-deploy action as run, failed or not run;
- every field the report fields bullet under `## Post-merge` declares, or
  `report fields: not declared in ## Post-merge, skipped`.

## Rationalizations and Red Flags

Read `reference.md` for rationalizations and red flags.

## When NOT to use

- Mid-review iteration (PR open, worktree still needed) — keep the workspace.
- Branches the user explicitly said to keep.
- Worktrees owned by another node/session (check with the user before touching).
- **The shared main checkout itself, when another workstream holds it.** The same
  caution as worktrees applies to the shared checkout's HEAD: a branch lock declared
  under `## Post-merge`, an in-flight branch, or uncommitted work that is not yours.
  Steps 1–3 are still safe (read-only); stop before step 3.5.
