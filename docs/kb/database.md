# Database

The registration service uses a database manager transaction and a `CustomerRepository` for customer lookup and persistence. It retries `TransientDatabaseException` according to configured Tenacity retry settings. Database engine, schema, models, migrations, and transaction implementation were not examined.

Sources: `app/services.py`, `app/exceptions/db_exceptions.py`
Verified: 2026-11-03
