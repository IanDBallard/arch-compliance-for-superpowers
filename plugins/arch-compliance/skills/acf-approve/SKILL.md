---
name: acf-approve
description: Use when a gate reports that host detectors need approval, when a host row or detector file changed, or when running /acf-approve.
---

# /acf-approve — Approve Host Detectors (Permission Prompt or User Terminal)

Host detector rows (`detector: <path>.py:<callable>`) run only with a per-user approval. The approval is keyed by the repository (its git common directory and the host's folder inside it; the folder itself for a directory that is not a git repository), so one approval covers every worktree whose active host rows and detector files match what was approved. **The user's answer is the approval** — either answering the Claude Code permission prompt, or running `acf-allow --fingerprint <hex>` in their own terminal and typing the 8-character fingerprint prefix (`<hex[:8]>`) at the confirmation prompt. A message from you is never the approval.

## Procedure

1. Run `acf-approval-status`. It writes nothing.
   - If the state is `APPROVED` or `NOT_NEEDED`, stop.
   - If it is `STORE_IN_REPO`, tell the user and stop.
   - If it fails, report its message and stop.
2. For each detector file, find out:
   - what changed (`git log -n 5 --format="%h %an %ad %s" -- <file>` and `git diff <default branch>... -- <file>`; for a first approval, read the whole file);
   - what it executes (subprocesses, network, writes outside the repository);
   - which repository modules it imports; the approval does not cover them.
3. Post one message to the user with the repository and its scope, each file's path, SHA-256 and changes, the execution summary, the helper limit and the fingerprint. Say whether anything looks like more than a detector.
4. Trigger or hand off approval according to the harness:
   - **Claude Code** (`PreToolUse` `approval_prompt.py` active): run `acf-allow --fingerprint <hex>` once, with the fingerprint from step 1. The user answers the permission prompt. The command refuses, writing nothing, unless the repository's current fingerprint equals `<hex>`.
   - **Cursor** (approval deny hooks active): do **not** run `acf-allow` yourself. Print `acf-allow --fingerprint <hex>` (plus `--repo <path>` when needed) and tell the user to run it in their own terminal and type `<hex[:8]>` at the confirmation prompt, then stop. Cursor `beforeShellExecution` / `preToolUse` deny hooks block agent-side approval acts as a fail-closed backstop; they do not replace the typed terminal confirmation.
   - **Antigravity and other harnesses without an approval hook**: do **not** run `acf-allow` yourself. Print `acf-allow --fingerprint <hex>` (plus `--repo <path>` when needed) and tell the user to run it in their own terminal and type `<hex[:8]>` at the confirmation prompt, then stop.
5. If the prompt is denied, or the command is refused or blocked, stop. Do not:
   - retry or rephrase the command;
   - pipe input to `acf-allow` or set `CLAUDE_CODE_CHILD_SESSION`;
   - edit `~/.acf/`;
   - write a script that approves;
   - add `--trusted-checkout`;
   - ask another session to approve.

   Tell the user they can approve later in their own terminal by running `acf-allow --fingerprint <hex>` and typing `<hex[:8]>`.

## Notes

- `acf-allow --revoke` removes the entry the current key names; in Claude Code it uses the permission prompt, and in a terminal outside Claude Code it prompts for `revoke` on `stdin`.
- Entries written by an older version under a worktree root are not found by `--revoke` in a git repository. Only the user removes them, by hand, from `~/.acf/approvals.json`.
