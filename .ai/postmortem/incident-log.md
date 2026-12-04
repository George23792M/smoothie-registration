# Project Incident Log

## INC-0001 | 2026-11-19 | Stale project knowledge at phase start
- Agent / phase: project-analyzer / start
- Category: kb
- Symptom: The project KB was stale and required refresh before implementation work could proceed. This recurred on 2026-12-03 when the existing KB claimed allergen cache implementation did not exist despite source changes; on 2026-12-04, the initial Project Analyzer invocation used incorrect repository context, and the refactorer encountered stale KB documentation claims outside implementation scope.
- Root cause: The phase entry check did not require repository identity and a fresh, reconciled KB snapshot before analysis; refresh did not consistently bind evidence to the target absolute path or reconcile prior claims against current source.
- Resolution: Refreshed and rebuilt the target KB after a corrected scope invocation. Stale findings were separated from the implementation scope. No application source was changed in the wrong repository context.
- Prevention: L-001
- Recurrence: 3 (2026-11-19, 2026-12-03, 2026-12-04)
- Status: recurring

## INC-0008 | 2026-12-04 | Plan validation dependency unavailable
- Agent / phase: implementer / plan validation
- Category: tooling
- Symptom: Implementer reported that PyYAML was unavailable for machine parsing of the canonicalization plan.
- Root cause: The implementation environment did not provide the plan parser dependency, and the handoff did not require or document a durable direct-review fallback.
- Resolution: The plan was direct-reviewed and later progressed without recording PyYAML absence as a source-code blocker.
- Prevention: L-008
- Recurrence: 1 (2026-12-04)
- Status: mitigated

## INC-0009 | 2026-12-04 | Applicable global stack standards unavailable
- Agent / phase: planner/implementer / standards lookup
- Category: tooling
- Symptom: The plan recorded that applicable Python/FastAPI global stack standard files were unavailable at the requested locations.
- Root cause: The standards lookup did not provide a verified fallback or record that project conventions and plan security notes would be the only available implementation guidance.
- Resolution: The plan proceeded using existing project conventions and explicit task security notes; implementation and verification remained evidence-based.
- Prevention: L-009
- Recurrence: 1 (2026-12-04)
- Status: mitigated

## INC-0002 | 2026-11-19 | Initial plan wrapper targeted wrong YAML shape
- Agent / phase: planner / plan revision
- Category: planning
- Symptom: The first plan-revision/write wrapper generated a YAML shape that did not match the approved plan structure and required correction.
- Root cause: The plan write step was not schema-validated against the repository's task-wrapper shape before persistence.
- Resolution: Corrected the wrapper to the approved plan shape; the final V004 plan is at `.ai/plans/20261119-smoothie-registration-v004.plan.yaml`.
- Prevention: L-002
- Recurrence: 1 (2026-11-19)
- Status: resolved

## INC-0003 | 2026-11-19 | Initial global Python environment lacked psycopg2
- Agent / phase: implementer / environment setup
- Category: tooling
- Symptom: The initial global Python environment could not provide the project's psycopg2 dependency.
- Root cause: Environment setup selected the global interpreter without first confirming the locked project's dependencies and active virtual environment.
- Resolution: Used the project virtual environment/dependency setup so implementation and test execution could proceed.
- Prevention: L-003
- Recurrence: 1 (2026-11-19)
- Status: resolved

## INC-0004 | 2026-11-19 | Direct venv pytest executable had app import resolution failure
- Agent / phase: tester / test execution
- Category: tooling
- Symptom: Invoking the virtual-environment pytest executable directly did not resolve `app` imports.
- Root cause: Test invocation relied on executable location without defining a repository-root import path and did not verify module resolution in the selected environment.
- Resolution: Ran pytest with the project import context/confirmed invocation so `app` resolved and the suite completed.
- Prevention: L-004
- Recurrence: 1 (2026-11-19)
- Status: resolved

## INC-0005 | 2026-11-19 | V004 implementation lacked dedicated test task coverage
- Agent / phase: tester/planner / test planning
- Category: testing
- Symptom: The initial implementation plan did not contain dedicated T8 coverage for V004 schema, ORM, repository, cache, service, and route scenarios.
- Root cause: Test coverage requirements were not reconciled from acceptance criteria into a named implementation task before execution.
- Resolution: Added T8 with focused V004 test scenarios and final pytest evidence passed.
- Prevention: L-005
- Recurrence: 1 (2026-11-19)
- Status: resolved

## INC-0006 | 2026-11-19 | Pydantic 5 deprecation warnings remain
- Agent / phase: implementer / validation implementation
- Category: implementation
- Symptom: Pydantic 5 deprecation warnings remain in the V004 implementation/verification run.
- Root cause: The implementation used or retained deprecated Pydantic compatibility APIs without an explicit warning-cleanliness check.
- Resolution: Final compile and pytest evidence passed, but the warning cleanup is not recorded as completed.
- Prevention: L-006
- Recurrence: 1 (2026-11-19)
- Status: open

## INC-0007 | 2026-11-19 | Declared DB retry settings are not used by shared retry
- Agent / phase: refactorer/implementer / policy review
- Category: refactoring
- Symptom: `DB_RETRY_ATTEMPTS`, `DB_RETRY_MIN_WAIT`, `DB_RETRY_MAX_WAIT`, and `DB_RETRY_MULTIPLIER` are declared, while shared Tenacity retry is hard-coded to 3 attempts and 1/2/4-second backoff.
- Root cause: Configuration declarations were implemented independently from the retry primitive, with no refactor acceptance check binding settings to behavior.
- Resolution: Not resolved in the run; settings and runtime policy remain inconsistent.
- Prevention: L-007
- Recurrence: 1 (2026-11-19)
- Status: open
