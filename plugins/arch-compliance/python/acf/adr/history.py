"""A spec's run history and the gate's dispatch decision (spec D1).

The history is read from committed files under the host's ``runs_dir``, never
from the ledger, which stays a measurement instrument. Two file shapes are the
plugin's own: the header ``write_run_detail`` emits, and the decision file. Any
other file named like this spec's run detail is a *legacy record*, returned with
its name and version only: its outcome and commit are never guessed.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, cast

from acf.adr.host import AdrHostConfig
from acf.exceptions import AcfInputError
from acf.repo import RepoTree

Decision = Literal["verification_pass", "owner_cleared", "owner_full_rerun"]
DispatchAction = Literal["cleared", "ask_owner", "full_run"]

_DECISIONS: frozenset[str] = frozenset({"verification_pass", "owner_cleared", "owner_full_rerun"})
_CLEARING: frozenset[str] = frozenset({"owner_cleared", "verification_pass"})
_FULL_OUTCOMES: frozenset[str] = frozenset({"BLOCKED", "CLEARED", "CLEARED_WITH_ABSORPTIONS"})
_DATE = r"\d{4}-\d{2}-\d{2}"
# The two header lines render_run_detail writes (run_detail.py).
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
class DecisionRecord:
    version: int
    date: str
    filename: str
    decision: Decision
    after_run: str | None
    after_record: str | None


@dataclass(frozen=True)
class RunHistory:
    entries: list[FullRun | LegacyRecord]   # (int(N), date) order
    decisions: list[DecisionRecord]

    @property
    def full_runs(self) -> list[FullRun]:
        return [e for e in self.entries if isinstance(e, FullRun)]


@dataclass(frozen=True)
class DispatchResult:
    action: DispatchAction
    latest: str | None   # filename of the latest entry, when there is one
    reason: str


def _field(text: str, name: str) -> str | None:
    m = re.search(rf"^{name}: (.+)$", text, re.M)
    return m.group(1).strip() if m else None


def _read_decision(path: Path, version: int, date: str) -> DecisionRecord:
    text = path.read_text(encoding="utf-8")
    decision = _field(text, "Decision")
    after_run = _field(text, "After run")
    after_record = _field(text, "After record")
    if decision not in _DECISIONS or (after_run is None) == (after_record is None):
        raise AcfInputError(
            f"decision file {path.name} must carry 'Decision:' one of {sorted(_DECISIONS)} "
            "and exactly one of 'After run:' or 'After record:'"
        )
    return DecisionRecord(
        version, date, path.name, cast(Decision, decision), after_run, after_record
    )


def prior_runs(repo: Path, cfg: AdrHostConfig, spec_path: str) -> RunHistory:
    """Select ``spec_path``'s run history from ``cfg.runs_dir``.

    Response records, payload sidecars and other stems are not entries. A
    malformed decision file raises ``AcfInputError``: the plugin writes decision
    files, so a malformed one is a defect, not a legacy shape.
    """
    stem = re.escape(Path(spec_path).stem)
    run_re = re.compile(rf"^{stem}_v(\d+)_({_DATE})\.md$")
    decision_re = re.compile(rf"^{stem}_v(\d+)_decision_({_DATE})\.md$")
    runs_dir = RepoTree(repo).directory(cfg.runs_dir)
    entries: list[FullRun | LegacyRecord] = []
    decisions: list[DecisionRecord] = []
    if runs_dir is None:
        return RunHistory(entries, decisions)
    for path in sorted(runs_dir.iterdir()):
        if m := decision_re.match(path.name):
            decisions.append(_read_decision(path, int(m.group(1)), m.group(2)))
            continue
        m = run_re.match(path.name)
        if m is None:
            continue
        version, date = int(m.group(1)), m.group(2)
        text = path.read_text(encoding="utf-8")
        spec = _SPEC_LINE.search(text)
        outcome = _OUTCOME_LINE.search(text)
        if spec and outcome and outcome.group(1) in _FULL_OUTCOMES:
            entries.append(FullRun(version, date, path.name, outcome.group(1), spec.group(1)))
        else:
            entries.append(LegacyRecord(version, date, path.name))
    entries.sort(key=lambda e: (e.version, e.date))
    decisions.sort(key=lambda d: (d.version, d.date))
    return RunHistory(entries, decisions)


def _names(d: DecisionRecord, entry: FullRun | LegacyRecord) -> bool:
    if isinstance(entry, FullRun):
        return d.after_run == entry.commit_sha
    return d.after_record == entry.filename


def dispatch(history: RunHistory, cfg: AdrHostConfig) -> DispatchResult:
    """Decide whether the gate dispatches a full run, stops cleared, or asks the owner.

    Applied after the pre-dispatch mechanical stop and before the revision-evidence
    check, so an owner clearance never meets the response-record stop. Legacy
    records do not count toward the allowance: the limit counts runs the plugin
    recorded.
    """
    if not history.entries:
        return DispatchResult("full_run", None, "first run")
    latest = history.entries[-1]
    on_latest = [d for d in history.decisions if _names(d, latest)]
    if any(d.decision in _CLEARING for d in on_latest):
        return DispatchResult(
            "cleared", latest.filename, "a clearing decision names the latest entry"
        )
    if isinstance(latest, LegacyRecord) and not on_latest:
        return DispatchResult(
            "ask_owner", latest.filename,
            "the latest entry is a legacy record that no decision names",
        )
    allowance = cfg.max_full_runs + sum(
        1 for d in history.decisions if d.decision == "owner_full_rerun"
    )
    full = len(history.full_runs)
    if isinstance(latest, FullRun) and latest.outcome == "BLOCKED" and full >= allowance:
        return DispatchResult(
            "ask_owner", latest.filename,
            f"{full} full runs at an allowance of {allowance}",
        )
    return DispatchResult("full_run", latest.filename, f"{full} full runs, allowance {allowance}")
