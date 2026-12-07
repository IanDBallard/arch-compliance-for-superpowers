"""Markdown and JSON report rendering for ``acf-doctor --coverage``."""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass

from acf.doctor.coverage import CoverageSummary


@dataclass(frozen=True)
class DoctorReport:
    wiring_findings: list[str]
    coverage_findings: list[str]
    redundancy_findings: list[str]
    summary: CoverageSummary

    @property
    def has_errors(self) -> bool:
        return any(f.startswith("ERROR") for f in self.wiring_findings)


def render_json(report: DoctorReport) -> str:
    return json.dumps(asdict(report), indent=2, sort_keys=False)


def render_markdown(report: DoctorReport) -> str:
    s = report.summary
    lines = [
        "## Coverage Summary",
        "",
        f"- **Doctrine present:** {'yes' if s.doctrine_present else 'no'}",
        (
            "- **Mandates by status:** "
            f"enforced={s.mandates_by_status['enforced']}, "
            f"partial={s.mandates_by_status['partial']}, "
            f"unenforced={s.mandates_by_status['unenforced']}"
        ),
        (
            "- **Mandates by detection:** "
            + (
                ", ".join(f"{k}={v}" for k, v in s.mandates_by_detection.items())
                if s.mandates_by_detection
                else "none"
            )
        ),
        (
            "- **Active mandates by call site:** "
            + (
                ", ".join(f"{k}={v}" for k, v in s.mandates_by_call_site.items())
                if s.mandates_by_call_site
                else "none"
            )
        ),
        "",
        "| Language | Source files | Tier-1 (ast/guard) | Tier-2 (llm) | Tier-3 (auditor) |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for lang, file_count in s.source_files_by_language.items():
        tiers = s.active_rules_by_language[lang]
        lines.append(
            f"| {lang} | {file_count} | {tiers['tier1']} | {tiers['tier2']} | {tiers['tier3']} |"
        )
    if s.partial_ids:
        lines.append("")
        lines.append(f"- **Partial mandates:** {', '.join(s.partial_ids)}")
    if s.unenforced_ids:
        lines.append(f"- **Unenforced mandates:** {', '.join(s.unenforced_ids)}")

    lines.extend(["", "## Findings", ""])
    all_sections = [
        ("Wiring", report.wiring_findings),
        ("Coverage", report.coverage_findings),
        ("Redundancy", report.redundancy_findings),
    ]
    any_findings = False
    for heading, items in all_sections:
        if not items:
            continue
        any_findings = True
        lines.append(f"### {heading}")
        for item in items:
            lines.append(f"- {item}")
        lines.append("")
    if not any_findings:
        lines.append("No findings.")
    return "\n".join(lines).rstrip()
