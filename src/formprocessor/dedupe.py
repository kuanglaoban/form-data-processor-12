"""Remove duplicate submissions keyed on one or more fields.

The deduplication key is declared in config via ``"dedupe_key": true`` on a
field (commonly the email address). When several records share the same key,
the first one wins and the rest are dropped. Keys are compared after cleaning,
so ``"jane@x.com"`` and ``" JANE@X.COM "`` are treated as the same submission.
"""

from __future__ import annotations

from .models import Record


def deduplicate(records: list[Record], keys: list[str]) -> tuple[list[Record], int]:
    """Return ``(unique_records, number_of_duplicates_removed)``.

    ``records`` are assumed to be already cleaned so that key values compare
    consistently.
    """
    if not keys:
        return list(records), 0

    seen: set[tuple[str, ...]] = set()
    unique: list[Record] = []
    removed = 0

    for record in records:
        key = tuple(_stringify(record.get(k)) for k in keys)
        if key in seen:
            removed += 1
            continue
        seen.add(key)
        unique.append(record)

    return unique, removed


def _stringify(value: object) -> str:
    """Normalise a value for use in a dedupe key."""
    if value is None:
        return ""
    if isinstance(value, bool):
        return "1" if value else "0"
    return str(value).strip().lower()
