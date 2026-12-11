"""Command-line interface for the form processor."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .config import load_config
from .export import export_issues, export_records
from .loader import load_records
from .pipeline import run


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="formprocessor",
        description=(
            "Clean, validate, deduplicate and export form submission data "
            "from CSV, JSON or Excel files."
        ),
    )
    parser.add_argument("input", help="Path to the submissions file (.csv, .json, .xlsx)")
    parser.add_argument(
        "-c",
        "--config",
        required=True,
        help="Path to the JSON config describing fields and rules",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="clean.csv",
        help="Output file for cleaned records (default: clean.csv)",
    )
    parser.add_argument(
        "--errors",
        default=None,
        help="Optional CSV file to write validation errors to",
    )
    parser.add_argument(
        "--report",
        default=None,
        help="Optional JSON file to write the summary report to",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Suppress the human-readable summary on stdout",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        config = load_config(args.config)
        records = load_records(args.input)
    except (FileNotFoundError, ValueError, ImportError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    result = run(records, config)

    try:
        export_records(result.records, args.output)
        if args.errors:
            export_issues(result.report.issues, args.errors)
        if args.report:
            Path(args.report).write_text(
                json.dumps(result.report.to_dict(), indent=2), encoding="utf-8"
            )
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    if not args.quiet:
        _print_summary(result.report, args.output)

    return 0


def _print_summary(report, output_path: str) -> None:
    print(f"Input records:      {report.total}")
    print(f"Kept (valid):       {report.kept}")
    print(f"Rejected (invalid): {report.rejected}")
    print(f"Duplicates removed: {report.duplicates_removed}")
    if report.warnings:
        print(f"Warnings:           {report.warnings}")
    print(f"Cleaned data ->     {output_path}")


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
