"""Normalise raw form values into a consistent, comparable shape.

Cleaning happens *before* validation so that a value like ``"  JANE DOE  "``
or ``"123-456-7890"`` can be normalised once and validated in its clean form.
Every function is pure: it never mutates the input record.
"""

from __future__ import annotations

import re
from datetime import datetime
from typing import Any

from .models import FieldType, FieldRule, Record

_WHITESPACE = re.compile(r"\s+")

# Recognised spellings for boolean values, mapped to canonical True/False.
_TRUE_WORDS = {"true", "t", "yes", "y", "1", "on"}
_FALSE_WORDS = {"false", "f", "no", "n", "0", "off"}


def clean_value(value: Any, rule: FieldRule) -> Any:
    """Normalise a single value according to ``rule``.

    ``None`` is returned untouched; callers decide how empty values are
    handled (typically by the validator's ``required`` check).
    """
    if value is None:
        return None

    text = str(value).strip()
    if text == "":
        return None

    if rule.type is FieldType.TEXT:
        return _WHITESPACE.sub(" ", text)

    if rule.type is FieldType.EMAIL:
        return _WHITESPACE.sub(" ", text).lower()

    if rule.type is FieldType.PHONE:
        # Keep a leading '+' for international numbers, otherwise keep digits.
        digits = re.sub(r"[^\d]", "", text)
        return "+" + digits if text.lstrip().startswith("+") else digits

    if rule.type is FieldType.INTEGER:
        return _parse_integer(text)

    if rule.type is FieldType.NUMBER:
        return _parse_number(text)

    if rule.type is FieldType.BOOLEAN:
        lowered = text.lower()
        if lowered in _TRUE_WORDS:
            return True
        if lowered in _FALSE_WORDS:
            return False
        return text  # leave unknown spellings for the validator to flag

    if rule.type is FieldType.DATE:
        return _parse_date(text, rule.date_format)

    if rule.type is FieldType.ENUM:
        # Match case-insensitively and normalise to the canonical spelling.
        for choice in rule.choices:
            if choice.lower() == text.lower():
                return choice
        return text

    return text


def clean_record(record: Record, rules: dict[str, FieldRule]) -> Record:
    """Return a new record with every known field cleaned.

    Unknown fields (present in the source but not declared in config) are kept
    as-is so no data is silently dropped.
    """
    cleaned: Record = {}
    for key, value in record.items():
        rule = rules.get(key)
        cleaned[key] = clean_value(value, rule) if rule else value
    return cleaned


def _parse_integer(text: str) -> Any:
    """Return an int, or the original text if it is not a clean integer."""
    candidate = text.replace(",", "").replace(" ", "")
    try:
        return int(candidate)
    except ValueError:
        return text


def _parse_number(text: str) -> Any:
    """Return a float, or the original text if it is not a clean number."""
    candidate = text.replace(",", "").replace(" ", "")
    try:
        return float(candidate)
    except ValueError:
        return text


def _parse_date(text: str, fmt: str) -> Any:
    """Return a ``datetime.date``, or the original text on failure."""
    try:
        return datetime.strptime(text, fmt).date()
    except ValueError:
        return text
