"""Builds booking payloads: unique by default, overridable per test."""

from __future__ import annotations

import copy
import uuid
from datetime import date, timedelta
from typing import Any

from utils.data_loader import load_data


def build_booking(**overrides: Any) -> dict[str, Any]:
    """Return a valid booking payload based on ``data/api/bookings.json``.

    The last name carries a unique suffix so tests never collide on the shared
    public sandbox. Nested ``bookingdates`` keys can be overridden individually.
    """
    payload = copy.deepcopy(load_data("api/bookings.json", "default_booking"))
    payload["lastname"] = f"{payload['lastname']}-{uuid.uuid4().hex[:8]}"
    start = date.today() + timedelta(days=30)
    payload["bookingdates"] = {
        "checkin": start.isoformat(),
        "checkout": (start + timedelta(days=3)).isoformat(),
    }
    dates = overrides.pop("bookingdates", None)
    payload.update(overrides)
    if dates:
        payload["bookingdates"].update(dates)
    return payload
