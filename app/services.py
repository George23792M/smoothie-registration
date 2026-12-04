"""Customer registration and allergen business logic."""

from loguru import logger

from app.allergen_cache import AllergenCache
from app.config.config import settings
from app.database import DatabaseManager, is_transient_database_error, transient_database_retry
from app.exceptions.db_exceptions import TransientDatabaseException
from app.exceptions.service_exceptions import ServiceException
from app.exceptions.custom_exceptions import CustomerAlreadyExistsException, InvalidAllergenException
from app.repositories import CustomerRepository


class CustomerService:
    """Coordinate customer registration and active-allergen lookup."""

    def __init__(self, db_manager: DatabaseManager, repository: CustomerRepository | None = None,
                 allergen_cache: AllergenCache | None = None) -> None:
        """Initialize dependencies and the process-local allergen cache."""
        self.db_manager = db_manager
        self.repository = repository if repository is not None else CustomerRepository()
        self.allergen_cache = allergen_cache or AllergenCache(settings.ALLERGEN_CACHE_TTL_MINUTES)

    @transient_database_retry
    def register_customer(self, data: dict) -> dict:
        """Register a customer in one atomic database transaction."""
        try:
            with self.db_manager.transaction() as session:
                existing = self.repository.check_customer_exists_by_email(session, data.get("email"))
                if existing is True:
                    raise CustomerAlreadyExistsException()
                allergens = self._validated_allergens(session, data)
                data["_allergens"] = allergens
                self._derive_flags(data, allergens)
                return self.repository.save_customer(session, data)
        except (CustomerAlreadyExistsException, InvalidAllergenException):
            raise
        except Exception as error:
            raise self._service_error(error) from error

    @transient_database_retry
    def get_active_allergens(self) -> list[dict]:
        """Return ordered active allergen metadata with cache fallback."""
        try:
            cached = self._read_cache()
            if cached is not None:
                return cached
            return self._load_active_allergens()
        except (TransientDatabaseException,):
            raise
        except Exception as error:
            raise self._service_error(error) from error

    def _read_cache(self) -> list[dict] | None:
        """Read cache and treat cache failures as misses."""
        try:
            cached = self.allergen_cache.get()
            if cached is not None:
                logger.info("Active allergens retrieved from cache")
                return cached
            logger.info("Active allergens cache miss; falling back to database")
            return None
        except Exception:
            logger.warning("Allergen cache unavailable; falling back to database")
            logger.info("Active allergens cache read failure; falling back to database")
            return None

    def _load_active_allergens(self) -> list[dict]:
        """Query and repopulate the active-allergen cache."""
        with self.db_manager.transaction() as session:
            allergens = self.repository.get_active_allergens(session)
            response = [self._allergen_payload(item) for item in allergens]
        logger.info("Active allergens retrieved successfully from database")
        try:
            self.allergen_cache.set(response)
        except Exception:
            logger.warning("Allergen cache write failed; database result retained")
        return response

    def _validated_allergens(self, session, data: dict) -> list:
        """Validate normalized submitted codes against active database rows."""
        preferences = data.get("preferences", {})
        codes = preferences.get("allergies", []) if isinstance(preferences, dict) else []
        allergens = self.repository.get_allergens_by_codes(session, codes)
        found = {item.code for item in allergens}
        if any(code not in found for code in codes):
            raise InvalidAllergenException()
        return self._deduplicate_allergens(allergens)

    @staticmethod
    def _deduplicate_allergens(allergens: list) -> list:
        """Return one ORM object per allergen ID/code."""
        unique = {}
        for allergen in allergens:
            unique[allergen.code] = allergen
        return list(unique.values())

    @staticmethod
    def _derive_flags(data: dict, allergens: list) -> None:
        """Derive flags only from server-validated allergen ORM rows."""
        preferences = data.setdefault("preferences", {})
        codes = {allergen.code for allergen in allergens}
        preferences["nut_free"] = bool({"peanut", "tree_nut"} & codes)
        preferences["gluten_free"] = "wheat_gluten" in codes
        preferences["dairy_free"] = "milk" in codes
        preferences["soy_free"] = "soy" in codes

    @staticmethod
    def _allergen_payload(allergen) -> dict:
        """Convert an ORM allergen to public lookup fields."""
        return {"code": allergen.code, "display_name": allergen.display_name,
                "sort_order": allergen.sort_order, "is_active": allergen.is_active}

    @staticmethod
    def _service_error(error: Exception) -> Exception:
        """Convert only transient database exceptions and hide unexpected details."""
        if is_transient_database_error(error):
            return TransientDatabaseException(str(error))
        if isinstance(error, ServiceException):
            return error
        return ServiceException()



