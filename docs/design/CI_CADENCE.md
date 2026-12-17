# CI cadence is a harness standard: tiers in the plugin, jobs in the host

**Status:** Draft v2, 2026-12-05 (adds `push_reruns` and the `acf-setup` step 8 reversal). Written for the owner's review. Not yet through the gate.
**Adversarial review:** not run.
**Date:** 2026-12-04
**Spec kinds:** `feature`
**Repo:** `IanDBallard/arch-compliance-for-superpowers`, off `main` at `a3a87d0` (release `0.4.0`).
**Governing mandates:** `config/architecture/ARCHITECTURE.md` sections `## Declared, never
defaulted`, `## Prose names no host` and `## Release discipline`.
**Builds on:** `docs/design/LEAN_GATE_AND_HOST_DOCTOR.md` (v4), which added `acf-doctor` and the
optional host declaration `config/architecture/doctor.yml` (`ci_files`).
**No state-machine surface.**

---

## 0. Citation convention

Unprefixed paths are this repository at `a3a87d0`. `hm:` is HistoricMansionsV3 at `main`
`0fc98a15`, `cy:` is Cayenne at `main` `ae79d09`, `rp:` is RecipeParser at `master` `0431321`.
GitHub figures were read with `gh api` on 2026-12-04.

## 1. Problem

How often a host's CI runs, and which jobs run when, decides what CI costs and what it
catches. Today every host decides this by hand, and the plugin neither states a standard nor
checks one.

- `hm:.github/workflows/regression-tests.yml` ran on every push and pull request until the
  GitHub Actions quota ran out. The triggers were then commented out (the file's own comment
  says so) and the workflow was disabled. Its last green automatic runs took 30 to 40 minutes of
  wall clock each (2026-06-27 and 2026-06-28). `hm:` merged 201 pull requests between
  2026-11-01 and 2026-12-04, so a run on each push to a pull request and on each push to `main`
  is well over 10,000 billed minutes a month against a quota of a few thousand.
- With the workflow off, nothing ran its 30-second admin JavaScript job. On 2026-12-04 that job
  failed on `main` with two import errors nobody had seen (`hm:` run 47433560935).
- `cy:.github/workflows/ci.yml` runs on `push` and `pull_request` and carries its deploy jobs in
  the same file, gated per job. `rp:.github/workflows/deploy.yml` and `build-installer.yml` run on
  both triggers with no `concurrency` group. Each host has reinvented the split.

The failure is the same in all three: a slow job on the every-change trigger burns the budget,
and the fix turns off the fast jobs with it.

## 2. Design

The plugin owns the **tiers**, what each one means, and a doctor check. The host owns **which
workflow sits in which tier**. Nothing changes for a host that declares nothing.

### D1. Four tiers

| Tier | Runs on | Required shape |
| --- | --- | --- |
| `pr` | every pull request to the default branch | `pull_request` trigger; a `paths-ignore` (or `paths`) filter so a change that touches only the host's declared docs paths skips it; a `concurrency` group with `cancel-in-progress: true`; every job declares `timeout-minutes` no larger than the host's `pr_timeout_minutes` |
| `on_demand` | a person or another workflow asks | only `workflow_dispatch`, `workflow_call`, or `pull_request` limited to `types: [labeled]`; no `push` and no unrestricted `pull_request` |
| `post_merge` | the default branch after a merge | `push` to the default branch only; for work a merge alone can do (deploy, publish, a release build) |
| `scheduled` | a clock | `schedule` (with `workflow_dispatch` allowed) |

A slow suite does not have to run on GitHub at all. A host may run it as a **local gate** on its
own machine (`hm:` runs its full suite with `scripts/ci/run_ci.sh --linux` in Docker on the
owner's workstation, because the backend job alone needs about an hour on GitHub's runners:
on 2026-12-04 it was cancelled at its 30-minute timeout with 47% of tests done, on the pull
request branch and on `main`). The `on_demand` tier covers both: a GitHub workflow started by
hand, or a declared local gate.

The rule the tiers encode: a job that only re-checks code belongs in `pr` if it is fast and in
`on_demand` if it is slow. It never runs again on `push` to the default branch, because with
squash merges that run checks the same tree the pull request already checked.

### D2. The host declaration

`config/architecture/doctor.yml` gains an optional `ci_cadence` block next to `ci_files`:

```yaml
ci_files: [.github/workflows]
ci_cadence:
  pr_timeout_minutes: 10          # optional; built-in meaning 10
  docs_paths: ["docs/**", "**/*.md"]
  workflows:
    .github/workflows/fast-checks.yml: pr
    .github/workflows/regression-tests.yml: on_demand
    .github/workflows/deploy.yml: post_merge
  local_gates:                     # on_demand suites that run off GitHub
    - "bash scripts/ci/run_ci.sh --linux"
  mixed:                           # one file, jobs in different tiers
    .github/workflows/ci.yml:
      tier: pr
      post_merge_jobs: [deploy, deploy-lint]
  push_reruns:                     # pr workflows that keep a push run, with the reason
    .github/workflows/arch-guards.yml: "branches need not be up to date before merge"
```

`local_gates` is prose for people and agents: the commands that are the host's full gate when it
runs off GitHub. The doctor does not run them; it prints them under
`ci cadence: local gates` so the report says where the slow suite lives. A GitHub workflow that
other workflows `need` (a deploy gated on a test job) is checked like any other: if it is
`on_demand` and the deploy runs on `push`, the doctor warns that the deploy waits on a job that
does not run on that event.

`push_reruns` is the one way to keep a `push` run on the default branch for a `pr` workflow.
A `pull_request` run checks the PR's merge ref, so a whole-tree guard has already seen the merged
result; the push run catches only two PRs that each pass but break each other after both merge,
and without it the next PR's run catches that one PR later. A host that does not require branches
to be up to date before merging, or that tags releases off the push run, may want the immediate
check and names the workflow here with its reason. The doctor then downgrades the trigger ERROR
to an INFO line that prints the reason.

Each key is a workflow file under `ci_files`. A `mixed` entry names the jobs that belong to
`post_merge`; those jobs must carry an `if:` that tests for a `push` event or the default
branch ref. `DoctorHostConfig` stays `extra="forbid"`, so `ci_cadence` is a new field, not a
free-form key.

### D3. The doctor check

When `ci_cadence` is declared, `acf-doctor` reads each workflow file under `ci_files` and
reports:

- `ERROR <file>: declared <tier>, but <trigger> breaks it` for a trigger the tier forbids
  (`push` on a `pr` workflow, unrestricted `pull_request` on an `on_demand` one).
- `WARN <file>: pr tier without a docs paths filter`, `... without cancel-in-progress`, and
  `... job <id> has no timeout-minutes` or `timeout-minutes <n> exceeds pr_timeout_minutes`.
- `WARN <file>: post_merge job <id> has no push or default-ref condition` for a `mixed` entry.
- `WARN <file>: runs on push or pull_request but has no declared cadence` for an undeclared
  workflow with an automatic trigger.

Absent `ci_cadence`, the check is skipped and the doctor prints
`ci cadence: not declared in doctor.yml, skipped`. YAML is read with `yaml.safe_load`; PyYAML
parses the `on:` key as `True`, and the check reads both spellings.

### D4. Setup and docs

`acf-setup` offers the declaration when it writes `doctor.yml`, proposing a tier for each
workflow it finds from that workflow's current triggers, and asks the owner to confirm. The
plugin's own `.github/workflows/ci.yml` (`push` and `pull_request` on `main`, no
`concurrency`) declares itself as `pr` and keeps its push run under `push_reruns`, because
`## Release discipline` tags a merge commit only after "`main`'s CI run for that commit has
passed" (`config/architecture/ARCHITECTURE.md:337`); it gains a `concurrency` group and a
docs filter.

`acf-setup` step 8 changes direction. Today it says to add `push: branches: [<default-branch>]`
when the registry has an active `fail_loud_ratchet` row or a host guard row at `ci`
(`plugins/arch-compliance/skills/acf-setup/SKILL.md:265`), on the ground that those rows run on
an empty diff. Under this spec the snippet is PR-only for every row kind, because the PR run on
the merge ref already ran those rows over the merged tree; the old guidance becomes the
`push_reruns` option with its cost stated. `hm:.github/workflows/arch-guards.yml` carries `push`
today precisely because it followed step 8 (HM has host guard rows at `ci`). `README.md` gains a short
"CI cadence" section that states the four tiers and the squash-merge rule.

`## Declared, never defaulted` gains `ci_cadence`: absent means not checked. `pr_timeout_minutes`
absent means 10.

## 3. Non-goals

- **Writing or rewriting a host's workflows.** The plugin checks a shape; the host's jobs, and
  which tier each goes in, stay the host's.
- **Counting minutes or reading the billing API.** A budget is the owner's; the tiers are what
  keep a host inside it.
- **Required-check settings on GitHub** (branch protection). A host that makes an `on_demand`
  job required must also run it before merge; that is a host process, not a doctor check.
- **Tech-specific job templates** (pytest, vitest, Playwright). Those belong to the technology
  packs, and a later spec can add them once two hosts share one.

## 4. Release

`0.5.0`, shipped with `docs/design/HOUSEKEEPING_HOST_POLICY.md`. A new optional host
declaration and doctor output, so every manifest bumps (`## Release discipline`). Upgrade note:
nothing is required. A host that wants the check adds `ci_cadence` to `doctor.yml`.

## 5. Tests

- A `pr` workflow with a `push` trigger is an ERROR; one with no `paths-ignore`, no
  `cancel-in-progress`, or a job without `timeout-minutes` is a WARN each.
- An `on_demand` workflow with an unrestricted `pull_request` is an ERROR; one limited to
  `types: [labeled]` passes.
- A `mixed` entry whose post-merge job has no `push` or ref condition is a WARN.
- An undeclared workflow with an automatic trigger is a WARN; with only `workflow_dispatch` it
  is silent.
- `on:` read as `True` and as `"on"` both work.
- No `ci_cadence`: the skip line, and every 0.4.0 doctor test still passes.
- The plugin's own `ci.yml` passes its declared cadence, its push run reported as a declared
  `push_reruns` entry, not an ERROR.
- A `pr` workflow with `push` listed under `push_reruns` prints INFO with the reason, not ERROR.

## 6. Open questions for the owner

1. Is `pr_timeout_minutes: 10` the right built-in meaning? `hm:`'s PDF smoke job takes about
   3 minutes and its admin JavaScript job 30 seconds; its backend job takes 30 or more.
2. Should an undeclared automatic workflow be a WARN (this draft) or an ERROR once
   `ci_cadence` is declared at all?
