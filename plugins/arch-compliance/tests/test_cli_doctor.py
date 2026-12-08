"""acf-doctor: host setup drift (spec D6).

Framework mechanics live here; the lint tool names come from the technology packs the
host declares (its review declaration), and the CI files from the host's doctor
declaration. A check whose declaration is absent is skipped.
"""
from __future__ import annotations

import shutil
from importlib.metadata import version
from pathlib import Path

import pytest

from acf.cli_doctor import main
from acf.review.packs import load_packs

PROFILES = Path(__file__).resolve().parents[1] / "profiles"

ROW = """- id: h.lint
  title: t
  severity: BLOCK
  detection: ast
  detector: det/rules.py:check
  languages: python
  call_sites: {sites}
  exemption_tokens: []
  status: enforced
  arch_anchor: "## X"
"""

REVIEW = """report_dir: docs/reviews
baseline_path: docs/reviews/baseline.json
baseline_max_age_days: 30
baseline_max_commits: 250
packs: {packs}
subsystems: []
exclude: []
"""


def _host(
    tmp_path: Path,
    *,
    workflow: str | None = None,
    ci_files: str | None = None,
    detector: str = "def check(x): return []\n",
    sites: str = "[ci, precommit]",
    packs: str | None = "[python]",
) -> Path:
    cfg = tmp_path / "config" / "architecture"
    cfg.mkdir(parents=True)
    (cfg / "mandates.yml").write_text(ROW.format(sites=sites), encoding="utf-8")
    if packs is not None:
        (cfg / "review.yml").write_text(REVIEW.format(packs=packs), encoding="utf-8")
    (tmp_path / "det").mkdir()
    (tmp_path / "det" / "rules.py").write_text(detector, encoding="utf-8")
    if workflow is not None:
        wf = tmp_path / ".github" / "workflows"
        wf.mkdir(parents=True)
        (wf / "arch.yml").write_text(workflow, encoding="utf-8")
        if ci_files is None:
            ci_files = "[.github/workflows]"
    if ci_files is not None:
        (cfg / "doctor.yml").write_text(f"ci_files: {ci_files}\n", encoding="utf-8")
    return tmp_path


def _pin(tag: str) -> str:
    return f"jobs:\n  a:\n    steps:\n      - uses: o/r/.github/actions/check-diff@{tag}\n"


def test_clean_host_prints_nothing_and_exits_0(tmp_path, capsys):
    assert main(["--repo", str(_host(tmp_path, workflow=_pin(f"v{version('acf')}")))]) == 0
    assert capsys.readouterr().out == ""


def test_stale_pin_warns(tmp_path, capsys):
    assert main(["--repo", str(_host(tmp_path, workflow=_pin("v0.0.1")))]) == 0
    out = capsys.readouterr().out
    assert out.startswith("WARN .github/workflows/arch.yml: check-diff action pinned to v0.0.1")


def test_commented_pin_does_not_warn(tmp_path, capsys):
    workflow = "# old: actions/check-diff@v0.0.1\n" + _pin(f"v{version('acf')}")
    assert main(["--repo", str(_host(tmp_path, workflow=workflow))]) == 0
    assert capsys.readouterr().out == ""


def test_unused_host_setup_warns_when_no_ci_host_rows(tmp_path, capsys):
    workflow = _pin(f"v{version('acf')}") + "        with:\n          host-setup: npm ci --prefix web\n"
    host = _host(tmp_path, workflow=workflow, sites="[hook]")
    assert main(["--repo", str(host)]) == 0
    out = capsys.readouterr().out
    assert (
        "WARN .github/workflows/arch.yml: check-diff sets host-setup but mandates.yml has no active ci host rows; remove host-setup"
        in out
    )


def test_host_setup_is_quiet_when_ci_host_row_exists(tmp_path, capsys):
    workflow = _pin(f"v{version('acf')}") + "        with:\n          host-setup: npm ci --prefix web\n"
    host = _host(tmp_path, workflow=workflow, sites="[ci]")
    assert main(["--repo", str(host)]) == 0
    assert capsys.readouterr().out == ""


def test_a_declared_ci_file_may_be_a_file(tmp_path, capsys):
    host = _host(tmp_path, ci_files="[ci.yml]")
    (host / "ci.yml").write_text(_pin("v0.0.1"), encoding="utf-8")
    assert main(["--repo", str(host)]) == 0
    assert "WARN ci.yml: check-diff action pinned to v0.0.1" in capsys.readouterr().out


def test_a_missing_declared_ci_file_is_an_error(tmp_path, capsys):
    host = _host(tmp_path, ci_files="[absent.yml]")
    assert main(["--repo", str(host)]) == 1
    assert "ERROR declared CI file 'absent.yml' not found" in capsys.readouterr().out


def test_undeclared_ci_files_skip_the_pin_check(tmp_path, capsys):
    host = _host(tmp_path)
    wf = host / ".github" / "workflows"
    wf.mkdir(parents=True)
    (wf / "arch.yml").write_text(_pin("v0.0.1"), encoding="utf-8")
    assert main(["--repo", str(host)]) == 0
    assert capsys.readouterr().out == ""


def test_lint_wrapping_detector_without_an_edit_time_site_warns(tmp_path, capsys):
    host = _host(tmp_path, detector="import subprocess\ndef check(x):\n    subprocess.run(['ruff'])\n")
    assert main(["--repo", str(host)]) == 0
    out = capsys.readouterr().out
    assert "WARN h.lint: detector det/rules.py may duplicate lint" in out


def test_lint_names_come_from_the_declared_packs(tmp_path, capsys):
    # eslint is the ts-js pack's tool, and this host declares only the python pack.
    host = _host(tmp_path, detector="# eslint\ndef check(x): return []\n")
    main(["--repo", str(host)])
    assert "may duplicate lint" not in capsys.readouterr().out


def test_no_review_declaration_skips_the_lint_check(tmp_path, capsys):
    host = _host(tmp_path, packs=None, detector="# ruff\ndef check(x): return []\n")
    assert main(["--repo", str(host)]) == 0
    assert capsys.readouterr().out == ""


def test_lint_wrapping_detector_with_a_hook_site_is_quiet(tmp_path, capsys):
    host = _host(tmp_path, sites="[ci, hook]", detector="# ruff\ndef check(x): return []\n")
    main(["--repo", str(host)])
    assert "may duplicate lint" not in capsys.readouterr().out


def test_the_shipped_packs_declare_their_lint_tools():
    packs = load_packs(["python", "ts-js"])
    assert packs["python"].lint_tools == ["ruff", "flake8", "pylint"]
    assert packs["ts-js"].lint_tools == ["eslint"]


@pytest.mark.parametrize(
    "profile", sorted(p.name for p in PROFILES.iterdir() if p.is_dir())
)
def test_a_host_set_up_from_each_profile_exits_0(tmp_path, capsys, profile):
    cfg = tmp_path / "config" / "architecture"
    cfg.mkdir(parents=True)
    shutil.copy(PROFILES / profile / "mandates.yml", cfg / "mandates.yml")
    assert main(["--repo", str(tmp_path)]) == 0
    assert capsys.readouterr().out == ""


LLM_ROW = """- id: soft.x
  title: soft x
  severity: WARN
  detection: llm
  detector: llm_fail_loud
  languages: python
  call_sites: [ci, audit]
  exemption_tokens: []
  status: partial
  arch_anchor: "## X"
"""


def _with_llm_row(host: Path) -> Path:
    mandates = host / "config" / "architecture" / "mandates.yml"
    mandates.write_text(mandates.read_text(encoding="utf-8") + LLM_ROW, encoding="utf-8")
    return host


def test_llm_row_at_a_diff_site_with_no_ci_running_acf_check_llm_is_an_error(tmp_path, capsys):
    host = _with_llm_row(_host(tmp_path, workflow=_pin(f"v{version('acf')}")))
    assert main(["--repo", str(host)]) == 1
    assert capsys.readouterr().out == (
        "ERROR soft.x: llm row at ci is not run by acf-check-diff; run acf-check-llm on the same diff"
        " (no declared CI file names acf-check-llm)\n"
    )


def test_llm_row_is_quiet_when_a_ci_file_runs_acf_check_llm(tmp_path, capsys):
    workflow = _pin(f"v{version('acf')}") + "      - run: git diff origin/main | acf-check-llm\n"
    host = _with_llm_row(_host(tmp_path, workflow=workflow))
    assert main(["--repo", str(host)]) == 0
    assert capsys.readouterr().out == ""


def test_llm_row_check_is_skipped_without_declared_ci_files(tmp_path, capsys):
    assert main(["--repo", str(_with_llm_row(_host(tmp_path)))]) == 0
    assert capsys.readouterr().out == ""


def test_doctor_yml_without_ci_files_skips_ci_checks(tmp_path, capsys):
    host = _with_llm_row(_host(tmp_path))
    (host / "config" / "architecture" / "doctor.yml").write_text(
        "non_rule_headings:\n  - '## Notes'\n", encoding="utf-8"
    )
    assert main(["--repo", str(host)]) == 0
    assert capsys.readouterr().out == ""


def test_coverage_json_outputs_structured_report_and_exits_0_on_warns(tmp_path, capsys):
    import json

    host = _host(tmp_path, workflow=_pin(f"v{version('acf')}"))
    (host / "config" / "architecture" / "ARCHITECTURE.md").write_text(
        "# Doctrine\n\n## X\n\n## Unbacked\n", encoding="utf-8"
    )
    assert main(["--repo", str(host), "--coverage", "--format", "json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert set(payload) == {
        "wiring_findings",
        "coverage_findings",
        "redundancy_findings",
        "summary",
    }
    assert payload["wiring_findings"] == []
    assert any("Unbacked" in f for f in payload["coverage_findings"])
    assert payload["summary"]["doctrine_present"] is True
    assert payload["summary"]["mandates_by_status"]["enforced"] == 1


def test_coverage_json_exits_1_when_wiring_error_present(tmp_path, capsys):
    import json

    host = _with_llm_row(_host(tmp_path, workflow=_pin(f"v{version('acf')}")))
    assert main(["--repo", str(host), "--coverage", "--format", "json"]) == 1
    payload = json.loads(capsys.readouterr().out)
    assert any(f.startswith("ERROR") for f in payload["wiring_findings"])


def test_coverage_markdown_default_format(tmp_path, capsys):
    host = _host(tmp_path, workflow=_pin(f"v{version('acf')}"))
    assert main(["--repo", str(host), "--coverage"]) == 0
    out = capsys.readouterr().out
    assert "## Coverage Summary" in out
    assert "## Findings" in out


def test_format_without_coverage_exits_2(tmp_path):
    host = _host(tmp_path)
    with pytest.raises(SystemExit) as exc:
        main(["--repo", str(host), "--format", "json"])
    assert exc.value.code == 2


def test_self_host_doctor_and_coverage_exit_0(capsys):
    import json

    repo_root = Path(__file__).resolve().parents[3]
    assert main(["--repo", str(repo_root)]) == 0
    capsys.readouterr()
    assert main(["--repo", str(repo_root), "--coverage", "--format", "json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["summary"]["doctrine_present"] is True
    assert payload["summary"]["source_files_by_language"]["python"] > 0
