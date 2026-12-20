from __future__ import annotations

import allure
from playwright.sync_api import Page

from pages.base_page import BasePage
from pages.inventory_page import product_slug


class CartPage(BasePage):
    PATH = "/cart.html"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.items = page.get_by_test_id("inventory-item")
        self.checkout_button = page.get_by_test_id("checkout")
        self.continue_shopping_button = page.get_by_test_id("continue-shopping")

    def ready_locator(self):
        return self.checkout_button

    def line_items(self) -> list[dict]:
        return [
            {
                "name": item.get_by_test_id("inventory-item-name").inner_text(),
                "quantity": int(item.get_by_test_id("item-quantity").inner_text()),
                "price": item.get_by_test_id("inventory-item-price").inner_text(),
            }
            for item in self.items.all()
        ]

    def item_names(self) -> list[str]:
        return self.items.get_by_test_id("inventory-item-name").all_inner_texts()

    def remove(self, name: str):
        with allure.step(f"Remove '{name}' from the cart page"):
            self.by_test_id(f"remove-{product_slug(name)}").click()
        return self

    def continue_shopping(self):
        from pages.inventory_page import InventoryPage

        self.continue_shopping_button.click()
        return InventoryPage(self.page).expect_loaded()

    def checkout(self):
        from pages.checkout_page import CheckoutInfoPage

        with allure.step("Proceed to checkout"):
            self.checkout_button.click()
        return CheckoutInfoPage(self.page).expect_loaded()
