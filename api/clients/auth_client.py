from __future__ import annotations

import allure
import requests

from api.clients.base_client import BaseClient
from config.settings import settings


class AuthenticationError(RuntimeError):
    """Raised when the API does not issue a token for the given credentials."""


class AuthClient(BaseClient):
    def create_token_response(self, username: str, password: str) -> requests.Response:
        return self.post("/auth", json={"username": username, "password": password})

    def get_token(self, username: str | None = None, password: str | None = None) -> str:
        username = username or settings.api_username
        password = password or settings.api_password
        with allure.step(f"Generate auth token for '{username}'"):
            response = self.create_token_response(username, password)
            response.raise_for_status()
            token = response.json().get("token")
            if not token:
                raise AuthenticationError(f"No token issued for '{username}': {response.text}")
            return token
