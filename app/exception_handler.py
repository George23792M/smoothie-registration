"""Central FastAPI exception handlers."""

from fastapi import Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.exceptions.custom_exceptions import CustomerAlreadyExistsException, InvalidAllergenException
from app.exceptions.db_exceptions import TransientDatabaseException
from app.exceptions.service_exceptions import ServiceException
from app.schemas import ErrorDetail, ErrorResponseSchema


async def handle_duplicate(request: Request, error: CustomerAlreadyExistsException) -> JSONResponse:
    """Map duplicate registration to 409."""
    return JSONResponse(status_code=status.HTTP_409_CONFLICT, content={"message": error.message})


async def handle_invalid_allergen(request: Request, error: InvalidAllergenException) -> JSONResponse:
    """Map unknown or inactive allergen codes to a generic 400."""
    return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"message": "Invalid allergen selection"})


async def handle_transient(request: Request, error: TransientDatabaseException) -> JSONResponse:
    """Map exhausted transient database failures to 503."""
    return JSONResponse(status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                        content={"message": "Service temporarily unavailable"})


async def handle_validation(request: Request, error: RequestValidationError) -> JSONResponse:
    """Map Pydantic validation failures to generic 400 details."""
    formatted = [ErrorDetail(location=list(item["loc"]), message=item["msg"], type=item["type"])
                 for item in error.errors()]
    response = ErrorResponseSchema(message="Validation failed", errors=formatted)
    return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content=response.model_dump())


async def handle_service(request: Request, error: ServiceException) -> JSONResponse:
    """Map unexpected service failures to a generic 500."""
    return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                        content={"message": "An unexpected error occurred"})


def register_exception_handlers(app) -> None:
    """Register generic domain and HTTP exception responses."""
    app.add_exception_handler(CustomerAlreadyExistsException, handle_duplicate)
    app.add_exception_handler(InvalidAllergenException, handle_invalid_allergen)
    app.add_exception_handler(TransientDatabaseException, handle_transient)
    app.add_exception_handler(RequestValidationError, handle_validation)
    app.add_exception_handler(ServiceException, handle_service)
