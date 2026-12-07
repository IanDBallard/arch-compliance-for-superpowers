"""CLI: read-only check of a host's ACF setup for drift, coverage, and redundancy."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from acf.doctor import render_json, render_markdown, run_checks, run_doctor
from acf.exceptions import AcfInputError, UnknownDetectorError
from acf.repo import resolve_repo


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="acf-doctor",
        description="Report drift, coverage adequacy, and gate redundancy in this host's ACF setup (read-only).",
    )
    parser.add_argument("--repo", type=Path, default=None, help="Host repository root.")
    parser.add_argument(
        "--coverage",
        action="store_true",
        help="Run coverage adequacy and gate redundancy checks and print a structured report.",
    )
    parser.add_argument(
        "--format",
        choices=("markdown", "json"),
        default=None,
        help="Output format when --coverage is set (default: markdown).",
    )
    args = parser.parse_args(argv)
    if args.format is not None and not args.coverage:
        parser.error("--format requires --coverage")
    try:
        repo = resolve_repo(args.repo)
        if args.coverage:
            report = run_doctor(repo)
            out = render_json(report) if args.format == "json" else render_markdown(report)
            print(out)
            return 1 if report.has_errors else 0
        findings = run_checks(repo)
    except (AcfInputError, UnknownDetectorError, OSError) as exc:
        print(f"acf: {exc}", file=sys.stderr)
        return 1
    for line in findings:
        print(line)
    return 1 if any(line.startswith("ERROR") for line in findings) else 0


if __name__ == "__main__":
    raise SystemExit(main())
