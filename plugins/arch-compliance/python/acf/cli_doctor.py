"""CLI: read-only check of a host's ACF setup for drift, coverage, and redundancy."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from acf.doctor import run_checks
from acf.exceptions import AcfInputError, UnknownDetectorError
from acf.repo import resolve_repo


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="acf-doctor", description="Report drift in this host's ACF setup (read-only)."
    )
    parser.add_argument("--repo", type=Path, default=None, help="Host repository root.")
    args = parser.parse_args(argv)
    try:
        findings = run_checks(resolve_repo(args.repo))
    except (AcfInputError, UnknownDetectorError, OSError) as exc:
        print(f"acf: {exc}", file=sys.stderr)
        return 1
    for line in findings:
        print(line)
    return 1 if any(line.startswith("ERROR") for line in findings) else 0


if __name__ == "__main__":
    raise SystemExit(main())
