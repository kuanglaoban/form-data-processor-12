"""Validate cleaned values against field rules.

Validation runs after cleaning and returns a list of human-readable error
messages per field. A record is rejected when it produces at least one error;
otherwise it is kept (warnings may still be attached).
"""

from __future__ import annotations

import re
from datetime import date
from typing import Any

from .models import FieldRule, FieldType, Issue, Record

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_PHONE_RE = re.compile(r"^\+?\d{7,15}$")


def validate_value(value: Any, rule: FieldRule) -> list[str]:
    """Return a list of validation error messages for a single value.

    An empty list means the value is valid.
    """
    if value is None:
        if rule.required:
            return ["value is required"]
        return []

    if rule.type is FieldType.TEXT:
        return _validate_text(str(value), rule)

    if rule.type is FieldType.EMAIL:
        return [] if _EMAIL_RE.match(str(value)) else ["not a valid email address"]

    if rule.type is FieldType.PHONE:
        return [] if _PHONE_RE.match(str(value)) else ["not a valid phone number"]

    if rule.type is FieldType.INTEGER:
        return [] if isinstance(value, int) else ["not a valid integer"]

    if rule.type is FieldType.NUMBER:
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return _validate_range(value, rule)
        return ["not a valid number"]

    if rule.type is FieldType.BOOLEAN:
        return [] if isinstance(value, bool) else ["not a valid boolean (yes/no, true/false)"]

    if rule.type is FieldType.DATE:
        return [] if isinstance(value, date) else [f"not a valid date (expected {rule.date_format})"]

    if rule.type is FieldType.ENUM:
        if str(value) in rule.choices:
            return []
        return [f"must be one of: {', '.join(rule.choices)}"]

    # Custom pattern applies to text-like values as an extra constraint.
    errors: list[str] = []
    if rule.pattern and not re.fullmatch(rule.pattern, str(value)):
        errors.append(f"does not match pattern {rule.pattern!r}")
    return errors


def validate_record(record: Record, index: int, rules: dict[str, FieldRule]) -> list[Issue]:
    """Validate one record and return its issues (empty list if valid)."""
    issues: list[Issue] = []
    for name, rule in rules.items():
        for message in validate_value(record.get(name), rule):
            issues.append(
                Issue(record_index=index, field=name, message=message, error=True)
            )
    return issues


def _validate_text(text: str, rule: FieldRule) -> list[str]:
    errors: list[str] = []
    if rule.min_length is not None and len(text) < rule.min_length:
        errors.append(f"shorter than minimum length {rule.min_length}")
    if rule.max_length is not None and len(text) > rule.max_length:
        errors.append(f"longer than maximum length {rule.max_length}")
    if rule.pattern and not re.fullmatch(rule.pattern, text):
        errors.append(f"does not match pattern {rule.pattern!r}")
    return errors


def _validate_range(value: float, rule: FieldRule) -> list[str]:
    errors: list[str] = []
    if rule.min_value is not None and value < rule.min_value:
        errors.append(f"below minimum value {rule.min_value}")
    if rule.max_value is not None and value > rule.max_value:
        errors.append(f"above maximum value {rule.max_value}")
    return errors
