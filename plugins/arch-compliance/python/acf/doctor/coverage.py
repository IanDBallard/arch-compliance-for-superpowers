"""Deterministic coverage adequacy checks for ``acf-doctor --coverage``."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from acf.doctor.config import DoctorHostConfig
from acf.registry import (
    HOOK_CALL_SITES,
    TIER1_SUFFIX_LANGUAGES,
    MandateRegistry,
    expand_languages,
    missing_anchors,
)
from acf.repo import ARCH_REL, REVIEW_REL, RepoTree
from acf.review.host import load_review_config
from acf.review.prepass import BUILTIN_EXCLUDES

BUILTIN_NON_RULE_HEADINGS: frozenset[str] = frozenset(
    {
        "## Post-merge",
        "## Local verification",
        "## High-frequency misses",
    }
)
_TIER1_LANGUAGES: tuple[str, ...] = ("python", "typescript")
_SOURCE_INCLUDES: tuple[str, ...] = tuple(f"*{suffix}" for suffix in TIER1_SUFFIX_LANGUAGES)


@dataclass(frozen=True)
class CoverageSummary:
    doctrine_present: bool
    mandates_by_status: dict[str, int]
    mandates_by_detection: dict[str, int]
    mandates_by_call_site: dict[str, int]
    source_files_by_language: dict[str, int]
    active_rules_by_language: dict[str, dict[str, int]]
    partial_ids: list[str]
    unenforced_ids: list[str]


def _doctrine_headings(doctrine_text: str) -> list[str]:
    return [line.strip() for line in doctrine_text.splitlines() if line.strip().startswith("## ")]


def _doctrine_findings(
    repo: Path, registry: MandateRegistry, cfg: DoctorHostConfig | None
) -> tuple[bool, list[str]]:
    arch_path = repo / ARCH_REL
    if not arch_path.is_file():
        return False, []
    text = arch_path.read_text(encoding="utf-8")
    findings: list[str] = []
    for mandate_id in missing_anchors(registry, text):
        row = registry.by_id[mandate_id]
        findings.append(
            f"WARN {mandate_id}: arch_anchor {row.arch_anchor!r} not found in ARCHITECTURE.md"
        )
    referenced = {m.arch_anchor.strip() for m in registry.mandates}
    skip = BUILTIN_NON_RULE_HEADINGS | {
        h.strip() for h in (cfg.non_rule_headings if cfg is not None else ())
    }
    for heading in _doctrine_headings(text):
        if heading not in referenced and heading not in skip:
            findings.append(
                f"WARN doctrine heading {heading!r} has no mandate row in mandates.yml"
            )
    return True, findings


def _source_file_counts(repo: Path) -> dict[str, int]:
    excludes = list(BUILTIN_EXCLUDES)
    if (repo / REVIEW_REL).is_file():
        excludes.extend(load_review_config(repo).exclude)
    counts = {lang: 0 for lang in _TIER1_LANGUAGES}
    for path in RepoTree(repo).files(_SOURCE_INCLUDES, excludes):
        lang = TIER1_SUFFIX_LANGUAGES.get(path.suffix.lower())
        if lang is not None:
            counts[lang] += 1
    return counts


def _active_rule_counts(registry: MandateRegistry) -> dict[str, dict[str, int]]:
    out = {lang: {"tier1": 0, "tier2": 0, "tier3": 0} for lang in _TIER1_LANGUAGES}
    for m in registry.mandates:
        if not m.is_active:
            continue
        for lang in expand_languages(m.languages):
            if lang not in out:
                continue
            if m.detection in {"ast", "guard"}:
                out[lang]["tier1"] += 1
            elif m.detection == "llm":
                out[lang]["tier2"] += 1
            if m.auditor is not None:
                out[lang]["tier3"] += 1
    return out


def coverage_checks(
    repo: Path, registry: MandateRegistry, cfg: DoctorHostConfig | None
) -> tuple[list[str], CoverageSummary]:
    """Run deterministic coverage adequacy checks and build a structured summary."""
    doctrine_present, findings = _doctrine_findings(repo, registry, cfg)
    source_counts = _source_file_counts(repo)
    active_by_lang = _active_rule_counts(registry)

    for lang in _TIER1_LANGUAGES:
        file_count = source_counts[lang]
        if file_count > 0 and active_by_lang[lang]["tier1"] == 0 and active_by_lang[lang]["tier3"] == 0:
            findings.append(
                f"WARN language {lang} has {file_count} source files but no active Tier-1 or Tier-3 mandate"
            )

    for m in registry.mandates:
        if (
            m.is_active
            and m.detection in {"ast", "guard"}
            and HOOK_CALL_SITES.intersection(m.call_sites)
            and "ci" not in m.call_sites
        ):
            findings.append(
                f"WARN {m.id}: active Tier-1 row declares edit-time hook without ci"
            )

    status_counts = Counter(m.status for m in registry.mandates)
    detection_counts = Counter(m.detection for m in registry.mandates)
    site_counts: Counter[str] = Counter()
    for m in registry.mandates:
        if m.is_active:
            for site in m.call_sites:
                site_counts[site] += 1

    summary = CoverageSummary(
        doctrine_present=doctrine_present,
        mandates_by_status={
            "enforced": status_counts["enforced"],
            "partial": status_counts["partial"],
            "unenforced": status_counts["unenforced"],
        },
        mandates_by_detection=dict(sorted(detection_counts.items())),
        mandates_by_call_site=dict(sorted(site_counts.items())),
        source_files_by_language=source_counts,
        active_rules_by_language=active_by_lang,
        partial_ids=[m.id for m in registry.mandates if m.status == "partial"],
        unenforced_ids=[m.id for m in registry.mandates if m.status == "unenforced"],
    )
    return findings, summary
