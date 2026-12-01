# Adversarial design review — full detail

Spec: `docs/design/CURSOR_PACKAGED_PEER.md` @ `04e1c8dc2fcd6c34705818f300f5611f4580cbf7`
Kinds: feature
Outcome: **BLOCKED**
Claims: 36 · Reviewers: 4 · Converged: 2

## Blocking reasons

- load-bearing claim C4 (premise) is UNPROVEN: The spec at line 66 states that a Cursor process is outside CLAUDE_CODE_CHILD_SESSION == "1", so the typed confirmation at cli_allow.py:96 applies. The repository never records a Cursor process environment. cli_allow.py only branches on the variable. This agent shell's variable was empty, which is one live shell and not a repository fact the design can cite. The Cursor half of the premise is unestablished.
- load-bearing claim C10 (premise) is REFUTED: Line 60 is the assertion crlf_bytes < 24_000 inside test_every_skill_has_valid_yaml_frontmatter_and_bounded_body, which measures only each skills/*/SKILL.md body. That function does not look for backslashes. Backslash rejection is test_no_skill_file_contains_a_backslash at lines 84-87, which rglob's every *.md under post-merge-housekeeping, so SKILL.md and reference.md are both included. reference.md is already in FILES at test_adr_skill_prose.py:21, and that prose scan checks forbidden origin-host tokens.
- load-bearing claim C16 (premise) is REFUTED: The page at that URL says a Grok Build plugin manifest is .cursor-plugin/plugin.json, that the hooks field is a string or object (a path to a hooks config file, or an inline hook config), that hooks/hooks.json is the default discovery path, and that a specified manifest field replaces folder discovery for that component so the default folder is not also scanned. The documented hook file is a top-level hooks object keyed by event name (afterFileEdit, beforeShellExecution, sessionEnd). The fetched page contains neither the words schema version nor a version key. The local superpowers hooks-cursor.json does contain "version": 1; the reference page's example does not.
- load-bearing claim C19 (mandate) is REFUTED: Release discipline requires the installed copy of the four gate-skill trees to be byte-checked against the clone before a gate or post-merge-housekeeping run (config/architecture/ARCHITECTURE.md:306-308). The Cursor bullet writes that a session whose plugin files are already /<home>/.cursor/plugins/local/arch-compliance skips scripts/check_installed_skills.py (docs/design/CURSOR_PACKAGED_PEER.md:74). That is the separate copy this spec expects, so the skip removes the comparison that would find the mismatch the same bullet says to repair. The section's only skip is self-comparison when the registered path is the clone itself (config/architecture/ARCHITECTURE.md:319-320). The version bump across pyproject.toml and the three plugin.json manifests, the path-in script (scripts/check_installed_skills.py:44-47), and the no-row sentence staying pinned by plugins/arch-compliance/tests/test_antigravity_plugin.py:52 match the section; the skip does not. The cited range :301-332 is the Release discipline section.
- mandate claim C19 is REFUTED: Release discipline requires the installed copy of the four gate-skill trees to be byte-checked against the clone before a gate or post-merge-housekeeping run (config/architecture/ARCHITECTURE.md:306-308). The Cursor bullet writes that a session whose plugin files are already /<home>/.cursor/plugins/local/arch-compliance skips scripts/check_installed_skills.py (docs/design/CURSOR_PACKAGED_PEER.md:74). That is the separate copy this spec expects, so the skip removes the comparison that would find the mismatch the same bullet says to repair. The section's only skip is self-comparison when the registered path is the clone itself (config/architecture/ARCHITECTURE.md:319-320). The version bump across pyproject.toml and the three plugin.json manifests, the path-in script (scripts/check_installed_skills.py:44-47), and the no-row sentence staying pinned by plugins/arch-compliance/tests/test_antigravity_plugin.py:52 match the section; the skip does not. The cited range :301-332 is the Release discipline section.

## Absorptions

- PARTIAL_OVERLAP: 'plugins/arch-compliance/.cursor-plugin/plugin.json identity fields' shares responsibility 'declare shared plugin identity fields' with plugins/arch-compliance/.claude-plugin/plugin.json:2 — The parity assertion in test_antigravity_plugin.py is the common abstraction. Shared name, author, homepage, repository, license, and version collapse into that one comparison, extended to the Cursor manifest; the Cursor hooks value stays out of the shared field set.
- SUBSUMED: 'PowerShell housekeeping fences' shares responsibility 'resolve the remote default branch' with plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:93 — post-merge-housekeeping stays the one procedure. The bash fence and the PowerShell fence are shell spellings of that procedure, not a second skill; agents/*.md and the asynchronous subagent adapter stay in GENERIC_HARNESS follow-up 1.
- PARTIAL_OVERLAP: 'PowerShell $defaultBranch binding' shares responsibility 'hold the resolved default branch for later steps' with plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:132 — One branch binding owned by step 1. Both shell spellings assign it, and the empty-branch stop at SKILL.md:99 and gh run list at :132 consume that same binding. The second variable name collapses away.
- PARTIAL_OVERLAP: 'README Install (Cursor) approval sentences' shares responsibility 'instruct the user to type the confirmation prefix' with plugins/arch-compliance/skills/acf-approve/SKILL.md:23 — acf-approve's unhooked bullet remains the procedure. Install (Cursor) keeps loading plugins/arch-compliance and running /acf-setup; the typed-prefix sentences collapse into that bullet, as Install (Antigravity) at README.md:39 and the SUPERPOWERS_COMPLEMENT install bullet already do.
- SUBSUMED: 'Cursor INSTALL_PATH bullet' shares responsibility 'state the harness INSTALL_PATH' with config/architecture/ARCHITECTURE.md:309 — ## Release discipline remains the single list. The Cursor sentence is another bullet beside the Claude and Antigravity bullets; scripts/check_installed_skills.py stays path-in and does not grow a harness name or a path resolver.

## Converged findings

- [2 reviewers: refuter, sweeper] The PowerShell default-branch block stores $defaultBranch, while later housekeeping steps still read $default_branch, so a PowerShell run does not see the branch it just resolved.
  - evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:99`
  - evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:132`
- [2 reviewers: compliance, sweeper] Single point of definition still records plugin manifest metadata as the Claude and Antigravity manifests plus pyproject.toml, and this design adds a third manifest without naming that record.
  - evidence: `config/architecture/ARCHITECTURE.md:369`
  - evidence: `config/architecture/ARCHITECTURE.md:370`

## refuter

### Claim verdicts

#### C1 — SURVIVED
- evidence: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:110, docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:154`
- reasoning: Option C's row is the generic spine plus Antigravity PreToolUse and PostToolUse hooks in plugins/arch-compliance/hooks.json, and its outcome cell says Rejected. Section 4 carries that rejection as no Antigravity lifecycle hooks. Option A on line 108 is the chosen row.

#### C2 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_allow.py:62, plugins/arch-compliance/python/acf/cli_allow.py:96, plugins/arch-compliance/tests/test_cli_allow.py:192`
- reasoning: in_claude_child is CLAUDE_CODE_CHILD_SESSION == "1". On that path, test_child_session_requires_fingerprint writes the store for a matching --fingerprint and raises if _read_confirmation is called; a bare invocation returns 1 and writes nothing. Outside that env, line 96 calls _read_confirmation before write_approval, and test_outside_claude_requires_matching_stdin_confirmation refuses an empty or wrong line and accepts the 8-character prefix. --revoke under the env skips the prompt via require_confirm=False.

#### C3 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_allow.py:78, plugins/arch-compliance/python/acf/approval.py:123, plugins/arch-compliance/tests/test_cli_allow.py:87`
- reasoning: approval_rows returns registry.host_rows for the tier-1 sites and does not read stdin. When that list is empty, main prints the no-rows message and returns 0 at lines 78-80, before _read_confirmation at line 96. test_allow_no_host_rows_writes_nothing expects exit 0 and the no-rows message for an llm-only fixture without supplying a confirmation line.

#### C4 — UNPROVEN
- evidence: `plugins/arch-compliance/python/acf/cli_allow.py:96; searched CLAUDE_CODE_CHILD_SESSION across the repo and found it joined to a Cursor process only in docs/design/CURSOR_PACKAGED_PEER.md:66`
- reasoning: The spec at line 66 states that a Cursor process is outside CLAUDE_CODE_CHILD_SESSION == "1", so the typed confirmation at cli_allow.py:96 applies. The repository never records a Cursor process environment. cli_allow.py only branches on the variable. This agent shell's variable was empty, which is one live shell and not a repository fact the design can cite. The Cursor half of the premise is unestablished.

#### C5 — SURVIVED
- evidence: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:161, plugins/arch-compliance/python/acf/cli_allow.py:40, plugins/arch-compliance/tests/test_cli_allow.py:292, plugins/arch-compliance/python/acf/repo.py:19`
- reasoning: Section 4 states the wider unhooked residual: piping the 8-character prefix, prefixing CLAUDE_CODE_CHILD_SESSION=1 on acf-allow --fingerprint, or writing the approvals file still approves. _read_confirmation accepts whatever stdin.readline returns, and the subprocess test writes the store when the prefix is piped. The child-session test writes when the env is "1" and the fingerprint matches. The store is Path.home() / .acf/approvals.json, and check_approval accepts a stored fingerprint with no separate signature. The spec's Decision 2 ships an empty event map, Decision 3 and the non-goals add no hook, and hooks/hooks.json remains the Claude registration only.

#### C6 — SURVIVED
- evidence: `plugins/arch-compliance/hooks/hooks.json:4, plugins/arch-compliance/hooks/approval_prompt.py:1, plugins/arch-compliance/hooks/inject_constraints.py:1, plugins/arch-compliance/hooks/posttooluse_gate.py:1`
- reasoning: hooks.json registers PreToolUse to approval_prompt.py, SubagentStart to inject_constraints.py, and PostToolUse to posttooluse_gate.py. Those three scripts are the Claude hook entry points named in their docstrings. The spec lists those four files as not edited, and commit 04e1c8d changes only the spec. The Cursor manifest in the design is a separate empty event map.

#### C7 — SURVIVED
- evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:252, plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:257`
- reasoning: Line 252 is a single bash AND-list: git checkout && git pull --ff-only. A non-zero checkout skips the pull. The fence contains no exit builtin, and the skill has no set -e. The next instruction, at line 257, tells the agent to return to step 0 when a branch guard blocks the checkout, so the procedure continues in the same shell.

#### C8 — SURVIVED
- evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:257, docs/design/CURSOR_PACKAGED_PEER.md:118`
- reasoning: Lines 256-258 say that if a host branch guard blocks the checkout, return to step 0 and ask. The PowerShell block in the spec is only checkout plus a LASTEXITCODE check around pull. That block does not contain a return to step 0; the existing prose guard remains the return.

#### C9 — SURVIVED
- evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:200, docs/design/CURSOR_PACKAGED_PEER.md:84`
- reasoning: Step 2.5 already has one PowerShell process query, Get-CimInstance Win32_Process filtered on the worktree slug, at lines 198-204. A search of the skill finds that single powershell fence. The spec's five new sites are steps 1, 2, 3, and 3.5, and it says the step 2.5 query is not duplicated.

#### C10 — REFUTED
- evidence: `plugins/arch-compliance/tests/test_adr_skill_invariants.py:60, plugins/arch-compliance/tests/test_adr_skill_invariants.py:84, plugins/arch-compliance/tests/test_adr_skill_prose.py:21`
- reasoning: Line 60 is the assertion crlf_bytes < 24_000 inside test_every_skill_has_valid_yaml_frontmatter_and_bounded_body, which measures only each skills/*/SKILL.md body. That function does not look for backslashes. Backslash rejection is test_no_skill_file_contains_a_backslash at lines 84-87, which rglob's every *.md under post-merge-housekeeping, so SKILL.md and reference.md are both included. reference.md is already in FILES at test_adr_skill_prose.py:21, and that prose scan checks forbidden origin-host tokens.

#### C11 — SURVIVED
- evidence: `scripts/check_installed_skills.py:7, scripts/check_installed_skills.py:47, config/architecture/ARCHITECTURE.md:308`
- reasoning: The module docstring line 7 names Claude Code and Antigravity and no other harness. main requires exactly one argument and passes Path(args[0]) to differing_files, which byte-compares skill files and prints the result. The script does not read installed_plugins.json, plugins.json, or the Release discipline bullets. Those bullets, from ARCHITECTURE.md:308, are where INSTALL_PATH is resolved. The spec keeps that split and only adds Cursor to the docstring sentence.

#### C12 — SURVIVED
- evidence: `AGENTS.md:26, plugins/arch-compliance/hooks/hooks.json:17`
- reasoning: The hookless bullets at AGENTS.md:26-35 apply to harnesses without SubagentStart and PostToolUse hooks: pass mandates in subagent briefs, and run the clean-tree diff gate before claiming completion. They name no harness. Those event names are the Claude registrations at hooks.json:17 and :29. A Cursor session for which this change registers no events falls under that existing condition, which is why the spec leaves AGENTS.md unedited.

#### C13 — SURVIVED
- evidence: `C:/Users/iball/.cursor/plugins/local/superpowers/README.md:1, docs/design/CURSOR_PACKAGED_PEER.md:19`
- reasoning: On this machine, where the draft workspace and today's spec commit live, C:/Users/iball/.cursor/plugins/local/superpowers is a directory. Get-Item reports Attributes=Directory, an empty LinkType, and no Target, so it is not a symlink or reparse point. README.md and .cursor-plugin/plugin.json are real files inside it. The spec's rule is unchanged: section 5 records the directory, and a different directory stops the change and is revised into the doctrine bullet rather than guessed.

#### C14 — SURVIVED
- evidence: `pyproject.toml:3, plugins/arch-compliance/.claude-plugin/plugin.json:3, plugins/arch-compliance/.antigravity-plugin/plugin.json:5, plugins/arch-compliance/tests/test_antigravity_plugin.py:57`
- reasoning: pyproject.toml project.version, the Claude manifest, and the Antigravity manifest are all 0.3.6. Section 3 of the spec bumps those three together with the new Cursor manifest to 0.3.7. test_manifest_version_and_metadata_parity compares the three current files for equality and embeds no version literal. A search finds the literal 0.3.7 only in the spec, and the spec says the extended parity test reads the four files and does not embed 0.3.7.

#### C15 — SURVIVED
- evidence: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:217, plugins/arch-compliance/skills/architecture-review/SKILL.md:186`
- reasoning: The gate skill says each payload is the return value of the dispatch call, and architecture-review says to store the agent's final message when it returns a payload. Neither file, nor responding-to-adversarial-review, mentions Cursor. A repo search joins Cursor to a subagent payload only in the spec's own sentence that this is not a repository fact and is not used as a premise. The spec does not edit those skills' dispatch text.

#### C16 — REFUTED
- evidence: `https://cursor.com/docs/reference/plugins (fetched this session; Hooks format example has a top-level hooks object and no version field)`
- reasoning: The page at that URL says a Grok Build plugin manifest is .cursor-plugin/plugin.json, that the hooks field is a string or object (a path to a hooks config file, or an inline hook config), that hooks/hooks.json is the default discovery path, and that a specified manifest field replaces folder discovery for that component so the default folder is not also scanned. The documented hook file is a top-level hooks object keyed by event name (afterFileEdit, beforeShellExecution, sessionEnd). The fetched page contains neither the words schema version nor a version key. The local superpowers hooks-cursor.json does contain "version": 1; the reference page's example does not.

#### C17 — SURVIVED
- evidence: `plugins/arch-compliance/hooks/hooks.json:4, plugins/arch-compliance/tests/test_antigravity_plugin.py:47, plugins/arch-compliance/python/acf/cli_allow.py:101`
- reasoning: The spec adds a Cursor manifest and, only in the fallback outcome, hooks-cursor.json. It does not remove hooks/hooks.json, cli_allow.py, or either approval channel. test_antigravity_plugin.py already asserts that plugins/arch-compliance/hooks.json and plugin.json are absent, and a glob finds no root .cursor-plugin/marketplace.json, so those asserted-absent paths are not current files being deleted. write_approval and the Claude PreToolUse registration both remain.

### Unanchored findings

- **important**: The post-merge CI fence still expands bash $default_branch, while the new PowerShell blocks set $defaultBranch and the five twin sites omit that fence.
  - evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:132`

### Looked for but did not find

- set -e or an exit builtin in the step 3.5 checkout fence at plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:251-253
- a second ```powershell fence in post-merge-housekeeping/SKILL.md besides the step 2.5 block at line 200
- plugins/arch-compliance/hooks.json, plugins/arch-compliance/plugin.json, and a repository-root .cursor-plugin/marketplace.json
- the literal 0.3.7 in pyproject.toml, either current plugin.json, or plugins/arch-compliance/tests/test_antigravity_plugin.py
- the word Cursor in adversarial-design-review, responding-to-adversarial-review, or architecture-review
- the text schema version or a JSON version key in the hooks example on the fetched https://cursor.com/docs/reference/plugins page
- a LinkType or ReparsePoint on C:/Users/iball/.cursor/plugins/local/superpowers

## compliance

### Claim verdicts

#### C18 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:53; plugins/arch-compliance/python/acf/cli_allow.py:96; docs/design/CURSOR_PACKAGED_PEER.md:66`
- reasoning: No shims forbids temporary bridge code, compatibility shims, and just-in-case logic that masks an architectural misalignment (config/architecture/ARCHITECTURE.md:53-55), and it forbids explicit any and hasattr probing. The design leaves cli_allow.py, approval_prompt.py, hooks/hooks.json, posttooluse_gate.py, and inject_constraints.py unedited (docs/design/CURSOR_PACKAGED_PEER.md:66). A process outside CLAUDE_CODE_CHILD_SESSION already must type the fingerprint prefix on stdin or exit 1 before write_approval (plugins/arch-compliance/python/acf/cli_allow.py:96-100). The empty hooks value registers no events, and the probe ships one shape, so the change adds no second approval implementation and no compatibility shim.

#### C19 — REFUTED
- evidence: `docs/design/CURSOR_PACKAGED_PEER.md:74; config/architecture/ARCHITECTURE.md:306`
- reasoning: Release discipline requires the installed copy of the four gate-skill trees to be byte-checked against the clone before a gate or post-merge-housekeeping run (config/architecture/ARCHITECTURE.md:306-308). The Cursor bullet writes that a session whose plugin files are already /<home>/.cursor/plugins/local/arch-compliance skips scripts/check_installed_skills.py (docs/design/CURSOR_PACKAGED_PEER.md:74). That is the separate copy this spec expects, so the skip removes the comparison that would find the mismatch the same bullet says to repair. The section's only skip is self-comparison when the registered path is the clone itself (config/architecture/ARCHITECTURE.md:319-320). The version bump across pyproject.toml and the three plugin.json manifests, the path-in script (scripts/check_installed_skills.py:44-47), and the no-row sentence staying pinned by plugins/arch-compliance/tests/test_antigravity_plugin.py:52 match the section; the skip does not. The cited range :301-332 is the Release discipline section.

#### C20 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:251; docs/design/CURSOR_PACKAGED_PEER.md:88; plugins/arch-compliance/tests/test_adr_skill_prose.py:33`
- reasoning: Prose names no host says skill prose and runtime messages name no host repository, path, or section (config/architecture/ARCHITECTURE.md:251). The housekeeping row checks that prose against the origin-host list, which includes the token .cursor (plugins/arch-compliance/tests/test_adr_skill_prose.py:31-33). The PowerShell twins (docs/design/CURSOR_PACKAGED_PEER.md:88-122) use the skill's existing placeholders and contain none of that vocabulary. The sentences that name Cursor name the harness; <host>/AGENTS.md and ## Local verification are the same generic forms the doctrine and the existing acf-setup paragraph already use (plugins/arch-compliance/skills/acf-setup/SKILL.md:223), and the covered housekeeping skill already names ## Post-merge.

#### C21 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:278; plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:91; plugins/arch-compliance/skills/responding-to-adversarial-review/SKILL.md:178`
- reasoning: No completeness claims withholds every, all, only, complete, untouched, and no second unless a recipe a reader can re-run backs the quantifier (config/architecture/ARCHITECTURE.md:278-280). The T3 row is the same rule (plugins/arch-compliance/skills/responding-to-adversarial-review/SKILL.md:178). The five PowerShell sites match the bash they name: command substitution, sed, awk, and [ -z ] at plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:91-97; grep -q and && at :108; head=$(gh) at :148; git worktree prune && git worktree list at :235; the checkout fence opens at :251 and the && is at :252. Decision 3 names the approval and hook files, which are the hook scripts in plugins/arch-compliance/hooks/ plus cli_allow.py. Section 4 pins hooks/hooks.json as still present, and that file is the Claude registration (plugins/arch-compliance/hooks/hooks.json:1).

#### C22 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:387; docs/design/CURSOR_PACKAGED_PEER.md:167`
- reasoning: Scoped refactor says that inside the approved change, do not expand into unrelated modules (config/architecture/ARCHITECTURE.md:387-388). The design stays on the new manifest, the named prose sentences, the 0.3.7 bump, the parity test, and the PowerShell twins. It states that cli_allow.py is not edited (docs/design/CURSOR_PACKAGED_PEER.md:66), that the review skills' dispatch text stays (docs/design/CURSOR_PACKAGED_PEER.md:126), and that acf-allow, the approval store, and .acf/enabled's meaning stay as they are (docs/design/CURSOR_PACKAGED_PEER.md:167).

### Unanchored findings

- **important**: The design adds a third plugin manifest and rewrites the Release discipline census to three manifests, while ## Single point of definition still records that metadata copy as only the Claude and Antigravity manifests plus pyproject.toml.
  - evidence: `config/architecture/ARCHITECTURE.md:370`
- **important**: The spec says post-merge-housekeeping/SKILL.md keeps every existing bash fence, and ## No completeness claims requires a recipe behind that quantifier; the five twin sites are cited, and the bash fences at SKILL.md:69, :131, and :285 are not.
  - evidence: `docs/design/CURSOR_PACKAGED_PEER.md:77`

### Looked for but did not find

- ## Fail loud: the PowerShell empty-branch stop asks the user and the checkout failure skips the pull, the same as the existing bash; no new except or catch — not touched by this design
- ## POSIX paths: no new code persists a path with str(path); the hooks value is a handwritten forward-slash string — not touched by this design
- ## Build artifacts: no dist/ or build/ tree — not touched by this design
- ## Fail-loud ratchet: no baseline change — not touched by this design
- ## Façade sinks: unenforced here and no new sink write — not touched by this design
- ## FSM transitions: ApprovalState stays unchanged and no state field is added — not touched by this design
- ## Soft fail-loud smells: one probe-selected hooks shape ships; no new silent fallback in package code — not touched by this design
- ## React boundaries: no view code — not touched by this design
- ## One base exception: no new exception class — not touched by this design
- ## One owner for host paths: the twins use the skill's existing placeholders and do not declare the approval-store path — not touched by this design
- ## Declared, never defaulted: no host declaration gains a default; an empty default branch still asks the user — not touched by this design
- ## Frozen ledger format: no ledger field change — not touched by this design
- ## Live consumers: no new package export — not touched by this design
- ## Declared text decoding: no new subprocess in the package or the hooks — not touched by this design
- ## Post-merge: the host operational declarations are not edited — not touched by this design
- ## High-frequency misses: no stdlib mixin, no unencoded subprocess, and no reimplementation of load_mandates, missing_anchors, KNOWN_DETECTORS, or the acf.repo constants; the Cursor sentences add no origin-host vocabulary — checked and clear

### Unstated mandates

- ## Single point of definition — the third plugin.json is another copy of the manifest metadata set this section already records at config/architecture/ARCHITECTURE.md:367-373 as the Claude and Antigravity manifests plus pyproject.toml, and the spec rewrites the Release discipline census without naming this section or that record
- ## Host detectors and call sites — the Trust boundary at config/architecture/ARCHITECTURE.md:191-193 is the rule that a process outside CLAUDE_CODE_CHILD_SESSION uses cli_allow.py's typed stdin confirmation, which is the approval channel this design relies on, and the spec's governing-mandates line does not name the section

## sweeper

### Claim verdicts

#### C23 — SURVIVED
- evidence: `plugins/arch-compliance/.antigravity-plugin/plugin.json:3`
- reasoning: Decision 1 at docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:124 co-locates an unhooked manifest and ships no plugins/arch-compliance/hooks.json; Decision 5 at :141-143 already runs the cross-harness set (acf-setup, acf-mandate, acf-approve, acf-check-diff, AGENTS.md) and leaves vendor hooks rejected at :110. Two packaged manifests already exist (.claude-plugin/plugin.json and .antigravity-plugin/plugin.json:3, which has no hooks key). Cursor is the third installable manifest and stays on that channel. The approval channels stay the two already stated at config/architecture/ARCHITECTURE.md:186-193; cli_allow.py:96 still requires _read_confirmation outside CLAUDE_CODE_CHILD_SESSION, and this spec does not add a hook event or a third channel.

#### C24 — SURVIVED
- evidence: `plugins/arch-compliance/.antigravity-plugin/plugin.json:3`
- reasoning: The nearest manifest shape is the pair inside plugins/arch-compliance: .claude-plugin/plugin.json:2 and .antigravity-plugin/plugin.json:3. Glob of **/.cursor-plugin/** and **/marketplace.json found no .cursor-plugin directory and only .claude-plugin/marketplace.json:9, a Claude catalog whose source is ./plugins/arch-compliance. GENERIC_HARNESS approach 3 at :118 already rejected a repo-root manifest, and :169 already left marketplace submission out of scope. Placing .cursor-plugin/plugin.json beside those two, with no root .cursor-plugin/marketplace.json, extends that layout rather than forking a root catalog.

#### C25 — SURVIVED
- evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:93`
- reasoning: Follow-up 1 at docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:397 is three parts: plugins/arch-compliance/agents/*.md, an asynchronous subagent adapter for adversarial-design-review and architecture-review, and PowerShell-compatible post-merge-housekeeping steps. §4 at :165 already defers that bundle. Glob of agents/**/*.md found none, and Decision 7 leaves the review skills unedited, so those two parts stay in the follow-up. The PowerShell fences are spellings beside the existing bash at post-merge-housekeeping/SKILL.md:93, in the same skill, not a second housekeeping procedure.

#### C26 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:309`
- reasoning: scripts/check_installed_skills.py:7 names Claude Code and Antigravity only as a pointer. main at :44 accepts exactly one argument and differing_files compares bytes under that path; the file has no harness branch and no INSTALL_PATH lookup. ## Release discipline already states the path in harness bullets at :309, :312, and :316. A Cursor bullet is another sentence in that same list. The script stays path-in, result-out.

#### C27 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:331`
- reasoning: Cross-manifest parity has one owner. test_antigravity_plugin.py:10-12 loads pyproject.toml, the Claude manifest, and the Antigravity manifest, and :57 asserts the three versions equal with no version literal. A search of test_*.py for plugin.json, 0.3.6, and 0.3.7 hit only this module. ARCHITECTURE.md:330-331 already names this test as the pin. Extending that assertion to the Cursor manifest, still reading files and still not embedding 0.3.7, keeps the module name and does not add a second parity test.

#### C28 — SURVIVED
- evidence: `plugins/arch-compliance/skills/acf-approve/SKILL.md:23`
- reasoning: acf-setup/SKILL.md:221-223 is the existing Antigravity and hookless paragraph (no hooks shipped, AGENTS.md plus local/pre-push/CI, approval in the user's terminal). acf-approve/SKILL.md:23 is the existing unhooked bullet: do not run acf-allow, print the command, the user types the prefix. Naming Cursor on those sentences adds no procedure. README.md:22 is ## Install (Antigravity), so ## Install (Cursor) has an existing install-section slot after it. SUPERPOWERS_COMPLEMENT.md:14-17 is the install-bullet list; the approval paragraph is a separate sentence at :88, and one Cursor bullet in that list does not have to restate it.

#### C29 — SURVIVED
- evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:235`
- reasoning: Searched post-merge-housekeeping/SKILL.md and reference.md by behaviour for $(, [ -z ], sed, awk, grep -q, &&, ||, 2>/dev/null, pgrep, and head=. Bash-only sites are :93-95 (command substitution, sed, awk, [ -z ], 2>/dev/null) inside the :91-97 fence; :108 (grep -q, &&, ||) inside the :104-109 fence; :148 (head=$(...)) inside :147-149; :235 (&&); and :252 (&&) at the :251 fence. Those are the five sites. Plain fences that stay single are :69-71, :131-132 (gh run list), the non-&& teardown lines, and :285-286. Step 2.5 already has PowerShell at :200-204 paired with pgrep at :209, so it is not a new fence. reference.md has no shell fence. acf-setup :263 is a pre-push sh snippet outside this follow-up's housekeeping slice.

### Unanchored findings

- **important**: The PowerShell default-branch block assigns $defaultBranch, but the empty-branch stop and the single-fence gh run list still read $default_branch, so a PowerShell run does not see the branch it just resolved.
  - evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:99`
- **advisory**: The recorded manifest-metadata copy names only the Claude and Antigravity manifests plus pyproject.toml, and this design adds a third manifest without editing that sentence.
  - evidence: `config/architecture/ARCHITECTURE.md:369`
- **advisory**: Install (Cursor) spells the terminal acf-allow confirmation that acf-approve already owns, while Install (Antigravity) and the SUPERPOWERS_COMPLEMENT install bullet do not.
  - evidence: `plugins/arch-compliance/skills/acf-approve/SKILL.md:23`

### Looked for but did not find

- a third approval channel: searched cli_allow.py for _read_confirmation and CLAUDE_CODE_CHILD_SESSION, hooks/hooks.json for sessionStart, preToolUse, beforeShellExecution, and afterFileEdit; only the Claude prompt and the typed stdin confirmation
- a harness-name branch or INSTALL_PATH resolver in scripts/check_installed_skills.py: searched harness, INSTALL_PATH, and argv; main takes one path and compares bytes
- a second manifest-parity test or an embedded 0.3.7: searched test_*.py for plugin.json, 0.3.6, and 0.3.7; only test_antigravity_plugin.py, and it loads versions with no literal
- root .cursor-plugin/marketplace.json, plugins/arch-compliance/hooks.json, and plugins/arch-compliance/plugin.json: glob of marketplace.json, hooks*.json, and plugin.json
- agents/*.md or a second housekeeping procedure: glob agents/**/*.md found nothing; housekeeping remains post-merge-housekeeping/SKILL.md
- a sixth bash-only fence in post-merge-housekeeping: searched SKILL.md and reference.md for $(, [ -z ], sed, awk, grep -q, &&, ||, 2>/dev/null, pgrep, and head=; pgrep at :209 is already paired with PowerShell at :200

### Relationships

- PARTIAL_OVERLAP: `plugins/arch-compliance/.cursor-plugin/plugin.json identity fields` — responsibility `declare shared plugin identity fields` — existing `plugins/arch-compliance/.claude-plugin/plugin.json:2`
  - resolution: The parity assertion in test_antigravity_plugin.py is the common abstraction. Shared name, author, homepage, repository, license, and version collapse into that one comparison, extended to the Cursor manifest; the Cursor hooks value stays out of the shared field set.
- ADJACENT: `Cursor manifest hooks value` — responsibility `declare the hook event map` — existing `plugins/arch-compliance/hooks/hooks.json:3`
  - resolution: Keep a separate map per harness. Claude's event list stays in hooks/hooks.json and Cursor's map stays empty; neither list collapses into the other.
  - non-merge: Claude Code loads PreToolUse, SubagentStart, and PostToolUse from hooks/hooks.json. Cursor folder-discovers that file unless its manifest sets hooks. The empty map exists only to replace that discovery, and GENERIC_HARNESS option C (vendor lifecycle hooks) stays rejected, so merging the maps would either drop Claude's events or register them on Cursor.
- SUBSUMED: `PowerShell housekeeping fences` — responsibility `resolve the remote default branch` — existing `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:93`
  - resolution: post-merge-housekeeping stays the one procedure. The bash fence and the PowerShell fence are shell spellings of that procedure, not a second skill; agents/*.md and the asynchronous subagent adapter stay in GENERIC_HARNESS follow-up 1.
- PARTIAL_OVERLAP: `PowerShell $defaultBranch binding` — responsibility `hold the resolved default branch for later steps` — existing `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:132`
  - resolution: One branch binding owned by step 1. Both shell spellings assign it, and the empty-branch stop at SKILL.md:99 and gh run list at :132 consume that same binding. The second variable name collapses away.
- PARTIAL_OVERLAP: `README Install (Cursor) approval sentences` — responsibility `instruct the user to type the confirmation prefix` — existing `plugins/arch-compliance/skills/acf-approve/SKILL.md:23`
  - resolution: acf-approve's unhooked bullet remains the procedure. Install (Cursor) keeps loading plugins/arch-compliance and running /acf-setup; the typed-prefix sentences collapse into that bullet, as Install (Antigravity) at README.md:39 and the SUPERPOWERS_COMPLEMENT install bullet already do.
- SUBSUMED: `Cursor INSTALL_PATH bullet` — responsibility `state the harness INSTALL_PATH` — existing `config/architecture/ARCHITECTURE.md:309`
  - resolution: ## Release discipline remains the single list. The Cursor sentence is another bullet beside the Claude and Antigravity bullets; scripts/check_installed_skills.py stays path-in and does not grow a harness name or a path resolver.
- ADJACENT: `docs/design/evidence/CURSOR_PACKAGED_PEER/` — responsibility `persist an implementation probe record` — existing `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:1`
  - resolution: Keep a separate evidence directory per probe. Nothing collapses; each file records that probe's own observations.
  - non-merge: antigravity_probe.py records agy validation, install/import, and Windows stdio. The Cursor probe records Cursor's registered hook config, the local plugin directory, and an empty-stdin acf-allow refusal. The facts differ, so one combined probe would mix two harnesses' results.

### Two-owner counts

- publish the package version: 4
- declare shared plugin identity fields: 3
- declare the hook event map: 2
- state the harness INSTALL_PATH: 4
- resolve the remote default branch: 2
- hold the resolved default branch: 2
- check merged content presence: 2
- read the stranded-commit range: 2
- prune and list worktrees: 2
- checkout and fast-forward the main checkout: 2
- list worktree processes by slug: 2
- instruct the user to type the confirmation prefix: 4

### Document conflicts

- `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:148` (restates): pinning file-to-file parity (version across all three files and shared metadata fields across both manifests, with no hardcoded version literal) in plugins/arch-compliance/tests/test_antigravity_plugin.py
- `config/architecture/ARCHITECTURE.md:369` (contradicts): plugin manifest metadata (name, version, description, author, homepage, repository, license) across plugins/arch-compliance/.claude-plugin/plugin.json and plugins/arch-compliance/.antigravity-plugin/plugin.json, plus version in pyproject.toml (separate external loaders; pinned by file-to-file parity in plugins/arch-compliance/tests/test_antigravity_plugin.py)

## hardening

### Claim verdicts

#### C30 — SURVIVED
- evidence: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:110 rejects option C, Antigravity PreToolUse/PostToolUse hooks in plugins/arch-compliance/hooks.json. plugins/arch-compliance/hooks/hooks.json:4 is the Claude PreToolUse registration this change leaves in place. plugins/arch-compliance/python/acf/cli_allow.py:101 is the only production write_approval on the approve path.`
- reasoning: Option C is a vendor lifecycle hook file that would add prompt-based approval. The shipped Cursor hooks value is an empty event map, so it registers none of the PreToolUse, SubagentStart, or PostToolUse commands in hooks/hooks.json:4-40. The approve path writes the store only at cli_allow.py:101, after confirmation, and the revoke write is cli_allow.py:121. An empty event map adds no writer and no event, so leaving cli_allow.py unchanged follows from adding no approval channel.

#### C31 — SURVIVED
- evidence: `plugins/arch-compliance/hooks/hooks.json:4 holds the Claude events folder discovery would register. docs/design/CURSOR_PACKAGED_PEER.md:65 replaces the inline value with ./hooks/hooks-cursor.json containing the same empty object and re-runs the probe. docs/design/CURSOR_PACKAGED_PEER.md:161 stops a failed item without softening the manifest, the confirmation, or the doctrine sentence.`
- reasoning: The fallback is the same {version: 1, hooks: {}} object, selected only when the probe shows the inline value still leaves hooks/hooks.json registered, then re-probed. Ship only the shape that passed. A failed item stops the change. The alternate file does not add events, does not edit cli_allow.py, and does not rewrite the doctrine sentence. hooks-cursor.json is not in the tree; it is created only for that probe outcome.

#### C32 — SURVIVED
- evidence: `plugins/arch-compliance/tests/test_adr_skill_invariants.py:60 fails when a SKILL.md body is at least 24000 CRLF bytes. plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:436 is ## When NOT to use, inside the measured body. plugins/arch-compliance/tests/test_adr_skill_prose.py:21 already includes post-merge-housekeeping/reference.md.`
- reasoning: The limit is the strict less-than check at test_adr_skill_invariants.py:59-60, so a body that reaches 24000 CRLF bytes fails. The contingency moves the PowerShell fences to the existing reference.md and leaves a pointer in each step. ## When NOT to use stays in SKILL.md at line 436, so it remains in the loaded body. reference.md is already in the prose scan, and the 24000 assert continues to apply to SKILL.md.

#### C33 — SURVIVED
- evidence: `plugins/arch-compliance/tests/test_antigravity_plugin.py:57 compares pyproject, Claude, and Antigravity versions with no embedded literal. plugins/arch-compliance/tests/test_antigravity_plugin.py:47 asserts plugins/arch-compliance/hooks.json and plugin.json are absent. plugins/arch-compliance/hooks/hooks.json:3 is present.`
- reasoning: test_manifest_version_and_metadata_parity already loads pyproject.toml, the Claude manifest, and the Antigravity manifest and equates their versions. A search of plugins/arch-compliance/tests found no 0.3.6 or 0.3.7 literal, so the same comparison can include .cursor-plugin/plugin.json without embedding 0.3.7. The hooks check can accept either the object {version: 1, hooks: {}} or the string ./hooks/hooks-cursor.json whose file is that object. Lines 47-48 already pin the two plugin-root files absent, and hooks/hooks.json exists for a presence assert.

#### C34 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_allow.py:78 returns 0 when approval_rows is empty, before any stdin read. plugins/arch-compliance/python/acf/cli_allow.py:96 calls _read_confirmation, and plugins/arch-compliance/python/acf/cli_allow.py:40 treats empty readline as a mismatch. plugins/arch-compliance/python/acf/cli_allow.py:101 writes the approval only after that check. plugins/arch-compliance/python/acf/repo.py:19 is the store relative to home.`
- reasoning: approval_rows at approval.py:123-124 is the active tier-1 host rows. When that list is non-empty and CLAUDE_CODE_CHILD_SESSION is not 1, main prints the rows and calls _read_confirmation. The prompt is written to stderr before readline. Empty stdin is EOF, so readline is the empty string, the fingerprint prefix does not match, and main returns 1 at cli_allow.py:100 without reaching write_approval. A repository with no active host rows returns 0 at cli_allow.py:78-80 and never reads stdin, so it does not satisfy probe item 3.

#### C35 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:303 is the manifest list the Cursor manifest joins. config/architecture/ARCHITECTURE.md:309 is the first harness bullet. scripts/check_installed_skills.py:5 takes INSTALL_PATH from the caller and names no Cursor directory.`
- reasoning: Decision 5 writes the doctrine bullet only after the section 5 probe. Item 2 supplies the directory. Item 1 selects inline hooks or hooks-cursor.json. The release-discipline section already lists the two manifests and pyproject.toml and already has per-harness INSTALL_PATH bullets, so the Cursor bullet has a place to land after the probe. check_installed_skills.py stays path-in, result-out. A directory other than the one the probe records stops the change. The spec names one candidate and does not invent a second path for the script or the test.

#### C36 — SURVIVED
- evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:91 is the default-branch bash fence. plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:99 stops on an empty $default_branch and refuses to guess main. plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:108, plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:148, plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:235, and plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:252 are the other four bash sites.`
- reasoning: The five cited sites are in the skill: the fence at :91-97, the content-presence fence whose grep -q and && are at :108, the stranded-head fence at :147-149, the prune && list line at :235, and the checkout fence that opens at :251 with && at :252. A PowerShell fence can be placed under each of those bash fences. $default_branch is set in the step-1 fence and reused later in the same procedure, including at :252, so one PowerShell session can share $defaultBranch the same way. An empty $defaultBranch uses the stop already written at :99: ask the user, and do not guess main.

### Unanchored findings

- **advisory**: The prune command at SKILL.md:235 is one line inside the step-3 bash fence that opens at SKILL.md:229, so the shell-choice sentence under that whole fence also covers the plain git push, delete, and worktree-remove lines unless the && line is split into its own fence.
  - evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:229 opens the step-3 fence and plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:235 is the only && line in it.`

### Looked for but did not find

- A production approval writer other than cli_allow.py:101 and the revoke at cli_allow.py:121. Test callers of write_approval do not add a channel.
- plugins/arch-compliance/hooks.json, the option C vendor hook file. test_antigravity_plugin.py:47 pins it absent, and the empty Cursor hooks value is not that file.
- A repair that rewrites cli_allow.py, hooks/hooks.json, or the doctrine bullet when a section 5 probe item fails. The spec stops the change.
- A second Cursor install path inside scripts/check_installed_skills.py. The script takes INSTALL_PATH and does not name a harness.
- A guess-main fallback for an empty default branch. SKILL.md:99 already refuses it, and the PowerShell twin copies that refusal.
- plugins/arch-compliance/.cursor-plugin/plugin.json and plugins/arch-compliance/hooks/hooks-cursor.json in the tree. Both are absent until the probe selects a shape.

### Mechanism traces

- **empty Cursor hooks value**
  - invalid state: The Cursor plugin hook map contains PreToolUse, SubagentStart, or PostToolUse.
  - producer: `plugins/arch-compliance/hooks/hooks.json:4`
  - rung 1 (highest applicable 1); repairs=False
  - hardening rejected because: Claude's PreToolUse, SubagentStart, and PostToolUse stay in hooks/hooks.json. Option C, vendor lifecycle hooks in plugins/arch-compliance/hooks.json, stays rejected. The empty value registers no event so folder discovery does not load that file, and the spec adds no approval channel, so cli_allow.py is unchanged.
  - spec citation: `docs/design/CURSOR_PACKAGED_PEER.md:61`
- **hooks-cursor.json path fallback**
  - invalid state: The inline hooks object is set and the resolved hook map still contains an event from hooks/hooks.json.
  - producer: `plugins/arch-compliance/hooks/hooks.json:4`
  - rung 1 (highest applicable 1); repairs=False
  - hardening rejected because: The path form is the same empty object {version: 1, hooks: {}} at ./hooks/hooks-cursor.json, used only when the probe shows the inline value did not stop folder discovery. The probe is re-run and only the passing shape ships. A failed item stops the change and does not soften the manifest, the confirmation, or the doctrine sentence.
  - spec citation: `docs/design/CURSOR_PACKAGED_PEER.md:65`
- **PowerShell fence move to reference.md**
  - invalid state: The post-merge-housekeeping SKILL.md body is at least 24000 CRLF bytes.
  - producer: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:91`
  - rung 5 (highest applicable 1); repairs=True
  - hardening rejected because: The fences are added directly under each bash fence so both spellings stay in the step. The move to reference.md runs only if the twins reach the 24000 CRLF-byte limit, each step keeps a pointer, and ## When NOT to use stays in SKILL.md.
  - spec citation: `docs/design/CURSOR_PACKAGED_PEER.md:125`
- **empty $defaultBranch stop**
  - invalid state: $defaultBranch is empty after the step 1 resolution block.
  - producer: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:93`
  - rung 3 (highest applicable 3); repairs=False
  - hardening rejected because: An empty $defaultBranch is the same stop as an empty $default_branch: ask the user, never guess main.
  - spec citation: `docs/design/CURSOR_PACKAGED_PEER.md:123`
- **non-zero checkout skips pull**
  - invalid state: git pull --ff-only runs when the preceding checkout exit code is non-zero.
  - producer: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:252`
  - rung 3 (highest applicable 3); repairs=False
  - hardening rejected because: The PowerShell if copies the bash && at SKILL.md:252. A non-zero checkout skips the pull and does not exit the shell. Checkout itself can fail for a reason the skill does not own.
  - spec citation: `docs/design/CURSOR_PACKAGED_PEER.md:120`

## Claims

- **C1** [premise] [load-bearing]: Option C in GENERIC_HARNESS, vendor lifecycle hooks, is rejected at docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:110.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:110`
- **C2** [premise] [load-bearing]: cli_allow.py writes an approval without reading stdin when CLAUDE_CODE_CHILD_SESSION == "1", and otherwise requires a typed confirmation.
  - spec citation: `plugins/arch-compliance/python/acf/cli_allow.py`
- **C3** [premise] [load-bearing]: A repository with no active host detector rows makes cli_allow exit 0 before reading stdin at plugins/arch-compliance/python/acf/cli_allow.py:78-80.
  - spec citation: `plugins/arch-compliance/python/acf/cli_allow.py:78-80`
- **C4** [premise] [load-bearing]: The spec states a Cursor process is outside CLAUDE_CODE_CHILD_SESSION == "1", so the existing typed confirmation applies. The spec offers no in-repository evidence for the Cursor process.
  - spec citation: `plugins/arch-compliance/python/acf/cli_allow.py`
- **C5** [premise] [load-bearing]: Deferral: the wider unhooked residual in GENERIC_HARNESS section 4 stands. An agent allowed to pipe stdin, prefix CLAUDE_CODE_CHILD_SESSION=1, or write the approvals file can still approve, and this spec does not add a hook to narrow that residual.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md`
- **C6** [premise] [load-bearing]: hooks/hooks.json, approval_prompt.py, posttooluse_gate.py, and inject_constraints.py are not edited. Claude PreToolUse, SubagentStart, and PostToolUse stay Claude's.
  - spec citation: `plugins/arch-compliance/hooks/hooks.json`
- **C7** [premise] [load-bearing]: post-merge-housekeeping/SKILL.md:252 uses bash && so a non-zero checkout skips the pull and does not exit the shell.
  - spec citation: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:252`
- **C8** [premise] [load-bearing]: The branch-guard at post-merge-housekeeping/SKILL.md:257 returns to step 0. The PowerShell block does not add that return.
  - spec citation: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:257`
- **C9** [premise] [load-bearing]: Step 2.5 already has a PowerShell process query at post-merge-housekeeping/SKILL.md:198-204, so it is not duplicated.
  - spec citation: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:198-204`
- **C10** [premise] [load-bearing]: test_adr_skill_invariants.py:60 keeps a 24000 CRLF-byte body limit, and that test rejects a backslash in every file under the housekeeping skill, including reference.md. reference.md is already in the set scanned by test_adr_skill_prose.py.
  - spec citation: `plugins/arch-compliance/tests/test_adr_skill_invariants.py:60`
- **C11** [premise] [load-bearing]: scripts/check_installed_skills.py stays path-in, result-out, and does not resolve INSTALL_PATH. Its module docstring at line 7 names Claude Code and Antigravity only.
  - spec citation: `scripts/check_installed_skills.py:7`
- **C12** [premise] [load-bearing]: Root AGENTS.md is not edited because its hookless bullets already cover a Cursor session.
  - spec citation: `AGENTS.md`
- **C13** [premise]: On the machine where the draft was written, a local Cursor plugin named superpowers is a real directory at /<home>/.cursor/plugins/local/superpowers, not a symlink. The design's rule if that observation is false is unchanged: the section 5 probe records the directory, and a different directory stops the change.
  - spec citation: `None`
- **C14** [premise]: The version is 0.3.6 in pyproject.toml and in the Claude and Antigravity manifests. The design bumps those files together with the new manifest, and the parity test does not embed the literal 0.3.7.
  - spec citation: `pyproject.toml`
- **C15** [premise] [load-bearing]: Deferral: whether a Cursor session's subagent call returns a payload is not a fact in this repository, and the design does not use it as a premise. adversarial-design-review, responding-to-adversarial-review, and architecture-review stay as they are because this change does not edit their dispatch text.
  - spec citation: `None`
- **C16** [premise] [load-bearing]: The Cursor document at /cursor.com/docs/reference/plugins says a plugin manifest is plugin.json inside a .cursor-plugin directory; when the manifest sets hooks, that value replaces folder discovery of hooks/hooks.json; hooks may be a path or an inline hook config. The hook file shape is schema version 1 with a top-level hooks object keyed by event name.
  - spec citation: `/cursor.com/docs/reference/plugins`
- **C17** [deletion] [load-bearing]: This design deletes nothing. hooks/hooks.json stays present. cli_allow.py is unchanged. No approval channel is removed.
  - spec citation: `plugins/arch-compliance/hooks/hooks.json`
- **C18** [mandate] [load-bearing]: ## No shims governs this change. The design adds no compatibility shim and no second approval implementation. Cursor uses the existing unhooked typed confirmation.
  - spec citation: `config/architecture/ARCHITECTURE.md`
- **C19** [mandate] [load-bearing]: ## Release discipline governs. Skill prose changes bump the version in pyproject.toml and every plugin.json manifest, including the new Cursor manifest. The new Cursor INSTALL_PATH bullet is written only after the section 5 probe records the directory. scripts/check_installed_skills.py stays path-in and does not learn a harness name. The no-row sentence will say manifest parity is across pyproject.toml and the three plugin.json manifests, still pinned by test_antigravity_plugin.py.
  - spec citation: `config/architecture/ARCHITECTURE.md:301-332`
- **C20** [mandate] [load-bearing]: ## Prose names no host governs skill prose and runtime messages. The housekeeping PowerShell twins and the sentences that name Cursor do not name a host repository, path, or section.
  - spec citation: `config/architecture/ARCHITECTURE.md`
- **C21** [mandate] [load-bearing]: ## No completeness claims governs. The spec's quantified statements (the five PowerShell sites, the hook files that are not edited, hooks/hooks.json still present) are tied to cited lines a reader can re-check.
  - spec citation: `config/architecture/ARCHITECTURE.md`
- **C22** [mandate] [load-bearing]: ## Scoped refactor governs. The change stays on the new manifest, the named prose sentences, the version bump, the parity test, and the PowerShell twins. It does not expand into cli_allow.py, the approval store, .acf/enabled's meaning, or the review skills' dispatch text.
  - spec citation: `config/architecture/ARCHITECTURE.md`
- **C23** [shape_fit] [load-bearing]: Cursor is a third installable peer on the unhooked channel that GENERIC_HARNESS Decision 1 and Decision 5 already run. This spec adds no approval channel.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md`
- **C24** [shape_fit] [load-bearing]: plugins/arch-compliance/.cursor-plugin/plugin.json sits beside the Claude and Antigravity manifests. There is no root .cursor-plugin/marketplace.json. Marketplace submission is out of scope.
  - spec citation: `plugins/arch-compliance/.claude-plugin/plugin.json`
- **C25** [shape_fit] [load-bearing]: The PowerShell twins are the spelling slice of GENERIC_HARNESS section 9 follow-up 1. The Antigravity agents/*.md files and the asynchronous subagent adapter stay there. Housekeeping keeps one procedure.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:397`
- **C26** [shape_fit] [load-bearing]: scripts/check_installed_skills.py does not learn a harness name or resolve INSTALL_PATH. The Cursor bullet is another INSTALL_PATH sentence in the doctrine, the same shape as the Claude and Antigravity bullets.
  - spec citation: `scripts/check_installed_skills.py:7`
- **C27** [shape_fit] [load-bearing]: Cross-manifest parity stays in test_antigravity_plugin.py. The module name stays. The test reads four version files and does not embed the literal 0.3.7.
  - spec citation: `plugins/arch-compliance/tests/test_antigravity_plugin.py`
- **C28** [shape_fit] [load-bearing]: acf-setup and acf-approve gain the name Cursor on sentences that already exist. No new procedure. README gains an Install (Cursor) section after Install (Antigravity). SUPERPOWERS_COMPLEMENT gains one bullet and does not restate the approval paragraph.
  - spec citation: `plugins/arch-compliance/skills/acf-setup/SKILL.md:221-223`
- **C29** [sweep] [load-bearing]: PowerShell fences are added only at five bash sites: default-branch resolution at :91-97, content presence at :104-109, stranded-commit head at :147-149, worktree prune at :235, and checkout/pull at :251. Plain git and gh lines stay a single fence. Step 2.5 at :198-204 is not duplicated.
  - spec citation: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:91-97`
- **C30** [mechanism_justification] [load-bearing]: The shipped hooks value registers no events so that Cursor does not folder-discover hooks/hooks.json. That empty value is not option C and is not a new approval channel. The design does not harden cli_allow.py because it adds no approval channel.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:110`
- **C31** [mechanism_justification] [load-bearing]: If the section 5 probe shows the inline hooks value does not stop Cursor from registering hooks/hooks.json, replace it with ./hooks/hooks-cursor.json containing the same empty object and re-run the probe. Ship only the shape the passing probe used. A failed probe item stops the change and does not soften the manifest, the confirmation, or the doctrine sentence.
  - spec citation: `plugins/arch-compliance/hooks/hooks.json`
- **C32** [mechanism_justification] [load-bearing]: If adding the PowerShell twins reaches the 24000 CRLF-byte body limit, move the PowerShell fences to reference.md and leave a pointer in each step. ## When NOT to use stays in SKILL.md.
  - spec citation: `plugins/arch-compliance/tests/test_adr_skill_invariants.py:60`
- **C33** [implementability] [load-bearing]: The parity test can accept either hooks shape: the inline object or the string ./hooks/hooks-cursor.json whose file is that object. It reads the four version files and does not embed 0.3.7. The plugin-root hooks.json and plugin.json stay absent. hooks/hooks.json stays present.
  - spec citation: `plugins/arch-compliance/tests/test_antigravity_plugin.py`
- **C34** [implementability] [load-bearing]: Probe item 3 is implementable on the current cli_allow: a repository with at least one active host detector row reaches the confirmation prompt on empty stdin, exits 1, and writes no approval. A repository with no host rows exits 0 at cli_allow.py:78-80 before stdin and does not satisfy the item.
  - spec citation: `plugins/arch-compliance/python/acf/cli_allow.py:78-80`
- **C35** [implementability] [load-bearing]: The doctrine bullet in Decision 5 is filled from probe item 2, and the hooks shape is selected by probe item 1. The bullet is not written before the probe. If the probe records a different directory, the change stops. The spec does not guess a second path.
  - spec citation: `config/architecture/ARCHITECTURE.md:303-305`
- **C36** [implementability] [load-bearing]: The five housekeeping sites exist at the cited lines, so a PowerShell fence can be placed under each bash fence. The twins share $defaultBranch. An empty $defaultBranch is the same stop as an empty $default_branch.
  - spec citation: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:91-97`
