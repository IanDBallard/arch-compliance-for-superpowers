# AGENTS.md — arch-compliance-for-superpowers

**Doctrine:** `config/architecture/ARCHITECTURE.md` and `config/architecture/mandates.yml`;
read both before substantive work. This repository is a host of its own
adversarial-design-review gate (`docs/design/PLUGIN_SELF_HOSTING_AND_DOCTRINE.md`).

## Superpowers skill defaults — repository overrides

When a skill's default and a rule below conflict, the rule below wins.

- **Spec location:** `docs/design/<TOPIC_IN_SCREAMING_SNAKE_CASE>.md`, not the
  `brainstorming` skill's `docs/superpowers/specs/` default.
- **Plan location:** `docs/plans/PLAN_<TOPIC_IN_SCREAMING_SNAKE_CASE>.md`, not the
  `writing-plans` skill's `docs/superpowers/plans/` default.
- **Brainstorming terminal state:** `/arch-compliance:adversarial-design-review <spec>`,
  then `writing-plans`. Only a `CLEARED` or `CLEARED_WITH_ABSORPTIONS` (absorptions folded
  in) full run, or a `verification_pass` or `owner_cleared` decision (the gate's dispatch
  `cleared`), proceeds to plan-writing. A verification pass is a precision-only revision
  verified as the gate skill states, with the user's approval minted in the spec header;
  a mechanism revision still needs a full run. `BLOCKED` returns to the spec through
  `arch-compliance:responding-to-adversarial-review`; the re-run scope follows the
  revision class as the gate skill states it. After `max_full_runs` (declared in
  `config/architecture/adr.yml`) the gate asks the owner to clear or to run once more.
- **Before any gate or post-merge-housekeeping run:** `python scripts/check_installed_skills.py <INSTALL_PATH>`
  (where a separate installed or main-clone copy exists; see `## Release discipline` in
  `config/architecture/ARCHITECTURE.md` for `<INSTALL_PATH>` across harnesses and what to
  do on a mismatch); never hand-run the review.
- **On harnesses without `SubagentStart` / `PostToolUse` hooks:**
  - Pass applicable mandates from `config/architecture/mandates.yml` and
    `config/architecture/ARCHITECTURE.md` in implementation and review subagent briefs.
  - Before claiming implementation or branch verification complete, confirm
    `git status --porcelain` is empty (eliminating working-tree vs diff line-shift/deletion
    drift, `plugins/arch-compliance/skills/acf-setup/SKILL.md:277`) and run
    `python -X utf8 -m acf.cli_check_diff --repo . --base origin/main --call-site precommit`
    and `python -X utf8 -m acf.cli_check_diff --repo . --base origin/main --call-site ci`
    (during in-progress edits, `--mode worktree` / `--mode staged` give early feedback
    subject to the working-tree caveat).

## Citation convention for specs here

Unprefixed paths are this repository. Another repository is cited with a prefix for the
reader (for example `hm:` for HistoricMansions) and its rule is quoted, never only
pointed to, so the spec is complete on its own. Before classifying citations, the gate's
controller maps each prefix to the sibling checkout and hands reviewers the mapped paths,
as spec §0 of `docs/design/PLUGIN_SELF_HOSTING_AND_DOCTRINE.md` states.

## Windows note

Run the diff gate from the repository root with `python -X utf8`
(`python -X utf8 -m acf.cli_check_diff --repo . --base origin/main --call-site ci`). The
plugin's own subprocess calls and hooks declare UTF-8 themselves (`## Declared text
decoding` in `config/architecture/ARCHITECTURE.md`); `-X utf8` covers the rest of
`acf-check-diff`'s text across PowerShell, `cmd.exe`, and POSIX shells. Hosts whose custom
host detectors spawn child Python processes needing UTF-8 mode must set `PYTHONUTF8=1` in
the shell environment. `--call-site {ci,precommit}` is required
and selects the rows that run, as CI's own invocation does.
