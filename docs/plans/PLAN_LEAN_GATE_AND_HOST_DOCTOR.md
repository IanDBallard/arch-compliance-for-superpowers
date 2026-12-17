# Lean Gate and Host Doctor Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Spec:** `docs/design/LEAN_GATE_AND_HOST_DOCTOR.md` (v4, owner-cleared 2026-12-04, repo @ `b4e264b6`).

**Goal:** Ship plugin release `0.4.0`, which:
- bounds full gate runs per spec with a declared `max_full_runs`, then hands the decision to the owner;
- records every non-dispatch exit;
- gives a restated citation one repair re-dispatch;
- prints one reason per claim plus a summary;
- adds `acf-doctor` for host setup drift.

**Architecture:** One new module, `acf.adr.history`, owns run-history selection (`prior_runs`) and the dispatch decision (`dispatch`). A third ledger model, `GateDecision`, sits beside `LedgerRow` and `LedgerAmendment` and reuses their append path. Unrun llm rows are made unrepresentable in the registry (recommended option, Decision A below). `acf-doctor` is a read-only console script that keeps two WARN checks. The skills call the new Python; the prose stops re-deriving selection rules.

**Merged:** PR #88, squash `a3a87d0`, 2026-12-04; tagged `v0.4.0`. Built with Decision A = D6: Task 7-ALT shipped and Task 7 (C7) was not built (its steps stay unticked). Task 8 was superseded by owner-approved row changes (this repo's `soft.fail-loud` and the profiles' `soft.fail-loud` / `soft.react-boundaries` moved to `[audit]`; `no-shims.hasattr` gained `hook`), so its steps stay unticked. Recorded at post-merge housekeeping on 2026-12-17.

**Tech Stack:** Python 3.11+, pydantic v2, pytest, PyYAML. The plugin package is `plugins/arch-compliance/python/acf`. Tests run with `python -X utf8 -m pytest plugins/arch-compliance/tests tests -q` from the repo root.

**Repository rules that bind every task** (`AGENTS.md`, `config/architecture/ARCHITECTURE.md`):
- Read text with `encoding="utf-8"`.
- Persisted paths are POSIX (`PosixStr`).
- No default stands in for a missing declaration.
- Messages name no host.
- Every export has a live consumer: a skill, a hook or package code, not only tests.
- Before claiming the branch is complete, `git status --porcelain` must be empty and both of these must pass:
  - `python -X utf8 -m acf.cli_check_diff --repo . --base origin/main --call-site precommit`
  - `python -X utf8 -m acf.cli_check_diff --repo . --base origin/main --call-site ci`

---

## Decisions the owner makes before the build starts

**Decision A — unrun llm rows: registry refusal (C7) or doctor ERROR (D6). Recommendation: C7.**

| | C7: registry refuses an active llm row at `ci`/`precommit` | D6: doctor ERROR plus D5 check-diff notice |
| --- | --- | --- |
| Rung | 1, unrepresentable | 5, reported after the fact |
| New code | ~10 lines in `Mandate._row_shape`, one test file | `unrun_llm_rows`, a notice in `cli_check_diff`, a doctor check reading workflow text, three tests |
| Who catches it | every command that loads the registry, at once | only someone who runs `acf-doctor` |
| Upgrade cost | a host with such a row fails to load until it edits one line (`call_sites: [audit]`); the message names the fix | none at upgrade; the ERROR shows on the next doctor run |
| Behaviour change | none: `acf-check-llm` ignores `call_sites` (`judge.py:214`) and `acf-check-diff` selects only ast/guard rows | none |

Why C7:
- It is less code.
- It needs no workflow parsing.
- It cannot be skipped.
- This release already moves its only known producers, the two profiles and this repository's row.
- The one cost is a fail-loud load error at upgrade, with the remedy in the message. That is what `## Declared, never defaulted` already asks of hosts for `max_full_runs`.

Choosing C7 also deletes D5 (the check-diff notice), since it has nothing left to report. **This plan's tasks implement C7.** Task 7-ALT gives the D6/D5 tasks in full in case the owner chooses D6; run it in place of Task 7 and skip nothing else.

**Decision B — suggested `max_full_runs` printed by `/acf-setup`.** The spec suggests `2`, which is this repository's interim rule. No reviewer weighed in. Recommendation: keep `2`.

**Decision C — lint-duplication check severity.** The spec keeps it a WARN. Reviewers called name matching weak, which supports WARN. Recommendation: keep WARN.

**Decision D — collapse the three host-detector locators.** Task 9 extracts one locator for approval and the doctor, as the spec says. `registry.load_mandates` and `detectors/host.load_host_detector` keep their own copies. A sweeper advisory suggested routing all three through one per-reference function. Recommendation: do it in Task 9 (Step 6, marked optional), since it costs about 15 lines and removes two copies. The owner may defer it.

---

## File structure

| File | Change | Responsibility |
| --- | --- | --- |
| `plugins/arch-compliance/python/acf/adr/host.py` | modify | `AdrHostConfig.max_full_runs` |
| `plugins/arch-compliance/python/acf/adr/run_detail.py` | modify | `decision_path` beside `run_detail_path` |
| `plugins/arch-compliance/python/acf/adr/history.py` | create | `prior_runs`, `dispatch`, `RunHistory` and its entry types |
| `plugins/arch-compliance/python/acf/adr/ledger.py` | modify | `GateDecision`, `append_decision` |
| `plugins/arch-compliance/python/acf/adr/gate.py` | modify | `restated_citation_claims` (public), rule 3/3b dedupe, `summary` |
| `plugins/arch-compliance/python/acf/adr/contract.py` | modify | `GateResult.summary` |
| `plugins/arch-compliance/python/acf/adr/rollup.py`, `run_detail.py` | modify | print `result.summary` first |
| `plugins/arch-compliance/python/acf/adr/__init__.py` | modify | export the new names |
| `plugins/arch-compliance/python/acf/registry.py` | modify | C7 refusal in `_row_shape` |
| `plugins/arch-compliance/python/acf/approval.py` | modify | extract `located_detector_files` |
| `plugins/arch-compliance/python/acf/repo.py` | modify | `WORKFLOWS_REL` |
| `plugins/arch-compliance/python/acf/cli_doctor.py` | create | `acf-doctor` |
| `pyproject.toml` | modify | console script, version |
| `plugins/arch-compliance/profiles/{python-service,react-app}/mandates.yml`, `config/architecture/mandates.yml` | modify | llm rows to `[audit]` |
| `config/architecture/adr.yml` | modify | `max_full_runs: 2` |
| Gate, housekeeping, responding, acf-setup and acf-mandate skill prose and `reference.md` | modify | call the new Python; D2/D3 procedure |
| `config/architecture/ARCHITECTURE.md`, `AGENTS.md`, `README.md` | modify | doctrine and contract text |
| Four manifests | modify | `0.4.0` |

Tests live in `plugins/arch-compliance/tests/`:
- new: `test_adr_history.py`, `test_adr_decision.py`, `test_cli_doctor.py`, `test_registry_llm_sites.py`;
- extended: `test_adr_host.py`, `test_adr_gate.py`, `test_adr_rollup.py`, `test_adr_run_detail.py`, `test_adr_import_graph.py`, `test_adr_skill_invariants.py`, `test_approval.py`, `test_profile_drift.py`.

---

### Task 1: `max_full_runs` in `adr.yml`

**Files:**
- Modify: `plugins/arch-compliance/python/acf/adr/host.py:19-25`
- Modify: `config/architecture/adr.yml`
- Modify: `plugins/arch-compliance/tests/test_adr_host.py:11`, `plugins/arch-compliance/tests/test_adr_host_acceptance.py:31`
- Test: `plugins/arch-compliance/tests/test_adr_host.py`

- [x] **Step 1: Write the failing tests** (append to `test_adr_host.py`; change `VALID` at line 11)

```python
VALID = "runs_dir: reviews/runs\nledger_path: reviews/ledger.jsonl\nmax_full_runs: 2\n"


def test_max_full_runs_is_loaded(tmp_path):
    assert load_host_config(_host(tmp_path)).max_full_runs == 2


def test_missing_max_full_runs_refuses_and_names_the_remedy(tmp_path):
    host = _host(tmp_path, adr_yml="runs_dir: r\nledger_path: l.jsonl\n")
    with pytest.raises(AcfInputError) as exc:
        load_host_config(host)
    assert "max_full_runs" in str(exc.value)
    assert "/acf-setup" in str(exc.value)


@pytest.mark.parametrize("value", ["0", "-1", "two"])
def test_max_full_runs_must_be_a_positive_int(tmp_path, value):
    host = _host(tmp_path, adr_yml=f"runs_dir: r\nledger_path: l.jsonl\nmax_full_runs: {value}\n")
    with pytest.raises(AcfInputError):
        load_host_config(host)
```

- [x] **Step 2: Run them and confirm they fail**

Run: `python -X utf8 -m pytest plugins/arch-compliance/tests/test_adr_host.py -q`
Expected: FAIL. `extra="forbid"` rejects `max_full_runs`, and the missing-field test raises no remedy text.

- [x] **Step 3: Implement** (`host.py`)

```python
from pydantic import BaseModel, ConfigDict, Field, model_validator


class AdrHostConfig(BaseModel):
    """The host values the gate cannot derive: two storage locations and one policy value."""

    model_config = ConfigDict(extra="forbid")

    runs_dir: PosixStr = Field(min_length=1)
    ledger_path: PosixStr = Field(min_length=1)
    max_full_runs: int = Field(ge=1)   # full blind runs per spec before the owner decides

    @model_validator(mode="before")
    @classmethod
    def _declared(cls, data: object) -> object:
        if isinstance(data, dict) and "max_full_runs" not in data:
            raise ValueError(
                "max_full_runs is not declared; run /acf-setup (step 6d) to declare it"
            )
        return data
```

Then add `max_full_runs: 2` to `config/architecture/adr.yml`, and the same line to the fixture at `test_adr_host_acceptance.py:31`.

- [x] **Step 4: Run the host tests and the self-host test**

Run: `python -X utf8 -m pytest plugins/arch-compliance/tests/test_adr_host.py plugins/arch-compliance/tests/test_adr_host_acceptance.py tests/test_self_host.py -q`
Expected: PASS. If the parametrized invalid cases at `test_adr_host.py:43-45` fail for a new reason (the missing field), add `max_full_runs: 2` to each so they still test what they test.

- [x] **Step 5: Commit**

```bash
git add plugins/arch-compliance/python/acf/adr/host.py config/architecture/adr.yml plugins/arch-compliance/tests/test_adr_host.py plugins/arch-compliance/tests/test_adr_host_acceptance.py
git commit -m "feat(adr): declare max_full_runs in adr.yml"
```

---

### Task 2: `decision_path` and `prior_runs`

**Files:**
- Modify: `plugins/arch-compliance/python/acf/adr/run_detail.py` (after `run_detail_path`, line 34)
- Create: `plugins/arch-compliance/python/acf/adr/history.py`
- Test: `plugins/arch-compliance/tests/test_adr_history.py`

- [x] **Step 1: Write the failing tests** (`test_adr_history.py`)

```python
"""Run history: one selector over runs_dir (spec D1)."""
from __future__ import annotations

from pathlib import Path

import pytest

from acf.adr.history import FullRun, LegacyRecord, prior_runs
from acf.adr.host import AdrHostConfig
from acf.exceptions import AcfInputError

SPEC = "docs/design/FOO.md"


def _cfg(n: int = 2) -> AdrHostConfig:
    return AdrHostConfig(runs_dir="runs", ledger_path="l.jsonl", max_full_runs=n)


def _w(repo: Path, name: str, text: str) -> None:
    d = repo / "runs"
    d.mkdir(exist_ok=True)
    (d / name).write_text(text, encoding="utf-8")


def _run(sha: str, outcome: str) -> str:
    return f"# Adversarial design review — full detail\n\nSpec: `{SPEC}` @ `{sha}`\nKinds: defect\nOutcome: **{outcome}**\n"


def _decision(decision: str, *, after_run: str | None = None, after_record: str | None = None) -> str:
    line = f"After run: {after_run}" if after_run else f"After record: {after_record}"
    return f"Decision: {decision}\nSpec: {SPEC} @ d1\n{line}\nReason: r\n"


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
    assert [e.filename for e in prior_runs(tmp_path, _cfg(), SPEC).entries] == ["FOO_v1_2026-01-01.md"]


@pytest.mark.parametrize("text", [
    # hm verification-pass layout: commit on an Over: line, bold outcome later
    "# Verification pass\n\nSpec: `docs/design/FOO.md`\nOver: v2 full run @ abc123\n\nOutcome: **CLEARED_BY_VERIFICATION_PASS**\n",
    # hm second layout: unbolded outcome first, commit in prose
    "# x\n\nOutcome: CLEARED_BY_VERIFICATION_PASS\n\n**Spec:** `docs/design/FOO.md` (v4)\n",
    # cy older layout: bullets and an Outcome heading
    "# Adversarial design review run detail\n\n- **Spec:** `docs/design/FOO.md`\n- **Commit:** `b8196b5`\n\n## Outcome: BLOCKED\n",
])
def test_hand_layouts_are_legacy_records_never_refused(tmp_path, text):
    _w(tmp_path, "FOO_v3_2026-01-01.md", text)
    h = prior_runs(tmp_path, _cfg(), SPEC)
    assert isinstance(h.entries[0], LegacyRecord)
    assert h.full_runs == []


def test_decisions_are_read_with_their_target(tmp_path):
    _w(tmp_path, "FOO_v1_2026-01-01.md", _run("a", "BLOCKED"))
    _w(tmp_path, "FOO_v1_decision_2026-01-02.md", _decision("owner_cleared", after_run="a"))
    _w(tmp_path, "FOO_v2_decision_2026-01-03.md", _decision("owner_full_rerun", after_record="FOO_v0_2025-12-01.md"))
    d = prior_runs(tmp_path, _cfg(), SPEC).decisions
    assert [(x.decision, x.after_run, x.after_record) for x in d] == [
        ("owner_cleared", "a", None), ("owner_full_rerun", None, "FOO_v0_2025-12-01.md")]


@pytest.mark.parametrize("text", [
    "Decision: owner_cleared\nSpec: x @ d\nReason: r\n",                       # no target
    "Decision: maybe\nSpec: x @ d\nAfter run: a\nReason: r\n",                 # unknown decision
    "Decision: owner_cleared\nAfter run: a\nAfter record: f.md\nReason: r\n",  # both targets
])
def test_malformed_decision_file_raises(tmp_path, text):
    _w(tmp_path, "FOO_v1_decision_2026-01-02.md", text)
    with pytest.raises(AcfInputError, match="FOO_v1_decision_2026-01-02.md"):
        prior_runs(tmp_path, _cfg(), SPEC)


def test_missing_runs_dir_is_an_empty_history(tmp_path):
    h = prior_runs(tmp_path, _cfg(), SPEC)
    assert h.entries == [] and h.decisions == []
```

- [x] **Step 2: Run and confirm failure**

Run: `python -X utf8 -m pytest plugins/arch-compliance/tests/test_adr_history.py -q`
Expected: FAIL with `ModuleNotFoundError: acf.adr.history`.

- [x] **Step 3: Add `decision_path`** (`run_detail.py`, after `run_detail_path`)

```python
def decision_path(
    spec_path: str, *, version: int, date: str, runs_dir: Path | str
) -> Path:
    """Return a decision file's path: ``<runs_dir>/<SPEC_STEM>_v<N>_decision_<date>.md``."""
    stem = Path(spec_path).stem
    return Path(runs_dir) / f"{stem}_v{version}_decision_{date}.md"
```

- [x] **Step 4: Implement `history.py`**

```python
"""A spec's run history and the gate's dispatch decision (spec D1).

The history is read from committed files under the host's runs_dir, never from
the ledger, which stays a measurement instrument. Two file shapes are the
plugin's own (write_run_detail's header and the decision file); any other file
named like this stem's run detail is a legacy record, returned with its name only.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from acf.adr.host import AdrHostConfig
from acf.exceptions import AcfInputError
from acf.repo import RepoTree

Decision = Literal["verification_pass", "owner_cleared", "owner_full_rerun"]
_DECISIONS = frozenset({"verification_pass", "owner_cleared", "owner_full_rerun"})
_FULL_OUTCOMES = frozenset({"BLOCKED", "CLEARED", "CLEARED_WITH_ABSORPTIONS"})
_DATE = r"\d{4}-\d{2}-\d{2}"
_SPEC_LINE = re.compile(r"^Spec: `[^`]+` @ `([0-9a-f]+)`$", re.M)
_OUTCOME_LINE = re.compile(r"^Outcome: \*\*([A-Z_]+)\*\*$", re.M)


@dataclass(frozen=True)
class FullRun:
    version: int
    date: str
    filename: str
    outcome: str
    commit_sha: str


@dataclass(frozen=True)
class LegacyRecord:
    version: int
    date: str
    filename: str


@dataclass(frozen=True)
class GateDecisionFile:
    version: int
    date: str
    filename: str
    decision: Decision
    after_run: str | None
    after_record: str | None


@dataclass(frozen=True)
class RunHistory:
    entries: list[FullRun | LegacyRecord]   # (int(N), date) order
    decisions: list[GateDecisionFile]

    @property
    def full_runs(self) -> list[FullRun]:
        return [e for e in self.entries if isinstance(e, FullRun)]


def _field(text: str, name: str) -> str | None:
    m = re.search(rf"^{name}: (.+)$", text, re.M)
    return m.group(1).strip() if m else None


def _read_decision(path: Path, version: int, date: str) -> GateDecisionFile:
    text = path.read_text(encoding="utf-8")
    decision = _field(text, "Decision")
    after_run, after_record = _field(text, "After run"), _field(text, "After record")
    if decision not in _DECISIONS or (after_run is None) == (after_record is None):
        raise AcfInputError(
            f"decision file {path.name} must carry Decision: one of {sorted(_DECISIONS)} "
            "and exactly one of 'After run:' or 'After record:'"
        )
    return GateDecisionFile(version, date, path.name, decision, after_run, after_record)  # type: ignore[arg-type]


def prior_runs(repo: Path, cfg: AdrHostConfig, spec_path: str) -> RunHistory:
    """Select ``spec_path``'s run history from ``cfg.runs_dir``."""
    stem = re.escape(Path(spec_path).stem)
    run_re = re.compile(rf"^{stem}_v(\d+)_({_DATE})\.md$")
    decision_re = re.compile(rf"^{stem}_v(\d+)_decision_({_DATE})\.md$")
    runs_dir = RepoTree(repo).directory(cfg.runs_dir)
    entries: list[FullRun | LegacyRecord] = []
    decisions: list[GateDecisionFile] = []
    if runs_dir is None:
        return RunHistory(entries, decisions)
    for path in sorted(runs_dir.iterdir()):
        if m := decision_re.match(path.name):
            decisions.append(_read_decision(path, int(m.group(1)), m.group(2)))
            continue
        if not (m := run_re.match(path.name)):
            continue
        version, date = int(m.group(1)), m.group(2)
        text = path.read_text(encoding="utf-8")
        spec, outcome = _SPEC_LINE.search(text), _OUTCOME_LINE.search(text)
        if spec and outcome and outcome.group(1) in _FULL_OUTCOMES:
            entries.append(FullRun(version, date, path.name, outcome.group(1), spec.group(1)))
        else:
            entries.append(LegacyRecord(version, date, path.name))
    entries.sort(key=lambda e: (e.version, e.date))
    decisions.sort(key=lambda d: (d.version, d.date))
    return RunHistory(entries, decisions)
```

- [x] **Step 5: Run the tests**

Run: `python -X utf8 -m pytest plugins/arch-compliance/tests/test_adr_history.py -q`
Expected: PASS.

- [x] **Step 6: Commit**

```bash
git add plugins/arch-compliance/python/acf/adr/history.py plugins/arch-compliance/python/acf/adr/run_detail.py plugins/arch-compliance/tests/test_adr_history.py
git commit -m "feat(adr): prior_runs, one selector of a spec's run history"
```

---

### Task 3: The dispatch rule

**Files:**
- Modify: `plugins/arch-compliance/python/acf/adr/history.py`
- Test: `plugins/arch-compliance/tests/test_adr_history.py`

- [x] **Step 1: Write the failing tests** (append)

```python
from acf.adr.history import dispatch


def _hist(tmp_path, files):
    for name, text in files:
        _w(tmp_path, name, text)
    return prior_runs(tmp_path, _cfg(2), SPEC)


def test_under_the_allowance_runs_full(tmp_path):
    h = _hist(tmp_path, [("FOO_v1_2026-01-01.md", _run("a", "BLOCKED"))])
    assert dispatch(h, _cfg(2)).action == "full_run"


def test_first_run_is_full(tmp_path):
    assert dispatch(prior_runs(tmp_path, _cfg(), SPEC), _cfg()).action == "full_run"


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
                         ("FOO_v2_2026-01-03.md", _run("b", "BLOCKED"))])
    assert dispatch(h, _cfg(5)).action == "full_run"


def test_unresolved_legacy_latest_asks_the_owner_naming_the_file(tmp_path):
    legacy = "# x\n\n## Outcome: BLOCKED\n"
    h = _hist(tmp_path, [("FOO_v9_2026-01-01.md", legacy)])
    d = dispatch(h, _cfg(2))
    assert d.action == "ask_owner" and d.latest == "FOO_v9_2026-01-01.md"


def test_a_decision_naming_the_legacy_record_resolves_it(tmp_path):
    legacy = "# x\n\n## Outcome: BLOCKED\n"
    files = [("FOO_v9_2026-01-01.md", legacy),
             ("FOO_v9_decision_2026-01-02.md", _decision("owner_full_rerun", after_record="FOO_v9_2026-01-01.md"))]
    assert dispatch(_hist(tmp_path, files), _cfg(2)).action == "full_run"
    files_cleared = [("FOO_v9_decision_2026-01-03.md", _decision("owner_cleared", after_record="FOO_v9_2026-01-01.md"))]
    _w(tmp_path, *files_cleared[0])
    assert dispatch(prior_runs(tmp_path, _cfg(2), SPEC), _cfg(2)).action == "cleared"


def test_legacy_records_do_not_count_toward_the_allowance(tmp_path):
    legacy = "# x\n\n## Outcome: BLOCKED\n"
    files = [(f"FOO_v{i}_2026-01-0{i}.md", legacy) for i in range(1, 4)]
    files.append(("FOO_v4_2026-01-05.md", _run("d", "BLOCKED")))
    assert dispatch(_hist(tmp_path, files), _cfg(2)).action == "full_run"
```

- [x] **Step 2: Run and confirm failure**

Run: `python -X utf8 -m pytest plugins/arch-compliance/tests/test_adr_history.py -q`
Expected: FAIL with `ImportError: cannot import name 'dispatch'`.

- [x] **Step 3: Implement** (append to `history.py`)

```python
DispatchAction = Literal["cleared", "ask_owner", "full_run"]
_CLEARING = frozenset({"owner_cleared", "verification_pass"})


@dataclass(frozen=True)
class DispatchResult:
    action: DispatchAction
    latest: str | None          # filename of the latest entry, when there is one
    reason: str


def _names(d: GateDecisionFile, entry: FullRun | LegacyRecord) -> bool:
    if isinstance(entry, FullRun):
        return d.after_run == entry.commit_sha
    return d.after_record == entry.filename


def dispatch(history: RunHistory, cfg: AdrHostConfig) -> DispatchResult:
    """Decide whether the gate dispatches a full run, stops cleared, or asks the owner."""
    if not history.entries:
        return DispatchResult("full_run", None, "first run")
    latest = history.entries[-1]
    on_latest = [d for d in history.decisions if _names(d, latest)]
    if any(d.decision in _CLEARING for d in on_latest):
        return DispatchResult("cleared", latest.filename, "a clearing decision names the latest entry")
    if isinstance(latest, LegacyRecord) and not on_latest:
        return DispatchResult("ask_owner", latest.filename,
                              "the latest entry is a legacy record no decision names")
    allowance = cfg.max_full_runs + sum(
        1 for d in history.decisions if d.decision == "owner_full_rerun"
    )
    if (isinstance(latest, FullRun) and latest.outcome == "BLOCKED"
            and len(history.full_runs) >= allowance):
        return DispatchResult("ask_owner", latest.filename,
                              f"{len(history.full_runs)} full runs at an allowance of {allowance}")
    return DispatchResult("full_run", latest.filename, "under the allowance")
```

- [x] **Step 4: Run the tests**

Run: `python -X utf8 -m pytest plugins/arch-compliance/tests/test_adr_history.py -q`
Expected: PASS.

- [x] **Step 5: Commit**

```bash
git add plugins/arch-compliance/python/acf/adr/history.py plugins/arch-compliance/tests/test_adr_history.py
git commit -m "feat(adr): dispatch rule over the run history"
```

---

### Task 4: `GateDecision` ledger model

**Files:**
- Modify: `plugins/arch-compliance/python/acf/adr/ledger.py` (after `LedgerAmendment`, before `_validate_iso_date`; and after `append_amendment`)
- Test: `plugins/arch-compliance/tests/test_adr_decision.py`

- [x] **Step 1: Write the failing tests**

```python
"""GateDecision: the ledger record of a non-dispatch exit (spec D2)."""
from __future__ import annotations

import json

import pytest
from pydantic import ValidationError

from acf.adr.ledger import GateDecision, LedgerRow, append_decision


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


@pytest.mark.parametrize("run,record", [(None, None), ("abc", "FOO_v9_2026-01-01.md")])
def test_exactly_one_target(run, record):
    with pytest.raises(ValidationError):
        _d(run_commit_sha=run, after_record=record)


def test_appends_after_the_preamble_and_beside_ledger_rows(tmp_path):
    path = tmp_path / "ledger.jsonl"
    append_decision(_d(), path)
    lines = path.read_text(encoding="utf-8").splitlines()
    assert json.loads(lines[-1])["decision"] == "owner_cleared"
    for line in lines:
        obj = json.loads(line)
        assert "findings_by_lens_severity" not in obj      # the companion skill's filter skips it
        assert obj.get("outcome") is None
```

- [x] **Step 2: Run and confirm failure**

Run: `python -X utf8 -m pytest plugins/arch-compliance/tests/test_adr_decision.py -q`
Expected: FAIL with `ImportError: cannot import name 'GateDecision'`.

- [x] **Step 3: Implement** (`ledger.py`)

```python
class GateDecision(BaseModel):
    """A non-dispatch exit: a verification pass or an owner decision (spec D2).

    It has no ``commit_sha`` and no ``outcome``, so it is outside the preamble's
    spec_path+commit_sha supersession key and never read as a LedgerRow.
    """

    model_config = ConfigDict(extra="forbid")

    kind: Literal["gate_decision"] = "gate_decision"
    spec_path: PosixStr = Field(min_length=1)
    date: str
    decision: Literal["verification_pass", "owner_cleared", "owner_full_rerun"]
    run_commit_sha: PosixStr | None = None
    after_record: PosixStr | None = None
    decision_commit_sha: PosixStr = Field(min_length=1)
    reason: str = Field(min_length=1)

    @field_validator("date")
    @classmethod
    def _iso_date(cls, v: str) -> str:
        return _validate_iso_date(v)

    @model_validator(mode="after")
    def _one_target(self) -> "GateDecision":
        if (self.run_commit_sha is None) == (self.after_record is None):
            raise ValueError("exactly one of run_commit_sha and after_record is set")
        return self


def append_decision(decision: GateDecision, path: Path) -> None:
    """Append one decision record. Same durability contract as append_row."""
    _append_json_line(decision.model_dump_json(), path)
```

Add `Literal` and `model_validator` to the module's imports if they are absent.

- [x] **Step 4: Run the decision and ledger tests**

Run: `python -X utf8 -m pytest plugins/arch-compliance/tests/test_adr_decision.py plugins/arch-compliance/tests/test_adr_ledger.py -q`
Expected: PASS.

- [x] **Step 5: Commit**

```bash
git add plugins/arch-compliance/python/acf/adr/ledger.py plugins/arch-compliance/tests/test_adr_decision.py
git commit -m "feat(adr): GateDecision ledger model"
```

---

### Task 5: `restated_citation_claims` (D3's predicate)

**Files:**
- Modify: `plugins/arch-compliance/python/acf/adr/gate.py:87-115, 167`
- Test: `plugins/arch-compliance/tests/test_adr_gate.py`

- [x] **Step 1: Write the failing test** (append; reuses the file's `_claim`, `_refuter`, `_verdict` helpers)

```python
from acf.adr.gate import restated_citation_claims


def test_restated_citation_claims_names_load_bearing_restatements_only():
    claims = [_claim("C1"), _claim("C2", load_bearing=False)]
    payload = _refuter([_verdict("C1", evidence="scripts/x.py:1"),
                        _verdict("C2", evidence="scripts/x.py:1")])
    assert restated_citation_claims(claims, payload) == ["C1"]


def test_restated_citation_claims_is_empty_for_independent_evidence():
    claims = [_claim("C1")]
    payload = _refuter([_verdict("C1", evidence="scripts/x.py:1 and scripts/z.py:4")])
    assert restated_citation_claims(claims, payload) == []
```

- [x] **Step 2: Run and confirm failure**

Run: `python -X utf8 -m pytest plugins/arch-compliance/tests/test_adr_gate.py -q -k restated`
Expected: FAIL with an ImportError.

- [x] **Step 3: Implement.**
  - Rename `_is_uncorroborated_citation_copy` to `is_restated_citation` (keep the docstring) and update its one caller at line 167.
  - Add the function below after it.

```python
def restated_citation_claims(claims: list[Claim], payload: ReviewerPayload) -> list[str]:
    """Ids of load-bearing claims whose SURVIVED evidence only restates the spec's citation.

    The gate's step 6 calls this to decide a one-time re-dispatch (spec D3);
    classify_outcome rule 1 uses the same per-pair predicate.
    """
    by_id = {c.id: c for c in claims if c.load_bearing}
    return [v.id for v in payload.claim_verdicts
            if v.id in by_id and is_restated_citation(by_id[v.id], v)]
```

- [x] **Step 4: Run the gate tests**

Run: `python -X utf8 -m pytest plugins/arch-compliance/tests/test_adr_gate.py -q`
Expected: PASS.

- [x] **Step 5: Commit**

```bash
git add plugins/arch-compliance/python/acf/adr/gate.py plugins/arch-compliance/tests/test_adr_gate.py
git commit -m "feat(adr): expose restated_citation_claims for the step-6 re-dispatch"
```

---

### Task 6: One reason per claim, and `GateResult.summary` (D4)

**Files:**
- Modify: `plugins/arch-compliance/python/acf/adr/contract.py:347-352`, `gate.py:199-225, 294`, `rollup.py` (`format_rollup` header), `run_detail.py` (`render_run_detail` header)
- Test: `test_adr_gate.py`, `test_adr_rollup.py`, `test_adr_run_detail.py`

- [x] **Step 1: Write the failing tests** (in `test_adr_gate.py`)

```python
def test_load_bearing_refuted_mandate_claim_yields_one_reason():
    claims = [_claim("C1", "root_cause"), _claim("C2", "deletion", load_bearing=False),
              _claim("C3", "mandate")]
    payloads = [_refuter([_verdict("C1"), _verdict("C2"), _verdict("C3", "REFUTED")])]
    result = classify_outcome(spec_kinds=["defect"], claims=claims, payloads=payloads, converged=[])
    assert sum("C3" in r for r in result.blocking_reasons) == 1


def test_blocked_on_verdicts_with_no_blocking_finding_has_a_summary():
    claims, _ = _defect_ok()
    payloads = [_refuter([_verdict("C1", "REFUTED"), _verdict("C2")])]
    result = classify_outcome(spec_kinds=["defect"], claims=claims, payloads=payloads, converged=[])
    assert result.summary == "BLOCKED on 1 claim verdict; no blocking finding"


def test_clean_run_has_an_empty_summary():
    claims, payloads = _defect_ok()
    assert classify_outcome(spec_kinds=["defect"], claims=claims, payloads=payloads,
                            converged=[]).summary == ""
```

In `test_adr_rollup.py` and `test_adr_run_detail.py`, add one test each. Build the file's existing BLOCKED fixture with `GateResult(..., summary="BLOCKED on 1 claim verdict; no blocking finding")` and assert that the summary is the first non-empty line after the header block:
- `format_rollup`: the third line;
- `render_run_detail`: the line after `Outcome:`.

- [x] **Step 2: Run and confirm failure**

Run: `python -X utf8 -m pytest plugins/arch-compliance/tests/test_adr_gate.py plugins/arch-compliance/tests/test_adr_rollup.py plugins/arch-compliance/tests/test_adr_run_detail.py -q`
Expected: FAIL. `summary` is unknown and C3 appears twice.

- [x] **Step 3: Implement**

`contract.py`:

```python
class GateResult(_StrictModel):
    """Outcome plus the reasons, so the roll-up never re-derives them."""

    outcome: Outcome
    blocking_reasons: list[str] = Field(default_factory=list)
    absorptions: list[str] = Field(default_factory=list)
    summary: str = ""   # set only by classify_outcome
```

`gate.py`:
1. Track `rule1_ids: set[str] = set()`, adding `claim.id` at each of rule 1's three appends.
2. In rules 3 and 3b, add `and claim.id not in rule1_ids` to the condition.
3. Count `verdict_blocks = len(rule1_ids)` and `finding_blocks` (rule 4 + rule 5 appends).
4. Before the return:

```python
    summary = ""
    if blocking and not finding_blocks:
        n = len(blocking)
        summary = f"BLOCKED on {n} claim verdict{'s' if n != 1 else ''}; no blocking finding"
    elif blocking:
        summary = f"BLOCKED on {len(blocking) - finding_blocks} claim verdict(s) and {finding_blocks} blocking finding(s)"
    return GateResult(outcome=outcome, blocking_reasons=blocking,
                      absorptions=absorptions, summary=summary)
```

`rollup.py` (`format_rollup`): after the `Outcome:` line, insert `*( [result.summary] if result.summary else [] )`. Make the same insertion in `render_run_detail` after `Outcome: **…**`.

- [x] **Step 4: Run all `test_adr_*`**

Run: `python -X utf8 -m pytest plugins/arch-compliance/tests -q -k adr`
Expected: PASS.

- [x] **Step 5: Commit**

```bash
git add plugins/arch-compliance/python/acf/adr plugins/arch-compliance/tests
git commit -m "feat(adr): one blocking reason per claim and a one-line summary"
```

---

### Task 7 (Decision A = C7, recommended): the registry refuses llm rows at diff sites

**Files:**
- Modify: `plugins/arch-compliance/python/acf/registry.py:91-94`
- Test: `plugins/arch-compliance/tests/test_registry_llm_sites.py`

- [ ] **Step 1: Write the failing tests**

```python
"""An llm row at a diff call site has no consumer; the registry refuses it (spec D6 alternative, C7)."""
from __future__ import annotations

import pytest

from acf.exceptions import AcfInputError
from acf.registry import Mandate


def _row(call_sites, status="enforced"):
    return dict(id="soft.x", title="t", severity="WARN", detection="llm", detector="llm_fail_loud",
                languages="python", call_sites=call_sites, exemption_tokens=[], status=status,
                arch_anchor="## X")


@pytest.mark.parametrize("site", ["ci", "precommit"])
def test_active_llm_row_at_a_diff_site_is_refused_with_the_remedy(site):
    with pytest.raises(AcfInputError) as exc:
        Mandate(**_row([site, "audit"]))
    assert "soft.x" in str(exc.value) and "call_sites: [audit]" in str(exc.value)


def test_llm_row_at_audit_loads():
    assert Mandate(**_row(["audit"])).call_sites == ["audit"]


def test_unenforced_llm_row_at_ci_loads():
    Mandate(**_row(["ci", "audit"], status="unenforced"))
```

- [ ] **Step 2: Run and confirm failure**

Run: `python -X utf8 -m pytest plugins/arch-compliance/tests/test_registry_llm_sites.py -q`
Expected: FAIL. The two refusal cases construct without error.

- [ ] **Step 3: Implement** (top of `_row_shape`, replacing the early return)

```python
    def _row_shape(self) -> Mandate:
        if self.detection == "llm":
            unrun = sorted(DIFF_CALL_SITES.intersection(self.call_sites))
            if self.is_active and unrun:
                raise AcfInputError(
                    f"active llm mandate {self.id!r} declares diff call site(s) {unrun}, "
                    "which no gate runs: acf-check-diff selects ast and guard rows and "
                    "acf-check-llm ignores call_sites; declare call_sites: [audit]"
                )
            return self
        if self.detection not in {"ast", "guard"}:
            return self
```

- [ ] **Step 4: Run the registry tests and the full suite.** Expect failures until Task 8 moves the profiles and this repository's row; that is the next task.

Run: `python -X utf8 -m pytest plugins/arch-compliance/tests/test_registry_llm_sites.py plugins/arch-compliance/tests/test_registry.py -q`
Expected: PASS.

- [ ] **Step 5: Commit together with Task 8** (the full suite is green only once both land).

### Task 7-ALT (only if Decision A = D6): check-diff notice and doctor ERROR

Run this instead of Task 7. Keep the profile moves (Task 8) either way.

- [x] Add `unrun_llm_rows(registry, sites) -> list[tuple[Mandate, str]]` and `unrun_llm_notice(row, site) -> str` to `registry.py`. The first returns `[(m, s) for s in sorted(sites) for m in registry.active(frozenset({s}), detection="llm")]`. The notice text is `f"{m.id}: llm row at {s} is not run by acf-check-diff; run acf-check-llm on the same diff"`.
- [x] Test in `test_registry.py`: one active llm row at `ci` yields one pair; an unenforced row yields none.
- [x] Call it in `cli_check_diff.main` before the refusal at `:94-100`, printing each notice to stderr. Test in `test_diff_cli.py`, using that file's `_write_mandates`:
  - an llm row at `ci` beside the bare-except row prints the notice to stderr and does not change the exit code;
  - an llm-only registry prints the notice, then refuses (exit 1).
- [x] Add the ERROR check to `cli_doctor.py` (Task 10): `unrun_llm_rows(registry, DIFF_CALL_SITES)` is non-empty and no file under `WORKFLOWS_REL` contains `acf-check-llm`. Add a fixture-host test that fires it.
- [x] Add an AST test: walk `plugins/arch-compliance/python` for `Call` nodes whose func is an `Attribute` named `active` with a keyword `detection` equal to the constant `"llm"`. Assert the only enclosing function is `unrun_llm_rows`.
- [x] Add one sentence to `config/architecture/ARCHITECTURE.md:156-166` describing the notice.

---

### Task 8: Move the llm rows' producers to `[audit]`

**Files:**
- Modify: `plugins/arch-compliance/profiles/python-service/mandates.yml:97`, `plugins/arch-compliance/profiles/react-app/mandates.yml:42`, `config/architecture/mandates.yml:138`
- Test: `plugins/arch-compliance/tests/test_profile_drift.py` (existing) and the full suite

- [ ] **Step 1: Confirm the census.**

Run: `git grep -n -B6 'call_sites: \[ci' -- plugins/arch-compliance/profiles config/architecture/mandates.yml | grep 'detection: llm'`
Expected: 4 hits:
- `config/architecture/mandates.yml-44`: `soft.react-boundaries`, unenforced, which the refusal leaves alone;
- `-135`;
- `python-service-94`;
- `react-app-39`.

- [ ] **Step 2: Edit the three active rows** to `call_sites: [audit]`. Edit this repository's row through `/acf-mandate`, as the doctrine requires. For consistency, also move the unenforced `soft.react-boundaries` at `config/architecture/mandates.yml:47`, so a later status flip cannot trip the refusal.

- [ ] **Step 3: Run the full suite**

Run: `python -X utf8 -m pytest plugins/arch-compliance/tests tests -q`
Expected: PASS.

- [ ] **Step 4: Commit Tasks 7 and 8**

```bash
git add plugins/arch-compliance/python/acf/registry.py plugins/arch-compliance/tests/test_registry_llm_sites.py plugins/arch-compliance/profiles config/architecture/mandates.yml
git commit -m "feat(registry): refuse active llm rows at diff call sites; move profile rows to audit"
```

---

### Task 9: One locator for host detector files

**Files:**
- Modify: `plugins/arch-compliance/python/acf/approval.py:127-143`
- Test: `plugins/arch-compliance/tests/test_approval.py`

- [x] **Step 1: Write the failing test**

```python
from acf.approval import located_detector_files


def test_located_detector_files_maps_each_rel_path_once(tmp_path):
    (tmp_path / "det").mkdir()
    (tmp_path / "det" / "a.py").write_text("def f(x): return []\n", encoding="utf-8")
    rows = [_host_row("h.one", "det/a.py:f"), _host_row("h.two", "det/a.py:f")]
    located = located_detector_files(tmp_path, rows)
    assert list(located) == ["det/a.py"]
    assert located["det/a.py"].read_text(encoding="utf-8").startswith("def f")
```

Define (`test_approval.py` has no host-row helper today) `_host_row(id, detector)` returning a `Mandate` with `detection="ast"`, `call_sites=["ci"]` and `status="enforced"`.

- [x] **Step 2: Run and confirm failure** with `ImportError`.

Run: `python -X utf8 -m pytest plugins/arch-compliance/tests/test_approval.py -q`

- [x] **Step 3: Implement**

```python
def located_detector_files(repo: Path, rows: list[Mandate]) -> dict[str, Path]:
    """Each host row's detector file, keyed by its POSIX path, located inside the repo."""
    tree = RepoTree(repo)
    located: dict[str, Path] = {}
    for row in rows:
        rel_path, _ = parse_host_detector_ref(row.detector)
        if rel_path in located:
            continue
        try:
            path = tree.file(rel_path)
        except OSError as exc:
            raise AcfInputError(f"cannot read host detector file {rel_path!r}: {exc}") from exc
        if path is None:
            raise AcfInputError(
                f"host detector file not found: {rel_path!r} under {tree.root.as_posix()}"
            )
        located[rel_path] = path
    return located


def file_digests(repo: Path, rows: list[Mandate]) -> dict[str, str]:
    digests: dict[str, str] = {}
    for rel_path, path in located_detector_files(repo, rows).items():
        try:
            digests[rel_path] = hashlib.sha256(path.read_bytes()).hexdigest()
        except OSError as exc:
            raise AcfInputError(f"cannot read host detector file {rel_path!r}: {exc}") from exc
    return digests
```

- [x] **Step 4: Run the approval tests**

Run: `python -X utf8 -m pytest plugins/arch-compliance/tests/test_approval.py plugins/arch-compliance/tests/test_cli_approval_status.py -q`
Expected: PASS.

- [x] **Step 5: Commit**

```bash
git add plugins/arch-compliance/python/acf/approval.py plugins/arch-compliance/tests/test_approval.py
git commit -m "refactor(approval): extract located_detector_files"
```

- [x] **Step 6 (optional, Decision D):** route `registry.load_mandates` (`registry.py:185-197`) and `detectors/host.load_host_detector` (`detectors/host.py:78-95`) through a per-reference `locate_detector_file(tree, ref) -> Path | None`. Keep each caller's own exception class (`UnknownDetectorError`). Run `test_registry.py` and `test_host_detectors.py`, then commit.

---

### Task 10: `acf-doctor`

**Files:**
- Modify: `plugins/arch-compliance/python/acf/repo.py` (beside `REVIEW_REL`)
- Create: `plugins/arch-compliance/python/acf/cli_doctor.py`
- Modify: `pyproject.toml:18-22`
- Modify: `plugins/arch-compliance/tests/test_adr_code_portability.py` (extend its scan to `acf/cli_doctor.py`)
- Test: `plugins/arch-compliance/tests/test_cli_doctor.py`

- [x] **Step 1: Write the failing tests**

```python
"""acf-doctor: host setup drift (spec D6)."""
from __future__ import annotations

from importlib.metadata import version
from pathlib import Path

from acf.cli_doctor import main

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


def _host(tmp_path: Path, *, workflow: str | None = None, detector: str = "def check(x): return []\n",
          sites: str = "[ci, precommit]") -> Path:
    cfg = tmp_path / "config" / "architecture"
    cfg.mkdir(parents=True)
    (cfg / "mandates.yml").write_text(ROW.format(sites=sites), encoding="utf-8")
    (tmp_path / "det").mkdir()
    (tmp_path / "det" / "rules.py").write_text(detector, encoding="utf-8")
    if workflow is not None:
        wf = tmp_path / ".github" / "workflows"
        wf.mkdir(parents=True)
        (wf / "arch.yml").write_text(workflow, encoding="utf-8")
    return tmp_path


def test_clean_host_prints_nothing_and_exits_0(tmp_path, capsys):
    pin = f"uses: o/r/.github/actions/check-diff@v{version('acf')}\n"
    assert main(["--repo", str(_host(tmp_path, workflow=pin))]) == 0
    assert capsys.readouterr().out == ""


def test_stale_pin_warns(tmp_path, capsys):
    host = _host(tmp_path, workflow="uses: o/r/.github/actions/check-diff@v0.0.1\n")
    assert main(["--repo", str(host)]) == 0
    assert "WARN" in capsys.readouterr().out


def test_lint_wrapping_detector_without_an_edit_time_site_warns(tmp_path, capsys):
    host = _host(tmp_path, detector="import subprocess\ndef check(x):\n    subprocess.run(['eslint'])\n")
    assert main(["--repo", str(host)]) == 0
    out = capsys.readouterr().out
    assert "WARN" in out and "h.lint" in out and "may duplicate lint" in out


def test_lint_wrapping_detector_with_a_hook_site_is_quiet(tmp_path, capsys):
    host = _host(tmp_path, sites="[ci, hook]", detector="# eslint\ndef check(x): return []\n")
    main(["--repo", str(host)])
    assert "may duplicate lint" not in capsys.readouterr().out
```

Also add, as one test parametrized over `python-service` and `react-app`: copy `plugins/arch-compliance/profiles/<profile>/mandates.yml` into a fixture host and assert `main` exits 0. This is the spec's "a fixture host set up from each profile exits 0".

- [x] **Step 2: Run and confirm failure** with `ModuleNotFoundError: acf.cli_doctor`.

Run: `python -X utf8 -m pytest plugins/arch-compliance/tests/test_cli_doctor.py -q`

- [x] **Step 3: Implement.** In `repo.py`, beside `REVIEW_REL`:

```python
#: Host-relative directory of CI workflow files, read by acf-doctor.
WORKFLOWS_REL = Path(".github") / "workflows"
```

`cli_doctor.py`:

```python
"""CLI: read-only check of a host's ACF setup for drift (spec D6)."""
from __future__ import annotations

import argparse
import re
import sys
from importlib.metadata import version
from pathlib import Path

from acf.approval import located_detector_files
from acf.exceptions import AcfInputError
from acf.registry import HOOK_CALL_SITES, load_mandates
from acf.repo import MANDATES_REL, WORKFLOWS_REL, RepoTree, resolve_repo

_PIN = re.compile(r"actions/check-diff@(\S+)")
_LINT = re.compile(r"\b(eslint|ruff|flake8|pylint)\b")


def _workflow_texts(repo: Path) -> list[tuple[str, str]]:
    tree = RepoTree(repo)
    wf = tree.directory(WORKFLOWS_REL.as_posix())
    if wf is None:
        return []
    return [(tree.key(p), p.read_text(encoding="utf-8"))
            for p in sorted(wf.iterdir()) if p.suffix in {".yml", ".yaml"}]


def run_checks(repo: Path) -> list[str]:
    findings: list[str] = []
    registry = load_mandates(repo / MANDATES_REL, repo_root=repo)
    want = f"v{version('acf')}"
    for rel, text in _workflow_texts(repo):
        for pin in _PIN.findall(text):
            if pin != want:
                findings.append(f"WARN {rel}: check-diff action pinned to {pin}; installed acf is {want}")
    host_rows = [m for m in registry.mandates if m.is_active and m.is_host_row]
    located = located_detector_files(repo, host_rows)
    for row in host_rows:
        rel_path = row.detector.partition(":")[0]
        if HOOK_CALL_SITES.intersection(row.call_sites):   # hook, posttooluse: edit-time sites
            continue
        if _LINT.search(located[rel_path].read_text(encoding="utf-8")):
            findings.append(f"WARN {row.id}: detector {rel_path} may duplicate lint; "
                            "give it an edit-time site or remove it")
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="acf-doctor")
    parser.add_argument("--repo", type=Path, default=None)
    args = parser.parse_args(argv)
    repo = resolve_repo(args.repo)
    try:
        findings = run_checks(repo)
    except AcfInputError as exc:
        print(f"acf: {exc}", file=sys.stderr)
        return 1
    for line in findings:
        print(line)
    return 1 if any(line.startswith("ERROR") for line in findings) else 0
```

`HOOK_CALL_SITES` (`registry.py:19`) is `{"hook", "posttooluse"}`, the edit-time sites.

In `pyproject.toml` `[project.scripts]`, add `acf-doctor = "acf.cli_doctor:main"`. Add `cli_doctor.py` to `test_adr_code_portability.py`'s scanned module list.

- [x] **Step 4: Run the doctor tests**

Run: `python -X utf8 -m pip install -e . -q; python -X utf8 -m pytest plugins/arch-compliance/tests/test_cli_doctor.py plugins/arch-compliance/tests/test_adr_code_portability.py plugins/arch-compliance/tests/test_packaging.py -q`
Expected: PASS.

- [x] **Step 5: Run it on this repository**

Run: `acf-doctor --repo .`
Expected: exit 0. If CI pins the action, the pin line matches `v0.4.0` only after Task 14, so run this again then.

- [x] **Step 6: Commit**

```bash
git add plugins/arch-compliance/python/acf/repo.py plugins/arch-compliance/python/acf/cli_doctor.py pyproject.toml plugins/arch-compliance/tests/test_cli_doctor.py plugins/arch-compliance/tests/test_adr_code_portability.py
git commit -m "feat: acf-doctor console script"
```

---

### Task 11: The `acf.adr` public surface

**Files:**
- Modify: `plugins/arch-compliance/python/acf/adr/__init__.py`, `plugins/arch-compliance/tests/test_adr_import_graph.py` (`EXPECTED_SURFACE`)

- [x] **Step 1: Write the failing test:** add `"GateDecision"`, `"append_decision"`, `"decision_path"`, `"dispatch"`, `"prior_runs"` and `"restated_citation_claims"` to `EXPECTED_SURFACE`.

- [x] **Step 2: Run and confirm failure**

Run: `python -X utf8 -m pytest plugins/arch-compliance/tests/test_adr_import_graph.py -q`
Expected: FAIL on the `set(adr.__all__) == EXPECTED_SURFACE` assertion.

- [x] **Step 3: Implement:** import each name in `adr/__init__.py` from its module and add it to `__all__`, sorted as the list is.

- [x] **Step 4: Run the import-graph test.** Expected: PASS. It also confirms `acf.adr.history` imports no host module.

- [x] **Step 5: Commit**

```bash
git add plugins/arch-compliance/python/acf/adr/__init__.py plugins/arch-compliance/tests/test_adr_import_graph.py
git commit -m "feat(adr): export history, decision and re-dispatch helpers"
```

---

### Task 12: Skill prose calls the new Python

Each skill edit gets a needle in `test_adr_skill_invariants.py` (or `test_adr_skill_prose.py` for the gate) written first, then run to fail, then the prose edit, then run to pass. Quote the skills' code blocks exactly as below.

**Files:**
- `plugins/arch-compliance/skills/adversarial-design-review/SKILL.md`, `reference.md`
- `plugins/arch-compliance/skills/post-merge-housekeeping/SKILL.md`, `reference.md`
- `plugins/arch-compliance/skills/responding-to-adversarial-review/SKILL.md`
- `plugins/arch-compliance/skills/acf-setup/SKILL.md`, `plugins/arch-compliance/skills/acf-mandate/SKILL.md`
- Tests: `plugins/arch-compliance/tests/test_adr_skill_invariants.py`, `test_adr_skill_prose.py`, `test_acf_mandate_skill.py`

- [x] **Step 1: Write the failing needles.**
  - Gate SKILL.md contains `from acf.adr import dispatch, prior_runs`.
  - Its dispatch step appears after the `**2b.` heading and before `**2b-ii.` (assert index order).
  - It contains `restated_citation_claims(`, `append_decision(` and `decision_path(`.
  - It no longer contains `CLEARED_BY_VERIFICATION_PASS`.
  - The `(int(N), <date>)` needle at `:173` is replaced by `prior_runs(`.
  - Housekeeping SKILL.md: replace the `"(int(N),"` needle in the `:122-128` list with `"prior_runs("`, and add `"acf-doctor"`.
  - Responding SKILL.md contains `owes no response record`.
  - acf-setup SKILL.md contains `6d` and `max_full_runs` and `acf-doctor`.
  - acf-mandate SKILL.md contains `acf-doctor`.

- [x] **Step 2: Run and confirm failure**

Run: `python -X utf8 -m pytest plugins/arch-compliance/tests/test_adr_skill_invariants.py plugins/arch-compliance/tests/test_adr_skill_prose.py plugins/arch-compliance/tests/test_acf_mandate_skill.py -q`

- [x] **Step 3: Edit the gate skill.**

Insert a new step **2a-ii. Dispatch rule** between 2b and 2b-ii:

```python
from acf.adr import dispatch, prior_runs
history = prior_runs(repo, cfg, spec_path)
decision = dispatch(history, cfg)
print(decision.action, decision.latest, decision.reason)
```

Then state the three exits:
- `cleared`: stop, report cleared, no dispatch, no ledger row.
- `ask_owner`: print the latest run's `## Blocking reasons`, or name the legacy file, and ask the owner **clear** or **one more full run** with a stated reason, with neither as a default. Write the answer as a decision (D2 procedure below). On **one more full run**, continue at 2b-ii.
- `full_run`: continue at 2b-ii.

Rewrite 2b-ii's selection sentence:
- "Select the latest entry of `history.full_runs` and read its outcome."
- Drop `CLEARED_BY_VERIFICATION_PASS` from the cleared-variant branch (`SKILL.md:142-143`).

Rewrite step 3's anchor to use `history.full_runs`, and drop "or is a verification-pass record" (`SKILL.md:184-186`).

Leave step 11's header-line count unchanged (`SKILL.md:374-378`).

Rewrite step 6's re-dispatch paragraph (`SKILL.md:231-235`) to D3's rule:
- one re-dispatch per reviewer per run;
- trigger 1: `ReviewerContractViolationError`;
- trigger 2: `restated_citation_claims(claims, payload)` non-empty, with the extra line naming the ids;
- the replacement replaces the payload whole.

Replace the "A verification pass writes no ledger record" paragraph (`SKILL.md:410-420`) with the D2 procedure:

```python
from acf.adr import GateDecision, append_decision, decision_path
path = decision_path(spec_path, version=N, date=today_iso, runs_dir=repo / cfg.runs_dir)
path.write_text(
    f"Decision: {kind}\nSpec: {spec_path} @ {decision_commit_sha}\n"
    + (f"After run: {run_commit_sha}\n" if run_commit_sha else f"After record: {after_record}\n")
    + f"Reason: {reason}\n",
    encoding="utf-8", newline="\n",
)
append_decision(GateDecision(spec_path=spec_path, date=today_iso, decision=kind,
                             run_commit_sha=run_commit_sha, after_record=after_record,
                             decision_commit_sha=decision_commit_sha, reason=reason),
                repo / cfg.ledger_path)
```

Then re-read the ledger's last line and confirm `spec_path`, `decision` and the target. Commit both files.

In step 10's worktree merge rule (`SKILL.md:350-354`), add: keep every unique `GateDecision` keyed on `spec_path`+target+`decision`.

In `reference.md:40-48` failure modes, add three rows:
- dispatch `cleared` (no dispatch, no row);
- dispatch `ask_owner` (no dispatch, no `LedgerRow`; the answer writes a decision file and a `GateDecision`);
- malformed decision file, `AcfInputError` (no dispatch, no row).

- [x] **Step 4: Edit the other skills.**
  - `post-merge-housekeeping`: `dispatch_commit_sha` becomes `prior_runs(repo, cfg, spec_path).full_runs[-1].commit_sha` (`SKILL.md:350-354`, `reference.md:30-34`). When the latest entry is a `LegacyRecord`, report it and do not amend. Add a step after the merge checks: run `acf-doctor --repo .` and report its lines.
  - `responding-to-adversarial-review/SKILL.md:144-145`: "owes no record" becomes "owes no response record; the verification pass still writes its decision".
  - `acf-setup`: add step 6d to the checklist (`SKILL.md:14-28`) and the body after 6c. Mirror 6b's ask-every-value wording: ask for `runs_dir`, `ledger_path` and `max_full_runs`, print `2` as a suggestion and not a default, and write `config/architecture/adr.yml`. Add `adr.yml` to step 10's path list (`:323`). Add a last step before the summary: run `acf-doctor --repo .`.
  - `acf-mandate`: after a row change validates, run `acf-doctor --repo .`.

- [x] **Step 5: Run the skill tests**

Run: `python -X utf8 -m pytest plugins/arch-compliance/tests -q -k "skill"`
Expected: PASS.

- [x] **Step 6: Commit**

```bash
git add plugins/arch-compliance/skills plugins/arch-compliance/tests
git commit -m "docs(skills): gate dispatch rule, decision records, re-dispatch rule, doctor steps"
```

---

### Task 13: Doctrine and contract text

**Files:** `config/architecture/ARCHITECTURE.md:266-270`, `AGENTS.md:15-25`, `README.md:121`

- [x] **Step 1: Edit `ARCHITECTURE.md`.** In `## Frozen ledger format`, replace "A verification pass writes no ledger record; the spec's header line is its record" with "A verification pass or owner decision writes a decision file and a `GateDecision` row; `LedgerRow` and `LedgerAmendment` do not change."
- [x] **Step 2: Edit `AGENTS.md`.**
  - Lines 15-19: "Only a `CLEARED` or `CLEARED_WITH_ABSORPTIONS` full run, or a `verification_pass` or `owner_cleared` decision (the gate's dispatch `cleared`), proceeds to plan-writing."
  - Delete lines 22-25, the two-run rule, which `max_full_runs` now owns.
- [x] **Step 3: Edit `README.md:121`:** "(`runs_dir`, `ledger_path`, `max_full_runs`)".
- [x] **Step 4: Run the census recipe.** Expected: no hit outside `docs/`.

Run: `git grep -n -i -e 'verification pass writes no' -e 'CLEARED_BY_VERIFICATION_PASS' -- config plugins AGENTS.md README.md`

- [x] **Step 5: Run the self-host and doctrine tests, then commit.**

Run: `python -X utf8 -m pytest tests plugins/arch-compliance/tests/test_review_doctrine.py -q`

```bash
git add config/architecture/ARCHITECTURE.md AGENTS.md README.md
git commit -m "docs: doctrine for decision records and the declared run limit"
```

---

### Task 14: Release `0.4.0`

**Files:**
- `plugins/arch-compliance/.claude-plugin/plugin.json:3`
- `plugins/arch-compliance/.antigravity-plugin/plugin.json:5`
- `plugins/arch-compliance/.cursor-plugin/plugin.json:4`
- `pyproject.toml:3`
- `README.md` upgrade section

- [x] **Step 1: Bump the four versions** from `0.3.8` to `0.4.0`, as `## Release discipline` (`config/architecture/ARCHITECTURE.md:304-309`) requires.
- [x] **Step 2: Add the upgrade notes for hosts** to `README.md`'s upgrade or changelog section (create a `## Upgrading to 0.4.0` heading if none exists):
  1. Add `max_full_runs: <n>` to `config/architecture/adr.yml`. The gate, `post-merge-housekeeping` and `responding-to-adversarial-review` refuse until it is there (`/acf-setup` step 6d writes it).
  2. Any active `detection: llm` row declaring `ci` or `precommit` fails to load; change it to `call_sites: [audit]`. No judged row changes, because `acf-check-llm` ignores call sites. This applies only if Decision A = C7.
  3. A spec whose latest run file is in a hand layout gets one owner question the next time the gate runs on it, answered once as a decision file with `After record:`.
  4. Bump the check-diff action pin to `@v0.4.0`. `acf-doctor` warns while it differs.
  5. A verification pass now writes a decision file and a `GateDecision` ledger row.
- [x] **Step 3: Run the version-consistency test**

Run: `python -X utf8 -m pytest plugins/arch-compliance/tests/test_antigravity_plugin.py plugins/arch-compliance/tests/test_packaging.py -q`
Expected: PASS. It keeps `importlib.metadata.version("acf")` equal to the manifests, so `pip install -e .` again first.

- [x] **Step 4: Commit**

```bash
git add plugins/arch-compliance/.claude-plugin/plugin.json plugins/arch-compliance/.antigravity-plugin/plugin.json plugins/arch-compliance/.cursor-plugin/plugin.json pyproject.toml README.md
git commit -m "release: 0.4.0"
```

Tagging `v0.4.0` happens after merge, per `## Release discipline`.

---

### Task 15: Branch verification

- [x] Run `python -X utf8 -m pytest plugins/arch-compliance/tests tests -q`. Expected: all pass.
- [x] Run `acf-doctor --repo .`. Expected: exit 0, with no WARN once the workflow pin matches `v0.4.0`.
- [x] Run `git status --porcelain`. Expected: empty.
- [x] Run both gates. Expected: `No findings.` from both.
  - `python -X utf8 -m acf.cli_check_diff --repo . --base origin/main --call-site precommit`
  - `python -X utf8 -m acf.cli_check_diff --repo . --base origin/main --call-site ci`
- [x] Re-run `python scripts/check_installed_skills.py <INSTALL_PATH>` after reinstalling the plugin from the clone. The changed skills must match before the next gate run.

---

## Spec coverage

| Spec item | Task |
| --- | --- |
| D1 `max_full_runs`, `AdrHostConfig`, remedy text | 1 |
| D1 `prior_runs`, legacy records, decision targets | 2 |
| D1 dispatch rule, before 2b-ii; reduced review not in the gate | 3, 12 |
| D2 decision file and `GateDecision`; ledger readers; merge rule; failure table | 4, 12 |
| D3 one re-dispatch rule, two triggers | 5, 12 |
| D4 dedupe and summary | 6 |
| D5 notice | 7-ALT only (C7 removes it) |
| D6 doctor checks; C7 alternative; producers to `[audit]`; shared locator; `WORKFLOWS_REL`; console script | 7 or 7-ALT, 8, 9, 10 |
| D7 `/acf-setup` step 6d | 12 |
| Prose and doctrine change list (AGENTS.md:15-25, SKILL.md:142-143, :184-186, :410-420, responding :144-145, README.md:121, reference.md, ARCHITECTURE.md:268) | 12, 13 |
| Tests named in spec §6 | 1–12 |
| Release `0.4.0` and upgrade notes | 14 |
