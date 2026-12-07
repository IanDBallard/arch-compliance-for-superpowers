"""Setup and wiring drift checks for ``acf-doctor``."""
from __future__ import annotations

import re
from importlib.metadata import version
from pathlib import Path

from acf.approval import located_detector_files
from acf.registry import (
    DIFF_CALL_SITES,
    HOOK_CALL_SITES,
    Mandate,
    MandateRegistry,
    parse_host_detector_ref,
    unrun_llm_notice,
    unrun_llm_rows,
)

_PIN = re.compile(r"actions/check-diff@(\S+)")


def pin_findings(ci: list[tuple[str, str]]) -> list[str]:
    want = f"v{version('acf')}"
    return [
        f"WARN {key}: check-diff action pinned to {pin}; installed acf is {want}"
        for key, text in ci
        for pin in _PIN.findall(text)
        if pin != want
    ]


def llm_findings(registry: MandateRegistry, ci: list[tuple[str, str]]) -> list[str]:
    """An llm row at a diff site is dead unless some declared CI file runs acf-check-llm."""
    if any("acf-check-llm" in text for _, text in ci):
        return []
    return [
        f"ERROR {unrun_llm_notice(row, site)} (no declared CI file names acf-check-llm)"
        for row, site in unrun_llm_rows(registry, DIFF_CALL_SITES)
    ]


def host_detector_lint_hits(
    repo: Path, registry: MandateRegistry, tools: list[str]
) -> list[tuple[Mandate, str, list[str]]]:
    """Active host rows whose detector source text names any declared pack lint tool.

    Detector modules are read as UTF-8 text and never imported.
    """
    if not tools:
        return []
    lint = re.compile(r"\b(" + "|".join(re.escape(t) for t in tools) + r")\b")
    rows = [m for m in registry.mandates if m.is_active and m.is_host_row]
    located = located_detector_files(repo, rows)
    hits: list[tuple[Mandate, str, list[str]]] = []
    for row in rows:
        rel_path = parse_host_detector_ref(row.detector)[0]
        text = located[rel_path].read_text(encoding="utf-8")
        matched = sorted(set(lint.findall(text)))
        if matched:
            hits.append((row, rel_path, matched))
    return hits


def lint_findings(hits: list[tuple[Mandate, str, list[str]]]) -> list[str]:
    """Flag host detectors naming pack lint tools when they lack an edit-time hook site."""
    findings: list[str] = []
    for row, rel_path, _matched in hits:
        if HOOK_CALL_SITES.intersection(row.call_sites):
            continue
        findings.append(
            f"WARN {row.id}: detector {rel_path} may duplicate lint; "
            "give it an edit-time site or remove it"
        )
    return findings
