# Design patterns

| Pattern | Files / symbols | Rationale |
|---|---|---|
| Router/schema/service/repository | app/routes.py:register_customer, app/schemas/, app/services.py:CustomerService, app/repositories.py:CustomerRepository | HTTP validation is separated from business flow and persistence. |
| Transaction-per-registration | app/database.py:DatabaseManager.transaction, app/services.py:CustomerService.register_customer | The service includes duplicate checking and repository persistence in one transaction. |
| Repository aggregation | app/repositories.py:CustomerRepository.save_customer | One repository call adds customer, subscription, preference, and workflow graph. |
| Exception-to-HTTP translation | app/exception_handler.py:register_exception_handlers | Selected application and validation exceptions are mapped to HTTP responses. |
| Retry policy | app/services.py:CustomerService.register_customer | Tenacity retries only custom transient database errors. |
| Read-through TTL cache | app/allergen_cache.py:AllergenCache, app/services.py:CustomerService.get_active_allergens | GET /allergens checks a bounded process-local cache first and queries PostgreSQL on miss/failure. |
| Cache-failure fallback | app/services.py:CustomerService._read_cache, _load_active_allergens | Cache get/set exceptions are isolated as miss/write-failure warnings; database results remain usable. |

### Logging convention
Loguru is configured in main.py from LOG_LEVEL and emits to stderr. Existing route/service logs use debug for request receipt, info for successful registration, and warning for cache/database fallback conditions.

The service distinguishes cache hits, cache misses, cache read failures, and successful database loads with Loguru info/warning calls.

### Test convention
Pytest uses plain functions and unittest.mock patch/MagicMock. Cache tests cover TTL and invalidation directly; service tests verify repository call/no-call behavior and cache repopulation; route tests patch the service and assert status/body contracts; repository tests inspect SQLAlchemy statements.

Sources: main.py, app/routes.py, app/services.py, app/allergen_cache.py, app/repositories.py, app/database.py, app/exception_handler.py, tests/test_allergen_cache.py, tests/test_routes.py, tests/test_customer_repository.py, tests/services/test_customer_service.py
Verified: 2026-12-04
