# Adversarial design review — full detail

Spec: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md` @ `2ded815f1aedd3d27aa02d0aa883824a9345a5fe`
Kinds: defect, feature
Outcome: **BLOCKED**
Claims: 66 · Reviewers: 4 · Converged: 11

## Blocking reasons

- load-bearing claim C6 (premise) is UNPROVEN: The recorded values are as stated, but the script tells the operator to redirect stdout to antigravity_probe.out. It computes invoking_process.stdout_tty in that same redirected process, and the .out begins with a BOM, as PowerShell redirection leaves. So the App's stdout_tty:false is a product of the redirection and does not show what the App gives agent commands. stderr may be affected the same way. Only stdin is informative for the App. The headless child record is not redirected. I could not re-derive the App stdout fact.
- load-bearing claim C7 (premise) is UNPROVEN: The evidence covers one App process (confounded, see C6) and one `agy -p` run. No recording covers the interactive CLI TUI, the IDE, the IDE extensions, or run_command with RunPersistent/RequestedTerminalID. The hooks page documents persistent terminals and interactive input, and the changelog names persistent terminal commands. Whether those attach a pty is not established. Separately, on Windows Python reports the NUL device as a TTY (measured: stdin=DEVNULL, stdout=DEVNULL gives (True, True)), so non-TTY cannot be assumed for any surface that connects NUL.
- load-bearing claim C8 (premise) is REFUTED: Gemini CLI, which the claim names, runs shell tool commands under node-pty when tools.shell.enableInteractiveShell is true, and that setting defaults to true (configuration.md:1807-1811). An ordinary agent-run acf-allow there has stdin and stdout on a pseudo-terminal, so _interactive_terminal() returns True and the approval is written. No pty allocation by a determined agent is needed.
- load-bearing claim C9 (premise) is REFUTED: The probe never reads CLAUDE_CODE_CHILD_SESSION; both records hold only ANTIGRAVITY_* plus TTY flags. The cited lines therefore do not show it unset. The variable is an ordinary inherited environment variable: Claude's env-vars page documents inheritance into screen sessions and background launchers. agy or another harness started from a Claude Code Bash call therefore carries '1' without approval_prompt.py, and --fingerprint/--revoke then skips the terminal check. Claude Code also sets it when the plugin is not installed, disabled or hooks are off, while acf-allow stays on PATH through the separate pip install (acf-setup/SKILL.md:75). So the first branch is reached without the hook.
- load-bearing claim C12 (premise) is REFUTED: The actions are possible, but they do not match the accepted residual. That residual is limited to a script importing write_approval, a command string built at run time, and a tool the hook does not match, with :151 saying 'the naive path prompt[s]'. A plain file-tool edit of approvals.json, or a shell redirect naming it, prompts in Claude Code. On unhooked harnesses with Turbo or a write grant it does not prompt at all. That is a naive path and a wider residual than the accepted one.
- load-bearing claim C13 (premise) is REFUTED: Traced. Line numbers come from the selected diff (HEAD, index or worktree), but the text scanned is always the working-tree file. (a) Stage a bare except at line 5, then insert 3 unstaged lines above it: staged scope is {5}, worktree scope is {1-3}, and the violation sits at line 8, so all three commands miss it. (b) Commit a violation at line 5, then insert staged lines above: base {5}, staged {1-3}, the violation is at 8, missed. (c) Stage or commit a violation and remove it, or delete the file, only in the worktree: text is clean or tree.file is None, so it is skipped though it is still in the index or HEAD. (d) 'Inspecting' untracked files instead of staging runs no detector. The skill records related gaps for pre-push (acf-setup/SKILL.md:266-267). Neither the spec nor its AGENTS.md text does, and the second and third commands do not close them.
- load-bearing claim C17 (premise) is REFUTED: Not read twice (:438) and the older-build use of the import hold. 'No external-import prompt' is false as stated. An import in a project memory file is external when it resolves outside the working directory. A session started in a subdirectory loads the parent CLAUDE.md, whose @AGENTS.md resolves outside that directory, so the approval dialog applies. A decline there disables the import permanently and drops the session rules. The lines the spec quotes (:361, :394) say nothing about prompts.
- load-bearing claim C18 (premise) is REFUTED: The gate requires each payload to be the return value of the dispatch call, and no payload read until all four return. On Antigravity subagents run asynchronously, send the parent a result message, can message peers and can read each other's transcripts. The mapping documents none of this for payload collection or blindness. architecture-review:185 requires each auditor's model set to auditor_model and an allowlist of Read/Grep/Glob only, while the spec's §4 puts those auditors under 'self', a full tool clone, because they 'execute read-only git or python probes'. That contradicts the skill. The skill text is therefore not executable unchanged under the documented mapping.
- load-bearing claim C19 (premise) is REFUTED: The cited subagents page states no invoke_subagent/define_subagent parameters. hooks.md gives invoke_subagent a Subagents array of Prompt, Role, TypeName and Workspace, with no Model. It gives define_subagent snake_case name, description, system_prompt and enable_* arguments. The documented model tiers are inherit, flash and pro; flash_lite does not appear in the subagents page or in my changelog search. The page says 'research' is optimized for codebase research, never that it is read-only or has no shell. Only the 'self' clone statement is supported.
- load-bearing claim C21 (premise) is UNPROVEN: The probe never ran a command inside a sandbox: the drive-letter variant failed with EOF and the other two with a configuration error. Python 3.13 Path.is_file ignores only ENOENT, ENOTDIR, EBADF and ELOOP-type errors and re-raises PermissionError. A hidden file that answers access-denied (a Windows AppContainer) would be an uncaught traceback, not MISSING. If acf or the git common directory is hidden, the import or repo_key fails first. The doc's CLI section says the sandbox is off in CLI default mode unless enabled, and the 'except that on Windows' sentence quoted for Default/Auto is in the previous-settings and CLI sections, not the App preset section.
- load-bearing claim C24 (root_cause) is REFUTED: The five are not the set that blocks use. Other Claude-shaped surfaces are neither changed nor documented. These are the gate's 'payload is the return value of the dispatch call' and blindness contract against asynchronous message-passing subagents, and the required per-dispatch auditor_model with a tool allowlist. Conversely, the probe shows acf-check-diff already detecting a violation under agy, and gaps 3 and 5 do not prevent installing or running.
- load-bearing claim C26 (deletion) is REFUTED: Git for Windows defaults to MinTTY, which its FAQ says does not present itself as a console to native applications; native Windows Python then sees pipes and isatty() is False. This machine's install option is MinTTY. A person typing acf-allow in Git Bash, today a supported 'own terminal' per the skill, would be refused with a message telling them to use their own interactive terminal. The spec does not mention winpty or another shell. I found no scripted or CI caller.
- load-bearing claim C28 (mandate) is REFUTED: The mandate asks for exactly one canonical implementation of an operation or decision procedure, and lists its exceptions as 'Current breaches, recorded not hidden', each with a reason. (1) The two files are not disjoint. Plugin rule item 1 says to read config/architecture/ARCHITECTURE.md and mandates.yml before substantive work. The text moved from CLAUDE.md:3-4 into this repository's AGENTS.md says the same ('read both before substantive work'), and the /acf-setup template for <host>/AGENTS.md also carries the pointer to the same two files. The 'strictly disjoint' / 'restates no host rule' statement is therefore false. (2) The recorded-copy list is short. The harness-to-<INSTALL_PATH> mapping is put in three places: AGENTS.md (§5.2 item 2), the check_installed_skills.py docstring, and doctrine ## Release discipline (§5.5). The cleared self-hosting spec had CLAUDE.md carry the command and point to the rule. The pre-completion acf-check-diff sequence is also written into both the root AGENTS.md and the /acf-setup template. The new Single-point-of-definition text records only the version literal and the override sentence.
- load-bearing claim C29 (mandate) is REFUTED: Compared with the code and hook, the replacement text is not accurate. (a) It says the hook guards 'file-tool and shell writes to ~/.acf/approvals.json'. The hook substring-matches the command text for acf-allow, acf.cli_allow or approvals.json (approval_prompt.py:29-32, :53-68). The cleared spec says outright that a script importing write_approval, a string built at run time, or an unmatched tool passes it. The new text lists such residuals only for unhooked harnesses, so it overstates the Claude Code guarantee. (b) It equates CLAUDE_CODE_CHILD_SESSION == '1' with the hook being active. The §5.3 branch tests only the environment variable. An unhooked child that inherits it, or a command that prefixes CLAUDE_CODE_CHILD_SESSION=1, skips the TTY check and reaches write_approval with no prompt. The residual list names PTY allocation and direct writes but not this cheaper route. (c) In bypassPermissions mode the hook denies rather than prompts (approval_prompt.py:92-93). (d) The instruction to replace :185-188 with the 'exact' text also deletes 'and files match', 'The PostToolUse hook also needs .acf/enabled', and 'the diff gate refuses', which are still-true trust-boundary rules, and leaves the sentence on :184 cut in half.
- load-bearing claim C35 (mandate) is UNPROVEN: Step 6c asks the user only for the spec and plan directories. origin/<default-branch> is written into the host's verification sequence with no step that asks for it, resolves it, or fails when it is unknown, so 'declared by the user' is not established for it. The step also does not say to look for an existing declaration of those directories (host CLAUDE.md or doctrine, as this repository had) before writing a second one, nor does it record which one owns the value. The same default branch is also filled into the pre-push snippet, so 'not duplicated' is not shown either.
- load-bearing claim C38 (shape_fit) is REFUTED: Compared by responsibility. R1, 'direct the session to ARCHITECTURE.md and mandates.yml': rules/AGENTS.md item 1 (read both before substantive work), <host>/AGENTS.md (§5.4 pointer to both files plus override), CLAUDE.md:3-4 ('read both before substantive work', moved verbatim to root AGENTS.md) and constraints_template.md:20 all hold it. R2, '.acf/enabled decides whether ACF is active': rules/AGENTS.md item 1 repeats the marker decision of posttooluse_gate.py:104-113 and inject_constraints.py. Only item 2 (full read_file) is disjoint. So 'disjoint' is false: this is PARTIAL_OVERLAP. The resolution is for the plugin rule to say only 'when the marker exists, read and follow the repository AGENTS.md', leaving the doctrine pointer to <host>/AGENTS.md, or to record the overlap under Single point of definition.
- load-bearing claim C39 (shape_fit) is REFUTED: Swept runtime strings for how approval happens. After the design, APPROVAL_CHANNEL_TEXT is consumed by two messages (approval.py require_approval and the posttooluse_gate notice). Three further literals still state the channel in their own words: approval_prompt.py:37-40 _DENY_REASON ('needs your answer at a permission prompt ... or run acf-allow in your own terminal'), cli_allow.py:60-62 ('or run acf-allow in a terminal outside Claude Code'), and the new §5.3 refusal ('in your own interactive terminal'). approval_prompt.py is stdlib plus acf.repo by contract, so it cannot import acf.approval (pydantic). The copy may be justified, but the spec neither records it nor pins it. cli_approval_status.py states no channel.
- load-bearing claim C41 (shape_fit) is REFUTED: adr.yml (runs_dir, ledger_path) and the review.yml keys in acf-setup :150-158 carry no spec or plan directory, so no config field is duplicated. But the override contract already assigns the owner: 'Plan location ... | Host architecture + registry win' (SUPERPOWERS_COMPLEMENT.md:32, README.md:24, constraints_template.md:4). Step 6c declares the spec and plan directories in <host>/AGENTS.md instead. A host that followed the contract has them in ARCHITECTURE.md, so it gets a second declaration, and SubagentStart subagents, who receive only the ARCHITECTURE excerpt, are told it owns plan location. Step 6c also writes the gate-required condition and the active-precommit result as snapshots, which drift when the doctrine or registry changes. Resolution: declare the directories in ARCHITECTURE.md and have AGENTS.md point to it, or name AGENTS.md as owner in all three contract statements.
- load-bearing claim C43 (sweep) is REFUTED: The recipes are keyed on literal tokens (CLAUDE_*, plugin.json, 'permission prompt', 'Claude Code') and do not search the behaviours: no `acf-allow`, `own terminal`, `SubagentStart|PostToolUse`, `npm ci` or `acf-check-diff`. Redone by behaviour, sites with no row: acf-approve/SKILL.md:29 (tells the user to approve by bare `acf-allow` in their terminal, while the new step 4 prints --fingerprint) and :22 ('if the prompt is denied', which assumes a prompt); README.md:58-59 (developer check sequence); README.md:81 and :166 (PostToolUse hook presented as a gate on any harness); ARCHITECTURE.md:319-324 (the three TypeScript-install copies, naming /acf-setup step 4, which the design changes to two npm ci locations). acf-mandate:43 and :139, marketplace.json:10, action.yml, SECURITY.md and the profiles need no edit or are covered; no issue templates or CONTRIBUTING file are tracked.
- load-bearing claim C44 (sweep) is REFUTED: Searched docs/design for harness scope, CLAUDE.md, byte check and approval clauses. Unnamed: ARCH_COMPLIANCE_FOR_SUPERPOWERS.md:11 and :13 ('Claude Code marketplace plugin'; target user is a Claude Code terminal-first developer), :28, :169 (host architecture + registry own plan location, versus Step 6c's AGENTS.md); PLUGIN_SELF_HOSTING_AND_DOCTRINE.md:209 and :505 ('CLAUDE.md carries the command and points to the rule'), both outside the named :333-348; :365-366 (the marker's meaning is turning on the hooks, now widened to activating all ACF action); HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md:148 (accepted residual: whoever can run `acf-allow` can approve), which Decision 4 narrows while the header says every other decision stands. The clauses the block does name resolve as quoted.
- load-bearing claim C46 (mechanism_justification) is REFUTED: Executed read-only on this Windows machine (Python 3.13.2): a child with stdin=DEVNULL and stdout=DEVNULL reports (sys.stdin.isatty(), sys.stdout.isatty()) == (True, True); stdin=DEVNULL with piped stdout reports (True, False). On win32, the only platform the probe recorded, NUL is a character device, so isatty on both streams is not evidence of a terminal. An agent command with output sent to NUL (or /dev/null in Git Bash) on a harness that attaches NUL to stdin passes the gate and reaches write_approval at cli_allow.py:90 with no human. This needs no PTY, so it is outside the spec's 'determined agent' residual. The alternatives in the claim (typed confirmation, opening the console device) are weighed nowhere: section 2.1 only compares hook models A/B/C. The producer (an approval written with no human answer) is real; the chosen predicate does not characterise it.
- load-bearing claim C48 (mechanism_justification) is REFUTED: (1) The rule orders the agent to use 'read_file', but Antigravity's documented file-reading tool is 'view_file' (hooks.md 'Supported tools' lists view_file, list_dir, grep_search and others, and has no read_file tool; build-plugins.md and subagents.md allowlists use view_file). 'read_file' is a permission resource (permissions.md action table). (2) The producer is two SKILL.md bodies over 24,000 bytes. Moving about 2 KB and 4.6 KB into supporting files, as the gate skill already does with reviewers/ and claims/, removes the state. That alternative is never weighed: Decision 5's only reason is that the files stay untouched, and a split would not break gate-prose-names-no-host. (3) No test bounds body size, so a third oversized skill is not caught. (4) No recorded run shows an agent re-reading a truncated body; the probe's rule text does not contain this item.
- load-bearing claim C52 (implementability) is REFUTED: The exit code, the counts and the hooks.json warning hold, and the manifest matches. But PROPOSED_RULE (lines 45-51) is a different text from the section 5.1 rule: different heading and no item 2 (the full-skill-read rule that Risk row 3 depends on). The recorded validation therefore does not cover the section 5.1 rule.
- load-bearing claim C54 (implementability) is UNPROVEN: The staging path and skills/ layout are documented (plugins.md list --json path). Byte-identity of an installed copy is stated by no fetched doc and was not probed: the probe runs only 'plugin validate', never 'plugin install'. No arch-compliance install exists under ~/.gemini/config/plugins on this machine to compare. An install mutates, so I did not run one.
- load-bearing claim C55 (implementability) is REFUTED: REPO_ROOT is derived from the script's own location. Run from the registered clone, <entry-path>/arch-compliance resolves to the same files as clone/plugins/arch-compliance, so filecmp compares each file with itself and cannot return 1. The linked-worktree case is meaningful; the registered-clone case is vacuous, and the spec states neither that nor a skip. Also, docs allow an entries path to be the plugin folder itself, for which <entry-path>/arch-compliance is wrong; the spec's own example gives '<main-clone>/plugins/arch-compliance' for the composed path.
- load-bearing claim C56 (implementability) is REFUTED: The replacement fits before resolve_repo (line 67) and leaves the Claude branch's behaviour unchanged. But 'returns 1 in all three modes non-interactively' is false on Windows: a subprocess with NUL stdin and NUL stdout gives isatty() == True for both (executed), so the elif is skipped and write_approval is reached.
- load-bearing claim C64 (implementability) is REFUTED: The drive-prefixed variant also failed: 'Command failed to run: connecting to sandbox server: EOF', child_result null. At most it passed the path-format check. Nothing ran in the sandbox, and the command was only 'echo probe', never acf-check-diff or acf-approval-status. The spec's cited range stops at line 137, before the failing drive-letter variant at 139-148. permissions.md also says Windows drive letters are stripped, which is unreconciled. The mitigation is shown to work by no evidence.
- load-bearing claim C65 (implementability) is REFUTED: I ran both --base origin/main commands under Git Bash on the clean branch: 'No findings.', exit 0 for ci and precommit. But the new bullet is for hookless harnesses, and on win32 the probe drives Antigravity run_command with PowerShell syntax ('& "python" child_probe.py'). Executed in PowerShell, the specified 'PYTHONUTF8=1 python ...' fails with CommandNotFoundException: The term 'PYTHONUTF8=1' is not recognized. The text is not runnable as written in the shell of the harness it targets.
- mandate claim C28 is REFUTED: The mandate asks for exactly one canonical implementation of an operation or decision procedure, and lists its exceptions as 'Current breaches, recorded not hidden', each with a reason. (1) The two files are not disjoint. Plugin rule item 1 says to read config/architecture/ARCHITECTURE.md and mandates.yml before substantive work. The text moved from CLAUDE.md:3-4 into this repository's AGENTS.md says the same ('read both before substantive work'), and the /acf-setup template for <host>/AGENTS.md also carries the pointer to the same two files. The 'strictly disjoint' / 'restates no host rule' statement is therefore false. (2) The recorded-copy list is short. The harness-to-<INSTALL_PATH> mapping is put in three places: AGENTS.md (§5.2 item 2), the check_installed_skills.py docstring, and doctrine ## Release discipline (§5.5). The cleared self-hosting spec had CLAUDE.md carry the command and point to the rule. The pre-completion acf-check-diff sequence is also written into both the root AGENTS.md and the /acf-setup template. The new Single-point-of-definition text records only the version literal and the override sentence.
- mandate claim C29 is REFUTED: Compared with the code and hook, the replacement text is not accurate. (a) It says the hook guards 'file-tool and shell writes to ~/.acf/approvals.json'. The hook substring-matches the command text for acf-allow, acf.cli_allow or approvals.json (approval_prompt.py:29-32, :53-68). The cleared spec says outright that a script importing write_approval, a string built at run time, or an unmatched tool passes it. The new text lists such residuals only for unhooked harnesses, so it overstates the Claude Code guarantee. (b) It equates CLAUDE_CODE_CHILD_SESSION == '1' with the hook being active. The §5.3 branch tests only the environment variable. An unhooked child that inherits it, or a command that prefixes CLAUDE_CODE_CHILD_SESSION=1, skips the TTY check and reaches write_approval with no prompt. The residual list names PTY allocation and direct writes but not this cheaper route. (c) In bypassPermissions mode the hook denies rather than prompts (approval_prompt.py:92-93). (d) The instruction to replace :185-188 with the 'exact' text also deletes 'and files match', 'The PostToolUse hook also needs .acf/enabled', and 'the diff gate refuses', which are still-true trust-boundary rules, and leaves the sentence on :184 cut in half.
- mandate claim C32 is REFUTED: The rule forbids a load-bearing quantifier without a recipe a reader can re-run. §4 says TTY gating 'stops non-adversarial agent subprocesses across Antigravity ... and other unhooked Agent-Skills harnesses regardless of permission preset (Default, Auto, Request Review, Turbo)'. §2.1 option A repeats 'across Antigravity and other unhooked harnesses' as the reason for choosing it. The probe records a TTY state for the Antigravity App process and for one headless agy run under --dangerously-skip-permissions. Every sandboxed variant returned child_result null, and no other harness was probed, so a harness that gives agent shells a PTY is not excluded. §1.1 item 3's 'nothing in the host repository tells main sessions or subagents ...' also carries no recipe. These are neither normative nor backed.
- mandate claim C36 is REFUTED: POSIX paths and Declared text decoding hold: no path is persisted by runtime code, and the new text=True subprocess is in a test, which ARCHITECTURE.md:278-280 puts out of scope. The High-frequency misses conjunct fails on its first entry, a completeness claim in a spec with no recipe (§4's all-harness, all-preset statement; see C32). The spec also does not say that the new repository-level test_agents_md_and_claude_md_single_source uses ARCH_REL and MANDATES_REL. It spells config/architecture/ARCHITECTURE.md and mandates.yml as literals, although tests/ follows One owner for host paths by importing those constants, as tests/test_self_host.py:17 does.
- implementability claim C52 is REFUTED: The exit code, the counts and the hooks.json warning hold, and the manifest matches. But PROPOSED_RULE (lines 45-51) is a different text from the section 5.1 rule: different heading and no item 2 (the full-skill-read rule that Risk row 3 depends on). The recorded validation therefore does not cover the section 5.1 rule.
- implementability claim C54 is UNPROVEN: The staging path and skills/ layout are documented (plugins.md list --json path). Byte-identity of an installed copy is stated by no fetched doc and was not probed: the probe runs only 'plugin validate', never 'plugin install'. No arch-compliance install exists under ~/.gemini/config/plugins on this machine to compare. An install mutates, so I did not run one.
- implementability claim C55 is REFUTED: REPO_ROOT is derived from the script's own location. Run from the registered clone, <entry-path>/arch-compliance resolves to the same files as clone/plugins/arch-compliance, so filecmp compares each file with itself and cannot return 1. The linked-worktree case is meaningful; the registered-clone case is vacuous, and the spec states neither that nor a skip. Also, docs allow an entries path to be the plugin folder itself, for which <entry-path>/arch-compliance is wrong; the spec's own example gives '<main-clone>/plugins/arch-compliance' for the composed path.
- implementability claim C56 is REFUTED: The replacement fits before resolve_repo (line 67) and leaves the Claude branch's behaviour unchanged. But 'returns 1 in all three modes non-interactively' is false on Windows: a subprocess with NUL stdin and NUL stdout gives isatty() == True for both (executed), so the elif is skipped and write_approval is reached.
- implementability claim C64 is REFUTED: The drive-prefixed variant also failed: 'Command failed to run: connecting to sandbox server: EOF', child_result null. At most it passed the path-format check. Nothing ran in the sandbox, and the command was only 'echo probe', never acf-check-diff or acf-approval-status. The spec's cited range stops at line 137, before the failing drive-letter variant at 139-148. permissions.md also says Windows drive letters are stripped, which is unreconciled. The mitigation is shown to work by no evidence.
- implementability claim C65 is REFUTED: I ran both --base origin/main commands under Git Bash on the clean branch: 'No findings.', exit 0 for ci and precommit. But the new bullet is for hookless harnesses, and on win32 the probe drives Antigravity run_command with PowerShell syntax ('& "python" child_probe.py'). Executed in PowerShell, the specified 'PYTHONUTF8=1 python ...' fails with CommandNotFoundException: The term 'PYTHONUTF8=1' is not recognized. The text is not runnable as written in the shell of the harness it targets.
- [refuter] On Windows, isatty() is True for the NUL device: measured on Python 3.13.2, stdin=DEVNULL with stdout=DEVNULL gives (True, True), so `acf-allow --fingerprint <hex>` with null stdio passes _interactive_terminal() and approves non-interactively, making 'every non-interactive invocation refuses' false. (plugins/arch-compliance/python/acf/cli_allow.py:54)
- [sweeper] The always-on plugin rule says 'when .acf/enabled is absent, take no ACF action unless the user invokes /acf-setup', but this repository gitignores .acf/, so a linked worktree has no marker. On Antigravity the rule then forbids what the design's own root AGENTS.md requires (gate run, pre-completion acf-check-diff), and it forbids user-invoked adversarial-design-review, architecture-review and acf-approve, none of whose skills condition on the marker; the marker today switches off only the hooks. (.gitignore:8 (not an extension site); docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:187; plugins/arch-compliance/skills/acf-setup/SKILL.md:188; plugins/arch-compliance/hooks/posttooluse_gate.py:104; docs/design/ADR_GATE_HOST_CONTRACT.md:109)
- [hardening] _interactive_terminal() returns True on Windows for a non-interactive process whose stdin and stdout are both NUL (executed: (True, True)), so an agent redirecting output to the null device under a NUL-stdin harness approves host code with no human; the section 6.1 tests use pipes and stubs and cannot detect it. (plugins/arch-compliance/python/acf/cli_allow.py:90)

## Absorptions

- PARTIAL_OVERLAP: 'plugins/arch-compliance/rules/AGENTS.md item 1' shares responsibility 'direct a session to read ARCHITECTURE.md and mandates.yml before work' with CLAUDE.md:3 — One doctrine pointer in the repository's AGENTS.md; the plugin rule shrinks to 'when the marker exists, read and follow the repository's AGENTS.md' plus the read_file rule.
- PARTIAL_OVERLAP: 'plugins/arch-compliance/rules/AGENTS.md marker condition' shares responsibility 'decide whether ACF is active in a repository' with plugins/arch-compliance/hooks/posttooluse_gate.py:104 — Keep the marker's one meaning (automatic behaviour on or off). The rule should say 'no automatic ACF reads' when absent, never 'no ACF action', so AGENTS.md duties and user-invoked skills stay in force.
- BOUNDARY_CUT: '<host>/AGENTS.md spec and plan directories (Step 6c)' shares responsibility 'declare plan location' with docs/guides/SUPERPOWERS_COMPLEMENT.md:32 — Declare the directories in host ARCHITECTURE.md with AGENTS.md pointing to it, or redraw the override contract in README, guide, constraints template and base design to name AGENTS.md as owner.
- PARTIAL_OVERLAP: 'Pre-completion acf-check-diff sequence' shares responsibility 'state the local diff-gate command and its scope' with plugins/arch-compliance/skills/acf-setup/SKILL.md:252 — One local-verification block in acf-setup Step 8 (base run, staged and worktree runs, known gaps, PYTHONUTF8) that pre-push uses in part and the AGENTS.md template, README and guide copy or point to; replace the Windows note's separate command, and record the unavoidable copies under Single point of definition.
- PARTIAL_OVERLAP: 'APPROVAL_CHANNEL_TEXT' shares responsibility 'state how a user approves' with plugins/arch-compliance/hooks/approval_prompt.py:38 — Place the wording where every message can import it (acf.repo is stdlib-only), or scope it to the two gate messages and record the cli_allow and approval_prompt literals as separate, reasoned copies.
- PARTIAL_OVERLAP: 'Three <INSTALL_PATH> forms' shares responsibility 'define which directory the byte check compares' with scripts/check_installed_skills.py:5 — Own the list in the script docstring or in Release discipline; AGENTS.md carries the command and points there.
- SUBSUMED: 'test_claude_child_session_non_interactive_still_allows_fingerprint_and_revoke' shares responsibility 'pin the Claude child-session modes' with plugins/arch-compliance/tests/test_cli_allow.py:184 — Set _interactive_terminal False in (or parametrize) the existing child-session tests instead of adding a sibling.
- PARTIAL_OVERLAP: '/acf-setup Step 4 second npm ci location' shares responsibility 'install TypeScript detectors on a developer machine' with config/architecture/ARCHITECTURE.md:319 — Update the recorded install-copies sentence to say step 4 may install into both the editable checkout and the Claude plugin cache, and why.
- mechanism 'Sandbox read_file grant guidance for the approval store' sits at rung 5 when rung 3 applies, with no written justification

## Converged findings

- [3 reviewers: refuter, sweeper, hardening] On Windows isatty() is True for the NUL device, so a non-interactive process with null stdin and stdout passes _interactive_terminal().
  - evidence: `plugins/arch-compliance/python/acf/cli_allow.py:90`
- [3 reviewers: refuter, compliance, hardening] CLAUDE_CODE_CHILD_SESSION is an inheritable environment variable, not evidence that the PreToolUse hook is active.
  - evidence: `plugins/arch-compliance/python/acf/cli_allow.py:55`
- [3 reviewers: refuter, compliance, hardening] The non-TTY premise across Antigravity surfaces and presets is not established by the probe.
  - evidence: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:105`
- [3 reviewers: refuter, compliance, hardening] The drive-prefixed read_file grant was never shown to work; its only run failed with EOF before executing anything.
  - evidence: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:139`
- [2 reviewers: refuter, compliance] Replacing ARCHITECTURE.md:185-188 deletes trust-boundary rules the replacement text does not restate.
  - evidence: `config/architecture/ARCHITECTURE.md:185`
- [2 reviewers: refuter, hardening] The rule tells the agent to use read_file, but the documented Antigravity file tool is view_file.
  - evidence: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:188`
- [2 reviewers: refuter, hardening] The recorded plugin validation used a different rules/AGENTS.md text than section 5.1 specifies.
  - evidence: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:45`
- [2 reviewers: compliance, sweeper] rules/AGENTS.md item 1 and <host>/AGENTS.md both direct the session to the doctrine files; the concerns are not disjoint.
  - evidence: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:187`
- [2 reviewers: compliance, sweeper] The three <INSTALL_PATH> forms have three owners, unrecorded under Single point of definition.
  - evidence: `scripts/check_installed_skills.py:5`
- [2 reviewers: compliance, hardening] The mismatch remedy of Release discipline does not fit a live-clone registration.
  - evidence: `config/architecture/ARCHITECTURE.md:294`
- [2 reviewers: refuter, hardening] The Antigravity subagent mapping does not deliver the dispatch contracts of the gate and audit skills.
  - evidence: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:205`

## refuter

### Claim verdicts

#### C1 — SURVIVED
- evidence: `pyproject.toml:18; plugins/arch-compliance/python/acf/repo.py:22; plugins/arch-compliance/python/acf/judge.py:23; plugins/arch-compliance/python/acf/cli_check_diff.py:36`
- reasoning: Opened all four. Four console scripts, repo.py declares the layout constants, and PROVIDER_NAMES is (anthropic, gemini) with separate key lookup. The diff CLI imports no harness API.

#### C2 — SURVIVED
- evidence: `plugins/arch-compliance/skills/acf-setup/SKILL.md:306; config/architecture/ARCHITECTURE.md:13`
- reasoning: A glob for **/AGENTS.md finds nothing. I read acf-setup in full: the files it lists as written are mandates.yml, ARCHITECTURE.md, review.yml and .acf/enabled, and AGENTS.md is not mentioned. CLAUDE.md holds the overrides.

#### C3 — SURVIVED
- evidence: `antigravity.google/docs/rules.md:17; antigravity.google/docs/customization-discovery.md:11`
- reasoning: Fetched both pages. The enumerated workspace sources are AGENTS.md, GEMINI.md and .agents rules. CLAUDE.md appears in neither list, and I found no CLAUDE.md loading statement in the changelog.

#### C4 — SURVIVED
- evidence: `plugins/arch-compliance/hooks/posttooluse_gate.py:42; plugins/arch-compliance/python/acf/detectors/typescript_bridge.py:99`
- reasoning: The bridge resolves the pack from __file__ parents and raises when node_modules is missing there. The hook puts its own <plugin>/python first on sys.path.

#### C5 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_allow.py:55; plugins/arch-compliance/python/acf/approval.py:199; plugins/arch-compliance/tests/test_cli_allow.py:165`
- reasoning: The only gate is the env check combined with a missing fingerprint. Otherwise control reaches resolve_repo and write_approval with no isatty test. The existing in-process test approves under captured stdio.

#### C6 — UNPROVEN
- evidence: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:7; docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:1`
- reasoning: The recorded values are as stated, but the script tells the operator to redirect stdout to antigravity_probe.out. It computes invoking_process.stdout_tty in that same redirected process, and the .out begins with a BOM, as PowerShell redirection leaves. So the App's stdout_tty:false is a product of the redirection and does not show what the App gives agent commands. stderr may be affected the same way. Only stdin is informative for the App. The headless child record is not redirected. I could not re-derive the App stdout fact.

#### C7 — UNPROVEN
- evidence: `antigravity.google/docs/hooks.md (run_command: RunPersistent, RequestedTerminalID; manage_task send_input); docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:155`
- reasoning: The evidence covers one App process (confounded, see C6) and one `agy -p` run. No recording covers the interactive CLI TUI, the IDE, the IDE extensions, or run_command with RunPersistent/RequestedTerminalID. The hooks page documents persistent terminals and interactive input, and the changelog names persistent terminal commands. Whether those attach a pty is not established. Separately, on Windows Python reports the NUL device as a TTY (measured: stdin=DEVNULL, stdout=DEVNULL gives (True, True)), so non-TTY cannot be assumed for any surface that connects NUL.

#### C8 — REFUTED
- evidence: `google-gemini/gemini-cli docs/reference/configuration.md:1807; google-gemini/gemini-cli docs/tools/shell.md (Enabling interactive commands)`
- reasoning: Gemini CLI, which the claim names, runs shell tool commands under node-pty when tools.shell.enableInteractiveShell is true, and that setting defaults to true (configuration.md:1807-1811). An ordinary agent-run acf-allow there has stdin and stdout on a pseudo-terminal, so _interactive_terminal() returns True and the approval is written. No pty allocation by a determined agent is needed.

#### C9 — REFUTED
- evidence: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:56; docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:104; code.claude.com/docs/en/env-vars.md:225`
- reasoning: The probe never reads CLAUDE_CODE_CHILD_SESSION; both records hold only ANTIGRAVITY_* plus TTY flags. The cited lines therefore do not show it unset. The variable is an ordinary inherited environment variable: Claude's env-vars page documents inheritance into screen sessions and background launchers. agy or another harness started from a Claude Code Bash call therefore carries '1' without approval_prompt.py, and --fingerprint/--revoke then skips the terminal check. Claude Code also sets it when the plugin is not installed, disabled or hooks are off, while acf-allow stays on PATH through the separate pip install (acf-setup/SKILL.md:75). So the first branch is reached without the hook.

#### C10 — SURVIVED
- evidence: `antigravity.google/docs/build-plugins.md:461; plugins/arch-compliance/hooks/posttooluse_gate.py:188`
- reasoning: Fetched: a non-zero hook exit is logged and ignored (fails open). hooks.md says PostToolUse output is an empty JSON object. The repository hook signals BLOCK through exit 2.

#### C11 — SURVIVED
- evidence: `antigravity.google/docs/changelog.md:2266; plugins/arch-compliance/hooks/approval_prompt.py:63; plugins/arch-compliance/hooks/hooks.json:17`
- reasoning: The changelog entry matches the conversion text. The converted event list omits SubagentStart, and hooks with no equivalent are listed as warnings. An Antigravity payload carries toolCall.name and no tool_name, so _subject_matches returns False and main returns 0 with no output. Note: the entry is in CLI 1.5.5, later than the probed 1.4.12.

#### C12 — REFUTED
- evidence: `docs/design/HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md:147; plugins/arch-compliance/hooks/approval_prompt.py:58`
- reasoning: The actions are possible, but they do not match the accepted residual. That residual is limited to a script importing write_approval, a command string built at run time, and a tool the hook does not match, with :151 saying 'the naive path prompt[s]'. A plain file-tool edit of approvals.json, or a shell redirect naming it, prompts in Claude Code. On unhooked harnesses with Turbo or a write grant it does not prompt at all. That is a naive path and a wider residual than the accepted one.

#### C13 — REFUTED
- evidence: `plugins/arch-compliance/python/acf/diff.py:95; plugins/arch-compliance/python/acf/cli_check_diff.py:148; plugins/arch-compliance/python/acf/cli_check_diff.py:153; plugins/arch-compliance/python/acf/engine.py:70`
- reasoning: Traced. Line numbers come from the selected diff (HEAD, index or worktree), but the text scanned is always the working-tree file. (a) Stage a bare except at line 5, then insert 3 unstaged lines above it: staged scope is {5}, worktree scope is {1-3}, and the violation sits at line 8, so all three commands miss it. (b) Commit a violation at line 5, then insert staged lines above: base {5}, staged {1-3}, the violation is at 8, missed. (c) Stage or commit a violation and remove it, or delete the file, only in the worktree: text is clean or tree.file is None, so it is skipped though it is still in the index or HEAD. (d) 'Inspecting' untracked files instead of staging runs no detector. The skill records related gaps for pre-push (acf-setup/SKILL.md:266-267). Neither the spec nor its AGENTS.md text does, and the second and third commands do not close them.

#### C14 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_check_diff.py:91; plugins/arch-compliance/python/acf/registry.py:69; plugins/arch-compliance/skills/acf-setup/SKILL.md:216`
- reasoning: sites comes from --call-site only. All three commands share _scan_changed and apply_registry with that set; mode and base change only the diff arguments. The 'selects no active' refusal is raised before the approval check, so it is the discriminator the spec uses, and the requirement is omitted for ci-only hosts.

#### C15 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/judge.py:25; plugins/arch-compliance/python/acf/judge.py:94; config/architecture/ARCHITECTURE.md:224`
- reasoning: The default and its record agree. The Gemini key lookup is GEMINI_API_KEY, then GOOGLE_API_KEY, with no cross-provider lookup.

#### C16 — SURVIVED
- evidence: `docs/design/PLUGIN_SELF_HOSTING_AND_DOCTRINE.md:559; plugins/arch-compliance/python/acf/detectors/typescript_bridge.py:124; config/architecture/ARCHITECTURE.md:285`
- reasoning: Follow-up 1 covers the subprocess calls. The bridge still uses text=True without an encoding, and the diff runner already decodes UTF-8, so the bridge is the diff gate's remaining cause.

#### C17 — REFUTED
- evidence: `code.claude.com/docs/en/memory.md:136; code.claude.com/docs/en/memory.md:438`
- reasoning: Not read twice (:438) and the older-build use of the import hold. 'No external-import prompt' is false as stated. An import in a project memory file is external when it resolves outside the working directory. A session started in a subdirectory loads the parent CLAUDE.md, whose @AGENTS.md resolves outside that directory, so the approval dialog applies. A decline there disables the import permanently and drops the session rules. The lines the spec quotes (:361, :394) say nothing about prompts.

#### C18 — REFUTED
- evidence: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:218; plugins/arch-compliance/skills/architecture-review/SKILL.md:185; antigravity.google/docs/subagents.md (Subagent lifecycle and states, Inter-agent communication)`
- reasoning: The gate requires each payload to be the return value of the dispatch call, and no payload read until all four return. On Antigravity subagents run asynchronously, send the parent a result message, can message peers and can read each other's transcripts. The mapping documents none of this for payload collection or blindness. architecture-review:185 requires each auditor's model set to auditor_model and an allowlist of Read/Grep/Glob only, while the spec's §4 puts those auditors under 'self', a full tool clone, because they 'execute read-only git or python probes'. That contradicts the skill. The skill text is therefore not executable unchanged under the documented mapping.

#### C19 — REFUTED
- evidence: `antigravity.google/docs/hooks.md (Agent collaboration: invoke_subagent, define_subagent); antigravity.google/docs/subagents.md (Built-in subagents; Frontmatter configuration: model)`
- reasoning: The cited subagents page states no invoke_subagent/define_subagent parameters. hooks.md gives invoke_subagent a Subagents array of Prompt, Role, TypeName and Workspace, with no Model. It gives define_subagent snake_case name, description, system_prompt and enable_* arguments. The documented model tiers are inherit, flash and pro; flash_lite does not appear in the subagents page or in my changelog search. The page says 'research' is optimized for codebase research, never that it is read-only or has no shell. Only the 'self' clone statement is supported.

#### C20 — SURVIVED
- evidence: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:488; docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:109; plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:60`
- reasoning: wc -c on the seven whole files gives 26322 and 28930 for the two; the other five are 2356, 10180, 20885, 19535 and 14183, all below 24000 including frontmatter. Subtracting frontmatter agrees with the recorded body sizes.

#### C21 — UNPROVEN
- evidence: `plugins/arch-compliance/python/acf/approval.py:114; plugins/arch-compliance/python/acf/approval.py:175; docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:139; antigravity.google/docs/sandbox.md`
- reasoning: The probe never ran a command inside a sandbox: the drive-letter variant failed with EOF and the other two with a configuration error. Python 3.13 Path.is_file ignores only ENOENT, ENOTDIR, EBADF and ELOOP-type errors and re-raises PermissionError. A hidden file that answers access-denied (a Windows AppContainer) would be an uncaught traceback, not MISSING. If acf or the git common directory is hidden, the import or repo_key fails first. The doc's CLI section says the sandbox is off in CLI default mode unless enabled, and the 'except that on Windows' sentence quoted for Default/Auto is in the previous-settings and CLI sections, not the App preset section.

#### C22 — SURVIVED
- evidence: `README.md:106; SECURITY.md:10; docs/guides/SUPERPOWERS_COMPLEMENT.md:38; plugins/arch-compliance/skills/acf-setup/SKILL.md:190; config/architecture/ARCHITECTURE.md:290; plugins/arch-compliance/hooks/posttooluse_gate.py:158`
- reasoning: Opened the README, SECURITY, ARCHITECTURE, guide, acf-setup, approval.py and hook ranges; the quoted texts are there. One range holds more than the spec replaces (ARCHITECTURE :185-188); see the unanchored finding.

#### C23 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_allow.py:90; plugins/arch-compliance/skills/acf-approve/SKILL.md:21; plugins/arch-compliance/hooks/hooks.json:4; antigravity.google/docs/permissions.md:32; config/architecture/ARCHITECTURE.md:187`
- reasoning: Each link holds. The skill tells the agent to run the command, the CLI has no other check, the guard is registered only in hooks/hooks.json, which Antigravity does not load natively, and Turbo runs commands without prompting. The write then happens without the user's answer that the doctrine requires.

#### C24 — REFUTED
- evidence: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:218; plugins/arch-compliance/skills/architecture-review/SKILL.md:185; docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:109`
- reasoning: The five are not the set that blocks use. Other Claude-shaped surfaces are neither changed nor documented. These are the gate's 'payload is the return value of the dispatch call' and blindness contract against asynchronous message-passing subagents, and the required per-dispatch auditor_model with a tool allowlist. Conversely, the probe shows acf-check-diff already detecting a violation under agy, and gaps 3 and 5 do not prevent installing or running.

#### C25 — SURVIVED
- evidence: `plugins/arch-compliance/tests/test_adr_skill_prose.py:32; plugins/arch-compliance/tests/test_review_packs.py:18; docs/design/PLUGIN_SELF_HOSTING_AND_DOCTRINE.md:333`
- reasoning: git grep CLAUDE.md outside reviews and plans: the only code hits are FORBIDDEN literals; the remaining hits are past specs. No test, script, hook, workflow or skill opens the file. All sections move to AGENTS.md. The import-prompt caveat is under C17.

#### C26 — REFUTED
- evidence: `C:/Program Files/Git/etc/install-options.txt:9; gitforwindows.org/faq.html (native console programs); plugins/arch-compliance/skills/acf-approve/SKILL.md:29`
- reasoning: Git for Windows defaults to MinTTY, which its FAQ says does not present itself as a console to native applications; native Windows Python then sees pipes and isatty() is False. This machine's install option is MinTTY. A person typing acf-allow in Git Bash, today a supported 'own terminal' per the skill, would be refused with a message telling them to use their own interactive terminal. The spec does not mention winpty or another shell. I found no scripted or CI caller.

#### C27 — SURVIVED
- evidence: `plugins/arch-compliance/tests/test_adr_skill_prose.py:63; plugins/arch-compliance/tests/test_adr_skill_invariants.py:44; docs/plans/PLAN_ARCH_COMPLIANCE_FOR_SUPERPOWERS.md:152`
- reasoning: git grep for the description suffix and both test names finds only the definitions and historical specs or plans; no code or workflow refers to them.

### Unanchored findings

- **blocking**: On Windows, isatty() is True for the NUL device: measured on Python 3.13.2, stdin=DEVNULL with stdout=DEVNULL gives (True, True), so `acf-allow --fingerprint <hex>` with null stdio passes _interactive_terminal() and approves non-interactively, making 'every non-interactive invocation refuses' false.
  - evidence: `plugins/arch-compliance/python/acf/cli_allow.py:54`
- **important**: The always-on plugin rule and its pinned test tell the agent to read SKILL.md with `read_file`, but Antigravity documents read_file as a permission resource; the file-reading tool is `view_file`, so the truncation mitigation names a tool that is not in its tool list.
  - evidence: `antigravity.google/docs/hooks.md:108`
- **important**: The instructed replacement of ARCHITECTURE.md lines 185-188 deletes 'and files match.' (the end of the approval-key sentence) and the sentence that PostToolUse needs .acf/enabled, runs built-ins without an approval and that the diff gate refuses; the replacement text restates neither.
  - evidence: `config/architecture/ARCHITECTURE.md:185`
- **important**: The spec says architecture-review auditors execute read-only git or python probes and so need `self`, but the skill gives them Read/Grep/Glob only.
  - evidence: `plugins/arch-compliance/skills/architecture-review/SKILL.md:185`
- **important**: The recommended drive-prefixed read_file grant was never shown to work: the only probe run using it failed with 'connecting to sandbox server: EOF' before executing anything.
  - evidence: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:142`
- **advisory**: agy plugin validate was run on a different, shorter rules/AGENTS.md than the one §5.1 specifies, so the recorded validation is not of the proposed rule text.
  - evidence: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:45`

### Looked for but did not find

- any test, script, workflow or hook that opens CLAUDE.md
- any CI, documented or scripted non-interactive caller of acf-allow outside plugins/arch-compliance/tests
- any consumer of the '(Claude Code)' description suffix or of the two test names being renamed
- a CLAUDE_CODE_CHILD_SESSION reading in antigravity_probe.py or antigravity_probe.out
- 'flash_lite' or a Model argument of invoke_subagent in Antigravity's subagents or hooks pages
- a statement that the 'research' subagent is read-only or has no shell in subagents.md
- a TTY recording for Antigravity IDE, the IDE extensions or the interactive CLI
- any statement of the line-shift or staged-versus-worktree gaps in the spec's pre-completion sequence

## compliance

### Claim verdicts

#### C28 — REFUTED
- evidence: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:117; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:187; CLAUDE.md:3; scripts/check_installed_skills.py:5; docs/design/PLUGIN_SELF_HOSTING_AND_DOCTRINE.md:505; config/architecture/ARCHITECTURE.md:304`
- reasoning: The mandate asks for exactly one canonical implementation of an operation or decision procedure, and lists its exceptions as 'Current breaches, recorded not hidden', each with a reason. (1) The two files are not disjoint. Plugin rule item 1 says to read config/architecture/ARCHITECTURE.md and mandates.yml before substantive work. The text moved from CLAUDE.md:3-4 into this repository's AGENTS.md says the same ('read both before substantive work'), and the /acf-setup template for <host>/AGENTS.md also carries the pointer to the same two files. The 'strictly disjoint' / 'restates no host rule' statement is therefore false. (2) The recorded-copy list is short. The harness-to-<INSTALL_PATH> mapping is put in three places: AGENTS.md (§5.2 item 2), the check_installed_skills.py docstring, and doctrine ## Release discipline (§5.5). The cleared self-hosting spec had CLAUDE.md carry the command and point to the rule. The pre-completion acf-check-diff sequence is also written into both the root AGENTS.md and the /acf-setup template. The new Single-point-of-definition text records only the version literal and the override sentence.

#### C29 — REFUTED
- evidence: `config/architecture/ARCHITECTURE.md:186; plugins/arch-compliance/hooks/approval_prompt.py:32; plugins/arch-compliance/hooks/approval_prompt.py:92; plugins/arch-compliance/python/acf/cli_allow.py:55; docs/design/HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md:147`
- reasoning: Compared with the code and hook, the replacement text is not accurate. (a) It says the hook guards 'file-tool and shell writes to ~/.acf/approvals.json'. The hook substring-matches the command text for acf-allow, acf.cli_allow or approvals.json (approval_prompt.py:29-32, :53-68). The cleared spec says outright that a script importing write_approval, a string built at run time, or an unmatched tool passes it. The new text lists such residuals only for unhooked harnesses, so it overstates the Claude Code guarantee. (b) It equates CLAUDE_CODE_CHILD_SESSION == '1' with the hook being active. The §5.3 branch tests only the environment variable. An unhooked child that inherits it, or a command that prefixes CLAUDE_CODE_CHILD_SESSION=1, skips the TTY check and reaches write_approval with no prompt. The residual list names PTY allocation and direct writes but not this cheaper route. (c) In bypassPermissions mode the hook denies rather than prompts (approval_prompt.py:92-93). (d) The instruction to replace :185-188 with the 'exact' text also deletes 'and files match', 'The PostToolUse hook also needs .acf/enabled', and 'the diff gate refuses', which are still-true trust-boundary rules, and leaves the sentence on :184 cut in half.

#### C30 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:290; scripts/check_installed_skills.py:27; CLAUDE.md:22; pyproject.toml:3; plugins/arch-compliance/.claude-plugin/plugin.json:3`
- reasoning: The section requires a version bump in the Claude manifest and pyproject on a skill-prose change, a byte check of the four gate skill trees before a gate run, and the post-merge tag. The design bumps all version files, adds the Antigravity manifest to the rule, keeps the tag duty, and defines <INSTALL_PATH> forms that differing_files can consume unchanged because it reads <INSTALL_PATH>/skills/<skill>. The 'No row' replacement matches the house form used at ARCHITECTURE.md:193. The undefined mismatch remedy for live-clone installs is filed separately.

#### C31 — SURVIVED
- evidence: `plugins/arch-compliance/tests/test_adr_skill_prose.py:16; plugins/arch-compliance/tests/test_adr_skill_prose.py:31; config/architecture/mandates.yml:193; config/architecture/ARCHITECTURE.md:242`
- reasoning: The row's test scans FILES + REVIEW_FILES for FORBIDDEN. The proposed rules/AGENTS.md body contains none of those literals (no GEMINI, CLAUDE.md, docs/design, docs/reviews and so on). Adding SKILLS.parent / 'rules' / 'AGENTS.md' to FILES fits the test's relative_to(SKILLS.parent) reporting. The four gate skill trees are untouched, and the doctrine list and row title are updated together.

#### C32 — REFUTED
- evidence: `config/architecture/ARCHITECTURE.md:265; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:147; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:80; docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:139; docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:219`
- reasoning: The rule forbids a load-bearing quantifier without a recipe a reader can re-run. §4 says TTY gating 'stops non-adversarial agent subprocesses across Antigravity ... and other unhooked Agent-Skills harnesses regardless of permission preset (Default, Auto, Request Review, Turbo)'. §2.1 option A repeats 'across Antigravity and other unhooked harnesses' as the reason for choosing it. The probe records a TTY state for the Antigravity App process and for one headless agy run under --dangerously-skip-permissions. Every sandboxed variant returned child_result null, and no other harness was probed, so a harness that gives agent shells a PTY is not excluded. §1.1 item 3's 'nothing in the host repository tells main sessions or subagents ...' also carries no recipe. These are neither normative nor backed.

#### C33 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_allow.py:54; plugins/arch-compliance/python/acf/cli_allow.py:67; config/architecture/ARCHITECTURE.md:31; config/architecture/ARCHITECTURE.md:50`
- reasoning: The change adds a refusal with a stderr message and exit 1 before resolve_repo. It adds no except, no hasattr probe, no default return and no fallback. The existing Claude branch keeps its message and exit status. An absent stdin or stdout would raise rather than be masked.

#### C34 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/approval.py:190; plugins/arch-compliance/hooks/posttooluse_gate.py:135; plugins/arch-compliance/python/acf/cli_allow.py:54; config/architecture/ARCHITECTURE.md:259`
- reasoning: The rule requires a live call site in the package, a hook or a skill. APPROVAL_CHANNEL_TEXT is consumed by require_approval and by the PostToolUse hook, and _interactive_terminal by cli_allow.main. The manifest and rule file are static inputs to an external loader rather than exports, and the recorded validate run lists that rule among the plugin's components.

#### C35 — UNPROVEN
- evidence: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:269; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:275; config/architecture/ARCHITECTURE.md:195; plugins/arch-compliance/skills/acf-setup/SKILL.md:252`
- reasoning: Step 6c asks the user only for the spec and plan directories. origin/<default-branch> is written into the host's verification sequence with no step that asks for it, resolves it, or fails when it is unknown, so 'declared by the user' is not established for it. The step also does not say to look for an existing declaration of those directories (host CLAUDE.md or doctrine, as this repository had) before writing a second one, nor does it record which one owns the value. The same default branch is also filled into the pre-push snippet, so 'not duplicated' is not shown either.

#### C36 — REFUTED
- evidence: `config/architecture/ARCHITECTURE.md:345; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:147; config/architecture/ARCHITECTURE.md:122; tests/test_self_host.py:17`
- reasoning: POSIX paths and Declared text decoding hold: no path is persisted by runtime code, and the new text=True subprocess is in a test, which ARCHITECTURE.md:278-280 puts out of scope. The High-frequency misses conjunct fails on its first entry, a completeness claim in a spec with no recipe (§4's all-harness, all-preset statement; see C32). The spec also does not say that the new repository-level test_agents_md_and_claude_md_single_source uses ARCH_REL and MANDATES_REL. It spells config/architecture/ARCHITECTURE.md and mandates.yml as literals, although tests/ follows One owner for host paths by importing those constants, as tests/test_self_host.py:17 does.

### Unanchored findings

- **important**: The trust-boundary edit replaces ARCHITECTURE.md:185-188 with an 'exact' text that omits the PostToolUse .acf/enabled rule, the 'without an approval it runs the built-ins and reports the skipped host rows' rule and 'the diff gate refuses', and it truncates the sentence on line 184, so applying it as written removes live doctrine.
  - evidence: `config/architecture/ARCHITECTURE.md:186`
- **important**: The sandbox remedy (drive-prefixed read_file grants on Windows) was not shown to work: the probe's drive-letter variant also failed ('connecting to sandbox server: EOF', child_result null), and the spec cites only lines 115-137, stopping just before that variant, while presenting the drive-prefixed form as the working one.
  - evidence: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:139`
- **important**: The 'positive evidence of a guarded channel' is only an inheritable environment variable: an unhooked harness started from a Claude Code shell, or a command prefixed with CLAUDE_CODE_CHILD_SESSION=1, skips the TTY check, and neither §4 nor the new doctrine text lists this among the residuals.
  - evidence: `plugins/arch-compliance/python/acf/cli_allow.py:55`
- **advisory**: ## Release discipline's mismatch remedy ('reinstalled from the clone and the session restarted') has no meaning for the live-clone form: a worktree branch that edits gate skills always mismatches the registered main clone, and the spec documents detection but gives no remedy.
  - evidence: `config/architecture/ARCHITECTURE.md:294`

### Looked for but did not find

- unstated_mandates is empty because the spec header names each doctrine section I found governing; the sections below were checked as the remaining candidates
- ## One base exception: no exception class is added or changed - not touched by this design
- ## Frozen ledger format: no LedgerRow or LedgerAmendment field and no gate skill text changes - not touched by this design
- ## Build artifacts and ## Fail-loud ratchet: no dist/ or build/ tree and no baseline is added - not touched by this design
- ## Facade sinks, ## FSM transitions, ## React boundaries, ## Soft fail-loud smells: no matching surface; ApprovalState keeps its five members (plugins/arch-compliance/python/acf/approval.py:51)
- ## Scoped refactor: edits stay in the approval, setup, doctrine and documentation paths the change concerns - named in the spec header
- ## Post-merge: named in the spec header; the issue filing rule and CI declarations are unchanged
- Superpowers override principle 5 (docs/design/ARCH_COMPLIANCE_FOR_SUPERPOWERS.md:51): the host AGENTS.md content keeps host doctrine as the winner

## sweeper

### Claim verdicts

#### C37 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_allow.py:54, plugins/arch-compliance/hooks/inject_constraints.py:141, plugins/arch-compliance/hooks/posttooluse_gate.py:218`
- reasoning: Searched isatty, CHILD_SESSION and os.environ session checks over plugins/. The only agent-session decision in runtime code is cli_allow.main's `if` at :54-58; approval_prompt.py decides on tool payload and permission_mode, not on session origin. The other two isatty sites are inline `if sys.stdin.isatty(): return None` guards inside _maybe_read_stdin_json, which decide whether hook JSON is waiting on stdin. They are not a terminal-presence helper and do not decide approval, so no existing helper is forked.

#### C38 — REFUTED
- evidence: `plugins/arch-compliance/hooks/inject_constraints.py:15, CLAUDE.md:3, plugins/arch-compliance/hooks/constraints_template.md:20, docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:119`
- reasoning: Compared by responsibility. R1, 'direct the session to ARCHITECTURE.md and mandates.yml': rules/AGENTS.md item 1 (read both before substantive work), <host>/AGENTS.md (§5.4 pointer to both files plus override), CLAUDE.md:3-4 ('read both before substantive work', moved verbatim to root AGENTS.md) and constraints_template.md:20 all hold it. R2, '.acf/enabled decides whether ACF is active': rules/AGENTS.md item 1 repeats the marker decision of posttooluse_gate.py:104-113 and inject_constraints.py. Only item 2 (full read_file) is disjoint. So 'disjoint' is false: this is PARTIAL_OVERLAP. The resolution is for the plugin rule to say only 'when the marker exists, read and follow the repository AGENTS.md', leaving the doctrine pointer to <host>/AGENTS.md, or to record the overlap under Single point of definition.

#### C39 — REFUTED
- evidence: `plugins/arch-compliance/hooks/approval_prompt.py:38, plugins/arch-compliance/python/acf/cli_allow.py:60, plugins/arch-compliance/python/acf/cli_approval_status.py:35`
- reasoning: Swept runtime strings for how approval happens. After the design, APPROVAL_CHANNEL_TEXT is consumed by two messages (approval.py require_approval and the posttooluse_gate notice). Three further literals still state the channel in their own words: approval_prompt.py:37-40 _DENY_REASON ('needs your answer at a permission prompt ... or run acf-allow in your own terminal'), cli_allow.py:60-62 ('or run acf-allow in a terminal outside Claude Code'), and the new §5.3 refusal ('in your own interactive terminal'). approval_prompt.py is stdlib plus acf.repo by contract, so it cannot import acf.approval (pydantic). The copy may be justified, but the spec neither records it nor pins it. cli_approval_status.py states no channel.

#### C40 — REFUTED
- evidence: `plugins/arch-compliance/tests/test_cli_allow.py:184, plugins/arch-compliance/tests/test_cli_allow.py:196, plugins/arch-compliance/tests/test_adr_skill_invariants.py:44`
- reasoning: The frontmatter, FILES and self_host widenings are real, and I found no existing version-parity test (searched tomllib, version and plugin.json in both test trees). But the new test_claude_child_session_non_interactive_still_allows_fingerprint_and_revoke re-asserts test_child_session_requires_fingerprint (:184-193: bare returns 1 with 'needs --fingerprint', then --fingerprint writes) and test_child_session_revoke_without_fingerprint (:196-203), differing only by _interactive_terminal False. Setting that in, or parametrizing, the two existing tests is the widening; a third test duplicates them. Also, test_check_installed_skills is not widened by §6; §6.3 only lists it as staying green.

#### C41 — REFUTED
- evidence: `docs/guides/SUPERPOWERS_COMPLEMENT.md:32, README.md:24, plugins/arch-compliance/hooks/constraints_template.md:4, config/architecture/adr.yml:1`
- reasoning: adr.yml (runs_dir, ledger_path) and the review.yml keys in acf-setup :150-158 carry no spec or plan directory, so no config field is duplicated. But the override contract already assigns the owner: 'Plan location ... | Host architecture + registry win' (SUPERPOWERS_COMPLEMENT.md:32, README.md:24, constraints_template.md:4). Step 6c declares the spec and plan directories in <host>/AGENTS.md instead. A host that followed the contract has them in ARCHITECTURE.md, so it gets a second declaration, and SubagentStart subagents, who receive only the ARCHITECTURE excerpt, are told it owns plan location. Step 6c also writes the gate-required condition and the active-precommit result as snapshots, which drift when the doctrine or registry changes. Resolution: declare the directories in ARCHITECTURE.md and have AGENTS.md point to it, or name AGENTS.md as owner in all three contract statements.

#### C42 — REFUTED
- evidence: `plugins/arch-compliance/skills/acf-setup/SKILL.md:252, README.md:59, docs/guides/SUPERPOWERS_COMPLEMENT.md:83, CLAUDE.md:34`
- reasoning: Swept for acf-check-diff invocations. The new sequence's first command is the pre-push command (acf-setup :252), shared and then extended with staged/worktree runs: PARTIAL_OVERLAP. Not consistent: CLAUDE.md:33-35, moved verbatim into root AGENTS.md, says run the diff gate with `--call-site ci`, and the new bullet in the same file says `--call-site precommit`. README.md:58-59 and SUPERPOWERS_COMPLEMENT.md:82-83 print a third form (staged or worktree precommit, base with ci); README :58-59 is in no §5.5 row. The trigger also varies: 'git status --porcelain is non-empty' (§4) versus 'staged or unstaged edits present' (§5.2) versus 'uncommitted changes exist' (§5.4). Step 8's known gaps (:266-269, working-tree reads under --base, stale base) are not carried. §5.5 records two other copies under Single point of definition but not this one.

#### C43 — REFUTED
- evidence: `plugins/arch-compliance/skills/acf-approve/SKILL.md:29, README.md:59, config/architecture/ARCHITECTURE.md:319, README.md:166`
- reasoning: The recipes are keyed on literal tokens (CLAUDE_*, plugin.json, 'permission prompt', 'Claude Code') and do not search the behaviours: no `acf-allow`, `own terminal`, `SubagentStart|PostToolUse`, `npm ci` or `acf-check-diff`. Redone by behaviour, sites with no row: acf-approve/SKILL.md:29 (tells the user to approve by bare `acf-allow` in their terminal, while the new step 4 prints --fingerprint) and :22 ('if the prompt is denied', which assumes a prompt); README.md:58-59 (developer check sequence); README.md:81 and :166 (PostToolUse hook presented as a gate on any harness); ARCHITECTURE.md:319-324 (the three TypeScript-install copies, naming /acf-setup step 4, which the design changes to two npm ci locations). acf-mandate:43 and :139, marketplace.json:10, action.yml, SECURITY.md and the profiles need no edit or are covered; no issue templates or CONTRIBUTING file are tracked.

#### C44 — REFUTED
- evidence: `docs/design/ARCH_COMPLIANCE_FOR_SUPERPOWERS.md:13, docs/design/ARCH_COMPLIANCE_FOR_SUPERPOWERS.md:169, docs/design/PLUGIN_SELF_HOSTING_AND_DOCTRINE.md:505, docs/design/HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md:148`
- reasoning: Searched docs/design for harness scope, CLAUDE.md, byte check and approval clauses. Unnamed: ARCH_COMPLIANCE_FOR_SUPERPOWERS.md:11 and :13 ('Claude Code marketplace plugin'; target user is a Claude Code terminal-first developer), :28, :169 (host architecture + registry own plan location, versus Step 6c's AGENTS.md); PLUGIN_SELF_HOSTING_AND_DOCTRINE.md:209 and :505 ('CLAUDE.md carries the command and points to the rule'), both outside the named :333-348; :365-366 (the marker's meaning is turning on the hooks, now widened to activating all ACF action); HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md:148 (accepted residual: whoever can run `acf-allow` can approve), which Decision 4 narrows while the header says every other decision stands. The clauses the block does name resolve as quoted.

#### C45 — SURVIVED
- evidence: `plugins/arch-compliance/tests/test_cli_approval_status.py:14, plugins/arch-compliance/tests/test_approval_prompt.py:70, plugins/arch-compliance/tests/conftest.py:18`
- reasoning: Redone by behaviour across plugins/arch-compliance/tests and tests/: cli_allow, acf-allow, runpy, sys.executable subprocesses, importlib. Importers are test_cli_allow.py:22 and test_cli_approval_status.py:14 (which also imports helpers from test_cli_allow at :20). The other hits are payload strings (test_approval_prompt.py:68-77, test_repo_paths.py:115) or message assertions. The sys.executable subprocesses I listed run hooks, `-c` snippets, cli_check_diff or pip wheel; none executes acf.cli_allow. tests/ has no hit. Both importers sit under the plugin conftest's autouse _isolated_home.

### Unanchored findings

- **blocking**: The always-on plugin rule says 'when .acf/enabled is absent, take no ACF action unless the user invokes /acf-setup', but this repository gitignores .acf/, so a linked worktree has no marker. On Antigravity the rule then forbids what the design's own root AGENTS.md requires (gate run, pre-completion acf-check-diff), and it forbids user-invoked adversarial-design-review, architecture-review and acf-approve, none of whose skills condition on the marker; the marker today switches off only the hooks.
  - evidence: `.gitignore:8 (not an extension site); docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:187; plugins/arch-compliance/skills/acf-setup/SKILL.md:188; plugins/arch-compliance/hooks/posttooluse_gate.py:104; docs/design/ADR_GATE_HOST_CONTRACT.md:109`
- **important**: The three <INSTALL_PATH> forms get three owners (root AGENTS.md, ARCHITECTURE.md Release discipline, check_installed_skills.py docstring), where the approved self-hosting spec has the session file point to the doctrine rather than restate it, and the design does not record the copies under Single point of definition.
  - evidence: `docs/design/PLUGIN_SELF_HOSTING_AND_DOCTRINE.md:345; scripts/check_installed_skills.py:5; config/architecture/ARCHITECTURE.md:292`
- **important**: Step 6c puts spec and plan directories in <host>/AGENTS.md although the published override contract (README, guide, injected constraints, approved design) names host ARCHITECTURE.md plus registry as the owner of plan location, so one value has two declared owners and SubagentStart subagents are pointed at the one that does not hold it.
  - evidence: `docs/guides/SUPERPOWERS_COMPLEMENT.md:32; docs/design/ARCH_COMPLIANCE_FOR_SUPERPOWERS.md:169; plugins/arch-compliance/hooks/constraints_template.md:4`
- **important**: Root AGENTS.md will carry two different diff-gate commands: the moved Windows note's --call-site ci and the new bullet's --call-site precommit sequence. The sequence partially duplicates the pre-push command without its known-gaps text and without a Single point of definition record.
  - evidence: `CLAUDE.md:34; plugins/arch-compliance/skills/acf-setup/SKILL.md:252; plugins/arch-compliance/skills/acf-setup/SKILL.md:266`
- **advisory**: The approval channel is still worded separately in approval_prompt.py _DENY_REASON and both cli_allow refusals. approval_prompt.py may import only the standard library and acf.repo, so a constant in acf.approval cannot be its single owner; acf.repo could be, or the copy must be recorded and pinned.
  - evidence: `plugins/arch-compliance/hooks/approval_prompt.py:37; plugins/arch-compliance/hooks/approval_prompt.py:10; plugins/arch-compliance/python/acf/cli_allow.py:60`
- **advisory**: acf-approve step 5 keeps telling the user to approve by bare `acf-allow`, which skips the fingerprint binding the new terminal branch of step 4 relies on, and its 'if the prompt is denied' condition assumes a permission prompt on harnesses that have none.
  - evidence: `plugins/arch-compliance/skills/acf-approve/SKILL.md:29; plugins/arch-compliance/skills/acf-approve/SKILL.md:22`
- **advisory**: On Windows isatty() is documented C-runtime behaviour for any character device, NUL included, so a run with stdin and stdout redirected to NUL could pass _interactive_terminal(); the residuals list only PTY allocation and direct writes. Not executed here.
  - evidence: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:147`

### Looked for but did not find

- Another runtime owner of the agent-session decision: CLAUDE_CODE_CHILD_SESSION, isatty, agent_session
- An existing version-parity test: tomllib, version, plugin.json in both test trees
- A spec or plan directory field in adr.yml, the review.yml key table or ## Post-merge: plan record, docs/plans, specs/, superpowers/
- Any subprocess, runpy or console-script execution of acf.cli_allow in either test tree
- A recorded rejection of Antigravity support or of AGENTS.md: Antigravity, AGENTS, Cursor, harness, non-goal across docs/design
- Marker-gated behaviour in the gate, audit, approve or housekeeping skills: .acf/enabled, marker
- Claude-hook assumptions in the profiles, marketplace.json and SECURITY.md that need an edit

### Relationships

- PARTIAL_OVERLAP: `plugins/arch-compliance/rules/AGENTS.md item 1` — responsibility `direct a session to read ARCHITECTURE.md and mandates.yml before work` — existing `CLAUDE.md:3`
  - resolution: One doctrine pointer in the repository's AGENTS.md; the plugin rule shrinks to 'when the marker exists, read and follow the repository's AGENTS.md' plus the read_file rule.
- PARTIAL_OVERLAP: `plugins/arch-compliance/rules/AGENTS.md marker condition` — responsibility `decide whether ACF is active in a repository` — existing `plugins/arch-compliance/hooks/posttooluse_gate.py:104`
  - resolution: Keep the marker's one meaning (automatic behaviour on or off). The rule should say 'no automatic ACF reads' when absent, never 'no ACF action', so AGENTS.md duties and user-invoked skills stay in force.
- BOUNDARY_CUT: `<host>/AGENTS.md spec and plan directories (Step 6c)` — responsibility `declare plan location` — existing `docs/guides/SUPERPOWERS_COMPLEMENT.md:32`
  - resolution: Declare the directories in host ARCHITECTURE.md with AGENTS.md pointing to it, or redraw the override contract in README, guide, constraints template and base design to name AGENTS.md as owner.
- PARTIAL_OVERLAP: `Pre-completion acf-check-diff sequence` — responsibility `state the local diff-gate command and its scope` — existing `plugins/arch-compliance/skills/acf-setup/SKILL.md:252`
  - resolution: One local-verification block in acf-setup Step 8 (base run, staged and worktree runs, known gaps, PYTHONUTF8) that pre-push uses in part and the AGENTS.md template, README and guide copy or point to; replace the Windows note's separate command, and record the unavoidable copies under Single point of definition.
- PARTIAL_OVERLAP: `APPROVAL_CHANNEL_TEXT` — responsibility `state how a user approves` — existing `plugins/arch-compliance/hooks/approval_prompt.py:38`
  - resolution: Place the wording where every message can import it (acf.repo is stdlib-only), or scope it to the two gate messages and record the cli_allow and approval_prompt literals as separate, reasoned copies.
- PARTIAL_OVERLAP: `Three <INSTALL_PATH> forms` — responsibility `define which directory the byte check compares` — existing `scripts/check_installed_skills.py:5`
  - resolution: Own the list in the script docstring or in Release discipline; AGENTS.md carries the command and points there.
- ADJACENT: `cli_allow._interactive_terminal` — responsibility `test whether stdin is a terminal` — existing `plugins/arch-compliance/hooks/inject_constraints.py:141`
  - resolution: None
  - non-merge: The hook sites ask whether JSON is waiting on stdin; the new helper asks whether a person is attached to both stdin and stdout. They have different inputs and consequences.
- SUBSUMED: `test_claude_child_session_non_interactive_still_allows_fingerprint_and_revoke` — responsibility `pin the Claude child-session modes` — existing `plugins/arch-compliance/tests/test_cli_allow.py:184`
  - resolution: Set _interactive_terminal False in (or parametrize) the existing child-session tests instead of adding a sibling.
- PARTIAL_OVERLAP: `/acf-setup Step 4 second npm ci location` — responsibility `install TypeScript detectors on a developer machine` — existing `config/architecture/ARCHITECTURE.md:319`
  - resolution: Update the recorded install-copies sentence to say step 4 may install into both the editable checkout and the Claude plugin cache, and why.

### Two-owner counts

- direct a session to the doctrine files before work (rules/AGENTS.md, host or root AGENTS.md, constraints_template.md): 3
- decide ACF activation from .acf/enabled (inject_constraints.py, posttooluse_gate.py, rules/AGENTS.md): 3
- declare plan location (host ARCHITECTURE.md by contract, host AGENTS.md by Step 6c): 2
- define INSTALL_PATH forms (AGENTS.md, ARCHITECTURE.md, check_installed_skills.py): 3
- state the approval channel in a runtime message (APPROVAL_CHANNEL_TEXT, two cli_allow refusals, _DENY_REASON): 4
- state the local diff-gate command (root AGENTS.md bullet, Windows note, Step 6c template, pre-push snippet, README block, guide block): 6
- version literal (recorded and pinned by the design): 3

### Document conflicts

- `docs/design/ARCH_COMPLIANCE_FOR_SUPERPOWERS.md:13` (contradicts): Target user: a Claude Code terminal-first developer
- `docs/design/ARCH_COMPLIANCE_FOR_SUPERPOWERS.md:169` (contradicts): Host architecture + registry override Superpowers generic defaults for plan location
- `docs/design/PLUGIN_SELF_HOSTING_AND_DOCTRINE.md:505` (contradicts): `CLAUDE.md` carries the command and points to the rule
- `docs/design/PLUGIN_SELF_HOSTING_AND_DOCTRINE.md:365` (contradicts): the marker turns on both hooks for this repository
- `docs/design/CHECK_DIFF_HOST_WIRING.md:301` (restates): acf-check-diff --base "origin/<default-branch>" --repo . --call-site precommit

## hardening

### Claim verdicts

#### C46 — REFUTED
- evidence: `plugins/arch-compliance/python/acf/cli_allow.py:54; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:218`
- reasoning: Executed read-only on this Windows machine (Python 3.13.2): a child with stdin=DEVNULL and stdout=DEVNULL reports (sys.stdin.isatty(), sys.stdout.isatty()) == (True, True); stdin=DEVNULL with piped stdout reports (True, False). On win32, the only platform the probe recorded, NUL is a character device, so isatty on both streams is not evidence of a terminal. An agent command with output sent to NUL (or /dev/null in Git Bash) on a harness that attaches NUL to stdin passes the gate and reaches write_approval at cli_allow.py:90 with no human. This needs no PTY, so it is outside the spec's 'determined agent' residual. The alternatives in the claim (typed confirmation, opening the console device) are weighed nowhere: section 2.1 only compares hook models A/B/C. The producer (an approval written with no human answer) is real; the chosen predicate does not characterise it.

#### C47 — SURVIVED
- evidence: `plugins/arch-compliance/skills/acf-setup/SKILL.md:250; plugins/arch-compliance/python/acf/cli_check_diff.py:119; plugins/arch-compliance/hooks/posttooluse_gate.py:185`
- reasoning: Deterministic gates exist without a vendor hook: the pre-push snippet and acf-check-diff exit 1 on BLOCK. build-plugins.md states that non-zero hook exits fail open, so the existing exit-2 hooks cannot be reused. Rejection of B and C is written in section 2.1 and is the user's decision. The residual (per-edit feedback) is declared.

#### C48 — REFUTED
- evidence: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:1; plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:1; docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:36`
- reasoning: (1) The rule orders the agent to use 'read_file', but Antigravity's documented file-reading tool is 'view_file' (hooks.md 'Supported tools' lists view_file, list_dir, grep_search and others, and has no read_file tool; build-plugins.md and subagents.md allowlists use view_file). 'read_file' is a permission resource (permissions.md action table). (2) The producer is two SKILL.md bodies over 24,000 bytes. Moving about 2 KB and 4.6 KB into supporting files, as the gate skill already does with reviewers/ and claims/, removes the state. That alternative is never weighed: Decision 5's only reason is that the files stay untouched, and a split would not break gate-prose-names-no-host. (3) No test bounds body size, so a third oversized skill is not caught. (4) No recorded run shows an agent re-reading a truncated body; the probe's rule text does not contain this item.

#### C49 — SURVIVED
- evidence: `pyproject.toml:3; plugins/arch-compliance/.claude-plugin/plugin.json:3; CLAUDE.md:1`
- reasoning: The version literal must be a literal in files read by separate external loaders, so a parity test (fail loud) is the strongest practical rung short of generating the files. git grep finds no existing test of it. The single-source test protects a real one-owner collapse (CLAUDE.md to AGENTS.md).

#### C50 — SURVIVED
- evidence: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:16; docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:30`
- reasoning: Fetched the served schema: required [name], additionalProperties false, name pattern ^[a-zA-Z0-9_-]+$, and the 20 listed keys present; author accepts an object with name. build-plugins.md states .antigravity-plugin/plugin.json is accepted and takes precedence. The probe validated the identical manifest from that path.

#### C51 — SURVIVED
- evidence: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:19; docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:99`
- reasoning: build-plugins.md: keep skills/ and rules/ at <plugin-root> whichever manifest location is used; rules/AGENTS.md is always-on with no frontmatter. customization-discovery.md accepts a plugin folder whose manifest is in .antigravity-plugin/, and plugins.json entries load plugins the same way. The loader-equivalent validate counted 1 rule and 7 skills with that layout. No live load of either install form was recorded.

#### C52 — REFUTED
- evidence: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:45; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:185`
- reasoning: The exit code, the counts and the hooks.json warning hold, and the manifest matches. But PROPOSED_RULE (lines 45-51) is a different text from the section 5.1 rule: different heading and no item 2 (the full-skill-read rule that Risk row 3 depends on). The recorded validation therefore does not cover the section 5.1 rule.

#### C53 — SURVIVED
- evidence: `plugins/arch-compliance/.claude-plugin/plugin.json:2; docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:16`
- reasoning: customization-discovery.md: an entries path is a folder scanned one level deep; absolute paths work in personal manifests under ~/.gemini/config/; ~ is not expanded; a plugin manifest may sit in .antigravity-plugin/; the page is available on App, CLI, IDE extensions and IDE. plugins/ contains arch-compliance directly. The changelog's containment restriction applies to workspace .agents/plugins.json, not the personal file.

#### C54 — UNPROVEN
- evidence: `scripts/check_installed_skills.py:35; docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:104`
- reasoning: The staging path and skills/ layout are documented (plugins.md list --json path). Byte-identity of an installed copy is stated by no fetched doc and was not probed: the probe runs only 'plugin validate', never 'plugin install'. No arch-compliance install exists under ~/.gemini/config/plugins on this machine to compare. An install mutates, so I did not run one.

#### C55 — REFUTED
- evidence: `scripts/check_installed_skills.py:24; scripts/check_installed_skills.py:36`
- reasoning: REPO_ROOT is derived from the script's own location. Run from the registered clone, <entry-path>/arch-compliance resolves to the same files as clone/plugins/arch-compliance, so filecmp compares each file with itself and cannot return 1. The linked-worktree case is meaningful; the registered-clone case is vacuous, and the spec states neither that nor a skip. Also, docs allow an entries path to be the plugin folder itself, for which <entry-path>/arch-compliance is wrong; the spec's own example gives '<main-clone>/plugins/arch-compliance' for the composed path.

#### C56 — REFUTED
- evidence: `plugins/arch-compliance/python/acf/cli_allow.py:67; plugins/arch-compliance/python/acf/cli_allow.py:90`
- reasoning: The replacement fits before resolve_repo (line 67) and leaves the Claude branch's behaviour unchanged. But 'returns 1 in all three modes non-interactively' is false on Windows: a subprocess with NUL stdin and NUL stdout gives isatty() == True for both (executed), so the elif is skipped and write_approval is reached.

#### C57 — SURVIVED
- evidence: `plugins/arch-compliance/tests/test_approval.py:208; plugins/arch-compliance/hooks/posttooluse_gate.py:157; plugins/arch-compliance/tests/test_hooks.py:559`
- reasoning: Line 135 imports from acf.approval inside _gate's try, before the notice is built. test_approval pins the head through 'rows: h0, h1. ' plus acf-allow, acf-approve and --trusted-checkout; test_hooks pins the notice head and acf-approve. Grep over *.py finds no test pinning the replaced channel phrase in either of these two messages.

#### C58 — SURVIVED
- evidence: `plugins/arch-compliance/tests/conftest.py:18; plugins/arch-compliance/tests/test_cli_allow.py:22; pyproject.toml:26`
- reasoning: monkeypatch.setattr with a dotted string imports acf.cli_allow (importable through pytest pythonpath) and sets the module global; main resolves _interactive_terminal at call time. Test modules are imported at collection, before function-scoped autouse fixtures, so the real helper binds first. fresh_host_loader pops only host modules.

#### C59 — SURVIVED
- evidence: `plugins/arch-compliance/tests/test_cli_allow.py:28; plugins/arch-compliance/tests/test_cli_allow.py:154; plugins/arch-compliance/tests/test_cli_allow.py:160; plugins/arch-compliance/tests/test_cli_allow.py:139; plugins/arch-compliance/tests/test_hooks.py:545`
- reasoning: PY_DIR, _current and _store_bytes exist; the PYTHONPATH subprocess pattern exists at 138-146; before the change the subprocess writes an approval and returns 0. Two details of the claim are loose but not needed: there is no named approved-repo helper (use _repo plus main), and stdin without an explicit argument can report as a TTY on Windows when it is NUL. The test still refuses because stdout is a pipe. That also means the test cannot catch the NUL/NUL hole.

#### C60 — SURVIVED
- evidence: `plugins/arch-compliance/tests/test_adr_skill_prose.py:31; plugins/arch-compliance/tests/test_adr_skill_prose.py:63; plugins/arch-compliance/tests/test_adr_skill_invariants.py:44; tests/test_self_host.py:20`
- reasoning: Ran yaml.safe_load on all seven SKILL.md frontmatters: every name equals its directory and every description is non-empty. The section 5.1 rule text contains no FORBIDDEN literal. FILES is used by the existence and FORBIDDEN tests only. test_self_host has ROOT available for the string assertions.

#### C61 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_check_diff.py:94; plugins/arch-compliance/python/acf/cli_check_diff.py:102; plugins/arch-compliance/python/acf/cli_check_diff.py:135`
- reasoning: The 'selects no active' refusal is raised after the registry loads and before require_approval and before any git diff, so it is independent of commits and distinguishable from approval refusals and findings. Step 4 installs acf and Step 5 writes the registry before 6c. A registry load refusal is worded differently, though 'any other result' would misclassify it, as it does in Step 8 today.

#### C62 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/detectors/typescript_bridge.py:20; plugins/arch-compliance/skills/acf-setup/SKILL.md:75; plugins/arch-compliance/hooks/posttooluse_gate.py:41`
- reasoning: parents[3] of typescript_bridge.py is plugins/arch-compliance, so the editable install resolves <acf-checkout>/plugins/arch-compliance/detectors/typescript, and _npm_ci_hint prints that same root. The hook inserts its own plugin's python/ first, which justifies the second npm ci. The named directories are documented locations (plugins.md manual installation).

#### C63 — SURVIVED
- evidence: `plugins/arch-compliance/tests/test_approval_prompt.py:175; plugins/arch-compliance/skills/acf-setup/SKILL.md:25; tests/test_acf_setup_wiring.py:15`
- reasoning: ASK_RULE matches only backticked Bash(...), PowerShell(...) and Edit(...); the new read_file(...) text does not match. The wiring test needs exactly one sh block naming ACF_PREPUSH_OPTIONAL, which Step 7 edits do not touch.

#### C64 — REFUTED
- evidence: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:139; docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:144; docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:262`
- reasoning: The drive-prefixed variant also failed: 'Command failed to run: connecting to sandbox server: EOF', child_result null. At most it passed the path-format check. Nothing ran in the sandbox, and the command was only 'echo probe', never acf-check-diff or acf-approval-status. The spec's cited range stops at line 137, before the failing drive-letter variant at 139-148. permissions.md also says Windows drive letters are stripped, which is unreconciled. The mitigation is shown to work by no evidence.

#### C65 — REFUTED
- evidence: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:216; plugins/arch-compliance/python/acf/cli_check_diff.py:119`
- reasoning: I ran both --base origin/main commands under Git Bash on the clean branch: 'No findings.', exit 0 for ci and precommit. But the new bullet is for hookless harnesses, and on win32 the probe drives Antigravity run_command with PowerShell syntax ('& "python" child_probe.py'). Executed in PowerShell, the specified 'PYTHONUTF8=1 python ...' fails with CommandNotFoundException: The term 'PYTHONUTF8=1' is not recognized. The text is not runnable as written in the shell of the harness it targets.

#### C66 — SURVIVED
- evidence: `scripts/check_installed_skills.py:47; pyproject.toml:3; plugins/arch-compliance/.claude-plugin/plugin.json:3`
- reasoning: differing_files on an external copy returns an empty list (exit 0) and a one-byte edit yields exit 1. Version lines sit at pyproject:3 and plugin.json:3, and the section 5.1 manifest puts version on its fifth line. Acceptance 4 uses capture_output, where piped stdout makes isatty False, so it exits 1; it does not exercise NUL.

### Unanchored findings

- **blocking**: _interactive_terminal() returns True on Windows for a non-interactive process whose stdin and stdout are both NUL (executed: (True, True)), so an agent redirecting output to the null device under a NUL-stdin harness approves host code with no human; the section 6.1 tests use pipes and stubs and cannot detect it.
  - evidence: `plugins/arch-compliance/python/acf/cli_allow.py:90`
- **important**: The always-on rule, and the test pinning it, name 'read_file' as a tool, but Antigravity's documented file tool is view_file and read_file is a permission resource, so the only truncation mitigation instructs use of a tool the docs do not list.
  - evidence: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:188`
- **important**: The truncation producer is left in place: no SKILL.md body is brought under 24,000 bytes and no test bounds body size, so a reader that ignores the rule silently loses the tail of the gate and housekeeping skills.
  - evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:1`
- **important**: read_store treats an inaccessible store as absent (is_file() False gives an empty store, then MISSING); the spec documents this misreport for the sandbox and adds setup guidance instead of making read_store fail loud on anything but a genuine absence.
  - evidence: `plugins/arch-compliance/python/acf/approval.py:114`
- **important**: CLAUDE_CODE_CHILD_SESSION == '1' is called positive evidence of a guarded channel but is an inheritable environment variable: a Claude child session with the plugin disabled, or another harness launched from a Claude session, carries it with no approval_prompt.py active and passes with --fingerprint or --revoke.
  - evidence: `plugins/arch-compliance/python/acf/cli_allow.py:55`
- **important**: The non-TTY premise for Antigravity rests on one default run_command mode per surface; hooks.md documents RunPersistent and RequestedTerminalID for run_command, and a persistent terminal was not probed, so 'regardless of permission preset' is unproven.
  - evidence: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:105`
- **important**: Read-only Antigravity subagents are enforced by prompt plus git status, though plugin agents/<name>.md files support a tools allowlist (build-plugins.md shows a read-only reviewer); that rung is unmentioned, and git status cannot see commits, stashes or writes outside the tree.
  - evidence: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:205`
- **important**: The AGENTS.md and acf-setup pre-completion commands use the POSIX env prefix PYTHONUTF8=1, which fails as CommandNotFound in PowerShell, the shell syntax the probe uses for Antigravity on Windows.
  - evidence: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:216`
- **advisory**: The doctrine's mismatch remedy (reinstall from the clone, restart the session) does not fit a live-clone registration, where nothing is installed; the spec adds the live-clone INSTALL_PATH without a remedy for it.
  - evidence: `config/architecture/ARCHITECTURE.md:294`

### Looked for but did not find

- Other production callers of write_approval outside cli_allow.py (grep over plugins *.py: lines 90 and 106 only; the rest are tests)
- Any test pinning the old approval-channel wording of require_approval or the PostToolUse notice: none found
- Any existing version-parity test that the new one would duplicate: none found
- Any *.py module under plugins/ importing acf.cli_allow beyond test_cli_allow.py and test_cli_approval_status.py: none found
- A recorded agy plugin install or a successful sandboxed command in the probe output: none
- Traced and cleared: conftest default patch (test-only), FILES append in test_adr_skill_prose, SKILLS.iterdir frontmatter widening

### Mechanism traces

- **_interactive_terminal() refusal in acf-allow**
  - invalid state: an approvals.json entry whose write was not preceded by a human answer (a prompt or a person at a terminal)
  - producer: `plugins/arch-compliance/python/acf/cli_allow.py:90`
  - rung 3 (highest applicable 3); repairs=False
  - hardening rejected because: Section 2.1 option A: closes 'the default-allow gap across Antigravity and other unhooked harnesses without depending on undocumented vendor env vars'; typed confirmation and console-device alternatives are not discussed
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:218`
- **APPROVAL_CHANNEL_TEXT shared constant**
  - invalid state: require_approval and the PostToolUse notice name different approval channels
  - producer: `plugins/arch-compliance/hooks/posttooluse_gate.py:160`
  - rung 2 (highest applicable 2); repairs=False
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:243`
- **rules/AGENTS.md item 2 (full skill reads)**
  - invalid state: SKILL.md body length in bytes > 24000, so the loaded body is a strict prefix of the file
  - producer: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:1`
  - rung 5 (highest applicable 1); repairs=True
  - hardening rejected because: Decision 5: the four skill directories 'remain untouched, preserving plugin.gate-prose-names-no-host' (gives no reason against shortening or splitting)
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:188`
- **rules/AGENTS.md item 1 (repository activation)**
  - invalid state: an Antigravity session in a repository with .acf/enabled whose context lacks config/architecture doctrine
  - producer: `plugins/arch-compliance/skills/acf-setup/SKILL.md:306`
  - rung 5 (highest applicable 5); repairs=False
  - hardening rejected because: Section 2.1: hook injection rejected as exceeding the minimal AI-tool-specific wiring goal; external harness boundary
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:187`
- **Pre-completion acf-check-diff sequence in host and root AGENTS.md**
  - invalid state: a branch claimed complete whose committed, staged, worktree or untracked files contain a Tier-1 finding
  - producer: `plugins/arch-compliance/skills/acf-setup/SKILL.md:198`
  - rung 5 (highest applicable 3); repairs=False
  - hardening rejected because: Section 2.1 options B and C rejected: vendor-specific hook maintenance and stateful plumbing; pre-push and CI remain deterministic gates
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:201`
- **Three-way version-parity test**
  - invalid state: pyproject version != .claude-plugin version or != .antigravity-plugin version
  - producer: `pyproject.toml:3`
  - rung 3 (highest applicable 3); repairs=False
  - hardening rejected because: Section 5.5: the literal is 'read by separate external loaders: pip, Claude Code, and Antigravity'
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:334`
- **Manifest schema-key and layout test**
  - invalid state: a hand-authored manifest key outside the served schema properties, or a hooks.json/plugin.json at the plugin root
  - producer: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:30`
  - rung 3 (highest applicable 3); repairs=False
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:333`
- **CLAUDE.md as @AGENTS.md with single-source test**
  - invalid state: CLAUDE.md and AGENTS.md carry differing session-process rules
  - producer: `CLAUDE.md:1`
  - rung 2 (highest applicable 2); repairs=False
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:336`
- **Live-clone INSTALL_PATH for the byte check**
  - invalid state: gate-skill bytes in the working checkout differ from the bytes Antigravity loads
  - producer: `scripts/check_installed_skills.py:24`
  - rung 3 (highest applicable 3); repairs=False
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:198`
- **Sandbox read_file grant guidance for the approval store**
  - invalid state: approvals.json exists but is unreadable to the process, and read_store returns an empty store
  - producer: `plugins/arch-compliance/python/acf/approval.py:114`
  - rung 5 (highest applicable 3); repairs=False
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:280`
- **git status --porcelain verification of Antigravity self subagents**
  - invalid state: the working tree differs after a subagent briefed as read-only has run
  - producer: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:205`
  - rung 5 (highest applicable 1); repairs=False
  - hardening rejected because: Section 4: Antigravity has no 'per-call tool-name allowlists'; plugin-bundled agents with a tools allowlist are not considered
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:151`

## Claims

- **C1** [premise] [load-bearing]: The package exposes four console entry points, acf.repo owns host layout constants, and acf.judge supports anthropic and gemini, so the core engine runs without Claude-specific API calls.
  - spec citation: `pyproject.toml:18-22`
- **C2** [premise] [load-bearing]: This repository has no root AGENTS.md, its session-process overrides live in CLAUDE.md:1-40, and /acf-setup writes no AGENTS.md into a host.
  - spec citation: `CLAUDE.md:1-40`
- **C3** [premise] [load-bearing]: Antigravity loads workspace rules from AGENTS.md, GEMINI.md or .agents/rules/ and does not load CLAUDE.md. External: https://antigravity.google/docs/rules.md
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:79`
- **C4** [premise] [load-bearing]: acf's TypeScript bridge resolves its pack relative to the installed acf package, so acf-check-diff uses the editable checkout's pack, while posttooluse_gate.py imports acf from its own plugin copy.
  - spec citation: `plugins/arch-compliance/python/acf/detectors/typescript_bridge.py:20`
- **C5** [premise] [load-bearing]: cli_allow.main proceeds to resolve_repo and write_approval whenever CLAUDE_CODE_CHILD_SESSION is not '1', with no check that a human terminal is attached.
  - spec citation: `plugins/arch-compliance/python/acf/cli_allow.py:54-90`
- **C6** [premise] [load-bearing]: The committed probe records stdin, stdout and stderr as non-TTY for agent-run commands in Antigravity App hub-2.35.0 and in agy 1.4.12 headless runs, and those two recordings were produced by the committed script as described.
  - spec citation: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out`
- **C7** [premise] [load-bearing]: Section 4: _interactive_terminal() stops non-adversarial agent subprocesses across Antigravity's surfaces (App, CLI including interactive CLI, IDE and IDE extensions) whatever the permission preset. The evidence covers the App and headless agy only: check whether the other surfaces attach a terminal.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:147`
- **C8** [premise] [load-bearing]: Section 4: _interactive_terminal() also stops non-adversarial agent subprocesses on other unhooked Agent-Skills harnesses (for example Codex, Cursor, Gemini CLI), i.e. those harnesses run agent commands without a pseudo-terminal.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:147`
- **C9** [premise] [load-bearing]: CLAUDE_CODE_CHILD_SESSION is unset in commands an Antigravity agent starts, and is set to '1' by Claude Code for its shell subprocesses, so the first branch of the gate is reached only behind approval_prompt.py. Include the case of Antigravity or another harness started from a Claude Code subprocess, and Claude Code with the plugin's hooks not loaded.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:128`
- **C10** [premise]: Antigravity hook failures are ignored (fail open), and PostToolUse expects {} with no blocking (ground for rejecting options B and C). External: https://antigravity.google/docs/build-plugins.md, https://antigravity.google/docs/hooks.md
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:98`
- **C11** [premise] [load-bearing]: `agy plugin import claude` converts PreToolUse/PostToolUse hooks with Bash mapped to run_command, skips SubagentStart with a warning, and approval_prompt.py run on such a payload exits 0 silently. External: https://antigravity.google/docs/changelog.md, https://antigravity.google/docs/plugins.md
  - spec citation: `plugins/arch-compliance/hooks/approval_prompt.py:34-35`
- **C12** [premise] [load-bearing]: Section 4 deferral: direct store writes, write_approval from Python and PTY allocation on unhooked harnesses stay possible, and that matches the accepted residual quoted from HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md.
  - spec citation: `docs/design/HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md:146-151`
- **C13** [premise] [load-bearing]: Section 4 deferral: without Antigravity hooks, Tier-1 violations are caught by the pre-completion sequence (--base origin/<default> --call-site precommit, plus --mode staged and --mode worktree, after staging or inspecting untracked files). Execute or trace acf.diff: establish what each command scans and whether any state an implementer can leave (committed, staged, unstaged, untracked, both staged and unstaged) escapes the sequence.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:145`
- **C14** [premise] [load-bearing]: The sequence's two uncommitted-work commands run only the precommit rows and the same detectors as the base run, and a host whose active rows are ci-only is handled (no unrunnable requirement is written).
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:275`
- **C15** [premise]: Section 4 deferral: DEFAULT_PROVIDER='anthropic' with no cross-provider fallback is recorded at ARCHITECTURE.md:226-229; Gemini users set ACF_JUDGE_PROVIDER=gemini with GEMINI_API_KEY or GOOGLE_API_KEY.
  - spec citation: `config/architecture/ARCHITECTURE.md:226-229`
- **C16** [premise]: Section 9 deferral: the typescript_bridge UTF-8 fix is already tracked as follow-up 1 in PLUGIN_SELF_HOSTING_AND_DOCTRINE.md section 9 and would allow dropping PYTHONUTF8=1.
  - spec citation: `docs/design/PLUGIN_SELF_HOSTING_AND_DOCTRINE.md`
- **C17** [premise] [load-bearing]: Claude Code's @AGENTS.md import in CLAUDE.md works on builds older than v2.1.277, raises no external-import prompt, and AGENTS.md is not read twice. External: https://code.claude.com/docs/en/memory.md
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:122`
- **C18** [premise] [load-bearing]: Section 3 Decision 5 deferral: the four gate, audit and housekeeping skills can stay unchanged. Each dispatch step of each skill (tool allowlists, auditor_model, superpowers:dispatching-parallel-agents, reading each payload as the dispatch call's return value) is executable on Antigravity under the documented mapping (research / self / define_subagent, git status verification).
  - spec citation: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:196-206`
- **C19** [premise] [load-bearing]: Antigravity's subagent facts as stated hold: invoke_subagent and define_subagent parameters and Model values, research is read-only with no shell, self clones the caller's tools. External: https://antigravity.google/docs/subagents.md
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:150`
- **C20** [premise]: Two skill bodies (25,901 and 28,548 bytes) exceed Antigravity's 24,000-byte skill-body load limit and the other five do not.
  - spec citation: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:34-42`
- **C21** [premise] [load-bearing]: Under Antigravity's Default and Auto sandbox, the editable acf checkout, the virtualenv, a linked worktree's git common directory and <home>/.acf/approvals.json are inaccessible, and a hidden store reads as MISSING. External: https://antigravity.google/docs/sandbox.md
  - spec citation: `plugins/arch-compliance/python/acf/approval.py:114-115`
- **C22** [premise]: The file and line citations in sections 1, 5.3, 5.4 and 5.5 hold the content the spec attributes to them at f509fe9, including the README, SECURITY, ARCHITECTURE and SUPERPOWERS_COMPLEMENT ranges and the quoted 'from' texts.
  - spec citation: `README.md:116-163`
- **C23** [root_cause] [load-bearing]: On Antigravity (or another unhooked harness) an agent following acf-approve step 4 can write ~/.acf/approvals.json with no human prompt, because cli_allow checks only CLAUDE_CODE_CHILD_SESSION and the PreToolUse guard does not load there; this violates the trust boundary at ARCHITECTURE.md:180-188.
  - spec citation: `config/architecture/ARCHITECTURE.md:180-188`
- **C24** [root_cause] [load-bearing]: The five named gaps are what prevents installing and running ACF + Superpowers on Antigravity and generic AGENTS.md / Agent-Skills harnesses. Check whether other Claude-only surfaces exist that the design neither changes nor documents.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:69`
- **C25** [deletion] [load-bearing]: Replacing CLAUDE.md's 40 lines with '@AGENTS.md' breaks no consumer (test, script, hook, skill, doctrine, workflow) and loses no content.
  - spec citation: `CLAUDE.md:1-40`
- **C26** [deletion] [load-bearing]: Removing the default-allow path from acf-allow outside Claude Code breaks no supported caller: no documented, scripted, CI or test use runs it non-interactively outside plugins/arch-compliance/tests, and a person in an ordinary terminal on each supported OS (including Git Bash / MinTTY on Windows, IDE integrated terminals and remote shells) satisfies _interactive_terminal().
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:129`
- **C27** [deletion]: Dropping ' (Claude Code)' from the Claude plugin.json description and renaming two test functions breaks no consumer.
  - spec citation: `plugins/arch-compliance/.claude-plugin/plugin.json:3-4`
- **C28** [mandate] [load-bearing]: The design conforms to ## Single point of definition: rules/AGENTS.md and <host>/AGENTS.md own disjoint concerns, and the recorded copies (version literal, override sentence) are permitted copies under that section.
  - spec citation: `config/architecture/ARCHITECTURE.md:304-306`
- **C29** [mandate] [load-bearing]: The replacement trust-boundary text of section 5.5 is accurate against the code of section 5.3 and the hook, and approval remains the user's act.
  - spec citation: `config/architecture/ARCHITECTURE.md:180-193`
- **C30** [mandate] [load-bearing]: The design satisfies ## Release discipline: version bump, byte check with the three <INSTALL_PATH> forms, tag duty, and the replacement for the 'No row' line.
  - spec citation: `config/architecture/ARCHITECTURE.md:288-300`
- **C31** [mandate]: Leaving the four gate skill directories unchanged preserves plugin.gate-prose-names-no-host, and adding rules/AGENTS.md to the checked prose (with the mandates.yml:193 title edit) is consistent with ## Prose names no host.
  - spec citation: `config/architecture/ARCHITECTURE.md:239-247`
- **C32** [mandate]: The spec honours ## No completeness claims: its every/all/only statements carry recipes or are normative.
  - spec citation: `config/architecture/ARCHITECTURE.md:265-273`
- **C33** [mandate]: The cli_allow change satisfies ## Fail loud and ## No shims.
  - spec citation: `config/architecture/ARCHITECTURE.md:26-44`
- **C34** [mandate]: The design satisfies ## Live consumers (every new element has one).
  - spec citation: `config/architecture/ARCHITECTURE.md:257-261`
- **C35** [mandate] [load-bearing]: The design satisfies ## Declared, never defaulted: the host spec and plan directories and the default branch written into <host>/AGENTS.md are declared by the user, not defaulted or duplicated from another declaration.
  - spec citation: `config/architecture/ARCHITECTURE.md:195-235`
- **C36** [mandate]: The design complies with ## POSIX paths, ## One owner for host paths, ## Declared text decoding and ## High-frequency misses.
  - spec citation: `config/architecture/ARCHITECTURE.md:57-66`
- **C37** [shape_fit] [load-bearing]: The terminal check extends the one agent-session decision in cli_allow.main; no second owner of that decision or existing TTY helper is created.
  - spec citation: `plugins/arch-compliance/python/acf/cli_allow.py:54-65`
- **C38** [shape_fit] [load-bearing]: rules/AGENTS.md owns a concern disjoint from <host>/AGENTS.md, inject_constraints.py with its template, README, acf-setup and the gate skill.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:118`
- **C39** [shape_fit] [load-bearing]: APPROVAL_CHANNEL_TEXT is the single statement of the approval channel among the messages that state it (approval.py, posttooluse_gate.py, cli_allow.py, approval_prompt.py, cli_approval_status.py), and no message is left stating the channel another way.
  - spec citation: `plugins/arch-compliance/python/acf/approval.py:84-88`
- **C40** [shape_fit]: The tests of section 6 widen existing shapes and duplicate none: test_adr_skill_invariants, test_adr_skill_prose FILES, test_check_installed_skills, test_self_host, and test_antigravity_plugin.py as the only new module.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:328`
- **C41** [shape_fit] [load-bearing]: /acf-setup Step 6c extends existing steps and creates no second declaration of the spec-gate requirement or host values: host doctrine stays the one owner, and spec/plan directories have no existing declaration elsewhere (for example config/architecture/adr.yml or review.yml).
  - spec citation: `plugins/arch-compliance/skills/acf-setup/SKILL.md:93-210`
- **C42** [shape_fit]: The pre-completion acf-check-diff sequence is stated consistently, and its repetition (root AGENTS.md, the Step 6c template, SUPERPOWERS_COMPLEMENT, README) is not a partial duplicate of the existing pre-push snippet and Step 8 text with a different scope.
  - spec citation: `plugins/arch-compliance/skills/acf-setup/SKILL.md:250-259`
- **C43** [sweep] [load-bearing]: Section 5.5's recipes and table find the surfaces needing a change. Redo by behaviour: live prose or messages that say how approval happens, name installed_plugins.json, list version-bumped files, or assume Claude hooks (including acf-mandate, hook messages, marketplace.json, the check-diff action, profiles, issue templates and CONTRIBUTING-type files).
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:285`
- **C44** [sweep] [load-bearing]: The Supersedes block names the clauses of approved specs under docs/design/ that this design contradicts, and no other clause of those or other specs is contradicted unnamed.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:7`
- **C45** [sweep] [load-bearing]: An AST sweep finds that test_cli_allow.py and test_cli_approval_status.py are the test modules importing acf.cli_allow, both under the plugin conftest. Redo by behaviour: also subprocess, runpy, import acf.cli_allow, and console-script invocations across both test trees.
  - spec citation: `plugins/arch-compliance/tests/test_cli_allow.py:22`
- **C46** [mechanism_justification] [load-bearing]: Positive evidence (Claude Code child session with --fingerprint/--revoke, or stdin and stdout both TTYs) is the right rung for acf-allow, versus alternatives such as reading a typed confirmation from the terminal or opening the console device.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:126`
- **C47** [mechanism_justification] [load-bearing]: A prose AGENTS.md rule plus the pre-completion acf-check-diff sequence, pre-push and CI is justified over Antigravity hooks (option A over B and C).
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:97`
- **C48** [mechanism_justification] [load-bearing]: The always-on 'read SKILL.md in full with read_file' rule is the right fix for the 24,000-byte truncation, versus shortening the two skill bodies or moving detail into supporting files; it covers what an agent sees when the body is already truncated.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:134`
- **C49** [mechanism_justification]: The three-way version-parity test, the manifest/rule tests and the AGENTS.md single-source test are justified as guards.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:332`
- **C50** [implementability] [load-bearing]: Antigravity loads a manifest from <root>/.antigravity-plugin/plugin.json and the section 5.1 JSON is valid under the served schema with the key list and name pattern quoted. External: https://antigravity.google/schemas/v1/plugin.json, https://antigravity.google/docs/build-plugins.md
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:180`
- **C51** [implementability] [load-bearing]: With the manifest in .antigravity-plugin/, Antigravity discovers <root>/skills/ and loads <root>/rules/AGENTS.md as always-on with no frontmatter, for both live-clone and agy-installed plugins. External: https://antigravity.google/docs/build-plugins.md
  - spec citation: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:12-26`
- **C52** [implementability] [load-bearing]: Antigravity does not load hooks/hooks.json from the native plugin and `agy plugin validate` exits 0 with 1 rule, 7 skills, 0 hooks; the recorded validation covers the section 5.1 manifest and rule.
  - spec citation: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:29-32`
- **C53** [implementability] [load-bearing]: ~/.gemini/config/plugins.json with an absolute entries path scans one level deep and registers the live clone across App, CLI, IDE extensions and IDE. External: https://antigravity.google/docs/customization-discovery.md
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:137`
- **C54** [implementability] [load-bearing]: `agy plugin install ./plugins/arch-compliance` stages to ~/.gemini/config/plugins/arch-compliance with skills at <INSTALL_PATH>/skills/<skill>/ and byte-identical files, so check_installed_skills.py needs no code change. External: https://antigravity.google/docs/plugins.md
  - spec citation: `scripts/check_installed_skills.py:27-38`
- **C55** [implementability] [load-bearing]: The section 5.2 <INSTALL_PATH> for a live clone makes the byte check meaningful in each case it is used, including running from the registered clone itself (not a linked worktree).
  - spec citation: `scripts/check_installed_skills.py:5-10`
- **C56** [implementability] [load-bearing]: The section 5.3 replacement fits before resolve_repo, returns 1 in all three modes non-interactively without reading or writing the store, and leaves the Claude branch's behaviour unchanged.
  - spec citation: `plugins/arch-compliance/python/acf/cli_allow.py:67`
- **C57** [implementability] [load-bearing]: approval.py's require_approval and posttooluse_gate.py's notice can take APPROVAL_CHANNEL_TEXT as quoted with the listed tests staying green; posttooluse_gate.py:135 is an import from acf.approval reachable in the hook.
  - spec citation: `plugins/arch-compliance/hooks/posttooluse_gate.py:135`
- **C58** [implementability] [load-bearing]: conftest can patch 'acf.cli_allow._interactive_terminal' for every test in that tree, main looks the helper up as a module global so the patch takes effect, and _REAL_INTERACTIVE_TERMINAL can be bound at import before the fixture patches.
  - spec citation: `plugins/arch-compliance/tests/conftest.py:10-19`
- **C59** [implementability] [load-bearing]: The five section 6.1 tests can be written as stated: _store_bytes(), _current(), PY_DIR and an approved-repo helper exist in test_cli_allow.py; the subprocess test can import acf with the given PYTHONPATH and fails before the change for the stated reason; stdin is non-TTY there without an explicit stdin argument.
  - spec citation: `plugins/arch-compliance/tests/test_cli_allow.py:22`
- **C60** [implementability] [load-bearing]: The section 6.2 tests can be written as stated: yaml.safe_load parses each SKILL.md frontmatter with name equal to its directory, appending rules/AGENTS.md to FILES keeps the existence and FORBIDDEN tests passing with the section 5.1 text, and test_self_host can assert the listed strings.
  - spec citation: `plugins/arch-compliance/tests/test_adr_skill_prose.py:16-22`
- **C61** [implementability] [load-bearing]: Step 6c can decide active precommit rows from Step 8's CLI check at that point in the setup order: registry present, acf installed, git repository with or without commits, and a 'selects no active' refusal distinguishable from an approval refusal or findings.
  - spec citation: `plugins/arch-compliance/skills/acf-setup/SKILL.md:216`
- **C62** [implementability] [load-bearing]: The Step 2 and Step 4 edits are executable: an agent can locate <plugin_root> by the named directories, and <acf-checkout>/plugins/arch-compliance/detectors/typescript is the pack the installed acf resolves.
  - spec citation: `plugins/arch-compliance/skills/acf-setup/SKILL.md:38-42`
- **C63** [implementability] [load-bearing]: The five permissions.ask tokens and sh snippet survive the Step 7 edits, keeping test_approval_prompt.py:174-200 and test_acf_setup_wiring.py green.
  - spec citation: `plugins/arch-compliance/tests/test_approval_prompt.py:174-200`
- **C64** [implementability] [load-bearing]: Absolute drive-prefixed read_file(C:/Users/...) grants let a sandboxed acf-check-diff or acf-approval-status work on Windows, and the probe supports that: it shows the drive-prefixed grant passing sandbox validation while ~ and drive-less forms fail.
  - spec citation: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:115-137`
- **C65** [implementability] [load-bearing]: The root AGENTS.md pre-completion commands are runnable in this repository on a clean branch and acceptance item 2's two runs exit 0.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:361`
- **C66** [implementability]: Acceptance items 3 to 6 are checkable as written: an external copy makes check_installed_skills.py exit 0 then 1, the non-interactive cli_allow run exits 1 in all modes, and the version lines sit at the cited line numbers.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:362`
