import re

import allure
import pytest
from playwright.sync_api import expect

from pages import InventoryPage
from utils.data_loader import load_data

CATALOG = load_data("ui/products.json", "catalog")

pytestmark = [pytest.mark.ui, allure.epic("SauceDemo UI"), allure.feature("Product catalogue")]


@allure.story("Product listing")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.smoke
def test_inventory_lists_expected_products(inventory_page: InventoryPage):
    """The catalogue shows exactly the expected products, each with description, price and image."""
    products = inventory_page.products()
    assert {p["name"] for p in products} == {p["name"] for p in CATALOG}
    for product in products:
        assert product["description"].strip(), f"{product['name']} has no description"
        assert product["price"].startswith("$"), f"{product['name']} price is malformed: {product['price']}"
        assert product["has_image"], f"{product['name']} has no image"


@allure.story("Product listing")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.regression
def test_inventory_prices_match_catalogue(inventory_page: InventoryPage):
    expected = {p["name"]: p["price"] for p in CATALOG}
    actual = dict(zip(inventory_page.product_names(), inventory_page.product_prices(), strict=True))
    assert actual == expected


@allure.story("Product listing")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.regression
def test_product_details_page_shows_selected_product(inventory_page: InventoryPage):
    """Clicking a product name opens its detail page with matching data."""
    product = CATALOG[0]
    details = inventory_page.open_product(product["name"])
    expect(details.page).to_have_url(re.compile(r"/inventory-item\.html\?id=\d+$"))
    expect(details.name).to_have_text(product["name"])
    expect(details.price).to_have_text(f"${product['price']}")
    expect(details.description).not_to_be_empty()
    details.back_to_products()


@allure.story("Sorting")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.regression
@pytest.mark.parametrize(
    ("option", "key", "reverse"),
    [
        pytest.param("name_asc", "name", False, id="name_a_to_z"),
        pytest.param("name_desc", "name", True, id="name_z_to_a"),
        pytest.param("price_asc", "price", False, id="price_low_to_high"),
        pytest.param("price_desc", "price", True, id="price_high_to_low"),
    ],
)
def test_products_can_be_sorted(inventory_page: InventoryPage, option, key, reverse):
    """Each sort option orders the visible products correctly."""
    inventory_page.sort_by(option)
    actual = inventory_page.product_names() if key == "name" else inventory_page.product_prices()
    assert actual == sorted(actual, reverse=reverse), f"Products not sorted by {option}: {actual}"
    assert len(actual) == len(CATALOG)
