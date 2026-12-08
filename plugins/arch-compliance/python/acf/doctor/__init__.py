"""Host setup drift, coverage adequacy, and gate redundancy diagnostics."""
from __future__ import annotations

from pathlib import Path

from acf.detectors import load_gate_registry
from acf.doctor.config import ci_texts, lint_tools, load_doctor_config
from acf.doctor.coverage import coverage_checks
from acf.doctor.redundancy import redundancy_checks
from acf.doctor.report import DoctorReport, render_json, render_markdown
from acf.doctor.wiring import (
    host_detector_lint_hits,
    lint_findings,
    llm_findings,
    pin_findings,
    unused_host_setup_findings,
)
from acf.repo import MANDATES_REL


def run_checks(repo: Path) -> list[str]:
    """Every default wiring finding line, each starting with its severity."""
    registry = load_gate_registry(repo, repo / MANDATES_REL)
    cfg = load_doctor_config(repo)
    findings: list[str] = []
    ci = ci_texts(repo, cfg, findings)
    if ci is not None:
        findings += (
            pin_findings(ci)
            + llm_findings(registry, ci)
            + unused_host_setup_findings(registry, ci)
        )
    hits = host_detector_lint_hits(repo, registry, lint_tools(repo))
    findings += lint_findings(hits)
    return findings


def run_doctor(repo: Path) -> DoctorReport:
    """Run wiring, coverage adequacy, and redundancy checks for ``--coverage``."""
    registry = load_gate_registry(repo, repo / MANDATES_REL)
    cfg = load_doctor_config(repo)
    wiring: list[str] = []
    ci = ci_texts(repo, cfg, wiring)
    if ci is not None:
        wiring += (
            pin_findings(ci)
            + llm_findings(registry, ci)
            + unused_host_setup_findings(registry, ci)
        )
    hits = host_detector_lint_hits(repo, registry, lint_tools(repo))
    wiring += lint_findings(hits)
    coverage, summary = coverage_checks(repo, registry, cfg)
    redundancy = redundancy_checks(registry, ci, hits)
    return DoctorReport(
        wiring_findings=wiring,
        coverage_findings=coverage,
        redundancy_findings=redundancy,
        summary=summary,
    )


__all__ = ["DoctorReport", "render_json", "render_markdown", "run_checks", "run_doctor"]
