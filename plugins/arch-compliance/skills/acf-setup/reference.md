# /acf-setup reference

## Upgrading a host to 0.4.0

- Add `max_full_runs` to `config/architecture/adr.yml` (step 6d). Every caller of the
  gate's host config refuses a file without it and names `/acf-setup`.
- Optionally declare the host's CI files in `config/architecture/doctor.yml`
  (`ci_files: [<file or directory>]`), then run `acf-doctor --repo .`. It reports an
  ERROR for an active `llm` row declared at `ci` or `precommit` when no declared CI file
  names `acf-check-llm`: `acf-check-diff` never runs llm rows, and now prints one notice
  per such row without changing its exit code. Either run `acf-check-llm` in CI or move
  the row's sites to `[audit]` through `/acf-mandate`.
- Update the CI workflow's `check-diff` action pin to `@v0.4.0`; `acf-doctor` warns on a
  pin that differs from the installed plugin.

## Upgrading a host installed before `--call-site` (v0.2.4)

- Add `precommit` to the `call_sites` of each `ast`/`guard` row the host wants checked before a push. Registries copied from a profile before this release declare no `precommit` site (typically `[ci, hook]`), and a `--call-site precommit` run that selects no active row is refused ("selects no active", exit 1), never a silent pass.
- Add `--call-site ci` / `--call-site precommit` to the host's own CI and local hook invocations; omitting it exits 2 with a usage error.
- Set `status: unenforced` on any `partial` row whose detector or prompt does not exist yet; an active (`enforced` or `partial`) row naming a missing one is refused when the registry loads.
- Load-time refusals also cover a `call_sites` value outside `ci`, `precommit`, `hook`, `posttooluse`, `audit` (for example `pre-commit` is refused; use `precommit`), an active `ast`/`guard` row whose only site is `audit`, and an active non-built-in row that reuses a built-in mandate id (reserved).

