"""Deterministic gate redundancy and over-testing checks for ``acf-doctor --coverage``."""
from __future__ import annotations

import re
from collections import defaultdict

from acf.doctor.wiring import strip_yaml_comments
from acf.registry import (
    HOOK_CALL_SITES,
    Mandate,
    MandateRegistry,
    expand_languages,
)

_CHECK_DIFF_INVOCATION = re.compile(
    r"actions/check-diff@\S+|(?:acf-check-diff|acf\.cli_check_diff)[^\n]*--call-site\s+ci\b"
)


def _cross_tier_and_manual_findings(registry: MandateRegistry) -> list[str]:
    tier1_by_key: dict[tuple[str, str], list[str]] = defaultdict(list)
    for m in registry.mandates:
        if m.is_active and m.detection in {"ast", "guard"}:
            anchor = m.arch_anchor.strip()
            for lang in sorted(expand_languages(m.languages)):
                tier1_by_key[(anchor, lang)].append(m.id)

    findings: list[str] = []
    for m in registry.mandates:
        if not m.is_active:
            continue
        anchor = m.arch_anchor.strip()
        if m.detection == "llm" or (m.detection not in {"ast", "guard"} and m.auditor is not None):
            for lang in sorted(expand_languages(m.languages)):
                for t1_id in tier1_by_key.get((anchor, lang), ()):
                    findings.append(
                        f"WARN {m.id}: shares arch_anchor {anchor!r} ({lang}) with Tier-1 row {t1_id}; "
                        "verify it checks soft smells only"
                    )
        elif m.detection == "manual":
            for lang in sorted(expand_languages(m.languages)):
                for t1_id in tier1_by_key.get((anchor, lang), ()):
                    findings.append(
                        f"WARN {m.id}: manual row shares arch_anchor {anchor!r} ({lang}) with active Tier-1 row {t1_id}; "
                        "verify no duplicate test coverage"
                    )
    return findings


def _duplicate_detector_findings(registry: MandateRegistry) -> list[str]:
    by_detector_lang: dict[tuple[str, str], list[str]] = defaultdict(list)
    for m in registry.mandates:
        if m.is_active and m.detection in {"ast", "guard"}:
            for lang in sorted(expand_languages(m.languages)):
                by_detector_lang[(m.detector, lang)].append(m.id)
    findings: list[str] = []
    for (detector, lang), ids in sorted(by_detector_lang.items()):
        if len(ids) > 1:
            joined = ", ".join(ids)
            findings.append(
                f"WARN {joined}: duplicate active detector {detector!r} for {lang}"
            )
    return findings


def _ci_over_execution_findings(ci: list[tuple[str, str]] | None) -> list[str]:
    if ci is None:
        return []
    count = 0
    files: list[str] = []
    for key, text in ci:
        hits = _CHECK_DIFF_INVOCATION.findall(strip_yaml_comments(text))
        if hits:
            count += len(hits)
            files.append(key)
    if count > 1:
        return [
            f"WARN CI invokes check-diff {count} times across {', '.join(files)}; "
            "verify triggers do not overlap redundantly"
        ]
    return []


def _ci_linter_overlap_findings(
    ci: list[tuple[str, str]] | None,
    lint_hits: list[tuple[Mandate, str, list[str]]],
) -> list[str]:
    if ci is None or not lint_hits:
        return []
    findings: list[str] = []
    for row, rel_path, matched_tools in lint_hits:
        # Rows without an edit-time hook site are already flagged by wiring.lint_findings.
        if not HOOK_CALL_SITES.intersection(row.call_sites):
            continue
        for tool in matched_tools:
            pattern = re.compile(r"\b" + re.escape(tool) + r"\b")
            for ci_key, ci_text in ci:
                if pattern.search(ci_text):
                    findings.append(
                        f"WARN {row.id}: host detector {rel_path} and CI ({ci_key}) both invoke {tool}; "
                        "consider keeping the detector edit-time only or removing duplication"
                    )
    return findings


def redundancy_checks(
    registry: MandateRegistry,
    ci: list[tuple[str, str]] | None,
    lint_hits: list[tuple[Mandate, str, list[str]]],
) -> list[str]:
    """Run deterministic gate redundancy and over-testing checks (all WARN)."""
    return (
        _cross_tier_and_manual_findings(registry)
        + _duplicate_detector_findings(registry)
        + _ci_over_execution_findings(ci)
        + _ci_linter_overlap_findings(ci, lint_hits)
    )
