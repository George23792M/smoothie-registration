"""Domain exceptions for customer operations."""

from app.exceptions.service_exceptions import ServiceException


class CustomerAlreadyExistsException(ServiceException):
    """Raised when a customer already exists."""

    def __init__(self, message: str = "Customer Already exists with this email address") -> None:
        super().__init__(message)


class InvalidAllergenException(ServiceException):
    """Raised when submitted allergen codes are unknown or inactive."""

    def __init__(self) -> None:
        super().__init__("Unknown or inactive allergen code")
