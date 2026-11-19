# Infrastructure

`main.py` configures standard logging and Loguru from `settings.LOG_LEVEL` and starts Uvicorn on port 5000 when run directly. It imports configuration from `app.config.config`; configuration implementation, environment-variable names, deployment, container setup, and CI were not examined in this focused scan.

Sources: `main.py`
Verified: 2026-11-03
