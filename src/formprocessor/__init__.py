"""formprocessor — clean, validate, deduplicate and export form data.

Public API (also available as a library)::

    from formprocessor.config import load_config
    from formprocessor.loader import load_records
    from formprocessor.pipeline import run
"""

from .models import Config, FieldRule, FieldType, ProcessingResult, Record, Report

__all__ = [
    "Config",
    "FieldRule",
    "FieldType",
    "ProcessingResult",
    "Record",
    "Report",
]

__version__ = "1.0.0"
