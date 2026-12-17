from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from acf.detectors.derived_documents import (
    DERIVED_DOCUMENTS_DETECTOR_ID,
    DERIVED_DOCUMENTS_MANDATE_ID,
    check_documents,
)
from acf.exceptions import AcfInputError, DetectorPackError
from acf.finding import Severity

LABEL_PATTERN = '"([^"\\n]{1,60})"'


def _repo(tmp_path: Path, files: dict[str, str | bytes]) -> Path:
    for name, content in files.items():
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(
            content if isinstance(content, bytes) else content.encode("utf-8")
        )
    return tmp_path


def _params(**over: Any) -> dict[str, Any]:
    params: dict[str, Any] = {
        "label_pattern": LABEL_PATTERN,
        "documents": [
            {
                "path": "docs/guide.md",
                "describes": ["src/**/*.py"],
                "exclude": [],
                "ignore": [],
            }
        ],
    }
    params.update(over)
    return params


def _doc(
    path: str = "docs/guide.md",
    describes: list[str] | None = None,
    ignore: list[str] | None = None,
    exclude: Any = None,
) -> dict[str, Any]:
    return {
        "path": path,
        "describes": ["src/**/*.py"] if describes is None else describes,
        "exclude": [] if exclude is None else exclude,
        "ignore": [] if ignore is None else ignore,
    }


def test_label_present_passes(tmp_path: Path) -> None:
    repo = _repo(
        tmp_path, {"docs/guide.md": 'Press "Apply".', "src/a.py": 'X = "Apply"\n'}
    )
    assert check_documents(repo, _params()) == []


def test_label_absent_reports_line(tmp_path: Path) -> None:
    repo = _repo(
        tmp_path, {"docs/guide.md": 'intro\nPress "Gone".', "src/a.py": "x = 1\n"}
    )
    findings = check_documents(repo, _params())
    assert len(findings) == 1
    finding = findings[0]
    assert finding.path == "docs/guide.md"
    assert finding.line == 2
    assert (
        finding.message
        == '"Gone" is quoted by this document but appears in none of the files it describes'
    )
    assert finding.mandate_id == DERIVED_DOCUMENTS_MANDATE_ID
    assert finding.severity is Severity.BLOCK
    assert finding.detector == DERIVED_DOCUMENTS_DETECTOR_ID
    assert finding.detection == "guard"


def test_label_only_in_undescribed_file_fails(tmp_path: Path) -> None:
    repo = _repo(
        tmp_path,
        {
            "docs/guide.md": 'Press "Gone".',
            "src/a.py": "x = 1\n",
            "other/b.py": 'Y = "Gone"\n',
        },
    )
    assert len(check_documents(repo, _params())) == 1


def test_label_only_in_the_document_fails(tmp_path: Path) -> None:
    repo = _repo(tmp_path, {"docs/guide.md": 'Press "Gone".', "src/a.py": "x = 1\n"})
    params = _params(documents=[_doc(describes=["docs/**/*.md", "src/**/*.py"])])
    assert len(check_documents(repo, params)) == 1


def test_label_only_in_another_declared_document_fails(tmp_path: Path) -> None:
    repo = _repo(
        tmp_path,
        {
            "docs/a.md": 'Press "Shared".',
            "docs/b.md": "Shared\n",
            "src/a.py": "x = 1\n",
        },
    )
    describes = ["docs/**/*.md", "src/**/*.py"]
    params = _params(
        documents=[_doc("docs/a.md", describes), _doc("docs/b.md", describes)]
    )
    findings = check_documents(repo, params)
    assert [f.path for f in findings] == ["docs/a.md"]


def test_deleted_described_file_fails(tmp_path: Path) -> None:
    repo = _repo(
        tmp_path,
        {
            "docs/guide.md": 'Press "Apply".',
            "src/a.py": 'X = "Apply"\n',
            "src/keep.py": "x = 1\n",
        },
    )
    assert check_documents(repo, _params()) == []
    (repo / "src" / "a.py").unlink()
    assert len(check_documents(repo, _params())) == 1


def test_trailing_punctuation_trimmed(tmp_path: Path) -> None:
    repo = _repo(tmp_path, {"docs/guide.md": 'Press "Apply."', "src/a.py": "Apply\n"})
    assert check_documents(repo, _params()) == []


def test_ignored_label_skipped(tmp_path: Path) -> None:
    repo = _repo(tmp_path, {"docs/guide.md": 'Press "Gone".', "src/a.py": "x = 1\n"})
    assert check_documents(repo, _params(documents=[_doc(ignore=["Gone"])])) == []


def test_unused_ignore_entry_reports_line_1(tmp_path: Path) -> None:
    repo = _repo(tmp_path, {"docs/guide.md": 'Press "Apply".', "src/a.py": "Apply\n"})
    findings = check_documents(repo, _params(documents=[_doc(ignore=["Old"])]))
    assert len(findings) == 1
    assert findings[0].line == 1
    assert findings[0].path == "docs/guide.md"
    assert findings[0].message == 'ignore entry "Old" matches no label in this document'


def test_label_quoted_twice_reports_once_at_first_line(tmp_path: Path) -> None:
    repo = _repo(
        tmp_path, {"docs/guide.md": 'a\n"Gone"\nb\n"Gone"\n', "src/a.py": "x = 1\n"}
    )
    findings = check_documents(repo, _params())
    assert len(findings) == 1
    assert findings[0].line == 2


def test_crlf_document_line_numbers(tmp_path: Path) -> None:
    repo = _repo(
        tmp_path,
        {"docs/guide.md": b'a\r\nb\r\nPress "Gone".\r\n', "src/a.py": "x = 1\n"},
    )
    findings = check_documents(repo, _params())
    assert len(findings) == 1
    assert findings[0].line == 3
    repo2 = _repo(
        tmp_path / "second", {"docs/guide.md": b'"Apply"\r\n', "src/a.py": "Apply\n"}
    )
    assert check_documents(repo2, _params()) == []


def test_regex_and_non_ascii_labels_are_plain_text(tmp_path: Path) -> None:
    repo = _repo(
        tmp_path,
        {
            "docs/guide.md": '"Open (beta)" and "3 recipes · Undo"',
            "src/a.py": 'A = "Open (beta)"\nB = "3 recipes · Undo"\n',
        },
    )
    assert check_documents(repo, _params()) == []
    repo2 = _repo(
        tmp_path / "second",
        {"docs/guide.md": '"Open (bet.)"', "src/a.py": 'A = "Open (beta)"\n'},
    )
    assert len(check_documents(repo2, _params())) == 1


def test_empty_label_after_trimming_is_skipped(tmp_path: Path) -> None:
    repo = _repo(tmp_path, {"docs/guide.md": 'A "." B', "src/a.py": "x = 1\n"})
    assert check_documents(repo, _params()) == []


def test_root_document_does_not_remove_nested_namesake(tmp_path: Path) -> None:
    repo = _repo(tmp_path, {"GUIDE.md": 'Press "Apply".', "docs/GUIDE.md": "Apply\n"})
    params = _params(documents=[_doc("GUIDE.md", ["**/*.md"])])
    assert check_documents(repo, params) == []


@pytest.mark.parametrize("path", ["./docs/guide.md", "docs//guide.md"])
def test_non_canonical_document_path_raises(tmp_path: Path, path: str) -> None:
    repo = _repo(
        tmp_path, {"docs/guide.md": 'Press "Apply".', "docs/other.md": "Apply\n"}
    )
    params = _params(documents=[_doc(path, ["docs/*.md"])])
    with pytest.raises(DetectorPackError, match="must be the repository key"):
        check_documents(repo, params)


def test_canonical_document_path_works(tmp_path: Path) -> None:
    repo = _repo(
        tmp_path, {"docs/guide.md": 'Press "Apply".', "docs/other.md": "Apply\n"}
    )
    params = _params(documents=[_doc("docs/guide.md", ["docs/*.md"])])
    assert check_documents(repo, params) == []


def test_missing_document_raises(tmp_path: Path) -> None:
    repo = _repo(tmp_path, {"src/a.py": "x = 1\n"})
    with pytest.raises(AcfInputError):
        check_documents(repo, _params())


def test_document_path_is_a_directory_raises(tmp_path: Path) -> None:
    repo = _repo(tmp_path, {"docs/guide.md/inner.md": "x", "src/a.py": "x = 1\n"})
    with pytest.raises(AcfInputError):
        check_documents(repo, _params())


def test_describes_matching_nothing_raises(tmp_path: Path) -> None:
    repo = _repo(tmp_path, {"docs/guide.md": 'Press "Apply".'})
    with pytest.raises(AcfInputError):
        check_documents(repo, _params())


def test_undecodable_described_file_raises(tmp_path: Path) -> None:
    repo = _repo(
        tmp_path, {"docs/guide.md": 'Press "Apply".', "src/a.py": b"\xff\xfe\x00bad"}
    )
    with pytest.raises(AcfInputError):
        check_documents(repo, _params())


def test_undecodable_document_raises(tmp_path: Path) -> None:
    repo = _repo(tmp_path, {"docs/guide.md": b"\xff\xfe\x00bad", "src/a.py": "x = 1\n"})
    with pytest.raises(AcfInputError):
        check_documents(repo, _params())


@pytest.mark.parametrize(
    "params",
    [
        None,
        {},
        {"documents": [_doc()]},
        _params(label_pattern="("),
        _params(label_pattern='"[^"]+"'),
        _params(label_pattern='"(a)(b)"'),
        _params(documents=[]),
        _params(documents=[{"describes": ["src/**/*.py"], "exclude": [], "ignore": []}]),
        _params(documents=[{"path": "docs/guide.md", "exclude": [], "ignore": []}]),
        _params(
            documents=[
                {"path": "docs/guide.md", "describes": ["src/**/*.py"], "exclude": []}
            ]
        ),
        _params(
            documents=[
                {"path": "docs/guide.md", "describes": ["src/**/*.py"], "ignore": []}
            ]
        ),
        _params(documents=[_doc(exclude="vendor/")]),
        _params(documents=[_doc(exclude=[1])]),
        _params(documents=[_doc(describes=[])]),
        _params(documents=[_doc(ignore=[1])]),
        _params(documents=["docs/guide.md"]),
        _params(documents=[_doc(path="")]),
        _params(
            documents=[
                {
                    "path": "docs/guide.md",
                    "describes": ["src/**/*.py"],
                    "exclude": [],
                    "ignore": "x",
                }
            ]
        ),
    ],
)
def test_bad_params_raise(tmp_path: Path, params: Any) -> None:
    repo = _repo(tmp_path, {"docs/guide.md": 'Press "Apply".', "src/a.py": "Apply\n"})
    with pytest.raises(DetectorPackError):
        check_documents(repo, params)


def test_label_only_under_excluded_folder_fails(tmp_path: Path) -> None:
    repo = _repo(
        tmp_path,
        {
            "docs/guide.md": 'Press "Apply".',
            "src/vendor/x.py": 'X = "Apply"\n',
            "src/a.py": "x = 1\n",
        },
    )
    assert check_documents(repo, _params()) == []
    findings = check_documents(repo, _params(documents=[_doc(exclude=["vendor/"])]))
    assert len(findings) == 1


def test_escaped_apostrophe_passes(tmp_path: Path) -> None:
    repo = _repo(
        tmp_path,
        {"docs/guide.md": 'Press "Time\\\'s up".', "src/a.py": "x = \"Time's up\"\n"},
    )
    assert check_documents(repo, _params()) == []


def test_escaped_backslash_and_quote(tmp_path: Path) -> None:
    params = _params(label_pattern="'([^'\\n]+)'")
    repo = _repo(
        tmp_path,
        {
            "docs/guide.md": "Use 'a\\\\b' and 'c\\\"d'.",
            "src/a.py": 'x = "a\\b c\"d"\n',
        },
    )
    assert check_documents(repo, params) == []
    repo2 = _repo(
        tmp_path / "two",
        {"docs/guide.md": "Use 'a\\\\b'.", "src/a.py": 'x = "a\\\\b"\n'},
    )
    assert len(check_documents(repo2, params)) == 1


def test_ignore_matches_unescaped_label(tmp_path: Path) -> None:
    repo = _repo(
        tmp_path,
        {"docs/guide.md": 'Press "Gone\\\'s".', "src/a.py": "x = 1\n"},
    )
    assert check_documents(repo, _params(documents=[_doc(ignore=["Gone's"])])) == []
