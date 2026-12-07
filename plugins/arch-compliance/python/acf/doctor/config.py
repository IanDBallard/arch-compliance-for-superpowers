"""Doctor host declaration loader and CI/pack readers."""
from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

from acf.adr.contract import PosixStr
from acf.loader import load_model_file
from acf.repo import DOCTOR_REL, REVIEW_REL, RepoTree
from acf.review.host import load_review_config
from acf.review.packs import load_packs

_CI_SUFFIXES = frozenset({".yml", ".yaml"})


class DoctorHostConfig(BaseModel):
    """Optional host declarations for ``acf-doctor``."""

    model_config = ConfigDict(extra="forbid")

    ci_files: list[PosixStr] = Field(default_factory=list)
    non_rule_headings: list[str] = Field(default_factory=list)


def load_doctor_config(repo: Path) -> DoctorHostConfig | None:
    """Load the host doctor declaration (``DOCTOR_REL``) if present, else ``None``."""
    if not (repo / DOCTOR_REL).is_file():
        return None
    return load_model_file(
        repo / DOCTOR_REL, DoctorHostConfig, subject="doctor host config", fmt="yaml"
    )


def ci_texts(
    repo: Path, cfg: DoctorHostConfig | None, findings: list[str]
) -> list[tuple[str, str]] | None:
    """The declared CI files as ``(key, text)``; ``None`` when no CI files are declared."""
    if cfg is None or not cfg.ci_files:
        return None
    tree = RepoTree(repo)
    paths: list[Path] = []
    for entry in cfg.ci_files:
        located = tree.file(entry)
        if located is not None:
            paths.append(located)
            continue
        directory = tree.directory(entry)
        if directory is None:
            findings.append(f"ERROR declared CI file {entry!r} not found")
            continue
        paths.extend(
            p for p in sorted(directory.iterdir()) if p.is_file() and p.suffix in _CI_SUFFIXES
        )
    return [(tree.key(p), p.read_text(encoding="utf-8")) for p in paths]


def lint_tools(repo: Path) -> list[str]:
    """Lint tool names of the packs the host's review declaration selects; none without one."""
    if not (repo / REVIEW_REL).is_file():
        return []
    tools: list[str] = []
    for pack in load_packs(load_review_config(repo).packs).values():
        tools.extend(t for t in pack.lint_tools if t not in tools)
    return tools
