"""Deterministic coverage adequacy checks (acf.doctor.coverage)."""
from __future__ import annotations

from pathlib import Path

from acf.detectors import load_gate_registry
from acf.doctor.config import DoctorHostConfig, load_doctor_config
from acf.doctor.coverage import BUILTIN_NON_RULE_HEADINGS, coverage_checks
from acf.repo import MANDATES_REL

_PY_ROW = """- id: fail-loud.bare-except
  title: Bare except
  severity: BLOCK
  detection: ast
  detector: fail_loud_bare_except
  languages: python
  call_sites: {sites}
  exemption_tokens: []
  status: {status}
  arch_anchor: "{anchor}"
"""

_TS_ROW = """- id: fail-loud.empty-catch
  title: Empty catch
  severity: BLOCK
  detection: ast
  detector: empty_catch
  languages: typescript
  call_sites: [ci, precommit]
  exemption_tokens: []
  status: enforced
  arch_anchor: "## Fail loud"
"""

_UNENFORCED_ROW = """- id: fsm.transition-guard
  title: FSM
  severity: BLOCK
  detection: ast
  detector: fsm_transition_guard
  languages: python
  call_sites: [ci]
  exemption_tokens: []
  status: unenforced
  arch_anchor: "## FSM"
"""


def _make_repo(tmp_path: Path, mandates_yml: str, *, doctrine: str | None = None) -> Path:
    cfg = tmp_path / "config" / "architecture"
    cfg.mkdir(parents=True)
    (cfg / "mandates.yml").write_text(mandates_yml, encoding="utf-8")
    if doctrine is not None:
        (cfg / "ARCHITECTURE.md").write_text(doctrine, encoding="utf-8")
    return tmp_path


def test_missing_anchor_and_unbacked_heading_warn(tmp_path: Path):
    doctrine = (
        "# Doctrine\n\n"
        "## Fail loud\n\nRule.\n\n"
        "## Unbacked rule\n\nNo row.\n\n"
        "## Post-merge\n\nOps.\n\n"
        "## Local verification\n\nCmds.\n\n"
        "## High-frequency misses\n\nNotes.\n"
    )
    repo = _make_repo(
        tmp_path,
        _PY_ROW.format(sites="[ci]", status="enforced", anchor="## Missing"),
        doctrine=doctrine,
    )
    registry = load_gate_registry(repo, repo / MANDATES_REL)
    findings, summary = coverage_checks(repo, registry, None)
    assert summary.doctrine_present is True
    assert "WARN fail-loud.bare-except: arch_anchor '## Missing' not found in ARCHITECTURE.md" in findings
    assert "WARN doctrine heading '## Fail loud' has no mandate row in mandates.yml" in findings
    assert "WARN doctrine heading '## Unbacked rule' has no mandate row in mandates.yml" in findings
    for op in BUILTIN_NON_RULE_HEADINGS:
        assert not any(op in f for f in findings)


def test_non_rule_headings_in_doctor_yml_suppresses_unbacked_warning(tmp_path: Path):
    doctrine = "# Doctrine\n\n## Fail loud\n\n## Custom operational\n"
    repo = _make_repo(
        tmp_path,
        _PY_ROW.format(sites="[ci]", status="enforced", anchor="## Fail loud"),
        doctrine=doctrine,
    )
    (repo / "config" / "architecture" / "doctor.yml").write_text(
        "non_rule_headings:\n  - '## Custom operational'\n", encoding="utf-8"
    )
    registry = load_gate_registry(repo, repo / MANDATES_REL)
    cfg = load_doctor_config(repo)
    findings, _summary = coverage_checks(repo, registry, cfg)
    assert findings == []


def test_absent_architecture_md_skips_doctrine_checks_cleanly(tmp_path: Path):
    repo = _make_repo(
        tmp_path,
        _PY_ROW.format(sites="[ci]", status="enforced", anchor="## Fail loud"),
        doctrine=None,
    )
    registry = load_gate_registry(repo, repo / MANDATES_REL)
    findings, summary = coverage_checks(repo, registry, None)
    assert summary.doctrine_present is False
    assert findings == []


def test_uncovered_language_warns_and_excludes_vendor_dirs(tmp_path: Path):
    repo = _make_repo(tmp_path, _TS_ROW, doctrine="# D\n\n## Fail loud\n")
    (repo / "src").mkdir()
    (repo / "src" / "app.py").write_text("x = 1\n", encoding="utf-8")
    (repo / "node_modules").mkdir()
    (repo / "node_modules" / "lib.ts").write_text("export const a = 1;\n", encoding="utf-8")

    registry = load_gate_registry(repo, repo / MANDATES_REL)
    findings, summary = coverage_checks(repo, registry, None)
    assert summary.source_files_by_language == {"python": 1, "typescript": 0}
    assert any(
        "WARN language python has 1 source files but no active Tier-1 or Tier-3 mandate" in f
        for f in findings
    )
    assert not any("typescript" in f for f in findings)


def test_underwired_hook_without_ci_warns(tmp_path: Path):
    repo = _make_repo(
        tmp_path,
        _PY_ROW.format(sites="[hook]", status="enforced", anchor="## Fail loud"),
        doctrine="# D\n\n## Fail loud\n",
    )
    registry = load_gate_registry(repo, repo / MANDATES_REL)
    findings, _summary = coverage_checks(repo, registry, None)
    assert findings == [
        "WARN fail-loud.bare-except: active Tier-1 row declares edit-time hook without ci"
    ]


def test_summary_tracks_partial_and_unenforced_without_per_row_warn(tmp_path: Path):
    repo = _make_repo(
        tmp_path,
        _PY_ROW.format(sites="[ci]", status="partial", anchor="## Fail loud") + _UNENFORCED_ROW,
        doctrine="# D\n\n## Fail loud\n\n## FSM\n",
    )
    registry = load_gate_registry(repo, repo / MANDATES_REL)
    findings, summary = coverage_checks(repo, registry, None)
    assert findings == []
    assert summary.mandates_by_status == {"enforced": 0, "partial": 1, "unenforced": 1}
    assert summary.partial_ids == ["fail-loud.bare-except"]
    assert summary.unenforced_ids == ["fsm.transition-guard"]
