"""Tests for customer registration and active-allergen service behavior."""

from psycopg2 import OperationalError
from sqlalchemy.exc import InterfaceError
import pytest

from unittest.mock import MagicMock, patch

from app.exceptions.db_exceptions import TransientDatabaseException
from app.exceptions.service_exceptions import ServiceException
from app.services import CustomerService

@pytest.fixture
def mock_db_manager():
    "Mock database manager for testing."
    manager = MagicMock()
    session_mock = MagicMock()
    manager.transaction.return_value.__enter__.return_value = session_mock
    return manager

@pytest.fixture
def mock_repository():
    "Fixture to mock CustomerRepository."
    return MagicMock()


# Using patch for mocking the sleep function in the retry decorator. Completely disables the wait time during retries. But this is only for testing purposes.
@patch("app.services.CustomerService.register_customer.retry.sleep")
def test_register_customer_success(mock_sleep, mock_db_manager, mock_repository):
    "Test successful customer registration."
    service = CustomerService(db_manager=mock_db_manager, repository=mock_repository)
    mock_repository.save_customer.return_value = {"customer_id": "123", "email": "test@example.com"}
    
    test_data = {"email": "test@example.com", "name": "John Doe"}
    response = service.register_customer(test_data)
    
    assert response["customer_id"] == "123"
    assert mock_repository.save_customer.call_count == 1
    mock_sleep.assert_not_called()
    
@patch("app.services.CustomerService.register_customer.retry.sleep")
def test_register_customer_retry_then_success(mock_sleep, mock_db_manager, mock_repository):
    """
    2. RETRY PATH: Test that transient errors trigger a retry and eventually succeed.
    """
    
    "Test customer registration with retry then success."
    
    service = CustomerService(db_manager=mock_db_manager, repository=mock_repository)
    mock_repository.save_customer.side_effect = [
        OperationalError("Transient database error", None, None),
        InterfaceError("timeout", None, None),
        {"customer_id": "234", "email": "test@example.com"}
    ]
    
    test_data = {"email": "test@example.com", "name": "John Doe"}
    response = service.register_customer(test_data)
    
    assert response["customer_id"] == "234"
    assert mock_repository.save_customer.call_count == 3
    assert mock_sleep.call_count == 2 #Slept between retries
    
@patch("app.services.CustomerService.register_customer.retry.sleep")
def test_register_customer_integrity_error_aborts(mock_sleep, mock_db_manager, mock_repository):
    
    """
    3. INTEGRITY ERROR PATH: Test that unique key / integrity constraints fail immediately 
       without triggering tenacity retries.
    """
    
    service = CustomerService(db_manager=mock_db_manager, repository=mock_repository)
    mock_repository.save_customer.side_effect = Exception("duplicate key value violates unique constraint")
    
    test_data = {"email": "test@example.com", "name": "John Doe"}
    
    with pytest.raises(ServiceException, match="An unexpected error occurred. Please contact the support team."):
        service.register_customer(test_data)
        
    assert mock_repository.save_customer.call_count == 1
    mock_sleep.assert_not_called()
    

@patch("app.services.CustomerService.register_customer.retry.sleep")
def test_register_customer_unexpected_error_raises_service_exception(mock_sleep, mock_db_manager, mock_repository):
    """
    4. UNEXPECTED ERROR PATH: Test that unexpected errors raise a ServiceException immediately.
    """
    service = CustomerService(db_manager=mock_db_manager, repository=mock_repository)
    mock_repository.save_customer.side_effect = RuntimeError("Disk full / memory corrupted")
    
    test_data = {"email": "test@example.com", "name": "John Doe"}
    
    with pytest.raises(ServiceException) as exc_info:
        service.register_customer(test_data)
        
    assert "An unexpected error occurred" in str(exc_info.value)
    assert mock_repository.save_customer.call_count == 1
    mock_sleep.assert_not_called()
    
    
@patch("app.services.CustomerService.register_customer.retry.sleep")    
def test_register_customer_exhaust_retries(mock_sleep, mock_db_manager, mock_repository):
    """Transient registration failures exhaust retries and return 503 domain data."""

    service = CustomerService(db_manager=mock_db_manager, repository=mock_repository)
    mock_repository.save_customer.side_effect = OperationalError("persistent outage")
    
    test_data = {"email": "test@example.com", "name": "John Doe"}
    
    with pytest.raises(TransientDatabaseException) as exc_info:
        service.register_customer(test_data)
        
    assert mock_repository.save_customer.call_count == 3
    assert "persistent outage" in str(exc_info.value)
    assert mock_sleep.call_count == 2 #Slept between retries
def test_derived_allergy_flags(mock_db_manager, mock_repository):
    """Only approved mappings derive preference flags."""
    service = CustomerService(db_manager=mock_db_manager, repository=mock_repository)
    mock_repository.check_customer_exists_by_email.return_value = False
    mock_repository.get_allergens_by_codes.return_value = [MagicMock(code=code) for code in ("peanut", "wheat_gluten", "milk", "soy")]
    mock_repository.save_customer.side_effect = lambda session, data: data
    data = {
        "email": "flags@example.com", "name": "Ada Lovelace",
        "preferences": {"allergies": ["peanut", "wheat_gluten", "milk", "soy"]},
    }
    response = service.register_customer(data)
    assert response["preferences"]["nut_free"] is True
    assert response["preferences"]["gluten_free"] is True
    assert response["preferences"]["dairy_free"] is True
    assert response["preferences"]["soy_free"] is True


def test_peanut_derives_nut_free(mock_db_manager, mock_repository):
    """Canonical peanut alone derives only the nut exclusion."""
    service = CustomerService(db_manager=mock_db_manager, repository=mock_repository)
    mock_repository.check_customer_exists_by_email.return_value = False
    mock_repository.get_allergens_by_codes.return_value = [MagicMock(code="peanut")]
    mock_repository.save_customer.side_effect = lambda session, data: data
    data = {
        "email": "peanut@example.com",
        "preferences": {"allergies": ["peanut"]},
    }
    response = service.register_customer(data)
    preferences = response["preferences"]
    assert preferences["nut_free"] is True
    assert preferences["gluten_free"] is False
    assert preferences["dairy_free"] is False
    assert preferences["soy_free"] is False


def test_flag_only_request_is_ignored(mock_db_manager, mock_repository):
    """Legacy booleans cannot create allergies or derived true flags."""
    service = CustomerService(db_manager=mock_db_manager, repository=mock_repository)
    mock_repository.check_customer_exists_by_email.return_value = False
    mock_repository.get_allergens_by_codes.return_value = []
    mock_repository.save_customer.side_effect = lambda session, data: data
    data = {
        "email": "legacy@example.com",
        "preferences": {"allergies": [], "nut_free": True, "gluten_free": True,
                        "dairy_free": True, "soy_free": True},
    }
    response = service.register_customer(data)
    preferences = response["preferences"]
    assert preferences["nut_free"] is False
    assert preferences["gluten_free"] is False
    assert preferences["dairy_free"] is False
    assert preferences["soy_free"] is False
    assert response["_allergens"] == []


def test_inactive_or_unknown_allergen_fails_before_persistence(
    mock_db_manager, mock_repository
) -> None:
    """A code absent from active server rows is rejected."""
    from app.exceptions.custom_exceptions import InvalidAllergenException
    service = CustomerService(db_manager=mock_db_manager, repository=mock_repository)
    mock_repository.check_customer_exists_by_email.return_value = False
    mock_repository.get_allergens_by_codes.return_value = []
    data = {
        "email": "inactive@example.com",
        "preferences": {"allergies": ["inactive_code"]},
    }
    with pytest.raises(InvalidAllergenException):
        service.register_customer(data)
    mock_repository.save_customer.assert_not_called()


def test_unknown_allergen_fails_before_persistence(mock_db_manager, mock_repository):
    """Unknown allergen codes stop registration without retry or save."""
    from app.exceptions.custom_exceptions import InvalidAllergenException
    service = CustomerService(db_manager=mock_db_manager, repository=mock_repository)
    mock_repository.check_customer_exists_by_email.return_value = False
    mock_repository.get_allergens_by_codes.return_value = [MagicMock(code=code) for code in ("peanut", "wheat_gluten", "milk", "soy")]
    data = {"email": "unknown@example.com", "name": "Ada Lovelace",
            "preferences": {"allergies": ["unknown"]}}
    with pytest.raises(InvalidAllergenException):
        service.register_customer(data)
    mock_repository.save_customer.assert_not_called()


@patch("app.services.logger")
def test_cache_hit_skips_database(mock_logger, mock_db_manager, mock_repository):
    """A cache hit avoids a repository lookup."""
    from app.allergen_cache import AllergenCache
    cache = AllergenCache(ttl_minutes=5)
    cache.set([{"code": "milk", "display_name": "Milk", "sort_order": 1, "is_active": True}])
    service = CustomerService(db_manager=mock_db_manager, repository=mock_repository, allergen_cache=cache)
    assert service.get_active_allergens()[0]["code"] == "milk"
    mock_repository.get_active_allergens.assert_not_called()
    mock_logger.info.assert_called_with("Active allergens retrieved from cache")
    assert not mock_logger.warning.called
    logged = " ".join(str(call) for call in mock_logger.info.call_args_list)
    assert "milk" not in logged


@patch("app.services.logger")
def test_cache_miss_falls_back_to_database(mock_logger, mock_db_manager, mock_repository):
    """A cache miss queries DB and repopulates cache."""
    from app.allergen_cache import AllergenCache
    allergen = MagicMock(code="soy", display_name="Soy", sort_order=4, is_active=True)
    mock_repository.get_active_allergens.return_value = [allergen]
    cache = AllergenCache(ttl_minutes=5)
    service = CustomerService(db_manager=mock_db_manager, repository=mock_repository, allergen_cache=cache)
    assert service.get_active_allergens()[0]["code"] == "soy"
    assert cache.get()[0]["code"] == "soy"
    mock_repository.get_active_allergens.assert_called_once()
    mock_logger.info.assert_any_call("Active allergens cache miss; falling back to database")
    mock_logger.info.assert_any_call("Active allergens retrieved successfully from database")
    logged = " ".join(str(call) for call in mock_logger.info.call_args_list)
    assert "soy" not in logged


@patch("app.services.logger")
def test_cache_failure_falls_back_to_database(mock_logger, mock_db_manager, mock_repository):
    """A cache read failure is treated as a miss and DB data is retained."""
    from app.allergen_cache import AllergenCache
    cache = AllergenCache(ttl_minutes=5)
    cache.get = MagicMock(side_effect=RuntimeError("cache detail"))
    allergen = MagicMock(code="milk", display_name="Milk", sort_order=2, is_active=True)
    mock_repository.get_active_allergens.return_value = [allergen]
    service = CustomerService(db_manager=mock_db_manager, repository=mock_repository, allergen_cache=cache)
    assert service.get_active_allergens()[0]["code"] == "milk"
    mock_repository.get_active_allergens.assert_called_once()
    mock_logger.warning.assert_called_once_with(
        "Allergen cache unavailable; falling back to database"
    )
    mock_logger.info.assert_any_call(
        "Active allergens cache read failure; falling back to database"
    )
    mock_logger.info.assert_any_call("Active allergens retrieved successfully from database")
    logged = " ".join(
        str(call) for call in
        [*mock_logger.info.call_args_list, *mock_logger.warning.call_args_list]
    )
    assert "cache detail" not in logged
    assert "milk" not in logged

