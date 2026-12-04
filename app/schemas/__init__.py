"""Public Pydantic schema exports."""

from app.schemas.customer_schema import ApiResponse, CustomerRegistrationSchema, RegistrationResponseData
from app.schemas.preference_schema import AllergenResponseSchema, CalorieTargetSchema, CustomerPreferencesSchema
from app.schemas.error_schema import ErrorDetail, ErrorResponseSchema

__all__ = [
    "ApiResponse",
    "CustomerRegistrationSchema",
    "RegistrationResponseData",
    "AllergenResponseSchema",
    "CalorieTargetSchema",
    "CustomerPreferencesSchema",
    "ErrorDetail",
    "ErrorResponseSchema",
]
