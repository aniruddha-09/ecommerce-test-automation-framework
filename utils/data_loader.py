"""Load JSON test data and resolve ``${PLACEHOLDER}`` values from settings.

Keeping credentials out of the data files means the JSON can be committed
safely while real values come from the environment.
"""

from __future__ import annotations

import json
from functools import cache
from pathlib import Path
from string import Template
from typing import Any

import pytest

from config.settings import PROJECT_ROOT, settings

DATA_DIR = PROJECT_ROOT / "data"

_PLACEHOLDERS = {
    "SAUCE_PASSWORD": settings.sauce_password,
    "BOOKER_USERNAME": settings.api_username,
    "BOOKER_PASSWORD": settings.api_password,
}


def _resolve(value: Any) -> Any:
    if isinstance(value, str):
        return Template(value).safe_substitute(_PLACEHOLDERS)
    if isinstance(value, list):
        return [_resolve(v) for v in value]
    if isinstance(value, dict):
        return {k: _resolve(v) for k, v in value.items()}
    return value


@cache
def _read(relative_path: str) -> Any:
    path = DATA_DIR / relative_path
    try:
        with Path(path).open(encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"Test data file not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in test data file {path}: {exc}") from exc


def load_data(relative_path: str, key: str | None = None) -> Any:
    """Return the (placeholder-resolved) content of a JSON file under ``data/``."""
    data = _read(relative_path)
    if key is not None:
        try:
            data = data[key]
        except KeyError as exc:
            raise KeyError(f"Key '{key}' not found in {relative_path}") from exc
    return _resolve(data)


def as_params(cases: list[dict[str, Any]]) -> list[Any]:
    """Turn a list of ``{"id": ..., ...}`` dicts into ``pytest.param`` objects."""
    return [pytest.param(case, id=case["id"]) for case in cases]
