"""GateDecision: the ledger record of a non-dispatch exit (spec D2)."""
from __future__ import annotations

import json

import pytest
from pydantic import ValidationError

from acf.adr.ledger import GateDecision, append_decision


def _d(**kw):
    base = dict(spec_path="docs/design/FOO.md", date="2026-12-04", decision="owner_cleared",
                run_commit_sha="abc", after_record=None, decision_commit_sha="def", reason="r")
    base.update(kw)
    return GateDecision(**base)


def test_round_trips_and_carries_its_kind():
    d = _d()
    assert json.loads(d.model_dump_json())["kind"] == "gate_decision"
    assert GateDecision.model_validate_json(d.model_dump_json()) == d


def test_rejects_an_unknown_key():
    with pytest.raises(ValidationError):
        _d(outcome="CLEARED")


def test_rejects_an_unknown_decision():
    with pytest.raises(ValidationError):
        _d(decision="maybe")


def test_rejects_a_non_iso_date():
    with pytest.raises(ValidationError):
        _d(date="04/12/2026")


@pytest.mark.parametrize("run,record", [(None, None), ("abc", "FOO_v9_2026-01-01.md")])
def test_exactly_one_target(run, record):
    with pytest.raises(ValidationError):
        _d(run_commit_sha=run, after_record=record)


def test_a_legacy_target_is_accepted():
    assert _d(run_commit_sha=None, after_record="FOO_v9_2026-01-01.md").after_record


def test_appends_after_the_preamble_with_no_ledger_row_keys(tmp_path):
    path = tmp_path / "ledger.jsonl"
    append_decision(_d(), path)
    lines = path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2                                  # preamble, then the decision
    assert json.loads(lines[-1])["decision"] == "owner_cleared"
    for line in lines:
        obj = json.loads(line)
        assert "findings_by_lens_severity" not in obj       # the companion skill's filter skips it
        assert obj.get("outcome") is None
        assert "commit_sha" not in obj                      # outside the supersession key
