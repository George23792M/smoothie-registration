"""Pydantic preference and allergen lookup schemas."""

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

class CalorieTargetSchema(BaseModel):
    """Validated minimum and maximum calorie target."""

    model_config = ConfigDict(extra="forbid")

    min: int = Field(..., ge=100, le=3000)
    max: int = Field(..., ge=100, le=3000)

    @model_validator(mode="after")
    def validate_bounds(self) -> "CalorieTargetSchema":
        """Ensure the lower bound does not exceed the upper bound."""
        if self.min > self.max:
            raise ValueError("min calories must not exceed max calories")
        return self


class AllergenResponseSchema(BaseModel):
    """Public active-allergen lookup fields."""

    model_config = ConfigDict(from_attributes=True)

    code: str
    display_name: str
    sort_order: int
    is_active: bool


class CustomerPreferencesSchema(BaseModel):
    """Validated customer preference request fields."""

    model_config = ConfigDict(extra="forbid")

    profile_name: str = Field(default="Default Profile", max_length=100)
    days: int = Field(default=7, ge=1, le=30)
    calorie_target: CalorieTargetSchema | None = Field(default=None)
    max_calories: int | None = Field(
        default=None, ge=100, le=3000, json_schema_extra={"deprecated": True}
    )
    allergies: list[str] = Field(default_factory=list)
    nut_free: bool = Field(default=False, json_schema_extra={"deprecated": True})
    gluten_free: bool = Field(default=False, json_schema_extra={"deprecated": True})
    dairy_free: bool = Field(default=False, json_schema_extra={"deprecated": True})
    soy_free: bool = Field(default=False, json_schema_extra={"deprecated": True})

    @field_validator("allergies", mode="before")
    @classmethod
    def normalize_allergies(cls, value: object) -> list[str]:
        """Normalize allergy codes and remove duplicates."""
        if value is None:
            return []
        if not isinstance(value, list):
            raise ValueError("allergies must be a list")
        normalized = []
        for code in value:
            if not isinstance(code, str):
                raise ValueError("allergy codes must be strings")
            cleaned = code.strip().lower()
            if cleaned and cleaned not in normalized:
                normalized.append(cleaned)
        return normalized

    @model_validator(mode="after")
    def reconcile_legacy_max(self) -> "CustomerPreferencesSchema":
        """Reconcile legacy max_calories only when it agrees."""
        if self.calorie_target and self.max_calories is not None:
            if self.calorie_target.max != self.max_calories:
                raise ValueError("conflicting calorie maximum values")
        return self
