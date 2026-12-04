## 2026-11-03 - Exception handling scan
- Trigger: User asked to analyze smoothie registration, with `app/exception_handler.py` tagged.
- What worked: Followed exception registration into startup, exception definitions, the service raise paths, and response schemas; searched tests for handler coverage.
- What went wrong / was missing: The project had no existing KB, and this was only a focused scan; database internals, configuration, deployment, and CI remain unexamined.
- Lesson (actionable rule for next time): For exception-handler questions, trace each handler from registration through the exception hierarchy and actual raise sites, then check response schemas and handler-specific tests before assessing the public contract.
- KB files changed: `docs/kb/index.md`, `docs/kb/overview.md`, `docs/kb/architecture.md`, `docs/kb/design-patterns.md`, `docs/kb/infrastructure.md`, `docs/kb/database.md`, `docs/kb/components/exception-handling.md`, `docs/kb/learnings.md`
- Confidence: high

Sources: `app/exception_handler.py`, `main.py`, `app/services.py`, `app/exceptions/`, `app/schemas/error_schema.py`, `tests/services/test_customer_service.py`
Verified: 2026-11-03

## 2026-11-03 - API registration flow
- Trigger: User asked how the API works and what its flow is.
- What worked: Traced route, validation schema, service, repository, transaction manager, ORM models, and error handlers to map request-to-response behavior.
- What went wrong / was missing: The prior KB scan was exception-focused and did not capture request contracts or persistence boundaries. Schema and ORM constraints differ for required names and subscription end date.
- Lesson (actionable rule for next time): For API-flow questions, follow both the success path and failure paths across validation, service, persistence, transaction commit/rollback, and HTTP response mapping; compare request constraints with storage constraints.
- KB files changed: `docs/kb/index.md`, `docs/kb/overview.md`, `docs/kb/architecture.md`, `docs/kb/learnings.md`
- Confidence: high

Sources: `main.py`, `app/routes.py`, `app/schemas/customer_schema.py`, `app/schemas/preference_schema.py`, `app/services.py`, `app/repositories.py`, `app/database.py`, `app/models/`, `app/exception_handler.py`
Verified: 2026-11-03

## 2026-11-19 - Allergies/calorie V004 refresh
- Trigger: Mandatory Phase 0 analysis and stale KB refresh.
- Scope note: Historical entry. Migration facts sourced from a separate repository are not retained as verified evidence for the target repository in the 2026-12-04 scoped refresh.
- What worked: Checked index freshness and git HEAD, then traced route/schema/service/repository/ORM/tests and confirmed V004 migration details in the separate db-migration repository.
- What went wrong / was missing: The existing KB and application predated V004; it contained no allergen or join-table implementation and omitted the migration head.
- Lesson (actionable rule for next time): For cross-repository registration changes, inspect both application and migration repositories; verify revision head, seed codes, DDL constraints, and existing ORM coverage before planning.
- KB files changed: docs/kb/index.md, docs/kb/overview.md, docs/kb/architecture.md, docs/kb/design-patterns.md, docs/kb/database.md, docs/kb/engineering-problems.md, docs/kb/learnings.md
- Confidence: high

Sources: app/routes.py, app/schemas/, app/services.py, app/repositories.py, app/models/, tests/services/test_customer_service.py, D:\llm-projects\db-migration\alembic\versions\6cb7e1f2a4d9_allergens_and_min_calories.py, D:\llm-projects\db-migration\alembic\sql\V004__allergens_and_min_calories_up.sql
Verified: 2026-11-19

## 2026-12-03 - Allergen cache refresh and source logging gap
- Trigger: Refresh mode for changed allergen cache, service, route, repository, ORM, schema, and test files.
- What worked: Incremental review of only the changed allergen-related implementation and tests; verification of cache hit/miss behavior; direct cache unit tests passed (4/4).
- What went wrong / was missing: The old KB incorrectly claimed allergen application structures did not exist. The refresh environment also lacked SQLAlchemy and psycopg2, preventing collection of route, repository, and service suites.
- Lesson (actionable rule for next time): On stale KB refreshes, compare current source and tests against every prior claim, not only changed files. Validate cache source behavior separately from broader suite collection; and verify dependencies before reporting full test status.
- KB files changed: docs/kb/index.md, docs/kb/overview.md, docs/kb/architecture.md, docs/kb/design-patterns.md, docs/kb/database.md, docs/kb/engineering-problems.md, docs/kb/learnings.md
- Confidence: high for current cache/control flow and logging gap; medium for environment/test-suite status because dependencies are uninstalled.

Sources: app/allergen_cache.py, app/services.py, app/routes.py, app/repositories.py, app/models/allergen.py, app/schemas/preference_schema.py, tests/test_allergen_cache.py, tests/test_routes.py, tests/test_customer_repository.py, tests/services/test_customer_service.py
Verified: 2026-12-03

## 2026-12-04 - Create-subscription registration flow analysis
- Trigger: User asked for the complete registration/create-subscription API flow and request-field validation.
- What worked: Traced startup, FastAPI route binding, Pydantic schemas, service retry/transaction logic, duplicate and allergen checks, repository construction, ORM graph, and exception handlers.
- What went wrong / was missing: Several earlier KB claims were stale: allergen lookup and join/cache implementation existed, route/schema/repository tests were present, and first/last names are required by the current schema. The initial KB also overgeneralized database retry evidence.
- Lesson (actionable rule for next time): For API-flow scans, verify request and ORM constraints independently, trace commit/rollback and exception mapping, and reconcile stale KB convention claims against current source and tests.
- KB files changed: docs/kb/index.md, docs/kb/overview.md, docs/kb/architecture.md, docs/kb/engineering-problems.md, docs/kb/learnings.md
- Confidence: high

Sources: app/routes.py, app/schemas/customer_schema.py, app/schemas/preference_schema.py, app/services.py, app/repositories.py, app/database.py, app/exception_handler.py, app/models/, tests/test_registration_schemas.py, tests/test_routes.py
Verified: 2026-12-04

## 2026-12-04 - Scoped allergen canonicalization refresh
- Trigger: User identified an overwritten or stale KB index and requested a scoped allergen-synchronization analysis.
- What worked: Re-read the target repository index first, verified git HEAD, and traced Pydantic, service, repository, ORM join, cache, and relevant tests only under D:\llm-projects\smoothie-registration.
- What went wrong / was missing: The prior index used bullet-like metadata instead of exact machine-readable first lines. Existing architecture/database/overview/design-pattern entries also retained unverified external migration and cache-logging claims.
- Lesson (actionable rule for next time): For absolute-repository scope requests, write exact `Last scan` and `Commit` lines at the top, reconcile every stale claim in existing KB entries, and mark external-repository evidence unavailable instead of retaining it as target-repository fact.
- KB files changed: docs/kb/index.md, docs/kb/architecture.md, docs/kb/design-patterns.md, docs/kb/database.md, docs/kb/overview.md, docs/kb/engineering-problems.md, docs/kb/learnings.md
- Confidence: high for target source evidence; no migration evidence was inspected outside the target repository.

Sources: app/schemas/preference_schema.py, app/schemas/customer_schema.py, app/services.py, app/repositories.py, app/models/preference.py, app/models/allergen.py, app/routes.py, tests/test_registration_schemas.py, tests/services/test_customer_service.py, tests/test_customer_repository.py, tests/test_routes.py
Verified: 2026-12-04
