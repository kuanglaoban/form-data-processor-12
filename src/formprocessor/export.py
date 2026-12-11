"""Write cleaned records and issues to disk as CSV and JSON."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Iterable

from .loader import records_to_jsonable
from .models import Issue, Record


def export_records(records: list[Record], path: str | Path) -> None:
    """Write records to a CSV or JSON file (chosen by extension)."""
    path = Path(path)
    if not records:
        _write_empty(path)
        return

    suffix = path.suffix.lower()
    if suffix == ".csv":
        _write_csv(records, path)
    elif suffix == ".json":
        _write_json(records, path)
    else:
        raise ValueError(f"Unsupported output type: {suffix} (use .csv or .json)")


def export_issues(issues: Iterable[Issue], path: str | Path) -> None:
    """Write validation issues to a CSV file for follow-up."""
    path = Path(path)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["record_index", "field", "message", "severity"])
        for issue in issues:
            severity = "error" if issue.error else "warning"
            writer.writerow(
                [issue.record_index, issue.field or "", issue.message, severity]
            )


def _write_csv(records: list[Record], path: Path) -> None:
    # Preserve the union of all field names so every column is present even if
    # some records omit it.
    fieldnames: list[str] = []
    for record in records:
        for key in record:
            if key not in fieldnames:
                fieldnames.append(key)

    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)


def _write_json(records: list[Record], path: Path) -> None:
    with path.open("w", encoding="utf-8") as handle:
        json.dump(records_to_jsonable(records), handle, ensure_ascii=False, indent=2)


def _write_empty(path: Path) -> None:
    if path.suffix.lower() == ".csv":
        path.write_text("", encoding="utf-8")
    else:
        path.write_text("[]", encoding="utf-8")
