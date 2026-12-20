from __future__ import annotations

from typing import Any

import allure
import requests

from api.clients.base_client import BaseClient


class BookingClient(BaseClient):
    """Client for the /booking resource.

    Write operations accept an optional ``token``; it is sent as the ``token``
    cookie the API expects. ``auth`` may be passed instead for Basic auth.
    """

    @staticmethod
    def _auth_headers(token: str | None) -> dict[str, str]:
        return {"Cookie": f"token={token}"} if token else {}

    def get_booking_ids(self, **filters: Any) -> requests.Response:
        with allure.step(f"GET booking ids {filters or ''}"):
            return self.get("/booking", params=filters or None)

    def get_booking(self, booking_id: int | str) -> requests.Response:
        with allure.step(f"GET booking {booking_id}"):
            return self.get(f"/booking/{booking_id}")

    def create_booking(self, payload: dict[str, Any] | str) -> requests.Response:
        with allure.step("POST create booking"):
            if isinstance(payload, str):  # raw body for malformed-JSON tests
                return self.post("/booking", data=payload)
            return self.post("/booking", json=payload)

    def update_booking(
        self, booking_id: int | str, payload: dict[str, Any], token: str | None = None, **kwargs: Any
    ) -> requests.Response:
        with allure.step(f"PUT update booking {booking_id}"):
            return self.put(f"/booking/{booking_id}", json=payload, headers=self._auth_headers(token), **kwargs)

    def partial_update_booking(
        self, booking_id: int | str, payload: dict[str, Any], token: str | None = None, **kwargs: Any
    ) -> requests.Response:
        with allure.step(f"PATCH booking {booking_id}"):
            return self.patch(f"/booking/{booking_id}", json=payload, headers=self._auth_headers(token), **kwargs)

    def delete_booking(self, booking_id: int | str, token: str | None = None, **kwargs: Any) -> requests.Response:
        with allure.step(f"DELETE booking {booking_id}"):
            return self.delete(f"/booking/{booking_id}", headers=self._auth_headers(token), **kwargs)

    def health_check(self) -> requests.Response:
        return self.get("/ping")
