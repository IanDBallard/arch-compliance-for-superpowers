"""Host setup drift, coverage adequacy, and gate redundancy diagnostics."""
from __future__ import annotations

from pathlib import Path

from acf.detectors import load_gate_registry
from acf.doctor.config import ci_texts, lint_tools, load_doctor_config
from acf.doctor.wiring import (
    host_detector_lint_hits,
    lint_findings,
    llm_findings,
    pin_findings,
)
from acf.repo import MANDATES_REL


def run_checks(repo: Path) -> list[str]:
    """Every default wiring finding line, each starting with its severity."""
    registry = load_gate_registry(repo, repo / MANDATES_REL)
    cfg = load_doctor_config(repo)
    findings: list[str] = []
    ci = ci_texts(repo, cfg, findings)
    if ci is not None:
        findings += pin_findings(ci) + llm_findings(registry, ci)
    hits = host_detector_lint_hits(repo, registry, lint_tools(repo))
    findings += lint_findings(hits)
    return findings


__all__ = ["run_checks"]
