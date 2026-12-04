"""Per-user, fingerprint-bound approval of a repository's host detector rows.

The store lives at ``~/.acf/approvals.json``, outside every repository, keyed by
``repo_key``: the git common directory and the host's prefix inside it, or the folder
itself when git reports the directory is not a repository. One fingerprint covers every active host row and the
files those rows name, so the hook, the diff gate and ``acf-allow`` agree.

``write_approval`` sits beside ``save_baseline`` (``acf/baseline.py``), which writes an
in-repository artifact in place and raises ``BaselineError``. The approval store is a
per-user file read and rewritten by concurrent processes, so it is replaced whole
(temporary file, then ``os.replace``) and no helper is shared with ``save_baseline``.
"""
from __future__ import annotations

import enum
import hashlib
import json
import os
import tempfile
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal, Mapping

from pydantic import BaseModel, ConfigDict, Field

from acf.diff import git_common_dir
from acf.exceptions import AcfInputError
from acf.loader import load_model_file
from acf.registry import (
    TIER1_CALL_SITES,
    Mandate,
    MandateRegistry,
    locate_detector_file,
    parse_host_detector_ref,
)
from acf.repo import STORE_REL, RepoTree


class ApprovalEntry(BaseModel):
    model_config = ConfigDict(extra="forbid")
    fingerprint: str
    approved: str


class ApprovalStore(BaseModel):
    model_config = ConfigDict(extra="forbid")
    version: Literal[1] = 1
    repos: dict[str, ApprovalEntry] = Field(default_factory=dict)


class ApprovalState(enum.Enum):
    NOT_NEEDED = "not_needed"
    APPROVED = "approved"
    MISSING = "missing"
    STALE = "stale"
    STORE_IN_REPO = "store_in_repo"


@dataclass(frozen=True)
class Approval:
    state: ApprovalState
    digests: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class RepoKey:
    key: str
    scope: Literal["repository", "folder"]


def repo_key(repo: Path) -> RepoKey:
    located = git_common_dir(repo)
    if located is None:
        return RepoKey(RepoTree(repo).root.as_posix(), "folder")
    common, prefix = located
    return RepoKey(f"{common.as_posix()}::{prefix}", "repository")


SCOPE_TEXT: Mapping[str, str] = {
    "repository": "every worktree of this repository",
    "folder": "this folder only",
}

HELPER_LIMIT = (
    "Note: imported modules are not covered; a change confined to a module a detector "
    "imports runs under this approval."
)

APPROVAL_CHANNEL_TEXT = (
    "at a permission prompt the user answers or in the user's own terminal"
)


def describe_approval(
    repo: Path, rows: list[Mandate], digests: Mapping[str, str]
) -> list[str]:
    key = repo_key(repo)
    lines = [
        f"repository: {key.key} ({SCOPE_TEXT[key.scope]})",
        "Approving these host detector rows:",
    ]
    lines.extend(f"  {row.id}  {row.detector}" for row in rows)
    lines.append("and these detector files (SHA-256):")
    lines.extend(f"  {rel_path}  {digest}" for rel_path, digest in digests.items())
    lines.append(f"fingerprint: {fingerprint(rows, digests)}")
    lines.append(HELPER_LIMIT)
    return lines


def store_path() -> Path:
    try:
        return Path.home() / STORE_REL
    except RuntimeError as exc:
        raise AcfInputError(f"cannot locate the approval store: {exc}") from exc


def read_store(path: Path) -> ApprovalStore:
    if not path.is_file():
        return ApprovalStore()
    return load_model_file(path, ApprovalStore, subject="approval store", fmt="json")


def approval_rows(registry: MandateRegistry) -> list[Mandate]:
    return sorted(registry.host_rows(TIER1_CALL_SITES), key=lambda m: m.id)


def located_detector_files(repo: Path, rows: list[Mandate]) -> dict[str, Path]:
    """Each host row's detector file, keyed by its POSIX path, located inside the repo."""
    tree = RepoTree(repo)
    located: dict[str, Path] = {}
    for row in rows:
        rel_path = parse_host_detector_ref(row.detector)[0]
        if rel_path in located:
            continue
        try:
            _, path = locate_detector_file(tree, row.detector)
        except OSError as exc:
            raise AcfInputError(f"cannot read host detector file {rel_path!r}: {exc}") from exc
        if path is None:
            raise AcfInputError(
                f"host detector file not found: {rel_path!r} under {tree.root.as_posix()}"
            )
        located[rel_path] = path
    return located


def file_digests(repo: Path, rows: list[Mandate]) -> dict[str, str]:
    digests: dict[str, str] = {}
    for rel_path, path in located_detector_files(repo, rows).items():
        try:
            digests[rel_path] = hashlib.sha256(path.read_bytes()).hexdigest()
        except OSError as exc:
            raise AcfInputError(f"cannot read host detector file {rel_path!r}: {exc}") from exc
    return digests


def fingerprint(rows: list[Mandate], digests: Mapping[str, str]) -> str:
    text = json.dumps(
        {"rows": [m.model_dump(mode="json") for m in rows], "files": digests},
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def reason(state: ApprovalState, store: Path) -> str:
    if state is ApprovalState.MISSING:
        return "no approval for this repository"
    if state is ApprovalState.STALE:
        return "the host rows or detector files changed since approval"
    if state is ApprovalState.STORE_IN_REPO:
        return f"the approval store {store.as_posix()} is inside the repository"
    raise ValueError(f"no reason text for approval state {state.name}")


def _store_inside_repo(repo: Path, store: Path) -> bool:
    return RepoTree(repo).contained(str(store)) is not None


def check_approval(
    repo: Path, registry: MandateRegistry, call_sites: frozenset[str]
) -> Approval:
    if not registry.host_rows(call_sites):
        return Approval(ApprovalState.NOT_NEEDED, {})
    store = store_path()
    if _store_inside_repo(repo, store):
        return Approval(ApprovalState.STORE_IN_REPO, {})
    rows = approval_rows(registry)
    digests = file_digests(repo, rows)
    entry = read_store(store).repos.get(repo_key(repo).key)
    if entry is None:
        return Approval(ApprovalState.MISSING, {})
    if entry.fingerprint != fingerprint(rows, digests):
        return Approval(ApprovalState.STALE, {})
    return Approval(ApprovalState.APPROVED, digests)


def require_approval(
    repo: Path, registry: MandateRegistry, call_sites: frozenset[str]
) -> Approval:
    result = check_approval(repo, registry, call_sites)
    if result.state in (ApprovalState.NOT_NEEDED, ApprovalState.APPROVED):
        return result
    ids = ", ".join(m.id for m in approval_rows(registry))
    raise AcfInputError(
        f"host detectors need approval: {reason(result.state, store_path())}; rows: {ids}. "
        "Ask the user to approve them: follow the acf-approve skill (acf-approval-status, "
        f"a review for the user, then acf-allow --fingerprint {APPROVAL_CHANNEL_TEXT}). "
        "A CI workflow, or a run with --mandates naming another file, "
        "passes --trusted-checkout."
    )


def write_approval(
    repo: Path,
    registry: MandateRegistry,
    *,
    revoke: bool = False,
    digests: Mapping[str, str] | None = None,
) -> None:
    store = store_path()
    if _store_inside_repo(repo, store):
        raise AcfInputError(reason(ApprovalState.STORE_IN_REPO, store))
    key = repo_key(repo).key
    data = read_store(store)
    if revoke:
        data.repos.pop(key, None)
    else:
        rows = approval_rows(registry)
        data.repos[key] = ApprovalEntry(
            fingerprint=fingerprint(rows, file_digests(repo, rows) if digests is None else digests),
            approved=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        )
    tmp_name: str | None = None
    try:
        store.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            dir=store.parent, delete=False, suffix=".tmp", mode="w", encoding="utf-8"
        ) as handle:
            tmp_name = handle.name
            handle.write(data.model_dump_json(indent=2) + "\n")
        os.replace(tmp_name, store)
    except OSError as exc:
        if tmp_name is not None:
            try:
                os.unlink(tmp_name)
            except OSError:  # fail-loud.bare-except-ok: best-effort cleanup; the original error is raised below
                pass
        raise AcfInputError(f"cannot write approval store {store.as_posix()}: {exc}") from exc
