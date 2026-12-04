"""CLI: read-only check of a host's ACF setup for drift (spec D6).

The checks are framework mechanics. What they compare against is declared elsewhere:
lint tool names by the technology packs the host's review declaration selects, and the
CI files by the host's doctor declaration. A check whose declaration is absent is
skipped. Detector modules are read as text and never imported.
"""
from __future__ import annotations

import argparse
import re
import sys
from importlib.metadata import version
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

from acf.adr.contract import PosixStr
from acf.approval import located_detector_files
from acf.detectors import load_gate_registry
from acf.exceptions import AcfInputError, UnknownDetectorError
from acf.loader import load_model_file
from acf.registry import (
    DIFF_CALL_SITES,
    HOOK_CALL_SITES,
    MandateRegistry,
    parse_host_detector_ref,
    unrun_llm_notice,
    unrun_llm_rows,
)
from acf.repo import DOCTOR_REL, MANDATES_REL, REVIEW_REL, RepoTree, resolve_repo
from acf.review.host import load_review_config
from acf.review.packs import load_packs

_PIN = re.compile(r"actions/check-diff@(\S+)")
_CI_SUFFIXES = frozenset({".yml", ".yaml"})


class DoctorHostConfig(BaseModel):
    """The host's CI files: each a file, or a directory whose YAML files are read."""

    model_config = ConfigDict(extra="forbid")

    ci_files: list[PosixStr] = Field(min_length=1)


def _ci_texts(repo: Path, findings: list[str]) -> list[tuple[str, str]] | None:
    """The declared CI files as (key, text); None when the host declares none."""
    if not (repo / DOCTOR_REL).is_file():
        return None
    cfg = load_model_file(repo / DOCTOR_REL, DoctorHostConfig, subject="doctor host config", fmt="yaml")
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
        paths.extend(p for p in sorted(directory.iterdir()) if p.is_file() and p.suffix in _CI_SUFFIXES)
    return [(tree.key(p), p.read_text(encoding="utf-8")) for p in paths]


def _lint_tools(repo: Path) -> list[str]:
    """Lint tool names of the packs the host's review declaration selects; none without one."""
    if not (repo / REVIEW_REL).is_file():
        return []
    tools: list[str] = []
    for pack in load_packs(load_review_config(repo).packs).values():
        tools.extend(t for t in pack.lint_tools if t not in tools)
    return tools


def _pin_findings(ci: list[tuple[str, str]]) -> list[str]:
    want = f"v{version('acf')}"
    return [
        f"WARN {key}: check-diff action pinned to {pin}; installed acf is {want}"
        for key, text in ci
        for pin in _PIN.findall(text)
        if pin != want
    ]



def _llm_findings(registry: MandateRegistry, ci: list[tuple[str, str]]) -> list[str]:
    """An llm row at a diff site is dead unless some declared CI file runs acf-check-llm."""
    if any("acf-check-llm" in text for _, text in ci):
        return []
    return [
        f"ERROR {unrun_llm_notice(row, site)} (no declared CI file names acf-check-llm)"
        for row, site in unrun_llm_rows(registry, DIFF_CALL_SITES)
    ]

def _lint_findings(repo: Path, registry: MandateRegistry, tools: list[str]) -> list[str]:
    if not tools:
        return []
    lint = re.compile(r"\b(" + "|".join(re.escape(t) for t in tools) + r")\b")
    rows = [m for m in registry.mandates if m.is_active and m.is_host_row]
    located = located_detector_files(repo, rows)
    findings: list[str] = []
    for row in rows:
        if HOOK_CALL_SITES.intersection(row.call_sites):   # an edit-time site: lint-like feedback is wanted
            continue
        rel_path = parse_host_detector_ref(row.detector)[0]
        if lint.search(located[rel_path].read_text(encoding="utf-8")):
            findings.append(
                f"WARN {row.id}: detector {rel_path} may duplicate lint; "
                "give it an edit-time site or remove it"
            )
    return findings


def run_checks(repo: Path) -> list[str]:
    """Every finding line, each starting with its severity."""
    registry = load_gate_registry(repo, repo / MANDATES_REL)
    findings: list[str] = []
    ci = _ci_texts(repo, findings)
    if ci is not None:
        findings += _pin_findings(ci) + _llm_findings(registry, ci)
    findings += _lint_findings(repo, registry, _lint_tools(repo))
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="acf-doctor", description="Report drift in this host's ACF setup (read-only)."
    )
    parser.add_argument("--repo", type=Path, default=None, help="Host repository root.")
    args = parser.parse_args(argv)
    try:
        findings = run_checks(resolve_repo(args.repo))
    except (AcfInputError, UnknownDetectorError, OSError) as exc:
        print(f"acf: {exc}", file=sys.stderr)
        return 1
    for line in findings:
        print(line)
    return 1 if any(line.startswith("ERROR") for line in findings) else 0


if __name__ == "__main__":
    raise SystemExit(main())
