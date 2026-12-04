"""Run history: one selector over runs_dir (spec D1)."""
from __future__ import annotations

from pathlib import Path

import pytest

from acf.adr.history import LegacyRecord, prior_runs
from acf.adr.host import AdrHostConfig
from acf.adr.run_detail import decision_path
from acf.exceptions import AcfInputError

SPEC = "docs/design/FOO.md"


def _cfg(n: int = 2) -> AdrHostConfig:
    return AdrHostConfig(runs_dir="runs", ledger_path="l.jsonl", max_full_runs=n)


def _w(repo: Path, name: str, text: str) -> None:
    d = repo / "runs"
    d.mkdir(exist_ok=True)
    (d / name).write_text(text, encoding="utf-8")


def _run(sha: str, outcome: str) -> str:
    return (
        "# Adversarial design review — full detail\n\n"
        f"Spec: `{SPEC}` @ `{sha}`\nKinds: defect\nOutcome: **{outcome}**\n"
    )


def _decision(decision: str, *, after_run: str | None = None, after_record: str | None = None) -> str:
    line = f"After run: {after_run}" if after_run else f"After record: {after_record}"
    return f"Decision: {decision}\nSpec: {SPEC} @ d1\n{line}\nReason: r\n"


def test_decision_path_names_the_decision_file():
    assert decision_path(SPEC, version=3, date="2026-12-04", runs_dir="runs").as_posix() == (
        "runs/FOO_v3_decision_2026-12-04.md"
    )


def test_full_runs_sort_by_int_version_then_date(tmp_path):
    _w(tmp_path, "FOO_v10_2026-01-02.md", _run("b", "BLOCKED"))
    _w(tmp_path, "FOO_v9_2026-01-01.md", _run("a", "BLOCKED"))
    h = prior_runs(tmp_path, _cfg(), SPEC)
    assert [e.version for e in h.entries] == [9, 10]
    assert [e.commit_sha for e in h.full_runs] == ["a", "b"]


def test_response_records_payloads_and_other_stems_are_not_entries(tmp_path):
    _w(tmp_path, "FOO_v1_2026-01-01.md", _run("a", "BLOCKED"))
    _w(tmp_path, "FOO_v1_response_2026-01-02.md", "anything")
    _w(tmp_path, "FOO_v1_2026-01-01_payloads.md", "anything")
    _w(tmp_path, "FOO_delta_review_v3_2026-01-03.md", "anything")
    _w(tmp_path, "FOOBAR_v1_2026-01-01.md", _run("z", "CLEARED"))
    assert [e.filename for e in prior_runs(tmp_path, _cfg(), SPEC).entries] == [
        "FOO_v1_2026-01-01.md"
    ]


@pytest.mark.parametrize(
    "text",
    [
        # verification-pass layout: commit on an Over: line, bold outcome later
        "# Verification pass\n\nSpec: `docs/design/FOO.md`\nOver: v2 full run @ abc123\n\n"
        "Outcome: **CLEARED_BY_VERIFICATION_PASS**\n",
        # second layout: unbolded outcome first, commit in prose
        "# x\n\nOutcome: CLEARED_BY_VERIFICATION_PASS\n\n**Spec:** `docs/design/FOO.md` (v4)\n",
        # older layout: bullets and an Outcome heading
        "# Adversarial design review run detail\n\n- **Spec:** `docs/design/FOO.md`\n"
        "- **Commit:** `b8196b5`\n\n## Outcome: BLOCKED\n",
    ],
    ids=["over-line", "unbolded", "bullets"],
)
def test_hand_layouts_are_legacy_records_never_refused(tmp_path, text):
    _w(tmp_path, "FOO_v3_2026-01-01.md", text)
    h = prior_runs(tmp_path, _cfg(), SPEC)
    assert isinstance(h.entries[0], LegacyRecord)
    assert h.full_runs == []


def test_decisions_are_read_with_their_target(tmp_path):
    _w(tmp_path, "FOO_v1_2026-01-01.md", _run("a", "BLOCKED"))
    _w(tmp_path, "FOO_v1_decision_2026-01-02.md", _decision("owner_cleared", after_run="a"))
    _w(tmp_path, "FOO_v2_decision_2026-01-03.md",
       _decision("owner_full_rerun", after_record="FOO_v0_2025-12-01.md"))
    d = prior_runs(tmp_path, _cfg(), SPEC).decisions
    assert [(x.decision, x.after_run, x.after_record) for x in d] == [
        ("owner_cleared", "a", None),
        ("owner_full_rerun", None, "FOO_v0_2025-12-01.md"),
    ]


@pytest.mark.parametrize(
    "text",
    [
        "Decision: owner_cleared\nSpec: x @ d\nReason: r\n",
        "Decision: maybe\nSpec: x @ d\nAfter run: a\nReason: r\n",
        "Decision: owner_cleared\nAfter run: a\nAfter record: f.md\nReason: r\n",
    ],
    ids=["no-target", "unknown-decision", "both-targets"],
)
def test_malformed_decision_file_raises(tmp_path, text):
    _w(tmp_path, "FOO_v1_decision_2026-01-02.md", text)
    with pytest.raises(AcfInputError, match="FOO_v1_decision_2026-01-02.md"):
        prior_runs(tmp_path, _cfg(), SPEC)


def test_missing_runs_dir_is_an_empty_history(tmp_path):
    h = prior_runs(tmp_path, _cfg(), SPEC)
    assert h.entries == [] and h.decisions == []


# --- dispatch rule -----------------------------------------------------------

from acf.adr.history import dispatch  # noqa: E402

LEGACY = "# x\n\n## Outcome: BLOCKED\n"


def _hist(tmp_path, files, n=2):
    for name, text in files:
        _w(tmp_path, name, text)
    return prior_runs(tmp_path, _cfg(n), SPEC)


def test_first_run_is_full(tmp_path):
    assert dispatch(prior_runs(tmp_path, _cfg(), SPEC), _cfg()).action == "full_run"


def test_under_the_allowance_runs_full(tmp_path):
    h = _hist(tmp_path, [("FOO_v1_2026-01-01.md", _run("a", "BLOCKED"))])
    assert dispatch(h, _cfg(2)).action == "full_run"


def test_at_the_allowance_after_blocked_asks_the_owner(tmp_path):
    h = _hist(tmp_path, [("FOO_v1_2026-01-01.md", _run("a", "BLOCKED")),
                         ("FOO_v2_2026-01-02.md", _run("b", "BLOCKED"))])
    d = dispatch(h, _cfg(2))
    assert d.action == "ask_owner" and d.latest == "FOO_v2_2026-01-02.md"


def test_owner_full_rerun_allows_one_more_then_asks_again(tmp_path):
    files = [("FOO_v1_2026-01-01.md", _run("a", "BLOCKED")),
             ("FOO_v2_2026-01-02.md", _run("b", "BLOCKED")),
             ("FOO_v2_decision_2026-01-03.md", _decision("owner_full_rerun", after_run="b"))]
    assert dispatch(_hist(tmp_path, files), _cfg(2)).action == "full_run"
    _w(tmp_path, "FOO_v3_2026-01-04.md", _run("c", "BLOCKED"))
    assert dispatch(prior_runs(tmp_path, _cfg(2), SPEC), _cfg(2)).action == "ask_owner"


@pytest.mark.parametrize("kind", ["owner_cleared", "verification_pass"])
def test_a_clearing_decision_on_the_latest_run_stops(tmp_path, kind):
    h = _hist(tmp_path, [("FOO_v1_2026-01-01.md", _run("a", "BLOCKED")),
                         ("FOO_v1_decision_2026-01-02.md", _decision(kind, after_run="a"))])
    assert dispatch(h, _cfg(2)).action == "cleared"


def test_a_clearing_decision_on_an_older_run_does_not_clear(tmp_path):
    h = _hist(tmp_path, [("FOO_v1_2026-01-01.md", _run("a", "BLOCKED")),
                         ("FOO_v1_decision_2026-01-02.md", _decision("owner_cleared", after_run="a")),
                         ("FOO_v2_2026-01-03.md", _run("b", "BLOCKED"))], n=5)
    assert dispatch(h, _cfg(5)).action == "full_run"


def test_a_cleared_full_run_under_the_allowance_runs_full(tmp_path):
    h = _hist(tmp_path, [("FOO_v1_2026-01-01.md", _run("a", "CLEARED")),
                         ("FOO_v2_2026-01-02.md", _run("b", "CLEARED"))])
    assert dispatch(h, _cfg(2)).action == "full_run"


def test_unresolved_legacy_latest_asks_the_owner_naming_the_file(tmp_path):
    d = dispatch(_hist(tmp_path, [("FOO_v9_2026-01-01.md", LEGACY)]), _cfg(2))
    assert d.action == "ask_owner" and d.latest == "FOO_v9_2026-01-01.md"


def test_a_decision_naming_the_legacy_record_resolves_it(tmp_path):
    files = [("FOO_v9_2026-01-01.md", LEGACY),
             ("FOO_v9_decision_2026-01-02.md",
              _decision("owner_full_rerun", after_record="FOO_v9_2026-01-01.md"))]
    assert dispatch(_hist(tmp_path, files), _cfg(2)).action == "full_run"
    _w(tmp_path, "FOO_v9_decision_2026-01-03.md",
       _decision("owner_cleared", after_record="FOO_v9_2026-01-01.md"))
    assert dispatch(prior_runs(tmp_path, _cfg(2), SPEC), _cfg(2)).action == "cleared"


def test_legacy_records_do_not_count_toward_the_allowance(tmp_path):
    files = [(f"FOO_v{i}_2026-01-0{i}.md", LEGACY) for i in range(1, 4)]
    files.append(("FOO_v4_2026-01-05.md", _run("d", "BLOCKED")))
    assert dispatch(_hist(tmp_path, files), _cfg(2)).action == "full_run"
