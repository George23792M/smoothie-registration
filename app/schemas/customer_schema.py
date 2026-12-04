"""Pydantic customer registration schemas."""

from datetime import date
from typing import Optional

from pydantic import BaseModel, BeforeValidator, ConfigDict, EmailStr, Field
from typing_extensions import Annotated

from app.schemas.preference_schema import CustomerPreferencesSchema


def sanitize_string(value: object) -> Optional[str]:
    """Normalize required non-empty strings"""
    if value is None:
        return None
    cleaned = sanitize_optional_string(value)
    if not cleaned:
        raise ValueError("Field cannot be empty")
    return cleaned


def sanitize_optional_string(value: object) -> Optional[str]:
    """Normalize optional string input; return None for blank/placeholder/None."""
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError("Input should be a valid string")
    cleaned = value.strip()
    if not cleaned or cleaned.lower() == "string":
        return None
    if len(cleaned) > 100:
        raise ValueError("String should have at most 100 characters")
    return cleaned


CleanStr = Annotated[str, BeforeValidator(sanitize_optional_string)]
OptionalCleanStr = Annotated[Optional[str], BeforeValidator(sanitize_optional_string)]


class CustomerRegistrationSchema(BaseModel):
    """Validated customer registration request."""

    model_config = ConfigDict(extra="forbid")

    first_name: CleanStr = Field(...)
    last_name: CleanStr = Field(...)
    middle_name: OptionalCleanStr = Field(default=None)
    preferred_name: OptionalCleanStr = Field(default=None)
    email: EmailStr = Field(..., max_length=255)
    plan_name: CleanStr = Field(default="Standard Smoothie Plan")
    start_date: Optional[date] = Field(default=None)
    end_date: Optional[date] = Field(default=None)
    preferences: CustomerPreferencesSchema = Field(
        default_factory=CustomerPreferencesSchema
    )


class RegistrationResponseData(BaseModel):
    """Identifiers returned after registration."""

    customer_id: str
    subscription_id: str
    subscription_status: str
    preference_id: str


class ApiResponse(BaseModel):
    """Common API response envelope."""

    status: str
    message: str
    data: Optional[RegistrationResponseData] = None
    errors: Optional[dict] = None
