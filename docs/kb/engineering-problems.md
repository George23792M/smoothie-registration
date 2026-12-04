# Engineering Problems

## Design Intelligence analysis

- Status: unavailable candidate findings.
- MCP run completed with 0 findings for the verified Python/FastAPI context.
- No MCP finding is being promoted to a project decision.

## Verified project concerns

### EP-001 — Calorie field semantics are inconsistent or unresolved
- Category: data model / API contract
- Status: candidate
- Evidence: existing max_calories is 100-3000 in Pydantic and repository-floor 100, while the ORM also has nullable min_calories and no visible application constraint binds it.
- Sources: app/schemas/preference_schema.py:CustomerPreferencesSchema, app/repositories.py:CustomerRepository._extract_customer_preferences, app/models/preference.py:CustomerPreference.
- Known gaps: exact range, mapping, and relation between target/minimum/maximum.

### EP-002 — Allergen lookup source logging claim
- Category: observability / cache behavior
- Status: rejected
- Evidence: get_active_allergens logs cache hits, cache misses, cache read failures, and successful database loads.
- Supporting source: app/services.py:CustomerService._read_cache, _load_active_allergens.
- Existing tests: tests/services/test_customer_service.py asserts cache hit, miss, and read-failure log behavior.
- Known gaps: cache remains process-local; source logs do not establish a shared cache view across workers.

### EP-003 — Registration compatibility constraints are unverified
- Category: API compatibility / data integrity
- Status: candidate
- Evidence: Pydantic requires nonblank first_name and last_name, and the ORM requires both values; remaining compatibility risk is whether existing clients send the fields and whether start/end date semantics stay aligned.
- Sources: app/schemas/customer_schema.py:CustomerRegistrationSchema, app/models/customer.py:Customer.
- Known gaps: existing-client field usage and expected subscription date semantics.

### EP-004 — Transient PostgreSQL failures affect registration availability
- Category: reliability
- Status: verified concern
- Evidence: registration runs inside a SQLAlchemy transaction and is wrapped by a Tenacity retry policy; exhausted transient database failures are converted to 503 and the session rolls back.
- Supporting source: app/database.py:DatabaseManager.transaction, app/database.py:transient_database_retry, app/services.py:CustomerService.register_customer, app/exception_handler.py:handle_transient.
- Known gaps: observed database retry latency and production connection-pool behavior are not measured.

### EP-005 — Bidirectional allergy/boolean synchronization conflicts with canonical joins
- Category: data integrity / API contract
- Status: verified concern
- Evidence: CustomerPreferencesSchema.sync_allergies_and_flags mutates both allergies and booleans. A true boolean can add a display-label alias to allergies, and a submitted allergy alias can set a boolean. The service later validates submitted allergy codes against active database rows and derives four booleans separately.
- Supporting source: app/schemas/preference_schema.py:CustomerPreferencesSchema.sync_allergies_and_flags, app/services.py:CustomerService._validated_allergens, CustomerService._derive_flags, app/repositories.py:CustomerRepository.save_customer, app/models/preference.py:customer_preference_allergens.
- Engineering observation: canonical allergy identity should be the validated Allergen rows attached by the repository to customer_preference_allergens. Pydantic booleans must not add/remove allergy codes, and derived booleans must not control join membership.
- Existing tests: tests/test_registration_schemas.py verifies normalization but not flag/allergy synchronization. tests/services/test_customer_service.py verifies server-code derivation and unknown-code rejection.
- Known gaps: no explicit test currently proves no bidirectional Pydantic synchronization and no canonical mapping for every active allergen code.

Sources: app/schemas/, app/models/, app/repositories.py, app/routes.py, app/services.py, app/database.py, app/exception_handler.py, app/allergen_cache.py, tests/test_allergen_cache.py, tests/test_routes.py, tests/test_customer_repository.py, tests/test_registration_schemas.py, tests/services/test_customer_service.py
Verified: 2026-12-04
