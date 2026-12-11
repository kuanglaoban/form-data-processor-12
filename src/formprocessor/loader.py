"""Read form submissions from CSV, JSON or Excel files.

CSV and JSON are handled with the standard library so the tool has zero
hard dependencies. Excel (``.xlsx``) works only when the optional ``openpyxl``
package is installed; a clear error is raised otherwise.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from .models import Record


def load_records(path: str | Path) -> list[Record]:
    """Load records from a file, dispatching on the file extension."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {path}")

    suffix = path.suffix.lower()
    if suffix == ".csv":
        return _load_csv(path)
    if suffix == ".json":
        return _load_json(path)
    if suffix in (".xlsx", ".xls"):
        return _load_excel(path)
    raise ValueError(f"Unsupported file type: {suffix} (use .csv, .json or .xlsx)")


def _load_csv(path: Path) -> list[Record]:
    records: list[Record] = []
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            # DictReader yields None keys if a header cell is empty; skip those.
            records.append({k: v for k, v in row.items() if k})
    return records


def _load_json(path: Path) -> list[Record]:
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, list):
        raise ValueError("JSON input must be a top-level list of objects")
    for item in data:
        if not isinstance(item, dict):
            raise ValueError("JSON input must be a list of objects")
    return data


def _load_excel(path: Path) -> list[Record]:
    try:
        from openpyxl import load_workbook
    except ImportError as exc:  # pragma: no cover - depends on optional dep
        raise ImportError(
            "Reading .xlsx files requires the optional 'openpyxl' package. "
            "Install it with: pip install formprocessor[excel]"
        ) from exc

    workbook = load_workbook(path, read_only=True, data_only=True)
    sheet = workbook.active
    rows = sheet.iter_rows(values_only=True)

    header = next(rows, None)
    if header is None:
        return []

    names = [str(cell) if cell is not None else "" for cell in header]
    records: list[Record] = []
    for row in rows:
        record = {name: value for name, value in zip(names, row) if name}
        if any(value is not None and str(value).strip() != "" for value in record.values()):
            records.append(record)
    return records


def records_to_jsonable(records: list[Record]) -> list[dict[str, Any]]:
    """Convert records to JSON-serialisable objects (dates/bools become str)."""
    result: list[dict[str, Any]] = []
    for record in records:
        out: dict[str, Any] = {}
        for key, value in record.items():
            if isinstance(value, bool):
                out[key] = "yes" if value else "no"
            elif value is None:
                out[key] = ""
            else:
                out[key] = str(value)
        result.append(out)
    return result
