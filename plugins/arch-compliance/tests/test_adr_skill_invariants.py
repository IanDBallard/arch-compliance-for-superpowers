"""Invariants of the gate's prose, ported from the origin host's skill-install tests.

Each test here was a pin in that host's tests/test_adversarial_design_skill_install.py or
tests/test_responding_to_adversarial_review_skill_install.py; the host deletes those once
these land. The dual-tree byte-identity pins are not ported: the plugin ships one tree.
"""
from __future__ import annotations

import re
from pathlib import Path

import yaml

SKILLS = Path(__file__).resolve().parents[1] / "skills"
GATE = SKILLS / "adversarial-design-review"
RESPOND = SKILLS / "responding-to-adversarial-review"
HOUSEKEEPING = SKILLS / "post-merge-housekeeping"
REVIEWERS = ("refuter", "compliance", "sweeper", "hardening")
EXPECTED_GATE_FILES = {
    "SKILL.md",
    "reference.md",
    "claims/extraction.md",
    "reviewers/refuter.md",
    "reviewers/compliance.md",
    "reviewers/sweeper.md",
    "reviewers/hardening.md",
}
ENTRY_POINTS = (
    "parse_reviewer_payload",
    "group_convergence_candidates",
    "classify_outcome",
    "format_rollup",
    "append_row",
)
#: Only real import lines count — the symbols are also discussed in prose.
_ACF_ADR_IMPORT_RE = re.compile(r"^from acf\.adr import .*$", re.MULTILINE)
_ACF_REPO_IMPORT_RE = re.compile(r"^from acf\.repo import .*$", re.MULTILINE)
#: A real fence starts a line by itself; a mid-sentence mention must not satisfy it.
_JSON_FENCE_START_RE = re.compile(r"^```json$", re.MULTILINE)
_PY_FENCE_BODY_RE = re.compile(r"```python\n(.*?)```", re.S)


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def test_every_skill_has_valid_yaml_frontmatter_and_bounded_body():
    skill_dirs = [d for d in sorted(SKILLS.iterdir()) if d.is_dir()]
    assert skill_dirs
    for root in skill_dirs:
        text = _read(root / "SKILL.md")
        assert text.startswith("---\n"), root.name
        end_idx = text.index("\n---", 4)
        fm = yaml.safe_load(text[4:end_idx])
        assert isinstance(fm, dict), root.name
        assert fm.get("name") == root.name, root.name
        assert isinstance(fm.get("description"), str) and fm["description"].strip(), root.name
        md_body = text[text.index("\n", end_idx + 4) + 1 :]
        crlf_bytes = len(md_body.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8"))
        assert crlf_bytes < 24_000, f"{root.name}/SKILL.md body is {crlf_bytes} CRLF bytes (>= 24000)"


def test_gate_names_the_pre_dispatch_stop_and_the_ledger_reread():
    body = _read(GATE / "SKILL.md")
    assert "**2b. Pre-dispatch mechanical stop.**" in body
    assert "responding-to-adversarial-review" in body
    assert "re-read the last" in body
    assert "unconditional on outcome" in body


def test_gate_references_every_reviewer_prompt():
    body = _read(GATE / "SKILL.md")
    for reviewer in REVIEWERS:
        assert f"reviewers/{reviewer}.md" in body, reviewer


def test_gate_imports_every_python_entry_point():
    imported = "\n".join(_ACF_ADR_IMPORT_RE.findall(_read(GATE / "SKILL.md")))
    assert imported, "no `from acf.adr import ...` line found"
    for symbol in ENTRY_POINTS:
        assert symbol in imported, f"{symbol} must be imported in a real `from acf.adr import` line"


def test_no_skill_file_contains_a_backslash():
    for root in (GATE, RESPOND, HOUSEKEEPING):
        for path in sorted(root.rglob("*.md")):
            assert "\\" not in _read(path), path.relative_to(SKILLS).as_posix()


def test_gate_file_set_matches_expected():
    present = {p.relative_to(GATE).as_posix() for p in GATE.rglob("*") if p.is_file()}
    assert present == EXPECTED_GATE_FILES


def test_every_reviewer_prompt_carries_the_read_only_footer_and_output_fence():
    for reviewer in REVIEWERS:
        body = _read(GATE / "reviewers" / f"{reviewer}.md")
        assert "You MUST NOT edit the spec" in body, reviewer
        assert _JSON_FENCE_START_RE.search(body), f"{reviewer}.md must state its output contract"


def test_no_reviewer_prompt_mentions_another_reviewer():
    for reviewer in REVIEWERS:
        body = _read(GATE / "reviewers" / f"{reviewer}.md").lower()
        for other in (r for r in REVIEWERS if r != reviewer):
            assert other not in body, f"{reviewer}.md names another reviewer: {other}"


def test_responding_skill_points_at_the_gate_and_the_mechanical_stop():
    body = _read(RESPOND / "SKILL.md")
    assert "adversarial-design-review" in body
    assert "pre-dispatch mechanical stop" in body
    assert "sweep the claim" in body.lower()


def test_housekeeping_skill_invariants():
    body = _read(HOUSEKEEPING / "SKILL.md")
    adr_imported = "\n".join(_ACF_ADR_IMPORT_RE.findall(body))
    for symbol in ("LedgerAmendment", "append_amendment", "load_host_config"):
        assert symbol in adr_imported, f"{symbol} must be imported in a real `from acf.adr import` line"
    repo_imported = "\n".join(_ACF_REPO_IMPORT_RE.findall(body))
    for symbol in ("ADR_REL", "resolve_repo"):
        assert symbol in repo_imported, f"{symbol} must be imported in a real `from acf.repo import` line"
    for required in (
        "dispatch_commit_sha",
        "_response_",
        "prior_runs(",
        "acf-doctor",
        "## Post-merge",
        "not declared in ## Post-merge, skipped",
        "refs/remotes/origin/HEAD",
        "git ls-remote --symref origin HEAD",
        "headRefOid",
        "git fetch --prune",
        "What ALREADY gets through the guard we just shipped?",
        "## Host declarations",
        "### 2.2 Host pre-flight checks",
        "post-merge verification: <value>",
        "counts toward passed",
        "pre-flight: not declared in ## Post-merge, skipped",
        "restates <owner>, not run",
        "once step 2.2 has run",
        "portable rule applied",
        "### 4. Plan truthfulness — record it NOW",
        "plan record: not declared in ## Post-merge, portable rule applied",
        "tracking documents declared under ## Post-merge",
        "tracking documents: not declared in ## Post-merge, skipped",
        "closing rule: not declared in ## Post-merge, portable rule applied",
        "filing rule: not declared in ## Post-merge, portable rule applied",
        "the plan record (step 4)",
        "add a merge annotation",
        "Record any override",
        "### 6.7 Post-deploy actions",
        "post-deploy actions: not declared in ## Post-merge, skipped",
        "post-deploy actions: verification <value>, not run",
        "not run (an earlier post-deploy action failed)",
        "re-runs step 1's verification first",
        "report fields: not declared in ## Post-merge, skipped",
        "A run of step 6.7 after an earlier one first re-runs step 1's verification and reads the new record.",
        "Whatever the plan record says, add a merge annotation",
    ):
        assert required in body, f"missing required housekeeping invariant: {required}"
    assert "Tick them." not in body
    assert "non-Markdown tracking files declared" not in body
    assert "post-merge CI check: not declared" not in body
    assert body.index("### 2.2 Host pre-flight checks") < body.index("### 2.5 ")
    assert body.index("## Host declarations") < body.index("## The Checklist")
    assert body.index("### 6.5 ") < body.index("### 6.7 Post-deploy actions") < body.index("### 7. ")
    py_blocks = _PY_FENCE_BODY_RE.findall(body)
    assert py_blocks, "expected at least one fenced ```python block in post-merge-housekeeping/SKILL.md"
    for block in py_blocks:
        assert "absorbed=0" not in block.replace(" ", "")
    assert "post-merge-housekeeping" in _read(GATE / "SKILL.md")
    assert "prior_runs(" in _read(GATE / "SKILL.md")
    assert "post-merge-housekeeping" in _read(RESPOND / "SKILL.md")


def test_gate_applies_the_dispatch_rule_between_the_mechanical_stop_and_2b_ii():
    body = _read(GATE / "SKILL.md")
    assert "from acf.adr import dispatch, prior_runs" in body
    assert body.index("**2b.") < body.index("dispatch(history, cfg)") < body.index("**2b-ii.")
    for needle in ("restated_citation_claims(", "append_decision(", "decision_path("):
        assert needle in body, needle
    assert "CLEARED_BY_VERIFICATION_PASS" not in body
    assert "verification pass writes no" not in body.lower()


def test_gate_failure_table_names_the_dispatch_exits():
    table = _read(GATE / "reference.md")
    for needle in ("dispatch `cleared`", "dispatch `ask_owner`", "malformed decision file"):
        assert needle in table, needle


def test_responding_skill_keeps_the_verification_pass_decision():
    assert "owes no response record" in _read(RESPOND / "SKILL.md")


def test_setup_and_mandate_skills_run_the_doctor():
    setup = _read(SKILLS / "acf-setup" / "SKILL.md")
    for needle in ("6d", "max_full_runs", "acf-doctor"):
        assert needle in setup, needle
    assert "acf-doctor" in _read(SKILLS / "acf-mandate" / "SKILL.md")
