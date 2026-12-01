# Adversarial design review — full detail

Spec: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md` @ `0c5828a50a25bb63e1b15e71434b757563f9bfb6`
Kinds: defect, feature
Outcome: **BLOCKED**
Claims: 55 · Reviewers: 4 · Converged: 11

## Blocking reasons

- load-bearing claim C6 (premise) is UNPROVEN: No Antigravity docs page names ANTIGRAVITY_AGENT; the only ANTIGRAVITY_* hits were ANTIGRAVITY_PYTHON, ANTIGRAVITY_RESOLVING_ENVIRONMENT and ANTIGRAVITY_MIC. The repository commits no probe output. Partial corroboration: the installed resources/bin/language_server.exe contains the literal ANTIGRAVITY_AGENT=1, and a locally installed plugin (data-agent-kit-plugin dak-setup.js) tests for ANTIGRAVITY_AGENT or ANTIGRAVITY_CONVERSATION_ID in env to detect agy-cli. Neither ties the variable to run_command children in the App, CLI, IDE, sandboxed and subagent cases. Neither shows it is absent from the user's own Antigravity integrated terminal, which Decision 4 also needs. A committed probe per surface would establish it.
- load-bearing claim C10 (premise) is REFUTED: The exceptions are incomplete. Under Default, commands outside the sandbox prompt 'unless already allowed or denied by a command rule'. A user's command(...) allow rule covering the command (for example command(python) or command(*)) therefore lets an acf-allow or python -c write run outside the sandbox with no prompt, with neither write_file(~/.acf/) nor Turbo. Inside the sandbox the command is contained, and the prompt arises only if the agent asks to run outside it. Where the sandbox is unavailable, Default is not the selected preset at all (Request Review is). The quoted clause sits in the list that applies only when an action is not explicitly listed.
- load-bearing claim C11 (premise) is UNPROVEN: The refusal is preset-independent in code, but whether it blocks under every preset rests entirely on ANTIGRAVITY_AGENT=1 reaching the process in sandboxed (Default, Auto) and unsandboxed (Request Review, Turbo) runs on each surface. The spec offers one observation in one unspecified preset. No documentation or committed evidence covers the rest.
- load-bearing claim C12 (premise) is REFUTED: Worktree mode passes no arguments, so it runs bare `git diff --name-only --diff-filter=ACMR`: unstaged changes to tracked files only. Untracked files, staged files and work committed on the branch are not scanned. A Superpowers implementer subagent commits its work, so the tree is clean at pre-completion and the gate prints 'No findings.' and exits 0. test_diff_cli.py:172 pins exit 0 on a clean tree. I ran the underlying git commands here: bare git diff lists nothing, while origin/main...HEAD lists the committed spec. The pre-push hook and CI scan committed work, but /acf-setup only prints them for the user to paste (SKILL.md:214), so they may be absent, and pre-push has the documented gaps at 266-269. The deferral's first named mechanism does not catch what it is claimed to catch. The README itself says a fresh checkout has an empty staged/worktree diff and to use --base.
- load-bearing claim C18 (premise) is REFUTED: The stated mechanism is false for two of the four: grep for dispatching-parallel-agents under skills/ finds only adversarial-design-review and architecture-review. post-merge-housekeeping dispatches inline and responding-to-adversarial-review names only receiving-code-review. The two that do dispatch need per-agent controls with Claude Code tool names: allowlists Read, Grep, Glob, read-only Bash (SKILL.md:205-206, reviewers/*.md, rules/_contract.md:51), and architecture-review 'Dispatch each agent with its model set to auditor_model'. Antigravity's invoke_subagent takes Prompt, Role, TypeName and Workspace. define_subagent takes name, description, system_prompt and enable_* flags. Neither takes a tool allowlist or model. Superpowers' antigravity-tools.md maps dispatch to self/research and task tracking only, not these tool names or allowlists. The per-agent allowlist and model the skills require are not expressible as written. Post-merge also uses gh and PowerShell, not only Python and git.
- load-bearing claim C21 (root_cause) is REFUTED: Two links fail. First, other Claude-only surfaces exist that the four omit: the gate and audit skills' Claude Code tool-name allowlists and per-agent model dispatch (see C18). Second, 'without ad-hoc manual copying' omits a documented path: `agy plugin import claude` migrates plugins from ~/.claude/plugins or a given directory. The spec neither considers it nor says why it does not serve, so the missing-manifest link is not established as what prevents installation.
- load-bearing claim C23 (deletion) is REFUTED: The description half holds: '(Claude Code).' in plugin.json has no reader. The rename half does not. Claude Code documents plugin skills as invoked by /plugin-name:skill-name and always namespaced, so bare /adversarial-design-review and bare responding-to-adversarial-review are not the documented plugin forms. Section 5.2 keeps the Claude form in parentheses for the first only and drops the prefix entirely for responding-to-adversarial-review, while asserting the instructions 'resolve in both harnesses'. On Antigravity the docs also name plugin skills <plugin>:<skill> in one place and /<skill-name> in plugins.md:37, so the bare form is not uniformly documented there either.
- load-bearing claim C24 (mandate) is REFUTED: The mandate requires exactly one canonical definition of a decision procedure. The two files are not disjoint. The plugin rule states the override contract, the adr.yml terminal-state gate, subagent mandate propagation, and `acf-check-diff --mode worktree --call-site precommit` before completion. Step 6c writes the same four items into <host>/AGENTS.md: host doctrine wins, the terminal-state rule when adr.yml is present, mandates in subagent briefs, and the identical command. The spec's own risk table says the two files 'both require' propagation and the command. Antigravity loads both always. The host copy can also drift, since it is committed in hosts and the plugin cannot update it. The overlap is not recorded as an accepted breach in the doctrine section, which is how the doctrine handles known duplicates (for example APPROVAL_NEEDLES).
- load-bearing claim C25 (mandate) is UNPROVEN: The Claude half of the two-channel statement matches the hook. The Antigravity half rests on (a) an environment variable seen once under one hub version, with no committed evidence, and (b) a CLI refusal only. In Claude Code the hook also guards the store itself: file tools and shell commands naming approvals.json. No equivalent exists on Antigravity. A file-tool write to ~/.acf/approvals.json, or a Python call to write_approval, is not refused under Turbo or a write grant, as spec section 4 concedes. 'Approval remains the user's act' is therefore not established. The planned doctrine text names only the Claude and ANTIGRAVITY_AGENT channels. It does not state the residual for Antigravity store writes, or for the third class the change newly documents as supported (generic Agent-Skills harnesses, where only prose stops acf-allow). The replacement doctrine wording is not given, so its accuracy cannot be checked.
- load-bearing claim C27 (mandate) is REFUTED: The version-bump half holds (pyproject plus manifests). The byte-check half does not. The rule is that 'the installed copy ... is byte-checked against the clone', so it must compare the copy the harness loads with the checkout under work. For live registration the spec sets INSTALL_PATH to the relative path `plugins/arch-compliance`, while the script's clone is its own parents[1]. The two resolve to the same tree, so the check always passes. Worktrees are ordinary here (prepass excludes .worktrees/). From a worktree, Antigravity loads skills from the registered main clone, but the prescribed command compares the worktree with itself and reports 'identical', even when the branch changed gate skills. 'Identical by construction' holds only when the registered clone is the running checkout. The test in section 6.2 item 5 and acceptance item 3 pin this self-comparison. The section's post-merge tag duty is also not mentioned.
- load-bearing claim C33 (shape_fit) is REFUTED: Decomposed rules/AGENTS.md into its four rules and searched for each. Override contract: also in constraints_template.md:4, README.md:24, the SUPERPOWERS_COMPLEMENT.md override section and config/architecture/ARCHITECTURE.md:13. Cleared-outcome list and terminal state: also in the gate skill and in the moved root AGENTS.md. Subagent propagation and the exact acf-check-diff --mode worktree --call-site precommit requirement: the Step 6c template writes both into every host AGENTS.md, along with the doctrine-wins sentence and the terminal-state rule. All four portable rules are therefore written twice by this design. Spec section 7 says the plugin rule and the host AGENTS.md 'both require' two of them. The concerns are not disjoint.
- load-bearing claim C35 (shape_fit) is REFUTED: Searched for who decides that the spec gate is mandatory. The existing contract is the host's doctrine ('where the host's doctrine requires it': README.md:24, gate skill :3, ADR_GATE_HOST_CONTRACT.md:190); adr.yml owns only runs_dir and ledger_path. Step 6c asks whether adr.yml will gate brainstorming to writing-plans and writes the terminal-state rule into host AGENTS.md. rules/AGENTS.md item 2 makes the file's existence the trigger. That adds two declarations of the requirement beside ARCHITECTURE.md. The doctrine-wins pointer and the pre-completion command are also restated in the host file.
- load-bearing claim C36 (sweep) is REFUTED: The recipes sweep by name. Redone by behaviour ('permission prompt', installPath, installed_plugins, version statements, hook-event names). (1) posttooluse_gate.py:160 tells the agent 'the user approves at a permission prompt. Never approve another way.', the same contract the spec changes in require_approval (approval.py:193); no recipe matches it and no table row covers it. (2) The pattern 'plugin\.json' does not match 'installed_plugins.json', so scripts/check_installed_skills.py:6 and CLAUDE.md:24 are in the table only by inspection. (3) approval.py:193 matches no recipe either. (4) ARCHITECTURE.md:300 'No row: no test enforces this yet.' becomes false once the version-parity test lands and lies outside the cited :290-297. I also checked acf-mandate (:139 names acf-approve only), marketplace.json (no Claude wording or version), hooks.json:2 and the check-diff action; none of these needs a change.
- load-bearing claim C37 (sweep) is REFUTED: Searched docs/design for approval-channel, CLAUDE.md, spec-gate and setup contracts. HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md Decision 3 (:114) and the section 5.6 step 4 contract (:287) fix one channel, and :272 fixes the require_approval text; this design replaces the text and splits the step. PLUGIN_SELF_HOSTING_AND_DOCTRINE.md section 5.3 (:333-348) declares CLAUDE.md as the session-process file; this design empties it to an import. ADR_GATE_HOST_CONTRACT.md:190 makes doctrine the trigger of the gate. The spec has no Supersedes block; it cites the first only for the :147-148 residual and the second only for follow-up 1. The prior approval spec's header (:11-24) shows the repository's practice of listing superseded clauses.
- load-bearing claim C38 (mechanism_justification) is REFUTED: The refusal is a denylist on one vendor variable. At cli_allow.py:54-90, absence of both variables falls through to write_approval, so the default is allow. The spec's option tables (2.1, 2.2) do not list a positive-evidence design: refuse unless (CLAUDE_CODE_CHILD_SESSION==1 and --fingerprint or --revoke) or an interactive terminal. The hook for it exists, since isatty is already used at plugins/arch-compliance/hooks/inject_constraints.py:141. ANTIGRAVITY_AGENT did not appear in the Antigravity doc pages searched (permissions, sandbox, hooks, rules, settings, agent-settings, plugins, skills, subagents, changelog). The spec rests on one observation under hub-2.35.0. The section 7 mitigation for a rename is prose plus the sandbox, but permissions.md lists the sandbox as Disabled under Turbo and Request Review, so under Turbo an unset variable gives an unprompted write. The design also adds a generic Agent-Skills install path, whose harnesses set neither variable.
- load-bearing claim C39 (mechanism_justification) is REFUTED: Rejecting hooks B and C is argued in writing. The compensating control does not do what the justification says. _diff_args('worktree', None) returns [] (diff.py:95-101), so it runs plain `git diff`, which shows unstaged edits to tracked files only. Staged, committed and untracked work is invisible. Superpowers implementation commits per task, so the pre-completion run normally sees an empty diff and exits 0. I ran the gate read-only here on this branch, which has a commit ahead: 'No findings.' rc=0. The actual residual is pre-push and CI only, plus prose for subagents. A branch-scoped form (`--base origin/<default>`) exists at cli_check_diff.py:45-50 and is not used.
- load-bearing claim C42 (implementability) is REFUTED: The manifest location is confirmed (changelog.md:2902 and build-plugins.md) and each key of the 5.1 JSON is in the served schema. The final conjunct is false. The schema served at https://antigravity.google/schemas/v1/plugin.json also declares display_name, suggested_prompts, source, sourcePath and source_path, and its name pattern is ^[a-zA-Z0-9_-]+$. The test's list and regex match the copy embedded in build-plugins.md, not the served schema the spec cites. The 5.1 manifest itself remains buildable.
- load-bearing claim C52 (implementability) is UNPROVEN: The second half holds: permissions.md says read_file grants populate the sandbox's read-only allowlist. The literal `~` target is not shown. permissions.md says read_file 'Matches absolute paths or paths relative to project workspace roots', and no read_file(~...) or write_file(~...) example appears on the pages searched. customization-discovery says `~` is not expanded for manifest paths. A non-expanded `~` would be workspace-relative and grant nothing.
- load-bearing claim C53 (implementability) is REFUTED: Tests 6.2(1)-(4) are writable, and the script is loadable by file location as tests/test_check_installed_skills.py:14 does. Test 6.2(5) cannot fail. With install_path equal to clone/plugins/arch-compliance, g is the same path as f for each file (line 35), so filecmp.cmp compares a file with itself, and a missing skill dir makes rglob yield nothing, returning []. Acceptance 3 is the same self-comparison.
- mandate claim C24 is REFUTED: The mandate requires exactly one canonical definition of a decision procedure. The two files are not disjoint. The plugin rule states the override contract, the adr.yml terminal-state gate, subagent mandate propagation, and `acf-check-diff --mode worktree --call-site precommit` before completion. Step 6c writes the same four items into <host>/AGENTS.md: host doctrine wins, the terminal-state rule when adr.yml is present, mandates in subagent briefs, and the identical command. The spec's own risk table says the two files 'both require' propagation and the command. Antigravity loads both always. The host copy can also drift, since it is committed in hosts and the plugin cannot update it. The overlap is not recorded as an accepted breach in the doctrine section, which is how the doctrine handles known duplicates (for example APPROVAL_NEEDLES).
- mandate claim C26 is REFUTED: The section's text is: 'acf.repo is the one declaration of where ACF looks inside a host repository and of the per-user approval store's path relative to the home directory'. It governs where host-layout and approval-store paths are declared. It says nothing about user-editor configuration such as ~/.gemini/config/plugins.json and does not exclude such a path from the acf package. The row's test matches only config/architecture spellings. An acf-install script could conform, so rejecting approach 2 may be good judgement but the cited section does not require it.
- mandate claim C27 is REFUTED: The version-bump half holds (pyproject plus manifests). The byte-check half does not. The rule is that 'the installed copy ... is byte-checked against the clone', so it must compare the copy the harness loads with the checkout under work. For live registration the spec sets INSTALL_PATH to the relative path `plugins/arch-compliance`, while the script's clone is its own parents[1]. The two resolve to the same tree, so the check always passes. Worktrees are ordinary here (prepass excludes .worktrees/). From a worktree, Antigravity loads skills from the registered main clone, but the prescribed command compares the worktree with itself and reports 'identical', even when the branch changed gate skills. 'Identical by construction' holds only when the registered clone is the running checkout. The test in section 6.2 item 5 and acceptance item 3 pin this self-comparison. The section's post-merge tag duty is also not mentioned.
- mandate claim C29 is REFUTED: The doctrine bars load-bearing 'every/all/only' without a re-runnable recipe. Section 1.1 item 2 asserts repository and host instructions 'live only in CLAUDE.md and Claude hooks', with no recipe. It is false: the byte-check rule is also in config/architecture/ARCHITECTURE.md:292-295, and that file also states that its rules win over Superpowers defaults (lines 13-15). The spec also says Decision 4 blocks non-adversarial execution of acf-allow 'under every preset', resting on one uncommitted observation of one hub version, and that 'every teammate and every AGENTS.md-reading tool' receives the rules. Neither has a recipe. The section 5.5 disclaimer covers only its own table.
- implementability claim C42 is REFUTED: The manifest location is confirmed (changelog.md:2902 and build-plugins.md) and each key of the 5.1 JSON is in the served schema. The final conjunct is false. The schema served at https://antigravity.google/schemas/v1/plugin.json also declares display_name, suggested_prompts, source, sourcePath and source_path, and its name pattern is ^[a-zA-Z0-9_-]+$. The test's list and regex match the copy embedded in build-plugins.md, not the served schema the spec cites. The 5.1 manifest itself remains buildable.
- implementability claim C52 is UNPROVEN: The second half holds: permissions.md says read_file grants populate the sandbox's read-only allowlist. The literal `~` target is not shown. permissions.md says read_file 'Matches absolute paths or paths relative to project workspace roots', and no read_file(~...) or write_file(~...) example appears on the pages searched. customization-discovery says `~` is not expanded for manifest paths. A non-expanded `~` would be workspace-relative and grant nothing.
- implementability claim C53 is REFUTED: Tests 6.2(1)-(4) are writable, and the script is loadable by file location as tests/test_check_installed_skills.py:14 does. Test 6.2(5) cannot fail. With install_path equal to clone/plugins/arch-compliance, g is the same path as f for each file (line 35), so filecmp.cmp compares a file with itself, and a missing skill dir makes rglob yield nothing, returning []. Acceptance 3 is the same self-comparison.
- [compliance] The hookless pre-completion gate `acf-check-diff --mode worktree --call-site precommit` cannot see the work it gates: worktree mode is plain `git diff` (unstaged tracked edits), so after normal per-task commits, or for staged or untracked new files, per-file rows scan an empty diff and print 'No findings.' with exit 0, though the rule tells agents to run it before claiming branch verification complete and section 7 uses it as the mitigation for the missing PostToolUse hook; `--base origin/<default>` would be needed for committed work. (plugins/arch-compliance/python/acf/diff.py:95-101; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:160; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:291)
- [sweeper] The pre-completion gate that replaces PostToolUse on hookless harnesses (`acf-check-diff --mode worktree --call-site precommit`) runs a bare `git diff`, so it sees only unstaged edits to tracked files; staged, untracked and already committed work is not scanned and the run exits clean at the moment the agent claims completion, especially under commit-per-task Superpowers flows. The existing pre-push and CI shape uses `--base`. (plugins/arch-compliance/python/acf/diff.py:101)
- mechanism '/acf-setup loose-skill-copy check and warning' has no named producer for the state it handles (a directory in ~/.gemini/config/skills/ has the same resolved skill name as an installed plugin skill and takes precedence over it) — superstition
- [hardening] The pre-completion gate (rule item 4, host AGENTS.md, section 4, section 7, acceptance 2) uses --mode worktree, which is plain `git diff`: staged, committed and untracked changes are not scanned, so after Superpowers' per-task commits it exits 0 without looking at the work; it should be base-scoped plus an uncommitted-work check. (plugins/arch-compliance/python/acf/diff.py:95)

## Absorptions

- PARTIAL_OVERLAP: 'plugins/arch-compliance/rules/AGENTS.md items 1-4' shares responsibility 'state the always-on ACF activation contract to an agent' with plugins/arch-compliance/hooks/constraints_template.md:4 — Shared R: the override contract and enforcement expectations given to an agent. Make one portable contract text the owner. rules/AGENTS.md holds the hookless-only parts (activation, propagation); the override sentence and expectations live once, with constraints_template.md keeping only the rendered mandates and excerpt around that text, or a test pinning the two sentences equal.
- PARTIAL_OVERLAP: 'acf-setup Step 6c host AGENTS.md section' shares responsibility 'state doctrine-wins, gate terminal state, subagent propagation and the pre-completion command' with docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:223 — Choose one owner per rule. Either the host file carries only host declarations (spec and plan directories, release and citation notes) and rules/AGENTS.md carries the four portable rules, or, because other AGENTS.md readers never load the plugin rule, the host file is the sole carrier and rules/AGENTS.md shrinks to 'when .acf/enabled exists, read and follow the repository AGENTS.md and config/architecture'. If both must stay, record the copy in Single point of definition with a pinning test on one template.
- BOUNDARY_CUT: 'rules/AGENTS.md item 2 and the Step 6c gating question' shares responsibility 'decide whether the spec gate is mandatory' with plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:3 — Keep the host doctrine as the one owner of the requirement. The rule points at it ('run the gate where config/architecture/ARCHITECTURE.md requires it') and leaves missing adr.yml to the skill's own loud refusal; or move the requirement to adr.yml explicitly, updating README.md:24, the skill description and ADR_GATE_HOST_CONTRACT.
- SUBSUMED: 'rules/AGENTS.md item 4 precommit-row condition' shares responsibility 'decide whether a call site selects any active row' with plugins/arch-compliance/skills/acf-setup/SKILL.md:216 — Run the gate unconditionally and treat a 'selects no active' refusal as 'no rows at this site'; delete the by-eye condition.
- SUBSUMED: 'test_antigravity_plugin.py skill frontmatter test' shares responsibility 'validate SKILL.md frontmatter name and description' with plugins/arch-compliance/tests/test_adr_skill_invariants.py:44 — Generalize the existing test to every skill directory with the stricter YAML checks and drop the sibling.
- IDENTICAL: 'test_antigravity_plugin.py live-clone differing_files test' shares responsibility 'verify identical trees produce no difference' with tests/test_check_installed_skills.py:41 — Delete the new self-comparison; the existing test pins the identical case on two real trees.
- SUBSUMED: 'rules/AGENTS.md FORBIDDEN check' shares responsibility 'refuse origin-host vocabulary in shipped prose' with plugins/arch-compliance/tests/test_adr_skill_prose.py:73 — Add rules/AGENTS.md to FILES in test_adr_skill_prose.py so the existing scanner covers it; test_review_packs.py:17 already holds a second list, so do not add a third scanner.
- PARTIAL_OVERLAP: 'require_approval message naming the terminal channel' shares responsibility 'tell the agent which approval channel exists' with plugins/arch-compliance/hooks/posttooluse_gate.py:160 — Have both messages name the acf-approve skill and leave the channel to it, or share one channel clause constant from acf.approval; at minimum change the hook notice in the same edit.
- PARTIAL_OVERLAP: 'acf-setup Step 4 _PACK_ROOT lookup' shares responsibility 'derive the npm ci directory for the TypeScript pack' with plugins/arch-compliance/python/acf/detectors/typescript_bridge.py:28 — Expose one public pack-root or install-hint helper in typescript_bridge, consumed by both the DetectorPackError text and the setup snippet.
- mechanism 'acf-allow refusal on ANTIGRAVITY_AGENT == "1"' sits at rung 3 when rung 2 applies, with no written justification

## Converged findings

- [4 reviewers: refuter, compliance, sweeper, hardening] The pre-completion gate `--mode worktree` scans only unstaged tracked edits, so it is empty after commits.
  - evidence: `plugins/arch-compliance/python/acf/diff.py:95-101`
- [4 reviewers: refuter, compliance, sweeper, hardening] The live-clone byte check, test 6.2(5) and acceptance 3 compare a tree with itself and cannot fail.
  - evidence: `scripts/check_installed_skills.py:24-46`
- [2 reviewers: compliance, sweeper] rules/AGENTS.md and the host AGENTS.md template state the same four rules; the concerns are not disjoint.
  - evidence: `config/architecture/ARCHITECTURE.md:304-306`
- [2 reviewers: sweeper, hardening] Rule item 4 has the agent decide by eye whether active precommit rows exist, which the CLI already decides.
  - evidence: `plugins/arch-compliance/skills/acf-setup/SKILL.md:216`
- [3 reviewers: refuter, compliance, hardening] ANTIGRAVITY_AGENT=1 rests on one uncommitted observation and no documentation.
  - evidence: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:62`
- [2 reviewers: compliance, hardening] acf-allow allows by default; generic unhooked harnesses, newly documented as supported, are held by prose alone.
  - evidence: `plugins/arch-compliance/python/acf/cli_allow.py:54-90`
- [2 reviewers: refuter, hardening] A sandbox-hidden approval store reads as MISSING rather than prompting.
  - evidence: `plugins/arch-compliance/python/acf/approval.py:114`
- [2 reviewers: refuter, hardening] The Default/Auto sandbox may hide the editable acf checkout and TypeScript pack; only approvals.json is granted.
  - evidence: `plugins/arch-compliance/skills/acf-setup/SKILL.md:75`
- [2 reviewers: refuter, hardening] Loose skill copies do not shadow plugin skills by precedence; plugin skills are named <plugin>:<skill>.
  - evidence: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:214`
- [2 reviewers: refuter, hardening] The bare skill names do not resolve in both harnesses as asserted.
  - evidence: `CLAUDE.md:15`
- [2 reviewers: refuter, hardening] read_file(~/.acf/approvals.json) uses ~, which the permission docs do not say is expanded.
  - evidence: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:230`

## refuter

### Claim verdicts

#### C1 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/repo.py:22; plugins/arch-compliance/python/acf/judge.py:23; plugins/arch-compliance/python/acf/judge.py:94; pyproject.toml:18; plugins/arch-compliance/tests/test_judge.py:72`
- reasoning: Opened repo.py (CONFIG_DIR through ENABLED_REL at 22-42), the four [project.scripts] entries, and the judge's ProviderName literal plus its Gemini key resolution. A case-insensitive grep for claude/CLAUDE_ over plugins/arch-compliance/python hits only the CLAUDE_CODE_CHILD_SESSION check and messages in cli_allow.py, default model strings in judge.py, and a docstring in adr/run_detail.py. None is a Claude-specific API call in the engine.

#### C2 — SURVIVED
- evidence: `CLAUDE.md:7; plugins/arch-compliance/skills/acf-setup/SKILL.md:306; plugins/arch-compliance/skills/acf-setup/SKILL.md:180`
- reasoning: git ls-files piped to a case-insensitive grep for agents.md returns nothing, and a root directory listing shows none. CLAUDE.md lines 1-40 hold the overrides. acf-setup's Done summary lists four written paths and no AGENTS.md, and a git grep for AGENTS.md outside docs/reviews and docs/plans hits only the spec under review.

#### C3 — SURVIVED
- evidence: `antigravity.google/docs/rules.md:19; antigravity.google/docs/customization-discovery.md:38`
- reasoning: Fetched both pages. The quoted sentence is present. The discovery lists in rules.md and customization-discovery.md name AGENTS.md, GEMINI.md and .agents/rules/*.md at each level. Grepping rules, build-plugins, hooks, permissions, customization-discovery, sandbox and plugins for CLAUDE.md returned no hit, so CLAUDE.md is outside every documented discovery list.

#### C4 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/detectors/typescript_bridge.py:20; plugins/arch-compliance/hooks/posttooluse_gate.py:40; plugins/arch-compliance/hooks/approval_prompt.py:23; config/architecture/ARCHITECTURE.md:296`
- reasoning: parents[3] of python/acf/detectors/typescript_bridge.py is the plugin root, so _PACK_ROOT is <root of the imported acf>/detectors/typescript. The gate hook inserts its own _PLUGIN_ROOT/python at sys.path[0] before importing acf. The doctrine independently says hooks run the installed copy's hooks/ and python/. The console script imports the pip-installed (editable) acf.

#### C5 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_allow.py:55; plugins/arch-compliance/tests/test_cli_allow.py:196; plugins/arch-compliance/tests/test_cli_allow.py:202`
- reasoning: The only os.environ read in cli_allow.py is CLAUDE_CODE_CHILD_SESSION, conjoined with fingerprint is None and not revoke. test_child_session_revoke_without_fingerprint pins that --revoke succeeds in a child session.

#### C6 — UNPROVEN
- evidence: `Searched every docs page listed in https://antigravity.google/llms.txt for ANTIGRAVITY_*, the repository tree, and the locally installed Antigravity files.`
- reasoning: No Antigravity docs page names ANTIGRAVITY_AGENT; the only ANTIGRAVITY_* hits were ANTIGRAVITY_PYTHON, ANTIGRAVITY_RESOLVING_ENVIRONMENT and ANTIGRAVITY_MIC. The repository commits no probe output. Partial corroboration: the installed resources/bin/language_server.exe contains the literal ANTIGRAVITY_AGENT=1, and a locally installed plugin (data-agent-kit-plugin dak-setup.js) tests for ANTIGRAVITY_AGENT or ANTIGRAVITY_CONVERSATION_ID in env to detect agy-cli. Neither ties the variable to run_command children in the App, CLI, IDE, sandboxed and subagent cases. Neither shows it is absent from the user's own Antigravity integrated terminal, which Decision 4 also needs. A committed probe per surface would establish it.

#### C7 — SURVIVED
- evidence: `antigravity.google/docs/build-plugins.md:461`
- reasoning: Fetched the page. It states that any non-zero exit code is logged as a hook execution error and ignored (failing open).

#### C8 — SURVIVED
- evidence: `antigravity.google/docs/hooks.md:124; antigravity.google/docs/hooks.md:369`
- reasoning: The Supported events table lists SessionStart, PreToolUse, PostToolUse, PreInvocation, PostInvocation and Stop, with no SubagentStart. PostToolUse output is documented as an empty JSON object. PreToolUse does accept an 'overwrite' of toolCall.args and can match invoke_subagent, so the absence of SubagentStart does not by itself rule out constraint injection; see the unanchored finding.

#### C9 — SURVIVED
- evidence: `docs/design/HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md:148; plugins/arch-compliance/python/acf/cli_allow.py:55`
- reasoning: Line 148 carries the quoted clause and says it still holds and is accepted. cli_allow checks no other variable, so an unmarked agent is undetected. Caveat: the source's second sentence, dropped by the spec, says Claude Code's tool permissions govern an agent doing either, and the bullet is headed 'Not a wall against a determined agent'. The spec replaces that governor with 'the user's own tool permissions' and extends the residual to ordinary agents on other harnesses.

#### C10 — REFUTED
- evidence: `antigravity.google/docs/permissions.md:136; antigravity.google/docs/permissions.md:36`
- reasoning: The exceptions are incomplete. Under Default, commands outside the sandbox prompt 'unless already allowed or denied by a command rule'. A user's command(...) allow rule covering the command (for example command(python) or command(*)) therefore lets an acf-allow or python -c write run outside the sandbox with no prompt, with neither write_file(~/.acf/) nor Turbo. Inside the sandbox the command is contained, and the prompt arises only if the agent asks to run outside it. Where the sandbox is unavailable, Default is not the selected preset at all (Request Review is). The quoted clause sits in the list that applies only when an action is not explicitly listed.

#### C11 — UNPROVEN
- evidence: `Traced the proposed check in spec section 5.3 against plugins/arch-compliance/python/acf/cli_allow.py; no source for the environment premise (see C6).`
- reasoning: The refusal is preset-independent in code, but whether it blocks under every preset rests entirely on ANTIGRAVITY_AGENT=1 reaching the process in sandboxed (Default, Auto) and unsandboxed (Request Review, Turbo) runs on each surface. The spec offers one observation in one unspecified preset. No documentation or committed evidence covers the rest.

#### C12 — REFUTED
- evidence: `plugins/arch-compliance/python/acf/diff.py:101; plugins/arch-compliance/python/acf/diff.py:109; plugins/arch-compliance/tests/test_diff_cli.py:172; plugins/arch-compliance/skills/acf-setup/SKILL.md:214; plugins/arch-compliance/skills/acf-setup/SKILL.md:267`
- reasoning: Worktree mode passes no arguments, so it runs bare `git diff --name-only --diff-filter=ACMR`: unstaged changes to tracked files only. Untracked files, staged files and work committed on the branch are not scanned. A Superpowers implementer subagent commits its work, so the tree is clean at pre-completion and the gate prints 'No findings.' and exits 0. test_diff_cli.py:172 pins exit 0 on a clean tree. I ran the underlying git commands here: bare git diff lists nothing, while origin/main...HEAD lists the committed spec. The pre-push hook and CI scan committed work, but /acf-setup only prints them for the user to paste (SKILL.md:214), so they may be absent, and pre-push has the documented gaps at 266-269. The deferral's first named mechanism does not catch what it is claimed to catch. The README itself says a fresh checkout has an empty staged/worktree diff and to use --base.

#### C13 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/judge.py:25; plugins/arch-compliance/python/acf/judge.py:66; plugins/arch-compliance/python/acf/judge.py:94; plugins/arch-compliance/tests/test_judge.py:72`
- reasoning: DEFAULT_PROVIDER is anthropic, ACF_JUDGE_PROVIDER is read at 66, and Gemini keys resolve GEMINI_API_KEY then GOOGLE_API_KEY. The doctrine records the default and the no-fallback rule at ARCHITECTURE.md:226-229.

#### C14 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/approval.py:168; plugins/arch-compliance/tests/test_approval.py:190; plugins/arch-compliance/tests/test_approval.py:393`
- reasoning: check_approval returns NOT_NEEDED before store_path() at 170 and read_store at 175. test_not_needed_runs_no_git pins the early exit.

#### C15 — SURVIVED
- evidence: `docs/design/PLUGIN_SELF_HOSTING_AND_DOCTRINE.md:559; config/architecture/ARCHITECTURE.md:283; plugins/arch-compliance/python/acf/detectors/typescript_bridge.py:124; CLAUDE.md:39`
- reasoning: Follow-up 1 declares encoding on the subprocess calls of section 4.1 item 7. typescript_bridge.py:124 is still text=True with no encoding. CLAUDE.md:37-39 conditions the PYTHONUTF8 instruction on that fix. grep for text=True in the package also finds adr/citations.py:61, but the instruction concerns the diff gate, which does not use it.

#### C16 — REFUTED
- evidence: `antigravity.google/docs/customization-discovery.md:186`
- reasoning: The docs state the opposite under 'Which customization wins': 'Skills from a plugin are named <plugin>:<skill>, so they don't conflict with your other skills.' Same-name priority applies to non-plugin locations (personal repository folder, workspace, ~/.gemini/config, built-in). Loose copies therefore do not shadow plugin skills by precedence; both load under different names. The documented top-priority folders for same-name skills in the CLI are ~/.gemini/antigravity-cli/skills/ and ~/.gemini/skills/, which the spec never mentions.

#### C17 — SURVIVED
- evidence: `code.claude.com/docs/en/memory.md:367; code.claude.com/docs/en/memory.md:136; code.claude.com/docs/en/memory.md:438`
- reasoning: Fetched. Direct AGENTS.md reading needs v2.1.277 and the page says to import it from CLAUDE.md otherwise (367, 414-422). An import is external only when its path resolves outside the working directory (136). Keeping @AGENTS.md never makes Claude read AGENTS.md twice, under any Project instructions value (438).

#### C18 — REFUTED
- evidence: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:205; plugins/arch-compliance/skills/architecture-review/SKILL.md:185; plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:60; plugins/arch-compliance/skills/adversarial-design-review/reviewers/refuter.md:7; antigravity.google/docs/hooks.md:193`
- reasoning: The stated mechanism is false for two of the four: grep for dispatching-parallel-agents under skills/ finds only adversarial-design-review and architecture-review. post-merge-housekeeping dispatches inline and responding-to-adversarial-review names only receiving-code-review. The two that do dispatch need per-agent controls with Claude Code tool names: allowlists Read, Grep, Glob, read-only Bash (SKILL.md:205-206, reviewers/*.md, rules/_contract.md:51), and architecture-review 'Dispatch each agent with its model set to auditor_model'. Antigravity's invoke_subagent takes Prompt, Role, TypeName and Workspace. define_subagent takes name, description, system_prompt and enable_* flags. Neither takes a tool allowlist or model. Superpowers' antigravity-tools.md maps dispatch to self/research and task tracking only, not these tool names or allowlists. The per-agent allowlist and model the skills require are not expressible as written. Post-merge also uses gh and PowerShell, not only Python and git.

#### C19 — REFUTED
- evidence: `README.md:106; README.md:32; config/architecture/ARCHITECTURE.md:290; docs/guides/SUPERPOWERS_COMPLEMENT.md:63; SECURITY.md:10`
- reasoning: Narrow refutation. The README row says to update the 'Hooks (Claude Code)' heading, but README.md:106 is '## Hooks' and no heading of that name exists in README (git grep for '(Claude Code)' hits README.md:13 only). If the row means 'rename to', it does not say so. The other ranges hold what the table describes: README 3, 9-25, 32 and 65, SECURITY 10, ARCHITECTURE 9-13, 180-193 and 290-297, and SUPERPOWERS_COMPLEMENT 3-36 and 63-90.

#### C20 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_allow.py:55; plugins/arch-compliance/skills/acf-approve/SKILL.md:21; plugins/arch-compliance/hooks/hooks.json:10; antigravity.google/docs/build-plugins.md:542; antigravity.google/docs/permissions.md:32`
- reasoning: Each link checked. With CLAUDE_CODE_CHILD_SESSION unset, cli_allow goes straight to write_approval. The guard is registered only in hooks/hooks.json, which a native Antigravity plugin does not load. Turbo allows unrestricted commands and the full filesystem. ARCHITECTURE.md:185-186 makes the hook's prompt the approval. The spec's inclusion of Auto is not established: Auto runs only commands judged safe and reversible outside the sandbox. The chain holds for Turbo, and for a command() allow rule under Default.

#### C21 — REFUTED
- evidence: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:205; plugins/arch-compliance/skills/architecture-review/SKILL.md:185; antigravity.google/docs/plugins.md:154`
- reasoning: Two links fail. First, other Claude-only surfaces exist that the four omit: the gate and audit skills' Claude Code tool-name allowlists and per-agent model dispatch (see C18). Second, 'without ad-hoc manual copying' omits a documented path: `agy plugin import claude` migrates plugins from ~/.claude/plugins or a given directory. The spec neither considers it nor says why it does not serve, so the missing-manifest link is not established as what prevents installation.

#### C22 — SURVIVED
- evidence: `tests/test_self_host.py:56; plugins/arch-compliance/tests/test_adr_skill_prose.py:32; plugins/arch-compliance/tests/test_review_packs.py:18; docs/design/PLUGIN_SELF_HOSTING_AND_DOCTRINE.md:505`
- reasoning: git grep for CLAUDE.md outside docs/reviews and docs/plans: the only code hits are two FORBIDDEN string lists, which check other files for the literal. test_self_host reads the doctrine and scripts/check_installed_skills.py, not CLAUDE.md. There are no hits in hooks, scripts, .github, config or profiles. The remaining references (for example CLAUDE.md:37-39 in the v0.3.5 spec, CLAUDE.md:36 in HOST_DETECTOR_EXTENSION_POINT) are historical specs the design leaves as written. The content moves and the import expands it.

#### C23 — REFUTED
- evidence: `code.claude.com/docs/en/skills.md:167; code.claude.com/docs/en/skills.md:223; antigravity.google/docs/customization-discovery.md:186; CLAUDE.md:15; CLAUDE.md:20`
- reasoning: The description half holds: '(Claude Code).' in plugin.json has no reader. The rename half does not. Claude Code documents plugin skills as invoked by /plugin-name:skill-name and always namespaced, so bare /adversarial-design-review and bare responding-to-adversarial-review are not the documented plugin forms. Section 5.2 keeps the Claude form in parentheses for the first only and drops the prefix entirely for responding-to-adversarial-review, while asserting the instructions 'resolve in both harnesses'. On Antigravity the docs also name plugin skills <plugin>:<skill> in one place and /<skill-name> in plugins.md:37, so the bare form is not uniformly documented there either.

### Unanchored findings

- **important**: For a live-clone install the spec defines INSTALL_PATH as the relative path plugins/arch-compliance, so check_installed_skills.py compares the clone with itself and always passes; run from a worktree it also never looks at the checkout registered in plugins.json that Antigravity actually loads, so the Release discipline byte check, test 6.2(5) and acceptance 8.3 are vacuous.
  - evidence: `scripts/check_installed_skills.py:46`
- **important**: Inside Antigravity's sandbox unmounted paths are documented as invisible on macOS and Linux, and read_store returns an empty store when the file is not visible, so with host rows acf-check-diff and acf-approval-status would report MISSING ('no approval') rather than prompt as the section 7 risk row says, sending the user to re-approve in a loop.
  - evidence: `plugins/arch-compliance/python/acf/approval.py:114`
- **important**: Section 7 and the setup step consider sandbox access only to ~/.acf/approvals.json, but the Default and Auto sandboxes make everything outside the workspace and system mounts inaccessible (on Windows, the user profile), which covers an editable acf checkout, its node_modules and a linked worktree's git common dir, so acf-check-diff may not run in the sandbox for any host, including built-in-only ones.
  - evidence: `antigravity.google/docs/sandbox.md:111`
- **advisory**: The offered permission entry read_file(~/.acf/approvals.json) uses ~, while the permissions docs say read_file matches absolute paths or workspace-relative paths and show no ~ expansion (the discovery docs say manifest paths do not expand ~), so the printed rule may never match.
  - evidence: `antigravity.google/docs/permissions.md:86`
- **advisory**: Option C is rejected because there is no SubagentStart, but PreToolUse on invoke_subagent can return 'overwrite' to rewrite the subagent prompt arguments, a stateless injection route the rejection does not consider.
  - evidence: `antigravity.google/docs/hooks.md:193`
- **important**: /acf-setup Step 1 would tell users to delete loose skill folders because they shadow plugins; the documented naming (<plugin>:<skill>) says they do not conflict, and the folders documented as taking priority in the CLI (~/.gemini/antigravity-cli/skills/, ~/.gemini/skills/) are not checked.
  - evidence: `antigravity.google/docs/customization-discovery.md:186`

### Looked for but did not find

- any Antigravity docs page documenting ANTIGRAVITY_AGENT
- a committed probe or evidence file for ANTIGRAVITY_AGENT in the repository
- any test, script, hook, workflow or doctrine reading CLAUDE.md content
- any consumer of the '(Claude Code).' plugin description string
- any CLAUDE_PROJECT_DIR or CLAUDE_PLUGIN_ROOT use in plugins/arch-compliance/python
- a worktree-mode code path that includes untracked, staged or committed changes
- a Superpowers Antigravity mapping for Read/Grep/Glob/Bash allowlists or a per-agent model
- dispatching-parallel-agents in post-merge-housekeeping or responding-to-adversarial-review
- a docs statement that plugin rules/AGENTS.md needs frontmatter (build-plugins.md:431 says none is required, so that premise holds)
- a manifest key in section 5.1 outside the published plugin.json schema

## compliance

### Claim verdicts

#### C24 — REFUTED
- evidence: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:157; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:159; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:160; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:224; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:225; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:291; config/architecture/ARCHITECTURE.md:304-306`
- reasoning: The mandate requires exactly one canonical definition of a decision procedure. The two files are not disjoint. The plugin rule states the override contract, the adr.yml terminal-state gate, subagent mandate propagation, and `acf-check-diff --mode worktree --call-site precommit` before completion. Step 6c writes the same four items into <host>/AGENTS.md: host doctrine wins, the terminal-state rule when adr.yml is present, mandates in subagent briefs, and the identical command. The spec's own risk table says the two files 'both require' propagation and the command. Antigravity loads both always. The host copy can also drift, since it is committed in hosts and the plugin cannot update it. The overlap is not recorded as an accepted breach in the doctrine section, which is how the doctrine handles known duplicates (for example APPROVAL_NEEDLES).

#### C25 — UNPROVEN
- evidence: `config/architecture/ARCHITECTURE.md:180-191; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:250; plugins/arch-compliance/hooks/approval_prompt.py:32-35; plugins/arch-compliance/python/acf/cli_allow.py:54-65`
- reasoning: The Claude half of the two-channel statement matches the hook. The Antigravity half rests on (a) an environment variable seen once under one hub version, with no committed evidence, and (b) a CLI refusal only. In Claude Code the hook also guards the store itself: file tools and shell commands naming approvals.json. No equivalent exists on Antigravity. A file-tool write to ~/.acf/approvals.json, or a Python call to write_approval, is not refused under Turbo or a write grant, as spec section 4 concedes. 'Approval remains the user's act' is therefore not established. The planned doctrine text names only the Claude and ANTIGRAVITY_AGENT channels. It does not state the residual for Antigravity store writes, or for the third class the change newly documents as supported (generic Agent-Skills harnesses, where only prose stops acf-allow). The replacement doctrine wording is not given, so its accuracy cannot be checked.

#### C26 — REFUTED
- evidence: `config/architecture/ARCHITECTURE.md:117-123; plugins/arch-compliance/python/acf/repo.py:1-8; plugins/arch-compliance/tests/test_repo_paths.py:14`
- reasoning: The section's text is: 'acf.repo is the one declaration of where ACF looks inside a host repository and of the per-user approval store's path relative to the home directory'. It governs where host-layout and approval-store paths are declared. It says nothing about user-editor configuration such as ~/.gemini/config/plugins.json and does not exclude such a path from the acf package. The row's test matches only config/architecture spellings. An acf-install script could conform, so rejecting approach 2 may be good judgement but the cited section does not require it.

#### C27 — REFUTED
- evidence: `config/architecture/ARCHITECTURE.md:290-295; scripts/check_installed_skills.py:24; scripts/check_installed_skills.py:46; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:169; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:108; plugins/arch-compliance/python/acf/review/prepass.py:19`
- reasoning: The version-bump half holds (pyproject plus manifests). The byte-check half does not. The rule is that 'the installed copy ... is byte-checked against the clone', so it must compare the copy the harness loads with the checkout under work. For live registration the spec sets INSTALL_PATH to the relative path `plugins/arch-compliance`, while the script's clone is its own parents[1]. The two resolve to the same tree, so the check always passes. Worktrees are ordinary here (prepass excludes .worktrees/). From a worktree, Antigravity loads skills from the registered main clone, but the prescribed command compares the worktree with itself and reports 'identical', even when the branch changed gate skills. 'Identical by construction' holds only when the registered clone is the running checkout. The test in section 6.2 item 5 and acceptance item 3 pin this self-comparison. The section's post-merge tag duty is also not mentioned.

#### C28 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:239-247; plugins/arch-compliance/tests/test_adr_skill_prose.py:73-79; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:157`
- reasoning: The row's test scans the gate, housekeeping and architecture-review files against FORBIDDEN, and the design leaves those directories unchanged. The proposed rules/AGENTS.md text contains none of the FORBIDDEN strings and names no host repository, only harness and acf.repo layout terms. acf-setup and acf-approve, which do change, are stated in the doctrine as having no row, and the planned edits name harnesses, not hosts.

#### C29 — REFUTED
- evidence: `config/architecture/ARCHITECTURE.md:265-269; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:52; config/architecture/ARCHITECTURE.md:292-295; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:119`
- reasoning: The doctrine bars load-bearing 'every/all/only' without a re-runnable recipe. Section 1.1 item 2 asserts repository and host instructions 'live only in CLAUDE.md and Claude hooks', with no recipe. It is false: the byte-check rule is also in config/architecture/ARCHITECTURE.md:292-295, and that file also states that its rules win over Superpowers defaults (lines 13-15). The spec also says Decision 4 blocks non-adversarial execution of acf-allow 'under every preset', resting on one uncommitted observation of one hub version, and that 'every teammate and every AGENTS.md-reading tool' receives the rules. Neither has a recipe. The section 5.5 disclaimer covers only its own table.

#### C30 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:28-32; config/architecture/ARCHITECTURE.md:50-55; plugins/arch-compliance/python/acf/cli_allow.py:54-65; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:185`
- reasoning: The refusal prints an actionable message to stderr and returns 1 before resolve_repo, with no swallowed exception, default, hasattr probe or fallback path. It follows the existing CLAUDE_CODE_CHILD_SESSION refusal in the same function.

#### C31 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:259-261; plugins/arch-compliance/python/acf/cli_allow.py:54-65; plugins/arch-compliance/python/acf/detectors/typescript_bridge.py:99-101`
- reasoning: The design adds no Python export. The refusal is an inline branch in main, the registered acf-allow entry point. The _PACK_ROOT value the setup snippet reads already has package call sites. The manifest and rule are data files for an external loader, not exports under this section.

### Unanchored findings

- **blocking**: The hookless pre-completion gate `acf-check-diff --mode worktree --call-site precommit` cannot see the work it gates: worktree mode is plain `git diff` (unstaged tracked edits), so after normal per-task commits, or for staged or untracked new files, per-file rows scan an empty diff and print 'No findings.' with exit 0, though the rule tells agents to run it before claiming branch verification complete and section 7 uses it as the mitigation for the missing PostToolUse hook; `--base origin/<default>` would be needed for committed work.
  - evidence: `plugins/arch-compliance/python/acf/diff.py:95-101; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:160; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:291`
- **important**: The live-clone INSTALL_PATH makes the mandatory gate byte-check compare a checkout with itself, so from a worktree it passes while Antigravity loads a different checkout's gate skills.
  - evidence: `scripts/check_installed_skills.py:24; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:169`
- **important**: The Trust boundary rewrite does not plan to record that on Antigravity nothing guards direct writes to the approval store, nor that a generic unhooked harness is held by prose alone, although the change documents installing on such harnesses.
  - evidence: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:250; plugins/arch-compliance/hooks/approval_prompt.py:32-35`
- **advisory**: The doctrine's governed-surface list and its Prose-names-no-host coverage statement are not updated for plugins/arch-compliance/rules/AGENTS.md or root AGENTS.md, although a new test holds the rule file to FORBIDDEN, so the doctrine's record of what is governed and tested goes stale.
  - evidence: `config/architecture/ARCHITECTURE.md:3-9; config/architecture/ARCHITECTURE.md:239-247`

### Looked for but did not find

- One base exception: no exception class is added
- POSIX paths: no path is persisted; printed paths use as_posix()
- Declared text decoding: no runtime subprocess or prose read is added; the known typescript_bridge debt is named as a follow-up
- Frozen ledger format: no ledger field is touched
- FSM transitions / Facade sinks / React boundaries / Fail-loud ratchet: unenforced here and not touched
- Build artifacts: no dist/ or build/ path is added
- Declared, never defaulted: adr.yml and review.yml are unchanged (adr.yml holds only runs_dir and ledger_path); Step 6c asks the user for spec and plan paths; the judge default is unchanged

### Unstated mandates

- ## High-frequency misses — names 'A completeness claim in a spec or test with no recipe behind it' and 'A check re-implemented in a test or a skill'; the spec never names this section, carries recipe-less quantifiers in sections 1.1 and 4, and re-encodes the external schema key list in a test

## sweeper

### Claim verdicts

#### C32 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_allow.py:55; plugins/arch-compliance/tests/conftest.py:18; plugins/arch-compliance/hooks/approval_prompt.py:32`
- reasoning: Searched by behaviour for code that decides whether the caller is an agent session (CHILD_SESSION, agent session, os.environ) outside docs/reviews, docs/plans and docs/design. The only runtime read of a session variable is cli_allow.py:55; conftest.py:18 only clears it. approval_prompt.py decides on command text and permission_mode, not on an agent-session variable, so it is a different decision. The new branch sits in the same function before resolve_repo. It is a second predicate in one owner, not a second owner.

#### C33 — REFUTED
- evidence: `plugins/arch-compliance/hooks/constraints_template.md:4; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:223; plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:143; README.md:24`
- reasoning: Decomposed rules/AGENTS.md into its four rules and searched for each. Override contract: also in constraints_template.md:4, README.md:24, the SUPERPOWERS_COMPLEMENT.md override section and config/architecture/ARCHITECTURE.md:13. Cleared-outcome list and terminal state: also in the gate skill and in the moved root AGENTS.md. Subagent propagation and the exact acf-check-diff --mode worktree --call-site precommit requirement: the Step 6c template writes both into every host AGENTS.md, along with the doctrine-wins sentence and the terminal-state rule. All four portable rules are therefore written twice by this design. Spec section 7 says the plugin rule and the host AGENTS.md 'both require' two of them. The concerns are not disjoint.

#### C34 — REFUTED
- evidence: `plugins/arch-compliance/tests/test_adr_skill_invariants.py:44; tests/test_check_installed_skills.py:41; scripts/check_installed_skills.py:28`
- reasoning: Searched for tests asserting SKILL.md frontmatter. test_adr_skill_invariants.py:44-49 already asserts the --- opener, name equal to the directory name and a description, for three of the seven skills. The spec's item 3 repeats that assertion and never names the existing test. Item 5 calls differing_files with install path REPO_ROOT/plugins/arch-compliance and clone REPO_ROOT; scripts/check_installed_skills.py:28-35 then compares each file with itself, so it cannot fail. The non-vacuous identical-tree case is already tests/test_check_installed_skills.py:41. No existing test checks version equality between pyproject.toml and plugin.json, so that part is new.

#### C35 — REFUTED
- evidence: `README.md:24; plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:3; docs/design/ADR_GATE_HOST_CONTRACT.md:190; config/architecture/ARCHITECTURE.md:198`
- reasoning: Searched for who decides that the spec gate is mandatory. The existing contract is the host's doctrine ('where the host's doctrine requires it': README.md:24, gate skill :3, ADR_GATE_HOST_CONTRACT.md:190); adr.yml owns only runs_dir and ledger_path. Step 6c asks whether adr.yml will gate brainstorming to writing-plans and writes the terminal-state rule into host AGENTS.md. rules/AGENTS.md item 2 makes the file's existence the trigger. That adds two declarations of the requirement beside ARCHITECTURE.md. The doctrine-wins pointer and the pre-completion command are also restated in the host file.

#### C36 — REFUTED
- evidence: `plugins/arch-compliance/hooks/posttooluse_gate.py:160; scripts/check_installed_skills.py:6; plugins/arch-compliance/python/acf/approval.py:193; config/architecture/ARCHITECTURE.md:300`
- reasoning: The recipes sweep by name. Redone by behaviour ('permission prompt', installPath, installed_plugins, version statements, hook-event names). (1) posttooluse_gate.py:160 tells the agent 'the user approves at a permission prompt. Never approve another way.', the same contract the spec changes in require_approval (approval.py:193); no recipe matches it and no table row covers it. (2) The pattern 'plugin\.json' does not match 'installed_plugins.json', so scripts/check_installed_skills.py:6 and CLAUDE.md:24 are in the table only by inspection. (3) approval.py:193 matches no recipe either. (4) ARCHITECTURE.md:300 'No row: no test enforces this yet.' becomes false once the version-parity test lands and lies outside the cited :290-297. I also checked acf-mandate (:139 names acf-approve only), marketplace.json (no Claude wording or version), hooks.json:2 and the check-diff action; none of these needs a change.

#### C37 — REFUTED
- evidence: `docs/design/HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md:114; docs/design/HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md:272; docs/design/PLUGIN_SELF_HOSTING_AND_DOCTRINE.md:333`
- reasoning: Searched docs/design for approval-channel, CLAUDE.md, spec-gate and setup contracts. HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md Decision 3 (:114) and the section 5.6 step 4 contract (:287) fix one channel, and :272 fixes the require_approval text; this design replaces the text and splits the step. PLUGIN_SELF_HOSTING_AND_DOCTRINE.md section 5.3 (:333-348) declares CLAUDE.md as the session-process file; this design empties it to an import. ADR_GATE_HOST_CONTRACT.md:190 makes doctrine the trigger of the gate. The spec has no Supersedes block; it cites the first only for the :147-148 residual and the second only for follow-up 1. The prior approval spec's header (:11-24) shows the repository's practice of listing superseded clauses.

### Unanchored findings

- **blocking**: The pre-completion gate that replaces PostToolUse on hookless harnesses (`acf-check-diff --mode worktree --call-site precommit`) runs a bare `git diff`, so it sees only unstaged edits to tracked files; staged, untracked and already committed work is not scanned and the run exits clean at the moment the agent claims completion, especially under commit-per-task Superpowers flows. The existing pre-push and CI shape uses `--base`.
  - evidence: `plugins/arch-compliance/python/acf/diff.py:101`
- **important**: rules/AGENTS.md triggers the spec gate on the existence of config/architecture/adr.yml, while the existing contract triggers it where the host's doctrine requires it; a host whose doctrine requires the gate but lacks adr.yml is silently skipped by the rule instead of failing loud, and a host with adr.yml but no doctrine requirement becomes gated.
  - evidence: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:3`
- **important**: rules/AGENTS.md and the Step 6c host AGENTS.md template restate the same four rules (doctrine wins, gate terminal state, subagent propagation, pre-completion command), contradicting Decision 2's 'disjoint concerns' and Single point of definition; host copies committed at setup will drift from the plugin rule.
  - evidence: `config/architecture/ARCHITECTURE.md:304`
- **important**: Rule 4 has the agent decide whether the registry 'declares active precommit rows' before running the gate, but acf-setup Step 8 says 'The gate's own check decides; do not restate it by reading the YAML'; the CLI already refuses a site that selects no active row, so this is a second owner of that decision.
  - evidence: `plugins/arch-compliance/skills/acf-setup/SKILL.md:216`
- **important**: The PostToolUse hook notice still says the user approves at a permission prompt and 'Never approve another way', while the sibling refusal in approval.py is changed to allow the user's own terminal; the two gate messages state different approval contracts after this change.
  - evidence: `plugins/arch-compliance/hooks/posttooluse_gate.py:160`
- **important**: The spec changes the approval channel, the require_approval text and acf-approve step 4 fixed by the approved per-repository approval spec, and empties the CLAUDE.md session-process file declared by the self-hosting spec, with no Supersedes statement naming those clauses.
  - evidence: `docs/design/HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md:114`
- **important**: The live-clone byte-check test compares plugins/arch-compliance/skills with itself (install path equals the clone's plugin directory), so it cannot fail; acceptance item 3 is vacuous for the same reason.
  - evidence: `scripts/check_installed_skills.py:28`
- **advisory**: The skill-frontmatter test duplicates test_both_skills_have_frontmatter_with_a_name_and_description over a wider set instead of widening that test.
  - evidence: `plugins/arch-compliance/tests/test_adr_skill_invariants.py:44`
- **advisory**: Doctrine alignment omits three sites: Release discipline's closing 'No row: no test enforces this yet.' becomes false, the governed-population intro (:3-9) does not name plugins/arch-compliance/rules/, and the recorded-copies list in Single point of definition does not record the new three-manifest version copy or the host/plugin rule copies.
  - evidence: `config/architecture/ARCHITECTURE.md:300`
- **advisory**: Step 4 has skill prose import the private `_PACK_ROOT` to print the npm ci directory, a second path beside the bridge's own DetectorPackError, which already prints the exact `npm ci --prefix` command for the resolved pack.
  - evidence: `plugins/arch-compliance/python/acf/detectors/typescript_bridge.py:28`

### Looked for but did not find

- other runtime readers of an agent-session environment variable: CHILD_SESSION, agent session, agent_session
- an existing version-parity test between pyproject.toml and plugin.json: plugin.json, pyproject, tomllib in *.py
- an on-record rejection of Antigravity or AGENTS.md support: Antigravity, AGENTS.md, harness, Codex in docs/design (ARCH_COMPLIANCE_FOR_SUPERPOWERS.md:38 defers Cursor packaging only)
- approval-at-prompt, installPath or version statements in acf-mandate, marketplace.json and the check-diff action: permission prompt, installed_plugins, version, Claude

### Relationships

- PARTIAL_OVERLAP: `plugins/arch-compliance/rules/AGENTS.md items 1-4` — responsibility `state the always-on ACF activation contract to an agent` — existing `plugins/arch-compliance/hooks/constraints_template.md:4`
  - resolution: Shared R: the override contract and enforcement expectations given to an agent. Make one portable contract text the owner. rules/AGENTS.md holds the hookless-only parts (activation, propagation); the override sentence and expectations live once, with constraints_template.md keeping only the rendered mandates and excerpt around that text, or a test pinning the two sentences equal.
- PARTIAL_OVERLAP: `acf-setup Step 6c host AGENTS.md section` — responsibility `state doctrine-wins, gate terminal state, subagent propagation and the pre-completion command` — existing `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:223`
  - resolution: Choose one owner per rule. Either the host file carries only host declarations (spec and plan directories, release and citation notes) and rules/AGENTS.md carries the four portable rules, or, because other AGENTS.md readers never load the plugin rule, the host file is the sole carrier and rules/AGENTS.md shrinks to 'when .acf/enabled exists, read and follow the repository AGENTS.md and config/architecture'. If both must stay, record the copy in Single point of definition with a pinning test on one template.
- BOUNDARY_CUT: `rules/AGENTS.md item 2 and the Step 6c gating question` — responsibility `decide whether the spec gate is mandatory` — existing `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:3`
  - resolution: Keep the host doctrine as the one owner of the requirement. The rule points at it ('run the gate where config/architecture/ARCHITECTURE.md requires it') and leaves missing adr.yml to the skill's own loud refusal; or move the requirement to adr.yml explicitly, updating README.md:24, the skill description and ADR_GATE_HOST_CONTRACT.
- SUBSUMED: `rules/AGENTS.md item 4 precommit-row condition` — responsibility `decide whether a call site selects any active row` — existing `plugins/arch-compliance/skills/acf-setup/SKILL.md:216`
  - resolution: Run the gate unconditionally and treat a 'selects no active' refusal as 'no rows at this site'; delete the by-eye condition.
- SUBSUMED: `test_antigravity_plugin.py skill frontmatter test` — responsibility `validate SKILL.md frontmatter name and description` — existing `plugins/arch-compliance/tests/test_adr_skill_invariants.py:44`
  - resolution: Generalize the existing test to every skill directory with the stricter YAML checks and drop the sibling.
- IDENTICAL: `test_antigravity_plugin.py live-clone differing_files test` — responsibility `verify identical trees produce no difference` — existing `tests/test_check_installed_skills.py:41`
  - resolution: Delete the new self-comparison; the existing test pins the identical case on two real trees.
- SUBSUMED: `rules/AGENTS.md FORBIDDEN check` — responsibility `refuse origin-host vocabulary in shipped prose` — existing `plugins/arch-compliance/tests/test_adr_skill_prose.py:73`
  - resolution: Add rules/AGENTS.md to FILES in test_adr_skill_prose.py so the existing scanner covers it; test_review_packs.py:17 already holds a second list, so do not add a third scanner.
- ADJACENT: `ANTIGRAVITY_AGENT refusal` — responsibility `decide whether an agent session may run acf-allow` — existing `plugins/arch-compliance/python/acf/cli_allow.py:55`
  - resolution: Same function, same owner; no merge needed.
  - non-merge: One branch demands a fingerprint because a PreToolUse hook prompts; the other refuses every mode because no hook guards that harness. The outcomes and preconditions differ, and both stay in cli_allow.main.
- PARTIAL_OVERLAP: `require_approval message naming the terminal channel` — responsibility `tell the agent which approval channel exists` — existing `plugins/arch-compliance/hooks/posttooluse_gate.py:160`
  - resolution: Have both messages name the acf-approve skill and leave the channel to it, or share one channel clause constant from acf.approval; at minimum change the hook notice in the same edit.
- PARTIAL_OVERLAP: `acf-setup Step 4 _PACK_ROOT lookup` — responsibility `derive the npm ci directory for the TypeScript pack` — existing `plugins/arch-compliance/python/acf/detectors/typescript_bridge.py:28`
  - resolution: Expose one public pack-root or install-hint helper in typescript_bridge, consumed by both the DetectorPackError text and the setup snippet.

### Two-owner counts

- state the host-doctrine-wins override contract (constraints_template, README, SUPERPOWERS_COMPLEMENT, ARCHITECTURE.md, rules/AGENTS.md, host AGENTS.md): 6
- declare when the spec gate is mandatory (host doctrine, rules/AGENTS.md, host AGENTS.md): 3
- state the cleared outcomes that allow writing-plans (gate skill, rules/AGENTS.md, AGENTS.md): 3
- require subagent mandate propagation and the pre-completion acf-check-diff run (rules/AGENTS.md, host AGENTS.md): 2
- decide whether precommit selects active rows (CLI, rules/AGENTS.md item 4): 2
- declare the plugin version (pyproject, Claude manifest, Antigravity manifest): 3
- validate SKILL.md frontmatter (test_adr_skill_invariants, test_antigravity_plugin): 2
- tell the agent the approval channel in gate messages (approval.py, posttooluse_gate.py): 2

### Document conflicts

- `docs/design/HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md:114` (contradicts): An agent may start `acf-allow`, and only the user's answer at a Claude Code permission prompt lets it run.
- `docs/design/HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md:272` (contradicts): then acf-allow --fingerprint at a permission prompt the user answers
- `docs/design/PLUGIN_SELF_HOSTING_AND_DOCTRINE.md:333` (contradicts): Session process (`CLAUDE.md`) and the byte check
- `docs/design/ADR_GATE_HOST_CONTRACT.md:190` (contradicts): where the host's doctrine requires it
- `docs/design/ARCH_COMPLIANCE_FOR_SUPERPOWERS.md:51` (restates): the host architecture + registry win; document that explicitly

## hardening

### Claim verdicts

#### C38 — REFUTED
- evidence: `plugins/arch-compliance/python/acf/cli_allow.py:54`
- reasoning: The refusal is a denylist on one vendor variable. At cli_allow.py:54-90, absence of both variables falls through to write_approval, so the default is allow. The spec's option tables (2.1, 2.2) do not list a positive-evidence design: refuse unless (CLAUDE_CODE_CHILD_SESSION==1 and --fingerprint or --revoke) or an interactive terminal. The hook for it exists, since isatty is already used at plugins/arch-compliance/hooks/inject_constraints.py:141. ANTIGRAVITY_AGENT did not appear in the Antigravity doc pages searched (permissions, sandbox, hooks, rules, settings, agent-settings, plugins, skills, subagents, changelog). The spec rests on one observation under hub-2.35.0. The section 7 mitigation for a rename is prose plus the sandbox, but permissions.md lists the sandbox as Disabled under Turbo and Request Review, so under Turbo an unset variable gives an unprompted write. The design also adds a generic Agent-Skills install path, whose harnesses set neither variable.

#### C39 — REFUTED
- evidence: `plugins/arch-compliance/python/acf/diff.py:95`
- reasoning: Rejecting hooks B and C is argued in writing. The compensating control does not do what the justification says. _diff_args('worktree', None) returns [] (diff.py:95-101), so it runs plain `git diff`, which shows unstaged edits to tracked files only. Staged, committed and untracked work is invisible. Superpowers implementation commits per task, so the pre-completion run normally sees an empty diff and exits 0. I ran the gate read-only here on this branch, which has a commit ahead: 'No findings.' rc=0. The actual residual is pre-push and CI only, plus prose for subagents. A branch-scoped form (`--base origin/<default>`) exists at cli_check_diff.py:45-50 and is not used.

#### C40 — REFUTED
- evidence: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:290; customization-discovery.md:1`
- reasoning: The stated reason is that loose copies in ~/.gemini/config/skills/ take precedence over and shadow the installed plugin. Antigravity's customization-discovery page ('Which customization wins') says plugin skills are named `<plugin>:<skill>` and so do not conflict with other skills; priority applies only between same-named skills. The spec gives no citation for shadowing. The real hazard (a bare name resolving to a stale loose copy) is different. The check also misses ~/.agents/skills (changelog.md:24) and the CLI's ~/.gemini/skills and ~/.gemini/antigravity-cli/skills, which the same page says take priority.

#### C41 — SURVIVED
- evidence: `pyproject.toml:3; plugins/arch-compliance/.claude-plugin/plugin.json:3; CLAUDE.md:1`
- reasoning: The versions are static literals in files read by separate external loaders (pip, Claude Code, Antigravity), so a failing parity test is a reasonable fail-loud rung. The CLAUDE.md test guards an import that is already single-source. ARCHITECTURE.md:290-291 has two manifests bumped by hand and unenforced today.

#### C42 — REFUTED
- evidence: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:269; changelog.md:2902`
- reasoning: The manifest location is confirmed (changelog.md:2902 and build-plugins.md) and each key of the 5.1 JSON is in the served schema. The final conjunct is false. The schema served at https://antigravity.google/schemas/v1/plugin.json also declares display_name, suggested_prompts, source, sourcePath and source_path, and its name pattern is ^[a-zA-Z0-9_-]+$. The test's list and regex match the copy embedded in build-plugins.md, not the served schema the spec cites. The 5.1 manifest itself remains buildable.

#### C43 — SURVIVED
- evidence: `rules.md:178; changelog.md:2902`
- reasoning: build-plugins.md says to keep component directories at plugin-root when the manifest is in .antigravity-plugin/, that skills/ is the default directory, and that rules/AGENTS.md is always-on with no frontmatter required. rules.md:178 confirms plugin rules auto-activate. customization-discovery says each rule file in rules/ starts with frontmatter, but the AGENTS.md exemption in build-plugins is explicit.

#### C44 — SURVIVED
- evidence: `changelog.md:2676; plugins/arch-compliance/hooks/hooks.json:3`
- reasoning: changelog.md:2676 says validate warns about 'a hooks/hooks.json file (which isn't read)'. build-plugins.md says warnings exit 0 by default. This holds for native install and live-clone. `agy plugin import` is a separate path that converts hooks (changelog.md:2266); see the unanchored finding.

#### C45 — SURVIVED
- evidence: `changelog.md:3146`
- reasoning: The cited plugins.md does not mention plugins.json at all. The fact is documented on https://antigravity.google/docs/customization-discovery.md: discovery manifests include plugins.json in ~/.gemini/config/, entries[].path is scanned one level deep, absolute paths work, and the page header covers App, CLI, IDE extensions and IDE. changelog.md:3146 confirms the one-level scan for plugins.json. `~` is not expanded, so <clone> must be absolute.

#### C46 — SURVIVED
- evidence: `plugins.md:243; scripts/check_installed_skills.py:35`
- reasoning: plugins.md 'CLI filesystem location' stages to ~/.gemini/config/plugins/<plugin_name>/. The script reads install_path/skills/<skill>/<rel>, which matches that layout.

#### C47 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_allow.py:54; plugins/arch-compliance/tests/test_cli_allow.py:154; plugins/arch-compliance/tests/test_cli_allow.py:160`
- reasoning: parse_args at :52 precedes the env check and resolve_repo is at :67, so an early return covers the three modes. _current (154) and _store_bytes (160) exist, main(argv) is imported at line 22, and the proposed stderr contains 'Antigravity' and 'terminal'.

#### C48 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/approval.py:192; plugins/arch-compliance/tests/test_diff_cli.py:400`
- reasoning: The quoted 'from' sentence matches the concatenated live f-string. The tests check substrings plus a startswith prefix that ends before this sentence.

#### C49 — SURVIVED
- evidence: `plugins/arch-compliance/tests/conftest.py:18; plugins/arch-compliance/tests/test_cli_approval_status.py:14`
- reasoning: The fixture is autouse in plugins/arch-compliance/tests. A grep for acf-allow / cli_allow over that tree and repo-root tests/ found cli_allow.main imported only in test_cli_allow.py and test_cli_approval_status.py, both under this conftest, and no hit in repo-root tests/. monkeypatch edits os.environ, which subprocesses inherit.

#### C50 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/detectors/typescript_bridge.py:20; plugins/arch-compliance/python/acf/__init__.py:1`
- reasoning: acf/__init__.py exists, so acf.__file__ parents are [0]=acf, [1]=python, [2]=plugins/arch-compliance. _PACK_ROOT is parents[3] of detectors/typescript_bridge.py (the plugin root) / detectors / typescript, so .parent.parent is the plugin root. Valid for an editable install only.

#### C51 — SURVIVED
- evidence: `plugins/arch-compliance/tests/test_approval_prompt.py:174; tests/test_acf_setup_wiring.py:15`
- reasoning: ASK_RULE matches only `Bash|PowerShell|Edit(`, so a backticked read_file(...) is not collected. The wiring test needs exactly one ```sh block containing ACF_PREPUSH_OPTIONAL, which the addition does not touch.

#### C52 — UNPROVEN
- evidence: `permissions.md:85; plugins/arch-compliance/python/acf/approval.py:114`
- reasoning: The second half holds: permissions.md says read_file grants populate the sandbox's read-only allowlist. The literal `~` target is not shown. permissions.md says read_file 'Matches absolute paths or paths relative to project workspace roots', and no read_file(~...) or write_file(~...) example appears on the pages searched. customization-discovery says `~` is not expanded for manifest paths. A non-expanded `~` would be workspace-relative and grant nothing.

#### C53 — REFUTED
- evidence: `scripts/check_installed_skills.py:27; scripts/check_installed_skills.py:32`
- reasoning: Tests 6.2(1)-(4) are writable, and the script is loadable by file location as tests/test_check_installed_skills.py:14 does. Test 6.2(5) cannot fail. With install_path equal to clone/plugins/arch-compliance, g is the same path as f for each file (line 35), so filecmp.cmp compares a file with itself, and a missing skill dir makes rglob yield nothing, returning []. Acceptance 3 is the same self-comparison.

#### C54 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_check_diff.py:64; plugins/arch-compliance/skills/acf-setup/SKILL.md:216; config/architecture/mandates.yml:11`
- reasoning: The invocation is valid. Having no active rows is told by the 'selects no active' refusal (cli_check_diff.py:97-99). I ran it here read-only: 'No findings.' rc=0. Runnable is all this establishes; the scope it inspects is covered under C39.

#### C55 — SURVIVED
- evidence: `pyproject.toml:3; plugins/arch-compliance/.claude-plugin/plugin.json:3`
- reasoning: Both live files carry the version at line 3. In the 5.1 JSON the lines are {, $schema, name, displayName, version, so line 5.

### Unanchored findings

- **blocking**: The pre-completion gate (rule item 4, host AGENTS.md, section 4, section 7, acceptance 2) uses --mode worktree, which is plain `git diff`: staged, committed and untracked changes are not scanned, so after Superpowers' per-task commits it exits 0 without looking at the work; it should be base-scoped plus an uncommitted-work check.
  - evidence: `plugins/arch-compliance/python/acf/diff.py:95`
- **important**: Section 7 says a sandboxed store read 'may prompt'; sandbox.md says unmounted paths are invisible or inaccessible, so read_store's is_file() can return False and the gate reports MISSING ('no approval for this repository') for an approved host, sending the agent back to acf-approve repeatedly; nothing distinguishes unreadable from absent.
  - evidence: `plugins/arch-compliance/python/acf/approval.py:114`
- **important**: Under Antigravity's Default and Auto sandbox, files outside the workspace are not visible (on Windows, other files in the user profile stay hidden), while /acf-setup installs acf editable from a separate clone; in a host workspace acf-check-diff may fail to import acf or reach the TypeScript pack, and the design offers only a read grant for approvals.json.
  - evidence: `plugins/arch-compliance/skills/acf-setup/SKILL.md:75`
- **important**: acf-allow allows by default: a harness that sets neither variable (the design documents a generic Agent-Skills install) reaches write_approval unguarded; an allowlist of positive evidence (guarded Claude channel with --fingerprint, or an interactive terminal) was not considered.
  - evidence: `plugins/arch-compliance/python/acf/cli_allow.py:90`
- **important**: Rule item 4's condition 'when the registry declares active precommit rows' asks the agent to read the registry by eye and silently skip, against acf-setup's own 'The gate's own check decides; do not restate it by reading the YAML'.
  - evidence: `plugins/arch-compliance/skills/acf-setup/SKILL.md:216`
- **important**: Section 5.2 rewrites /arch-compliance:adversarial-design-review to the bare name so it resolves in both harnesses, but Antigravity's customization-discovery page says plugin skills are named `<plugin>:<skill>`; the qualified name may be the one that resolves in both, and the bare name is what a stale loose copy would capture.
  - evidence: `CLAUDE.md:15`
- **advisory**: `agy plugin import claude` converts a Claude plugin's hooks/hooks.json (changelog.md:2266) and would bring approval_prompt.py to Antigravity as a fail-open hook; the 'inert hooks' decision and the install docs do not mention or warn against that path.
  - evidence: `plugins/arch-compliance/hooks/hooks.json:4`
- **advisory**: The spec's build-plugins quotation on hooks/hooks.json drops the qualifying clause 'when their Antigravity equivalents (rules/, hooks.json, and skills/) are configured at the plugin root', and the design deliberately ships no hooks.json; behaviour still matches changelog.md:2676.
  - evidence: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:91`
- **advisory**: Test 6.2(5) and acceptance 3 compare the clone with itself and cannot fail, so they verify nothing about live-clone registration.
  - evidence: `scripts/check_installed_skills.py:35`

### Looked for but did not find

- ANTIGRAVITY_AGENT on the Antigravity documentation pages searched: no occurrence, so the variable is undocumented there
- plugins.json in the cited plugins.md: absent; found in customization-discovery.md and the changelog
- cli_allow.main callers outside the isolated-home conftest: none found
- A written rejection of positive-evidence or interactive-terminal approval in section 2 or the predecessor approval spec's grep hits: not found
- conftest ANTIGRAVITY_AGENT delenv: traced to the new refusal and cleared
- FORBIDDEN strings in the 5.1 rule text: none found
- agy and Antigravity sandbox guards could not be exercised read-only here; documentation only

### Mechanism traces

- **acf-allow refusal on ANTIGRAVITY_AGENT == "1"**
  - invalid state: write_approval is reached by an agent-started process with no hook-forced user prompt
  - producer: `plugins/arch-compliance/skills/acf-approve/SKILL.md:21`
  - rung 3 (highest applicable 2); repairs=False
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:100`
- **rules/AGENTS.md pre-completion gate and subagent constraint propagation (prose)**
  - invalid state: a branch diff contains an active BLOCK finding when the agent claims completion on a harness with no PostToolUse hook
  - producer: `plugins/arch-compliance/hooks/hooks.json:29`
  - rung 5 (highest applicable 3); repairs=False
  - hardening rejected because: Option C: requires "stateful `PostToolUse` + `PostInvocation`/`Stop` plumbing specific to one vendor"; option B: "exceeds minimal AI-tool-specific wiring goal"
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:160`
- **/acf-setup loose-skill-copy check and warning**
  - invalid state: a directory in ~/.gemini/config/skills/ has the same resolved skill name as an installed plugin skill and takes precedence over it
  - producer: `None`
  - rung 5 (highest applicable 5); repairs=False
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:214`
- **three-way version-parity test**
  - invalid state: the version values in pyproject.toml, .claude-plugin/plugin.json and .antigravity-plugin/plugin.json are not all equal
  - producer: `pyproject.toml:3`
  - rung 3 (highest applicable 3); repairs=False
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:270`
- **CLAUDE.md single-source (@AGENTS.md) and its test**
  - invalid state: CLAUDE.md carries instruction text other than the @AGENTS.md import
  - producer: `CLAUDE.md:1`
  - rung 2 (highest applicable 2); repairs=False
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:276`
- **read_file(~/.acf/approvals.json) permission offer**
  - invalid state: an approval entry exists in the store but the sandboxed gate process cannot see the file
  - producer: `plugins/arch-compliance/python/acf/approval.py:114`
  - rung 5 (highest applicable 5); repairs=False
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:230`
- **Step 2 plugin-root fallback list**
  - invalid state: CLAUDE_PLUGIN_ROOT is unset when /acf-setup needs the plugin root
  - producer: `plugins/arch-compliance/skills/acf-setup/SKILL.md:41`
  - rung 5 (highest applicable 5); repairs=False
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:217`

## Claims

- **C1** [premise] [load-bearing]: acf.repo exposes host declarations at the cited lines, the package exposes four console entry points (acf-allow, acf-approval-status, acf-check-diff, acf-check-llm), and the judge supports both anthropic and gemini, so the core engine already executes without Claude-specific APIs.
  - spec citation: `pyproject.toml:18-22`
- **C2** [premise] [load-bearing]: This repository has no root AGENTS.md and its Superpowers overrides live in CLAUDE.md:1-40; /acf-setup writes no AGENTS.md into a host.
  - spec citation: `CLAUDE.md:1-40`
- **C3** [premise] [load-bearing]: Antigravity discovers workspace rules from <dir>/AGENTS.md or <dir>/GEMINI.md and not from CLAUDE.md. External: https://antigravity.google/docs/rules.md
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:53`
- **C4** [premise] [load-bearing]: acf's TypeScript bridge resolves its node pack relative to typescript_bridge.py (_PACK_ROOT = parents[3]/detectors/typescript), so acf-check-diff uses the editable checkout's pack while Claude's posttooluse_gate.py imports acf from its own plugin copy.
  - spec citation: `plugins/arch-compliance/python/acf/detectors/typescript_bridge.py:20`
- **C5** [premise] [load-bearing]: acf-allow's only agent-session check is CLAUDE_CODE_CHILD_SESSION == '1', and that check only requires --fingerprint; --revoke is not checked.
  - spec citation: `plugins/arch-compliance/python/acf/cli_allow.py:54-65`
- **C6** [premise] [load-bearing]: Commands an Antigravity agent starts carry ANTIGRAVITY_AGENT=1 in their environment (the spec offers only an observation under ANTIGRAVITY_LS_VERSION=hub-2.35.0, no committed evidence file and no cited documentation).
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:62`
- **C7** [premise]: Antigravity hooks fail open on non-zero exit. External: https://antigravity.google/docs/build-plugins.md
  - spec citation: `None`
- **C8** [premise]: Antigravity has no SubagentStart event and its PostToolUse returns {} without blocking or injecting context (the ground for rejecting option C). External: https://antigravity.google/docs/hooks.md
  - spec citation: `None`
- **C9** [premise] [load-bearing]: Section 4 deferral: a third-party unhooked agent that sets neither variable is undetected, and that matches the existing residual at HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md:147-148 as quoted.
  - spec citation: `docs/design/HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md:147-148`
- **C10** [premise] [load-bearing]: Section 4 deferral: under Antigravity's Default preset ~/.acf/approvals.json lies outside the workspace sandbox so a write to it prompts unless the user granted write_file(~/.acf/) or selected Turbo. External: https://antigravity.google/docs/permissions.md
  - spec citation: `None`
- **C11** [premise] [load-bearing]: Section 4 deferral: Decision 4 blocks non-adversarial agent execution of acf-allow under every preset, including Turbo.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:119`
- **C12** [premise] [load-bearing]: Section 4/7 deferral: Antigravity needs no per-edit gate because `acf-check-diff --mode worktree --call-site precommit`, the local pre-push hook and the PR check-diff action catch Tier-1 violations. Execute or trace: establish what --mode worktree actually scans (untracked, staged, unstaged, committed work on the branch) against what an implementer subagent leaves behind.
  - spec citation: `plugins/arch-compliance/skills/acf-setup/SKILL.md:250-259`
- **C13** [premise]: Section 4 deferral: DEFAULT_PROVIDER = 'anthropic' with no cross-provider fallback remains unchanged and is recorded in ARCHITECTURE.md:226-229; Gemini users set ACF_JUDGE_PROVIDER=gemini with GEMINI_API_KEY or GOOGLE_API_KEY.
  - spec citation: `config/architecture/ARCHITECTURE.md:226-229`
- **C14** [premise] [load-bearing]: Hosts with only built-in detectors leave check_approval at NOT_NEEDED before the approval store is read.
  - spec citation: `plugins/arch-compliance/python/acf/approval.py:168-169`
- **C15** [premise]: Section 9 deferral: the typescript_bridge UTF-8 encoding fix is already tracked as PLUGIN_SELF_HOSTING_AND_DOCTRINE.md section 9 follow-up 1, and doing it allows dropping the PYTHONUTF8=1 instruction.
  - spec citation: `docs/design/PLUGIN_SELF_HOSTING_AND_DOCTRINE.md`
- **C16** [premise]: Loose skill copies in ~/.gemini/config/skills/ take loading precedence over ~/.gemini/config/plugins/ in Antigravity (the spec offers no quotation). External: https://antigravity.google/docs/
  - spec citation: `None`
- **C17** [premise] [load-bearing]: Claude Code's @AGENTS.md import inside CLAUDE.md works on builds that cannot load AGENTS.md directly (< v2.1.277), raises no external-import prompt, and an imported AGENTS.md is not read twice. External: https://code.claude.com/docs/en/memory.md
  - spec citation: `None`
- **C18** [premise] [load-bearing]: The four gate/audit/housekeeping skills need no change: they delegate via superpowers:dispatching-parallel-agents and run standard Python and git, so they execute on Antigravity as written. Check each SKILL.md and its supporting files for Claude-only tool names, paths or variables.
  - spec citation: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:196-197`
- **C19** [premise]: The files section 5.5 lists and their cited line ranges hold the content the table says is there (README.md:3, 9-25, 32, 65, 106-115; SECURITY.md:10; ARCHITECTURE.md:9-13, 180-193, 290-297; SUPERPOWERS_COMPLEMENT.md:3-36, 63-90).
  - spec citation: `README.md:116-163`
- **C20** [root_cause] [load-bearing]: On Antigravity an agent following acf-approve step 4 can write ~/.acf/approvals.json with no human prompt, because cli_allow checks only CLAUDE_CODE_CHILD_SESSION and the PreToolUse guard (approval_prompt.py) does not load there, violating the trust boundary at ARCHITECTURE.md:180-188.
  - spec citation: `config/architecture/ARCHITECTURE.md:180-188`
- **C21** [root_cause] [load-bearing]: The four named outer-shell surfaces (no Antigravity manifest or rule, CLAUDE.md-only instructions, Claude-assuming /acf-setup, Claude-only approval boundary) are what prevents running ACF + Superpowers on Antigravity. Check whether other Claude-only surfaces exist (other skills, hooks, scripts).
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:49`
- **C22** [deletion] [load-bearing]: Replacing CLAUDE.md's 40 lines with '@AGENTS.md' breaks no consumer: no test, script, hook, skill, doctrine or workflow depends on CLAUDE.md content or line numbers, and no content is lost.
  - spec citation: `CLAUDE.md:1-40`
- **C23** [deletion] [load-bearing]: Dropping ' (Claude Code)' from the Claude plugin.json description and renaming the skill invocations (/arch-compliance:adversarial-design-review to /adversarial-design-review) breaks no consumer, and the renamed forms resolve in Claude Code.
  - spec citation: `plugins/arch-compliance/.claude-plugin/plugin.json:3-4`
- **C24** [mandate] [load-bearing]: The design conforms to ## Single point of definition: plugins/arch-compliance/rules/AGENTS.md and <host>/AGENTS.md own disjoint concerns.
  - spec citation: `config/architecture/ARCHITECTURE.md:304-306`
- **C25** [mandate] [load-bearing]: The trust boundary still holds: the doctrine's revised two-channel statement is accurate and approval on Antigravity remains the user's act.
  - spec citation: `config/architecture/ARCHITECTURE.md:180-193`
- **C26** [mandate]: Keeping Antigravity user-config paths out of the acf package is what ## One owner for host paths requires (the ground for rejecting approach 2).
  - spec citation: `config/architecture/ARCHITECTURE.md:117-120`
- **C27** [mandate] [load-bearing]: The version bump across pyproject.toml, the Claude manifest and the Antigravity manifest satisfies ## Release discipline, including the skill-prose bump and byte-check rule.
  - spec citation: `config/architecture/ARCHITECTURE.md:290-297`
- **C28** [mandate]: Leaving the four gate skill directories unchanged preserves plugin.gate-prose-names-no-host, and the new rules/AGENTS.md is consistent with ## Prose names no host.
  - spec citation: `plugins/arch-compliance/tests/test_adr_skill_prose.py:16-39`
- **C29** [mandate]: The spec honours ## No completeness claims.
  - spec citation: `config/architecture/ARCHITECTURE.md:265-273`
- **C30** [mandate]: The cli_allow refusal satisfies ## Fail loud and ## No shims.
  - spec citation: `config/architecture/ARCHITECTURE.md:26-44`
- **C31** [mandate]: The design satisfies ## Live consumers.
  - spec citation: `config/architecture/ARCHITECTURE.md:257-261`
- **C32** [shape_fit] [load-bearing]: The ANTIGRAVITY_AGENT refusal extends the existing agent-session check in cli_allow.main and creates no second owner of the agent-session decision.
  - spec citation: `plugins/arch-compliance/python/acf/cli_allow.py:54-65`
- **C33** [shape_fit] [load-bearing]: rules/AGENTS.md is the single portable activation contract for hookless harnesses and owns a concern disjoint from <host>/AGENTS.md and from the existing constraint text (hooks/inject_constraints.py and its template, README override contract, acf-setup, gate skill terminal states).
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:94`
- **C34** [shape_fit]: test_antigravity_plugin.py extends existing test shapes and duplicates none (skill frontmatter checks, version checks, FORBIDDEN strings, test_check_installed_skills.py).
  - spec citation: `plugins/arch-compliance/tests/test_adr_skill_prose.py:31-39`
- **C35** [shape_fit] [load-bearing]: /acf-setup Step 6c and the Step 2/4 edits extend the existing steps and introduce no second declaration of the spec-gate requirement or host values beside config/architecture/adr.yml and ARCHITECTURE.md.
  - spec citation: `plugins/arch-compliance/skills/acf-setup/SKILL.md:93-210`
- **C36** [sweep] [load-bearing]: Section 5.5's recipes (CLAUDE_CODE_CHILD_SESSION / CLAUDE_PLUGIN_ROOT / CLAUDE_PROJECT_DIR; plugin.json; 'Claude Code' in five named files) find the surfaces needing a change. Redo by behaviour: live prose or messages that say approval happens at a Claude Code permission prompt, name installed_plugins.json, state version-bumped files, or assume Claude hooks - including acf-mandate, hook messages, marketplace.json, the check-diff action and profiles.
  - spec citation: `None`
- **C37** [sweep] [load-bearing]: Exclusion: already-approved specs under docs/design/ are left as written, and none states a contract this design contradicts without naming it.
  - spec citation: `None`
- **C38** [mechanism_justification] [load-bearing]: Refusing acf-allow in every mode on ANTIGRAVITY_AGENT == '1' is the right rung, versus requiring positive evidence of a guarded channel or an interactive terminal, which do not depend on a vendor variable.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:100`
- **C39** [mechanism_justification] [load-bearing]: A prose always-on rule plus acf-check-diff is justified instead of Antigravity hooks (option A over B and C).
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:72`
- **C40** [mechanism_justification]: The /acf-setup loose-skill-copy check and warning is justified.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:214`
- **C41** [mechanism_justification]: The three-way version-parity test and the CLAUDE.md single-source test are justified as guards.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:270`
- **C42** [implementability] [load-bearing]: Antigravity loads a manifest from <root>/.antigravity-plugin/plugin.json, and the section 5.1 JSON is valid under https://antigravity.google/schemas/v1/plugin.json (additionalProperties false; test 6.2(1)'s key list equals the schema's properties). External.
  - spec citation: `None`
- **C43** [implementability] [load-bearing]: With the manifest in .antigravity-plugin/, Antigravity discovers <root>/skills/ and <root>/rules/AGENTS.md and loads the latter as always-on with no frontmatter. External: https://antigravity.google/docs/build-plugins.md
  - spec citation: `None`
- **C44** [implementability] [load-bearing]: Antigravity does not load hooks/hooks.json from a native plugin and only warns, so Claude's hooks stay inert and `agy plugin validate` exits 0 with zero errors. External: https://antigravity.google/docs/build-plugins.md
  - spec citation: `None`
- **C45** [implementability] [load-bearing]: ~/.gemini/config/plugins.json with {"entries": [{"path": "<clone>/plugins"}]} registers a live clone, scans one level deep, and works in App, IDE and CLI (no quotation offered). External: https://antigravity.google/docs/plugins.md
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:108`
- **C46** [implementability] [load-bearing]: `agy plugin install ./plugins/arch-compliance` unpacks to ~/.gemini/config/plugins/arch-compliance with skills at <INSTALL_PATH>/skills/<skill>/, so check_installed_skills.py needs no code change. External: https://antigravity.google/docs/plugins.md
  - spec citation: `scripts/check_installed_skills.py:27-38`
- **C47** [implementability] [load-bearing]: The refusal can be placed before resolve_repo in cli_allow.main and returns 1 for bare, --fingerprint and --revoke, writing nothing; the 6.1 test's main([...]) calls and the _store_bytes()/_current() helpers exist and can assert it.
  - spec citation: `plugins/arch-compliance/python/acf/cli_allow.py:67`
- **C48** [implementability] [load-bearing]: require_approval's message at approval.py:190-196 can take the new wording with 'acf-approve' and 'acf-allow' still present, keeping test_approval.py:209-211 and test_diff_cli.py:400-401 green; the quoted 'from' text matches the live text.
  - spec citation: `plugins/arch-compliance/tests/test_approval.py:209-211`
- **C49** [implementability] [load-bearing]: conftest.py's _isolated_home is the fixture that clears CLAUDE_CODE_CHILD_SESSION, and adding the ANTIGRAVITY_AGENT delenv there covers each test that runs acf-allow, including those under repo-root tests/ and subprocess-based ones.
  - spec citation: `plugins/arch-compliance/tests/conftest.py:10-19`
- **C50** [implementability] [load-bearing]: Path(acf.__file__).resolve().parents[2] yields the plugin root containing profiles/, and Step 4's comparison of ${CLAUDE_PLUGIN_ROOT} with _PACK_ROOT.parent.parent is correct (both denote the plugin root).
  - spec citation: `plugins/arch-compliance/skills/acf-setup/SKILL.md:40-41`
- **C51** [implementability] [load-bearing]: The five permissions.ask tokens and the sh snippet can be preserved while adding the Antigravity section and a backticked read_file(~/.acf/approvals.json) token, keeping test_approval_prompt.py:174-200 (ASK_RULE regex) and test_acf_setup_wiring.py green.
  - spec citation: `plugins/arch-compliance/tests/test_approval_prompt.py:174-200`
- **C52** [implementability] [load-bearing]: Antigravity's permission grammar accepts read_file(~/.acf/approvals.json) in Global Permissions Allow, and that grant lets a sandboxed acf-check-diff subprocess (a terminal command, not the read_file tool) read the file. External: https://antigravity.google/docs/permissions.md
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:230`
- **C53** [implementability] [load-bearing]: Each test of 6.2 can be written as stated: skill directories carry SKILL.md whose frontmatter name equals the directory; FORBIDDEN is importable or readable at test_adr_skill_prose.py:31-39; check_installed_skills.differing_files is importable from plugins/arch-compliance/tests; and differing_files(clone plugin, clone), comparing a tree with itself, can fail.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:268`
- **C54** [implementability] [load-bearing]: The rule's item 4 is runnable: `acf-check-diff --mode worktree --call-site precommit` is a valid invocation, an agent can tell when the registry declares active precommit rows, and acceptance item 2's worktree run exits 0 in this repository.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:160`
- **C55** [implementability]: Acceptance 5 is checkable as written: version sits at pyproject.toml:3, .claude-plugin/plugin.json:3 and .antigravity-plugin/plugin.json:5 in the 5.1 JSON.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:304`
