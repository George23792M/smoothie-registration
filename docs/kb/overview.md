# Overview

The project is a FastAPI service titled “Smoothie Registration API,” intended to register customers for smoothie subscriptions. It exposes `GET /api/v1/health` and `POST /api/v1/customers/register`. Registration accepts customer/contact information, subscription dates and plan, plus dietary and calorie preferences. On success it creates a customer, subscription, preferences record, and pending registration workflow record, then returns their IDs and the subscription status.

The registration route validates input with Pydantic, and the service checks for an existing email before saving within a database transaction. Duplicate registration returns a conflict response; validation and service failures are translated to custom error responses. See the architecture page for the detailed flow and a noted schema/database constraint mismatch.

Sources: `main.py`, `app/routes.py`, `app/schemas/customer_schema.py`, `app/schemas/preference_schema.py`, `app/services.py`, `app/repositories.py`, `app/models/`
Verified: 2026-11-03
