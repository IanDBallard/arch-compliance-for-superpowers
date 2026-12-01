# Post-Merge Housekeeping — Reference

## Host declarations table

| Concern | Declaration in `## Post-merge` | Read by |
| --- | --- | --- |
| The shared checkout's HEAD, its lock or branch guard | branch-lock bullet | step 0, again at step 3.5 |
| A worktree's background processes | daemon-probe bullet | step 2.5 |
| Whether the merge landed on the default branch | none: step 1's content-presence check, which no host refines | step 1 |
| Post-merge CI and deploy verification | post-merge CI bullet | step 1, which writes the one verification record |
| Actions gated on that verification passing | post-merge CI bullet, refined with **post-deploy actions** | step 6.7 |
| Checks on the merge itself (a competing housekeeping run, a twin pull request) | **pre-flight checks** bullet | step 2.2 |
| How a merged plan's completed steps are marked | **plan record** bullet | step 4 |
| Which documents step 5 reconciles beyond its Markdown grep, and how items in them are closed | **tracking documents** bullet, refined with a **closing rule** per document | step 5 |
| Where deferred items and guard escapes are filed, and how | tracking-target bullet, refined with a **filing rule** | steps 6, 6.5 |
| Extra report fields | **report fields** bullet | step 8 |

One file may appear on both the tracking-documents bullet and the tracking-target
bullet, because reconciling and filing are different concerns: each bullet carries only
its own concern's rule.

## Ledger amendment provenance

**Single-source row identity (`dispatch_commit_sha`):** A controller verification pass
or user override after a blocked full run updates the spec's `**Adversarial review:**`
header to the verification-pass or override commit SHA, but writes **no** `LedgerRow`.
`LedgerAmendment` matches the prior `LedgerRow` by `spec_path` + `commit_sha`.
Meanwhile, `repo / cfg.runs_dir` also holds author response records named
`<SPEC_STEM>_v<N>_response_<date>.md`, which have no `Spec: ... @ ...` line, and
lexicographic sorting fails once `N >= 10`. Always resolve `dispatch_commit_sha` by
selecting the file in `repo / cfg.runs_dir` shaped `<STEM>_v<N>_<YYYY-MM-DD>.md`
(excluding `_response_` files) with the **highest `(int(N), YYYY-MM-DD)`** and reading
`<commit_sha>` from its line 3 (``Spec: `<spec_path>` @ `<commit_sha>` ``). Never take
`commit_sha` from the spec header and never parse the ledger file inline.

**Counter provenance (`absorbed`, `rejected`, `blocks_overturned`, `escapes`):**
`LedgerRow` writes zero counters at dispatch time. Fill `absorbed`, `rejected`, and
`blocks_overturned` from the spec's absorption/response record, and fill `escapes`
with the count of review follow-ups or CI/production defects attributed to a
spec-stage lens. Pass `None` for any counter not measured by this step — never
overwrite an unknown count with zero. `date` is required (`YYYY-MM-DD`) and has no
default. If the merged work had no spec-stage review, record `none` and skip
`append_amendment`.

## Rationalizations vs Reality

| Excuse | Reality |
| --- | --- |
| "User is eager / it's 9pm — housekeeping can wait" | It waited 18 days once and cost a full false-alarm investigation. The checklist is ~10 minutes. |
| "Git says the branch is unmerged, so keep it" | Squash merges *always* look unmerged. Verify content, then delete. |
| "Every branch commit predates `mergedAt`, so nothing is stranded" | A timestamp says when a commit was made, not when it was pushed. Compare against `headRefOid`. Three commits were nearly lost this way on 2026-10-28. |
| "`git diff default_branch branch` was empty/clean" | That check is broken in both directions — use content presence + the stranded-commit log. |
| "Checkboxes are ceremony; the merge is the record" | A plan whose status nobody recorded reads as "not started". Apply the plan record (step 4). |
| "The reviewer's follow-up is small, I'll remember it" | Nobody remembered. File it or do it now. |
| "The branch docs were updated in-branch, so docs are done" | Out-of-branch docs (roadmaps, audits, inventories) drift independently — grep for them. |
| "Step 1 says checkout the default branch, so I'll checkout first" | It does not. Steps 1–2 are read-only (`git show "origin/$default_branch:<path>"`). A checkout there mutates a checkout other worktrees and sessions share, to answer a question that needs no mutation. |
| "It was probably already on the default branch" | Then the checkout was pointless; if it wasn't, you moved someone's workspace. Look first (step 0). Running it `-q 2>/dev/null` means you cannot answer "what did you change?" afterwards. |
| "The branch guard is in my way" | The guard is the other workstream telling you the checkout is theirs. Bypassing a host branch guard or editing another session's lock file are both off-limits — ask. |
| "`/health` says 200, the server is fine" | An in-memory health flag outlives the deletion of the server's backing directory. Probe a functional data endpoint (step 2.5) — a husk answers health and fails everything else. |
| "No worktree of mine spawned a server" | The sweep costs one command and catches *other* sessions' orphans too. A zombie once sat for three days across multiple housekeeping runs because nobody looked. |
| "I'm on Linux, the sweep is PowerShell" | It has a POSIX branch. Run it. |

## Red Flags — STOP and run the checklist

- About to say "let's start the next feature" within minutes of a merge
- A worktree or branch you can't immediately account for
- A background test-server listener you can't immediately account for
- A merged plan whose status the plan record (step 4) has not recorded
- Pushing anything to a feature branch after its PR merged
- A reviewer note containing "follow-up" or "out of scope" that isn't filed anywhere

## PowerShell spelling

Run the block whose heading matches the step. The bash fence stays in `SKILL.md`. `$default_branch` is set by the first block and is the name the later blocks expand. An empty `$default_branch` after that block is the stop in `SKILL.md`: ask the user, never guess `main`. A non-zero checkout does not exit the shell and does not run the pull. The branch-guard case in `SKILL.md` still returns to step 0; these blocks do not add that return. The Worktree prune block replaces only the `git worktree prune && git worktree list` line. Run the other teardown lines as written.

### Default branch

```powershell
git fetch origin
$default_branch = git symbolic-ref --short refs/remotes/origin/HEAD 2>$null
if ($default_branch) { $default_branch = $default_branch -replace '^origin/', '' }
if (-not $default_branch) {
  $sym = git ls-remote --symref origin HEAD | Select-String -Pattern '^ref:' | Select-Object -First 1
  if ($sym) {
    $fields = -split $sym.Line
    $default_branch = $fields[1] -replace '^refs/heads/', ''
  }
}
```

### Content presence

```powershell
gh pr view <N> --json mergedAt,mergeCommit,headRefOid
$hit = git show "origin/${default_branch}:<path/to/file>" | Select-String -SimpleMatch -Quiet '<line the branch added>'
if ($hit) { 'PRESENT' } else { 'MISSING' }
git grep '<symbol the branch added>' "origin/$default_branch" -- <path>
```

### Stranded-commit head

```powershell
$head = gh pr view <N> --json headRefOid --jq .headRefOid
git log --format='%h %cI %s' "${head}..<branch>"
```

### Worktree prune

```powershell
git worktree prune
git worktree list
```

### Checkout

```powershell
git -C <main-checkout> checkout $default_branch
if ($LASTEXITCODE -eq 0) { git -C <main-checkout> pull --ff-only }
```
