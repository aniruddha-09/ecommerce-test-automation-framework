"""Environment-driven configuration.

Every value can be overridden with an environment variable or a local ``.env``
file (see ``.env.example``). The defaults point at the public demo
applications so the suite runs out of the box; the default credentials are the
publicly documented sandbox credentials of those demo sites, not secrets.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")


def _env(name: str, default: str) -> str:
    value = os.getenv(name)
    return value if value not in (None, "") else default


def _env_float(name: str, default: float) -> float:
    try:
        return float(_env(name, str(default)))
    except ValueError as exc:
        raise ValueError(f"Environment variable {name} must be numeric") from exc


@dataclass(frozen=True)
class Settings:
    # --- UI (SauceDemo) -------------------------------------------------
    ui_base_url: str = field(default_factory=lambda: _env("UI_BASE_URL", "https://www.saucedemo.com").rstrip("/"))
    sauce_password: str = field(default_factory=lambda: _env("SAUCE_PASSWORD", "secret_sauce"))
    ui_timeout_ms: float = field(default_factory=lambda: _env_float("UI_TIMEOUT_MS", 10_000))

    # --- API (Restful Booker) -------------------------------------------
    api_base_url: str = field(
        default_factory=lambda: _env("API_BASE_URL", "https://restful-booker.herokuapp.com").rstrip("/")
    )
    api_username: str = field(default_factory=lambda: _env("BOOKER_USERNAME", "admin"))
    api_password: str = field(default_factory=lambda: _env("BOOKER_PASSWORD", "password123"))
    api_timeout_s: float = field(default_factory=lambda: _env_float("API_TIMEOUT_S", 30))

    # --- Artifacts --------------------------------------------------------
    screenshots_dir: Path = PROJECT_ROOT / "screenshots"
    logs_dir: Path = PROJECT_ROOT / "reports" / "logs"
    log_level: str = field(default_factory=lambda: _env("LOG_LEVEL", "INFO").upper())


settings = Settings()
