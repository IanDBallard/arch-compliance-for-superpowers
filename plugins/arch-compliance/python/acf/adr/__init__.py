"""Python helpers for the adversarial-design-review skill.

The skill's judgment lives in its Markdown prompts. This package owns only the
mechanical parts: schemas, a strict payload parser, deterministic convergence
grouping, the gate truth table, the roll-up formatter, the efficacy ledger, and
the run history the dispatch rule reads.
"""
from acf.adr.contract import (
    Claim,
    ClaimVerdict,
    ConvergedFinding,
    DesignReviewRun,
    GateResult,
    ReviewerPayload,
    UnanchoredFinding,
)
from acf.adr.convergence import group_convergence_candidates
from acf.adr.gate import classify_outcome, restated_citation_claims
from acf.adr.history import dispatch, prior_runs
from acf.adr.ledger import (
    GateDecision,
    LedgerAmendment,
    LedgerRow,
    append_amendment,
    append_decision,
    append_row,
)
from acf.adr.host import AdrHostConfig, load_host_config
from acf.adr.parser import parse_reviewer_payload
from acf.adr.rollup import format_rollup

from acf.adr.citations import (
    classify_citation,
    classify_citations,
    count_cited_files,
    resolve_citation,
    unresolved_citations,
)
from acf.adr.run_detail import (
    decision_path,
    render_run_detail,
    run_detail_path,
    write_run_detail,
)

__all__ = [
    "AdrHostConfig",
    "Claim",
    "ClaimVerdict",
    "ConvergedFinding",
    "DesignReviewRun",
    "GateDecision",
    "GateResult",
    "LedgerAmendment",
    "LedgerRow",
    "ReviewerPayload",
    "UnanchoredFinding",
    "append_amendment",
    "append_decision",
    "append_row",
    "classify_citation",
    "classify_citations",
    "classify_outcome",
    "count_cited_files",
    "decision_path",
    "dispatch",
    "format_rollup",
    "group_convergence_candidates",
    "load_host_config",
    "parse_reviewer_payload",
    "prior_runs",
    "render_run_detail",
    "resolve_citation",
    "restated_citation_claims",
    "run_detail_path",
    "unresolved_citations",
    "write_run_detail",
]
