"""Load a processing configuration from a JSON file.

A config declares which fields exist and how each should be cleaned and
validated. See ``examples/config.json`` for a full annotated example.
"""

from __future__ import annotations

import json
from pathlib import Path

from .models import Config


def load_config(path: str | Path) -> Config:
    """Load a config from a JSON file."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")

    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)

    if not isinstance(data, dict):
        raise ValueError("Config must be a JSON object with a 'fields' list")
    return Config.from_dict(data)
