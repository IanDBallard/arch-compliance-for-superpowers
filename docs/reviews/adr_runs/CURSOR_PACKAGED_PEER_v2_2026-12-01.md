# Adversarial design review — full detail

Spec: `docs/design/CURSOR_PACKAGED_PEER.md` @ `a5398658000657f182dd899d9b27b02b40262000`
Kinds: feature
Outcome: **BLOCKED**
Claims: 37 · Reviewers: 4 · Converged: 0

## Blocking reasons

- load-bearing claim C2 (premise) is REFUTED: When CLAUDE_CODE_CHILD_SESSION is 1 and neither --fingerprint nor --revoke is set, main returns 1 at cli_allow.py:63-70 and does not call write_approval. test_child_session_requires_fingerprint pins that bare call, and the same test shows a matching --fingerprint reaches write_approval while a stub raises if _read_confirmation runs. When the variable is not 1 and approval_rows is empty, main returns 0 at cli_allow.py:78-80 without reading stdin. The write-without-stdin path is the child session with --fingerprint or --revoke; the typed prefix is the non-child path that still has active host rows and reaches line 96.
- load-bearing claim C29 (sweep) is REFUTED: Re-searched post-merge-housekeeping/SKILL.md and reference.md for bash fences and for $(, &&, ||, [ -z, sed, awk, grep -q, and 2>/dev/null. The five cited ranges are exactly the bash-syntax fences: :91-97, :104-109, :147-149, :235, and :251. Plain git fences at :69 and :285 have none of those forms. :132 is gh run list --branch "$default_branch" and can stay one fence. :252 is the body of the :251 fence and is checkout && pull, so that fence is one of the five that gain a PowerShell twin and does not stay single. Only the :91-97 block assigns $default_branch; the :251 twin uses it. Step 2.5 at :200 is already PowerShell and is not in the five. The site list is complete; the claim that both :132 and :252 stay single is false for :252.

## Absorptions

- PARTIAL_OVERLAP: 'plugins/arch-compliance/.cursor-plugin/plugin.json identity fields' shares responsibility 'declare shared plugin identity fields' with plugins/arch-compliance/.claude-plugin/plugin.json:2 — The parity assertion in plugins/arch-compliance/tests/test_antigravity_plugin.py is the common abstraction. Shared name, author, homepage, repository, license, and version collapse into that one comparison, extended to the Cursor manifest and to pyproject.toml for version. The Cursor hooks value stays out of the shared field set, as do the Antigravity schema and the Antigravity description, which already differs from the Claude description.
- SUBSUMED: 'PowerShell spelling fences in post-merge-housekeeping' shares responsibility 'spell one housekeeping step for the host shell' with plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:200 — The container is the existing rule at plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:17: a step with two shell spellings runs the one that matches the host. The five new fences collapse into that rule beside the bash fences. They do not become a second checklist, and the step 2.5 PowerShell query stays the existing instance of the same rule.
- PARTIAL_OVERLAP: 'README.md ## Install (Cursor)' shares responsibility 'tell the user to load plugins/arch-compliance and run /acf-setup' with docs/guides/SUPERPOWERS_COMPLEMENT.md:14 — One Cursor install-act sentence, load plugins/arch-compliance then run /acf-setup, owned by the install list in docs/guides/SUPERPOWERS_COMPLEMENT.md. README's new section keeps pip install and the typed terminal-approval sentence and points at that list for the load act. The approval paragraph at docs/guides/SUPERPOWERS_COMPLEMENT.md:88 stays the approval text and is not copied into the bullet.

## refuter

### Claim verdicts

#### C1 — SURVIVED
- evidence: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:110, docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:154`
- reasoning: Opened the approaches table. Row C at line 110 is the generic spine plus Antigravity PreToolUse and PostToolUse hooks in plugins/arch-compliance/hooks.json, and its outcome cell says Rejected. Section 4 line 154 keeps that decision as the standing non-goal: no Antigravity lifecycle hooks.

#### C2 — REFUTED
- evidence: `plugins/arch-compliance/python/acf/cli_allow.py:63, plugins/arch-compliance/tests/test_cli_allow.py:197, plugins/arch-compliance/python/acf/cli_allow.py:78`
- reasoning: When CLAUDE_CODE_CHILD_SESSION is 1 and neither --fingerprint nor --revoke is set, main returns 1 at cli_allow.py:63-70 and does not call write_approval. test_child_session_requires_fingerprint pins that bare call, and the same test shows a matching --fingerprint reaches write_approval while a stub raises if _read_confirmation runs. When the variable is not 1 and approval_rows is empty, main returns 0 at cli_allow.py:78-80 without reading stdin. The write-without-stdin path is the child session with --fingerprint or --revoke; the typed prefix is the non-child path that still has active host rows and reaches line 96.

#### C3 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_allow.py:78, plugins/arch-compliance/python/acf/approval.py:123, plugins/arch-compliance/tests/test_cli_allow.py:89`
- reasoning: approval_rows returns registry.host_rows for the tier-1 sites. On the approve path, an empty list prints the no-host-rows line and returns 0 at cli_allow.py:80, before _read_confirmation at line 96. test_allow_no_host_rows_writes_nothing asserts that return code and that same message, and asserts the store is absent.

#### C4 — SURVIVED
- evidence: `docs/design/CURSOR_PACKAGED_PEER.md:66, plugins/arch-compliance/python/acf/cli_allow.py:96, plugins/arch-compliance/tests/test_cli_allow.py:235`
- reasoning: Read the spec in full. Decision 3 says that when the variable is not 1, cli_allow.py:96-100 requires the typed prefix before write_approval, and that this repository does not record whether a Cursor process sets the variable. Those lines call _read_confirmation and return 1 before write_approval when the token does not match. test_outside_claude_requires_matching_stdin_confirmation pins empty and wrong stdin as exit 1 with no store, and the matching 8-character prefix as the write. A search joins Cursor to that variable only in this spec's denial and in the prior review, which says one empty shell is not a repository fact.

#### C5 — SURVIVED
- evidence: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:161, plugins/arch-compliance/python/acf/cli_allow.py:37, plugins/arch-compliance/tests/test_cli_allow.py:292, plugins/arch-compliance/python/acf/approval.py:182, docs/design/CURSOR_PACKAGED_PEER.md:61`
- reasoning: Section 4 still states the wider unhooked residual: a piped 8-character prefix, a CLAUDE_CODE_CHILD_SESSION=1 prefix on acf-allow --fingerprint, or a direct write of the approvals file can approve. _read_confirmation accepts whatever stdin.readline returns. The subprocess test writes the store when the prefix is piped, and the child-session test writes when the variable is 1 and the fingerprint matches. check_approval accepts a stored fingerprint with no separate signature. This spec's manifest hooks value is an empty event map, Decision 3 and the non-goals add no hook, and hooks/hooks.json stays the Claude registration.

#### C6 — SURVIVED
- evidence: `plugins/arch-compliance/hooks/hooks.json:4, plugins/arch-compliance/hooks/approval_prompt.py:2, plugins/arch-compliance/hooks/inject_constraints.py:2, plugins/arch-compliance/hooks/posttooluse_gate.py:2, docs/design/CURSOR_PACKAGED_PEER.md:66`
- reasoning: hooks.json registers PreToolUse to approval_prompt.py, SubagentStart to inject_constraints.py, and PostToolUse to posttooluse_gate.py, each command using CLAUDE_PLUGIN_ROOT. The three scripts identify themselves as those Claude hook entry points. Decision 3 lists those four files as not edited. The diff from origin/main at 634469f to this commit does not touch them. The Cursor manifest in the design is a separate empty event map.

#### C7 — SURVIVED
- evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:252, plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:255`
- reasoning: Line 252 is git checkout of the default branch && git pull --ff-only. The && list runs the pull only after a zero checkout status, and the line contains no exit. The next paragraph tells the agent to watch the checkout message in the same procedure, so the skill keeps going in that shell.

#### C8 — SURVIVED
- evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:257, plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:56, docs/design/CURSOR_PACKAGED_PEER.md:120`
- reasoning: Line 257 says that if a host branch guard blocks the checkout, return to step 0 and ask. Step 0 is the shared-checkout check at line 56. The spec's PowerShell checkout block is the checkout plus a pull gated on LASTEXITCODE, and it does not contain a return to step 0.

#### C9 — SURVIVED
- evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:201, docs/design/CURSOR_PACKAGED_PEER.md:85`
- reasoning: Lines 198-204 are the Windows PowerShell heading and one Get-CimInstance Win32_Process query filtered on the worktree slug. A search of that skill finds Get-CimInstance only at line 201. The spec's five new PowerShell sites are steps 1, 2, 3, and 3.5, and line 85 says the step 2.5 query is not duplicated.

#### C10 — SURVIVED
- evidence: `plugins/arch-compliance/tests/test_adr_skill_invariants.py:86, plugins/arch-compliance/tests/test_adr_skill_invariants.py:51, plugins/arch-compliance/tests/test_adr_skill_invariants.py:60, plugins/arch-compliance/tests/test_adr_skill_prose.py:21`
- reasoning: test_no_skill_file_contains_a_backslash at lines 84-87 rglob's every *.md under the housekeeping skill directory, which includes reference.md. That file is present and is already in the prose test's scanned set at test_adr_skill_prose.py:21. The 24000 CRLF-byte assert is a different test: line 51 reads SKILL.md only, and line 60 measures that body.

#### C11 — SURVIVED
- evidence: `scripts/check_installed_skills.py:7, scripts/check_installed_skills.py:44`
- reasoning: The module docstring at line 7 names Claude Code and Antigravity and does not name Cursor. main requires one argument and passes Path(args[0]) into differing_files. It does not call resolve and it has no harness branch. The spec says that path-in, result-out contract stays.

#### C12 — SURVIVED
- evidence: `AGENTS.md:26, docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:202`
- reasoning: Root AGENTS.md:26-35 is the bullet for harnesses without SubagentStart and PostToolUse: pass the mandate briefs, require an empty git status, and run both cli_check_diff call sites. GENERIC_HARNESS section 5.2 added that bullet for that hookless class. The spec's Decision 4 leaves the file unedited. A Cursor session with no those hooks is already inside that bullet.

#### C13 — SURVIVED
- evidence: `C:/Users/iball/.cursor/plugins/local/superpowers/.cursor-plugin/plugin.json:2, docs/design/CURSOR_PACKAGED_PEER.md:19`
- reasoning: Get-Item on C:/Users/iball/.cursor/plugins/local/superpowers returned a container with Attributes Directory, an empty LinkType, and an empty Target. dir /AL listed no reparse point. Opened .cursor-plugin/plugin.json inside that directory; line 2 names superpowers. Spec line 19 says that if the section 5 probe records a different directory, the change stops.

#### C14 — SURVIVED
- evidence: `pyproject.toml:3, plugins/arch-compliance/.claude-plugin/plugin.json:2, plugins/arch-compliance/.antigravity-plugin/plugin.json:5, plugins/arch-compliance/tests/test_antigravity_plugin.py:57`
- reasoning: pyproject.toml project.version, the Claude manifest, and the Antigravity manifest are all 0.3.6. test_manifest_version_and_metadata_parity loads those three files and asserts the versions are equal. The test source contains no 0.3.7 literal. A search finds that literal in the spec, which says the extended parity test reads the files and does not embed it.

#### C15 — SURVIVED
- evidence: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:218, plugins/arch-compliance/skills/architecture-review/SKILL.md:185, docs/design/CURSOR_PACKAGED_PEER.md:127`
- reasoning: The gate skill says each payload is the return value of the dispatch call. architecture-review says to store the agent's final message when it returns a payload. Neither file, nor responding-to-adversarial-review, mentions Cursor. A repo search joins Cursor to a subagent payload only in the spec's sentence that this is not a repository fact and is not used as a premise. Decision 7 leaves those three skills' dispatch text unedited.

#### C16 — SURVIVED
- evidence: `C:/Users/iball/AppData/Local/Temp/cursor-plugins-refuter.md:320, C:/Users/iball/AppData/Local/Temp/cursor-plugins-refuter.md:173, C:/Users/iball/AppData/Local/Temp/cursor-plugins-refuter.md:177, docs/design/CURSOR_PACKAGED_PEER.md:61`
- reasoning: Fetched https://cursor.com/docs/reference/plugins. It returned 308 to https://docs.grok.com/build/agents-window/reference/plugins, and that page's Hooks format example is a top-level hooks object keyed by afterFileEdit, beforeShellExecution, and sessionEnd, with no version key. The discovery table lists hooks/hooks.json as the default, and the next paragraph says a specified manifest field replaces folder discovery so the default folder is not also scanned. The spec's inline value is hooks set to { hooks: {} }, and the fallback file is that same object.

#### C17 — SURVIVED
- evidence: `plugins/arch-compliance/hooks/hooks.json:4, plugins/arch-compliance/python/acf/cli_allow.py:101, config/architecture/ARCHITECTURE.md:186`
- reasoning: Read the spec for a removal. It keeps hooks/hooks.json, lists cli_allow.py as not edited, and says it adds no approval channel. hooks.json still registers the three Claude events. cli_allow.py still calls write_approval after the confirmation branch. ARCHITECTURE.md still states the two existing channels: the Claude permission prompt and the typed stdin token. The plugin-root hooks.json and plugin.json are already absent, so the asserted-absent list removes nothing that exists.

### Unanchored findings

- **important**: post-merge-housekeeping/SKILL.md:16-18 still says only step 2.5 has a PowerShell branch and that steps 1-3 and 3.5-8 use git and run anywhere, while the spec adds PowerShell fences at five other sites and says the skill already tells the agent to run plain git and gh lines in the current shell, a sentence the skill does not contain.
  - evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:16, docs/design/CURSOR_PACKAGED_PEER.md:78`

### Looked for but did not find

- a second Get-CimInstance query in plugins/arch-compliance/skills/post-merge-housekeeping
- the literal 0.3.7 in pyproject.toml, either current plugin.json, or plugins/arch-compliance/tests/test_antigravity_plugin.py
- plugins/arch-compliance/hooks.json, plugins/arch-compliance/plugin.json, and .cursor-plugin/marketplace.json
- plugins/arch-compliance/.cursor-plugin/plugin.json, plugins/arch-compliance/hooks/hooks-cursor.json, and docs/design/evidence/CURSOR_PACKAGED_PEER/
- a committed record that a Cursor process sets CLAUDE_CODE_CHILD_SESSION, outside the spec's own denial
- a skill or Python statement that a Cursor subagent call returns a payload
- a spec instruction that deletes hooks/hooks.json, cli_allow.py, or an approval channel
- a backslash in the PowerShell fences in docs/design/CURSOR_PACKAGED_PEER.md
- the phrase current shell in plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md

## compliance

### Claim verdicts

#### C18 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:53; docs/design/CURSOR_PACKAGED_PEER.md:65; plugins/arch-compliance/python/acf/cli_allow.py:101`
- reasoning: No shims forbids temporary bridge code, compatibility shims, and just-in-case logic that masks a misalignment, and it forbids any/as-any and hasattr probes (ARCHITECTURE.md:47-55). The design ships one empty Cursor hooks map and only the shape the probe passes (CURSOR_PACKAGED_PEER.md:64-65), so Claude hooks/hooks.json is not discovered and no second hook implementation is kept. write_approval stays the single approval write at cli_allow.py:101; the spec does not edit cli_allow.py, the approval store, or .acf/enabled (CURSOR_PACKAGED_PEER.md:66, :168).

#### C19 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:306; config/architecture/ARCHITECTURE.md:319; scripts/check_installed_skills.py:3`
- reasoning: Release discipline byte-checks the installed gate skills with scripts/check_installed_skills.py <INSTALL_PATH> before a gate or post-merge-housekeeping run (ARCHITECTURE.md:305-308) and skips that check in the registered clone itself (ARCHITECTURE.md:319-320), while a linked worktree still passes a path. The script takes one directory argument and does not resolve a harness (check_installed_skills.py:3, :44-47); its docstring at :7 names Claude Code and Antigravity. The design points the Cursor install directory at that same check, treats a copied directory as not the self-comparison, leaves the script path-in, and bumps pyproject.toml plus the Claude, Antigravity, and new Cursor manifests (CURSOR_PACKAGED_PEER.md:74-75, :131-136). A skill-prose change is what the version rule requires (ARCHITECTURE.md:303-305).

#### C20 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:251; plugins/arch-compliance/tests/test_adr_skill_prose.py:33; plugins/arch-compliance/skills/acf-approve/SKILL.md:23`
- reasoning: Skill prose and runtime messages name no host repository, path, or section (ARCHITECTURE.md:251). The enforcing list is origin-host vocabulary, including the path token .cursor, and it scans post-merge-housekeeping SKILL.md and reference.md (test_adr_skill_prose.py:21, :31-38). The PowerShell fences use the same placeholders as the bash they spell and contain no host repository, .cursor path, or host section. The sentences that name Cursor name the harness, as acf-approve/SKILL.md:23 and acf-setup/SKILL.md:223 already name Antigravity. <host>/AGENTS.md and ## Local verification are the generic host slot and this plugin's own heading, already at acf-setup/SKILL.md:223 and :225. The install directory, when the probe records it, is a harness install path of the same kind as the Claude and Antigravity paths already in Release discipline, and it is written there rather than in skill prose.

#### C21 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:278; plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:93; plugins/arch-compliance/python/acf/cli_allow.py:96`
- reasoning: A factual tree claim is not load-bearing on every, all, only, complete, untouched, or no second unless a reader can re-run a recipe (ARCHITECTURE.md:278-280). The five sites match the skill: default-branch resolution at post-merge-housekeeping/SKILL.md:91-97 (command substitution, sed, awk, and the empty test at :93-94), content presence at :104-109 (grep -q and && at :108), stranded head at :147-149, worktree prune && list at :235, and checkout && pull at :252, whose fence opens at :251. The empty-branch stop is :99, the single-fence gh run list is :132, the branch-guard return is :257, and the existing PowerShell query is :198-204. Not-edited confirmation behavior is line-pinned: no host rows return 0 at cli_allow.py:78-80 before stdin, and the typed prefix is required at cli_allow.py:96-100 before write_approval. The backslash recipe is test_adr_skill_invariants.py:84-87, which reads every markdown file under the housekeeping skill including reference.md, and the 24000-byte assert at :60 measures SKILL.md only. reference.md is already in the prose scan (test_adr_skill_prose.py:21).

#### C22 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:387; docs/design/CURSOR_PACKAGED_PEER.md:127; docs/design/CURSOR_PACKAGED_PEER.md:168`
- reasoning: Scoped refactor says that, inside the approved change, scope does not expand to unrelated modules (ARCHITECTURE.md:387-388). The edit surface is the Cursor manifest, the version files, the release-discipline and manifest-parity sentences, the install sentences, and the housekeeping shell spellings. cli_allow.py, the approval store, and the meaning of .acf/enabled are explicit non-goals (CURSOR_PACKAGED_PEER.md:168). adversarial-design-review, responding-to-adversarial-review, and architecture-review keep their dispatch text (CURSOR_PACKAGED_PEER.md:127).

#### C37 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:368; plugins/arch-compliance/tests/test_antigravity_plugin.py:52; docs/design/CURSOR_PACKAGED_PEER.md:77`
- reasoning: Single point of definition item (1) records name, version, description, author, homepage, repository, and license across the Claude and Antigravity manifests, plus version in pyproject.toml, pinned by file-to-file parity in test_antigravity_plugin.py (ARCHITECTURE.md:368-373). That pin is test_manifest_version_and_metadata_parity (test_antigravity_plugin.py:52-59). The spec adds plugins/arch-compliance/.cursor-plugin/plugin.json to that recorded list and keeps the same test as the pin (CURSOR_PACKAGED_PEER.md:77, :142).

### Unanchored findings


### Looked for but did not find

- ## Fail loud: the new symbolic-ref redirect spells the existing bash 2>/dev/null at post-merge-housekeeping/SKILL.md:93 and does not silence the checkout, which SKILL.md:82-84 already forbids — not a new swallowed failure
- ## POSIX paths: no Path dump is added; the optional hooks value is the hand-written relative path ./hooks/hooks-cursor.json — not the PosixStr surface
- ## One owner for host paths: check_installed_skills.py stays a single path argument (scripts/check_installed_skills.py:3) and the new git fences do not resolve a host path or the approval store — not touched
- ## Host detectors and call sites: the trust boundary, cli_allow.py, and .acf/enabled are unchanged (CURSOR_PACKAGED_PEER.md:168) — not touched
- ## Declared, never defaulted: an empty default branch still stops at post-merge-housekeeping/SKILL.md:99 and does not guess main — no new default
- ## Declared text decoding: no new package or hook subprocess — not touched
- ## Post-merge: host operational declarations are not edited; the five fences spell existing git steps — not touched
- ## FSM transitions, ## Live consumers, ## Frozen ledger format, ## React boundaries, ## Build artifacts, ## One base exception, ## Fail-loud ratchet, ## Façade sinks, and ## Soft fail-loud smells: no state field, export, ledger row, UI, generated tree, exception, or detector change — not touched
- Named governing sections cover the edit surface: ## No shims, ## Release discipline, ## Prose names no host, ## No completeness claims, ## Scoped refactor (CURSOR_PACKAGED_PEER.md:10), and ## Single point of definition item (1) (CURSOR_PACKAGED_PEER.md:77) — unstated_mandates is empty

## sweeper

### Claim verdicts

#### C23 — SURVIVED
- evidence: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:124, docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:141, docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:110, config/architecture/ARCHITECTURE.md:186, plugins/arch-compliance/python/acf/cli_allow.py:96`
- reasoning: Decision 1 co-locates an unhooked manifest and ships no plugins/arch-compliance/hooks.json. Decision 5 already runs the cross-harness set (acf-setup, acf-mandate, acf-approve, acf-check-diff, AGENTS.md) and leaves vendor lifecycle hooks rejected at option C. Two packaged manifests already exist. Cursor is a third installable manifest on that channel. Approval stays the two channels at ARCHITECTURE.md:186-193; cli_allow.py:96 still requires the typed prefix outside CLAUDE_CODE_CHILD_SESSION. This spec adds no hook event and no third approval channel.

#### C24 — SURVIVED
- evidence: `plugins/arch-compliance/.claude-plugin/plugin.json:2, plugins/arch-compliance/.antigravity-plugin/plugin.json:3, .claude-plugin/marketplace.json:9, docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:118`
- reasoning: The nearest manifest shape is the pair inside plugins/arch-compliance. A glob of plugin.json, marketplace.json, and .cursor-plugin found those two manifests, no .cursor-plugin directory, and only .claude-plugin/marketplace.json. GENERIC_HARNESS approach 3 already rejected a repo-root manifest. Placing .cursor-plugin/plugin.json beside the two existing manifests, with no root .cursor-plugin/marketplace.json, extends that layout.

#### C25 — SURVIVED
- evidence: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:397, plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:17, plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:200`
- reasoning: Follow-up 1 at line 397 is one item with three clauses: Antigravity agents/*.md, an asynchronous subagent adapter, and PowerShell-compatible steps for post-merge-housekeeping. The twins are that third clause. The skill is still one checklist: line 17 already says to run the shell branch that matches the host, and step 2.5 already has a PowerShell spelling beside a POSIX spelling of the same step. The agents and the adapter stay in the follow-up. No second housekeeping procedure was found.

#### C26 — SURVIVED
- evidence: `scripts/check_installed_skills.py:7, scripts/check_installed_skills.py:44, config/architecture/ARCHITECTURE.md:308, config/architecture/ARCHITECTURE.md:319`
- reasoning: The module docstring names Claude Code and Antigravity and points at Release discipline. main() accepts one path and compares bytes; a read of the module found no harness-name branch. Release discipline already resolves INSTALL_PATH in per-harness bullets and byte-checks that path. The only skip on the page is the self-comparison when the registered path is the clone itself. A Cursor bullet that calls the same script, and skips it only when the session's plugin files are the checkout's plugins/arch-compliance, extends those sentences. A copied install directory is not that skip.

#### C27 — SURVIVED
- evidence: `plugins/arch-compliance/tests/test_antigravity_plugin.py:10, plugins/arch-compliance/tests/test_antigravity_plugin.py:57, config/architecture/ARCHITECTURE.md:331, pyproject.toml:3`
- reasoning: test_manifest_version_and_metadata_parity is the only parity test. It loads pyproject.toml, the Claude manifest, and the Antigravity manifest and asserts the three versions equal, with no version literal. A search of test_*.py for plugin.json and of the tree for 0.3.7 found 0.3.7 only in this spec, and found no second parity module. ARCHITECTURE.md:330-331 already names this test as the pin. Extending that same assertion to the Cursor manifest keeps one owner and still does not embed 0.3.7. The current function reads three version files; the fourth file is that assertion extended, not a new test.

#### C28 — SURVIVED
- evidence: `plugins/arch-compliance/skills/acf-setup/SKILL.md:223, plugins/arch-compliance/skills/acf-approve/SKILL.md:23, README.md:22, docs/guides/SUPERPOWERS_COMPLEMENT.md:14, docs/guides/SUPERPOWERS_COMPLEMENT.md:88`
- reasoning: acf-setup's hookless paragraph already says no Antigravity hooks are shipped and approval runs in the user's terminal. acf-approve:23 is the existing bullet that says do not run acf-allow and print the command for the user's terminal. README already has ## Install (Antigravity) at line 22, before ## Install (Generic Agent-Skills harness). SUPERPOWERS_COMPLEMENT's install list already has an Antigravity bullet, and the approval paragraph is the later prose at line 88, not that list. Naming Cursor on those sentences, adding ## Install (Cursor) after Install (Antigravity), and adding one load-then-/acf-setup bullet extends those sites. The new guide bullet does not restate line 88.

#### C29 — REFUTED
- evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:252`
- reasoning: Re-searched post-merge-housekeeping/SKILL.md and reference.md for bash fences and for $(, &&, ||, [ -z, sed, awk, grep -q, and 2>/dev/null. The five cited ranges are exactly the bash-syntax fences: :91-97, :104-109, :147-149, :235, and :251. Plain git fences at :69 and :285 have none of those forms. :132 is gh run list --branch "$default_branch" and can stay one fence. :252 is the body of the :251 fence and is checkout && pull, so that fence is one of the five that gain a PowerShell twin and does not stay single. Only the :91-97 block assigns $default_branch; the :251 twin uses it. Step 2.5 at :200 is already PowerShell and is not in the five. The site list is complete; the claim that both :132 and :252 stay single is false for :252.

### Unanchored findings


### Looked for but did not find

- a second housekeeping procedure: searched post-merge-housekeeping for a second checklist, ```bash, and ```powershell; only SKILL.md plus reference.md tables, and one existing PowerShell branch at SKILL.md:200
- a second manifest-parity test or an embedded 0.3.7: searched test_*.py for plugin.json and the tree for 0.3.7; only test_antigravity_plugin.py loads the version files, and 0.3.7 appears only in the spec
- a root .cursor-plugin/marketplace.json, plugins/arch-compliance/hooks.json, and plugins/arch-compliance/plugin.json: glob of marketplace.json, hooks*.json, plugin.json, and .cursor-plugin
- a harness-name branch in the byte check: read scripts/check_installed_skills.py for Cursor, Antigravity, and argv handling; one path argument and no harness resolver
- a sixth bash-syntax fence that PowerShell cannot run: searched the housekeeping skill for $(, &&, sed, awk, grep -q, and [ -z; the five cited fences cover them
- a third approval channel: searched ARCHITECTURE.md for approval channel and read cli_allow.py _read_confirmation; two channels, and this spec edits neither

### Relationships

- PARTIAL_OVERLAP: `plugins/arch-compliance/.cursor-plugin/plugin.json identity fields` — responsibility `declare shared plugin identity fields` — existing `plugins/arch-compliance/.claude-plugin/plugin.json:2`
  - resolution: The parity assertion in plugins/arch-compliance/tests/test_antigravity_plugin.py is the common abstraction. Shared name, author, homepage, repository, license, and version collapse into that one comparison, extended to the Cursor manifest and to pyproject.toml for version. The Cursor hooks value stays out of the shared field set, as do the Antigravity schema and the Antigravity description, which already differs from the Claude description.
- SUBSUMED: `PowerShell spelling fences in post-merge-housekeeping` — responsibility `spell one housekeeping step for the host shell` — existing `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:200`
  - resolution: The container is the existing rule at plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:17: a step with two shell spellings runs the one that matches the host. The five new fences collapse into that rule beside the bash fences. They do not become a second checklist, and the step 2.5 PowerShell query stays the existing instance of the same rule.
- ADJACENT: `Cursor manifest hooks value` — responsibility `register harness hook events` — existing `plugins/arch-compliance/hooks/hooks.json:4`
  - resolution: No shared abstraction. plugins/arch-compliance/hooks/hooks.json keeps PreToolUse, SubagentStart, and PostToolUse. The Cursor hooks value stays an empty event map, or a file whose event map is empty, so Cursor does not folder-discover the Claude file.
  - non-merge: Claude's hooks.json registers the approval prompt and the constraint and diff-gate hooks. The Cursor value registers no event and exists so folder discovery does not load that file. One file cannot both keep Claude's events and be the empty map Cursor needs. GENERIC_HARNESS option C already rejected vendor lifecycle hooks on the unhooked channel.
- PARTIAL_OVERLAP: `README.md ## Install (Cursor)` — responsibility `tell the user to load plugins/arch-compliance and run /acf-setup` — existing `docs/guides/SUPERPOWERS_COMPLEMENT.md:14`
  - resolution: One Cursor install-act sentence, load plugins/arch-compliance then run /acf-setup, owned by the install list in docs/guides/SUPERPOWERS_COMPLEMENT.md. README's new section keeps pip install and the typed terminal-approval sentence and points at that list for the load act. The approval paragraph at docs/guides/SUPERPOWERS_COMPLEMENT.md:88 stays the approval text and is not copied into the bullet.
- ADJACENT: `Cursor INSTALL_PATH bullet in Release discipline` — responsibility `resolve the installed plugin directory and byte-check it` — existing `scripts/check_installed_skills.py:44`
  - resolution: No merge. The Cursor bullet stays an INSTALL_PATH sentence in config/architecture/ARCHITECTURE.md ## Release discipline, next to the Claude and Antigravity bullets. scripts/check_installed_skills.py stays path-in and result-out and does not gain a harness name.
  - non-merge: The doctrine bullets are the only resolver of INSTALL_PATH. The script compares the path it is given with the clone and returns. Teaching it the name Cursor would add a second resolver beside those bullets. The self-comparison skip stays the one already written for the registered clone itself.

### Two-owner counts

- declare plugin version: 4
- declare plugin name, author, homepage, repository, and license: 3
- declare plugin description: 3
- declare displayName: 2
- spell one housekeeping step for the host shell: 2
- state load plugins/arch-compliance then run /acf-setup for Cursor: 2

### Document conflicts

- `config/architecture/ARCHITECTURE.md:369` (restates): plugin manifest metadata (name, version, description, author, homepage, repository, license) across plugins/arch-compliance/.claude-plugin/plugin.json and plugins/arch-compliance/.antigravity-plugin/plugin.json, plus version in pyproject.toml (separate external loaders; pinned by file-to-file parity in plugins/arch-compliance/tests/test_antigravity_plugin.py)

## hardening

### Claim verdicts

#### C30 — SURVIVED
- evidence: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:110 rejects option C, an Antigravity PreToolUse/PostToolUse hooks file at plugins/arch-compliance/hooks.json. plugins/arch-compliance/hooks/hooks.json:4 is the Claude PreToolUse registration. plugins/arch-compliance/tests/test_antigravity_plugin.py:47 asserts the plugin-root hooks.json is absent. plugins/arch-compliance/python/acf/cli_allow.py:101 writes an approval only after the confirmation at plugins/arch-compliance/python/acf/cli_allow.py:96.`
- reasoning: Option C at the cited row is an event-bearing Antigravity hooks.json that enables prompt-based approval, and it stays rejected. The shipped Cursor value in both probe outcomes is an empty event map: the inline object { "hooks": {} }, or that same object in hooks-cursor.json. That map has none of the PreToolUse, SubagentStart, or PostToolUse keys at hooks/hooks.json:4-40. The plugin-root hooks.json option C would have added is absent and already asserted absent. cli_allow.py stays the approval writer; write_approval on the approve path is still line 101, behind the typed confirmation. The spec adds no second writer and no event that calls it. Folder discovery of hooks/hooks.json is what the empty map is for; item 1 of the probe is what confirms the loader honors it, and a miss stops in C31 rather than registering those events.

#### C31 — SURVIVED
- evidence: `plugins/arch-compliance/hooks/hooks.json:4 is the event list folder discovery would register. plugins/arch-compliance/python/acf/cli_allow.py:96 is the confirmation a failed item must not weaken. config/architecture/ARCHITECTURE.md:306 is the install-path byte-check the doctrine sentence extends. The hooks directory already holds hooks.json, so hooks-cursor.json can be added beside it.`
- reasoning: If the inline object does not keep hooks/hooks.json out of Cursor's registration, the spec replaces the manifest field with ./hooks/hooks-cursor.json and writes that file as the same { "hooks": {} } object, then re-runs the probe and ships only the shape that passed. The file is the documented path form of the same empty map, not a populated event list and not option C. A later failed item stops the change: the manifest is not given Claude events, cli_allow.py:96-101 is not edited to accept empty stdin, and the doctrine bullet is not rewritten to a path the probe did not record. The hooks directory exists, so the fallback file has a place to land.

#### C32 — SURVIVED
- evidence: `plugins/arch-compliance/tests/test_adr_skill_invariants.py:60 asserts each skills/*/SKILL.md body is under 24000 CRLF bytes. plugins/arch-compliance/tests/test_adr_skill_invariants.py:84 walks every markdown file under the housekeeping skill, including reference.md. plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:436 is ## When NOT to use. plugins/arch-compliance/tests/test_adr_skill_prose.py:21 already scans housekeeping reference.md.`
- reasoning: The body measurement reads only SKILL.md, normalizes newlines to CRLF, and fails at 24000 or more. The backslash ban is the next test, at lines 84-87, and its rglob covers reference.md, so a fence that moves is still banned from containing a backslash. The five PowerShell samples contain none. ## When NOT to use is in SKILL.md at line 436, and the spec keeps it there. reference.md is already in the prose scan, so a moved fence stays inside that scan. The current housekeeping body is 23051 CRLF bytes, which is why the move is the realistic overflow path; the test still refuses the oversized body until the fences leave SKILL.md.

#### C33 — SURVIVED
- evidence: `plugins/arch-compliance/tests/test_antigravity_plugin.py:53 loads pyproject.toml, the Claude manifest, and the Antigravity manifest. plugins/arch-compliance/tests/test_antigravity_plugin.py:57 compares those version fields and embeds no version literal. plugins/arch-compliance/tests/test_antigravity_plugin.py:47 asserts plugin-root hooks.json and plugin.json are absent. plugins/arch-compliance/hooks/hooks.json:1 is present. pyproject.toml:3 and plugins/arch-compliance/.claude-plugin/plugin.json:3 are both 0.3.6.`
- reasoning: The parity test already fails loud by reading version fields and comparing them, with no embedded 0.3.7. Adding the Cursor manifest is the same load-and-compare, a fourth file beside the three it reads now. Either hooks shape is a JSON equality: the object { "hooks": {} } with no version key, or the string ./hooks/hooks-cursor.json whose parsed file is that object. Plugin-root hooks.json and plugin.json are already asserted absent. hooks/hooks.json is on disk, so a presence assert has a file to read. The Claude hooks file itself has no version key, which is the same shape the Cursor object is required to keep.

#### C34 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_allow.py:80 returns 0 when approval_rows is empty, before stdin. plugins/arch-compliance/python/acf/approval.py:124 builds that list from tier-1 host rows. plugins/arch-compliance/python/acf/registry.py:99 requires an active host row to declare a tier-1 site. plugins/arch-compliance/python/acf/cli_allow.py:40 treats an empty readline as a mismatch, and plugins/arch-compliance/python/acf/cli_allow.py:100 returns 1 before write_approval at plugins/arch-compliance/python/acf/cli_allow.py:101. plugins/arch-compliance/tests/test_cli_allow.py:235 pins empty stdin to exit 1 with the store unchanged. plugins/arch-compliance/tests/test_cli_allow.py:89 pins no host rows to exit 0.`
- reasoning: With at least one active host row, approval_rows is non-empty: an active ast or guard host row must declare a tier-1 site, and approval_rows is those tier-1 host rows. Outside CLAUDE_CODE_CHILD_SESSION == "1", main prints the rows, flushes stdout, writes the prompt to stderr, and readline on empty stdin is the empty string, which fails the prefix check. main then returns 1 at line 100 and does not reach write_approval. A repository whose approval_rows list is empty prints the no-rows line and returns 0 at lines 78-80, before _read_confirmation, so that run never reaches the prompt and does not satisfy item 3. The no-rows test uses an llm row and expects exit 0; the empty-stdin test uses a host row and expects exit 1 with the store unchanged.

#### C35 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:319 skips check_installed_skills.py as a self-comparison in the registered clone. config/architecture/ARCHITECTURE.md:306 byte-checks the installed gate skills, post-merge-housekeeping, and architecture-review through that script. scripts/check_installed_skills.py:44 accepts one install path and names no harness. scripts/check_installed_skills.py:32 compares those four skill trees under the path it is given.`
- reasoning: Section 5 fills the new bullet from probe item 2 and selects the hooks container from item 1. The bullet has a place to land: Release discipline already lists a per-harness install path and runs check_installed_skills.py on it. The script stays path-in and result-out; it does not resolve a harness or skip itself. The skip at lines 319-320 is the doctrinal self-comparison, used when the session's plugin files are the checkout's plugins/arch-compliance. A recorded copy is a normal path argument, and the script byte-compares the four skill trees there. The hooks shape is independent of that path: item 1 chooses the inline empty map or hooks-cursor.json, and a failed item does not rewrite the bullet to a directory the probe did not record.

#### C36 — SURVIVED
- evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:91 opens the default-branch fence through the commands that use command substitution, sed, awk, and the empty test. plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:108 has grep -q and &&. plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:148 assigns head from gh. plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:235 is git worktree prune && git worktree list. plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:132 expands $default_branch in gh run list. plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:252 expands it on checkout. plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:99 stops when that name is still empty.`
- reasoning: The five sites are the fences the spec names. Lines 91-97 resolve the default branch with $(...), sed, awk, and [ -z ]. Lines 104-109 hold the content-presence commands, including grep -q and && at line 108. Lines 147-149 hold head=$(gh ...). Line 235 is the prune && list command. Line 251 opens the checkout fence whose command at line 252 is checkout && pull. The step-1 PowerShell block assigns $default_branch, which is the name already expanded by the double-quoted $default_branch at line 132 and line 252. Line 99 is the existing stop: if that name is still empty, ask the user and do not guess main. The later single-fence gh line and the checkout both consume the variable the step-1 block sets.

### Unanchored findings

- **advisory**: The housekeeping SKILL.md body is already 23051 CRLF bytes, 949 under the 24000 limit, so the five PowerShell twins are the write that crosses it and the reference.md move is the path that will ship.
  - evidence: `plugins/arch-compliance/tests/test_adr_skill_invariants.py:60 refuses a SKILL.md body of 24000 or more CRLF bytes. plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:91 is the first fence the twins are added under; that file's body is 23051 CRLF bytes.`

### Looked for but did not find

- a second approval writer or an edit to cli_allow.py: write_approval on the approve path is still plugins/arch-compliance/python/acf/cli_allow.py:101, after the confirmation at line 96
- option C's plugin-root hooks.json and a root marketplace manifest: plugins/arch-compliance/hooks.json, plugins/arch-compliance/plugin.json, and .cursor-plugin/marketplace.json are absent; test_antigravity_plugin.py:47 already asserts the first two
- a version literal 0.3.7 or a version key inside the Claude hooks object: test_antigravity_plugin.py:57 compares loaded versions, and hooks/hooks.json has description and hooks only
- a backslash in the specified PowerShell fences, and a second housekeeping procedure that deletes the bash fences at SKILL.md:91, :108, :148, :235, and :252
- a harness-name branch inside check_installed_skills.py: main takes one path at scripts/check_installed_skills.py:44 and compares the four skill trees at line 32
- a normalizer that rewrites bash output or strips Claude events after Cursor has loaded them: the empty map is the registration, and a failed probe stops rather than shipping a populated event list

### Mechanism traces

- **empty Cursor hooks event map**
  - invalid state: Cursor's registered hook config for this plugin contains PreToolUse, SubagentStart, or PostToolUse from hooks/hooks.json
  - producer: `plugins/arch-compliance/hooks/hooks.json:4`
  - rung 1 (highest applicable 1); repairs=False
  - hardening rejected because: Claude's PreToolUse, SubagentStart, and PostToolUse hooks stay Claude's. hooks/hooks.json stays present so the Claude registration is not deleted to satisfy Cursor discovery. This spec adds no approval channel.
  - spec citation: `docs/design/CURSOR_PACKAGED_PEER.md:61`
- **hooks-cursor.json probe fallback**
  - invalid state: with the manifest hooks field set to the inline object { "hooks": {} }, the plugin's registered hook config still includes hooks/hooks.json
  - producer: `plugins/arch-compliance/hooks/hooks.json:4`
  - rung 1 (highest applicable 1); repairs=False
  - hardening rejected because: If the probe shows Cursor still registers hooks/hooks.json, replace the inline value with ./hooks/hooks-cursor.json whose file is { "hooks": {} }, re-run the probe, and ship only the passing shape. A failed item stops the change and does not soften the manifest, the confirmation, or the doctrine sentence.
  - spec citation: `docs/design/CURSOR_PACKAGED_PEER.md:65`
- **probe fail-stop**
  - invalid state: acf-allow with empty stdin returns without printing the confirmation prompt, or reaches write_approval
  - producer: `plugins/arch-compliance/python/acf/cli_allow.py:63`
  - rung 3 (highest applicable 1); repairs=False
  - hardening rejected because: cli_allow.py is unchanged. This spec adds no approval channel. The wider unhooked residual stands: an agent allowed to pipe stdin, prefix CLAUDE_CODE_CHILD_SESSION=1, or write the approvals file can still approve, and this spec does not add a hook to narrow that residual. A failed item stops the change and does not soften the confirmation.
  - spec citation: `docs/design/CURSOR_PACKAGED_PEER.md:162`
- **SKILL.md body-limit fence move**
  - invalid state: plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md body encodes to 24000 or more CRLF bytes
  - producer: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:91`
  - rung 5 (highest applicable 2); repairs=True
  - hardening rejected because: A PowerShell fence is added directly under the bash fence. If adding the twins reaches that limit, move the PowerShell fences to reference.md and leave a pointer in each step. ## When NOT to use stays in SKILL.md.
  - spec citation: `docs/design/CURSOR_PACKAGED_PEER.md:126`
- **manifest parity test**
  - invalid state: version differs across pyproject.toml and the three plugin.json files, or Cursor hooks is neither { "hooks": {} } nor ./hooks/hooks-cursor.json whose file is that object with no version key, or plugin-root hooks.json or plugin.json exists, or hooks/hooks.json is absent
  - producer: `plugins/arch-compliance/.claude-plugin/plugin.json:3`
  - rung 3 (highest applicable 2); repairs=False
  - hardening rejected because: Separate external loaders each read their own manifest. The spec keeps file-to-file parity in plugins/arch-compliance/tests/test_antigravity_plugin.py and adds the Cursor manifest to that pin rather than collapsing the copies to one file.
  - spec citation: `docs/design/CURSOR_PACKAGED_PEER.md:146`

## Claims

- **C1** [premise] [load-bearing]: Option C in GENERIC_HARNESS, vendor lifecycle hooks, is rejected at line 110.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:110`
- **C2** [premise] [load-bearing]: cli_allow.py writes an approval without reading stdin when CLAUDE_CODE_CHILD_SESSION == "1", and otherwise requires a typed confirmation.
  - spec citation: `plugins/arch-compliance/python/acf/cli_allow.py`
- **C3** [premise] [load-bearing]: A repository with no active host detector rows makes cli_allow exit 0 before reading stdin at cli_allow.py:78-80.
  - spec citation: `plugins/arch-compliance/python/acf/cli_allow.py:78-80`
- **C4** [premise]: The spec does not claim a Cursor process is outside CLAUDE_CODE_CHILD_SESSION. When the variable is not "1", cli_allow.py:96-100 requires the typed prefix, and this repository does not record whether a Cursor process sets the variable.
  - spec citation: `plugins/arch-compliance/python/acf/cli_allow.py:96-100`
- **C5** [premise] [load-bearing]: Deferral: the wider unhooked residual in GENERIC_HARNESS section 4 stands, and this spec adds no hook to narrow it.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md`
- **C6** [premise] [load-bearing]: hooks/hooks.json, approval_prompt.py, posttooluse_gate.py, and inject_constraints.py are not edited.
  - spec citation: `plugins/arch-compliance/hooks/hooks.json`
- **C7** [premise] [load-bearing]: SKILL.md:252 uses bash && so a non-zero checkout skips the pull and does not exit the shell.
  - spec citation: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:252`
- **C8** [premise] [load-bearing]: The branch-guard at SKILL.md:257 returns to step 0. The PowerShell block does not add that return.
  - spec citation: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:257`
- **C9** [premise] [load-bearing]: Step 2.5 already has a PowerShell process query at SKILL.md:198-204 and is not duplicated.
  - spec citation: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:198-204`
- **C10** [premise] [load-bearing]: The backslash ban is test_adr_skill_invariants.py:84-87 and reads every markdown file under the housekeeping skill. The 24000 limit is a different test at line 60 and measures SKILL.md only.
  - spec citation: `plugins/arch-compliance/tests/test_adr_skill_invariants.py:84-87`
- **C11** [premise] [load-bearing]: check_installed_skills.py stays path-in. Its docstring at line 7 names Claude Code and Antigravity only.
  - spec citation: `scripts/check_installed_skills.py:7`
- **C12** [premise] [load-bearing]: Root AGENTS.md is not edited because its hookless bullets already cover a Cursor session.
  - spec citation: `AGENTS.md`
- **C13** [premise]: On the drafting machine, superpowers is a real directory at /<home>/.cursor/plugins/local/superpowers, not a symlink. A different probe directory stops the change.
  - spec citation: `None`
- **C14** [premise]: The version is 0.3.6 in pyproject.toml and the two current manifests. The parity test does not embed 0.3.7.
  - spec citation: `pyproject.toml`
- **C15** [premise] [load-bearing]: Whether a Cursor subagent call returns a payload is not a fact in this repository, and the design does not use it. The three review skills stay.
  - spec citation: `None`
- **C16** [premise] [load-bearing]: The Cursor plugins page shows a hook file as a top-level hooks object keyed by event name, with no version key. A specified manifest field replaces folder discovery. The spec ships { "hooks": {} }.
  - spec citation: `/cursor.com/docs/reference/plugins`
- **C17** [deletion] [load-bearing]: This design deletes nothing. hooks/hooks.json stays. cli_allow.py is unchanged.
  - spec citation: `plugins/arch-compliance/hooks/hooks.json`
- **C18** [mandate] [load-bearing]: ## No shims governs. The design adds no shim and no second approval implementation.
  - spec citation: `config/architecture/ARCHITECTURE.md`
- **C19** [mandate] [load-bearing]: The Cursor install directory is byte-checked. The skip is only the self-comparison when the session's files are the checkout's plugins/arch-compliance.
  - spec citation: `config/architecture/ARCHITECTURE.md:306-308`
- **C20** [mandate] [load-bearing]: ## Prose names no host governs. The PowerShell twins and the Cursor sentences do not name a host repository, path, or section.
  - spec citation: `config/architecture/ARCHITECTURE.md`
- **C21** [mandate] [load-bearing]: ## No completeness claims governs. The five sites and the unedited files are tied to cited lines.
  - spec citation: `config/architecture/ARCHITECTURE.md`
- **C22** [mandate] [load-bearing]: ## Scoped refactor governs. The change does not expand into cli_allow.py, the approval store, or the review skills' dispatch text.
  - spec citation: `config/architecture/ARCHITECTURE.md`
- **C37** [mandate] [load-bearing]: Single point of definition item (1) gains the Cursor manifest in the recorded list and keeps the test_antigravity_plugin.py pin.
  - spec citation: `config/architecture/ARCHITECTURE.md:367-373`
- **C23** [shape_fit] [load-bearing]: Cursor is a third peer on the unhooked channel. This spec adds no approval channel.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md`
- **C24** [shape_fit] [load-bearing]: The Cursor manifest sits beside the other two. There is no root marketplace manifest.
  - spec citation: `plugins/arch-compliance/.claude-plugin/plugin.json`
- **C25** [shape_fit] [load-bearing]: The PowerShell twins are the spelling slice of follow-up 1. Housekeeping keeps one procedure.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:397`
- **C26** [shape_fit] [load-bearing]: check_installed_skills.py does not learn a harness name. The Cursor bullet byte-checks its path except for the existing self-comparison.
  - spec citation: `scripts/check_installed_skills.py:7`
- **C27** [shape_fit] [load-bearing]: Parity stays in test_antigravity_plugin.py and does not embed 0.3.7.
  - spec citation: `plugins/arch-compliance/tests/test_antigravity_plugin.py`
- **C28** [shape_fit] [load-bearing]: acf-setup and acf-approve gain the name Cursor on existing sentences. README gains Install (Cursor). The guide gains one bullet.
  - spec citation: `plugins/arch-compliance/skills/acf-setup/SKILL.md:221-223`
- **C29** [sweep] [load-bearing]: PowerShell fences are added at five bash-syntax sites. They set $default_branch, the name lines 132 and 252 already expand, so those two fences stay single. Step 2.5 is not duplicated.
  - spec citation: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:132`
- **C30** [mechanism_justification] [load-bearing]: The shipped hooks value is { "hooks": {} }. It is not option C and not a new approval channel.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:110`
- **C31** [mechanism_justification] [load-bearing]: If the inline value does not stop discovery, the fallback file is the same empty object. A failed item stops the change.
  - spec citation: `plugins/arch-compliance/hooks/hooks.json`
- **C32** [mechanism_justification] [load-bearing]: If the twins reach the 24000-byte SKILL.md limit, the fences move to reference.md. The backslash ban is the test at lines 84-87.
  - spec citation: `plugins/arch-compliance/tests/test_adr_skill_invariants.py:60`
- **C33** [implementability] [load-bearing]: The parity test can accept either empty hooks object, with no version key, and reads four version files without embedding 0.3.7.
  - spec citation: `plugins/arch-compliance/tests/test_antigravity_plugin.py`
- **C34** [implementability] [load-bearing]: Probe item 3 matches current cli_allow, including the no-host-rows exit before stdin.
  - spec citation: `plugins/arch-compliance/python/acf/cli_allow.py:78-80`
- **C35** [implementability] [load-bearing]: The doctrine bullet byte-checks the recorded directory. The skip is only the self-comparison.
  - spec citation: `config/architecture/ARCHITECTURE.md:319-320`
- **C36** [implementability] [load-bearing]: The five sites exist. PowerShell sets $default_branch. An empty value is the stop at line 99.
  - spec citation: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:132`
