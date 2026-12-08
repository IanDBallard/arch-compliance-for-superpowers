"""Deterministic gate redundancy and over-testing checks (acf.doctor.redundancy)."""
from __future__ import annotations

from pathlib import Path

from acf.detectors import load_gate_registry
from acf.doctor.redundancy import redundancy_checks
from acf.doctor.wiring import host_detector_lint_hits
from acf.repo import MANDATES_REL


def _write_mandates(tmp_path: Path, body: str) -> Path:
    cfg = tmp_path / "config" / "architecture"
    cfg.mkdir(parents=True, exist_ok=True)
    (cfg / "mandates.yml").write_text(body, encoding="utf-8")
    return tmp_path


def test_cross_tier_overlap_warns(tmp_path: Path):
    repo = _write_mandates(
        tmp_path,
        """- id: fail-loud.bare-except
  title: Bare except
  severity: BLOCK
  detection: ast
  detector: fail_loud_bare_except
  languages: python
  call_sites: [ci]
  exemption_tokens: []
  status: enforced
  arch_anchor: "## Fail loud"
- id: soft.fail-loud
  title: Soft fail loud
  severity: WARN
  detection: llm
  detector: llm_fail_loud
  languages: python
  call_sites: [audit]
  exemption_tokens: []
  status: partial
  arch_anchor: "## Fail loud"
  auditor: fail-loud
""",
    )
    registry = load_gate_registry(repo, repo / MANDATES_REL)
    findings = redundancy_checks(registry, None, [])
    assert findings == [
        "WARN soft.fail-loud: shares arch_anchor '## Fail loud' (python) with Tier-1 row fail-loud.bare-except; verify it checks soft smells only"
    ]


def test_duplicate_active_host_detector_warns(tmp_path: Path):
    (tmp_path / "det").mkdir()
    (tmp_path / "det" / "rules.py").write_text("def check(x): return []\n", encoding="utf-8")
    repo = _write_mandates(
        tmp_path,
        """- id: h.a
  title: A
  severity: BLOCK
  detection: ast
  detector: det/rules.py:check
  languages: python
  call_sites: [ci]
  exemption_tokens: []
  status: enforced
  arch_anchor: "## A"
- id: h.b
  title: B
  severity: WARN
  detection: ast
  detector: det/rules.py:check
  languages: both
  call_sites: [ci]
  exemption_tokens: []
  status: enforced
  arch_anchor: "## B"
""",
    )
    registry = load_gate_registry(repo, repo / MANDATES_REL)
    findings = redundancy_checks(registry, None, [])
    assert findings == [
        "WARN h.a, h.b: duplicate active detector 'det/rules.py:check' for python"
    ]


def test_manual_and_tier1_same_anchor_warns(tmp_path: Path):
    repo = _write_mandates(
        tmp_path,
        """- id: fail-loud.bare-except
  title: Bare except
  severity: BLOCK
  detection: ast
  detector: fail_loud_bare_except
  languages: python
  call_sites: [ci]
  exemption_tokens: []
  status: enforced
  arch_anchor: "## Fail loud"
- id: manual.fail-loud
  title: Manual test
  severity: WARN
  detection: manual
  detector: tests/test_fail_loud.py
  languages: python
  call_sites: [audit]
  exemption_tokens: []
  status: enforced
  arch_anchor: "## Fail loud"
""",
    )
    registry = load_gate_registry(repo, repo / MANDATES_REL)
    findings = redundancy_checks(registry, None, [])
    assert findings == [
        "WARN manual.fail-loud: manual row shares arch_anchor '## Fail loud' (python) with active Tier-1 row fail-loud.bare-except; verify no duplicate test coverage"
    ]


def test_duplicate_ci_check_diff_invocations_warn(tmp_path: Path):
    repo = _write_mandates(
        tmp_path,
        """- id: fail-loud.bare-except
  title: Bare except
  severity: BLOCK
  detection: ast
  detector: fail_loud_bare_except
  languages: python
  call_sites: [ci]
  exemption_tokens: []
  status: enforced
  arch_anchor: "## Fail loud"
""",
    )
    registry = load_gate_registry(repo, repo / MANDATES_REL)
    ci = [
        (".github/workflows/a.yml", "uses: o/r/.github/actions/check-diff@v0.5.0\n"),
        (".github/workflows/b.yml", "run: python -X utf8 -m acf.cli_check_diff --call-site ci\n"),
    ]
    findings = redundancy_checks(registry, ci, [])
    assert findings == [
        "WARN CI invokes check-diff 2 times across .github/workflows/a.yml, .github/workflows/b.yml; verify triggers do not overlap redundantly"
    ]


def test_ci_over_execution_ignores_yaml_comment_lines(tmp_path: Path):
    repo = _write_mandates(
        tmp_path,
        """- id: fail-loud.bare-except
  title: Bare except
  severity: BLOCK
  detection: ast
  detector: fail_loud_bare_except
  languages: python
  call_sites: [ci]
  exemption_tokens: []
  status: enforced
  arch_anchor: "## Fail loud"
""",
    )
    registry = load_gate_registry(repo, repo / MANDATES_REL)
    ci = [
        (
            ".github/workflows/arch.yml",
            "# Runs acf-check-diff --call-site ci on pull requests\n"
            "      - uses: o/r/.github/actions/check-diff@v0.6.0\n",
        ),
    ]
    assert redundancy_checks(registry, ci, []) == []


def test_ci_linter_overlap_warns_for_hook_row_and_does_not_double_flag_non_hook_row(tmp_path: Path):
    (tmp_path / "det").mkdir()
    (tmp_path / "det" / "ruff_hook.py").write_text("subprocess.run(['ruff'])\n", encoding="utf-8")
    (tmp_path / "det" / "ruff_ci.py").write_text("subprocess.run(['ruff'])\n", encoding="utf-8")
    repo = _write_mandates(
        tmp_path,
        """- id: h.hook
  title: Hook ruff
  severity: BLOCK
  detection: ast
  detector: det/ruff_hook.py:check
  languages: python
  call_sites: [ci, hook]
  exemption_tokens: []
  status: enforced
  arch_anchor: "## A"
- id: h.ci_only
  title: CI ruff
  severity: BLOCK
  detection: ast
  detector: det/ruff_ci.py:check
  languages: python
  call_sites: [ci]
  exemption_tokens: []
  status: enforced
  arch_anchor: "## B"
""",
    )
    registry = load_gate_registry(repo, repo / MANDATES_REL)
    hits = host_detector_lint_hits(repo, registry, ["ruff"])
    ci = [(".github/workflows/ci.yml", "run: ruff check .\n")]
    findings = redundancy_checks(registry, ci, hits)
    assert findings == [
        "WARN h.hook: host detector det/ruff_hook.py and CI (.github/workflows/ci.yml) both invoke ruff; consider keeping the detector edit-time only or removing duplication"
    ]
