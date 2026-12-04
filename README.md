# Smoothie Registration API

## Endpoints

- `POST /api/v1/customers/register`
- `GET /api/v1/allergens`

Registration requires non-blank `first_name`, `last_name`, and a valid `email`. Unknown request fields are rejected.

Preferences support `calorie_target` with integer `min` and `max` values between 100 and 3000. The legacy `preferences.max_calories` field remains supported only when it agrees with `calorie_target.max`. Allergies use normalized, de-duplicated codes.

`GET /api/v1/allergens` returns active allergen metadata ordered by `sort_order`. The service uses a process-local cache controlled by `ALLERGEN_CACHE_TTL_MINUTES`, defaulting to 5 minutes.

## Database retry configuration

Transient database operations use DB_RETRY_ATTEMPTS (default 3), DB_RETRY_MIN_SECONDS (default 1), DB_RETRY_MAX_SECONDS (default 4), and DB_RETRY_MULTIPLIER (default 1). The deprecated DB_RETRY_MIN_WAIT and DB_RETRY_MAX_WAIT names remain accepted only as compatibility fallbacks.

