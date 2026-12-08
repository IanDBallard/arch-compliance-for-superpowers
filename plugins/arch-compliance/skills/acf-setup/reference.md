# /acf-setup reference

## Upgrading a host to 0.6.0 (and 0.5.0)

1. **Upgrade local runtime dependencies:** update the installed `acf` Python package to `v0.6.0` (and for TypeScript/Svelte hosts, re-run `npm ci --prefix "<plugin_root>/detectors/typescript"`).
2. **Update every workflow, doc, and test pin:** search the host repository (`git grep "check-diff@"`) and bump every `IanDBallard/arch-compliance-for-superpowers/.github/actions/check-diff@v<old>` pin — not just one workflow file, but secondary/on-demand workflows, `README.md` / `.githooks/README.md` install snippets, and any CI wiring tests that assert the pinned tag.
3. **Prune stale workflow `host-setup:`:** if upgrading or trimming mandates removed all active `ci` host rows (for example, moving lint-wrapping detectors to `manual` or edit-time `[hook]` only), remove `with: host-setup: ...` from the `check-diff` workflow step. `acf-doctor` warns when `host-setup` is still set with no active `ci` host rows.
4. **Declare `config/architecture/doctor.yml`:** add `ci_files: [.github/workflows]` (so `acf-doctor` checks action pins, `host-setup`, and dead `llm` rows) and `non_rule_headings` for non-mandate doctrine sections (e.g. `## Cross-repository rules`, `## Mandate anchors`).
5. **Svelte 5 hosts (0.6.0):** native `.svelte` `<script>` scanning is automatic for built-in TypeScript AST detectors. Rename any legacy `soft.react-boundaries` (`llm_react_boundaries`) row to `soft.svelte-boundaries` (`detector: llm_svelte_boundaries`), along with matching `ARCHITECTURE.md`, baseline, and inline `-ok` references.
6. **Verify:** run `acf-doctor --repo .` (expect exit 0, zero findings), `acf-doctor --repo . --coverage`, and `acf-check-diff --repo . --base origin/<default-branch> --call-site precommit` and `--call-site ci`.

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

