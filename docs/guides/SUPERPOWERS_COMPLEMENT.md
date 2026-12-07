# Superpowers Complement Guide

Architecture Compliance Framework (ACF) is a **cross-harness plugin** (Claude Code, Google Antigravity, and generic `AGENTS.md` / Agent-Skills harnesses) that complements [Superpowers](https://github.com/obra/superpowers). Superpowers owns workflow *shape* (planning, subagent dispatch, verification rituals). This plugin owns mandate *content*, enforcement gates, audit, and constraint injection.

## Install order

1. **Install Superpowers first** (Claude Code `/plugin install superpowers@claude-plugins-official`, Antigravity `superpowers@antigravity-plugins-partners` / `agy plugin install https://github.com/obra/superpowers`, or your Agent-Skills equivalent).
2. **Then** install this plugin:
   - **Claude Code:**
     ```text
     /plugin marketplace add IanDBallard/arch-compliance-for-superpowers
     /plugin install arch-compliance@arch-compliance-for-superpowers
     ```
   - **Antigravity** (choose one — never both, and never `agy plugin import`):
     - Register `<abs-path-to-clone>/plugins` in `~/.gemini/config/plugins.json`, **or**
     - Run `agy plugin install ./plugins/arch-compliance`.
   - **Generic Agent-Skills harness:** install `plugins/arch-compliance/skills/` into your harness's skills directory and install the `acf` Python package (`pip install -e ".[dev]"`).
   - **Cursor:** load the folder `plugins/arch-compliance` as a local Cursor plugin, then run `/acf-setup` in the host.
3. In the **host** repo, run `/acf-setup` (writes `config/architecture/` including `## Local verification`, `<host>/AGENTS.md` pointer, and `.acf/enabled` for Claude Code hooks).

Do not run `/acf-setup` until Superpowers is installed. ACF is a companion, not a replacement.

## Override contract

When both Superpowers and ACF are installed:

| Concern | Owner |
|---|---|
| Workflow skills (`writing-plans`, subagent dispatch, verification rituals) | Superpowers |
| Mandate registry, detectors, LLM judge, audit, constraint injection | This plugin |
| Plan location, DoD / `## Local verification` commands, fail-loud / no-shim expectations | **Host architecture + registry win** |

Where plugin defaults or injected constraints conflict with Superpowers generics, **host `ARCHITECTURE.md` + `config/architecture/mandates.yml` win**. In Claude Code, `SubagentStart` hooks inject that contract into subagents; on Antigravity and hookless harnesses, `<host>/AGENTS.md` points sessions to `config/architecture/ARCHITECTURE.md` (including `## Local verification`) and `config/architecture/mandates.yml`.

## Skills

| Skill | Role |
|---|---|
| `/acf-setup` | Detect languages/frameworks (`react-app`, `svelte-app`, `python-service`); copy or merge matching profile(s) into host `config/architecture/`; align `ARCHITECTURE.md` and `## Local verification`; wire `<host>/AGENTS.md`; write `.acf/enabled`; print pre-push/CI snippets; smoke `acf-check-diff`. |
| `/acf-mandate` | Add / edit / deprecate registry rows with schema validation. Does not generate detector code. |
| `/acf-approve` | Review host detector files and approve at a Claude Code permission prompt or in the user's own terminal with typed confirmation. |
| `/acf-coverage` | Read-only coverage adequacy, codebase-driven rule discovery, and gate redundancy / over-testing audit (consumes `acf-doctor --coverage --format json`). |
| `/architecture-review` | Tier-3 audit + optional baseline / drift report *(Claude Code subagent dispatch in v0.3.6)*. |
| `/adversarial-design-review` | Spec-stage adversarial review gate; the host declares `config/architecture/adr.yml` *(Claude Code subagent dispatch in v0.3.6)*. |
| `/responding-to-adversarial-review` | Answering a blocked adversarial-design-review gate run *(pairs with `/adversarial-design-review`)*. |
| `/post-merge-housekeeping` | Post-merge verification, worktree/branch teardown, doc reconciliation, and ADR ledger amendment *(Claude Code subagent / POSIX `sh` in v0.3.6)*. |

## Environment variables

Tier-2 LLM judge (`anthropic` by default, `gemini` supported) needs the active provider's key when any mandate is `status: enforced` and `detection: llm`:

| Variable | Purpose |
|---|---|
| `ACF_JUDGE_PROVIDER` | Judge provider: `anthropic` (default) or `gemini` (overridden by `--provider`) |
| `ACF_JUDGE_MODEL` | Optional model override (default: `claude-sonnet-4-6` for `anthropic`, `gemini-2.0-flash` for `gemini`; overridden by `--model`) |
| `ANTHROPIC_API_KEY` | Required API key when provider is `anthropic` |
| `GEMINI_API_KEY` | Preferred Gemini API key when provider is `gemini` |
| `GOOGLE_API_KEY` | Accepted Gemini API key when `GEMINI_API_KEY` is unset and provider is `gemini` |

If the active provider's key is unset (and no explicit judge provider is wired), the gate **hard-fails** — no silent skip of enforced LLM mandates and no cross-provider fallback.

Deterministic Tier-1 gates (`acf-check-diff`, PostToolUse) do not require these keys.

## Friend success bar (React)

A Claude Code, Antigravity, or Agent-Skills user who already has Superpowers should be able to:

1. Install this plugin.
2. Run `/acf-setup` on a React / TypeScript app (no Historic Mansions internals).
3. Plant a known Tier-1 violation (for example an empty `catch` that swallows errors).
4. See `python -X utf8 -m acf.cli_check_diff --call-site precommit` (or the PostToolUse hook in Claude Code) **fail**. `--call-site` is required and selects the rows that run.
5. Fix the violation and see the gate **pass**.
6. Optionally customize mandates with `/acf-mandate` and run `/architecture-review`.

That path is the ship bar for “friend can use this without reading HM.”

## Local development (this repo)

From the repository root:

```bash
pip install -e ".[dev]"
python -X utf8 -m acf.cli_check_diff --mode worktree --call-site precommit   # local working-tree diff
python -X utf8 -m acf.cli_check_diff --base origin/main --call-site ci       # CI scope locally: diff vs merge-base
pytest
```

CI, here and in hosts, runs the check-diff action (`.github/actions/check-diff`).

Claude Code plugin hooks live under `plugins/arch-compliance/hooks/hooks.json` and invoke `python` — ensure `python` on PATH is Python 3.11+ with the `acf` package installed. Cursor ships approval deny hooks under `plugins/arch-compliance/hooks/hooks-cursor.json` (deny agent-side approval acts; typed terminal `acf-allow` remains the approval). On Antigravity and other harnesses without approval hooks, `<host>/AGENTS.md` + clean-tree `## Local verification` `acf-check-diff` runs + `pre-push` + CI carry enforcement. In Claude Code, the SubagentStart and PostToolUse hooks are a true no-op until the host has `.acf/enabled`; the PreToolUse approval prompt is the exception and guards the per-user approval store in every repository; with that marker present, a missing `config/architecture/mandates.yml` or missing Python deps fail loud. The PostToolUse gate exits 2 on `BLOCK` findings and on gate failures so Claude receives them as blocking feedback. Host detectors run only with a per-user approval (given at a Claude Code permission prompt or in the user's own terminal with typed confirmation through `acf-approve`, after the agent posts a review of the detector files); `acf-check-diff` also accepts `--trusted-checkout`, which CI passes because the workflow file is the opt-in (the check-diff action passes it by default). Without an approval the Claude PostToolUse hook skips host rows with a notice and the diff gate refuses. Enforcement follows the host registry: `unenforced` rows never gate; `enforced` and `partial` both gate (`partial` means incomplete coverage, not advisory-only), and a row gates only at the call sites it declares (a `[ci]`-only row is not reported by the PostToolUse hook). Severity comes from the row. Detectors emit raw findings; only registry `exemption_tokens` suppress via inline `# token: reason` / `// token: reason` comments.

## Related docs

- Design: [`docs/design/ARCH_COMPLIANCE_FOR_SUPERPOWERS.md`](../design/ARCH_COMPLIANCE_FOR_SUPERPOWERS.md)
- Implementation plan: [`docs/plans/PLAN_ARCH_COMPLIANCE_FOR_SUPERPOWERS.md`](../plans/PLAN_ARCH_COMPLIANCE_FOR_SUPERPOWERS.md)
