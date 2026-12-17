"""The diff scope names the changed paths and added lines git means, and refuses what it cannot read."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

from acf.cli_check_diff import main
from acf.diff import _parse_added_lines, added_lines, changed_files
from acf.exceptions import GitError

MANDATES_SRC = Path(__file__).parent / "fixtures" / "mandates_valid.yml"

BAD = "def f():\n    try:\n        g()\n    except Exception:\n        pass\n"

#: Characters ``str.splitlines`` breaks at, where git and Python's grammar do not.
NON_BREAKS = ["\x0b", "\x0c", "\x1c", "\x1d", "\x1e", "\x85", " ", " "]


def _git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    (root / "config" / "architecture").mkdir(parents=True)
    _git(root, "init", "-q")
    _git(root, "config", "user.email", "test@example.com")
    _git(root, "config", "user.name", "Test User")
    _git(root, "config", "core.autocrlf", "false")
    shutil.copy(MANDATES_SRC, root / "config" / "architecture" / "mandates.yml")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "init")
    return root


def _stage(repo: Path, name: str, body: str) -> None:
    # Bytes, so the platform does not translate the line endings under test.
    (repo / name).write_bytes(body.encode("utf-8"))
    _git(repo, "add", "-A")


def _commit(repo: Path, name: str, body: str) -> None:
    _stage(repo, name, body)
    _git(repo, "commit", "-q", "-m", name)


def _gate(repo: Path, call_site: str = "ci") -> int:
    return main(["--mode", "staged", "--repo", str(repo), "--call-site", call_site])


# ------------------------------------------------------------------ hunk lines


def test_added_line_starting_with_plus_plus_is_counted() -> None:
    assert _parse_added_lines("@@ -0,0 +1,3 @@\n+++i;\n+b\n+c\n") == {1, 2, 3}


def test_removed_line_starting_with_minus_minus_is_not_counted() -> None:
    assert _parse_added_lines("@@ -1,2 +1 @@\n---i;\n-b\n+c\n") == {1}


def test_file_headers_are_not_added_lines() -> None:
    diff = "diff --git a/a b/a\n--- a/a\n+++ b/a\n@@ -0,0 +1 @@\n+x\n@@ -4,0 +6,2 @@ ctx\n+y\n+z\n"
    assert _parse_added_lines(diff) == {1, 6, 7}


def test_added_line_starting_with_hunk_marker_is_content() -> None:
    assert _parse_added_lines("@@ -0,0 +1,2 @@\n+@@ -1 +9 @@\n+b\n") == {1, 2}


def test_no_newline_marker_is_not_a_line() -> None:
    diff = "@@ -1 +1 @@\n-a\n\\ No newline at end of file\n+b\n\\ No newline at end of file\n"
    assert _parse_added_lines(diff) == {1}


def test_context_lines_advance_the_count() -> None:
    """``diff.interHunkContext`` and ``diff.suppressBlankEmpty`` put context inside a -U0 hunk."""
    assert _parse_added_lines("@@ -1,3 +1,5 @@\n+a\n b\n\n c\n+d\n") == {1, 5}


@pytest.mark.parametrize("char", NON_BREAKS)
def test_only_a_newline_ends_a_diff_line(char: str) -> None:
    assert _parse_added_lines(f"@@ -0,0 +1,3 @@\n+a{char}b\n+b\n+c\n") == {1, 2, 3}


@pytest.mark.parametrize(
    "diff",
    [
        "@@ -0,0 +1,3 @@\n+a\n",  # ends before the header's count
        "@@ -0,0 +1,2 @@\n+a\nnot a diff line\n",
        "@@ nonsense @@\n+a\n",
    ],
)
def test_unreadable_hunk_is_refused(diff: str) -> None:
    with pytest.raises(GitError, match="diff"):
        _parse_added_lines(diff)


def test_gate_reports_violation_after_a_plus_plus_line(repo: Path) -> None:
    _stage(repo, "a.py", 's = """\n++i;\n"""\ntry:\n    g()\nexcept Exception: pass\n')
    assert added_lines(repo, "a.py") == {1, 2, 3, 4, 5, 6}
    assert _gate(repo) == 1


@pytest.mark.parametrize("char", NON_BREAKS)
def test_gate_reports_violation_after_a_line_holding_a_separator(repo: Path, char: str) -> None:
    # One separator on line 2 made splitlines drop line 3 from the added set.
    _stage(repo, "a.py", f"try:\n    g()  # a{char}b\nexcept Exception:\n    pass\n")
    assert _gate(repo) == 1


# ------------------------------------------------- git lines and source lines


def test_gate_reports_violation_in_new_file_holding_lone_cr(repo: Path) -> None:
    """Python ends a line at a lone CR and git does not; the last line has no git line number."""
    _stage(repo, "a.py", "# a\r# b\ntry:\n    g()\nexcept Exception: pass\n")
    assert _gate(repo) == 1


def test_gate_reports_violation_in_hunk_below_an_unchanged_lone_cr(repo: Path) -> None:
    body = "# a\r# b\nx = 1\ntry:\n    g()\nexcept {}:\n    pass\n"
    _commit(repo, "a.py", body.format("ValueError"))
    _stage(repo, "a.py", body.format("Exception"))
    assert _gate(repo) == 1


def test_gate_ignores_untouched_violation_beside_a_lone_cr(repo: Path) -> None:
    body = "# a\r# b\ntry:\n    g()\nexcept Exception:\n    pass\nx = {}\n"
    _commit(repo, "a.py", body.format(1))
    _stage(repo, "a.py", body.format(2))
    assert _gate(repo) == 0


def test_gate_scopes_crlf_file_by_line(repo: Path) -> None:
    body = "try:\r\n    g()\r\nexcept Exception:\r\n    pass\r\nx = {}\r\n"
    _commit(repo, "a.py", body.format(1))
    _stage(repo, "a.py", body.format(2))
    assert _gate(repo) == 0


_TOKEN = "fail-loud.bare-except-ok: reason"


@pytest.mark.parametrize("char", NON_BREAKS)
def test_exemption_token_on_another_line_does_not_exempt(repo: Path, char: str) -> None:
    _stage(
        repo, "a.py", f"# a{char}b\ntry:\n    g()  # {_TOKEN}\nexcept Exception:\n    pass\n"
    )
    assert _gate(repo) == 1


@pytest.mark.parametrize("char", [*NON_BREAKS, "\r"])
def test_exemption_token_on_the_flagged_line_exempts(repo: Path, char: str) -> None:
    _stage(repo, "a.py", f"# a{char}# b\ntry:\n    g()\nexcept Exception:  # {_TOKEN}\n    raise\n")
    assert _gate(repo) == 0


_EMPTY_CATCH_ROW = """- id: fail-loud.empty-catch
  title: Empty catch
  severity: BLOCK
  detection: ast
  detector: empty_catch
  languages: typescript
  call_sites: [ci]
  exemption_tokens: [fail-loud.empty-catch-ok]
  status: enforced
  arch_anchor: "# Fail loud"
"""


@pytest.mark.parametrize("char", [*NON_BREAKS, "\r"])
def test_typescript_exemption_token_on_another_line_does_not_exempt(
    repo: Path, char: str
) -> None:
    """The TypeScript scanner numbers lines at newlines alone, as git does."""
    (repo / "config" / "architecture" / "mandates.yml").write_text(
        _EMPTY_CATCH_ROW, encoding="utf-8"
    )
    body = f"// a{char}// b\nf();  // fail-loud.empty-catch-ok: reason\ntry {{ f(); }} catch (e) {{ }}\n"
    _stage(repo, "a.ts", body)
    assert _gate(repo) == 1


# --------------------------------------------------------------- changed paths


@pytest.mark.parametrize("name", ["é.py", " a.py", "日本.py"])
def test_gate_scans_a_path_git_would_quote_or_a_strip_would_alter(repo: Path, name: str) -> None:
    _stage(repo, name, BAD)
    assert changed_files(repo) == [name]
    assert _gate(repo) == 1


def test_gate_scans_non_ascii_path_in_base_mode(repo: Path) -> None:
    _git(repo, "tag", "base")
    _commit(repo, "é.py", BAD)
    assert main(["--base", "base", "--repo", str(repo), "--call-site", "ci"]) == 1


def test_path_that_is_not_utf8_is_refused(repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    oid = subprocess.run(
        ["git", "hash-object", "-w", "--stdin"],
        cwd=repo, input=BAD.encode("utf-8"), capture_output=True, check=True,
    ).stdout.strip()
    subprocess.run(
        ["git", "update-index", "-z", "--index-info"],
        cwd=repo, input=b"100644 " + oid + b"\t\xff.py\0", capture_output=True, check=True,
    )
    assert _gate(repo) == 1
    assert "not UTF-8" in capsys.readouterr().err
