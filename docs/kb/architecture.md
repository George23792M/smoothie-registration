# Architecture

## Startup and request flow

```mermaid
flowchart TD
    Main[main.py: settings, logging, FastAPI app] --> Router[Router mounted at /api/v1]
    Main --> Handlers[Exception handlers]
    Client --> Router
    Router --> Schema[CustomerRegistrationSchema validation]
    Schema --> Service[CustomerService.register_customer]
    Service --> Tx[DatabaseManager.transaction]
    Tx --> Repo[CustomerRepository.save_customer]
    Repo --> DB[PostgreSQL via SQLAlchemy]
    Router --> Response[Success response]
    Handlers --> Error[Mapped error response]
```

main.py creates the FastAPI app and mounts app/routes.py under /api/v1. The registration route accepts CustomerRegistrationSchema, calls model_dump(), and delegates to CustomerService. The service performs email duplicate checking and repository persistence in one transaction.

## Existing conventions

- Layering is route -> Pydantic schema -> service -> repository -> SQLAlchemy model.
- Repository persistence creates Customer, Subscription, CustomerPreference, and WorkflowRun in one SQLAlchemy session.
- The service is retried on transient database exceptions using Tenacity settings.
- Duplicate email, request validation, and service exceptions are translated by registered HTTP handlers.
- Existing preference fields include profile_name, days, min_calories, max_calories, nut_free, gluten_free, dairy_free, and soy_free.
- Allergies are persisted as ORM rows through the `customer_preference_allergens` association and `CustomerPreference.allergens`.
- The current Pydantic schema bidirectionally synchronizes allergy labels and four booleans before server validation; this convention is a verified change target, not a canonical design.
- Legacy preference booleans are accepted/extracted by CustomerRepository._extract_customer_preferences; max_calories has a repository floor of 100 but the Pydantic schema constrains it to 100-3000.
- Service tests mock the database/repository and verify success, retry, integrity, and unexpected-error behavior.
- Schema tests cover required names/email, extra fields, calorie bounds and alias reconciliation, and allergen normalization.
- Route tests cover validation 400 behavior and allergen lookup responses.
- Repository tests cover preference extraction and unique allergen join attachment.

## Change touchpoints (evidence only)

- Request contract: app/schemas/customer_schema.py:CustomerRegistrationSchema, app/schemas/preference_schema.py:CustomerPreferencesSchema.
- Persistence: app/repositories.py:CustomerRepository.save_customer and _extract_customer_preferences.
- Lookup route: app/routes.py:list_active_allergens.
- Allergen model/join/cache: app/models/allergen.py:Allergen, app/models/preference.py:customer_preference_allergens, app/repositories.py:CustomerRepository, app/allergen_cache.py:AllergenCache.
- Database: ORM maps the lookup/join/min-calorie structures; migration revision and DDL are not present in the target repository.

## Known caveats

- first_name and last_name are required, nonblank strings in Pydantic and non-nullable in Customer.
- Pydantic makes start_date and end_date optional, while Subscription.start_date and Subscription.end_date have database schema constraints that differ.
- Registration currently has no Pydantic check that start_date precedes end_date.
- The ORM maps min_calories as nullable; no target-repository migration or database constraint evidence establishes ranges or defaults.
- Active allergen codes are not enumerated in target-repository migration evidence; lookup is server-validated by querying the `allergens` table.
- Existing nut_free/gluten_free/dairy_free/soy_free flags are currently client-influenced by Pydantic synchronization and later overwritten by service derivation for supported server codes.

Sources: main.py, app/routes.py, app/schemas/, app/services.py, app/repositories.py, app/models/, app/exception_handler.py, tests/
Verified: 2026-12-04
