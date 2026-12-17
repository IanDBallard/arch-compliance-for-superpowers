# /acf-setup reference

## Declaring documents that describe the code (Step 5b)

Some documents describe the host's code to people and quote its on-screen words: an in-app help guide, a user manual, a screen-by-screen walkthrough. When a pull request renames or removes one of those words and leaves the document alone, the document goes stale and nothing notices. The built-in `derived_document_labels` guard checks that every label a declared document quotes still appears in the code it describes. Do this step after Step 5 has written `mandates.yml`.

1. **Ask.** Which documents, if any, describe the code to people and quote its on-screen words? When there are none, write nothing, record `derived documents: none declared` in the summary, and go to Step 6.
2. **Advise.** Say that where a document is itself code, having it import the labels the screens render makes a stale label impossible, and that is better than this check wherever it is practical. Continue with the check for the documents where it is not.
3. **Record each document.** For each one, record its path and the globs of the code it describes. Ask for the source folders only, and for the folders to leave out of the walk (dependencies, build output, `.git/`): a glob that reaches build output finds a stale label there. Agree the label pattern from how the document quotes: one regular expression with exactly one capture group around the label, such as `'"([^"\n]{1,60})"'` for labels in double quotes.
4. **Write the row, the anchor and the closing rule.**
   - Ask the user for the row's severity, WARN or BLOCK; do not choose it for them. Add one row to `config/architecture/mandates.yml`, with every `params` field written and none defaulted:

     ```yaml
     - id: docs.derived-document-labels
       title: Documents that describe the code quote labels that still exist
       severity: WARN            # ask the user: WARN or BLOCK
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
           - path: <document path>
             describes: ["<source glob>", "<source glob>"]
             exclude: ["<dependency folder>/", "<build folder>/", ".git/"]
             ignore: []
     ```

     With several documents, add one entry per document under the same row. A host has one such row.
   - The host's CI pin of the ACF check-diff action (or plugin) must be at v0.7.0 or later, or CI fails on an unknown detector `derived_document_labels`.
   - Add `## Documents that describe the code` to the host's `ARCHITECTURE.md` as a whole line, since it is the row's `arch_anchor`, with a sentence or two under it saying which documents are declared.
   - List each document under the **tracking documents** bullet in the host's `## Post-merge` section, creating the bullet, and the section, when they are absent. Give each document this closing rule; the steps it names (step 1, step 6) are the steps of `post-merge-housekeeping`, not of this setup:

     > When the merged pull request changed a file that the `docs.derived-document-labels` row says this document describes, and did not change the document, read that pull request's diff for user-facing controls or words it added; file any the document should mention and does not, through step 6. Find the range from step 1's merge record; when it cannot be found, ask.

     The rule names the row and does not repeat its globs, so the documents keep one home.
   - Step 6 may settle on a different `ARCHITECTURE.md` than the one first named. Once it has, re-check there that the `## Documents that describe the code` heading is present as a whole line and that the `## Post-merge` tracking-documents entry exists.
5. **Run it once.** From the host root:

   ```bash
   python -X utf8 -c "from pathlib import Path; from acf.detectors import load_gate_registry; from acf.detectors.derived_documents import check_documents, DERIVED_DOCUMENTS_MANDATE_ID; reg = load_gate_registry(Path('.'), Path('config/architecture/mandates.yml')); [print(f.path, f.line, f.message) for f in check_documents(Path('.'), reg.by_id[DERIVED_DOCUMENTS_MANDATE_ID].params)]"
   ```

   Show the user every finding. Each is a stale label to fix in the document, or a label the code composes at run time, which belongs in that document's `ignore`. Write `ignore` only with the user's answer for each label, never to make the output empty. A missing document, a `describes` list that matches no file, or a file that is not UTF-8 stops the run with an error: fix the row, do not work around it.

## Upgrading a host to 0.7.0

1. **Upgrade local runtime dependencies:** update the installed `acf` Python package to `v0.7.0`.
2. **Update every workflow, doc, and test pin:** search the host repository (`git grep "check-diff@"`) and bump every `IanDBallard/arch-compliance-for-superpowers/.github/actions/check-diff@v<old>` pin to `@v0.7.0`. A pin older than v0.7.0 fails CI on an unknown detector `derived_document_labels` once a row uses it.
3. **Optionally declare documents that describe the code:** run Step 5b above. A host with no such documents changes nothing.
4. **Verify:** run `acf-doctor --repo .` and `acf-check-diff --repo . --base origin/<default-branch> --call-site ci`.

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

