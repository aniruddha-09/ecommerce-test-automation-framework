from __future__ import annotations

import allure
from playwright.sync_api import Page, expect

from pages.base_page import BasePage


class LoginPage(BasePage):
    PATH = "/"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.username_input = page.get_by_test_id("username")
        self.password_input = page.get_by_test_id("password")
        self.login_button = page.get_by_test_id("login-button")
        self.error_message = page.get_by_test_id("error")

    def expect_loaded(self):
        expect(self.login_button).to_be_visible()
        return self

    def login(self, username: str, password: str) -> None:
        with allure.step(f"Log in as '{username}'"):
            self.log.info("Logging in as %r", username)
            self.username_input.fill(username)
            self.password_input.fill(password)
            self.login_button.click()

    def login_successfully(self, username: str, password: str):
        from pages.inventory_page import InventoryPage

        self.login(username, password)
        return InventoryPage(self.page).expect_loaded()

    def expect_error(self, text: str):
        expect(self.error_message).to_be_visible()
        expect(self.error_message).to_contain_text(text)
        return self
