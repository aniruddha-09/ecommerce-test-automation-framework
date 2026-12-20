"""UI fixtures built on top of pytest-playwright's ``page`` fixture."""

from __future__ import annotations

import re
from datetime import datetime

import allure
import pytest
from playwright.sync_api import Page, expect

from config.settings import settings
from pages import InventoryPage, LoginPage
from utils.data_loader import load_data
from utils.logger import get_logger

log = get_logger("ui.fixtures")


# Third-party telemetry SauceDemo loads; irrelevant to the app under test and
# a source of noise/latency (and blocked on locked-down CI networks).
BLOCKED_THIRD_PARTY = re.compile(r"https://([\w-]+\.)*backtrace\.io/")


@pytest.fixture(scope="session", autouse=True)
def _configure_playwright(playwright):
    """SauceDemo exposes stable ``data-test`` attributes; make ``get_by_test_id`` use them,
    and give web-first assertions the same timeout as actions."""
    playwright.selectors.set_test_id_attribute("data-test")
    expect.set_options(timeout=settings.ui_timeout_ms)


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {**browser_context_args, "viewport": {"width": 1366, "height": 768}}


@pytest.fixture
def context(context):
    context.set_default_timeout(settings.ui_timeout_ms)
    context.route(BLOCKED_THIRD_PARTY, lambda route: route.abort())
    return context


def _capture_failure_artifacts(item, page: Page) -> None:
    settings.screenshots_dir.mkdir(parents=True, exist_ok=True)
    safe_name = re.sub(r"[^\w.-]+", "_", item.nodeid)[-150:]
    path = settings.screenshots_dir / f"{safe_name}_{datetime.now():%Y%m%d_%H%M%S}.png"
    try:
        page.screenshot(path=str(path), full_page=True)
        allure.attach.file(str(path), name="Screenshot on failure", attachment_type=allure.attachment_type.PNG)
        allure.attach(page.url, name="Page URL at failure", attachment_type=allure.attachment_type.URI_LIST)
        log.warning("Test failed - screenshot saved to %s", path)
    except Exception as exc:  # never mask the original failure
        log.error("Could not capture failure screenshot: %s", exc)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """On a failed UI test, screenshot the page while it is still open and attach
    it to the test body in Allure (and save it under ``screenshots/``)."""
    outcome = yield
    report = outcome.get_result()
    page = item.funcargs.get("page") if hasattr(item, "funcargs") else None
    if report.failed and report.when in ("setup", "call") and page is not None and not page.is_closed():
        _capture_failure_artifacts(item, page)


@pytest.fixture
def login_page(page: Page) -> LoginPage:
    return LoginPage(page).open().expect_loaded()


@pytest.fixture
def standard_user() -> dict:
    return load_data("ui/users.json", "standard_user")


@pytest.fixture
def inventory_page(login_page: LoginPage, standard_user: dict) -> InventoryPage:
    """A fresh browser context logged in as ``standard_user`` (empty cart)."""
    return login_page.login_successfully(standard_user["username"], standard_user["password"])
