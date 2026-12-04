# Project Lessons

Every agent reads this file before acting.

- [L-001] agent: all | category: kb | status: RECURRING | seen: 3
  Rule: For every absolute-repository task, verify repository identity and refresh/reconcile the target KB before analysis or implementation; exclude stale, external, or unverified claims and record the refresh source/status.
  Why: Wrong or stale repository context and contradictory prior KB claims repeatedly let obsolete findings enter later phases.
  Check: Before coding or testing, confirm the target absolute path and git HEAD, re-read the refreshed KB, and search affected claims against current source and test evidence.

- [L-002] agent: planner | category: planning | status: active | seen: 1
  Rule: Validate plan YAML against the repository plan schema/shape and re-read the persisted file before marking it written.
  Why: A revision wrapper initially emitted the wrong YAML structure.
  Check: Parse the plan after writing and verify task IDs, status, files, and acceptance criteria match the approved wrapper shape.

- [L-003] agent: implementer | category: tooling | status: active | seen: 1
  Rule: Before dependency or execution setup, activate or explicitly select the project's virtual environment and verify required packages.
  Why: The global interpreter was missing psycopg2.
  Check: Confirm `sys.executable` is in `.venv` and import required project/runtime dependencies before implementation begins.

- [L-004] agent: tester | category: tooling | status: active | seen: 1
  Rule: Invoke pytest from the repository root with the project environment, and verify `import app` resolves before treating test collection errors as code defects.
  Why: Direct venv pytest invocation used an import context that could not resolve app modules.
  Check: Run a repository import check, then record the exact pytest command that passed collection.

- [L-005] agent: tester | category: testing | status: active | seen: 1
  Rule: Reconcile every plan acceptance criterion into a named test task/scenario before implementation is marked complete.
  Why: Dedicated V004 coverage was omitted until it was discovered during the run.
  Check: Map each acceptance criterion to test file(s), test name(s), and final pass result; block completion on missing mappings.

- [L-006] agent: implementer | category: implementation | status: active | seen: 1
  Rule: Use the locked Pydantic API and remove deprecated calls/field options; run the test suite with deprecation warnings visible before completion.
  Why: Pydantic compatibility APIs remained and emitted deprecation warnings.
  Check: Search modified Pydantic code for deprecated APIs and confirm pytest output has no Pydantic deprecation warning from changed files.

- [L-007] agent: implementer | category: refactoring | status: active | seen: 1
  Rule: Settings declared for retry, waits, or limits must be the single runtime source of truth; refactor reviews must compare each declared setting to the actual primitive.
  Why: DB retry settings were declared but not consumed by the fixed shared retry implementation.
  Check: Change each DB_RETRY_* setting in test mode and prove the attempts/waits consumed it, or fail review.

- [L-008] agent: implementer | category: tooling | status: active | seen: 1
  Rule: When an optional YAML/parser dependency is unavailable, perform a direct re-read of the persisted plan and verify task IDs, statuses, files, dependencies, and acceptance criteria before proceeding; record the fallback used.
  Why: PyYAML was unavailable and no machine parse could verify the plan.
  Check: Re-open the exact plan path and explicitly confirm every required plan field and task status before implementation begins.

- [L-009] agent: planner | category: tooling | status: active | seen: 1
  Rule: If global stack-standard files are unavailable, mark that limitation in the plan, rely on verified project conventions and explicit task security notes, and do not invent standards or claim compliance.
  Why: The applicable Python/FastAPI standards could not be located.
  Check: Record the unavailable standard paths and show that implementation tasks include repository conventions and any necessary security notes.
