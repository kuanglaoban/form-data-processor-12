"""Core data models used across the form processor.

This module keeps the shared vocabulary of the project in one place so that
every other module (loader, cleaner, validator, exporter, CLI) imports the
same definitions instead of re-inventing them.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any

# A single submitted record is just a mapping of field name -> raw value.
# Keeping it as a plain dict makes the loader and exporter trivial and keeps
# the pipeline free of an unnecessary wrapper class.
Record = dict[str, Any]


class FieldType(str, Enum):
    """The kinds of data a field can hold.

    Inheriting from ``str`` lets us write ``FieldType("email") == "email"``
    and keeps config files (which store strings) interchangeable with code.
    """

    TEXT = "text"
    EMAIL = "email"
    PHONE = "phone"
    INTEGER = "integer"
    NUMBER = "number"
    BOOLEAN = "boolean"
    DATE = "date"
    ENUM = "enum"


@dataclass(frozen=True)
class FieldRule:
    """Cleaning and validation rules for a single form field.

    ``frozen=True`` makes rules hashable and safe to pass around between the
    cleaner, validator and exporter without accidental mutation.
    """

    name: str
    type: FieldType = FieldType.TEXT
    required: bool = False
    choices: tuple[str, ...] = ()
    pattern: str | None = None
    min_length: int | None = None
    max_length: int | None = None
    min_value: float | None = None
    max_value: float | None = None
    date_format: str = "%Y-%m-%d"
    dedupe_key: bool = False

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "FieldRule":
        """Build a rule from a JSON/YAML config entry.

        Unknown keys are ignored so config files can carry extra metadata
        (labels, help text, ...) without breaking parsing.
        """
        known = {
            "name",
            "type",
            "required",
            "choices",
            "pattern",
            "min_length",
            "max_length",
            "min_value",
            "max_value",
            "date_format",
            "dedupe_key",
        }
        kwargs: dict[str, Any] = {k: v for k, v in data.items() if k in known}

        if "type" in kwargs:
            try:
                kwargs["type"] = FieldType(kwargs["type"])
            except ValueError as exc:
                raise ValueError(f"Unknown field type {kwargs['type']!r}") from exc

        if "choices" in kwargs:
            kwargs["choices"] = tuple(str(c) for c in kwargs["choices"])

        return cls(**kwargs)


@dataclass
class Config:
    """The complete processing configuration: a list of field rules."""

    fields: list[FieldRule] = field(default_factory=list)

    def rules_by_name(self) -> dict[str, FieldRule]:
        """Return ``{field_name: FieldRule}`` for fast lookups."""
        return {rule.name: rule for rule in self.fields}

    def dedupe_keys(self) -> list[str]:
        """Return the names of fields that form the deduplication key."""
        return [rule.name for rule in self.fields if rule.dedupe_key]

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Config":
        raw_fields = data.get("fields", [])
        if not isinstance(raw_fields, list):
            raise ValueError("Config key 'fields' must be a list")
        return cls(fields=[FieldRule.from_dict(f) for f in raw_fields])


@dataclass
class Issue:
    """A single problem found in a record.

    ``error`` is True for hard validation failures (the record is rejected);
    ``False`` marks a soft warning (the record is kept but flagged).
    """

    record_index: int
    field: str | None
    message: str
    error: bool = True


@dataclass
class Report:
    """Aggregated outcome of a processing run, ready for display/export."""

    total: int = 0
    kept: int = 0
    rejected: int = 0
    duplicates_removed: int = 0
    warnings: int = 0
    issues: list[Issue] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "total_records": self.total,
            "kept_records": self.kept,
            "rejected_records": self.rejected,
            "duplicates_removed": self.duplicates_removed,
            "warnings": self.warnings,
        }


@dataclass
class ProcessingResult:
    """The full result of a run: clean records plus a summary report."""

    records: list[Record]
    report: Report
