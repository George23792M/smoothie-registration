# Overview

The project is a FastAPI service titled Smoothie Registration API. It exposes GET /api/v1/health, POST /api/v1/customers/register, and GET /api/v1/allergens.

On success it creates a customer, subscription, preferences record, and pending registration workflow record, then returns their IDs and subscription status.

The registration route validates input with Pydantic and passes model_dump() to CustomerService.register_customer. The service checks for duplicate email, opens a database transaction, and delegates persistence to CustomerRepository.

The application now represents V004 allergens and preference joins, validates normalized active allergen codes, persists unique allergen relationships, and exposes ordered active allergen metadata through a process-local TTL cache.

The cache-first GET /allergens flow returns a hit without a database lookup. On a miss or cache read failure, it opens a database transaction and repository lookup, then repopulates the cache.

Current source logging explicitly emits cache-hit and cache-miss messages, database-load success, and cache read/write failure warnings.

Sources: main.py, app/routes.py, app/schemas/customer_schema.py, app/schemas/preference_schema.py, app/services.py, app/repositories.py, app/allergen_cache.py, app/models/
Verified: 2026-12-04
