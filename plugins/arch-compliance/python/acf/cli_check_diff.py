"""CLI: diff-scoped architecture compliance check."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Mapping
from pathlib import Path

from acf.approval import require_approval
from acf.detectors import load_gate_registry
from acf.detectors.build_artifacts import (
    BUILD_ARTIFACT_DETECTOR_ID,
    build_artifact_args,
    scan_build_artifact_paths,
)
from acf.detectors.derived_documents import DERIVED_DOCUMENTS_DETECTOR_ID, check_documents
from acf.detectors.facade_sinks import (
    FACADE_SINK_DETECTOR_ID,
    facade_sink_args,
    scan_facade_sinks,
)
from acf.detectors.fail_loud_ratchet import FAIL_LOUD_RATCHET_DETECTOR_ID, scan_ratchet
from acf.detectors.fsm_guard import FSM_GUARD_DETECTOR_ID, fsm_guard_args, scan_fsm_writes
from acf.detectors.host import scan_host_ast_file, scan_host_guards
from acf.detectors.python_pack import scan_python_file
from acf.detectors.typescript_bridge import scan_typescript_file
from acf.diff import DiffMode, added_lines, changed_files
from acf.enforcement import apply_registry, make_line_lookup
from acf.engine import python_added_lines, source_lines, universal_newlines
from acf.exceptions import AcfInputError, DetectorPackError, GitError, UnknownDetectorError
from acf.finding import Finding, Severity
from acf.repo import MANDATES_REL, RATCHET_BASELINE_REL, RepoTree, resolve_repo
from acf.registry import (
    DIFF_CALL_SITES,
    TIER1_SUFFIX_LANGUAGES,
    MandateRegistry,
    unrun_llm_notice,
    unrun_llm_rows,
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="acf-check-diff")
    parser.add_argument(
        "--mode",
        choices=("staged", "worktree"),
        default="staged",
        help="Git diff scope (default: staged)",
    )
    parser.add_argument(
        "--base",
        default=None,
        help=(
            "Diff against merge-base of <ref> and HEAD (git three-dot). "
            "Overrides --mode; use in CI, e.g. --base origin/main"
        ),
    )
    parser.add_argument(
        "--repo",
        type=Path,
        default=None,
        help="Repository root (default: cwd)",
    )
    parser.add_argument(
        "--mandates",
        type=Path,
        default=None,
        help="Path to mandates.yml (default: <repo>/config/architecture/mandates.yml)",
    )
    parser.add_argument(
        "--call-site",
        required=True,
        choices=sorted(DIFF_CALL_SITES),
        help="Call site this run enforces; only rows declaring it gate",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit findings as JSON",
    )
    parser.add_argument(
        "--trusted-checkout",
        action="store_true",
        help=(
            "Run host detectors without a local approval. "
            "For CI checkouts, where the workflow file is the opt-in."
        ),
    )
    args = parser.parse_args(argv)

    repo: Path = resolve_repo(args.repo)
    mode: DiffMode = args.mode  # type: ignore[assignment]
    mandates_path: Path = (
        args.mandates.resolve() if args.mandates is not None else repo / MANDATES_REL
    )

    sites = frozenset({args.call_site})
    try:
        registry = load_gate_registry(repo, mandates_path)
        for row, site in unrun_llm_rows(registry, sites):
            print(unrun_llm_notice(row, site), file=sys.stderr)
        if not (
            registry.active(sites, detection="ast") or registry.active(sites, detection="guard")
        ):
            raise AcfInputError(
                f"call site {args.call_site!r} selects no active ast or guard mandate; "
                "refusing to report a clean run"
            )
        # NOT_NEEDED selects no host row at these call sites, so the empty map is never indexed.
        digests = None if args.trusted_checkout else require_approval(repo, registry, sites).digests
        raw_findings, file_lines = _scan_changed(
            repo, mode, args.base, registry, sites, digests=digests
        )
    except (GitError, AcfInputError, UnknownDetectorError, DetectorPackError) as exc:
        print(f"acf: {exc}", file=sys.stderr)
        return 1

    findings = apply_registry(
        raw_findings, registry, make_line_lookup(file_lines), call_sites=sites
    )

    if args.json:
        print(json.dumps([f.model_dump(mode="json") for f in findings], indent=2))
    else:
        _print_human(findings)

    if any(f.severity == Severity.BLOCK for f in findings):
        return 1
    return 0


def _scan_changed(
    repo: Path,
    mode: DiffMode,
    base: str | None,
    registry: MandateRegistry,
    sites: frozenset[str],
    *,
    digests: Mapping[str, str] | None,
) -> tuple[list[Finding], dict[str, list[str]]]:
    findings: list[Finding] = []
    file_lines: dict[str, list[str]] = {}
    changed = changed_files(repo, mode, base=base)
    tree = RepoTree(repo)
    in_repo: list[str] = []

    facade_specs = registry.active(sites, detector=FACADE_SINK_DETECTOR_ID)
    fsm_specs = registry.active(sites, detector=FSM_GUARD_DETECTOR_ID)

    for rel in changed:
        path = Path(rel)
        suffix = path.suffix.lower()
        abs_path = tree.file(rel)
        if abs_path is None:
            continue
        git_lines = added_lines(repo, rel, mode, base=base)
        lines = None if git_lines is None else frozenset(git_lines)
        posix = path.as_posix()
        in_repo.append(posix)

        lang = TIER1_SUFFIX_LANGUAGES.get(suffix)
        if lang == "python":
            raw = abs_path.read_bytes().decode("utf-8")
            text = universal_newlines(raw)
            file_lines[posix] = source_lines(raw, python=True)
            if lines is not None:
                lines = python_added_lines(raw, lines)
            findings.extend(scan_python_file(text, posix, added_lines=lines))
            for mandate in facade_specs:
                params = mandate.params or {}
                findings.extend(
                    scan_facade_sinks(
                        text,
                        posix,
                        lines,
                        **facade_sink_args(params),
                    )
                )
            for mandate in fsm_specs:
                params = mandate.params or {}
                findings.extend(
                    scan_fsm_writes(
                        text,
                        posix,
                        lines,
                        **fsm_guard_args(params),
                    )
                )
            findings.extend(
                scan_host_ast_file(
                    repo,
                    text,
                    posix,
                    lines,
                    registry,
                    language="python",
                    call_sites=sites,
                    digests=digests,
                )
            )
        elif lang == "typescript":
            raw = abs_path.read_bytes().decode("utf-8")
            text = universal_newlines(raw)
            file_lines[posix] = source_lines(raw, python=False)
            findings.extend(
                f.model_copy(update={"path": posix})
                for f in scan_typescript_file(abs_path, added_lines=lines)
            )
            findings.extend(
                scan_host_ast_file(
                    repo,
                    text,
                    posix,
                    lines,
                    registry,
                    language="typescript",
                    call_sites=sites,
                    digests=digests,
                )
            )

    for mandate in registry.active(sites, detector=BUILD_ARTIFACT_DETECTOR_ID):
        params = mandate.params or {}
        findings.extend(scan_build_artifact_paths(changed, **build_artifact_args(params)))

    for mandate in registry.active(sites, detector=FAIL_LOUD_RATCHET_DETECTOR_ID):
        params = mandate.params or {}
        baseline = params.get("baseline", RATCHET_BASELINE_REL.as_posix())
        findings.extend(
            scan_ratchet(
                repo,
                baseline_path=str(baseline),
                roots=list(params["roots"]) if params.get("roots") else None,
                exclude_globs=(
                    list(params["exclude_globs"])
                    if params.get("exclude_globs")
                    else None
                ),
            )
        )

    for mandate in registry.active(sites, detector=DERIVED_DOCUMENTS_DETECTOR_ID):
        findings.extend(check_documents(repo, mandate.params))

    findings.extend(
        scan_host_guards(repo, in_repo, registry, file_lines, call_sites=sites, digests=digests)
    )
    return findings, file_lines


def _print_human(findings: list[Finding]) -> None:
    if not findings:
        print("No findings.")
        return
    for f in findings:
        print(f"{f.severity.value} {f.mandate_id} {f.path}:{f.line} {f.message}")


if __name__ == "__main__":
    sys.exit(main())
