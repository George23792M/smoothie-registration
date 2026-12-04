"""HTTP contract tests for registration and allergen routes."""

from unittest.mock import patch

from fastapi.testclient import TestClient

from app.exceptions.custom_exceptions import InvalidAllergenException
from app.exceptions.db_exceptions import TransientDatabaseException
from app.exceptions.service_exceptions import ServiceException
from main import app


client = TestClient(app)


def test_get_active_allergens_returns_ordered_payload() -> None:
    """GET exposes only public ordered active metadata."""
    payload = [{"code": "milk", "display_name": "Milk", "sort_order": 2, "is_active": True}]
    with patch("app.routes.customer_service.get_active_allergens", return_value=payload):
        response = client.get("/api/v1/allergens")
    assert response.status_code == 200
    assert response.json() == payload


def test_get_active_allergens_returns_empty_list() -> None:
    """An empty active set is a successful 200 response."""
    with patch("app.routes.customer_service.get_active_allergens", return_value=[]):
        response = client.get("/api/v1/allergens")
    assert response.status_code == 200
    assert response.json() == []


def test_get_active_allergens_exhaustion_returns_503() -> None:
    """Transient lookup exhaustion is mapped to a generic 503."""
    with patch("app.routes.customer_service.get_active_allergens", side_effect=TransientDatabaseException("database detail")):
        response = client.get("/api/v1/allergens")
    assert response.status_code == 503
    assert response.json() == {"message": "Service temporarily unavailable"}
    assert "database detail" not in response.text


def test_get_active_allergens_unexpected_error_returns_500() -> None:
    """Unexpected lookup failures are hidden behind a generic 500."""
    with patch("app.routes.customer_service.get_active_allergens", side_effect=ServiceException("sensitive detail")):
        response = client.get("/api/v1/allergens")
    assert response.status_code == 500
    assert response.json() == {"message": "An unexpected error occurred"}
    assert "sensitive detail" not in response.text


def test_registration_validation_returns_generic_400() -> None:
    """Invalid registration fields use the project generic validation contract."""
    response = client.post("/api/v1/customers/register", json={
        "first_name": "Ada", "last_name": "Lovelace", "email": "ada@example.com",
        "unexpected": True,
    })
    assert response.status_code == 400


def test_unknown_active_allergen_returns_generic_400() -> None:
    """Unknown or inactive canonical codes use the generic allergen 400 contract."""
    payload = {
        "first_name": "Ada",
        "last_name": "Lovelace",
        "email": "ada@example.com",
        "preferences": {"allergies": ["unknown"]},
    }
    with patch(
        "app.routes.customer_service.register_customer",
        side_effect=InvalidAllergenException(),
    ):
        response = client.post("/api/v1/customers/register", json=payload)
    assert response.status_code == 400
    assert response.json() == {"message": "Invalid allergen selection"}
