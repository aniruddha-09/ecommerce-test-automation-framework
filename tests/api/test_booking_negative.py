import allure
import pytest

from api.clients import BookingClient
from utils.assertions import assert_status
from utils.booking_factory import build_booking
from utils.data_loader import as_params, load_data

BOOKINGS = load_data("api/bookings.json")
NON_EXISTENT_ID = 999_999_999

pytestmark = [
    pytest.mark.api,
    pytest.mark.negative,
    allure.epic("Restful Booker API"),
    allure.feature("Negative scenarios"),
]


@allure.story("Unknown resources")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.parametrize("booking_id", [NON_EXISTENT_ID, 0, -1, "abc"], ids=["huge", "zero", "negative", "non_numeric"])
def test_get_unknown_booking_returns_404(booking_client: BookingClient, booking_id):
    response = booking_client.get_booking(booking_id)
    assert_status(response, 404)
    assert response.text == "Not Found"


@allure.story("Unknown resources")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.parametrize("method", ["update_booking", "partial_update_booking"])
def test_modify_unknown_booking_is_rejected(booking_client: BookingClient, auth_token, method):
    """Restful Booker answers 405 for writes to a booking that does not exist."""
    response = getattr(booking_client, method)(NON_EXISTENT_ID, build_booking(), token=auth_token)
    assert_status(response, 405)


@allure.story("Unknown resources")
@allure.severity(allure.severity_level.NORMAL)
def test_delete_unknown_booking_is_rejected(booking_client: BookingClient, auth_token):
    assert_status(booking_client.delete_booking(NON_EXISTENT_ID, token=auth_token), 405)


@allure.story("Missing authentication")
@allure.severity(allure.severity_level.CRITICAL)
def test_update_without_token_is_forbidden(booking_client: BookingClient, booking):
    response = booking_client.update_booking(booking["id"], {**booking["payload"], "firstname": "Hacker"})
    assert_status(response, 403)
    assert booking_client.get_booking(booking["id"]).json()["firstname"] == booking["payload"]["firstname"]


@allure.story("Missing authentication")
@allure.severity(allure.severity_level.CRITICAL)
def test_patch_without_token_is_forbidden(booking_client: BookingClient, booking):
    assert_status(booking_client.partial_update_booking(booking["id"], {"firstname": "Hacker"}), 403)


@allure.story("Missing authentication")
@allure.severity(allure.severity_level.CRITICAL)
def test_delete_without_token_is_forbidden(booking_client: BookingClient, booking):
    assert_status(booking_client.delete_booking(booking["id"]), 403)
    assert_status(booking_client.get_booking(booking["id"]), 200)


@allure.story("Invalid payloads")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.parametrize("case", as_params(BOOKINGS["missing_required_fields"]))
def test_create_booking_without_required_field_fails(booking_client: BookingClient, case):
    """The API does not validate input: a missing field surfaces as 500, never as a created booking."""
    payload = build_booking()
    payload.pop(case["remove"])
    response = booking_client.create_booking(payload)
    assert_status(response, 500)


@allure.story("Invalid payloads")
@allure.severity(allure.severity_level.NORMAL)
def test_create_booking_with_malformed_json_returns_400(booking_client: BookingClient):
    response = booking_client.create_booking('{"firstname": "Broken", ')
    assert_status(response, 400)


@allure.story("Invalid payloads")
@allure.severity(allure.severity_level.NORMAL)
def test_create_booking_with_empty_body_fails(booking_client: BookingClient):
    assert_status(booking_client.create_booking({}), 500)
