# Design patterns

| Pattern | Files / symbols | Rationale |
|---|---|---|
| Application service | `app/services.py:CustomerService` | Registration business flow is performed by a service invoked from the route. |
| Repository usage | `app/services.py:CustomerService` | The service delegates customer existence checks and persistence to `CustomerRepository`. |
| Exception-to-HTTP translation | `app/exception_handler.py:register_exception_handlers` | FastAPI exception handlers map selected application exceptions and request validation failures to response bodies and status codes. |

These are descriptions of the observed structure; no broader pattern audit was performed.

Sources: `app/services.py`, `app/exception_handler.py`, `app/routes.py`
Verified: 2026-11-03
