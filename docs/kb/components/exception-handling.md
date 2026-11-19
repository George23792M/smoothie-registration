# Exception handling

`register_exception_handlers(app)` is called during application construction in `main.py`. It registers three handlers:

| Exception | HTTP status | Response body |
|---|---:|---|
| `CustomerAlreadyExistsException` | 409 | `{"message": e.message}` |
| `RequestValidationError` | 400 | `{"message": "Validation failed", "errors": [...]}`; each error has `location`, `message`, and `type` |
| `ServiceException` | 500 | `{"message": e.message}` |

`CustomerAlreadyExistsException` subclasses `ServiceException`, but has its own more specific handler. The customer service raises it for a detected duplicate email and re-raises it rather than wrapping it. Other unexpected errors in that service are wrapped in a `ServiceException` with the default generic message. A `TransientDatabaseException` is a separate `Exception` subclass; it is retried in the service, but is not explicitly handled by this module.

## Review notes

- FastAPI request validation ordinarily uses 422; this handler deliberately changes that to 400. Confirm that 400 is the intended public API contract.
- Duplicate and service errors use a message-only body while validation uses a message plus an `errors` array. Clients need to account for the two shapes.
- The service exception handler returns `e.message`. The currently observed generic service path uses a generic default, but custom `ServiceException` messages would be exposed to clients; avoid putting internal details in such messages.
- No handler-specific tests were found in the scanned tests. Consider tests that assert each handler’s status and response shape, including validation and duplicate registration.
- The `request` argument is accepted by each handler but is not used.

Sources: `app/exception_handler.py`, `app/exceptions/custom_exceptions.py`, `app/exceptions/service_exceptions.py`, `app/exceptions/db_exceptions.py`, `app/services.py`, `app/schemas/error_schema.py`, `main.py`, `tests/services/test_customer_service.py`
Verified: 2026-11-03
