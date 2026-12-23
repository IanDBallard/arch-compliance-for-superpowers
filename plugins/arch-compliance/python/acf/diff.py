"""Git diff helpers for diff-scoped architecture checks."""

from __future__ import annotations

import os
import re
import subprocess
from collections.abc import Mapping
from pathlib import Path
from typing import Literal

from acf.exceptions import GitError

DiffMode = Literal["staged", "worktree"]

_HUNK_RE = re.compile(r"^@@\s+-\d+(?:,(\d+))?\s+\+(\d+)(?:,(\d+))?\s+@@")


def run_git(
    repo: Path, *args: str, env: Mapping[str, str] | None = None
) -> subprocess.CompletedProcess[str]:
    """Invoke git and return the completed process, non-zero status included.

    The one place that knows how to invoke git. Callers that treat a non-zero
    status as a failure should use ``_git``; callers that need the status as
    data (an exit code that MEANS something, such as ``check-ignore``) use this.
    Raises ``GitError`` when stdout is not UTF-8, whatever the exit status.
    """
    proc = subprocess.run(
        ["git", *args],
        cwd=repo,
        capture_output=True,
        check=False,
        env=env,
    )
    try:
        stdout = proc.stdout.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise GitError(
            f"git {' '.join(args)}: output is not UTF-8 at byte {exc.start}"
        ) from exc
    stderr = proc.stderr.decode("utf-8", errors="replace")
    return subprocess.CompletedProcess(proc.args, proc.returncode, stdout, stderr)


def git_common_dir(repo: Path) -> tuple[Path, str] | None:
    """Return ``(common git dir, prefix of repo inside the work tree)``.

    The common dir is identical for a main checkout and each linked worktree.
    Returns ``None`` only when ``repo`` is not inside a git repository (exit 128
    with ``not a git repository``); every other failure raises ``GitError``.
    Git's repository-locating variables are removed from the environment so a
    hook's inherited ``GIT_DIR`` cannot change the prefix.
    """

    def fail(detail: str) -> GitError:
        return GitError(
            f"cannot compute the approval key for {repo.as_posix()}: "
            f"git rev-parse failed: {detail}"
        )

    try:
        names = run_git(repo, "rev-parse", "--local-env-vars")
        if names.returncode != 0:
            raise fail((names.stderr or "").strip() or str(names.returncode))
        drop = set(names.stdout.split())
        env = {k: v for k, v in os.environ.items() if k not in drop}
        env["LC_ALL"] = "C"
        proc = run_git(
            repo,
            "rev-parse", "--path-format=absolute", "--git-common-dir", "--show-prefix",
            env=env,
        )
    except OSError as exc:
        raise fail(str(exc)) from exc
    if proc.returncode == 0:
        lines = proc.stdout.splitlines()
        if len(lines) == 2:
            return Path(lines[0]), lines[1].rstrip("/")
        raise fail(f"unexpected output {proc.stdout!r}")
    if proc.returncode == 128 and "not a git repository" in proc.stderr:
        return None
    raise fail((proc.stderr or "").strip() or str(proc.returncode))


def _git(repo: Path, *args: str) -> str:
    """Run git and return stdout, raising ``GitError`` on a non-zero status."""
    proc = run_git(repo, *args)
    if proc.returncode != 0:
        err = (proc.stderr or proc.stdout or "").strip()
        raise GitError(f"git {' '.join(args)} failed: {err or proc.returncode}")
    return proc.stdout


def _diff_args(mode: DiffMode, base: str | None) -> list[str]:
    if base is not None:
        # Three-dot: diff from merge-base(base, HEAD) to HEAD — the CI scope.
        return [f"{base}...HEAD"]
    if mode == "staged":
        return ["--cached"]
    return []


def changed_files(
    repo: Path, mode: DiffMode = "staged", base: str | None = None
) -> list[str]:
    """Return paths changed in the given scope (repo-relative, as git reports
    them). ``base`` overrides ``mode`` and diffs merge-base(base, HEAD)..HEAD.

    ``-z``, because git otherwise quotes a path holding a non-ASCII or control
    character, and the quoted spelling names no file."""
    out = _git(repo, "diff", *_diff_args(mode, base), "--name-only", "-z", "--diff-filter=ACMR")
    return [path for path in out.split("\0") if path]


def added_lines(
    repo: Path,
    path: str | Path,
    mode: DiffMode = "staged",
    base: str | None = None,
) -> set[int] | None:
    """Return 1-based line numbers added for ``path`` in the given scope.

    Empty when the change adds no line (it only deletes, or only changes the mode).
    ``None`` when git shows no lines to tell by, so the whole file is in scope.

    These are git's line numbers, where only ``\\n`` ends a line; see
    ``acf.engine.python_added_lines`` for Python's."""
    rel = Path(path).as_posix()
    out = _git(repo, "diff", *_diff_args(mode, base), "-U0", "--", rel)
    return _parse_added_lines(out)


def _parse_added_lines(diff_text: str) -> set[int] | None:
    """Added line numbers of a unified diff, read by the counts in each hunk header.

    Inside a hunk the first character alone classifies a line, so content that looks
    like a header (``+++``, ``---``, ``@@``) is content. Only ``\\n`` ends a line.
    Raises ``GitError`` on a hunk that cannot be read. Output with no hunk is ``None``
    (a binary or ``-diff`` file, a combined ``@@@`` diff, an external diff tool, no output
    at all) unless its headers show that only the file mode changed.
    """
    lines: set[int] = set()
    hunks = 0
    old_left = new_left = new_line = 0
    for raw in diff_text.removesuffix("\n").split("\n"):
        if old_left or new_left:
            kind = raw[:1]
            if kind == "+":
                lines.add(new_line)
                new_line += 1
                new_left -= 1
            elif kind == "-":
                old_left -= 1
            elif kind in (" ", ""):  # "" is a blank context line under diff.suppressBlankEmpty
                new_line += 1
                old_left -= 1
                new_left -= 1
            elif kind != "\\":
                raise GitError(f"git diff: unexpected line in hunk: {raw!r}")
            if old_left < 0 or new_left < 0:
                raise GitError(f"git diff: hunk exceeds its header's line count at {raw!r}")
        elif raw.startswith("@@ "):
            m = _HUNK_RE.match(raw)
            if m is None:
                raise GitError(f"git diff: unreadable hunk header {raw!r}")
            old_count, start, new_count = m.groups()
            old_left = 1 if old_count is None else int(old_count)
            new_left = 1 if new_count is None else int(new_count)
            new_line = int(start)
            hunks += 1
    if old_left or new_left:
        raise GitError("git diff: output ends inside a hunk")
    return lines if hunks or _is_mode_change_only(diff_text) else None


def _is_mode_change_only(diff_text: str) -> bool:
    """True when the diff holds nothing but mode headers; a content change adds ``index``."""
    headers = diff_text.splitlines()
    return bool(headers) and all(
        line.startswith(("diff --git ", "old mode ", "new mode ")) for line in headers
    )
