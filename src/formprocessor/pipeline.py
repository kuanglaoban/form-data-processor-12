"""Orchestrate the full processing pipeline.

The pipeline is deliberately a single pure function that threads the config
through each stage (clean -> validate -> dedupe) so it can be unit-tested
without touching the filesystem, and reused from the CLI, tests or a library.
"""

from __future__ import annotations

from .clean import clean_record
from .dedupe import deduplicate
from .models import Config, Issue, ProcessingResult, Record, Report
from .validate import validate_record


def run(records: list[Record], config: Config) -> ProcessingResult:
    """Process a list of raw records and return clean records plus a report.

    Steps:
        1. Clean every record's declared fields.
        2. Validate; split records into valid and rejected.
        3. Deduplicate the valid records on the configured key.
    """
    rules = config.rules_by_name()
    dedupe_keys = config.dedupe_keys()

    valid: list[Record] = []
    issues: list[Issue] = []

    for index, raw in enumerate(records):
        cleaned = clean_record(raw, rules)
        record_issues = validate_record(cleaned, index, rules)

        if any(issue.error for issue in record_issues):
            issues.extend(record_issues)
            continue

        issues.extend(i for i in record_issues if not i.error)
        valid.append(cleaned)

    unique, removed = deduplicate(valid, dedupe_keys)

    report = Report(
        total=len(records),
        kept=len(unique),
        rejected=len(records) - len(valid),
        duplicates_removed=removed,
        warnings=sum(1 for i in issues if not i.error),
        issues=issues,
    )

    return ProcessingResult(records=unique, report=report)
