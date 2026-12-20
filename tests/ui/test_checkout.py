import re

import allure
import pytest
from playwright.sync_api import expect

from pages import CheckoutInfoPage, InventoryPage
from utils.data_loader import as_params, load_data

CHECKOUT = load_data("ui/checkout.json")
PRODUCTS = load_data("ui/products.json")
PRICES = {p["name"]: p["price"] for p in PRODUCTS["catalog"]}
CUSTOMER = CHECKOUT["valid_customer"]

pytestmark = [pytest.mark.ui, allure.epic("SauceDemo UI"), allure.feature("Checkout")]


@pytest.fixture
def checkout_info(inventory_page: InventoryPage) -> CheckoutInfoPage:
    """Checkout step one with a single product in the cart."""
    inventory_page.add_to_cart("Sauce Labs Backpack")
    return inventory_page.go_to_cart().checkout()


@allure.story("Order completion")
@allure.severity(allure.severity_level.BLOCKER)
@pytest.mark.smoke
def test_complete_purchase_end_to_end(inventory_page: InventoryPage):
    """Login -> add products -> cart -> checkout -> overview -> confirmation."""
    products = ["Sauce Labs Backpack", "Sauce Labs Bolt T-Shirt"]
    inventory_page.add_to_cart(*products)

    overview = (
        inventory_page.go_to_cart()
        .checkout()
        .continue_to_overview(CUSTOMER["first_name"], CUSTOMER["last_name"], CUSTOMER["postal_code"])
    )
    assert sorted(overview.item_names()) == sorted(products)

    complete = overview.finish()
    expect(complete.complete_header).to_have_text(CHECKOUT["confirmation"]["header"])
    expect(complete.complete_text).to_contain_text(CHECKOUT["confirmation"]["text"])
    expect(complete.cart_badge).to_be_hidden()

    inventory = complete.back_home()
    expect(inventory.title).to_have_text("Products")


@allure.story("Price calculation")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.regression
@pytest.mark.parametrize("scenario", as_params(PRODUCTS["cart_scenarios"]))
def test_checkout_overview_totals_are_correct(inventory_page: InventoryPage, scenario):
    """Subtotal equals the item prices, tax is 8% and total = subtotal + tax."""
    inventory_page.add_to_cart(*scenario["products"])
    overview = (
        inventory_page.go_to_cart()
        .checkout()
        .continue_to_overview(CUSTOMER["first_name"], CUSTOMER["last_name"], CUSTOMER["postal_code"])
    )
    expected_subtotal = round(sum(PRICES[p] for p in scenario["products"]), 2)
    expected_tax = round(expected_subtotal * PRODUCTS["tax_rate"], 2)

    assert overview.subtotal() == pytest.approx(expected_subtotal)
    assert overview.tax() == pytest.approx(expected_tax, abs=0.01)
    assert overview.total() == pytest.approx(overview.subtotal() + overview.tax(), abs=0.01)


@allure.story("Checkout field validation")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.negative
@pytest.mark.parametrize("customer", as_params(CHECKOUT["invalid_customers"]))
def test_checkout_requires_customer_information(checkout_info: CheckoutInfoPage, customer):
    """Missing mandatory fields block checkout with a field-specific error."""
    checkout_info.fill_information(customer["first_name"], customer["last_name"], customer["postal_code"])
    checkout_info.expect_error(customer["error"])
    checkout_info.expect_loaded()


@allure.story("Checkout navigation")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.regression
def test_cancel_checkout_returns_to_cart_with_items(checkout_info: CheckoutInfoPage):
    checkout_info.cancel_button.click()
    expect(checkout_info.page).to_have_url(re.compile(r"/cart\.html$"))
    expect(checkout_info.cart_badge).to_have_text("1")
