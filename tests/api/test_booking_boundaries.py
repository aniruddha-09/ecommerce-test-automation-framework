import allure
import pytest

from api.clients import BookingClient
from utils.data_loader import as_params, load_data

BOOKINGS = load_data("api/bookings.json")

pytestmark = [
    pytest.mark.api,
    pytest.mark.boundary,
    allure.epic("Restful Booker API"),
    allure.feature("Boundary values"),
]


@allure.story("Total price boundaries")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.parametrize("case", as_params(BOOKINGS["totalprice_boundaries"]))
def test_totalprice_boundary_values_are_stored(booking_client: BookingClient, booking_factory, case):
    created = booking_factory(totalprice=case["value"])
    assert booking_client.get_booking(created["id"]).json()["totalprice"] == case["value"]


@allure.story("Name length boundaries")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.parametrize("case", as_params(BOOKINGS["name_length_boundaries"]))
def test_firstname_length_boundaries(booking_client: BookingClient, booking_factory, case):
    name = "A" * case["length"]
    created = booking_factory(firstname=name)
    stored = booking_client.get_booking(created["id"]).json()["firstname"]
    assert stored == name
    assert len(stored) == case["length"]


@allure.story("Date boundaries")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.parametrize(
    ("checkin", "checkout"),
    [
        pytest.param("2027-03-10", "2027-03-10", id="same_day_checkin_checkout"),
        pytest.param("2028-02-28", "2028-02-29", id="leap_day_checkout"),
        pytest.param("2027-12-31", "2028-01-01", id="year_rollover"),
    ],
)
def test_booking_date_boundaries(booking_client: BookingClient, booking_factory, checkin, checkout):
    created = booking_factory(bookingdates={"checkin": checkin, "checkout": checkout})
    dates = booking_client.get_booking(created["id"]).json()["bookingdates"]
    assert dates == {"checkin": checkin, "checkout": checkout}


@allure.story("Total price boundaries")
@allure.severity(allure.severity_level.MINOR)
def test_decimal_totalprice_is_truncated_to_integer(booking_client: BookingClient, booking_factory):
    """totalprice is an integer field: decimals are not preserved."""
    created = booking_factory(totalprice=99.99)
    stored = booking_client.get_booking(created["id"]).json()["totalprice"]
    assert isinstance(stored, int)
