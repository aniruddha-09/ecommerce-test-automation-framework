import allure
import pytest
from playwright.sync_api import expect

from pages import InventoryPage, LoginPage
from utils.data_loader import as_params, load_data

USERS = "ui/users.json"

pytestmark = [pytest.mark.ui, allure.epic("SauceDemo UI"), allure.feature("Authentication")]


@allure.story("Successful login")
@allure.severity(allure.severity_level.BLOCKER)
@pytest.mark.smoke
def test_standard_user_can_log_in(login_page: LoginPage, standard_user):
    """A valid user lands on the product catalogue after logging in."""
    inventory = login_page.login_successfully(standard_user["username"], standard_user["password"])
    expect(inventory.title).to_have_text("Products")
    expect(inventory.items.first).to_be_visible()


@allure.story("Successful login")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.regression
@pytest.mark.parametrize("user", as_params(load_data(USERS, "valid_logins")))
def test_all_accepted_users_can_log_in(login_page: LoginPage, user):
    """Every non-locked demo account is accepted (data-driven from users.json)."""
    inventory = login_page.login_successfully(user["username"], user["password"])
    expect(inventory.title).to_have_text("Products")


@allure.story("Invalid credentials")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.negative
@pytest.mark.parametrize("case", as_params(load_data(USERS, "invalid_logins")))
def test_login_rejected_with_invalid_credentials(login_page: LoginPage, case):
    """Invalid or missing credentials show the matching error and keep the user on the login page."""
    login_page.login(case["username"], case["password"])
    login_page.expect_error(case["error"])
    expect(login_page.login_button).to_be_visible()
    expect(login_page.page).not_to_have_url(InventoryPage(login_page.page).url)


@allure.story("Locked-out user")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.negative
def test_locked_out_user_cannot_log_in(login_page: LoginPage):
    """The locked-out account receives a specific lock-out message."""
    user = load_data(USERS, "locked_out_user")
    login_page.login(user["username"], user["password"])
    login_page.expect_error(user["error"])


@allure.story("Invalid credentials")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.negative
def test_login_error_can_be_dismissed(login_page: LoginPage):
    login_page.login("", "")
    login_page.expect_error("Username is required")
    login_page.by_test_id("error-button").click()
    expect(login_page.error_message).to_be_hidden()


@allure.story("Logout")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.smoke
def test_user_can_log_out(inventory_page: InventoryPage):
    """Logging out returns to the login form."""
    login_page = inventory_page.logout()
    login_page.expect_loaded()
    expect(login_page.username_input).to_be_empty()


@allure.story("Access control")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.negative
def test_protected_page_requires_login_after_logout(inventory_page: InventoryPage):
    """After logout the inventory URL is no longer accessible."""
    login_page = inventory_page.logout()
    inventory_page.open()
    login_page.expect_error("You can only access '/inventory.html' when you are logged in.")


@allure.story("Access control")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.negative
def test_inventory_requires_authentication(page):
    """Deep-linking to the inventory without a session is rejected."""
    InventoryPage(page).open()
    LoginPage(page).expect_error("You can only access '/inventory.html' when you are logged in.")
