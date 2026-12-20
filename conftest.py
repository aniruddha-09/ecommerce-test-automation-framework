"""Project-wide hooks shared by the UI and API suites."""

from __future__ import annotations

import json
import platform
import shutil
from pathlib import Path

import pytest

from config.settings import PROJECT_ROOT, settings

ALLURE_CATEGORIES = PROJECT_ROOT / "config" / "allure_categories.json"


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Expose each phase's report on the item (``item.rep_setup`` / ``rep_call``)
    so fixtures can react to failures in teardown, e.g. to take screenshots."""
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)


def pytest_sessionfinish(session):
    """Write Allure environment info and failure categories next to the results."""
    allure_dir = session.config.getoption("allure_report_dir", default=None)
    if not allure_dir or hasattr(session.config, "workerinput"):  # only once, on the xdist controller
        return
    results = Path(allure_dir)
    results.mkdir(parents=True, exist_ok=True)
    env = {
        "UI_BASE_URL": settings.ui_base_url,
        "API_BASE_URL": settings.api_base_url,
        "Python": platform.python_version(),
        "OS": f"{platform.system()} {platform.release()}",
        "Browser": ",".join(session.config.getoption("browser", default=None) or ["chromium"]),
    }
    (results / "environment.properties").write_text(
        "\n".join(f"{k}={v}" for k, v in env.items()) + "\n", encoding="utf-8"
    )
    if ALLURE_CATEGORIES.exists():
        shutil.copy(ALLURE_CATEGORIES, results / "categories.json")


def pytest_configure(config):
    # Fail fast with a clear message if the categories file is malformed.
    if ALLURE_CATEGORIES.exists():
        json.loads(ALLURE_CATEGORIES.read_text(encoding="utf-8"))
