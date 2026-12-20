"""Reusable assertion helpers with readable failure messages."""

from __future__ import annotations

from typing import Any

import allure
import jsonschema
import requests


def assert_status(response: requests.Response, expected: int) -> None:
    assert response.status_code == expected, (
        f"Expected HTTP {expected} but got {response.status_code} for "
        f"{response.request.method} {response.url}\nBody: {response.text[:500]}"
    )


def assert_schema(instance: Any, schema: dict) -> None:
    with allure.step("Validate response against JSON schema"):
        try:
            jsonschema.validate(instance=instance, schema=schema)
        except jsonschema.ValidationError as exc:
            raise AssertionError(f"Schema validation failed at {list(exc.absolute_path)}: {exc.message}") from None


def assert_booking_matches(actual: dict, expected: dict) -> None:
    """Every field present in ``expected`` must equal the value in ``actual``."""
    mismatches = {k: (actual.get(k), v) for k, v in expected.items() if actual.get(k) != v}
    assert not mismatches, f"Booking fields differ (actual, expected): {mismatches}"
