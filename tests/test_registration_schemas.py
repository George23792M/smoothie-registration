"""Tests for V004 registration schema validation."""

import pytest
from pydantic import ValidationError

from app.schemas.customer_schema import CustomerRegistrationSchema


def valid_registration() -> dict:
    """Return a minimal valid registration payload."""
    return {"first_name": "Ada", "last_name": "Lovelace", "email": "ada@example.com"}


@pytest.mark.parametrize("field", ["first_name", "last_name", "email"])
def test_registration_requires_names_and_email(field: str) -> None:
    """Missing required personal fields are rejected."""
    payload = valid_registration()
    payload.pop(field)
    with pytest.raises(ValidationError):
        CustomerRegistrationSchema.model_validate(payload)


@pytest.mark.parametrize("field", ["first_name", "last_name"])
def test_registration_rejects_blank_names(field: str) -> None:
    """Blank names are rejected."""
    payload = valid_registration()
    payload[field] = "   "
    with pytest.raises(ValidationError):
        CustomerRegistrationSchema.model_validate(payload)


def test_registration_rejects_extra_fields() -> None:
    """Unknown fields cannot enable mass assignment."""
    payload = valid_registration()
    payload["is_admin"] = True
    with pytest.raises(ValidationError):
        CustomerRegistrationSchema.model_validate(payload)


@pytest.mark.parametrize("minimum,maximum", [(99, 500), (500, 3001), (500, 400)])
def test_calorie_target_bounds_and_order_are_validated(minimum: int, maximum: int) -> None:
    """Calorie targets stay in range and ordered."""
    payload = valid_registration()
    payload["preferences"] = {"calorie_target": {"min": minimum, "max": maximum}}
    with pytest.raises(ValidationError):
        CustomerRegistrationSchema.model_validate(payload)


def test_calorie_aliases_must_agree() -> None:
    """Nested and legacy maxima cannot conflict."""
    payload = valid_registration()
    payload["preferences"] = {"calorie_target": {"min": 200, "max": 500}, "max_calories": 600}
    with pytest.raises(ValidationError):
        CustomerRegistrationSchema.model_validate(payload)


def test_legacy_calorie_alias_is_preserved_when_it_agrees() -> None:
    """A matching legacy maximum remains accepted."""
    payload = valid_registration()
    payload["preferences"] = {"calorie_target": {"min": 200, "max": 500}, "max_calories": 500}
    result = CustomerRegistrationSchema.model_validate(payload)
    assert result.preferences.max_calories == 500


def test_duplicate_and_mixed_case_allergies_are_normalized() -> None:
    """Allergy codes are trimmed, lowercased, and de-duplicated."""
    payload = valid_registration()
    payload["preferences"] = {"allergies": [" Peanut ", "peanut", " MILK ", ""]}
    result = CustomerRegistrationSchema.model_validate(payload)
    assert result.preferences.allergies == ["peanut", "milk"]


def test_legacy_nut_flag_does_not_add_allergy_label() -> None:
    """A deprecated boolean is retained but cannot add an allergy code."""
    payload = valid_registration()
    payload["preferences"] = {"nut_free": True}
    result = CustomerRegistrationSchema.model_validate(payload)
    assert result.preferences.allergies == []
