# Architecture

## Startup and request flow

```mermaid
flowchart TD
    Main["main.py: settings, logging, FastAPI app"] --> Router["API router mounted at /api/v1"]
    Main --> Handlers["Exception handlers"]
    Client --> Router
    Router --> Schema["CustomerRegistrationSchema validation"]
    Schema --> Service["CustomerService.register_customer"]
    Service --> Tx["DatabaseManager.transaction"]
    Tx --> Repo["CustomerRepository"]
    Repo --> DB["PostgreSQL via SQLAlchemy"]
    Router --> Response["Success response"]
    Handlers --> Error["Mapped error response"]
```

`main.py` loads settings, configures logging, creates the FastAPI application, registers custom exception handlers, and mounts the API router under `/api/v1`. Running `main.py` directly starts Uvicorn on port 5000.

The router exposes `GET /api/v1/health` and `POST /api/v1/customers/register`. The registration endpoint accepts a `CustomerRegistrationSchema`, converts the validated Pydantic object to a dictionary, and calls `CustomerService.register_customer`. The service opens a database transaction, checks whether the email already exists, and either raises the duplicate-customer exception or asks the repository to create the customer, subscription, preferences, and workflow run. The database context commits when the service exits successfully and rolls back on an exception. The route wraps the resulting IDs in its success response.

The service retries only `TransientDatabaseException`, with attempt count and exponential wait values supplied by settings. It converts operational/interface/timeout-like errors into that retryable exception. Duplicate customers are re-raised unchanged; other errors are wrapped as `ServiceException`. Registered HTTP handlers map duplicate customer to 409, request validation to 400, and `ServiceException` to 500. Other unhandled errors are not explicitly mapped by this custom handler module.

## Contract and persistence caveat

The request schema allows `first_name` and `last_name` to be absent/null and allows `end_date` to be omitted. The ORM model declares customer first and last names non-nullable and subscription end date non-nullable. A request accepted by Pydantic may therefore fail during persistence and surface through the service error path. This mismatch is visible in the schema and ORM declarations; actual database behavior was not exercised.

Sources: `main.py`, `app/routes.py`, `app/schemas/customer_schema.py`, `app/schemas/preference_schema.py`, `app/services.py`, `app/repositories.py`, `app/database.py`, `app/exception_handler.py`, `app/models/customer.py`, `app/models/subscription.py`, `app/models/preference.py`, `app/models/workflowruns.py`
Verified: 2026-11-03
