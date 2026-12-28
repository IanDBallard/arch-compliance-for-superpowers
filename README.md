# arch-compliance-for-superpowers

Architecture Compliance Framework (ACF) companion for [Superpowers](https://github.com/obra/superpowers) across Claude Code, Google Antigravity, Cursor, and generic `AGENTS.md` / Agent-Skills harnesses. Provides a mandate registry, dual TypeScript/Python compliance gates, LLM judge, and audit trail.

**Full guide:** [docs/guides/SUPERPOWERS_COMPLEMENT.md](docs/guides/SUPERPOWERS_COMPLEMENT.md)

## Prerequisites

- **Superpowers** installed first (Claude Code `superpowers@claude-plugins-official`, Antigravity `superpowers@antigravity-plugins-partners` / `agy plugin install https://github.com/obra/superpowers`, or your Agent-Skills equivalent). ACF complements Superpowers; it does not replace it.
- **`python` (3.11+) on PATH** — hooks and CLI invoke `python`, not `python3`. On macOS/Linux make sure `python` resolves to Python 3 (venv, conda, pyenv, or `python-is-python3`), with the `acf` package installed into it (see below).
- **Node.js** — only for TypeScript and Svelte hosts; `/acf-setup` runs `npm ci` in the plugin's `detectors/typescript/` directory.

## Install (Claude Code)

```text
/plugin marketplace add IanDBallard/arch-compliance-for-superpowers
/plugin install arch-compliance@arch-compliance-for-superpowers
```

Then in the **host** repo run `/acf-setup` (writes `config/architecture/`, `<host>/AGENTS.md` pointer, and `.acf/enabled`). Start Claude Code at the repository root (starting in a subdirectory or nested `.worktrees/<branch>` triggers a one-time external-import prompt for `@AGENTS.md`).

## Install (Antigravity)

Choose **one** of the two methods below — never register both simultaneously for `arch-compliance`, and **never** run `agy plugin import` (`agy plugin import claude` or `agy plugin import <path>`), which converts Claude hooks into a fail-open shape:

1. **Live-clone registration (`~/.gemini/config/plugins.json`, absolute paths only):**
   ```json
   {
     "entries": [
       { "path": "/abs/path/to/arch-compliance-for-superpowers/plugins" }
     ]
   }
   ```
2. **CLI copy installation (`~/.gemini/config/plugins/arch-compliance`):**
   ```bash
   agy plugin install ./plugins/arch-compliance
   ```

Install the `acf` Python package into your `python` environment (`pip install -e ".[dev]"`), then run `/acf-setup` in the host repo. When `~/.acf/approvals.json`, the editable `acf` checkout/venv, or a linked worktree's git common directory sits outside the workspace, run `acf-check-diff` and `acf-approval-status` outside Antigravity's terminal sandbox.

## Install (Cursor)

Install the `acf` package (`pip install -e ".[dev]"`). Load `plugins/arch-compliance` and run `/acf-setup` as the Cursor bullet in `docs/guides/SUPERPOWERS_COMPLEMENT.md` describes. Cursor deny hooks block agent-side approval acts; approve host detectors by running the printed `acf-allow --fingerprint <hex>` in your own terminal and typing the prefix.

## Install (Generic Agent-Skills harness)

Install `plugins/arch-compliance/skills/` into your harness's skills directory (for example `.agents/plugins/arch-compliance`), install the `acf` Python package (`pip install -e ".[dev]"`), and run `/acf-setup` in the host repo.

### Override contract

Superpowers owns workflow shape. This plugin owns mandates, gates, audit, and constraint injection. Where they conflict, **host architecture + mandate registry win** over Superpowers generics (plan location, verification commands, fail-loud / no-shim expectations). The `adversarial-design-review` skill is one such override: it is a gate between Superpowers' brainstorming and writing-plans steps, run where the host's doctrine requires it.

## Skills

| Skill | Role |
|---|---|
| `/acf-setup` | Bootstrap host `config/architecture/` (including `## Local verification`), `<host>/AGENTS.md` pointer, Claude `.acf/enabled` marker, and diff-gate smoke check |
| `/acf-mandate` | Add / edit / deprecate rows in `mandates.yml` |
| `/acf-approve` | Approve host detectors for the repository at a Claude Code permission prompt or in the user's own terminal with typed confirmation (`acf-approval-status` prints the review without writing) |
| `/acf-coverage` | Read-only coverage adequacy, codebase-driven rule discovery, and gate redundancy / over-testing audit (consumes `acf-doctor --coverage --format json`) |
| `/architecture-review` | Faceted audit + optional baseline / drift *(Claude Code subagent dispatch)* |
| `/adversarial-design-review` | Spec-stage adversarial review gate; the host declares `config/architecture/adr.yml` *(Claude Code subagent dispatch)* |
| `/responding-to-adversarial-review` | Answering a blocked adversarial-design-review gate run *(pairs with `/adversarial-design-review`)* |
| `/post-merge-housekeeping` | Post-merge verification, worktree/branch teardown, doc reconciliation, and ADR ledger amendment *(Claude Code subagent dispatch; POSIX `sh` and PowerShell)* |

## Environment variables

For the Tier-2 LLM judge (required when enforced `detection: llm` mandates are active):

| Variable | Purpose |
|---|---|
| `ACF_JUDGE_PROVIDER` | Judge provider: `anthropic` (default) or `gemini` (overridden by `--provider`) |
| `ACF_JUDGE_MODEL` | Optional model override (default: `claude-sonnet-4-6` for `anthropic`, `gemini-2.0-flash` for `gemini`; overridden by `--model`) |
| `ANTHROPIC_API_KEY` | Required API key when provider is `anthropic` |
| `GEMINI_API_KEY` | Preferred Gemini API key when provider is `gemini` |
| `GOOGLE_API_KEY` | Accepted Gemini API key when `GEMINI_API_KEY` is unset and provider is `gemini` |

Missing the active provider's key → hard fail for enforced LLM mandates (no silent skip and no cross-provider fallback).

## Local Python package

From this repo root (developers / CI):

```bash
pip install -e ".[dev]"
python -X utf8 -m acf.cli_check_diff --mode staged --call-site precommit   # local: staged or --mode worktree
python -X utf8 -m acf.cli_check_diff --base origin/main --call-site ci     # CI scope locally: diff vs merge-base (needs full git history)
acf-doctor --repo .                                                        # setup drift checks (+ --coverage for adequacy & redundancy)
pytest
```

On Windows, `python -X utf8` covers `acf-check-diff` and its Node TypeScript bridge across PowerShell, `cmd.exe`, and POSIX shells; hosts whose custom host detectors spawn child Python processes needing UTF-8 mode must set `PYTHONUTF8=1` in the shell environment.

CI, here and in hosts, runs the check-diff action (`.github/actions/check-diff`), which installs the plugin and runs `acf-check-diff --call-site ci` itself.

`acf-check-diff` scans git-changed `.py` / `.ts` / `.tsx` / `.svelte` against the host mandate registry, and host guards see every changed file inside the repository. `--call-site {ci,precommit}` is required: the gates run the active rows whose `call_sites` declare that site. `BLOCK` findings exit non-zero. In CI use `--base` — a fresh checkout has an empty staged/worktree diff. A registry with host rows runs them only after the user has reviewed the detector files and approved them through `acf-approve`, at a permission prompt the user answers or in the user's own terminal with typed confirmation (stored in `~/.acf/approvals.json`, one entry per repository), or, for `acf-check-diff`, when the invocation passes `--trusted-checkout`, which CI workflows pass because the workflow file is the opt-in (the check-diff action passes it by default); without either, the diff gate refuses.

Portable Python detectors (enable via profile / `/acf-mandate`):

| Detector id | Mandate id | Call sites | Notes |
|---|---|---|---|
| `fail_loud_bare_except` | `fail-loud.bare-except` | `ci`, `precommit`, `hook`, `posttooluse` | AST |
| `no_shims_hasattr` | `no-shims.hasattr` | `ci`, `precommit`, `hook`, `posttooluse` | AST |
| `posix_paths_str_serialization` | `posix-paths.str-serialization` | `ci`, `precommit`, `hook`, `posttooluse` | AST |
| `no_build_artifacts` | `ops.no-build-artifacts` | `ci`, `precommit`, `hook`, `posttooluse` | Guard; `params.path_prefixes` |
| `fail_loud_ratchet` | `fail-loud.ratchet` | `ci`, `precommit` | Guard; needs baseline JSON; never runs at the hook |
| `derived_document_labels` | `docs.derived-document-labels` | `ci`, `precommit` | Guard; `params.label_pattern`, `params.documents`; never runs at the hook |
| `forbid_facade_sink` | `facade.forbid-sink` | `ci`, `precommit`, `hook`, `posttooluse` | Config AST; `params.target_literal_re` |
| `fsm_transition_guard` | `fsm.transition-guard` | `ci`, `precommit`, `hook`, `posttooluse` | Config AST; `params.state_field` / `validator_name` |

The call-sites column is each built-in's contract in `acf.detectors.KNOWN_DETECTORS`; an active row for a built-in must carry that mandate id and declare no Tier-1 site at which its detector does not run. `plugins/arch-compliance/tests/test_builtin_detectors.py` pins this table to that map. A host can also run its own detector: an `ast` or `guard` row whose `detector` is `<path>.py:<callable>` (a file inside the repository), returning `HostHit` values.

The registry drives enforcement: `status: unenforced` rows never gate; `enforced` and `partial` both gate (partial means coverage is incomplete, not advisory-only), and a row gates only at the call sites it declares (a `[ci]`-only row is not reported by the PostToolUse hook in Claude Code or by a `--call-site precommit` run). Severity comes from the registry row. Inline exemptions use only the row's `exemption_tokens` — `# <token>: reason` (Python) or `// <token>: reason` (TypeScript). Detectors emit raw findings; they do not interpret exemption comments.

### `acf.adr` — the adversarial-design-review gate

The gate's Python package lives here: claim and payload models, outcome
classification, citation resolution, convergence grouping, the efficacy ledger
and the run-detail writer. The persisted ledger format is the one a host
already has, so an existing ledger stays readable.

**The gate's skills live here too** (`skills/adversarial-design-review/`,
`skills/responding-to-adversarial-review/`). A host enables them by writing
`config/architecture/adr.yml` (`runs_dir`, `ledger_path`, `max_full_runs`) and keeping its doctrine
at `config/architecture/ARCHITECTURE.md`, which may point to other documents; a
pointer still carries every heading its mandates' `arch_anchor` values name.

**This repository is a host of its own gate.** It declares
`config/architecture/adr.yml`, keeps its doctrine and registry under
`config/architecture/`, and records its reviews under `docs/reviews/` (spec
`docs/design/PLUGIN_SELF_HOSTING_AND_DOCTRINE.md`). Specs about the plugin are
written, reviewed and recorded here.

The origin host's skill-install tests (which assert its `.claude/` and
`.cursor/` skill trees are byte-identical) are deliberately not ported: they
test a property of a host, not of this plugin, and mean nothing here.

## Hooks (Claude Code)

Plugin `hooks/hooks.json` registers:

- **SubagentStart** — `inject_constraints.py` injects host mandates + an ARCHITECTURE excerpt into subagent context.
- **PreToolUse** (`Bash|PowerShell|Write|Edit|MultiEdit|NotebookEdit`) — `approval_prompt.py` forces a permission prompt around any shell command that mentions approval (`acf-allow`, `acf.cli_allow`) and any file tool aimed at `~/.acf/approvals.json`, and denies them in `bypassPermissions` mode, where no prompt is shown. It runs in every repository whatever `.acf/enabled` says, and it is registered with `"onFailure": "block"`, so a crash or timeout blocks the call instead of passing it; that setting needs Claude Code v2.1.295 or later.
- **PostToolUse** (`Write|Edit|MultiEdit`) — `posttooluse_gate.py` runs the active rows declaring `hook` or `posttooluse` on edited `.py`/`.ts`/`.tsx`/`.svelte` files, and host guards on every edited path inside the repository (edited files outside the repository are not scanned). `BLOCK` findings and gate failures exit 2 so Claude receives them as blocking feedback; `WARN` findings come back as additional context. Host rows run only with an approval (given through `acf-approve`); without one the hook skips them with a notice and runs the built-ins.

The other hooks are a true no-op (exit 0, no third-party imports) until `.acf/enabled` exists; the approval prompt is the exception and guards the per-user store in every repository. With the marker present, a missing `config/architecture/mandates.yml` or missing Python deps fail loud with an actionable message. Committing `.acf/` approves no host code; each person approves through `acf-approve`.

### Upgrading a host to file lists for its own review prompts (v0.8.0)

- A mandate row whose `auditor` is a repository prompt (`.md`) now reads `surface`, `surface_exclude` and `docs` from its `params`, as a built-in rule's row does. Without `surface` it still reviews every target file of its `languages`. The prompt receives all of `params` as given, as before.
- A host prompt row that already carried one of those keys for its own use now has it applied, and a value of the wrong type is refused with the mandate id.

### Upgrading to first-class Svelte 5 support (v0.6.0)

- New `svelte-app` starter profile (`profiles/svelte-app/`) with Svelte 5 rune/view boundary mandates (`soft.svelte-boundaries` / `llm_svelte_boundaries`), `.svelte-kit/` build-artifact protection, companion soft-smell rows (`soft.fail-loud`, `soft.no-shims`), and opt-in audit rows (`soft.single-owner`, `soft.state-machines`). `/acf-setup` auto-detects Svelte/SvelteKit from `package.json` or `.svelte` files.
- Tier-1 `.svelte` `<script>` scanning via `svelte/compiler` v5 in `detectors/typescript/src/scan.ts`, wired across `acf-check-diff`, `PostToolUse`, and `acf-doctor --coverage` through `TIER1_SUFFIX_LANGUAGES`. Run `npm ci --prefix plugins/arch-compliance/detectors/typescript` after upgrading.
- `.svelte-kit/` is now included in `BUILTIN_EXCLUDES` for `/architecture-review` and `acf-doctor --coverage`.
- Bump the check-diff action pin to `@v0.6.0`.

### Upgrading to coverage adequacy and gate redundancy diagnostics (v0.5.0)

- `acf-doctor --repo . --coverage [--format markdown|json]` adds read-only deterministic coverage adequacy checks (doctrine↔registry heading/anchor sync, uncovered source language buckets, under-wired edit-time hooks) and mechanical redundancy checks (cross-tier overlap, duplicate active detectors, manual-vs-Tier-1 overlap, duplicate CI `check-diff` invocations, and CI linter + host-detector overlap). All new findings are `WARN` only; default `acf-doctor --repo .` output is unchanged.
- `config/architecture/doctor.yml` now accepts optional `non_rule_headings` (extra `## ` headings in `ARCHITECTURE.md` to skip alongside `## Post-merge`, `## Local verification`, and `## High-frequency misses`) and optional `ci_files`.
- New `/acf-coverage` skill runs `acf-doctor --repo . --coverage --format json` and layers on codebase-driven rule discovery and semantic linter/prompt/test redundancy analysis.
- Bump the check-diff action pin to `@v0.5.0`.

### Upgrading a host to the declared run limit and `acf-doctor` (v0.4.0)

- Add `max_full_runs: <n>` to `config/architecture/adr.yml`. The gate, `post-merge-housekeeping` and `responding-to-adversarial-review` refuse until it is there; `/acf-setup` step 6d writes it. After that many full runs on a spec whose latest run is BLOCKED, the gate asks the owner to clear it or run once more, and records the answer.
- A verification pass, and every owner decision, now writes a decision file under `runs_dir` and a `GateDecision` ledger row. A spec whose latest run file is in an older hand-written layout gets one owner question the next time the gate runs on it, answered once as a decision with `After record:`.
- `acf-check-diff` prints one stderr notice per active `llm` row declared at the site it runs (it never runs llm rows); its exit code does not change. Run `acf-check-llm` in CI for such a row, or move the row to `call_sites: [audit]` through `/acf-mandate`.
- New `acf-doctor --repo .` reports setup drift: a `check-diff` action pin that differs from the installed plugin (WARN), a host detector naming a lint tool of the host's declared packs with no edit-time site (WARN), and an `llm` row at a diff site that no declared CI file runs (ERROR). Declare the CI files in `config/architecture/doctor.yml` (`ci_files: [<file or directory>]`); without it the pin and `llm`-row checks are skipped.
- Bump the check-diff action pin to `@v0.4.0`.

### Upgrading to workflow-generic & Antigravity setup (v0.3.6)

- **Native Antigravity manifest:** `plugins/arch-compliance/.antigravity-plugin/plugin.json` is now shipped alongside `.claude-plugin/plugin.json` (zero Antigravity hooks; never run `agy plugin import`). Choose either live-clone `~/.gemini/config/plugins.json` or `agy plugin install ./plugins/arch-compliance`, never both simultaneously.
- **Typed terminal confirmation in `acf-allow`:** Outside `CLAUDE_CODE_CHILD_SESSION == "1"`, `acf-allow` flushes `stdout` and requires typing `<fingerprint[:8]>` (or `revoke` for `--revoke`) on `stdin`, failing closed on `EOF` / `NUL` / empty pipes.
- **Cross-harness workspace pointer:** `/acf-setup` Step 6c writes `<host>/AGENTS.md` (with optional `@AGENTS.md` in `<host>/CLAUDE.md`) and Step 8 offers `## Local verification` in `<host>/config/architecture/ARCHITECTURE.md` for confirmed active call sites.
- **Bounded skill bodies:** `adversarial-design-review` and `post-merge-housekeeping` extract reference tables into `reference.md` so every `SKILL.md` body stays under `24,000` CRLF bytes.

### Upgrading to repository-wide, prompt-given approval (v0.3.5)

- The approval is now keyed by the repository, not the checkout folder: the key is the git common directory plus the host's folder inside the repository, so one approval covers every worktree whose active host rows and detector files match what was approved. A directory that is not a git repository is keyed by its folder, as before. Approving different bytes in one worktree makes any worktree still on the old bytes `STALE` until it is approved again.
- The approval is given at a Claude Code permission prompt. An agent prepares the review with `acf-approval-status` (read-only: key and scope, state, rows, files with SHA-256, the fingerprint, and the limit on imported helpers) and runs `acf-allow --fingerprint <hex>`; your Allow is the approval, your Deny ends it. `acf-allow` refuses, writing nothing, unless the current fingerprint equals `<hex>`. `/acf-approve` is the procedure.
- The plugin's PreToolUse hook (`approval_prompt.py`) makes those commands prompt, and fails closed (`"onFailure": "block"`, Claude Code v2.1.295 or later). In `bypassPermissions` mode it denies instead. `/acf-setup` offers `permissions.ask` rules for `~/.claude/settings.json` as a documented second line; it adds them only on your yes.
- Each user approves each git repository once after upgrading. Entries written under a worktree root by an earlier version are not read again for a git repository, and `acf-allow --revoke` does not find them, because it computes the new key. Delete them by hand from `~/.acf/approvals.json`.
- Run from Claude Code (`CLAUDE_CODE_CHILD_SESSION` is `1`), `acf-allow` without `--fingerprint` is refused. There are two ways through: run `acf-approval-status` and pass the fingerprint it prints as `--fingerprint <hex>`, or run `acf-allow` in your own terminal.

### Upgrading a host to the check-diff action (v0.3.4)

- Replace a pasted CI sketch running `acf-check-diff` with a workflow that checks out with `fetch-depth: 0` and runs `uses: IanDBallard/arch-compliance-for-superpowers/.github/actions/check-diff@v0.3.4` (`/acf-setup` step 8 prints it). The action installs the plugin and the TypeScript detectors itself; pass `host-setup: <command>` when host detectors need their own dependencies.
- Move a pre-commit `acf-check-diff` entry to a pre-push hook with the guarded command `/acf-setup` step 8 prints. It refuses when `acf-check-diff` is not installed unless the environment sets `ACF_PREPUSH_OPTIONAL=1`; set that only in an environment's own settings, where CI is the only gate.
- Releases are now tagged `v<version>`; pin the action to the tag of the plugin version you have installed.

### Upgrading a host to declared post-merge steps (v0.3.3)

- `/post-merge-housekeeping` now reads more host declarations from the doctrine's `## Post-merge`, each refining the one step that owns its concern: **pre-flight checks** (new step 2.2), a **plan record** (step 4), **tracking documents** with **closing rules** (step 5), a **filing rule** on the tracking target (steps 6 and 6.5), **post-deploy actions** on the post-merge CI bullet (new step 6.7, run only when verification passed) and **report fields** (step 8). The skill's `## Host declarations` table names each owner. Every declaration is optional; an absent plan record, filing rule or closing rule falls back to the old behaviour and is reported as `<rule>: not declared in ## Post-merge, portable rule applied`.
- Step 1 now writes one record, `post-merge verification: <value>` (`passed`, `failed`, `in progress`, or `not declared in ## Post-merge, skipped`), in place of `post-merge CI check: not declared …`. A CI workflow named on the post-merge CI bullet counts toward `passed`. Anything that read the old record string should read the new one.

### Upgrading a host to a strict judge and a shell-free TypeScript bridge (v0.3.2)

- The LLM judge (`acf-check-llm`) now requires the `violation` field in every reply, as a JSON boolean. A reply without it, or with `0`, `1`, a string or `null`, raises `JudgeResponseError` instead of reading as clean; only an explicit `false` means no finding. A run that passed on 0.3.1 because a model left the field out now fails loud. The judge prompt states the field is required.
- The TypeScript detector bridge now runs the `node` executable on tsx's JS entry point (named by `bin` in the pack's `node_modules/tsx/package.json`), never through a shell or an `npx`/`.cmd` shim, so a file name containing `&`, `|`, `^`, `%` or `"` can no longer change what runs on Windows. It needs `node` itself on `PATH` (a `.cmd`/`.bat` `node` is refused), and refuses loudly with the `npm ci` hint when tsx is not installed; `npx` is no longer used.

### Upgrading a host to comparable architecture reviews (v0.3.1)

- `/architecture-review` now dispatches every auditor group on one model, the most capable one available to the controller, and never on a cheaper tier to save cost. The report's header records it as `Auditor model:`. A report from 0.3.0 has no such line; compare its counts with a 0.3.1 run only knowing which model produced them.
- An auditor now finishes its whole surface: there is no triage cutoff, every pre-pass candidate is read at its line, and anything it could not examine is named in `errors` by path. The controller re-dispatches a partial group once, then splits its surface into slices and merges their payloads; a slice still partial after one retry marks the group FAILED. Counts can rise against a 0.3.0 baseline that came from a run with a cutoff; take a fresh `--update-baseline` after the first full 0.3.1 run.

### Upgrading a host to the architecture review port (v0.3.0)

- `/architecture-review` now runs a port of the origin repository's review and requires `config/architecture/review.yml`. Create it with `/acf-setup`, or write it by hand; every field is required, and a missing file fails loud and names `/acf-setup`.
- A mandate row's `auditor` is a rule id or a repository prompt path ending in `.md`. Rows that named `react-boundaries` now name `ui-logic-isolation`.
- A 0.2.x host's baseline lived at `docs/architecture/compliance_baseline.json`. To keep drift against it, set `baseline_path: docs/architecture/compliance_baseline.json` in `review.yml`; any other path starts with `no baseline`.

### Upgrading a host with host detectors (v0.2.5)

- Host detector rows (`detector: <path>.py:<callable>`) now run only with a per-user approval. Review the detector files, then run `acf-allow` in the repository; the approval is bound to the active host rows and their files, so run it again after any of them changes. One approval per checkout directory: the key is the resolved root, so each clone and each git worktree needs its own `acf-allow`.
- Add `--trusted-checkout` to the host's CI invocation of `acf-check-diff`; leave it out of pre-commit configuration. Without an approval or the flag, the diff gate refuses a registry that has host rows.
- The PostToolUse hook skips unapproved host rows with a notice and runs the built-ins; in hook mode every gate failure now exits 2.

### Upgrading a host installed before `--call-site` (v0.2.4)

- `acf-check-diff` now requires `--call-site {ci,precommit}`; add it to your pre-commit and CI configuration (omitting it exits 2 with a usage error).
- Registries copied from a profile before this release declare no `precommit` site on their `ast`/`guard` rows (typically `[ci, hook]`). Add `precommit` to each row you want checked in pre-commit, or your `--call-site precommit` run is refused ("selects no active" mandate, exit 1), never a silent pass.
- Set `status: unenforced` on any `partial` row whose detector or prompt does not exist yet; an active (`enforced` or `partial`) row naming a missing one is refused when the registry loads.
- Load-time refusals also cover a `call_sites` value outside `ci`, `precommit`, `hook`, `posttooluse`, `audit` (for example `pre-commit` is refused; use `precommit`), an active `ast`/`guard` row whose only site is `audit`, and an active non-built-in row that reuses a built-in mandate id (reserved).

## Friend success bar

After `/acf-setup` on a React repo: plant a Tier-1 violation → gate fails (`acf-check-diff --call-site precommit`, or the PostToolUse hook in Claude Code); fix it → gate passes — without reading Historic Mansions. Customize with `/acf-mandate`; audit with `/architecture-review`.

## License

[GPL-3.0-or-later](LICENSE).
