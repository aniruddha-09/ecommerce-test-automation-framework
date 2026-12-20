from __future__ import annotations

import allure
from playwright.sync_api import Locator, Page

from pages.base_page import BasePage


def product_slug(name: str) -> str:
    """'Sauce Labs Bolt T-Shirt' -> 'sauce-labs-bolt-t-shirt' (SauceDemo's data-test id scheme)."""
    return name.lower().replace(" ", "-")


class InventoryPage(BasePage):
    PATH = "/inventory.html"

    SORT_OPTIONS = {
        "name_asc": "az",
        "name_desc": "za",
        "price_asc": "lohi",
        "price_desc": "hilo",
    }

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.items = page.get_by_test_id("inventory-item")
        self.item_names = page.get_by_test_id("inventory-item-name")
        self.item_prices = page.get_by_test_id("inventory-item-price")
        self.sort_select = page.get_by_test_id("product-sort-container")

    def ready_locator(self):
        return self.sort_select

    def product_names(self) -> list[str]:
        self.items.first.wait_for()
        return self.item_names.all_inner_texts()

    def product_prices(self) -> list[float]:
        self.items.first.wait_for()
        return [float(p.replace("$", "")) for p in self.item_prices.all_inner_texts()]

    def products(self) -> list[dict]:
        """Name, description and price of every product card."""
        self.items.first.wait_for()
        return [
            {
                "name": item.get_by_test_id("inventory-item-name").inner_text(),
                "description": item.get_by_test_id("inventory-item-desc").inner_text(),
                "price": item.get_by_test_id("inventory-item-price").inner_text(),
                "has_image": item.locator("img").count() == 1,
            }
            for item in self.items.all()
        ]

    def sort_by(self, option: str):
        value = self.SORT_OPTIONS[option]
        with allure.step(f"Sort products by '{option}'"):
            self.sort_select.select_option(value)
        return self

    def add_button(self, name: str) -> Locator:
        return self.by_test_id(f"add-to-cart-{product_slug(name)}")

    def remove_button(self, name: str) -> Locator:
        return self.by_test_id(f"remove-{product_slug(name)}")

    def add_to_cart(self, *names: str):
        for name in names:
            with allure.step(f"Add '{name}' to the cart"):
                self.add_button(name).click()
        return self

    def open_product(self, name: str) -> ProductDetailsPage:
        with allure.step(f"Open details of '{name}'"):
            self.item_names.filter(has_text=name).click()
        return ProductDetailsPage(self.page).expect_loaded()

    def remove_from_cart(self, *names: str):
        for name in names:
            with allure.step(f"Remove '{name}' from the cart"):
                self.remove_button(name).click()
        return self


class ProductDetailsPage(BasePage):
    PATH = "/inventory-item.html"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.name = page.get_by_test_id("inventory-item-name")
        self.description = page.get_by_test_id("inventory-item-desc")
        self.price = page.get_by_test_id("inventory-item-price")
        self.back_button = page.get_by_test_id("back-to-products")

    def ready_locator(self):
        return self.back_button

    def back_to_products(self) -> InventoryPage:
        self.back_button.click()
        return InventoryPage(self.page).expect_loaded()
