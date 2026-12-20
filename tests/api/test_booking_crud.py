import allure
import pytest

from api.clients import BookingClient
from api.schemas.booking_schemas import BOOKING_IDS_SCHEMA, BOOKING_SCHEMA, CREATE_BOOKING_SCHEMA
from utils.assertions import assert_booking_matches, assert_schema, assert_status
from utils.data_loader import as_params, load_data

BOOKINGS = load_data("api/bookings.json")

pytestmark = [pytest.mark.api, allure.epic("Restful Booker API"), allure.feature("Booking CRUD")]


@allure.story("Health check")
@allure.severity(allure.severity_level.BLOCKER)
@pytest.mark.smoke
def test_api_health_check(booking_client: BookingClient):
    assert_status(booking_client.health_check(), 201)


@allure.story("Create booking (POST)")
@allure.severity(allure.severity_level.BLOCKER)
@pytest.mark.smoke
@pytest.mark.parametrize("case", as_params(BOOKINGS["valid_payloads"]))
def test_create_booking(booking_factory, case):
    """Data-driven POST: the response echoes the payload and matches the schema."""
    created = booking_factory(**case["overrides"])
    response = created["response"]
    assert response.headers["Content-Type"].startswith("application/json")
    body = response.json()
    assert_schema(body, CREATE_BOOKING_SCHEMA)
    assert body["booking"] == created["payload"]


@allure.story("Retrieve booking (GET)")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.smoke
def test_get_booking_by_id(booking_client: BookingClient, booking):
    response = booking_client.get_booking(booking["id"])
    assert_status(response, 200)
    assert_schema(response.json(), BOOKING_SCHEMA)
    assert response.json() == booking["payload"]


@allure.story("Retrieve booking (GET)")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.regression
def test_get_booking_ids_returns_list_containing_new_booking(booking_client: BookingClient, booking):
    response = booking_client.get_booking_ids()
    assert_status(response, 200)
    assert_schema(response.json(), BOOKING_IDS_SCHEMA)
    assert booking["id"] in {b["bookingid"] for b in response.json()}


@allure.story("Retrieve booking (GET)")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.regression
def test_filter_booking_ids_by_name(booking_client: BookingClient, booking):
    payload = booking["payload"]
    response = booking_client.get_booking_ids(firstname=payload["firstname"], lastname=payload["lastname"])
    assert_status(response, 200)
    assert [b["bookingid"] for b in response.json()] == [booking["id"]]


@allure.story("Update booking (PUT)")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.regression
def test_update_booking(booking_client: BookingClient, booking, auth_token):
    """PUT replaces every field; the change is persisted."""
    new_payload = {**BOOKINGS["update_payload"], "bookingdates": {"checkin": "2027-05-01", "checkout": "2027-05-05"}}
    response = booking_client.update_booking(booking["id"], new_payload, token=auth_token)
    assert_status(response, 200)
    assert_schema(response.json(), BOOKING_SCHEMA)
    assert response.json() == new_payload
    assert booking_client.get_booking(booking["id"]).json() == new_payload


@allure.story("Partial update (PATCH)")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.regression
@pytest.mark.parametrize("case", as_params(BOOKINGS["partial_updates"]))
def test_partial_update_booking(booking_client: BookingClient, booking, auth_token, case):
    """PATCH changes only the supplied fields and keeps the rest untouched."""
    response = booking_client.partial_update_booking(booking["id"], case["fields"], token=auth_token)
    assert_status(response, 200)
    expected = {**booking["payload"], **case["fields"]}
    assert response.json() == expected
    assert booking_client.get_booking(booking["id"]).json() == expected


@allure.story("Delete booking (DELETE)")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.regression
def test_delete_booking(booking_client: BookingClient, booking, auth_token):
    """DELETE answers 201 Created (documented quirk) and the booking is gone."""
    response = booking_client.delete_booking(booking["id"], token=auth_token)
    assert_status(response, 201)
    assert_status(booking_client.get_booking(booking["id"]), 404)


@allure.story("Full lifecycle")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.smoke
def test_booking_full_lifecycle(booking_client: BookingClient, booking_factory, auth_token):
    """Create -> read -> update -> patch -> delete -> verify gone, in one flow."""
    created = booking_factory()
    booking_id = created["id"]

    with allure.step("Read"):
        assert booking_client.get_booking(booking_id).json() == created["payload"]
    with allure.step("Update"):
        updated = {**created["payload"], "totalprice": 500}
        assert_status(booking_client.update_booking(booking_id, updated, token=auth_token), 200)
    with allure.step("Patch"):
        patched = booking_client.partial_update_booking(booking_id, {"additionalneeds": "Spa"}, token=auth_token)
        assert_booking_matches(patched.json(), {**updated, "additionalneeds": "Spa"})
    with allure.step("Delete"):
        assert_status(booking_client.delete_booking(booking_id, token=auth_token), 201)
        assert_status(booking_client.get_booking(booking_id), 404)
