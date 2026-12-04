"""FastAPI routes for registration and allergen lookup."""

from fastapi import APIRouter, status
from loguru import logger

from app.database import db
from app.schemas.customer_schema import CustomerRegistrationSchema
from app.schemas.preference_schema import AllergenResponseSchema
from app.services import CustomerService

api_router = APIRouter()
customer_service = CustomerService(db_manager=db)


@api_router.get("/health", status_code=status.HTTP_200_OK)
async def health_check() -> dict:
    """Return the API health marker."""
    return {"message": "Hello from smoothie-registration!"}


@api_router.post("/customers/register", status_code=status.HTTP_201_CREATED)
async def register_customer(validated_body: CustomerRegistrationSchema) -> dict:
    """Register a customer and persist validated preferences."""
    logger.debug("Received customer registration request")
    response = customer_service.register_customer(validated_body.model_dump())
    logger.info("Customer registered successfully")
    return {
        "status": "success",
        "message": "Customer registered for smoothies successfully",
        "data": response,
    }


@api_router.get("/allergens", response_model=list[AllergenResponseSchema])
async def list_active_allergens() -> list[AllergenResponseSchema]:
    """Return ordered active allergen lookup metadata."""
    payload = customer_service.get_active_allergens()
    return [AllergenResponseSchema.model_validate(item) for item in payload]
