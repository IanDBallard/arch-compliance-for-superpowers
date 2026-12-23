"""A diff that only deletes lines puts nothing in scope; an unreadable one puts the whole file in."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

from acf.cli_check_diff import main
from acf.detectors.facade_sinks import scan_facade_sinks
from acf.detectors.fsm_guard import scan_fsm_writes
from acf.detectors.python_pack import scan_python_file
from acf.detectors.typescript_bridge import scan_typescript_file
from acf.diff import added_lines
from acf.engine import is_in_scope

OLD_PY = "x = 1\ny = 2\ntry:\n    g()\nexcept Exception:\n    raise\n"
OLD_TS = "f();\ng();\ntry { f(); } catch (e) { }\n"
OLD_SVELTE = f'<script lang="ts">\n{OLD_TS}</script>\n'

_HOST_MODULE = """from acf.detectors.host import HostHit
from acf.engine import is_in_scope


def scan(text, path, added_lines, *, tree, params):
    for n, line in enumerate(text.splitlines(), 1):
        if "MARK" in line and is_in_scope(n, added_lines):
            yield HostHit(path=path, line=n, message="mark")
"""


def _row(mandate_id: str, detector: str, languages: str) -> str:
    return f"""- id: {mandate_id}
  title: {mandate_id}
  severity: BLOCK
  detection: ast
  detector: {detector}
  languages: {languages}
  call_sites: [ci]
  exemption_tokens: [{mandate_id}-ok]
  status: enforced
  arch_anchor: "# A"
"""


_ROWS = (
    _row("fail-loud.bare-except", "fail_loud_bare_except", "python")
    + _row("fail-loud.empty-catch", "empty_catch", "typescript")
    + _row("host.mark", "hostdet.py:scan", "both")
)


def _git(repo: Path, *args: str, check: bool = True) -> None:
    subprocess.run(["git", *args], cwd=repo, check=check, capture_output=True)


def _write(repo: Path, name: str, body: str) -> None:
    (repo / name).write_bytes(body.encode("utf-8"))


def _commit(repo: Path, name: str, body: str) -> None:
    _write(repo, name, body)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", name)


@pytest.fixture
def repo(tmp_path: Path, fresh_host_loader) -> Path:
    root = tmp_path / "repo"
    (root / "config" / "architecture").mkdir(parents=True)
    _git(root, "init", "-q", "-b", "main")
    _git(root, "config", "user.email", "test@example.com")
    _git(root, "config", "user.name", "Test User")
    _git(root, "config", "core.autocrlf", "false")
    _write(root, "config/architecture/mandates.yml", _ROWS)
    _commit(root, "hostdet.py", _HOST_MODULE)
    return root


def _gate(repo: Path, scope: str) -> int:
    args = ["--base", "base"] if scope == "base" else ["--mode", scope]
    return main([*args, "--repo", str(repo), "--call-site", "ci", "--trusted-checkout"])


def _assert_blocks(repo: Path, scope: str, name: str, capsys: pytest.CaptureFixture[str]) -> None:
    """The finding itself, because a refused run exits 1 as well."""
    assert _gate(repo, scope) == 1
    out = capsys.readouterr().out
    assert out.startswith("BLOCK ") and f" {name}:" in out


def _change(repo: Path, scope: str, name: str, before: str, after: str) -> None:
    """Commit ``before``, then make ``after`` the change ``scope`` looks at."""
    _commit(repo, name, before)
    _git(repo, "tag", "base")
    _write(repo, name, after)
    if scope != "worktree":
        _git(repo, "add", "-A")
    if scope == "base":
        _git(repo, "commit", "-q", "-m", "change")


SCOPES = ["staged", "worktree", "base"]
SOURCES = [
    ("a.py", OLD_PY, "y = 2\n"),
    ("a.ts", OLD_TS, "g();\n"),
    ("a.svelte", OLD_SVELTE, "g();\n"),
    ("h.py", "x = 1\ny = 2\nz = 'MARK'\n", "y = 2\n"),
]


# ------------------------------------------------------------- the gate


@pytest.mark.parametrize("scope", SCOPES)
@pytest.mark.parametrize(("name", "old", "removed"), SOURCES, ids=[s[0] for s in SOURCES])
def test_deleting_lines_does_not_report_an_untouched_violation(
    repo: Path,
    capsys: pytest.CaptureFixture[str],
    scope: str,
    name: str,
    old: str,
    removed: str,
) -> None:
    _change(repo, scope, name, old, old.replace(removed, ""))
    assert _gate(repo, scope) == 0
    assert capsys.readouterr().out == "No findings.\n"


@pytest.mark.parametrize("scope", SCOPES)
@pytest.mark.parametrize(("name", "old", "removed"), SOURCES, ids=[s[0] for s in SOURCES])
def test_adding_a_violation_still_blocks(
    repo: Path,
    capsys: pytest.CaptureFixture[str],
    scope: str,
    name: str,
    old: str,
    removed: str,
) -> None:
    clean = "" if name != "a.svelte" else "<p>x</p>\n"
    _change(repo, scope, name, clean, clean + old)
    _assert_blocks(repo, scope, name, capsys)


@pytest.mark.parametrize(("name", "old", "removed"), SOURCES, ids=[s[0] for s in SOURCES])
def test_a_renamed_file_is_scanned_whole(
    repo: Path, capsys: pytest.CaptureFixture[str], name: str, old: str, removed: str
) -> None:
    _commit(repo, name, old)
    renamed = f"renamed{Path(name).suffix}"
    _git(repo, "mv", name, renamed)
    _assert_blocks(repo, "staged", renamed, capsys)


@pytest.mark.parametrize(("name", "old", "removed"), SOURCES, ids=[s[0] for s in SOURCES])
def test_a_new_file_is_scanned_whole(
    repo: Path, capsys: pytest.CaptureFixture[str], name: str, old: str, removed: str
) -> None:
    _write(repo, name, old)
    _git(repo, "add", "-A")
    _assert_blocks(repo, "staged", name, capsys)


def test_a_mode_only_change_reports_nothing(repo: Path) -> None:
    _commit(repo, "a.py", OLD_PY)
    _git(repo, "update-index", "--chmod=+x", "a.py")
    assert added_lines(repo, "a.py") == set()
    assert _gate(repo, "staged") == 0


# ------------------------------------- git shows no lines: the whole file is in scope


@pytest.mark.parametrize("attribute", ["-diff", "binary"])
def test_a_file_git_will_not_diff_is_scanned_whole(
    repo: Path, capsys: pytest.CaptureFixture[str], attribute: str
) -> None:
    _commit(repo, ".gitattributes", f"a.py {attribute}\n")
    _write(repo, "a.py", OLD_PY)
    _git(repo, "add", "-A")
    assert added_lines(repo, "a.py") is None
    _assert_blocks(repo, "staged", "a.py", capsys)


def test_an_external_diff_tool_leaves_the_whole_file_in_scope(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _write(repo, "a.py", OLD_PY)
    _git(repo, "add", "-A")
    _git(repo, "config", "diff.external", "echo")
    assert added_lines(repo, "a.py") is None
    _assert_blocks(repo, "staged", "a.py", capsys)


def test_an_unresolved_merge_is_scanned_whole(repo: Path) -> None:
    _commit(repo, "a.py", "x = 0\n")
    _git(repo, "checkout", "-q", "-b", "side")
    _commit(repo, "a.py", "x = 1\n")
    _git(repo, "checkout", "-q", "main")
    _commit(repo, "a.py", "x = 2\n")
    _git(repo, "merge", "side", check=False)
    _write(repo, "a.py", OLD_PY)
    assert added_lines(repo, "a.py", "worktree") is None


# ---------------------------------------------------------- each scanner


def test_scope_distinguishes_no_diff_from_no_added_lines() -> None:
    assert is_in_scope(3, None)
    assert not is_in_scope(3, frozenset())


def test_python_scanners_read_none_as_whole_file_and_empty_as_nothing() -> None:
    sink = "def save():\n    open('index.yml', 'w').write('x')\n"
    fsm = "def advance(job):\n    job.state = 'done'\n"
    assert scan_python_file(OLD_PY, "a.py", added_lines=None)
    assert scan_python_file(OLD_PY, "a.py", added_lines=frozenset()) == []
    for scan, text in ((_facade, sink), (_fsm, fsm)):
        assert scan(text, None)
        assert scan(text, frozenset()) == []


def _facade(text: str, lines: frozenset[int] | None) -> list:
    return scan_facade_sinks(text, "a.py", lines, target_literal_re=r"index\.yml")


def _fsm(text: str, lines: frozenset[int] | None) -> list:
    return scan_fsm_writes(text, "a.py", lines, state_field="state", validator_name="check")


def test_typescript_scanner_reads_none_as_whole_file_and_empty_as_nothing(tmp_path: Path) -> None:
    path = tmp_path / "a.ts"
    path.write_text(OLD_TS, encoding="utf-8")
    assert [f.line for f in scan_typescript_file(path, added_lines=None)] == [3]
    assert scan_typescript_file(path, added_lines=frozenset()) == []


@pytest.mark.parametrize("args", [["--lines", "x"], ["--lines", "0"], ["--lines", "1,,2"], ["--lines"]])
def test_typescript_scanner_refuses_an_unreadable_line_filter(tmp_path: Path, args: list[str]) -> None:
    """Dropping a bad entry would narrow the scope, and could empty it, without a word."""
    from acf.detectors import typescript_bridge as bridge

    path = tmp_path / "a.ts"
    path.write_text(OLD_TS, encoding="utf-8")
    pack = bridge._PACK_ROOT
    proc = subprocess.run(
        [bridge._node_executable(), str(bridge._tsx_entry(pack)), "src/scan.ts",
         "--file", str(path), *args],
        cwd=pack, capture_output=True, encoding="utf-8", check=False,
    )
    assert proc.returncode == 2
    assert "--lines" in proc.stderr
