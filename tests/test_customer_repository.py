"""Tests for customer repository lookup and persistence contracts."""

from unittest.mock import MagicMock

from app.models import Allergen
from app.repositories import CustomerRepository


def test_active_allergen_lookup_is_active_only_and_ordered() -> None:
    """The repository applies active and ordering SQL clauses."""
    session = MagicMock()
    session.scalars.return_value.all.return_value = []
    result = CustomerRepository().get_active_allergens(session)
    statement = session.scalars.call_args.args[0]
    assert result == []
    assert "WHERE" in str(statement)
    assert "ORDER BY" in str(statement)


def test_code_lookup_uses_bound_parameters_and_is_active() -> None:
    """Submitted allergy codes are passed to SQLAlchemy, not interpolated."""
    session = MagicMock()
    session.scalars.return_value.all.return_value = []
    CustomerRepository().get_allergens_by_codes(session, ["milk", "soy"])
    statement = session.scalars.call_args.args[0]
    assert "allergens.code" in str(statement)
    assert "allergens.is_active" in str(statement)


def test_calorie_target_persists_min_and_max_columns() -> None:
    """Nested calorie bounds map to both preference columns."""
    data = {"preferences": {"calorie_target": {"min": 200, "max": 700}}}
    extracted = CustomerRepository._extract_customer_preferences(data)
    assert extracted["min_calories"] == 200
    assert extracted["max_calories"] == 700


def test_save_customer_attaches_unique_allergen_orm_objects() -> None:
    """A preference receives server-validated allergen rows for join persistence."""
    allergen = Allergen(code="milk", display_name="Milk", sort_order=3, is_active=True)
    data = {
        "email": "join@example.com", "first_name": "Jo", "last_name": "Smith",
        "preferences": {"calorie_target": {"min": 150, "max": 500}},
        "_allergens": [allergen],
    }
    session = MagicMock()
    CustomerRepository().save_customer(session, data)
    customer = session.add.call_args.args[0]
    preference = customer.preferences[0]
    assert preference.allergens == [allergen]
    assert preference.min_calories == 150
    assert preference.max_calories == 500


def test_repository_legacy_booleans_do_not_create_join_rows() -> None:
    """Legacy preference booleans remain columns and cannot add join membership."""
    data = {
        "email": "legacy@example.com",
        "first_name": "Jo",
        "last_name": "Smith",
        "preferences": {
            "nut_free": True,
            "gluten_free": True,
            "dairy_free": True,
            "soy_free": True,
        },
        "_allergens": [],
    }
    session = MagicMock()
    CustomerRepository().save_customer(session, data)
    customer = session.add.call_args.args[0]
    preference = customer.preferences[0]
    assert preference.allergens == []
