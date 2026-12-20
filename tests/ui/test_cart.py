import allure
import pytest
from playwright.sync_api import expect

from pages import InventoryPage
from utils.data_loader import as_params, load_data

PRODUCTS = load_data("ui/products.json")
PRICES = {p["name"]: p["price"] for p in PRODUCTS["catalog"]}

pytestmark = [pytest.mark.ui, allure.epic("SauceDemo UI"), allure.feature("Shopping cart")]


@allure.story("Add to cart")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.smoke
def test_add_single_product_updates_badge_and_button(inventory_page: InventoryPage):
    product = "Sauce Labs Backpack"
    expect(inventory_page.cart_badge).to_be_hidden()
    inventory_page.add_to_cart(product)
    expect(inventory_page.cart_badge).to_have_text("1")
    expect(inventory_page.remove_button(product)).to_be_visible()
    expect(inventory_page.add_button(product)).to_be_hidden()


@allure.story("Add to cart")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.regression
@pytest.mark.parametrize("scenario", as_params(PRODUCTS["cart_scenarios"]))
def test_cart_contains_exactly_the_added_products(inventory_page: InventoryPage, scenario):
    """Data-driven: the cart page lists each added product once with the correct price."""
    inventory_page.add_to_cart(*scenario["products"])
    expect(inventory_page.cart_badge).to_have_text(str(len(scenario["products"])))

    cart = inventory_page.go_to_cart()
    items = cart.line_items()
    assert sorted(i["name"] for i in items) == sorted(scenario["products"])
    for item in items:
        assert item["quantity"] == 1
        assert item["price"] == f"${PRICES[item['name']]}"


@allure.story("Remove from cart")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.regression
def test_remove_product_from_inventory_page(inventory_page: InventoryPage):
    inventory_page.add_to_cart("Sauce Labs Backpack", "Sauce Labs Bike Light")
    expect(inventory_page.cart_badge).to_have_text("2")
    inventory_page.remove_from_cart("Sauce Labs Backpack")
    expect(inventory_page.cart_badge).to_have_text("1")
    inventory_page.remove_from_cart("Sauce Labs Bike Light")
    expect(inventory_page.cart_badge).to_be_hidden()
    expect(inventory_page.add_button("Sauce Labs Backpack")).to_be_visible()


@allure.story("Remove from cart")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.regression
def test_remove_product_from_cart_page(inventory_page: InventoryPage):
    inventory_page.add_to_cart("Sauce Labs Backpack", "Sauce Labs Onesie")
    cart = inventory_page.go_to_cart()
    cart.remove("Sauce Labs Backpack")
    expect(cart.items).to_have_count(1)
    assert cart.item_names() == ["Sauce Labs Onesie"]
    expect(cart.cart_badge).to_have_text("1")


@allure.story("Cart validation")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.regression
def test_cart_persists_when_continuing_shopping(inventory_page: InventoryPage):
    inventory_page.add_to_cart("Sauce Labs Fleece Jacket")
    inventory = inventory_page.go_to_cart().continue_shopping()
    expect(inventory.cart_badge).to_have_text("1")
    expect(inventory.remove_button("Sauce Labs Fleece Jacket")).to_be_visible()


@allure.story("Cart validation")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.regression
def test_cart_persists_after_page_reload(inventory_page: InventoryPage):
    inventory_page.add_to_cart("Sauce Labs Bolt T-Shirt")
    inventory_page.page.reload()
    expect(inventory_page.cart_badge).to_have_text("1")
    assert inventory_page.go_to_cart().item_names() == ["Sauce Labs Bolt T-Shirt"]


@allure.story("Cart validation")
@allure.severity(allure.severity_level.MINOR)
@pytest.mark.regression
def test_empty_cart_shows_no_items(inventory_page: InventoryPage):
    cart = inventory_page.go_to_cart()
    expect(cart.items).to_have_count(0)
    expect(cart.cart_badge).to_be_hidden()
