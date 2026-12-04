Last scan: 2026-12-04
Commit: cc3f187526f7351a1b5deb1901bf2419e26154bf

# Knowledge base

## Contents

- [Overview](overview.md)
- [Architecture](architecture.md)
- [Design patterns](design-patterns.md)
- [Engineering problems](engineering-problems.md)
- [Infrastructure](infrastructure.md)
- [Database](database.md)
- [Exception handling component](components/exception-handling.md)
- [Learnings](learnings.md)

## Scanned areas

- Target repository only: `D:\llm-projects\smoothie-registration`.
- Registration route, Pydantic schemas, customer service, repository, ORM models, cache, relevant tests, and in-repository database evidence.
- Index and existing KB reconciled against current source and git HEAD.
- Design Intelligence run: 0 candidate findings.

## Known gaps

- No migration directory or migration file is present in the target repository. Migration revision/DDL evidence from other repositories was not inspected and must not be inferred.
- Existing source does not provide a canonical mapping table; _derive_flags currently maps server codes to booleans directly in app/services.py.
- Pydantic currently bidirectionally synchronizes allergy labels and booleans; no test proves removal or server-code-only derivation.
- The cache is process-local and may differ across workers.
- Deployment, CI, and exact database migration coordination were not fully examined.
- Full pytest collection status is environment-dependent and was not rerun in this refresh.

Sources: app/routes.py, app/services.py, app/repositories.py, app/models/allergen.py, app/models/preference.py, app/schemas/preference_schema.py, app/schemas/customer_schema.py, tests/
Verified: 2026-12-04
