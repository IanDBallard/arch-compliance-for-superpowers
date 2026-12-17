"""Derived-document label guard: a quoted label in a document must appear in the files it describes."""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from acf.exceptions import AcfInputError, DetectorPackError
from acf.finding import Finding, Severity
from acf.repo import RepoTree

DERIVED_DOCUMENTS_DETECTOR_ID = "derived_document_labels"
DERIVED_DOCUMENTS_MANDATE_ID = "docs.derived-document-labels"
_TRAILING_PUNCTUATION = ".,;:"
_ESCAPE = re.compile(r"\\([\\'\"])")


@dataclass(frozen=True)
class _Document:
    path: str
    describes: list[str]
    exclude: list[str]
    ignore: list[str]


def check_documents(repo_root: Path, params: Mapping[str, Any] | None) -> list[Finding]:
    """Findings for each label a declared document quotes that none of its described files contains."""
    pattern, documents = _read_params(params)
    tree = RepoTree(repo_root)
    locations = {doc.path: _resolve_document(tree, doc.path) for doc in documents}
    document_keys = set(locations)
    cache: dict[str, str] = {}
    findings: list[Finding] = []
    for doc in documents:
        text = _decode(locations[doc.path], doc.path)
        described = [
            location
            for location in tree.files(doc.describes, doc.exclude)
            if tree.key(location) not in document_keys
        ]
        if not described:
            raise AcfInputError(
                f"{DERIVED_DOCUMENTS_DETECTOR_ID}: describes {doc.describes!r} of {doc.path} "
                "matches no file other than the declared documents"
            )
        corpus = [_read_cached(tree, location, cache) for location in described]
        findings.extend(_check_document(doc, text, pattern, corpus))
    return findings


def _check_document(
    doc: _Document, text: str, pattern: re.Pattern[str], corpus: list[str]
) -> list[Finding]:
    first_line: dict[str, int] = {}
    for match in pattern.finditer(text):
        label = _trim(_unescape(match.group(1)))
        if label and label not in first_line:
            first_line[label] = text.count("\n", 0, match.start()) + 1
    findings: list[Finding] = []
    for label, line in first_line.items():
        if label in doc.ignore:
            continue
        if not any(label in contents for contents in corpus):
            findings.append(
                _finding(
                    doc.path,
                    line,
                    f'"{label}" is quoted by this document but appears in none of the files it describes',
                )
            )
    for entry in doc.ignore:
        if entry not in first_line:
            findings.append(
                _finding(
                    doc.path,
                    1,
                    f'ignore entry "{entry}" matches no label in this document',
                )
            )
    return findings


def _finding(path: str, line: int, message: str) -> Finding:
    return Finding(
        mandate_id=DERIVED_DOCUMENTS_MANDATE_ID,
        severity=Severity.BLOCK,
        path=path,
        line=line,
        message=message,
        detector=DERIVED_DOCUMENTS_DETECTOR_ID,
        detection="guard",
    )


def _unescape(label: str) -> str:
    return _ESCAPE.sub(lambda match: match.group(1), label)


def _trim(label: str) -> str:
    label = label.strip()
    if label and label[-1] in _TRAILING_PUNCTUATION:
        label = label[:-1].strip()
    return label


def _resolve_document(tree: RepoTree, path: str) -> Path:
    location = tree.file(path)
    if location is None:
        raise AcfInputError(
            f"{DERIVED_DOCUMENTS_DETECTOR_ID}: declared document {path} is not a file in the repository"
        )
    key = tree.key(location)
    if key != path:
        raise DetectorPackError(
            f'{DERIVED_DOCUMENTS_DETECTOR_ID}: documents[].path "{path}" must be the repository key "{key}"'
        )
    return location


def _read_cached(tree: RepoTree, location: Path, cache: dict[str, str]) -> str:
    key = tree.key(location)
    if key not in cache:
        cache[key] = _decode(location, key)
    return cache[key]


def _decode(location: Path, name: str) -> str:
    try:
        return location.read_bytes().decode("utf-8")
    except UnicodeDecodeError as exc:
        raise AcfInputError(
            f"{DERIVED_DOCUMENTS_DETECTOR_ID}: {name} is not valid UTF-8: {exc}"
        ) from exc


def _read_params(
    params: Mapping[str, Any] | None,
) -> tuple[re.Pattern[str], list[_Document]]:
    if not isinstance(params, Mapping):
        raise DetectorPackError(
            f"{DERIVED_DOCUMENTS_DETECTOR_ID} requires params (label_pattern, documents)"
        )
    raw_pattern = params.get("label_pattern")
    if not isinstance(raw_pattern, str) or not raw_pattern:
        raise DetectorPackError(
            f"{DERIVED_DOCUMENTS_DETECTOR_ID} requires params.label_pattern, a non-empty string"
        )
    try:
        pattern = re.compile(raw_pattern)
    except re.error as exc:
        raise DetectorPackError(
            f"{DERIVED_DOCUMENTS_DETECTOR_ID}: invalid label_pattern {raw_pattern!r}: {exc}"
        ) from exc
    if pattern.groups != 1:
        raise DetectorPackError(
            f"{DERIVED_DOCUMENTS_DETECTOR_ID}: label_pattern {raw_pattern!r} must have exactly one capture group, "
            f"has {pattern.groups}"
        )
    raw_documents = params.get("documents")
    if not isinstance(raw_documents, list) or not raw_documents:
        raise DetectorPackError(
            f"{DERIVED_DOCUMENTS_DETECTOR_ID} requires params.documents, a non-empty list"
        )
    return pattern, [
        _read_document_entry(entry, index) for index, entry in enumerate(raw_documents)
    ]


def _read_document_entry(entry: Any, index: int) -> _Document:
    where = f"{DERIVED_DOCUMENTS_DETECTOR_ID}: documents[{index}]"
    if not isinstance(entry, Mapping):
        raise DetectorPackError(
            f"{where} must be a mapping with path, describes, exclude and ignore"
        )
    path = entry.get("path")
    if not isinstance(path, str) or not path:
        raise DetectorPackError(f"{where} requires path, a non-empty string")
    describes = _string_list(entry, "describes", where)
    if not describes:
        raise DetectorPackError(
            f"{where} requires describes, a non-empty list of globs"
        )
    return _Document(
        path=path,
        describes=describes,
        exclude=_string_list(entry, "exclude", where),
        ignore=_string_list(entry, "ignore", where),
    )


def _string_list(entry: Mapping[str, Any], key: str, where: str) -> list[str]:
    value = entry.get(key)
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise DetectorPackError(f"{where} requires {key}, a list of strings")
    return list(value)
