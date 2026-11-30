# Adversarial design review — full detail

Spec: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md` @ `015a183095489b360c559b29e88ee50a1fcaaa4b`
Kinds: defect, feature
Outcome: **BLOCKED**
Claims: 67 · Reviewers: 4 · Converged: 5

## Blocking reasons

- load-bearing claim C7 (premise) is UNPROVEN: The only MinTTY evidence is the installer option line. No run records a typed line reaching native Python's readline after a stderr prompt, on any terminal named, nor isatty() False under MinTTY. The Git for Windows FAQ the spec leans on (fetched) says mintty does not present as a console to native applications and that interactive and full-screen applications will not work at all; it does not say typed lines are delivered normally. Plausible, but not established, and a lockout of Git Bash users is the reason the spec gives for rejecting option B.
- load-bearing claim C12 (premise) is REFUTED: A clean tree removes working-tree line shifts, but 'scans exactly the committed branch work' is false. (1) Executed _parse_added_lines on a three-line added hunk whose first line is '++i;': it returned {1, 2}, not {1, 2, 3}, because '+++' content falls through without advancing; the violation on line 3 escapes. A form feed inside an added line also shifts: three lines gave {1, 3, 4}. (2) changed_files uses --name-only without -z, so under git's default core.quotePath a non-ASCII path is returned quoted and tree.file() gives None, which is a silent skip (traced). (3) A stale origin ref widens the range, as the skill says. Skip-worktree and sparse-checkout files also leave git status --porcelain empty. Gitignored files add nothing to a diff.
- load-bearing claim C13 (premise) is REFUTED: The pre-completion check and pre-push select precommit rows; the PR action selects ci rows. They are the same rows only when every row declares both sites. A [ci]-only row (the shape acf-setup:275 says older hosts carry, '[ci, hook]') runs in CI and not in the pre-completion or pre-push check; a [precommit]-only row never runs in CI. All three are deterministic, but CI also passes --trusted-checkout, so it runs host code under a different approval condition. The stock profiles happen to declare both sites on every ast and guard row.
- load-bearing claim C15 (premise) is UNPROVEN: acf-setup and acf-mandate carry no blocking Claude-only dispatch, and acf-approve is edited. For housekeeping, the qualifying condition (read-only inspect subagents verified by git status --porcelain) exists only in the spec: no section 5 edit puts it in SKILL.md, whose text still tells the agent to dispatch subagents with no such check. Its steps 1 to 3 are POSIX sh ($() assignment, [ -z ], awk, sed), while the probe itself shows win32 run_command executing PowerShell syntax (& "..."). No probe ran any skill on Antigravity, so 'run across harnesses' is not established.
- load-bearing claim C18 (premise) is REFUTED: Executed. Under -X utf8, subprocess._text_encoding() is utf-8 (cp1252 without it), so the TypeScript bridge's decoding is covered. A Python child started by that process has utf8_mode 0; under PYTHONUTF8=1 the child has utf8_mode 1. So the 'any Python child process the gate starts' half is false: -X utf8 is not inherited. Narrow in this repository, whose registry has no host rows and whose gate starts only git and node, but section 5.4 also offers -X utf8 to hosts, whose host detectors may start Python children. The probe's locale.getencoding() reports cp1252 whatever the mode and shows nothing about subprocess decoding.
- load-bearing claim C21 (premise) is REFUTED: The 'off by default in the agy CLI' link is false for current versions. Fetched sandbox.md: agentMode defaults to "auto" where available in v1.5.7+, and auto enables the terminal sandbox automatically; only enableTerminalSandbox, which governs other modes, defaults to false. The spec's own probed version is 1.5.20. auto is available for personal accounts on macOS, Linux and Windows when the sandbox is available. The App preset half (Default and Auto on; unmounted paths inaccessible) and the pathlib is_file behaviour (ENOENT False, other OSErrors re-raised, read in 3.13's source) hold.
- load-bearing claim C24 (root_cause) is REFUTED: The five are real, but they are not 'the ones'. The spec treats a POSIX-only environment prefix failing in PowerShell as gap 4, yet post-merge-housekeeping, which Decision 5 declares cross-harness, is written in POSIX sh outside step 2.5 and says it runs anywhere. The probe's own win32 command uses PowerShell's call operator through run_command, which shows Antigravity's shell there is PowerShell. default_branch=$(...) fails the same way as PYTHONUTF8=1. No section 5 edit changes or documents it. Claude Code on Windows has a POSIX Bash tool, so the assumption is harness-specific.
- load-bearing claim C28 (deletion) is REFUTED: Tests and coherence hold: the required housekeeping strings survive and the ADR pieces read correctly. But the tail being moved is not only rationale. 'When NOT to use' is the only statement in the skill of three teardown exclusions: keep the workspace in mid-review, keep branches the user said to keep, and check with the user before touching worktrees owned by another node or session. Step 3 runs git push --delete, worktree remove and branch -D. The replacement pointer is at the file's end and conditional, 'Read reference.md before skipping any check above', so an agent that skips nothing is never told to read the exclusions governing a destructive step. Today they load with the body.
- load-bearing claim C30 (mandate) is REFUTED: The mandate says 'it must have exactly one canonical implementation that every call site consumes' and its breaches are 'recorded not hidden'. The pointer shape of <host>/AGENTS.md and the Release discipline owner of <INSTALL_PATH> hold. The four recorded copies do not cover what the design creates. (a) The subagent mandate-propagation rule ('pass applicable mandates from mandates.yml and ARCHITECTURE.md in implementation and review subagent briefs') is written near-verbatim into root AGENTS.md (spec :196) and into the <host>/AGENTS.md text in /acf-setup Step 6c (spec :285); recorded copy 2 is only the host-doctrine-wins pointer and copy 3 only the pre-completion check. (b) Copy 3 names Step 8 and root AGENTS.md, while the rule is also stated in <host>/AGENTS.md bullet 3 and in docs/guides/SUPERPOWERS_COMPLEMENT.md (spec table row). (c) Copy 1 records only the version literal, though the new manifest also copies name, author, homepage, repository and license from .claude-plugin/plugin.json:2-10, and the parity test pins only version between the two.
- load-bearing claim C31 (mandate) is UNPROVEN: The mechanics described match the code in substance: the child-session check and the needles are as stated. Two parts are not established. First, the replacement deletes the doctrine's normative clause 'the user's answer is the approval', the clause §1.1 uses to classify the current behaviour as a breach, and none of the listed contents of (a) or (b) restate that approval is the user's act; they describe what is prompted, blocked, and left to 'the harness's command and file permissions'. Only the acf-approve skill keeps that rule. Second, (a) ties the hook to CLAUDE_CODE_CHILD_SESSION == '1', whereas approval_prompt.py never reads that variable: it prompts on any matching tool call. It also groups the three needles together, whereas file tools match only the store file name (:58-62).
- load-bearing claim C46 (sweep) is REFUTED: Redone by behaviour. (1) approval_prompt.py:4-5 says only the user's answer at a Claude Code permission prompt lets acf-allow run. The Supersedes block supersedes that exact sentence (Decision 3 of the approval spec) and section 5.3 rewrites the cli_allow.py:4-5 copy, yet section 5.5 lists approval_prompt.py:2-13 as accurate as written. (2) ARCHITECTURE.md:311 cites acf-setup/SKILL.md:137; the edits to Steps 1, 2 and 4 precede that line and move it, and no row covers it, although :254 is handled for the gate skill. (3) test_adr_ledger.py:137-138 names SKILL.md as the home of filter_would_skip's surface list, which moves to reference.md; no row covers it. (4) Method: the four recipes contain no pattern for PYTHONUTF8, for the version literal, or for line citations into skill files (SKILL.md:<n>), so three of the claimed behaviours are not swept.
- load-bearing claim C47 (sweep) is REFUTED: Grepped docs/design for acf-allow, own terminal, confirm, stdin and PYTHONUTF8. HOST_DETECTOR_LOCAL_APPROVAL.md (cleared v4, user-approved) states the acf-allow contract: it prints, writes the approval and exits 0 (:140; Decision 6 :72), and --revoke removes the entry if present and exits 0 (:141). The later approval spec supersedes named clauses of it and says every other decision of that spec stands (:21), so this write/revoke contract is live. Outside Claude Code the design makes both exit 1 without a typed line. The Supersedes block does not name that spec at all. The approval spec's section 6.2 expectation that a matching --fingerprint writes and exits 0 (:379) is also contradicted outside a child session and unnamed, whereas that spec named superseded test expectations individually.
- load-bearing claim C59 (implementability) is UNPROVEN: The Claude, agy-install and in-place cases resolve; the changelog confirms install replaces an existing copy. The linked-worktree remedy offers 'or agy plugin install' while plugins.json still registers the main clone. Both the 'agy install' and the 'linked worktree' INSTALL_PATH cases then hold with different paths. Following the latter still compares the main clone and mismatches. Following the former passes while the session may load the other copy. The fetched docs give name-conflict precedence for skills and agents only, not for two plugins of one name, and no probe ran it, so I could not find the hook that makes this case decidable. The re-point remedy then makes the check a self-comparison.
- mandate claim C30 is REFUTED: The mandate says 'it must have exactly one canonical implementation that every call site consumes' and its breaches are 'recorded not hidden'. The pointer shape of <host>/AGENTS.md and the Release discipline owner of <INSTALL_PATH> hold. The four recorded copies do not cover what the design creates. (a) The subagent mandate-propagation rule ('pass applicable mandates from mandates.yml and ARCHITECTURE.md in implementation and review subagent briefs') is written near-verbatim into root AGENTS.md (spec :196) and into the <host>/AGENTS.md text in /acf-setup Step 6c (spec :285); recorded copy 2 is only the host-doctrine-wins pointer and copy 3 only the pre-completion check. (b) Copy 3 names Step 8 and root AGENTS.md, while the rule is also stated in <host>/AGENTS.md bullet 3 and in docs/guides/SUPERPOWERS_COMPLEMENT.md (spec table row). (c) Copy 1 records only the version literal, though the new manifest also copies name, author, homepage, repository and license from .claude-plugin/plugin.json:2-10, and the parity test pins only version between the two.
- implementability claim C59 is UNPROVEN: The Claude, agy-install and in-place cases resolve; the changelog confirms install replaces an existing copy. The linked-worktree remedy offers 'or agy plugin install' while plugins.json still registers the main clone. Both the 'agy install' and the 'linked worktree' INSTALL_PATH cases then hold with different paths. Following the latter still compares the main clone and mismatches. Following the former passes while the session may load the other copy. The fetched docs give name-conflict precedence for skills and agents only, not for two plugins of one name, and no probe ran it, so I could not find the hook that makes this case decidable. The re-point remedy then makes the check a self-comparison.

## Absorptions

- SUBSUMED: 'APPROVAL_CHANNEL_TEXT' shares responsibility 'state how approval is given in a gate message' with plugins/arch-compliance/python/acf/approval.py:192 — Both gate messages consume the constant in acf.approval, as designed.
- PARTIAL_OVERLAP: 'post-merge-housekeeping reference.md and its SKILL.md pointer 2' shares responsibility 'state the dispatch_commit_sha run-detail selection rule' with plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:357 — Shared R is the selection rule (highest (int(N), date), excluding _response_). Choose one owner, reference.md or the code comment. The pointer parenthetical collapses to a bare pointer, and the rationale prose stays private to reference.md.
- PARTIAL_OVERLAP: 'Step 8 Pre-completion check, root AGENTS.md pre-completion bullet, host AGENTS.md bullet 3' shares responsibility 'state the local diff-gate command, site and preconditions' with plugins/arch-compliance/skills/acf-setup/SKILL.md:246 — Shared R is the local diff-gate invocation (module form, base, call sites, tree precondition, site-has-rows check). Name one host declaration, for example a Local verification entry that setup writes into config/architecture/ARCHITECTURE.md, and make the AGENTS.md bullets and the Step 8 pre-completion note point to it. The pre-push wrapper keeps only its absent-command guard.
- PARTIAL_OVERLAP: 'Step 6c host AGENTS.md bullet 1' shares responsibility 'state that host doctrine overrides Superpowers defaults' with plugins/arch-compliance/hooks/constraints_template.md:4 — Shared R is the override sentence. The copy is recorded in section 5.5 as a per-loader pointer; the mandate rendering and the excerpt stay private to the template.
- PARTIAL_OVERLAP: 'plugins/arch-compliance/.antigravity-plugin/plugin.json' shares responsibility 'declare plugin name, version and description to a loader' with plugins/arch-compliance/.claude-plugin/plugin.json:3 — Shared R is name/version/description. External loaders read separate files, so the copy is recorded and version equality is pinned by test_antigravity_plugin.py; the test should compare the files and not carry a further 0.3.6 literal.
- IDENTICAL: 'root AGENTS.md' shares responsibility "own this repository's session-process rules" with CLAUDE.md:1 — CLAUDE.md becomes the @AGENTS.md import, as designed; one owner remains.

## Converged findings

- [2 reviewers: compliance, sweeper] <host>/AGENTS.md points at a local acf-check-diff verification that no setup step writes into the host.
  - evidence: `plugins/arch-compliance/skills/acf-setup/SKILL.md:214`
- [2 reviewers: compliance, sweeper] approval_prompt.py:4-5 carries the Decision 3 sentence the spec supersedes, yet is declared accurate as written.
  - evidence: `plugins/arch-compliance/hooks/approval_prompt.py:4`
- [3 reviewers: compliance, sweeper, hardening] ARCHITECTURE.md:311 cites acf-setup/SKILL.md:137, which the Step 1/2/4 edits move, with no row.
  - evidence: `config/architecture/ARCHITECTURE.md:311`
- [2 reviewers: refuter, sweeper] Requiring --call-site precommit unconditionally gives a host with only ci rows a check that always refuses.
  - evidence: `plugins/arch-compliance/skills/acf-setup/SKILL.md:216`
- [2 reviewers: compliance, sweeper] Pre-completion and gate command statements disagree on scope and call sites; the copies are not all recorded.
  - evidence: `plugins/arch-compliance/skills/acf-setup/SKILL.md:246`

## refuter

### Claim verdicts

#### C1 — SURVIVED
- evidence: `pyproject.toml:19-22; plugins/arch-compliance/python/acf/repo.py:19-42; plugins/arch-compliance/python/acf/judge.py:22-25; plugins/arch-compliance/python/acf/judge.py:89-100`
- reasoning: Opened all three. Four console scripts, host layout constants in acf.repo, PROVIDER_NAMES is anthropic and gemini with separate key resolution. The diff gate imports no judge or vendor client; the Anthropic call is confined to AnthropicProvider behind a provider choice.

#### C2 — SURVIVED
- evidence: `plugins/arch-compliance/skills/acf-setup/SKILL.md:306; plugins/arch-compliance/skills/acf-setup/SKILL.md:97-100; CLAUDE.md:6-25`
- reasoning: A glob for AGENTS.md and GEMINI.md in the tree returned nothing. CLAUDE.md holds the overrides. acf-setup's 'Paths written' list names mandates.yml, ARCHITECTURE.md, review.yml and .acf/enabled only, and a grep for AGENTS.md outside docs returned no hit.

#### C3 — SURVIVED
- evidence: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:375-380; docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:401-404; docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:466-467; docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:185-191; rules.md:17-20`
- reasoning: Fetched rules.md: workspace rules are AGENTS.md, GEMINI.md or .agents/rules/; CLAUDE.md is not listed. The probe seeds two distinct sentinels, the prompt contains neither full token, and the only completed tool recorded is run_command with no output. The CLAUDE.md negative rests on the model's self-report, but the documentation agrees.

#### C4 — SURVIVED
- evidence: `plugins/arch-compliance/hooks/posttooluse_gate.py:38-42; plugins/arch-compliance/python/acf/detectors/typescript_bridge.py:99-113; pyproject.toml:32-33`
- reasoning: _PACK_ROOT is three parents above the imported module, so the editable checkout's acf uses that checkout's pack. The hook inserts its own plugin copy's python directory at sys.path[0], ahead of an editable install, so its bridge resolves to the copy's pack.

#### C5 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_allow.py:54-92; plugins/arch-compliance/tests/test_cli_allow.py:72-80; plugins/arch-compliance/tests/test_cli_allow.py:165-170`
- reasoning: No stdin read exists on any path. After the row, store and fingerprint preconditions main writes; the cited tests pin main() returning 0 with a stored entry and no input.

#### C6 — SURVIVED
- evidence: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:265-294; docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:13-20`
- reasoning: Read the probe code: it opens os.devnull and starts a DEVNULL child, as described, and records isatty true with an empty readline. I ran Python 3.13.2 on this Windows host with an empty pipe twice and got ''. Caveat: the probe itself never tests an empty pipe, so the spec's citation of .out:13-20 for empty pipes is not supported by that record (filed separately).

#### C7 — UNPROVEN
- evidence: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:325-334 (reads install-options.txt only); searched the probe for any interactive MinTTY, PowerShell, cmd.exe or POSIX readline and found none`
- reasoning: The only MinTTY evidence is the installer option line. No run records a typed line reaching native Python's readline after a stderr prompt, on any terminal named, nor isatty() False under MinTTY. The Git for Windows FAQ the spec leans on (fetched) says mintty does not present as a console to native applications and that interactive and full-screen applications will not work at all; it does not say typed lines are delivered normally. Plausible, but not established, and a lockout of Git Bash users is the reason the spec gives for rejecting option B.

#### C8 — SURVIVED
- evidence: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:484-503; docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:140`
- reasoning: The output keys match the script's return dictionaries in order. Bytes: no BOM, 210 newlines. I recomputed all seven body sizes with the script's slices and they match. 25 files exist under skills/ and two reference.md files make the recorded 27. The run stamp 13:57 -05:00 precedes the commit at 14:01.

#### C9 — SURVIVED
- evidence: `plugins/arch-compliance/hooks/posttooluse_gate.py:185-188; hooks.md; build-plugins.md:462`
- reasoning: Fetched build-plugins.md: any non-zero exit code is logged as a hook execution error and ignored, failing open. hooks.md: PostToolUse returns an empty JSON object. The repository hook relies on exit 2 for blocking.

#### C10 — SURVIVED
- evidence: `plugins/arch-compliance/hooks/approval_prompt.py:51-64; plugins/arch-compliance/hooks/approval_prompt.py:88-91; docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:146-174; changelog.md:2266`
- reasoning: The import output shows the conversion, the SubagentStart skip and no onFailure. The payload the probe feeds is NOT Antigravity's shape: the probe uses tool_name/tool_input (antigravity_probe.py:224-227), while hooks.md documents toolCall.name and toolCall.args. Tracing the real shape: payload.get('tool_name') is None, so _subject_matches returns False and the hook exits 0 silently. The conclusion holds by trace, not by the recorded probe (filed).

#### C11 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_allow.py:54-65; plugins/arch-compliance/python/acf/approval.py:199-227; docs/design/HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md:146-151`
- reasoning: Each listed route is reachable in code: piped stdin would satisfy readline, the environment variable is the only discriminator, write_approval is importable and reads no input, and the store is an ordinary file. The spec states the residual as wider. Further instances exist (terminal send_input, HOME/USERPROFILE redirection); the spec's list should not be read as exhaustive (filed).

#### C12 — REFUTED
- evidence: `plugins/arch-compliance/python/acf/diff.py:138-149; plugins/arch-compliance/python/acf/diff.py:109-110; plugins/arch-compliance/python/acf/cli_check_diff.py:142-148; plugins/arch-compliance/skills/acf-setup/SKILL.md:269`
- reasoning: A clean tree removes working-tree line shifts, but 'scans exactly the committed branch work' is false. (1) Executed _parse_added_lines on a three-line added hunk whose first line is '++i;': it returned {1, 2}, not {1, 2, 3}, because '+++' content falls through without advancing; the violation on line 3 escapes. A form feed inside an added line also shifts: three lines gave {1, 3, 4}. (2) changed_files uses --name-only without -z, so under git's default core.quotePath a non-ASCII path is returned quoted and tree.file() gives None, which is a silent skip (traced). (3) A stale origin ref widens the range, as the skill says. Skip-worktree and sparse-checkout files also leave git status --porcelain empty. Gitignored files add nothing to a diff.

#### C13 — REFUTED
- evidence: `plugins/arch-compliance/python/acf/cli_check_diff.py:91-100; plugins/arch-compliance/skills/acf-setup/SKILL.md:271; plugins/arch-compliance/skills/acf-setup/SKILL.md:275; config/architecture/ARCHITECTURE.md:160-164`
- reasoning: The pre-completion check and pre-push select precommit rows; the PR action selects ci rows. They are the same rows only when every row declares both sites. A [ci]-only row (the shape acf-setup:275 says older hosts carry, '[ci, hook]') runs in CI and not in the pre-completion or pre-push check; a [precommit]-only row never runs in CI. All three are deterministic, but CI also passes --trusted-checkout, so it runs host code under a different approval condition. The stock profiles happen to declare both sites on every ast and guard row.

#### C14 — SURVIVED
- evidence: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:205-220; plugins/arch-compliance/skills/architecture-review/SKILL.md:185; subagents.md; hooks.md`
- reasoning: Fetched docs: subagents run asynchronously in the background, invoke_subagent specs carry Prompt/Role/TypeName/Workspace only, model is a tier (inherit, flash, pro) set on the agent definition. The skills as written require the payload as the dispatch return value and a tool allowlist and model per dispatch. Narrowly true 'as written'; alternatives the spec does not mention are filed.

#### C15 — UNPROVEN
- evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:58-69; plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:106-124; docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:395`
- reasoning: acf-setup and acf-mandate carry no blocking Claude-only dispatch, and acf-approve is edited. For housekeeping, the qualifying condition (read-only inspect subagents verified by git status --porcelain) exists only in the spec: no section 5 edit puts it in SKILL.md, whose text still tells the agent to dispatch subagents with no such check. Its steps 1 to 3 are POSIX sh ($() assignment, [ -z ], awk, sed), while the probe itself shows win32 run_command executing PowerShell syntax (& "..."). No probe ran any skill on Antigravity, so 'run across harnesses' is not established.

#### C16 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/judge.py:66-67; plugins/arch-compliance/python/acf/judge.py:92-97; plugins/arch-compliance/tests/test_judge.py:168-170; config/architecture/ARCHITECTURE.md:224-229`
- reasoning: The default is recorded in the doctrine, the environment variable is read, and GEMINI_API_KEY is preferred with GOOGLE_API_KEY accepted.

#### C17 — SURVIVED
- evidence: `docs/design/PLUGIN_SELF_HOSTING_AND_DOCTRINE.md:559-562; docs/design/PLUGIN_SELF_HOSTING_AND_DOCTRINE.md:348; config/architecture/ARCHITECTURE.md:281-286; plugins/arch-compliance/python/acf/detectors/typescript_bridge.py:120-126`
- reasoning: Follow-up 1 covers the undeclared decoding calls, and the Windows note is stated as lasting until follow-up 1 lands. The bridge is the remaining undeclared text decode on the gate's path, since run_git decodes bytes itself.

#### C18 — REFUTED
- evidence: `plugins/arch-compliance/python/acf/detectors/typescript_bridge.py:120-126; docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:296-309`
- reasoning: Executed. Under -X utf8, subprocess._text_encoding() is utf-8 (cp1252 without it), so the TypeScript bridge's decoding is covered. A Python child started by that process has utf8_mode 0; under PYTHONUTF8=1 the child has utf8_mode 1. So the 'any Python child process the gate starts' half is false: -X utf8 is not inherited. Narrow in this repository, whose registry has no host rows and whose gate starts only git and node, but section 5.4 also offers -X utf8 to hosts, whose host detectors may start Python children. The probe's locale.getencoding() reports cp1252 whatever the mode and shows nothing about subprocess decoding.

#### C19 — SURVIVED
- evidence: `memory.md:136; memory.md:394; memory.md:438; memory.md:450; CLAUDE.md:1`
- reasoning: Fetched memory.md: an @AGENTS.md import in CLAUDE.md is the documented pattern, it never makes Claude read AGENTS.md twice, and an import resolving outside the working directory shows an approval dialog the first time; a decline disables the imports permanently. The spec's scope (only subdirectory starts) is too narrow; filed.

#### C20 — SURVIVED
- evidence: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:80-131; plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:327-361; plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:36-51`
- reasoning: Recomputed from the live files: 25421/25905 and 28055/28552 before, 21500/21938 and 22129/22560 after (LF/CRLF).

#### C21 — REFUTED
- evidence: `sandbox.md:147-148; plugins/arch-compliance/python/acf/approval.py:113-115; docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:2`
- reasoning: The 'off by default in the agy CLI' link is false for current versions. Fetched sandbox.md: agentMode defaults to "auto" where available in v1.5.7+, and auto enables the terminal sandbox automatically; only enableTerminalSandbox, which governs other modes, defaults to false. The spec's own probed version is 1.5.20. auto is available for personal accounts on macOS, Linux and Windows when the sandbox is available. The App preset half (Default and Auto on; unmounted paths inaccessible) and the pathlib is_file behaviour (ENOENT False, other OSErrors re-raised, read in 3.13's source) hold.

#### C22 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/approval.py:190-196; plugins/arch-compliance/hooks/posttooluse_gate.py:157-161; plugins/arch-compliance/tests/test_approval_prompt.py:174-200; plugins/arch-compliance/tests/test_diff_cli.py:398-403; plugins/arch-compliance/skills/acf-setup/SKILL.md:246-272; config/architecture/ARCHITECTURE.md:185-188; config/architecture/ARCHITECTURE.md:300; SECURITY.md:10; CLAUDE.md:37-38`
- reasoning: Only docs changed since f509fe9 (git diff --stat). I opened the cited ranges in sections 1, 3 and 5, including the extraction boundaries and the quoted from-texts, and found the described content. After the simulated split, the verification-pass paragraph sits at 409-419 as stated.

#### C23 — SURVIVED
- evidence: `plugins/arch-compliance/skills/acf-approve/SKILL.md:21; plugins/arch-compliance/python/acf/cli_allow.py:54-92; plugins/arch-compliance/python/acf/approval.py:199-227; plugins/arch-compliance/hooks/hooks.json:4-16; docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:87-90`
- reasoning: Each link holds: step 4 tells the agent to run the command, the code's only discriminator is the variable, native plugins do not load hooks/hooks.json, and the recorded child environment has the variable null. permissions.md confirms a command allow rule removes the prompt. The doctrine sentence makes the user's answer the approval.

#### C24 — REFUTED
- evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:106-112; plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:16-18; docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:395`
- reasoning: The five are real, but they are not 'the ones'. The spec treats a POSIX-only environment prefix failing in PowerShell as gap 4, yet post-merge-housekeeping, which Decision 5 declares cross-harness, is written in POSIX sh outside step 2.5 and says it runs anywhere. The probe's own win32 command uses PowerShell's call operator through run_command, which shows Antigravity's shell there is PowerShell. default_branch=$(...) fails the same way as PYTHONUTF8=1. No section 5 edit changes or documents it. Claude Code on Windows has a POSIX Bash tool, so the assumption is harness-specific.

#### C25 — SURVIVED
- evidence: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:35-41 (as committed at 2ded815); plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:1-5; plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:1-5`
- reasoning: The current evidence file has no such record and the cited build-plugins.md does not state it (the 24,000-byte limit is documented in rules.md for rule files, and skills.md says the full SKILL.md is read). But the evidence committed at 2ded815 and 882ec67 records agy validate: 'the body is 25901 bytes; only the first 24000 are loaded' and the same for 28548. Recomputing all seven bodies, exactly those two exceed 24000.

#### C26 — SURVIVED
- evidence: `plugins/arch-compliance/tests/test_adr_skill_prose.py:31-39; plugins/arch-compliance/tests/test_review_packs.py:18; tests/test_self_host.py:56-61; CLAUDE.md:1-40`
- reasoning: Outside docs, a grep for CLAUDE.md finds only the two FORBIDDEN vocabulary lists, which do not read the file. No test, script, hook or workflow opens it. The content moves with the four declared updates.

#### C27 — SURVIVED
- evidence: `README.md:119-122; README.md:153; plugins/arch-compliance/skills/acf-approve/SKILL.md:21-29; plugins/arch-compliance/tests/test_cli_allow.py:22; plugins/arch-compliance/tests/test_cli_approval_status.py:14`
- reasoning: Grepped acf-allow and cli_allow across .github, scripts, tests, plugin and root docs. CI uses trusted-checkout. Outside plugin tests the documented uses are a person at a terminal or a Claude Code child session. Both test importers are under the plugin conftest.

#### C28 — REFUTED
- evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:493-501; plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:77-79; plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:242-252`
- reasoning: Tests and coherence hold: the required housekeeping strings survive and the ADR pieces read correctly. But the tail being moved is not only rationale. 'When NOT to use' is the only statement in the skill of three teardown exclusions: keep the workspace in mid-review, keep branches the user said to keep, and check with the user before touching worktrees owned by another node or session. Step 3 runs git push --delete, worktree remove and branch -D. The replacement pointer is at the file's end and conditional, 'Read reference.md before skipping any check above', so an agent that skips nothing is never told to read the exclusions governing a destructive step. Today they load with the body.

#### C29 — SURVIVED
- evidence: `plugins/arch-compliance/tests/test_adr_skill_invariants.py:44; plugins/arch-compliance/tests/test_adr_skill_invariants.py:79; plugins/arch-compliance/tests/test_adr_skill_prose.py:63; .claude-plugin/marketplace.json:10`
- reasoning: Grepped the three test names and the description suffix tree-wide. Outside docs/plans, docs/reviews and design docs only the definitions and the plugin.json line itself match; the marketplace description is separate text.

### Unanchored findings

- **important**: Sessions in this repository's nested linked worktrees (.worktrees/<branch>) load the main checkout's CLAUDE.md as a parent file, so its @AGENTS.md resolves outside the working directory and hits the external-import dialog even when started at the worktree root; the spec's risk and advice cover only subdirectory starts, and memory.md says a decline disables imports permanently.
  - evidence: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:131`
- **important**: The probe's approval_prompt evidence feeds tool_name/tool_input, not Antigravity's documented toolCall.name/toolCall.args, so .out:175-179 does not record what an imported hook would receive, and section 1.1's stated mechanism (tool_name equals run_command) is not what happens; the silent allow still follows because tool_name is absent.
  - evidence: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:224-227`
- **advisory**: Section 1.1 item 2 says an imported posttooluse_gate.py exits 2 on BLOCK findings under Antigravity, but with the documented payload there is no tool_input, so _collect_paths returns nothing and the hook checks no file.
  - evidence: `plugins/arch-compliance/hooks/posttooluse_gate.py:235-251`
- **important**: Section 1.1 item 5 presents as a quotation from subagents.md 'Subagents can run in the background and communicate asynchronously via a built-in messaging system'; the fetched page contains neither 'messaging system' nor 'run in the background'. Its wording is that subagents run asynchronously in the background.
  - evidence: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:93`
- **important**: The 24,000-byte load limit that justifies splitting two skills is no longer recorded in the committed evidence: the current probe validates only the post-split tree, and the cited documentation states the limit for rule files only and says skills load in full.
  - evidence: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:157-173`
- **advisory**: Section 2.1 cites .out:13-20 for failing closed on empty pipes, but the probe has no empty-pipe case; only NUL is recorded.
  - evidence: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:13-20`
- **important**: Step 6c and the Step 8 pre-completion note require --call-site precommit unconditionally, but acf-setup tells hosts not to wire a site that selects no active row and the gate refuses it with exit 1, so a host with only ci rows gets an AGENTS.md check that can never pass.
  - evidence: `plugins/arch-compliance/skills/acf-setup/SKILL.md:216`
- **important**: Residual routes not named: Antigravity's manage_task send_input can type the token into an interactive acf-allow, and redirecting HOME/USERPROFILE moves the store so neither a ~/.acf write rule nor the real store is involved; --trusted-checkout also runs host detectors locally without any approval.
  - evidence: `plugins/arch-compliance/python/acf/approval.py:106-110`
- **advisory**: The deferral of both review skills does not consider define_subagent (enable_write_tools), a custom agent's tools list, or Antigravity dynamic workflows that start agents in parallel and collect a structured result from each, all documented in the cited pages.
  - evidence: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:158`
- **advisory**: Section 8 acceptance 6 and Decision 1 report zero skill warnings, but strict validation exits 1 on the hooks/hooks.json warning; the spec never states that --strict fails.
  - evidence: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:100-128`

### Looked for but did not find

- any test, script, hook or workflow that opens CLAUDE.md
- any non-interactive acf-allow or acf.cli_allow caller in .github/, scripts/ or tests/
- a Python child process started by acf.cli_check_diff itself (only git and node)
- a host-detector row in config/architecture/mandates.yml
- an Antigravity document stating a 24,000-byte limit on SKILL.md bodies (build-plugins.md, skills.md, rules.md, plugins.md, changelog.md)
- a recorded interactive readline under MinTTY, PowerShell, cmd.exe or a POSIX terminal in the evidence directory
- a section 5 edit adding the git status --porcelain subagent check to post-merge-housekeeping
- a consumer of the '(Claude Code)' description suffix or of the renamed test functions
- a Python docstring or test that cites the moved ADR or housekeeping line ranges

## compliance

### Claim verdicts

#### C30 — REFUTED
- evidence: `config/architecture/ARCHITECTURE.md:302-307; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:196; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:285; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:315; plugins/arch-compliance/.claude-plugin/plugin.json:2-10`
- reasoning: The mandate says 'it must have exactly one canonical implementation that every call site consumes' and its breaches are 'recorded not hidden'. The pointer shape of <host>/AGENTS.md and the Release discipline owner of <INSTALL_PATH> hold. The four recorded copies do not cover what the design creates. (a) The subagent mandate-propagation rule ('pass applicable mandates from mandates.yml and ARCHITECTURE.md in implementation and review subagent briefs') is written near-verbatim into root AGENTS.md (spec :196) and into the <host>/AGENTS.md text in /acf-setup Step 6c (spec :285); recorded copy 2 is only the host-doctrine-wins pointer and copy 3 only the pre-completion check. (b) Copy 3 names Step 8 and root AGENTS.md, while the rule is also stated in <host>/AGENTS.md bullet 3 and in docs/guides/SUPERPOWERS_COMPLEMENT.md (spec table row). (c) Copy 1 records only the version literal, though the new manifest also copies name, author, homepage, repository and license from .claude-plugin/plugin.json:2-10, and the parity test pins only version between the two.

#### C31 — UNPROVEN
- evidence: `config/architecture/ARCHITECTURE.md:185-186; plugins/arch-compliance/hooks/approval_prompt.py:48-68; plugins/arch-compliance/python/acf/cli_allow.py:54-65; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:311`
- reasoning: The mechanics described match the code in substance: the child-session check and the needles are as stated. Two parts are not established. First, the replacement deletes the doctrine's normative clause 'the user's answer is the approval', the clause §1.1 uses to classify the current behaviour as a breach, and none of the listed contents of (a) or (b) restate that approval is the user's act; they describe what is prompted, blocked, and left to 'the harness's command and file permissions'. Only the acf-approve skill keeps that rule. Second, (a) ties the hook to CLAUDE_CODE_CHILD_SESSION == '1', whereas approval_prompt.py never reads that variable: it prompts on any matching tool call. It also groups the three needles together, whereas file tools match only the store file name (:58-62).

#### C32 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:290-300; scripts/check_installed_skills.py:27-38; docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:133-142; pyproject.toml:19`
- reasoning: The mandate requires a bump in plugin.json and pyproject.toml, the byte check with reinstall and restart on a mismatch, and the tag duty. The design bumps both plus the new manifest, keeps the tag duty, and gives each install form an <INSTALL_PATH> and mismatch action. The checker compares the passed path with its own clone, so skipping where the two are the same directory loses no check, and the recorded install produced an empty check_installed_skills_diff. The replacement 'No row' line claims a test only for version equality and calls the rest process rules.

#### C33 — SURVIVED
- evidence: `config/architecture/mandates.yml:192-201; plugins/arch-compliance/tests/test_adr_skill_prose.py:16-22; plugins/arch-compliance/tests/test_adr_skill_prose.py:73-79`
- reasoning: The row covers gate, housekeeping and architecture-review prose through test_adr_skill_prose.py. The moved text is already scanned in the two SKILL.md files; appending both reference.md files to FILES keeps it in the same scan. The moved lines I read carry no FORBIDDEN literal, and no fenced Python leaves SKILL.md.

#### C34 — SURVIVED
- evidence: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:443-453; docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:89-94; config/architecture/ARCHITECTURE.md:249-255`
- reasoning: The recorded split removes 327-361 (35 lines) and inserts one pointer line, so 443-453 becomes 409-419, the full verification-pass paragraph. The second extraction (474-488) follows it. No LedgerRow or LedgerAmendment field or append rule changes; only definitions prose moves.

#### C35 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:263-273; plugins/arch-compliance/tests/test_cli_allow.py:22; plugins/arch-compliance/tests/test_cli_approval_status.py:14; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:301`
- reasoning: The change table disclaims completeness and gives grep recipes. The 'two test modules importing acf.cli_allow' count re-runs to exactly those two imports. The 'every SKILL.md body' statement is normative and test-pinned, and the manifest-key statement enumerates its set. A false non-quantified accuracy statement is filed separately.

#### C36 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_allow.py:88-96; plugins/arch-compliance/python/acf/cli_allow.py:99-108; config/architecture/ARCHITECTURE.md:26-55`
- reasoning: A mismatch or EOF prints to stderr and returns 1 before write_approval. The design adds no exception handler, hasattr probe or fallback token, _revoke defaults to requiring confirmation, and digests stay bound to the bytes shown before the prompt.

#### C37 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:257-261; plugins/arch-compliance/python/acf/approval.py:190-196; plugins/arch-compliance/hooks/posttooluse_gate.py:157-161`
- reasoning: APPROVAL_CHANNEL_TEXT has two runtime consumers at these sites, and _read_confirmation is called from main and _revoke; neither is test-only.

#### C38 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:195-235; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:282-286; plugins/arch-compliance/skills/acf-setup/SKILL.md:252`
- reasoning: The three host bullets name no plan or spec directory, default branch, or row list, and Step 6c forbids them explicitly. Step 8 keeps the existing '<default-branch>' placeholder. No package default is added. Whether the pointed-to verification command is declared anywhere is filed separately.

#### C39 — SURVIVED
- evidence: `config/architecture/ARCHITECTURE.md:57-66; config/architecture/ARCHITECTURE.md:115-139; config/architecture/ARCHITECTURE.md:275-286; config/architecture/ARCHITECTURE.md:341-352; plugins/arch-compliance/python/acf/approval.py:214-227`
- reasoning: The design adds no persisted path, host-path constant, path join or runtime subprocess call. The new self-host test uses ARCH_REL and MANDATES_REL.as_posix(), and the specified text subprocess test declares encoding utf-8. I found no stdlib exception mixin, re-entered default, or reimplemented package check in the new tests.

### Unanchored findings

- **important**: The spec supersedes the decision text 'An agent may start acf-allow, and only the user's answer at a Claude Code permission prompt lets it run', yet declares approval_prompt.py:2-13, whose docstring carries that same sentence, 'accurate as written'; outside a child session a typed terminal line now lets it run.
  - evidence: `plugins/arch-compliance/hooks/approval_prompt.py:4-5; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:301`
- **important**: <host>/AGENTS.md bullet 3 points sessions at the local acf-check-diff verification 'configured in Step 8 / config/architecture/ARCHITECTURE.md', but Step 8 only prints snippets and no step writes that command into the host's ARCHITECTURE.md, whose profiles carry none, so the hookless pre-completion check names a declaration that the design never creates.
  - evidence: `plugins/arch-compliance/skills/acf-setup/SKILL.md:214; docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:286`
- **important**: The Trust boundary replacement removes the doctrine's normative clause 'the user's answer is the approval' without stating that the typed line or the prompt answer must be the user's own act, leaving no doctrine text that a piped confirmation by an agent breaches.
  - evidence: `config/architecture/ARCHITECTURE.md:185-186`
- **advisory**: The edits to /acf-setup Steps 1, 2 and 4 precede and shift the ARCHITECTURE.md Single point of definition reference to acf-setup/SKILL.md:137, but no row updates that reference.
  - evidence: `config/architecture/ARCHITECTURE.md:311`

### Looked for but did not find

- unstated_mandates is empty because the spec names every section I found governing: the Governing mandates line covers Fail loud through Post-merge where touched
- ## One base exception: no exception class added or changed, so not governing
- ## Build artifacts, ## Fail-loud ratchet, ## Façade sinks, ## FSM transitions, ## React boundaries: not touched by this design
- ## Soft fail-loud smells: the confirmation path adds no silent fallback; refusal is explicit
- ## Post-merge: the host's own declarations are unchanged and the skill's ## Host declarations heading stays in SKILL.md
- ## High-frequency misses: checked each listed item against the new code and tests

## sweeper

### Claim verdicts

#### C40 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_allow.py:99; plugins/arch-compliance/hooks/approval_prompt.py:84; plugins/arch-compliance/hooks/inject_constraints.py:140; pyproject.toml:19`
- reasoning: Searched every .py file for input(, stdin, readline, isatty, getpass and CLAUDE_CODE_CHILD_SESSION. The only runtime reader of CLAUDE_CODE_CHILD_SESSION is cli_allow.main, and the design binds it once and passes the result to _revoke. The only other stdin readers are the hooks' JSON payload readers and cli_check_llm's diff reader. None of them confirms anything, so there is no existing confirmation helper to fork. acf-allow has one console entry. approval_prompt.py decides whether the tool call prompts, which is a different decision at a different boundary.

#### C41 — SURVIVED
- evidence: `plugins/arch-compliance/hooks/constraints_template.md:9; plugins/arch-compliance/skills/acf-setup/SKILL.md:134; docs/guides/SUPERPOWERS_COMPLEMENT.md:34`
- reasoning: The injected payload is the rendered mandate rows, the architecture excerpt and the enforcement expectations. The three AGENTS.md bullets declare no row, no spec/plan path and no base ref. The host-wins sentence is a copy of constraints_template.md:4-5 and is recorded in section 5.5 as an intentional pointer copy. Step 6c reuses the ask-before-replace shape of Steps 5, 6 and 6b. One bullet's pointer target is not created by any step; that is filed as an unanchored finding, because it is not a second declaration.

#### C42 — SURVIVED
- evidence: `plugins/arch-compliance/hooks/posttooluse_gate.py:160; plugins/arch-compliance/python/acf/approval.py:193; plugins/arch-compliance/hooks/approval_prompt.py:38; plugins/arch-compliance/python/acf/cli_allow.py:61`
- reasoning: Searched plugins/ for permission prompt, own terminal, outside Claude Code and acf-allow. The runtime message literals stating a channel are the two gate messages, which become consumers of the constant, plus approval_prompt.py:38-39 and cli_allow.py:60-62. Both of those are recorded. The remaining hits are docstrings, the hooks.json description and test expectations.

#### C43 — REFUTED
- evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:357; plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:383; docs/design/POST_MERGE_HOST_STEPS.md:109`
- reasoning: The dispatch_commit_sha selection rule stays in SKILL.md in the code comment (357-361) and moves to reference.md (383-387). Pointer 2 in section 5.4 then restates it again: highest (int(N), YYYY-MM-DD) excluding _response_ files. After the change one rule has three statements across two files, one of them newly written by this design. No test needs the parenthetical, because dispatch_commit_sha, _response_ and (int(N), are all satisfied by the retained code block. The fix is a bare pointer to reference.md, with the code comment either pointing there or being the owner.

#### C44 — SURVIVED
- evidence: `plugins/arch-compliance/tests/test_adr_skill_invariants.py:44; plugins/arch-compliance/tests/test_adr_skill_prose.py:63; plugins/arch-compliance/tests/test_cli_allow.py:184; plugins/arch-compliance/tests/test_hooks.py:545; tests/test_self_host.py:56`
- reasoning: Searched both test trees for plugin.json, pyproject, version, frontmatter, stdin confirmation and CLAUDE.md content assertions. No existing test owns version parity, the Antigravity manifest, a body-size bound or a stdin confirmation. The frontmatter, file-set, prose, child-session and notice checks are widened in place.

#### C45 — REFUTED
- evidence: `plugins/arch-compliance/skills/acf-setup/SKILL.md:252; plugins/arch-compliance/skills/acf-setup/SKILL.md:216; README.md:58; docs/guides/SUPERPOWERS_COMPLEMENT.md:82; CLAUDE.md:38`
- reasoning: Compared the stated commands after the change. Scope: the root AGENTS.md bullet requires precommit and ci, its Windows note gives ci alone, and Step 8 pre-completion, section 4 and section 7 give precommit alone (section 7 attributes the precommit-only command to this repository's AGENTS.md as well). Preconditions: the pre-completion forms require an empty git status, while pre-push (by its recorded gaps), the Windows note and the README/guide staged/worktree commands do not. Command: pre-push uses the acf-check-diff console script with no utf8 form, while the others use python -X utf8 -m. The SKILL.md:216 rule not to wire a site with no active row is not carried into the AGENTS.md bullet, so a ci-only host is told to run a site that refuses with exit 1.

#### C46 — REFUTED
- evidence: `plugins/arch-compliance/hooks/approval_prompt.py:4; config/architecture/ARCHITECTURE.md:311; plugins/arch-compliance/tests/test_adr_ledger.py:137; plugins/arch-compliance/python/acf/cli_allow.py:4`
- reasoning: Redone by behaviour. (1) approval_prompt.py:4-5 says only the user's answer at a Claude Code permission prompt lets acf-allow run. The Supersedes block supersedes that exact sentence (Decision 3 of the approval spec) and section 5.3 rewrites the cli_allow.py:4-5 copy, yet section 5.5 lists approval_prompt.py:2-13 as accurate as written. (2) ARCHITECTURE.md:311 cites acf-setup/SKILL.md:137; the edits to Steps 1, 2 and 4 precede that line and move it, and no row covers it, although :254 is handled for the gate skill. (3) test_adr_ledger.py:137-138 names SKILL.md as the home of filter_would_skip's surface list, which moves to reference.md; no row covers it. (4) Method: the four recipes contain no pattern for PYTHONUTF8, for the version literal, or for line citations into skill files (SKILL.md:<n>), so three of the claimed behaviours are not swept.

#### C47 — REFUTED
- evidence: `docs/design/HOST_DETECTOR_LOCAL_APPROVAL.md:140; docs/design/HOST_DETECTOR_LOCAL_APPROVAL.md:72; docs/design/HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md:21; docs/design/HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md:379`
- reasoning: Grepped docs/design for acf-allow, own terminal, confirm, stdin and PYTHONUTF8. HOST_DETECTOR_LOCAL_APPROVAL.md (cleared v4, user-approved) states the acf-allow contract: it prints, writes the approval and exits 0 (:140; Decision 6 :72), and --revoke removes the entry if present and exits 0 (:141). The later approval spec supersedes named clauses of it and says every other decision of that spec stands (:21), so this write/revoke contract is live. Outside Claude Code the design makes both exit 1 without a typed line. The Supersedes block does not name that spec at all. The approval spec's section 6.2 expectation that a matching --fingerprint writes and exits 0 (:379) is also contradicted outside a child session and unnamed, whereas that spec named superseded test expectations individually.

#### C48 — SURVIVED
- evidence: `plugins/arch-compliance/tests/test_cli_approval_status.py:14; plugins/arch-compliance/tests/test_cli_approval_status.py:20; plugins/arch-compliance/tests/test_repo_paths.py:115; plugins/arch-compliance/tests/conftest.py:10`
- reasoning: Searched every .py file in both trees for cli_allow, acf-allow, importlib loads and subprocess invocations. Only test_cli_allow.py and test_cli_approval_status.py import or call the command. test_approval_prompt.py and test_repo_paths.py pass acf-allow as hook payload text and never run it. Root tests/ has no hit. Both importers sit beside plugins/arch-compliance/tests/conftest.py.

#### C49 — SURVIVED
- evidence: `plugins/arch-compliance/tests/test_adr_skill_invariants.py:113; plugins/arch-compliance/tests/test_adr_skill_invariants.py:155; plugins/arch-compliance/tests/test_adr_skill_invariants.py:53; plugins/arch-compliance/tests/test_adr_skill_prose.py:56; plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:360; plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:3`
- reasoning: Checked each assertion against the moved ranges. Housekeeping: dispatch_commit_sha, _response_ and (int(N), remain at 357-362; 'the plan record (step 4)' remains in the frontmatter at line 3, which the test reads; '## Host declarations' stays before '## The Checklist'; every other required string lies outside 36-51, 377-396 and 466-501. Gate: 're-read the last' and 'unconditional on outcome' are at 368-370; '(int(N), <date>)' is at 131; imports and reviewer references are outside 327-361 and 474-488. No fenced Python sits in a moved range, so the body count and call checks hold. test_gate_file_set is the break and section 6.2 edits it. The backslash and FORBIDDEN scans find nothing in the moved text. Root test_check_installed_skills.py uses synthetic trees.

### Unanchored findings

- **important**: <host>/AGENTS.md bullet 3 tells sessions to run the verification 'configured in Step 8 / config/architecture/ARCHITECTURE.md', but no setup step writes a local acf-check-diff command into host ARCHITECTURE.md, Step 8 only prints text, the profile templates declare none, and AGENTS.md is forbidden the origin/<default-branch> literal, so the only local enforcement pointer on hookless harnesses resolves to nothing persisted in the host.
  - evidence: `plugins/arch-compliance/skills/acf-setup/SKILL.md:214; plugins/arch-compliance/profiles/python-service/ARCHITECTURE.md:29`
- **important**: Approved HOST_DETECTOR_LOCAL_APPROVAL.md Decision 6 and section 4.3 (acf-allow writes and exits 0; --revoke removes and exits 0) are contradicted outside Claude Code and not named in Supersedes.
  - evidence: `docs/design/HOST_DETECTOR_LOCAL_APPROVAL.md:140`
- **important**: approval_prompt.py's docstring is declared accurate as written although it carries the exact Decision 3 sentence the spec supersedes and rewrites in cli_allow.py, leaving two contradictory statements of how approval happens.
  - evidence: `plugins/arch-compliance/hooks/approval_prompt.py:4`
- **advisory**: ARCHITECTURE.md's recorded breach citing acf-setup/SKILL.md:137 moves with the Step 1/2/4 edits and has no row, while the equivalent :254 citation is maintained.
  - evidence: `config/architecture/ARCHITECTURE.md:311`
- **advisory**: The pointer to reference.md replaces lines 327-361 including the blank line at 361 with one line (the arithmetic behind 443 to 409), so the pointer runs into the paragraph starting at line 362; the maintained citation also covers 11 lines where the current one covers 10.
  - evidence: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:362`
- **advisory**: The housekeeping Host declarations section keeps 'The step named below is the only place its rule is stated', but the table that names the step moves to another file, and step 2.2 decides 'not run' from that table.
  - evidence: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:33`

### Looked for but did not find

- existing confirmation or typed-token helper: input(, readline, stdin, isatty, getpass, confirm across all .py
- second reader of CLAUDE_CODE_CHILD_SESSION in runtime code: CLAUDE_CODE_CHILD_SESSION, CLAUDE_ across plugins/ and config/
- other owner of version parity: plugin.json, pyproject, version, 0.3.5 across tests, .github and config
- a recorded rejection of Antigravity or AGENTS.md support: Antigravity, AGENTS.md, Cursor, rejected, marketplace across docs/design (only a Cursor packaging non-goal)
- other live line citations into the two split skills: SKILL.md:<digits> across config, plugins, tests, scripts, README, CLAUDE.md, docs/guides
- PYTHONUTF8 or Claude-only setup in .github: PYTHONUTF8, Claude, installed_plugins, acf-allow

### Relationships

- ADJACENT: `_read_confirmation` — responsibility `obtain the user's answer before an approval is written` — existing `plugins/arch-compliance/hooks/approval_prompt.py:83`
  - resolution: Keep separate; state the two channels once in the doctrine's Trust boundary and make both docstrings agree with it.
  - non-merge: The hook decides whether Claude Code prompts for a tool call, and runs outside the acf-allow process without third-party imports; _read_confirmation reads a line inside the acf-allow process where no such prompt exists.
- SUBSUMED: `APPROVAL_CHANNEL_TEXT` — responsibility `state how approval is given in a gate message` — existing `plugins/arch-compliance/python/acf/approval.py:192`
  - resolution: Both gate messages consume the constant in acf.approval, as designed.
- PARTIAL_OVERLAP: `post-merge-housekeeping reference.md and its SKILL.md pointer 2` — responsibility `state the dispatch_commit_sha run-detail selection rule` — existing `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:357`
  - resolution: Shared R is the selection rule (highest (int(N), date), excluding _response_). Choose one owner, reference.md or the code comment. The pointer parenthetical collapses to a bare pointer, and the rationale prose stays private to reference.md.
- PARTIAL_OVERLAP: `Step 8 Pre-completion check, root AGENTS.md pre-completion bullet, host AGENTS.md bullet 3` — responsibility `state the local diff-gate command, site and preconditions` — existing `plugins/arch-compliance/skills/acf-setup/SKILL.md:246`
  - resolution: Shared R is the local diff-gate invocation (module form, base, call sites, tree precondition, site-has-rows check). Name one host declaration, for example a Local verification entry that setup writes into config/architecture/ARCHITECTURE.md, and make the AGENTS.md bullets and the Step 8 pre-completion note point to it. The pre-push wrapper keeps only its absent-command guard.
- PARTIAL_OVERLAP: `Step 6c host AGENTS.md bullet 1` — responsibility `state that host doctrine overrides Superpowers defaults` — existing `plugins/arch-compliance/hooks/constraints_template.md:4`
  - resolution: Shared R is the override sentence. The copy is recorded in section 5.5 as a per-loader pointer; the mandate rendering and the excerpt stay private to the template.
- PARTIAL_OVERLAP: `plugins/arch-compliance/.antigravity-plugin/plugin.json` — responsibility `declare plugin name, version and description to a loader` — existing `plugins/arch-compliance/.claude-plugin/plugin.json:3`
  - resolution: Shared R is name/version/description. External loaders read separate files, so the copy is recorded and version equality is pinned by test_antigravity_plugin.py; the test should compare the files and not carry a further 0.3.6 literal.
- IDENTICAL: `root AGENTS.md` — responsibility `own this repository's session-process rules` — existing `CLAUDE.md:1`
  - resolution: CLAUDE.md becomes the @AGENTS.md import, as designed; one owner remains.

### Two-owner counts

- state the local diff-gate command and its preconditions: 6
- state the dispatch_commit_sha selection rule in the housekeeping skill: 3
- version literal: 3
- approval-channel runtime literals (constant plus two recorded): 3
- host-doctrine-wins pointer in agent-facing text: 2

### Document conflicts

- `docs/design/HOST_DETECTOR_LOCAL_APPROVAL.md:140` (contradicts): writes the approval; exits `0`
- `docs/design/HOST_DETECTOR_LOCAL_APPROVAL.md:141` (contradicts): `--revoke`: removes the entry if present, says what it did, exits `0`.
- `docs/design/HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md:379` (contradicts): `--fingerprint` equal to the current one: writes, exits `0`, prints the scope.

## hardening

### Claim verdicts

#### C50 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_allow.py:67-90; docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:16-30`
- reasoning: The unconfirmed write is the straight path main -> write_approval at cli_allow.py:88-90, and the confirmation is a refusal at that write (rung 3), not a repair. The probe shows isatty is true on NUL while readline returns ''. A same-user agent cannot be excluded by type or schema, so rung 1 does not apply. Spec section 4 states the limits: piped prefix, env prefix, direct write_approval, direct file edit. The spec never discusses a secret the agent does not see or a vendor-marker refusal; see the unanchored finding on ANTIGRAVITY_AGENT.

#### C51 — SURVIVED
- evidence: `plugins/arch-compliance/hooks/hooks.json:5-13; plugins/arch-compliance/python/acf/cli_allow.py:54-66; plugins/arch-compliance/hooks/approval_prompt.py:89-99`
- reasoning: The exempted branch is the one the PreToolUse hook covers (onFailure block, ask or deny). Claude child shells have no interactive stdin, so a confirmation there would refuse every approval the user had answered at the prompt. Inheritance, prefixing and plugin-disabled cases are stated in spec section 4.

#### C52 — SURVIVED
- evidence: `plugins/arch-compliance/hooks/hooks.json:29-39; docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:147-179; plugins/arch-compliance/python/acf/cli_check_diff.py:242`
- reasoning: The hook route on Antigravity fails open (probe conversion drops onFailure; the hooks doc says non-zero exits are ignored), so it is not a stronger rung than PR CI. The rejection of option C is written. The pre-completion command exists and runs.

#### C53 — SURVIVED
- evidence: `plugins/arch-compliance/tests/test_adr_skill_invariants.py:105-163; docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:80-120`
- reasoning: Splitting shrinks the producer (the oversized bodies) and the test refuses regrowth; a rule telling the agent to re-read would be recovery. I walked the required housekeeping literals: each still occurs in the body after removing 36-51, 377-396 and 466-501. 'the plan record (step 4)' survives through the frontmatter, and '_response_', '(int(N),' and 'dispatch_commit_sha' through the code block and pointer.

#### C54 — SURVIVED
- evidence: `pyproject.toml:3; plugins/arch-compliance/.claude-plugin/plugin.json:3; tests/test_self_host.py:17`
- reasoning: The version literals are hand-edited in separate loaders, so parity drift has a producer. The schema makes version optional, but build-plugins.md says validate warns when it is missing, so omission is not free. CLAUDE.md as an import is already rung 2; the test only pins it.

#### C55 — SURVIVED
- evidence: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:74-76; docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:29-42`
- reasoning: Fetched the served schema: every manifest key is in properties; author as an object with name is legal; required is ['name']; the name pattern matches as quoted; additionalProperties is false. build-plugins.md states the .antigravity-plugin location. The probe reports that manifest as the one loaded.

#### C56 — SURVIVED
- evidence: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:142-175; docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:39-98`
- reasoning: The probe stages the plugin with the manifest and the same line ranges section 5.4 names, then validates: exit 0, 7 skills, 0 hooks, 0 rules, only the hooks/hooks.json warning and the logo note. The acf-setup additions are not in the staged tree; that body is bounded by the section 6.2 test, and the validate warning limit is the same 24 KB per the changelog.

#### C57 — SURVIVED
- evidence: `https://antigravity.google/docs/customization-discovery.md:116; customization-discovery.md:126; customization-discovery.md:3; customization-discovery.md:12`
- reasoning: Fetched and grepped with line numbers: entries.path is a folder scanned one level deep or a single customization; absolute paths work and ~ is not expanded; personal scope is ~/.gemini/config; the page lists App, CLI, IDE extensions and IDE. plugins.json is named among the manifests. Documentation only; no probe run exercised plugins.json.

#### C58 — SURVIVED
- evidence: `scripts/check_installed_skills.py:27-38; docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:176-196`
- reasoning: The check joins install_path/skills/<skill>, which is the layout agy install staged. The probe compared all 27 skill files and called differing_files itself, both empty.

#### C59 — UNPROVEN
- evidence: `scripts/check_installed_skills.py:24-38; https://antigravity.google/docs/customization-discovery.md:12`
- reasoning: The Claude, agy-install and in-place cases resolve; the changelog confirms install replaces an existing copy. The linked-worktree remedy offers 'or agy plugin install' while plugins.json still registers the main clone. Both the 'agy install' and the 'linked worktree' INSTALL_PATH cases then hold with different paths. Following the latter still compares the main clone and mismatches. Following the former passes while the session may load the other copy. The fetched docs give name-conflict precedence for skills and agents only, not for two plugins of one name, and no probe ran it, so I could not find the hook that makes this case decidable. The re-point remedy then makes the check a self-comparison.

#### C60 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_allow.py:80-106; plugins/arch-compliance/python/acf/approval.py:71-85; plugins/arch-compliance/python/acf/approval.py:199-218`
- reasoning: current is the hex str bound at :80, key in main is a RepoKey (computed at :91 today, movable above the write, inside the try that catches GitError), and key in _revoke is already a str. The no-rows return (:73-75) and the fingerprint mismatch (:81-87) precede the insert. write_approval receives the already captured digests, so the human wait does not rebind the fingerprint. The file is written only at os.replace. An output-ordering defect is filed separately.

#### C61 — SURVIVED
- evidence: `plugins/arch-compliance/hooks/posttooluse_gate.py:153-161; plugins/arch-compliance/tests/test_approval.py:201-211; plugins/arch-compliance/tests/test_hooks.py:545-560`
- reasoning: :135 is a deferred import from acf.approval and is in scope at the notice. The asserted fragments (prefix, acf-allow, acf-approve, --trusted-checkout, _NOTICE_HEAD, row id) are outside the replaced words.

#### C62 — SURVIVED
- evidence: `plugins/arch-compliance/tests/test_cli_approval_status.py:14; plugins/arch-compliance/tests/test_cli_allow.py:22; plugins/arch-compliance/python/acf/cli_allow.py:69-70`
- reasoning: main and _revoke are functions of acf.cli_allow, so a patched module attribute is seen through either import style. Collection-time binding precedes fixture setup. The helper reads sys.stdin at call time. pytest's string target imports acf.cli_allow, and I found no in-process test asserting it or its imports are absent from sys.modules (the httpx check is a subprocess).

#### C63 — SURVIVED
- evidence: `plugins/arch-compliance/tests/test_cli_allow.py:62-69; plugins/arch-compliance/tests/test_cli_allow.py:154-162; plugins/arch-compliance/python/acf/cli_allow.py:111-112`
- reasoning: _repo, _current, _store_bytes and PY_DIR exist; the module has a __main__. With a matching fingerprint, main reaches the write, so today both subprocesses return 0 and write. A non-git tmp repo keys by folder. The inherited env carries the isolated HOME/USERPROFILE. The generator-throw lambda raises AssertionError, which the except tuple does not catch; the pre-child call in the revoke test runs under the conftest patch.

#### C64 — SURVIVED
- evidence: `plugins/arch-compliance/tests/test_adr_skill_prose.py:16-39; plugins/arch-compliance/tests/test_adr_skill_invariants.py:73-81; plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:474-488; plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:466-501`
- reasoning: yaml.safe_load on the frontmatter of all seven skills gives name == directory. The moved ranges contain no FORBIDDEN literal and no backslash. GATE.rglob yields 'reference.md'. I re-measured 25905, 28552 and 20617 CRLF bytes. acf-setup has 3,382 bytes of headroom: achievable but tight, filed as advisory.

#### C65 — SURVIVED
- evidence: `plugins/arch-compliance/skills/acf-setup/SKILL.md:25; plugins/arch-compliance/skills/acf-setup/SKILL.md:250-259; tests/test_acf_setup_wiring.py:13-16; plugins/arch-compliance/python/acf/detectors/typescript_bridge.py:20-29`
- reasoning: The ask-rule regex reads only backticked Bash/PowerShell/Edit(...) tokens, which stay. The wiring test needs exactly one sh fence containing ACF_PREPUSH_OPTIONAL, and the added notes use none. The npm target matches _PACK_ROOT of the editable checkout, and the hook's own sys.path insert explains the second install.

#### C66 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_check_diff.py:36; config/architecture/mandates.yml:53-84; plugins/arch-compliance/python/acf/cli_check_diff.py:242`
- reasoning: Ran both commands read-only in this worktree against origin/main: 'No findings.' and exit 0 for ci and precommit. The command has no shell-specific syntax. The proposed Python edits trip no enforced BLOCK row: no broad except, no str(path) into a dump.

#### C67 — SURVIVED
- evidence: `plugins/arch-compliance/python/acf/cli_allow.py:72-92; pyproject.toml:3; plugins/arch-compliance/.claude-plugin/plugin.json:3; scripts/check_installed_skills.py:46-52`
- reasoning: Version lines resolve, with line 5 of the section 5.1 JSON being version. Item 3 maps to exits 0 and 1. Item 4 is checkable with a fixture host carrying host rows and the matching fingerprint; run in a repository with no host rows, acf-allow exits 0 at :73-75, a precondition item 4 does not state.

### Unanchored findings

- **important**: Under MinTTY, which the design says it supports and which presents pipes, stdout is block-buffered while the prompt goes to a flushed stderr and sys.stdin.readline() does not flush stdout. The describe_approval rows, files and digests therefore appear only after the user has typed the confirmation; the design flushes only stderr and no section 6 test checks ordering (the probe child confirmed sys.stdout.line_buffering is False on a pipe).
  - evidence: `plugins/arch-compliance/python/acf/cli_allow.py:88`
- **important**: The probe records ANTIGRAVITY_AGENT=1 in agent-started subprocesses, but the spec never considers refusing agent-started acf-allow on that marker. Instead a failed unconfirmed run prints the exact token to the agent on stderr ('Type <prefix> to approve'), so the naive retry of piping it succeeds and only acf-approve prose stops it.
  - evidence: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:200`
- **important**: In the linked-worktree case, installing a second copy with agy plugin install while plugins.json still registers the main clone leaves two plugins named arch-compliance with no stated precedence, so a passing byte check does not show which skill bytes the session loads.
  - evidence: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:209`
- **advisory**: The corrected ledger citation is off: removing 35 lines and inserting one pointer shifts by 34, so :443-452 becomes :409-418, not :409-419.
  - evidence: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:313`
- **advisory**: The acf-setup edits to the prerequisite and Steps 1, 2 and 4 shift lines above the doctrine's citation acf-setup/SKILL.md:137, and section 5.5 does not update that citation although it edits the same doctrine section.
  - evidence: `config/architecture/ARCHITECTURE.md:311`
- **advisory**: acf-setup has 3,382 CRLF bytes of headroom while the spec's own description of the five updates is 4,776 bytes (including citations and replaced text); the spec gives no fallback split if the drafted prose exceeds the bound.
  - evidence: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:274`

### Looked for but did not find

- A third in-process importer of acf.cli_allow or a subprocess test invoking it that the confirmation would break: none found by grep over *.py
- A housekeeping or gate test literal lost by the two extractions: none
- A write path in cli_allow that bypasses write_approval: none
- A digest rebind between confirmation and write: write_approval uses the captured digests
- An agent-tool-agnostic rung 1 for approval (a same-user process that cannot write the store): none available
- A producer that loads hooks/hooks.json natively in Antigravity: none; probe and build-plugins.md agree it is ignored
- Documentation of precedence between two plugins with the same name: not in customization-discovery.md or plugins.md

### Mechanism traces

- **_read_confirmation typed line in acf-allow / --revoke**
  - invalid state: acf-allow invoked with CLAUDE_CODE_CHILD_SESSION != '1' and no confirming stdin line, and the store entry for repo_key is written or removed
  - producer: `plugins/arch-compliance/python/acf/cli_allow.py:90`
  - rung 3 (highest applicable 3); repairs=False
  - hardening rejected because: Section 2.1: isatty/GetConsoleMode/CONIN$ rejected for NUL, MinTTY and PTY behaviour; Antigravity hooks rejected as exceeding the minimal AI-tool-specific wiring goal
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:217`
- **CLAUDE_CODE_CHILD_SESSION == '1' exemption from confirmation**
  - invalid state: a prompt-approved Claude child call whose stdin is not interactive would be refused by the confirmation
  - producer: `plugins/arch-compliance/hooks/approval_prompt.py:95`
  - rung 3 (highest applicable 3); repairs=False
  - hardening rejected because: Decision 4: guarded in Claude Code by approval_prompt.py with onFailure block; inheritance residual recorded in section 4
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:134`
- **AGENTS.md pointer plus clean-tree pre-completion acf-check-diff**
  - invalid state: committed diff contains a BLOCK finding in a session where PostToolUse did not run
  - producer: `plugins/arch-compliance/hooks/hooks.json:29`
  - rung 3 (highest applicable 3); repairs=False
  - hardening rejected because: Section 2.1 option C: non-zero hook exits fail open and PostToolUse returns {} without blocking; exceeds minimal AI-tool-specific wiring goal
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:104`
- **SKILL.md split with reference.md and CRLF byte-bound test**
  - invalid state: CRLF byte length of a SKILL.md body >= 24000
  - producer: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:466`
  - rung 3 (highest applicable 3); repairs=False
  - hardening rejected because: Not rejected: the split is the producer fix; the plugin-rule alternative is rejected as relying on prose compliance
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:112`
- **three-way version parity test**
  - invalid state: version strings in pyproject.toml and the two plugin.json manifests are not equal
  - producer: `pyproject.toml:3`
  - rung 3 (highest applicable 3); repairs=False
  - hardening rejected because: Section 5.5: separate external loaders; pinned by test_antigravity_plugin.py
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:346`
- **manifest keys and layout test**
  - invalid state: manifest has a key outside the schema properties, name != arch-compliance, or a root hooks.json, plugin.json or rules/AGENTS.md exists
  - producer: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.py:29`
  - rung 3 (highest applicable 3); repairs=False
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:345`
- **CLAUDE.md @AGENTS.md import with single-source test**
  - invalid state: CLAUDE.md stripped != '@AGENTS.md', so session rules have two texts
  - producer: `CLAUDE.md:1`
  - rung 2 (highest applicable 2); repairs=False
  - hardening rejected because: Not rejected: the import is the single owner; the test pins it
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:347`
- **APPROVAL_CHANNEL_TEXT shared constant**
  - invalid state: the approval-channel wording differs between require_approval and the PostToolUse notice
  - producer: `plugins/arch-compliance/hooks/posttooluse_gate.py:160`
  - rung 2 (highest applicable 2); repairs=False
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:244`
- **INSTALL_PATH linked-worktree byte check and re-point remedy**
  - invalid state: bytes of the registered gate skills differ from the worktree's gate skills
  - producer: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:327`
  - rung 3 (highest applicable 3); repairs=False
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:209`

## Claims

- **C1** [premise] [load-bearing]: The package exposes four console entry points, acf.repo owns host layout constants, and acf.judge supports anthropic and gemini, so the core engine runs without Claude-specific API calls.
  - spec citation: `pyproject.toml:18-22`
- **C2** [premise] [load-bearing]: This repository has no root AGENTS.md, its session-process overrides live in CLAUDE.md:1-40, and /acf-setup writes no AGENTS.md into a host.
  - spec citation: `CLAUDE.md:1-40`
- **C3** [premise] [load-bearing]: Antigravity loads workspace rules from AGENTS.md, GEMINI.md or .agents/rules/ and does not load CLAUDE.md, and the committed probe's sentinel run shows it. External: https://antigravity.google/docs/rules.md
  - spec citation: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:185-191`
- **C4** [premise] [load-bearing]: acf's TypeScript bridge resolves its pack relative to the installed acf package, so acf-check-diff uses the editable checkout's pack, while posttooluse_gate.py imports acf from its own plugin copy.
  - spec citation: `plugins/arch-compliance/python/acf/detectors/typescript_bridge.py:20`
- **C5** [premise] [load-bearing]: cli_allow.main proceeds to resolve_repo and write_approval whenever CLAUDE_CODE_CHILD_SESSION is not '1', without reading any user confirmation.
  - spec citation: `plugins/arch-compliance/python/acf/cli_allow.py:54-96`
- **C6** [premise] [load-bearing]: On Windows, sys.stdin.readline() returns '' for NUL and for an empty pipe, isatty() is True for NUL, and the committed probe records this from code that does what the spec says.
  - spec citation: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:13-20`
- **C7** [premise] [load-bearing]: In Git for Windows MinTTY, PowerShell, cmd.exe and POSIX terminals, a person's typed line reaches a native Python's sys.stdin.readline() after a prompt written to sys.stderr. The committed probe records MinTTY only as an installer option: establish whether this is evidenced.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:104`
- **C8** [premise]: The committed probe output was produced by the committed probe script: the recorded fields, file name, BOM-free encoding and the 210 lines match what the script writes.
  - spec citation: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out`
- **C9** [premise]: Antigravity hook failures are ignored (fail open), and PostToolUse expects {} with no blocking (ground for rejecting option C). External: https://antigravity.google/docs/build-plugins.md, https://antigravity.google/docs/hooks.md
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:106`
- **C10** [premise] [load-bearing]: `agy plugin import` converts PreToolUse/PostToolUse hooks with Bash mapped to run_command, strips onFailure, skips SubagentStart with a warning, and approval_prompt.py on an Antigravity payload exits 0 silently. The probe feeds approval_prompt.py a hand-built payload: check it has the shape Antigravity sends. External: https://antigravity.google/docs/changelog.md, https://antigravity.google/docs/plugins.md, https://antigravity.google/docs/hooks.md
  - spec citation: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:144-179`
- **C11** [premise] [load-bearing]: Section 4 deferral: outside Claude Code, piped stdin, CLAUDE_CODE_CHILD_SESSION=1 prefixing or inheritance, write_approval imports and direct store writes remain possible; the listed paths are the ones that bypass the confirmation, and the residual is stated as wider than the accepted one.
  - spec citation: `docs/design/HOST_DETECTOR_APPROVAL_PER_REPOSITORY_AT_THE_PROMPT.md:146-151`
- **C12** [premise] [load-bearing]: Section 4 deferral: on a clean working tree, `--base origin/<default-branch> --call-site precommit` scans exactly the committed branch work, so no line-shift, deletion, staged or untracked state escapes it. Execute or trace acf.diff and cli_check_diff, including gitignored files and a stale origin ref.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:150`
- **C13** [premise] [load-bearing]: Section 4 deferral: local pre-push and PR CI check-diff are deterministic gates covering the same rows as the pre-completion check on a host that wires them.
  - spec citation: `plugins/arch-compliance/skills/acf-setup/SKILL.md:250-259`
- **C14** [premise] [load-bearing]: Section 4 deferral: adversarial-design-review and architecture-review cannot run as written on Antigravity because its subagents are asynchronous and expose neither per-call tool allowlists nor arbitrary model IDs. External: https://antigravity.google/docs/subagents.md, https://antigravity.google/docs/hooks.md
  - spec citation: `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md:196-214`
- **C15** [premise] [load-bearing]: Section 3 Decision 5: acf-setup, acf-mandate, acf-approve and post-merge-housekeeping (inline, or read-only inspect subagents verified by git status) run across harnesses after this change. Check each SKILL.md and its supporting files for Claude-only tool names, variables or dispatch contracts.
  - spec citation: `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md:60`
- **C16** [premise]: Section 4 deferral: DEFAULT_PROVIDER='anthropic' is recorded at ARCHITECTURE.md:226-229; Gemini users set ACF_JUDGE_PROVIDER=gemini with GEMINI_API_KEY or GOOGLE_API_KEY.
  - spec citation: `config/architecture/ARCHITECTURE.md:226-229`
- **C17** [premise]: Section 9 deferral: the typescript_bridge UTF-8 fix is already tracked as follow-up 1 in PLUGIN_SELF_HOSTING_AND_DOCTRINE.md section 9 and would allow dropping the -X utf8 note.
  - spec citation: `docs/design/PLUGIN_SELF_HOSTING_AND_DOCTRINE.md`
- **C18** [premise] [load-bearing]: `python -X utf8` gives the diff gate what PYTHONUTF8=1 gives it here, including the TypeScript bridge's subprocess decoding and any Python child process the gate starts. The probe records utf8_mode 1 with encoding cp1252: establish which decoding paths -X utf8 changes.
  - spec citation: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:21-24`
- **C19** [premise] [load-bearing]: Claude Code's @AGENTS.md import works in CLAUDE.md, is not read twice, and a session started in a subdirectory gets a one-time external-import approval dialog for the parent import. External: https://code.claude.com/docs/en/memory.md
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:131`
- **C20** [premise]: The pre-split body sizes (25,905/25,421 and 28,552/28,055 bytes CRLF/LF) and the post-split sizes (21,938 and 22,560 CRLF) hold for the cited line extractions.
  - spec citation: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:39-68`
- **C21** [premise] [load-bearing]: Antigravity's terminal sandbox blocks unmounted user-profile paths in App Default and Auto, is off by default in the agy CLI, and Path.is_file() returns False on ENOENT and raises PermissionError on denied access on the supported Python versions. External: https://antigravity.google/docs/sandbox.md
  - spec citation: `plugins/arch-compliance/python/acf/approval.py:114-115`
- **C22** [premise]: The file and line citations in sections 1, 3, 5.2, 5.3, 5.4 and 5.5 hold the content the spec attributes to them at f509fe9, including extraction ranges and quoted 'from' texts.
  - spec citation: `README.md:116-163`
- **C23** [root_cause] [load-bearing]: On Antigravity (or another unhooked harness) an agent following acf-approve step 4 can write ~/.acf/approvals.json with no human answer, because cli_allow checks only CLAUDE_CODE_CHILD_SESSION and the PreToolUse guard does not load there; this violates the trust boundary at ARCHITECTURE.md:180-188.
  - spec citation: `config/architecture/ARCHITECTURE.md:180-188`
- **C24** [root_cause] [load-bearing]: The five named gaps are the ones that affect installing and running ACF + Superpowers on Antigravity and generic AGENTS.md / Agent-Skills harnesses. Check whether another Claude-only surface exists that the design neither changes nor documents.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:76`
- **C25** [root_cause] [load-bearing]: Antigravity loads only the first 24,000 bytes of a SKILL.md body, and the two named skills are the ones over it. External: https://antigravity.google/docs/build-plugins.md
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:87`
- **C26** [deletion] [load-bearing]: Replacing CLAUDE.md's 40 lines with '@AGENTS.md' breaks no consumer (test, script, hook, skill, doctrine, workflow) and loses no content.
  - spec citation: `CLAUDE.md:1-40`
- **C27** [deletion] [load-bearing]: Removing unconfirmed approval outside Claude Code breaks no supported caller: no documented, scripted, CI or test use runs acf-allow or --revoke non-interactively outside plugins/arch-compliance/tests.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:135`
- **C28** [deletion] [load-bearing]: Moving ADR SKILL.md lines 327-361 and 474-488, and housekeeping SKILL.md lines 36-51, 377-396 and 466-501, into reference.md loses no instruction an agent needs at the point of use, breaks no reference to that text (tests, doctrine, specs, other skills, Python docstrings), and leaves the remaining SKILL.md text coherent.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:262`
- **C29** [deletion]: Dropping ' (Claude Code)' from the Claude plugin.json description and renaming the test functions breaks no consumer.
  - spec citation: `plugins/arch-compliance/.claude-plugin/plugin.json:3-4`
- **C30** [mandate] [load-bearing]: The design conforms to ## Single point of definition: <host>/AGENTS.md is a pointer, ARCHITECTURE.md Release discipline is the one owner of <INSTALL_PATH>, and the four recorded copies are permitted copies and cover the copies the design creates.
  - spec citation: `config/architecture/ARCHITECTURE.md:304-306`
- **C31** [mandate] [load-bearing]: The section 5.5 trust-boundary replacement is accurate against the section 5.3 code and the hook, and approval remains the user's act under it.
  - spec citation: `config/architecture/ARCHITECTURE.md:180-193`
- **C32** [mandate] [load-bearing]: The design satisfies ## Release discipline: version bump, byte check with the stated <INSTALL_PATH> forms and mismatch handling (including the skip in a registered live clone), tag duty, and the replacement for the 'No row' line.
  - spec citation: `config/architecture/ARCHITECTURE.md:288-300`
- **C33** [mandate]: Adding the two reference.md files to the gated prose is consistent with ## Prose names no host and its mandates.yml row.
  - spec citation: `config/architecture/ARCHITECTURE.md:239-247`
- **C34** [mandate]: The ## Frozen ledger format Source reference moving from :443-452 to :409-419 stays correct after the split, and the split changes no ledger contract.
  - spec citation: `config/architecture/ARCHITECTURE.md:249-255`
- **C35** [mandate]: The spec honours ## No completeness claims: its every/all/only statements carry recipes or are normative.
  - spec citation: `config/architecture/ARCHITECTURE.md:265-273`
- **C36** [mandate]: The cli_allow change satisfies ## Fail loud and ## No shims.
  - spec citation: `config/architecture/ARCHITECTURE.md:26-43`
- **C37** [mandate]: The design satisfies ## Live consumers.
  - spec citation: `config/architecture/ARCHITECTURE.md:257-261`
- **C38** [mandate] [load-bearing]: The design satisfies ## Declared, never defaulted: no host value (plan or spec location, default branch, active rows) is defaulted or declared a second time in <host>/AGENTS.md.
  - spec citation: `config/architecture/ARCHITECTURE.md:195-235`
- **C39** [mandate]: The design complies with ## POSIX paths, ## One owner for host paths, ## Declared text decoding and ## High-frequency misses.
  - spec citation: `config/architecture/ARCHITECTURE.md:57-66`
- **C40** [shape_fit] [load-bearing]: _read_confirmation adds one confirmation step to the one agent-session decision in cli_allow.main; no second owner of that decision, and no existing confirmation helper, is created or forked.
  - spec citation: `plugins/arch-compliance/python/acf/cli_allow.py:54-65`
- **C41** [shape_fit] [load-bearing]: <host>/AGENTS.md (Step 6c) holds pointers and no second declaration of host values or of the SubagentStart injected constraints, and Step 6c extends existing setup steps.
  - spec citation: `plugins/arch-compliance/skills/acf-setup/SKILL.md:93-210`
- **C42** [shape_fit] [load-bearing]: APPROVAL_CHANNEL_TEXT is the one statement shared by the two gate messages, and the remaining channel literals are the ones section 5.5 records.
  - spec citation: `plugins/arch-compliance/python/acf/approval.py:84-88`
- **C43** [shape_fit]: The reference.md split follows the existing claims/ and reviewers/ companion pattern and creates no duplicate of text that stays in SKILL.md or is owned elsewhere.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:112`
- **C44** [shape_fit]: The tests of section 6 widen existing shapes and duplicate none, with test_antigravity_plugin.py as the new module.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:338`
- **C45** [shape_fit]: The local diff-gate commands stated after this change (root AGENTS.md bullet and Windows note, acf-setup Step 8 pre-completion and pre-push, README, SUPERPOWERS_COMPLEMENT) agree on command, scope and preconditions.
  - spec citation: `plugins/arch-compliance/skills/acf-setup/SKILL.md:246-272`
- **C46** [sweep] [load-bearing]: Section 5.5's recipes and table find the surfaces needing a change. Redo by behaviour: live prose, messages, tests or code that state how approval happens, use PYTHONUTF8=1, name installed_plugins.json, list version-bumped files, assume Claude hooks, or cite line ranges of the two split SKILL.md files.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:295`
- **C47** [sweep] [load-bearing]: The Supersedes block names the clauses of approved specs under docs/design/ that this design contradicts, and no other clause of those or other specs is contradicted unnamed.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:7`
- **C48** [sweep] [load-bearing]: An AST sweep finds that test_cli_allow.py and test_cli_approval_status.py are the test modules importing acf.cli_allow, both under the plugin conftest. Redo by behaviour across both test trees.
  - spec citation: `plugins/arch-compliance/tests/test_cli_allow.py:22`
- **C49** [sweep] [load-bearing]: No existing test asserts text, headings or ordering in the two SKILL.md files that the extraction moves out, beyond the edits section 6.2 lists. Enumerate the assertions on those files (both test trees).
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:340`
- **C50** [mechanism_justification] [load-bearing]: A typed fingerprint prefix (or 'revoke') on sys.stdin is the right rung for acf-allow outside Claude Code, versus isatty or console-device checks, a secret the agent does not see, or no change plus documentation; the spec states the limits of what it guarantees.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:104`
- **C51** [mechanism_justification] [load-bearing]: Skipping the confirmation when CLAUDE_CODE_CHILD_SESSION is '1' is justified although the variable is inheritable.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:134`
- **C52** [mechanism_justification] [load-bearing]: An AGENTS.md pointer plus a clean-tree pre-completion check, pre-push and CI is justified over Antigravity hooks (option A over C).
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:104`
- **C53** [mechanism_justification] [load-bearing]: Splitting the two skills with one-line pointers and a byte-bound test is the right fix for the 24,000-byte limit, over a plugin rule.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:112`
- **C54** [mechanism_justification]: The version-parity test, the manifest test and the AGENTS.md single-source test are justified as guards.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:344`
- **C55** [implementability] [load-bearing]: Antigravity loads a manifest from <root>/.antigravity-plugin/plugin.json and the section 5.1 JSON is valid under the served schema with the key list and name pattern quoted. External: https://antigravity.google/schemas/v1/plugin.json, https://antigravity.google/docs/build-plugins.md
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:188`
- **C56** [implementability] [load-bearing]: With that manifest Antigravity discovers <root>/skills/, ignores hooks/hooks.json, and `agy plugin validate` exits 0 with 0 rules, 7 skills, 0 hooks and no skill-body warning for the tree section 5.4 specifies.
  - spec citation: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:70-97`
- **C57** [implementability] [load-bearing]: ~/.gemini/config/plugins.json with an absolute entries path scans one level deep, or names one plugin folder, and registers the live clone across App, CLI, IDE extensions and IDE. External: https://antigravity.google/docs/customization-discovery.md
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:142`
- **C58** [implementability] [load-bearing]: `agy plugin install ./plugins/arch-compliance` stages to ~/.gemini/config/plugins/arch-compliance with skills byte-identical, shown by the probe, so check_installed_skills.py needs no code change.
  - spec citation: `docs/design/evidence/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP/antigravity_probe.out:131-143`
- **C59** [implementability] [load-bearing]: The section 5.2 <INSTALL_PATH> cases (claude, agy install, live clone in place, linked worktree) are each decidable by an agent and each mismatch remedy leads to a passing byte check.
  - spec citation: `scripts/check_installed_skills.py:5-10`
- **C60** [implementability] [load-bearing]: The section 5.3 edits fit cli_allow.main and _revoke as written: the variables they use (current, key, key.key, store, digests) exist with those types and order at those points, the no-rows and fingerprint-mismatch paths are unaffected, and a non-matching line writes nothing.
  - spec citation: `plugins/arch-compliance/python/acf/cli_allow.py:67-108`
- **C61** [implementability] [load-bearing]: require_approval and the posttooluse_gate notice can take APPROVAL_CHANNEL_TEXT as quoted with the listed tests staying green; posttooluse_gate.py:135 is an import from acf.approval.
  - spec citation: `plugins/arch-compliance/hooks/posttooluse_gate.py:135`
- **C62** [implementability] [load-bearing]: conftest can patch 'acf.cli_allow._read_confirmation' for that tree, main and _revoke look it up as a module global, _REAL_READ_CONFIRMATION can be bound before the patch, and replacing sys.stdin with StringIO works for the restored helper.
  - spec citation: `plugins/arch-compliance/tests/conftest.py:10-19`
- **C63** [implementability] [load-bearing]: The section 6.1 tests can be written as stated: helpers exist, the DEVNULL and empty-pipe subprocess calls reach the confirmation (not an earlier error) and fail before the change for the stated reason, and the widened child-session tests keep their current meaning.
  - spec citation: `plugins/arch-compliance/tests/test_cli_allow.py:184-204`
- **C64** [implementability] [load-bearing]: The section 6.2 tests can be written as stated: EXPECTED_GATE_FILES, FILES with GATE and HOUSEKEEPING names, yaml frontmatter across all seven skills, the CRLF body bound holding for each skill including acf-setup after its additions, and the reference.md text containing no FORBIDDEN literal.
  - spec citation: `plugins/arch-compliance/tests/test_adr_skill_invariants.py:17-50`
- **C65** [implementability] [load-bearing]: The Step 2, Step 4, Step 6c, Step 7 and Step 8 edits to acf-setup are executable and keep the permissions.ask tokens and the sh snippet, so test_approval_prompt.py:174-200 and test_acf_setup_wiring.py stay green.
  - spec citation: `plugins/arch-compliance/tests/test_approval_prompt.py:174-200`
- **C66** [implementability] [load-bearing]: The root AGENTS.md pre-completion commands run in PowerShell and POSIX shells in this repository, and acceptance item 2's two runs exit 0 on the implementation branch.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:371`
- **C67** [implementability]: Acceptance items 3 to 6 are checkable as written, including the piped-confirmation success case and the cited version lines.
  - spec citation: `docs/design/GENERIC_HARNESS_AND_ANTIGRAVITY_SETUP.md:372`
