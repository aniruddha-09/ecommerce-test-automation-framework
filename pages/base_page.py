"""Base page with behaviour shared by every SauceDemo page object."""

from __future__ import annotations

import re

import allure
from playwright.sync_api import Locator, Page, expect

from config.settings import settings
from utils.logger import get_logger


class BasePage:
    """Common helpers. Sub-classes define ``PATH`` and their own locators."""

    PATH = "/"

    def __init__(self, page: Page) -> None:
        self.page = page
        self.log = get_logger(type(self).__name__)
        self.title = page.get_by_test_id("title")
        self.cart_link = page.get_by_test_id("shopping-cart-link")
        self.cart_badge = page.get_by_test_id("shopping-cart-badge")
        self.menu_button = page.get_by_role("button", name="Open Menu")
        self.logout_link = page.get_by_test_id("logout-sidebar-link")
        self.reset_app_link = page.get_by_test_id("reset-sidebar-link")

    @property
    def url(self) -> str:
        return f"{settings.ui_base_url}{self.PATH}"

    def open(self):
        with allure.step(f"Open {type(self).__name__} ({self.url})"):
            self.log.info("Navigating to %s", self.url)
            self.page.goto(self.url)
        return self

    def ready_locator(self) -> Locator | None:
        """An element unique to this page. SauceDemo is a single-page app whose URL
        changes before the new view renders (and several views reuse the same
        ``data-test`` ids), so waiting for the URL alone is not enough."""
        return None

    def expect_loaded(self):
        """Assert the browser is on this page and it has rendered (auto-waiting, no sleeps)."""
        expect(self.page).to_have_url(re.compile(re.escape(self.PATH) + r"(\?.*)?$"))
        ready = self.ready_locator()
        if ready is not None:
            expect(ready).to_be_visible()
        return self

    def by_test_id(self, test_id: str) -> Locator:
        return self.page.get_by_test_id(test_id)

    # --- Header / burger menu (present on every authenticated page) -------
    def cart_count(self) -> int:
        """Number shown on the cart badge; 0 when the badge is absent."""
        return int(self.cart_badge.inner_text()) if self.cart_badge.is_visible() else 0

    def go_to_cart(self):
        from pages.cart_page import CartPage  # local import avoids a cycle

        with allure.step("Open the shopping cart"):
            self.cart_link.click()
        return CartPage(self.page).expect_loaded()

    def logout(self):
        from pages.login_page import LoginPage

        with allure.step("Log out via the side menu"):
            self.menu_button.click()
            self.logout_link.click()
        return LoginPage(self.page)
