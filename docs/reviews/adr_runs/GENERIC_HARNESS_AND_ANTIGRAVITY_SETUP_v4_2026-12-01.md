# Adversarial design review — full detail

Spec: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md` @ `5582c7e6580f75c97027779b4c5ad777a9f0c727`
Kinds: defect, feature
Outcome: **CLEARED_WITH_ABSORPTIONS**
Claims: 42 · Reviewers: 4 · Converged: 0

## Absorptions

- IDENTICAL: 'AGENTS.md (repository root)' shares responsibility 'own repository session-process instructions' with CLAUDE.md:1-40 — Move canonical session-process rules into root AGENTS.md and collapse CLAUDE.md to @AGENTS.md (already specified in section 5.2)

## refuter

### Claim verdicts

#### C1 — SURVIVED
- evidence: `pyproject.toml:18-22, plugins/arch-compliance/python/acf/repo.py:19-42, plugins/arch-compliance/python/acf/judge.py:22-27, plugins/arch-compliance/python/acf/judge.py:89-100`
- reasoning: Verified pyproject.toml:18-22 registers acf-allow, acf-approval-status, acf-check-diff, and acf-check-llm; acf.repo:19-42 defines all host layout constants (STORE_REL, CONFIG_DIR, MANDATES_REL, ARCH_REL, ADR_REL, RATCHET_BASELINE_REL, REVIEW_REL, ENABLED_REL); acf.judge:22-27 and :89-177 implement AnthropicProvider and GeminiProvider via httpx; and git grep across plugins/arch-compliance/python/ found no Claude-specific API calls (only the CLAUDE_CODE_CHILD_SESSION env check at cli_allow.py:55).

#### C2 — SURVIVED
- evidence: `CLAUDE.md:1-40, plugins/arch-compliance/skills/acf-setup/SKILL.md:93-210, plugins/arch-compliance/skills/acf-setup/SKILL.md:306`
- reasoning: Confirmed AGENTS.md does not exist at repo root (Test-Path False), CLAUDE.md:1-40 holds all session-process overrides, acf-setup/SKILL.md:306 lists only mandates.yml, ARCHITECTURE.md, review.yml, and .acf/enabled, and git grep for AGENTS.md and 'Local verification' under plugins/arch-compliance/skills/ returned 0 matches.

#### C3 — SURVIVED
- evidence: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:267-273, docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:498-503, docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:588-591, C:/Users/iball/.gemini/antigravity/brain/371a1adc-5fd9-43bf-a88b-18ef620af38a/scratch/docs/rules.md:17-21`
- reasoning: Verified antigravity_probe.out:267-273 records tool_names_called: ['run_command'], agents_sentinel_loaded: true, and claude_sentinel_loaded: false; antigravity_probe.py:498-503 and :523-528 confirm both AGENTS.md and CLAUDE.md were seeded with distinct sentinels and tool reads were forbidden; and fetched Antigravity rules.md:17-21 lists AGENTS.md, GEMINI.md, and .agents/rules/*.md without CLAUDE.md.

#### C4 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/detectors/typescript_bridge.py:20, plugins/arch-compliance/hooks/posttooluse_gate.py:38-42`
- reasoning: Confirmed typescript_bridge.py:20 computes _PACK_ROOT = Path(__file__).resolve().parents[3] / 'detectors' / 'typescript' relative to the imported acf package, while posttooluse_gate.py:38-42 prepends its own plugin directory's python/ folder to sys.path before importing acf.

#### C5 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_allow.py:54-96, plugins/arch-compliance/python/acf/cli_allow.py:99-108, plugins/arch-compliance/tests/test_cli_allow.py:199-200, plugins/arch-compliance/tests/conftest.py:18`
- reasoning: Confirmed cli_allow.py:54-65 only gates on CLAUDE_CODE_CHILD_SESSION == '1' and proceeds directly to resolve_repo and write_approval (lines 67-90) or _revoke (lines 99-108) with no stdin confirmation. Independently corroborated by test_cli_allow.py:199-200 succeeding with CLAUDE_CODE_CHILD_SESSION unset (conftest.py:18) and no stdin mock.

#### C6 — SURVIVED
- evidence: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:13-37, docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:56-60, docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:316-392, docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:428-451`
- reasoning: Verified every recorded field in antigravity_probe.out:13-37 and :56-60 (devnull_stdin_isatty/stdout_isatty true, devnull_readline '', empty_pipe_subprocess stdin_readline '', stdin_GetConsoleMode false, conin_device_isatty true, MinTTY option, piped_stdio_confirmation stdout_line_buffering false with matched true) and audited the generating code in antigravity_probe.py:316-392 and :428-451.

#### C7 — SURVIVED
- evidence: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:221-262, plugins/arch-compliance/hooks/approval_prompt.py:51-64, plugins/arch-compliance/hooks/posttooluse_gate.py:241-251, plugins/arch-compliance/hooks/hooks.json:4-16`
- reasoning: Verified antigravity_probe.out:221-262 records onFailure stripped (present at hooks/hooks.json:12), Bash mapped to run_command, SubagentStart skipped, and exit 0 on Antigravity payloads. Independently confirmed in live hook code that approval_prompt.py:51-64 reads top-level tool_name/tool_input (returning False -> exit 0 on nested toolCall) and posttooluse_gate.py:241-251 reads top-level tool_input (collecting 0 paths -> exit 0 'no findings' despite .acf/enabled and planted violation in antigravity_probe.py:496-511).

#### C8 — SURVIVED
- evidence: `docs/design/HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md:146-151, plugins/arch-compliance/hooks/approval_prompt.py:29-35, plugins/arch-compliance/hooks/hooks.json:4-16, docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:164-167`
- reasoning: Confirmed Claude Code's PreToolUse hook (hooks.json:4-16, approval_prompt.py:29-35) is not loaded by native Antigravity plugins (antigravity_probe.out:164-167), leaving all listed bypass/direct-write paths unguarded by any PreToolUse hook outside Claude Code, making the residual strictly wider than HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md:146-151 as explicitly stated in §4.

#### C9 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/diff.py:109, plugins/arch-compliance/python/acf/diff.py:138-149, plugins/arch-compliance/skills/acf-setup/SKILL.md:266-269`
- reasoning: Verified acf-setup/SKILL.md:266-269 documents working-tree vs committed-diff drift and stale origin/<default-branch>, diff.py:109 calls git diff --name-only --diff-filter=ACMR without -z, and diff.py:128,138-149 uses splitlines() and skips '+++'-prefixed lines.

#### C10 — SURVIVED
- evidence: `plugins/arch-compliance/skills/acf-setup/SKILL.md:216, plugins/arch-compliance/python/acf/cli_check_diff.py:91-102, .github/actions/check-diff/action.yml:132-133`
- reasoning: Verified cli_check_diff.py:91-102 scopes execution to sites = frozenset({args.call_site}), raises AcfInputError ('selects no active ast or guard mandate') when no active ast/guard row declares that site, and skips require_approval only under --trusted-checkout (passed by .github/actions/check-diff/action.yml:132-133, omitted in pre-push at acf-setup/SKILL.md:252).

#### C11 — SURVIVED
- evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:106-124, plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:196-220, plugins/arch-compliance/skills/architecture-review/SKILL.md:185, plugins/arch-compliance/skills/acf-mandate/SKILL.md:88-105, plugins/arch-compliance/skills/acf-approve/SKILL.md:12-29`
- reasoning: Audited all six skills: acf-mandate, acf-approve, and acf-setup (with §5.3-§5.4 edits) contain no Claude-only subagent dispatch or POSIX-only shell steps, whereas adversarial-design-review/SKILL.md:196-220 requires synchronous return values and per-dispatch tool allowlists, architecture-review/SKILL.md:185 requires per-dispatch auditor_model and Read/Grep/Glob allowlist, and post-merge-housekeeping/SKILL.md:66-70,:106-124 embeds POSIX sh (default_branch=$(...), [ -z ], awk, sed) and synchronous subagent collection.

#### C12 — SURVIVED
- evidence: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:38-54, docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:394-426, plugins/arch-compliance/python/acf/detectors/typescript_bridge.py:120-126`
- reasoning: Verified antigravity_probe.out:38-54 and antigravity_probe.py:394-426 confirm default subprocess._text_encoding() is 'cp1252', python -X utf8 sets utf8_mode=1 and subprocess._text_encoding()='utf-8' with child_python_utf8_mode=0, and PYTHONUTF8=1 sets child_python_utf8_mode=1. Verified typescript_bridge.py:120-126 calls subprocess.run(..., text=True) with no encoding parameter, so -X utf8 covers its node subprocess.

#### C13 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/approval.py:114-115, plugins/arch-compliance/python/acf/approval.py:175-177, C:/Users/iball/.gemini/antigravity/brain/371a1adc-5fd9-43bf-a88b-18ef620af38a/scratch/docs/sandbox.md:26-31, C:/Users/iball/.gemini/antigravity/brain/371a1adc-5fd9-43bf-a88b-18ef620af38a/scratch/docs/sandbox.md:147-148`
- reasoning: Verified in sandbox.md:26-31, :63, :124, and :147-148 that App Default/Auto enable the sandbox, unmounted user-profile paths are inaccessible, and CLI v1.5.7+ defaults agentMode to 'auto' while enableTerminalSandbox defaults to false. Independently verified approval.py:114-115,175-177 and inspected CPython pathlib._abc._IGNORED_ERRNOS (['ENOENT', 'ENOTDIR', 'EBADF', 'WSAELOOP']), confirming Path.is_file() returns False on ENOENT (-> MISSING) and raises PermissionError on EACCES/EPERM.

#### C14 — SURVIVED
- evidence: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:91-145, docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:80-141, plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:493-501`
- reasoning: Verified antigravity_probe.out:91-145 matches all cited numbers (25,901 and 28,548 pre-split; 21,940 and 23,051 post-split CRLF; gate_verification_pass_lines [410, 420]; housekeeping_keeps_when_not_to_use true) and verified the split transformation in antigravity_probe.py:80-141 against live SKILL.md line ranges.

#### C15 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:226-229, plugins/arch-compliance/python/acf/judge.py:25, config/architecture/ARCHITECTURE.md:281-286, docs/design/PLUGIN_SELF_HOSTING_AND_DOCTRINE.md:559-560`
- reasoning: Verified ARCHITECTURE.md:226-229 records DEFAULT_PROVIDER = 'anthropic' (matching judge.py:25), and both ARCHITECTURE.md:281-286 and PLUGIN_SELF_HOSTING_AND_DOCTRINE.md:559-560 track the typescript_bridge.py UTF-8 decoding fix as §9 follow-up 1.

#### C16 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:180-188, plugins/arch-compliance/skills/acf-approve/SKILL.md:21, plugins/arch-compliance/python/acf/cli_allow.py:54-90, docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:164-167`
- reasoning: Verified every link in the causal chain: acf-approve/SKILL.md:21 tells the agent to run 'acf-allow --fingerprint <hex>'; Antigravity ignores hooks/hooks.json (antigravity_probe.out:164-167) and sets CLAUDE_CODE_CHILD_SESSION to null (:7,:283); cli_allow.py:54-90 checks only CLAUDE_CODE_CHILD_SESSION == '1' and writes ~/.acf/approvals.json without confirmation; breaching ARCHITECTURE.md:185-186 ('the user's answer is the approval').

#### C17 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_allow.py:54-90, CLAUDE.md:38, plugins/arch-compliance/skills/acf-setup/SKILL.md:40-41, plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:106-124, docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:91-99`
- reasoning: Independently verified all five gaps in §1.1 against live code and probe outputs: unconfirmed cli_allow (cli_allow.py:54-90), missing .antigravity-plugin/plugin.json and fail-open import (antigravity_probe.out:221-262), two >24,000-byte SKILL.md bodies (antigravity_probe.out:91-99), CLAUDE.md:38 POSIX PYTHONUTF8=1 and absent root/host AGENTS.md and Local verification, and Claude-shaped setup/review/housekeeping contracts.

#### C18 — SURVIVED
- evidence: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:91-99, plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:1-488, plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:1-501`
- reasoning: Independently measured all seven plugins/arch-compliance/skills/*/SKILL.md bodies at f509fe9 in Python: only adversarial-design-review (25,421 LF / 25,905 CRLF bytes) and post-merge-housekeeping (28,055 LF / 28,552 CRLF bytes) exceed 24,000 bytes (next largest is acf-setup at 20,300 LF / 20,617 CRLF bytes), matching agy plugin validate's 24,000-byte truncation warnings at antigravity_probe.out:91-99.

#### C19 — SURVIVED
- evidence: `CLAUDE.md:1-40, plugins/arch-compliance/tests/test_adr_skill_prose.py:31-39, tests/test_self_host.py:33-61`
- reasoning: Ran git grep -n 'CLAUDE\.md' excluding docs/{reviews,plans,design}: the only hits are CLAUDE.md:1 itself and the FORBIDDEN lists in test_adr_skill_prose.py:32 and test_review_packs.py:18. No test, script, hook, skill, doctrine rule, or workflow reads CLAUDE.md's body, and §5.2 moves all 40 lines into root AGENTS.md.

#### C20 — SURVIVED
- evidence: `plugins/arch-compliance/tests/test_cli_allow.py:22, plugins/arch-compliance/tests/test_cli_approval_status.py:14, plugins/arch-compliance/tests/conftest.py:10-19, .github/actions/check-diff/action.yml:132-133`
- reasoning: Ran git grep -n 'acf-allow\|cli_allow' across tests/, scripts/, .github/, plugins/arch-compliance/python/, and plugins/arch-compliance/hooks/: no non-interactive caller exists outside plugins/arch-compliance/tests/ (where only test_cli_allow.py:22 and test_cli_approval_status.py:14 import acf.cli_allow, both covered by conftest.py:10-19). CI uses --trusted-checkout (.github/actions/check-diff/action.yml:132-133).

#### C21 — SURVIVED
- evidence: `plugins/arch-compliance/tests/test_adr_skill_invariants.py:105-156, plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:359-362, plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:493-501, config/architecture/ARCHITECTURE.md:253-255`
- reasoning: Simulated both splits in Python and verified every required string in test_adr_skill_invariants.py:52-163 still passes (HK missing: [], Gate missing: []; _response_, (int(N),, and dispatch_commit_sha remain in post-merge-housekeeping/SKILL.md:359-362). Verified ## When NOT to use (:493-501) stays in SKILL.md, no python code block is extracted, and the only tracked SKILL.md:<line> reference affected (ARCHITECTURE.md:254) and test_adr_ledger.py:137-138 comment are updated in §5.5.

### Unanchored findings


### Looked for but did not find

- Any test, script, hook, skill, workflow, or doctrine consumer outside FORBIDDEN lists that reads or parses CLAUDE.md's body (git grep -n 'CLAUDE\.md')
- Any non-interactive caller of acf-allow or acf.cli_allow outside plugins/arch-compliance/tests/ (git grep across tests/, scripts/, .github/, plugins/arch-compliance/python/, plugins/arch-compliance/hooks/)
- Any required substring in test_adr_skill_invariants.py (test_housekeeping_skill_invariants or test_gate_names_the_pre_dispatch_stop_and_the_ledger_reread) removed by extracting adversarial-design-review/SKILL.md:327-360,474-488 or post-merge-housekeeping/SKILL.md:36-51,377-396,466-492
- Any tracked SKILL.md:<line> reference outside docs/reviews/, docs/plans/, and docs/design/ broken by the skill splits beyond config/architecture/ARCHITECTURE.md:254 and config/architecture/ARCHITECTURE.md:311 (both updated in §5.5)
- Any third plugins/arch-compliance/skills/*/SKILL.md body exceeding 24,000 bytes (LF or CRLF) at f509fe9
- Any suppression of PermissionError (EACCES/EPERM) in CPython pathlib.Path.is_file() (pathlib._abc._IGNORED_ERRNOS contains only ENOENT, ENOTDIR, EBADF, WSAELOOP)

## compliance

### Claim verdicts

#### C22 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:302-333; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:200-215; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:289-299; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:326; plugins/arch-compliance/hooks/constraints_template.md:4-5; plugins/arch-compliance/hooks/approval_prompt.py:37-40; plugins/arch-compliance/python/acf/cli_allow.py:59-64`
- reasoning: ## Single point of definition (ARCHITECTURE.md:302-333) requires a single canonical definition for shared operations, constants, or decision procedures, with unavoidable multi-surface copies explicitly recorded. The design makes <host>/AGENTS.md a three-bullet pointer (spec:289-295), keeps ARCHITECTURE.md as sole owner of ## Local verification (spec:299) and ## Release discipline (spec:212-215), replaces CLAUDE.md with @AGENTS.md (spec:206-210), replaces split SKILL.md blocks with bare pointers to reference.md (spec:268-278), shares acf.approval.APPROVAL_CHANNEL_TEXT between approval.py and posttooluse_gate.py (spec:250-257), and explicitly records all five remaining intentional multi-surface copies (manifest metadata/version parity, host-doctrine-wins pointer, subagent mandate propagation, local diff-gate pointers, and context-specific approval literals in approval_prompt.py:38 and cli_allow.py:60) alongside the updated Step 4 npm ci note and Step 6 anchor-check line reference (spec:326).

#### C23 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:180-193; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:223-248; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:322; plugins/arch-compliance/hooks/approval_prompt.py:32-68; plugins/arch-compliance/python/acf/cli_allow.py:54-65`
- reasoning: The §5.5 replacement for **Trust boundary.** (spec:322) preserves ARCHITECTURE.md:180-185, :186-188, and :189-193, keeps the normative rule 'the user's answer is the approval' across both channels, accurately states that approval_prompt.py runs regardless of CLAUDE_CODE_CHILD_SESSION (confirmed: approval_prompt.py:1-103 never reads os.environ) and matches Bash/PowerShell on ('acf-allow', 'acf.cli_allow', 'approvals.json') vs file-edit tools on 'approvals.json' only (approval_prompt.py:32-62), and matches §5.3's cli_allow.py behavior (requiring --fingerprint/--revoke when CLAUDE_CODE_CHILD_SESSION == '1', and flushing stdout + requiring typed <fingerprint[:8]> or 'revoke' on sys.stdin outside it, spec:223-248).

#### C24 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:288-300; pyproject.toml:3; plugins/arch-compliance/.claude-plugin/plugin.json:3; scripts/check_installed_skills.py:27-38; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:212-215; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:325`
- reasoning: ## Release discipline (ARCHITECTURE.md:288-300) requires bumping the version on skill prose changes, byte-checking installed gate skills before runs, and tagging the merge commit v<version> on main. The design bumps 0.3.5 to 0.3.6 across pyproject.toml:3, .claude-plugin/plugin.json:3, and the new .antigravity-plugin/plugin.json (spec:314-316), pins three-way parity in test_antigravity_plugin.py (spec:357), defines mutually exclusive <INSTALL_PATH> and linked-worktree remedies for Claude Code, agy plugin install, and live-clone plugins.json (spec:212-215; check_installed_skills.py:27-38 uses rglob('*') so the new reference.md files are automatically byte-checked), keeps the v<version> tag duty, and updates the 'No row' line accurately (spec:325).

#### C25 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:195-235; plugins/arch-compliance/skills/acf-setup/SKILL.md:216; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:167; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:289-299`
- reasoning: ## Declared, never defaulted (ARCHITECTURE.md:195-235) forbids substituting defaults for host-declared values and requires any package defaults outside the rule to be recorded. The design introduces no new default for any host declaration: <host>/AGENTS.md duplicates no host paths, default-branch literals, or active-row snapshots (spec:290-294); ## Local verification in <host>/config/architecture/ARCHITECTURE.md is offered on user confirmation only after Step 8's CLI probe (acf-setup/SKILL.md:216) confirms active rows for each site (spec:299); and ACF_JUDGE_PROVIDER defaults remain unchanged as already recorded at ARCHITECTURE.md:226-229 (spec:167).

#### C26 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:239-255; plugins/arch-compliance/tests/test_adr_skill_prose.py:16-22; plugins/arch-compliance/tests/test_adr_skill_prose.py:73-79; plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:327-360; plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:443-453; docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:140-143`
- reasoning: Appending GATE / 'reference.md' and HOUSEKEEPING / 'reference.md' to FILES in test_adr_skill_prose.py:16-22 keeps all extracted prose from adversarial-design-review/SKILL.md and post-merge-housekeeping/SKILL.md checked by test_the_prose_names_no_origin_host (test_adr_skill_prose.py:73-79), satisfying ## Prose names no host (ARCHITECTURE.md:239-247). Extracting 34 lines (SKILL.md:327-360) and inserting 1 pointer line shifts the verification-pass paragraph from SKILL.md:443-453 to :410-420 (independently verified in antigravity_probe.out:140-143), and no LedgerRow or LedgerAmendment field or persistence contract changes, satisfying ## Frozen ledger format (ARCHITECTURE.md:249-255).

#### C27 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:26-66; config/architecture/ARCHITECTURE.md:115-139; config/architecture/ARCHITECTURE.md:257-286; config/architecture/ARCHITECTURE.md:341-352; plugins/arch-compliance/python/acf/approval.py:84-88; plugins/arch-compliance/hooks/posttooluse_gate.py:135; tests/test_self_host.py:17; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:223-257; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:303-310`
- reasoning: Verified against all eight doctrine sections: (1) ## Fail loud: _read_confirmation fails closed on mismatch or EOF (spec:223-247) with no swallowed exceptions; (2) ## No shims: no hasattr probing, type escape hatches, or Antigravity hook shims; (3) ## POSIX paths: no str(path) serialized to YAML/JSON, and new tests use .as_posix() (spec:344, :358); (4) ## One owner for host paths: acf.repo and RepoTree remain sole owners and test_self_host.py reuses ARCH_REL and MANDATES_REL (tests/test_self_host.py:17, spec:358); (5) ## Live consumers: APPROVAL_CHANNEL_TEXT is consumed by approval.py:192-194 and posttooluse_gate.py:158-161, and _read_confirmation is consumed by main and _revoke in cli_allow.py (spec:223-257); (6) ## No completeness claims: §5.5 backs its tree sweep with five explicit git grep recipes and disclaims completeness (spec:303-310), and §6.1 cites an AST sweep over git ls-files '*.py' (spec:337); (7) ## Declared text decoding: no new runtime subprocess calls are added, and new text=True test subprocesses declare encoding='utf-8' (spec:344); (8) ## High-frequency misses: all six items in ARCHITECTURE.md:345-352 are satisfied.

### Unanchored findings


### Looked for but did not find

- All governing sections of config/architecture/ARCHITECTURE.md are named in the spec header (spec:25); unstated_mandates is empty.
- ## Build artifacts (ARCHITECTURE.md:68-70): checked file list in §0 and §5 — no dist/ or build/ artifacts staged or created.
- ## Fail-loud ratchet (ARCHITECTURE.md:72-78): unenforced in config/architecture/mandates.yml:94 and not touched by this design.
- ## Façade sinks (ARCHITECTURE.md:80-86): unenforced in config/architecture/mandates.yml:110 (no index.yml façade) and not touched by this design.
- ## FSM transitions (ARCHITECTURE.md:88-94): unenforced in config/architecture/mandates.yml:126; spec:26 confirms no state-machine surface and ApprovalState (acf/approval.py:51-56) is unchanged.
- ## Soft fail-loud smells (ARCHITECTURE.md:96-99): checked cli_allow.py confirmation logic (spec:223-248) — fails closed on EOF/mismatch with no silent fallback.
- ## React boundaries (ARCHITECTURE.md:101-107): unenforced in config/architecture/mandates.yml:49 (no React app) and not touched by this design.
- ## One base exception (ARCHITECTURE.md:109-113): checked §5.3 — no new exception classes are added.
- ## Scoped refactor (ARCHITECTURE.md:335-339): checked §5 and §9 — changes stay within generic harness setup, Antigravity manifest/skill-size fixes, and cli_allow confirmation; unrelated debt and future Antigravity subagent/PowerShell work are explicitly deferred to §9.
- ## Post-merge (ARCHITECTURE.md:354-365): host operational declarations are untouched and remain valid.
- Governing principles (docs/design/ARCH_COMPLIANCE_FOR_SUPERPOWERS.md:43-51): checked registry-as-spine (all mandates.yml arch_anchor headings remain intact in ARCHITECTURE.md) and Superpowers override contract (preserved in spec:9, root AGENTS.md, and <host>/AGENTS.md bullet 1).

## sweeper

### Claim verdicts

#### C28 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_allow.py:55, plugins/arch-compliance/hooks/approval_prompt.py:84, plugins/arch-compliance/python/acf/cli_check_llm.py:59`
- reasoning: Grepped stdin, input(, readline, and CLAUDE_CODE_CHILD_SESSION across plugins/arch-compliance/python/, plugins/arch-compliance/hooks/, and scripts/. No interactive confirmation helper exists anywhere else (the only other stdin reads are hook JSON payloads in approval_prompt.py:84, inject_constraints.py:143, posttooluse_gate.py:220 and diff text in cli_check_llm.py:59), and cli_allow.py:55 is the sole runtime check of CLAUDE_CODE_CHILD_SESSION. Binding in_claude_child once in main and passing require_confirm=not in_claude_child into _revoke adds one confirmation helper without forking the session decision.

#### C29 — SURVIVED
- evidence: `plugins/arch-compliance/skills/acf-setup/SKILL.md:143-177, plugins/arch-compliance/hooks/constraints_template.md:4-5, docs/guides/SUPERPOWERS_COMPLEMENT.md:32-34`
- reasoning: Verified /acf-setup Steps 6/6b (acf-setup/SKILL.md:134-177) and Step 8 (acf-setup/SKILL.md:212-272). Step 6c writes a three-bullet pointer in <host>/AGENTS.md that explicitly forbids duplicating spec/plan paths, origin/<default-branch>, or active-row snapshots, and Step 8 writes ## Local verification into <host>/config/architecture/ARCHITECTURE.md (already the sole owner per SUPERPOWERS_COMPLEMENT.md:32-34) using only sites confirmed active by Step 8's CLI probe (acf-setup/SKILL.md:216). Bullet 1 overlaps constraints_template.md:4-5 only at the pointer level for hookless harnesses and is recorded under ## Single point of definition in section 5.5.

#### C30 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/approval.py:190-196, plugins/arch-compliance/hooks/posttooluse_gate.py:157-161, plugins/arch-compliance/hooks/approval_prompt.py:37-40, plugins/arch-compliance/python/acf/cli_allow.py:59-63`
- reasoning: Grepped 'permission prompt', 'own terminal', and 'Never approve another way' across plugins/arch-compliance/python/, plugins/arch-compliance/hooks/, and scripts/. The only runtime approval-channel literals are approval.py:193 (require_approval), posttooluse_gate.py:160 (notice), approval_prompt.py:38-39 (_DENY_REASON, stdlib + acf.repo only), and cli_allow.py:60-62 (Claude child-session missing---fingerprint refusal). Placing APPROVAL_CHANNEL_TEXT beside HELPER_LIMIT at approval.py:84-88 unifies the first two, and the remaining two are recorded in section 5.5.

#### C31 — SURVIVED
- evidence: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:327-360, plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:36-51, plugins/arch-compliance/tests/test_adr_skill_invariants.py:17-50, plugins/arch-compliance/tests/test_adr_skill_prose.py:16-22, tests/test_self_host.py:17`
- reasoning: Checked all five extracted blocks (adversarial-design-review/SKILL.md:327-360,474-488 and post-merge-housekeeping/SKILL.md:36-51,377-396,466-492) against the replacement lines in section 5.4: all five are bare pointers with no parenthetical restatement of moved rules. Checked section 6 against existing test modules: test_cli_allow.py:184-204, test_hooks.py:545-561, test_adr_skill_invariants.py:17-24,44-50, test_adr_skill_prose.py:16-22, and tests/test_self_host.py:17 are widened in place reusing existing helpers/constants, and test_antigravity_plugin.py pins three-way file-to-file version parity without hardcoding '0.3.6'.

#### C32 — SURVIVED
- evidence: `plugins/arch-compliance/hooks/approval_prompt.py:4-5, config/architecture/ARCHITECTURE.md:254, config/architecture/ARCHITECTURE.md:311, plugins/arch-compliance/tests/test_adr_ledger.py:137-138, SECURITY.md:10, scripts/check_installed_skills.py:5-6`
- reasoning: Re-ran all five grep recipes from section 5.5 across the tracked tree (excluding docs/reviews, docs/plans, docs/design). Every live hit requiring update—including approval_prompt.py:4-5, ARCHITECTURE.md:254 and :311, test_adr_ledger.py:137-138, SECURITY.md:10, scripts/check_installed_skills.py:5-6, pyproject.toml:3, .claude-plugin/plugin.json:3-4, CLAUDE.md:1-40, README.md, and docs/guides/SUPERPOWERS_COMPLEMENT.md—is accounted for in sections 5.1-5.5, and the explicitly excluded hits (hooks.json, inject_constraints.py, .claude-plugin/marketplace.json:10, action.yml, acf-mandate/SKILL.md:43,139, README.md:116-163 historical notes, and test_adr_ledger.py:94 historical comment) remain accurate.

#### C33 — SURVIVED
- evidence: `docs/design/HOST_DETECTOR_LOCAL_APPROVAL.md:72, docs/design/HOST_DETECTOR_LOCAL_APPROVAL.md:140-141, docs/design/HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md:379, docs/design/POST_MERGE_HOST_STEPS.md:109-112, docs/design/PLUGIN_SELF_HOSTING_AND_DOCTRINE.md:333-349`
- reasoning: Swept all 11 prior specs in docs/design/ by status and topic (CLAUDE.md, PYTHONUTF8, plugin.json, acf-allow, --revoke, permission prompt, Host declarations, dispatch_commit_sha, Rationalizations, Failure modes). Every contradicted clause across ARCH_COMPLIANCE_FOR_SUPERPOWERS.md, HOST_DETECTOR_LOCAL_APPROVAL.md, HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md, PLUGIN_SELF_HOSTING_AND_DOCTRINE.md, POST_MERGE_HOUSEKEEPING_SKILL.md, POST_MERGE_HOST_STEPS.md, and CHECK_DIFF_HOST_WIRING.md is explicitly named in the Supersedes block; ADR_GATE_HOST_CONTRACT.md, ARCHITECTURE_REVIEW_PORT.md, HOST_DETECTOR_EXTENSION_POINT.md, and LLM_JUDGE_PROVIDER_NEUTRAL.md contain no contradicted clauses.

#### C34 — SURVIVED
- evidence: `plugins/arch-compliance/tests/test_cli_approval_status.py:14, plugins/arch-compliance/tests/conftest.py:10-19, plugins/arch-compliance/tests/test_adr_skill_invariants.py:113-156, plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:359-360`
- reasoning: Grepped cli_allow across plugins/arch-compliance/tests/ and tests/; only test_cli_allow.py:22 and test_cli_approval_status.py:14 import acf.cli_allow (both governed by plugins/arch-compliance/tests/conftest.py:10-19). Checked every string assertion in test_adr_skill_invariants.py and test_adr_skill_prose.py against the moved blocks: _response_ and (int(N), remain in post-merge-housekeeping/SKILL.md:359-360 (inside the Python code block), 'the plan record (step 4)' remains in post-merge-housekeeping/SKILL.md:3 (frontmatter description), and '## Host declarations' remains as the section heading above the pointer; no existing test asserts text or headings moved out of either SKILL.md beyond section 6.2's updates.

### Unanchored findings


### Looked for but did not find

- Existing interactive stdin confirmation helper or second CLAUDE_CODE_CHILD_SESSION check (searched: stdin, input(, readline, CLAUDE_CODE_CHILD_SESSION across plugins/arch-compliance/python/, plugins/arch-compliance/hooks/, scripts/)
- Unaccounted runtime approval-channel literals (searched: 'permission prompt', 'own terminal', 'Never approve another way', 'acf-allow' across plugins/arch-compliance/python/, plugins/arch-compliance/hooks/, scripts/)
- Missed SKILL.md:<n> line references or version/env/hook references (re-ran all five section 5.5 grep recipes across the tracked tree excluding docs/reviews, docs/plans, docs/design)
- Additional test modules importing acf.cli_allow or asserting text moved out of adversarial-design-review/SKILL.md and post-merge-housekeeping/SKILL.md (searched: cli_allow, SKILL.md, post-merge-housekeeping, adversarial-design-review across plugins/arch-compliance/tests/ and tests/)
- Unnamed contradictions in approved specs under docs/design/ (searched: Status:, CLAUDE.md, PYTHONUTF8, installed_plugins, plugin.json, acf-allow, --revoke, permission prompt, own terminal, CLAUDE_CODE_CHILD_SESSION, Host declarations, dispatch_commit_sha, Rationalizations, Predictor definitions, Failure modes across docs/design/*.md)

### Relationships

- ADJACENT: `plugins/arch-compliance/.antigravity-plugin/plugin.json` — responsibility `declare plugin metadata and version for an external harness loader` — existing `plugins/arch-compliance/.claude-plugin/plugin.json:1-11`
  - resolution: Pin file-to-file version and shared metadata parity in plugins/arch-compliance/tests/test_antigravity_plugin.py and record under config/architecture/ARCHITECTURE.md ## Single point of definition
  - non-merge: Claude Code (.claude-plugin/plugin.json) and Antigravity (.antigravity-plugin/plugin.json) require separate provider manifest paths and JSON schemas; parity is pinned by test rather than merged.
- ADJACENT: `acf.cli_allow._read_confirmation` — responsibility `obtain explicit user confirmation before mutating ~/.acf/approvals.json` — existing `plugins/arch-compliance/hooks/approval_prompt.py:83-99`
  - resolution: Keep approval_prompt.py for Claude Code PreToolUse interception and _read_confirmation for terminal/unhooked acf-allow runs
  - non-merge: approval_prompt.py is a Claude Code PreToolUse hook that prompts before command execution, whereas _read_confirmation guards non-Claude-child invocations where no PreToolUse hook runs.
- ADJACENT: `<host>/AGENTS.md bullet 1 (written by /acf-setup Step 6c)` — responsibility `state that host ARCHITECTURE.md and mandates.yml override generic Superpowers defaults` — existing `plugins/arch-compliance/hooks/constraints_template.md:4-5`
  - resolution: Keep both pointer lines and record the intentional multi-surface copy under config/architecture/ARCHITECTURE.md ## Single point of definition
  - non-merge: constraints_template.md is injected into Claude Code subagents by SubagentStart, whereas <host>/AGENTS.md is loaded directly by workspace-rules harnesses without SubagentStart.
- ADJACENT: `acf.approval.APPROVAL_CHANNEL_TEXT` — responsibility `describe user approval channels in runtime messages` — existing `plugins/arch-compliance/hooks/approval_prompt.py:37-40`
  - resolution: Share APPROVAL_CHANNEL_TEXT between approval.py and posttooluse_gate.py; keep _DENY_REASON in approval_prompt.py and child-session refusal in cli_allow.py recorded under ## Single point of definition
  - non-merge: approval_prompt.py imports only stdlib and acf.repo so it stays dependency-free in repos without .acf/enabled, and its message is specific to Claude bypassPermissions denial.
- IDENTICAL: `AGENTS.md (repository root)` — responsibility `own repository session-process instructions` — existing `CLAUDE.md:1-40`
  - resolution: Move canonical session-process rules into root AGENTS.md and collapse CLAUDE.md to @AGENTS.md (already specified in section 5.2)

### Two-owner counts

- declare plugin version (pyproject.toml, .claude-plugin/plugin.json, .antigravity-plugin/plugin.json): 3
- declare plugin metadata (name, author, homepage, repository, license): 2
- state host-doctrine-overrides-Superpowers pointer (constraints_template.md, <host>/AGENTS.md): 2
- state approval-channel wording in runtime messages (APPROVAL_CHANNEL_TEXT, approval_prompt.py:_DENY_REASON, cli_allow.py child-session refusal): 3
- install TypeScript detector node_modules across environments (/acf-setup editable checkout, /acf-setup cached CLAUDE_PLUGIN_ROOT, ci.yml, check-diff action): 4

### Document conflicts


## hardening

### Claim verdicts

#### C35 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_allow.py:54-108, plugins/arch-compliance/hooks/approval_prompt.py:83-96, docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:13-37, docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:56-60`
- reasoning: Grep across all tracked .py files confirms cli_allow.py:90 and cli_allow.py:106 are the only two runtime callers of write_approval. Placing _read_confirmation directly before those writes fails loud (Rung 3) on EOF, empty pipes, Windows NUL, and token mismatch without mutating ~/.acf/approvals.json. Probe evidence confirms os.devnull/NUL reports isatty()==True on win32 (antigravity_probe.out:13-19), CONIN$ reports isatty()==True when GetConsoleMode(stdin) is False (:56-57), Git for Windows installs MinTTY (:58-60) where native Python sees isatty()==False, and flushed stdout + stderr prompt + readline() works on piped stdio (:26-37). Skipping stdin confirmation under CLAUDE_CODE_CHILD_SESSION=='1' is justified by approval_prompt.py:83-96 (registered with onFailure: block in Claude Code), with unhooked-harness residuals explicitly recorded in section 4.

#### C36 — SURVIVED
- evidence: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:91-99, docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:123-134, docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:221-262, docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:264-291`
- reasoning: Splitting adversarial-design-review/SKILL.md (25,901 -> 21,940 CRLF bytes) and post-merge-housekeeping/SKILL.md (28,548 -> 23,051 CRLF bytes) and pinning <24,000 CRLF bytes in test_adr_skill_invariants.py eliminates truncation at the source (Rung 3 guard over fixed source) rather than adding a Rung 5 plugin rule (Approach 2) telling agents to re-read truncated files. Zero Antigravity hooks (vs Option C) is justified because Antigravity hooks fail open on non-zero exit and use a different toolCall payload schema; antigravity_probe.out:221-262 confirms converted Claude hooks silently exit 0 on Antigravity payloads while workspace AGENTS.md loads and python -X utf8 -m acf.cli_check_diff catches a planted violation (:264-291).

#### C37 — SURVIVED
- evidence: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:29-42, docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:80-120, docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:147-206`
- reasoning: PROPOSED_MANIFEST in antigravity_probe.py:29-42 matches section 5.1 key-for-key and uses only v1 schema properties. After applying the exact section 5.4 splits in _split_oversized_skills (antigravity_probe.py:80-120), agy plugin validate exits 0 with 7 skills, 0 hooks, 0 rules, and 0 skill-body truncation warnings (antigravity_probe.out:147-176), while --strict exits 1 solely on the single hooks/hooks.json warning (:177-206).

#### C38 — SURVIVED
- evidence: `scripts/check_installed_skills.py:27-52, docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:208-220, config/architecture/ARCHITECTURE.md:288-300`
- reasoning: scripts/check_installed_skills.py:27-38 compares clone/plugins/arch-compliance/skills/<skill> against <INSTALL_PATH>/skills/<skill> byte-for-byte. Keeping ~/.gemini/config/plugins.json live-clone registration and agy plugin install mutually exclusive makes each of the four <INSTALL_PATH> cases unambiguous: Claude installPath (reinstall from clone), agy plugin install at ~/.gemini/config/plugins/arch-compliance (verified byte-identical in antigravity_probe.out:208-220; re-run agy plugin install from active checkout/worktree), live clone in place (skip self-comparison, restart after edits), and linked worktree under live-clone plugins.json (re-point plugins.json to worktree or merge to main clone, yielding a clean byte check).

#### C39 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_allow.py:54-108, plugins/arch-compliance/python/acf/approval.py:84-88, plugins/arch-compliance/python/acf/approval.py:190-196, plugins/arch-compliance/hooks/posttooluse_gate.py:135, plugins/arch-compliance/hooks/posttooluse_gate.py:158-161, plugins/arch-compliance/tests/test_approval.py:207-211, plugins/arch-compliance/tests/test_diff_cli.py:400-402, plugins/arch-compliance/tests/test_hooks.py:554-560`
- reasoning: Verified every target line and symbol: cli_allow.py has current (:80), store (:76), digests (:79), no-rows (:73-75), fingerprint-mismatch (:81-87), and moving key = repo_key(repo) (:91) above the confirmation check before write_approval (:90) stays inside the existing try/except GitError block (:68-95); _revoke (:99-108) already binds key: str (:101) and returns early when absent (:102-104). Adding APPROVAL_CHANNEL_TEXT beside HELPER_LIMIT (approval.py:84-88), interpolating it in require_approval (:190-196), and importing it inside _gate in posttooluse_gate.py:135 (preserving deferred imports when disabled) for notice (:158-161) preserves all substrings asserted in test_approval.py:207-211, test_diff_cli.py:400-402, and test_hooks.py:554-560.

#### C40 — SURVIVED
- evidence: `plugins/arch-compliance/tests/conftest.py:10-19, plugins/arch-compliance/tests/test_cli_allow.py:22, plugins/arch-compliance/tests/test_cli_approval_status.py:14, plugins/arch-compliance/tests/test_adr_skill_invariants.py:17-50, plugins/arch-compliance/tests/test_adr_skill_prose.py:16-22, plugins/arch-compliance/.claude-plugin/plugin.json:1-11, pyproject.toml:1-5, docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:110-138`
- reasoning: _isolated_home in conftest.py:10-19 is a function-scoped autouse fixture, so module-level _REAL_READ_CONFIRMATION in test_cli_allow.py binds before monkeypatch runs, and patching acf.cli_allow._read_confirmation keeps all existing tests in test_cli_allow.py and test_cli_approval_status.py green. Active-host-row fixture repos (_repo with _host) in subprocess.run with CLAUDE_CODE_CHILD_SESSION absent reach _read_confirmation cleanly. All 7 skills/*/SKILL.md files already carry valid YAML frontmatter with name == parent dir and non-empty description, post-split CRLF sizes are all <24,000 bytes (acf-setup starts at 20,617 CRLF bytes, leaving 3,383 bytes of headroom), all test_housekeeping_skill_invariants required tokens survive the split (occurring in SKILL.md:3 and :359-362), and pyproject.toml (requires-python >=3.11 for tomllib) + .claude-plugin/plugin.json match all shared fields tested by test_antigravity_plugin.py without hardcoding '0.3.6'.

#### C41 — SURVIVED
- evidence: `plugins/arch-compliance/skills/acf-setup/SKILL.md:25, plugins/arch-compliance/skills/acf-setup/SKILL.md:216, plugins/arch-compliance/skills/acf-setup/SKILL.md:250-259, plugins/arch-compliance/tests/test_approval_prompt.py:174-200, tests/test_acf_setup_wiring.py:13-55, docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:119-122`
- reasoning: acf-setup/SKILL.md currently holds the five permissions.ask tokens at :25 (pinned by test_approval_prompt.py:174-200) and the guarded POSIX sh pre-push snippet at :250-259 (pinned by tests/test_acf_setup_wiring.py:13-55), both explicitly preserved by section 5.4. Step 2's profile-directory lookup works under agy plugin install (antigravity_probe.out:213-216), Step 4's npm ci targets match typescript_bridge.py:20, and Step 8 already runs the CLI probe at :216. Starting at 20,617 CRLF bytes (antigravity_probe.out:119-122), acf-setup/SKILL.md has 3,383 bytes of headroom under the 24,000 CRLF byte cap pinned by section 6.2.

#### C42 — SURVIVED
- evidence: `config/architecture/mandates.yml:11, config/architecture/mandates.yml:59, scripts/check_installed_skills.py:36-52, tests/test_check_installed_skills.py:48-54, pyproject.toml:3, plugins/arch-compliance/.claude-plugin/plugin.json:3, docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:147-220`
- reasoning: All six acceptance items are directly checkable as written: mandates.yml declares active rows for both ci and precommit (lines 11, 22, 33, 59, 70), check_installed_skills.py exits 0 on identical copies and 1 on a 1-byte diff (scripts/check_installed_skills.py:36-52), active-host-row fixture subprocess tests exercise DEVNULL/empty-pipe refusal and matching-token approval, version lines align with pyproject.toml:3, .claude-plugin/plugin.json:3, and proposed .antigravity-plugin/plugin.json:5, and agy plugin validate matches antigravity_probe.out:147-176.

### Unanchored findings


### Looked for but did not find

- Searched all tracked *.py files for write_approval callers; found only cli_allow.py:90 and cli_allow.py:106 in runtime code (all other callers are in tests/), confirming no bypass writer outside cli_allow.py.
- Checked plugins/arch-compliance/tests/test_adr_skill_invariants.py:105-163 against the extracted line ranges of post-merge-housekeeping/SKILL.md (:36-51, :377-396, :466-492); all required invariant tokens (_response_, (int(N),, dispatch_commit_sha, the plan record (step 4), and all section/status strings) remain present in SKILL.md.
- Checked plugins/arch-compliance/tests/test_adr_skill_prose.py:54-60 and :73-79 against the extracted ranges of adversarial-design-review/SKILL.md and post-merge-housekeeping/SKILL.md; no Python code blocks are moved out of SKILL.md and both reference.md files are added to FILES.
- Checked plugins/arch-compliance/tests/test_repo_tree_guard.py:12-69 and plugins/arch-compliance/tests/test_packaging.py:31-44 against all proposed edits in section 5; no path-resolution guard or wheel-packaging invariant is tripped.
- Checked plugins/arch-compliance/tests/conftest.py:10-19 monkeypatch of acf.cli_allow._read_confirmation; confirmed it is test-harness isolation only, while _REAL_READ_CONFIRMATION and real subprocess.run tests exercise the unpatched confirmation path.

### Mechanism traces

- **_read_confirmation in acf.cli_allow**
  - invalid state: Single-shot acf-allow or acf-allow --revoke invocation outside CLAUDE_CODE_CHILD_SESSION == '1' (including EOF pipes, Windows NUL stdio, or unconfirmed PTY calls) mutates ~/.acf/approvals.json without a matching confirmation token on sys.stdin
  - producer: `plugins/arch-compliance/python/acf/cli_allow.py:90`
  - rung 3 (highest applicable 3); repairs=False
  - hardening rejected because: External process/user boundary: ~/.acf/approvals.json must accept human terminal approvals while refusing unconfirmed agent calls without vendor-specific env denylists or Antigravity-specific hooks (which fail open on non-zero exit); isatty()/CONIN$/GetConsoleMode fail on Windows NUL and Git Bash MinTTY (docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:107-109).
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:221-248`
- **SKILL.md YAML frontmatter and < 24,000 CRLF byte-bound test in test_adr_skill_invariants.py**
  - invalid state: A shipped plugins/arch-compliance/skills/*/SKILL.md has invalid YAML frontmatter, name != parent directory, empty description, or a Markdown body >= 24,000 UTF-8 bytes under CRLF line endings
  - producer: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:1`
  - rung 3 (highest applicable 3); repairs=False
  - hardening rejected because: Skill Markdown files are hand-authored prose with no static type system enforcing a byte cap; splitting the two oversized skills eliminates the current state at source and the test fails loud on regressions rather than adding a runtime recovery rule (docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:115-116).
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:353`
- **Three-way version/metadata parity and absent-legacy-file guard in test_antigravity_plugin.py**
  - invalid state: Version or shared metadata drifts across pyproject.toml, .claude-plugin/plugin.json, and .antigravity-plugin/plugin.json, or .antigravity-plugin/plugin.json carries unknown schema keys, or stray plugins/arch-compliance/hooks.json, plugin.json, or rules/AGENTS.md exist
  - producer: `plugins/arch-compliance/.claude-plugin/plugin.json:3`
  - rung 3 (highest applicable 3); repairs=False
  - hardening rejected because: Three separate external loaders (pip/setuptools, Claude Code, Antigravity) require static manifest files at fixed repository paths, so one file cannot serve all three loaders (docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:326).
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:355-357`

## Claims

- **C1** [premise] [load-bearing]: The package exposes four console scripts (acf-allow, acf-approval-status, acf-check-diff, acf-check-llm), acf.repo owns host layout constants, and acf.judge supports anthropic and gemini without Claude-specific API calls in the core engine.
  - spec citation: `pyproject.toml:18-22`
- **C2** [premise] [load-bearing]: This repository has no root AGENTS.md, its session-process overrides live in CLAUDE.md:1-40, and /acf-setup writes neither <host>/AGENTS.md nor ## Local verification into <host>/config/architecture/ARCHITECTURE.md.
  - spec citation: `CLAUDE.md:1-40`
- **C3** [premise] [load-bearing]: Antigravity loads workspace rules from AGENTS.md, GEMINI.md, or .agents/rules/ and does not load CLAUDE.md, as evidenced by antigravity_probe.out:267-273 (agents_sentinel_loaded: true, claude_sentinel_loaded: false, tool_names_called: ['run_command']).
  - spec citation: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:267-273`
- **C4** [premise] [load-bearing]: acf's TypeScript bridge resolves _PACK_ROOT relative to the installed acf package (editable checkout for acf-check-diff), while posttooluse_gate.py imports acf from its own plugin directory.
  - spec citation: `plugins/arch-compliance/python/acf/detectors/typescript_bridge.py:20`
- **C5** [premise] [load-bearing]: cli_allow.main proceeds to resolve_repo and write_approval whenever CLAUDE_CODE_CHILD_SESSION != '1', without reading user confirmation.
  - spec citation: `plugins/arch-compliance/python/acf/cli_allow.py:54-96`
- **C6** [premise] [load-bearing]: On Windows, os.devnull (NUL) reports isatty() == True on stdin/stdout while readline() returns '', empty pipes return '', CONIN$ reports isatty() == True even when GetConsoleMode(stdin) is False, and flushing stdout before a stderr prompt + sys.stdin.readline().strip() works on piped non-TTY stdio (stdout_line_buffering: false), as recorded in antigravity_probe.out:13-37 and :56-60.
  - spec citation: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:13-37`
- **C7** [premise] [load-bearing]: Running `agy plugin import` on the raw Claude plugin strips onFailure: block, maps Bash to run_command, skips SubagentStart, and both approval_prompt.py and posttooluse_gate.py silently fail open (exit 0) on Antigravity's {'toolCall': {'name': ..., 'args': ...}} payload even when .acf/enabled and a violation are present.
  - spec citation: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:221-262`
- **C8** [premise] [load-bearing]: Deferral (§4): outside Claude Code, no PreToolUse hook guards ~/.acf/approvals.json, piped stdin, interactive task input, CLAUDE_CODE_CHILD_SESSION=1 prefixing/inheritance, HOME/USERPROFILE redirection, --trusted-checkout, write_approval imports, or direct store writes; the spec states this residual is wider than Claude Code's.
  - spec citation: `docs/design/HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md:146-151`
- **C9** [premise] [load-bearing]: Deferral (§4): a clean working tree (git status --porcelain empty) eliminates working-tree vs committed-diff drift (acf-setup/SKILL.md:266-267) while leaving existing acf.diff and git scope limits unchanged (stale origin/<default-branch> at :269, changed_files without -z at diff.py:109, _parse_added_lines at diff.py:138-149).
  - spec citation: `plugins/arch-compliance/python/acf/diff.py:109`
- **C10** [premise] [load-bearing]: Deferral (§4): --call-site precommit and --call-site ci select only rows declaring each site (plus --trusted-checkout in PR CI only), so local precommit and PR CI check the same rows only when rows declare both sites, and a [ci]-only host is refused by --call-site precommit.
  - spec citation: `plugins/arch-compliance/skills/acf-setup/SKILL.md:216`
- **C11** [premise] [load-bearing]: Deferral (§4, Decision 5): acf-setup, acf-mandate, and acf-approve (after §5.3-§5.4 edits) carry no Claude-only subagent dispatch or POSIX-only shell steps, whereas adversarial-design-review, architecture-review, and post-merge-housekeeping remain Claude-shaped / POSIX-shell-assuming in v0.3.6.
  - spec citation: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:106-124`
- **C12** [premise] [load-bearing]: python -X utf8 sets sys.flags.utf8_mode == 1 and subprocess._text_encoding() == 'utf-8' (cp1252 without it) inside acf-check-diff (covering typescript_bridge.py's node child across PowerShell, cmd.exe, and POSIX shells), while NOT inheriting to child Python processes (child_python_utf8_mode: 0 vs 1 under PYTHONUTF8=1).
  - spec citation: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:38-54`
- **C13** [premise] [load-bearing]: Antigravity's terminal sandbox blocks unmounted user-profile paths under App Default/Auto and in agy CLI v1.5.7+ where agentMode defaults to 'auto' (while enableTerminalSandbox defaults to false), and Path.is_file() returns False on ENOENT (-> MISSING) and raises PermissionError on denied access.
  - spec citation: `plugins/arch-compliance/python/acf/approval.py:114-115`
- **C14** [premise]: The pre-split truncation warnings (25,901 and 28,548 bytes) and post-split CRLF body sizes (21,940 and 23,051 bytes, with verification-pass at :410-420 and ## When NOT to use retained in post-merge-housekeeping/SKILL.md) match antigravity_probe.out:91-145.
  - spec citation: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:91-145`
- **C15** [premise]: DEFAULT_PROVIDER='anthropic' is recorded at ARCHITECTURE.md:226-229, and the typescript_bridge UTF-8 fix is tracked as follow-up 1 in PLUGIN_SELF_HOSTING_AND_DOCTRINE.md §9.
  - spec citation: `config/architecture/ARCHITECTURE.md:226-229`
- **C16** [root_cause] [load-bearing]: On Antigravity or another unhooked harness, an agent following acf-approve step 4 can write ~/.acf/approvals.json with no human answer because cli_allow checks only CLAUDE_CODE_CHILD_SESSION and approval_prompt.py does not load, breaching ARCHITECTURE.md:180-188.
  - spec citation: `config/architecture/ARCHITECTURE.md:180-188`
- **C17** [root_cause] [load-bearing]: The five gaps in §1.1 (unconfirmed acf-allow, missing native Antigravity manifest / fail-open import, two >24,000-byte SKILL.md bodies, CLAUDE.md + POSIX PYTHONUTF8=1 + missing host AGENTS.md / Local verification, and Claude-shaped setup/review/housekeeping contracts) are the concrete gaps blocking cross-harness setup.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:77`
- **C18** [root_cause] [load-bearing]: Antigravity loads only the first 24,000 bytes of a SKILL.md body, and adversarial-design-review and post-merge-housekeeping are the two skills exceeding that limit.
  - spec citation: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:91-99`
- **C19** [deletion] [load-bearing]: Replacing CLAUDE.md's 40 lines with '@AGENTS.md' breaks no consumer (test, script, hook, skill, doctrine, workflow) and loses no content.
  - spec citation: `CLAUDE.md:1-40`
- **C20** [deletion] [load-bearing]: Removing unconfirmed approval/revocation outside CLAUDE_CODE_CHILD_SESSION == '1' breaks no supported non-interactive caller outside plugins/arch-compliance/tests.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:136`
- **C21** [deletion] [load-bearing]: Extracting ADR SKILL.md:327-360 and :474-488 and post-merge-housekeeping SKILL.md:36-51, :377-396, and :466-492 into reference.md (while keeping ## When NOT to use :493-501 in SKILL.md and updating :34) loses no point-of-use instruction or destructive-step exclusion, breaks no consumer, and leaves both SKILL.md files coherent.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:263`
- **C22** [mandate] [load-bearing]: The design conforms to ## Single point of definition: <host>/AGENTS.md is a pointer, ARCHITECTURE.md owns ## Local verification and ## Release discipline, and the five recorded multi-surface copies cover every copy the design creates.
  - spec citation: `config/architecture/ARCHITECTURE.md:302-333`
- **C23** [mandate] [load-bearing]: The §5.5 replacement for **Trust boundary.** (ARCHITECTURE.md:180-193) preserves the normative rule 'the user's answer is the approval', accurately decouples approval_prompt.py from CLAUDE_CODE_CHILD_SESSION, distinguishes shell vs file-tool needles, and matches §5.3.
  - spec citation: `config/architecture/ARCHITECTURE.md:180-193`
- **C24** [mandate] [load-bearing]: The design satisfies ## Release discipline: version bump across pyproject.toml and both manifests, mutually exclusive live-clone vs agy plugin install <INSTALL_PATH> and linked-worktree remedies, tag duty, and updated 'No row' line.
  - spec citation: `config/architecture/ARCHITECTURE.md:288-300`
- **C25** [mandate] [load-bearing]: The design satisfies ## Declared, never defaulted: <host>/AGENTS.md duplicates no host values, and ## Local verification in <host>/config/architecture/ARCHITECTURE.md is written only after Step 8's CLI probe confirms active rows.
  - spec citation: `config/architecture/ARCHITECTURE.md:195-235`
- **C26** [mandate]: Adding both reference.md files to test_adr_skill_prose.py satisfies ## Prose names no host, and updating ARCHITECTURE.md:254 from :443-452 to :410-420 satisfies ## Frozen ledger format without changing any ledger contract.
  - spec citation: `config/architecture/ARCHITECTURE.md:239-255`
- **C27** [mandate]: The design satisfies ## Fail loud, ## No shims, ## POSIX paths, ## One owner for host paths, ## Live consumers, ## No completeness claims, ## Declared text decoding, and ## High-frequency misses.
  - spec citation: `config/architecture/ARCHITECTURE.md:26-66`
- **C28** [shape_fit] [load-bearing]: _read_confirmation adds one flushed-stdout confirmation step to cli_allow.main and _revoke without forking the agent-session decision or duplicating an existing confirmation helper.
  - spec citation: `plugins/arch-compliance/python/acf/cli_allow.py:54-108`
- **C29** [shape_fit] [load-bearing]: /acf-setup Step 6c (<host>/AGENTS.md pointer) and Step 8 (## Local verification in <host>/config/architecture/ARCHITECTURE.md) extend existing setup steps without creating a second declaration of host values or SubagentStart constraints.
  - spec citation: `plugins/arch-compliance/skills/acf-setup/SKILL.md:212-272`
- **C30** [shape_fit] [load-bearing]: APPROVAL_CHANNEL_TEXT is shared by require_approval and posttooluse_gate.py, and the remaining context-specific literals (approval_prompt.py:38, cli_allow.py:60) are recorded in §5.5.
  - spec citation: `plugins/arch-compliance/python/acf/approval.py:84-88`
- **C31** [shape_fit]: The reference.md splits use bare pointers with no parenthetical restatement of rules owned by SKILL.md code comments or reference.md, and §6 tests widen existing modules without duplicating helpers or hardcoding '0.3.6' in test_antigravity_plugin.py.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:270`
- **C32** [sweep] [load-bearing]: Section 5.5's five grep recipes and table find the surfaces needing update across live code, hooks, skills, doctrine, docs, and tests (including approval_prompt.py:4-5, ARCHITECTURE.md:311, test_adr_ledger.py:137-138, PYTHONUTF8, 0.3.5, and SKILL.md:<n> line references).
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:299`
- **C33** [sweep] [load-bearing]: The Supersedes block names every clause of approved specs under docs/design/ that this design contradicts (including HOST_DETECTOR_LOCAL_APPROVAL.md Decision 6 :72 & §4.3 :140-141 and HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md §6.2 :379), and contradicts no other clause unnamed.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:7`
- **C34** [sweep] [load-bearing]: test_cli_allow.py and test_cli_approval_status.py are the only test modules importing acf.cli_allow (both under plugins/arch-compliance/tests/conftest.py), and no existing test asserts text or headings moved out of the two split SKILL.md files beyond §6.2's updates.
  - spec citation: `plugins/arch-compliance/tests/test_cli_allow.py:22`
- **C35** [mechanism_justification] [load-bearing]: Flushed-stdout typed confirmation on sys.stdin outside CLAUDE_CODE_CHILD_SESSION == '1' is the right rung over isatty()/CONIN$/GetConsoleMode, vendor env-var denylists (ANTIGRAVITY_AGENT), or no-op docs, and skipping confirmation in CLAUDE_CODE_CHILD_SESSION == '1' is justified with residuals stated.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:107`
- **C36** [mechanism_justification] [load-bearing]: Workflow-generic AGENTS.md + ## Local verification + pre-push + CI (zero Antigravity hooks) and splitting the two >24,000-byte SKILL.md files with a CRLF byte-bound test are justified over Antigravity hooks (Option C) or a plugin rule (Approach 2).
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:115`
- **C37** [implementability] [load-bearing]: plugins/arch-compliance/.antigravity-plugin/plugin.json is valid under Antigravity's v1 schema, discovers 7 skills with 0 hooks and 0 rules, and passes `agy plugin validate` with 0 skill-body warnings after §5.4 splits (while --strict exits 1 solely on hooks/hooks.json).
  - spec citation: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:147-206`
- **C38** [implementability] [load-bearing]: Mutually exclusive ~/.gemini/config/plugins.json live-clone registration vs `agy plugin install ./plugins/arch-compliance` make every <INSTALL_PATH> case (Claude, agy install, live clone in place, linked worktree) decidable and each mismatch remedy leads to a passing byte check.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:209`
- **C39** [implementability] [load-bearing]: The §5.3 edits fit cli_allow.py (sys.stdout.flush() + stderr prompt + readline(), variables current, key, key.key, store, digests, no-rows and fingerprint-mismatch paths intact), approval.py (APPROVAL_CHANNEL_TEXT), and posttooluse_gate.py:135, :158-161 with existing tests staying green.
  - spec citation: `plugins/arch-compliance/python/acf/cli_allow.py:67-108`
- **C40** [implementability] [load-bearing]: The §6.1 and §6.2 tests can be written as stated: conftest patches acf.cli_allow._read_confirmation, _REAL_READ_CONFIRMATION binds before patch, piped/DEVNULL/empty-pipe subprocess tests reach confirmation, EXPECTED_GATE_FILES/FILES/yaml frontmatter/CRLF bound hold (including acf-setup after additions), and test_antigravity_plugin.py compares files without hardcoding '0.3.6'.
  - spec citation: `plugins/arch-compliance/tests/conftest.py:10-19`
- **C41** [implementability] [load-bearing]: The Step 1, 2, 4, 6c, 7, and 8 edits to acf-setup/SKILL.md are executable, keep the five permissions.ask tokens and POSIX sh pre-push snippet intact (keeping test_approval_prompt.py:174-200 and test_acf_setup_wiring.py green), and keep acf-setup/SKILL.md under 24,000 CRLF bytes.
  - spec citation: `plugins/arch-compliance/tests/test_approval_prompt.py:174-200`
- **C42** [implementability]: Acceptance items 1-6 (including cross-shell python -X utf8 runs, byte-check parity, active-host-row fixture subprocess confirmation tests, version lines, and agy plugin validate) are checkable as written.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:374`
