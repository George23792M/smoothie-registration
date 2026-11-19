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
