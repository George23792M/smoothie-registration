# Database

PostgreSQL is accessed through SQLAlchemy create_engine and sessionmaker in app/database.py. Registration persistence occurs inside DatabaseManager.transaction().

## Current application ORM

- customers: non-nullable first_name, last_name, email.
- customer_preferences: profile_name, days, min_calories, max_calories, nut_free, gluten_free, dairy_free, soy_free.
- app/models/allergen.py maps the allergens table.
- app/models/preference.py maps customer_preference_allergens and preference.allergens.
- app/repositories.py maps active allergen lookup and submitted-code lookup; persistence attaches unique ORM allergen objects.

## Migration evidence boundary

- No migration directory or migration file was found in the target `D:\llm-projects\smoothie-registration` repository during this scoped refresh.
- ORM evidence confirms the `allergens` and `customer_preference_allergens` structures, but revision IDs, exact DDL, seed rows, rollback behavior, and deployment timing cannot be verified from this repository.
- Claims about a separate db-migration repository are out of scope and are not retained as verified target-repository facts.

Sources: app/database.py, app/models/customer.py, app/models/preference.py, app/models/allergen.py, app/repositories.py
Verified: 2026-12-04
