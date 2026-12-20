"""Central logging configuration shared by pages, API clients and fixtures."""

from __future__ import annotations

import logging

from config.settings import settings

_FORMAT = "%(asctime)s | %(levelname)-7s | %(name)s | %(message)s"
_configured = False


def _configure_root() -> None:
    global _configured
    if _configured:
        return
    settings.logs_dir.mkdir(parents=True, exist_ok=True)
    root = logging.getLogger("framework")
    root.setLevel(settings.log_level)
    file_handler = logging.FileHandler(settings.logs_dir / "test_run.log", encoding="utf-8")
    file_handler.setFormatter(logging.Formatter(_FORMAT))
    root.addHandler(file_handler)
    # Console output is handled by pytest's live logging (log_cli in pytest.ini),
    # which also captures these records per test for the failure report.
    _configured = True


def get_logger(name: str) -> logging.Logger:
    _configure_root()
    return logging.getLogger(f"framework.{name}")
