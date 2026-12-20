"""Page objects for the three checkout steps."""

from __future__ import annotations

import re

import allure
from playwright.sync_api import Page, expect

from pages.base_page import BasePage


def _money(text: str) -> float:
    match = re.search(r"\$([\d.]+)", text)
    if not match:
        raise ValueError(f"No monetary amount found in {text!r}")
    return float(match.group(1))


class CheckoutInfoPage(BasePage):
    """Step one: customer information."""

    PATH = "/checkout-step-one.html"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.first_name = page.get_by_test_id("firstName")
        self.last_name = page.get_by_test_id("lastName")
        self.postal_code = page.get_by_test_id("postalCode")
        self.continue_button = page.get_by_test_id("continue")
        self.cancel_button = page.get_by_test_id("cancel")
        self.error_message = page.get_by_test_id("error")

    def ready_locator(self):
        return self.continue_button

    def fill_information(self, first_name: str, last_name: str, postal_code: str):
        with allure.step(f"Fill customer info: '{first_name}' '{last_name}' '{postal_code}'"):
            self.first_name.fill(first_name)
            self.last_name.fill(last_name)
            self.postal_code.fill(postal_code)
            self.continue_button.click()
        return self

    def continue_to_overview(self, first_name: str, last_name: str, postal_code: str):
        self.fill_information(first_name, last_name, postal_code)
        return CheckoutOverviewPage(self.page).expect_loaded()

    def expect_error(self, text: str):
        expect(self.error_message).to_be_visible()
        expect(self.error_message).to_contain_text(text)
        return self


class CheckoutOverviewPage(BasePage):
    """Step two: order summary."""

    PATH = "/checkout-step-two.html"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.items = page.get_by_test_id("inventory-item")
        self.subtotal_label = page.get_by_test_id("subtotal-label")
        self.tax_label = page.get_by_test_id("tax-label")
        self.total_label = page.get_by_test_id("total-label")
        self.finish_button = page.get_by_test_id("finish")

    def ready_locator(self):
        return self.finish_button

    def item_names(self) -> list[str]:
        return self.items.get_by_test_id("inventory-item-name").all_inner_texts()

    def item_prices(self) -> list[float]:
        return [_money(p) for p in self.items.get_by_test_id("inventory-item-price").all_inner_texts()]

    def subtotal(self) -> float:
        return _money(self.subtotal_label.inner_text())

    def tax(self) -> float:
        return _money(self.tax_label.inner_text())

    def total(self) -> float:
        return _money(self.total_label.inner_text())

    def finish(self):
        with allure.step("Finish the order"):
            self.finish_button.click()
        return CheckoutCompletePage(self.page).expect_loaded()


class CheckoutCompletePage(BasePage):
    """Step three: confirmation."""

    PATH = "/checkout-complete.html"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.complete_header = page.get_by_test_id("complete-header")
        self.complete_text = page.get_by_test_id("complete-text")
        self.back_home_button = page.get_by_test_id("back-to-products")

    def ready_locator(self):
        return self.complete_header

    def back_home(self):
        from pages.inventory_page import InventoryPage

        self.back_home_button.click()
        return InventoryPage(self.page).expect_loaded()
