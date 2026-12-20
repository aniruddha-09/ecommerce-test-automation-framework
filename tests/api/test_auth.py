import allure
import pytest

from api.clients import AuthClient, BookingClient
from api.schemas.booking_schemas import BAD_CREDENTIALS_SCHEMA, TOKEN_SCHEMA
from utils.assertions import assert_schema, assert_status
from utils.data_loader import as_params, load_data

AUTH = load_data("api/auth.json")

pytestmark = [pytest.mark.api, allure.epic("Restful Booker API"), allure.feature("Authentication")]


@allure.story("Token generation")
@allure.severity(allure.severity_level.BLOCKER)
@pytest.mark.smoke
def test_token_is_generated_for_valid_credentials(auth_client: AuthClient):
    creds = AUTH["valid_credentials"]
    response = auth_client.create_token_response(creds["username"], creds["password"])
    assert_status(response, 200)
    assert response.headers["Content-Type"].startswith("application/json")
    assert_schema(response.json(), TOKEN_SCHEMA)


@allure.story("Token generation")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.regression
def test_each_token_request_returns_a_new_token(auth_client: AuthClient):
    assert auth_client.get_token() != auth_client.get_token()


@allure.story("Invalid authentication")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.negative
@pytest.mark.parametrize("creds", as_params(AUTH["invalid_credentials"]))
def test_no_token_for_invalid_credentials(auth_client: AuthClient, creds):
    """The API answers 200 with a 'Bad credentials' reason (documented behaviour) and no token."""
    response = auth_client.create_token_response(creds["username"], creds["password"])
    assert_status(response, 200)
    body = response.json()
    assert "token" not in body
    assert_schema(body, BAD_CREDENTIALS_SCHEMA)


@allure.story("Invalid authentication")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.negative
@pytest.mark.parametrize("token", as_params(AUTH["invalid_tokens"]))
def test_update_rejected_with_invalid_token(booking_client: BookingClient, booking, token):
    response = booking_client.update_booking(booking["id"], booking["payload"], token=token["token"])
    assert_status(response, 403)


@allure.story("Invalid authentication")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.negative
def test_delete_rejected_with_invalid_token_and_booking_survives(booking_client: BookingClient, booking):
    response = booking_client.delete_booking(booking["id"], token="invalid-token")
    assert_status(response, 403)
    assert_status(booking_client.get_booking(booking["id"]), 200)


@allure.story("Basic authentication")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.regression
def test_basic_auth_is_accepted_for_updates(booking_client: BookingClient, booking):
    creds = AUTH["valid_credentials"]
    payload = {**booking["payload"], "firstname": "BasicAuth"}
    response = booking_client.update_booking(booking["id"], payload, auth=(creds["username"], creds["password"]))
    assert_status(response, 200)
    assert response.json()["firstname"] == "BasicAuth"


@allure.story("Basic authentication")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.negative
def test_basic_auth_with_wrong_password_is_rejected(booking_client: BookingClient, booking):
    response = booking_client.update_booking(booking["id"], booking["payload"], auth=("admin", "wrong"))
    assert_status(response, 403)
