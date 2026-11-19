# Knowledge base

- Last scan: 2026-11-03
- Commit: `71c142ee81859c8d342f4ddf4caa3e72c2a06f30`
- Scanned areas: application startup and routes, request/response schemas, registration service and retry behavior, repository, transaction manager, relevant ORM models, exception mapping.
- KB scope: focused scan of API request flow and customer registration; this is not a full project inventory.

## Contents

- [Overview](overview.md)
- [Architecture](architecture.md)
- [Design patterns](design-patterns.md)
- [Infrastructure](infrastructure.md)
- [Database](database.md)
- [Exception handling component](components/exception-handling.md)
- [Learnings](learnings.md)

## Known gaps

- The working tree has an existing modification to `app/smoothie-ai-generator.code-workspace`; this scan did not change it.
- Deployment and CI were not examined.
- No tests targeting the registered HTTP exception handlers were found in the scanned test search; broader test coverage was not assessed.
- The registration request schema allows some values that corresponding ORM columns disallow; see the architecture page.

Sources: `main.py`, `app/routes.py`, `app/exception_handler.py`, `app/services.py`, `app/repositories.py`, `app/database.py`, `app/exceptions/`, `app/schemas/`, `app/models/`, `tests/services/test_customer_service.py`
Verified: 2026-11-03
