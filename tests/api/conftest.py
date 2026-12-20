"""API fixtures: shared clients, a session token and self-cleaning bookings."""

from __future__ import annotations

from collections.abc import Callable, Iterator

import pytest

from api.clients import AuthClient, BookingClient
from utils.booking_factory import build_booking
from utils.logger import get_logger

log = get_logger("api.fixtures")


@pytest.fixture(scope="session")
def auth_client() -> Iterator[AuthClient]:
    client = AuthClient()
    yield client
    client.close()


@pytest.fixture(scope="session")
def booking_client() -> Iterator[BookingClient]:
    client = BookingClient()
    response = client.health_check()
    if response.status_code != 201:
        pytest.skip(f"Restful Booker is unavailable (GET /ping -> {response.status_code})")
    yield client
    client.close()


@pytest.fixture(scope="session")
def auth_token(auth_client: AuthClient) -> str:
    return auth_client.get_token()


@pytest.fixture
def booking_factory(booking_client: BookingClient, auth_token: str) -> Iterator[Callable[..., dict]]:
    """Create bookings on demand; every booking created is deleted after the test.

    Returns ``{"id": int, "payload": dict, "response": Response}``.
    """
    created: list[int] = []

    def _create(**overrides) -> dict:
        payload = build_booking(**overrides)
        response = booking_client.create_booking(payload)
        assert response.status_code == 200, f"Booking setup failed: {response.status_code} {response.text}"
        booking_id = response.json()["bookingid"]
        created.append(booking_id)
        return {"id": booking_id, "payload": payload, "response": response}

    yield _create

    for booking_id in created:
        response = booking_client.delete_booking(booking_id, token=auth_token)
        # 201 = deleted; 405 = already deleted by the test itself.
        if response.status_code not in (201, 405):
            log.warning("Cleanup of booking %s returned %s", booking_id, response.status_code)


@pytest.fixture
def booking(booking_factory) -> dict:
    """A single freshly-created booking, removed after the test."""
    return booking_factory()
