"""Customer persistence and allergen lookup repository."""

from sqlalchemy import exists, select

from app.models import Allergen, Customer, CustomerPreference, Subscription, WorkflowRun


class CustomerRepository:
    """Provide SQLAlchemy persistence and allergen queries."""

    def save_customer(self, session, data: dict) -> dict:
        """Persist a complete registration in the active transaction."""
        subscription = self._make_subscription(data)
        preferences = CustomerPreference(**self._extract_customer_preferences(data))
        preferences.allergens = list(data.get("_allergens", []))
        workflow_run = self._make_workflow_run()
        customer = self._make_customer(data, subscription, preferences, workflow_run)
        session.add(customer)
        session.flush()
        return self._response(customer, subscription, preferences)

    def check_customer_exists_by_email(self, session, email: str) -> bool:
        """Return whether a customer email already exists."""
        statement = select(exists().where(Customer.email == email))
        return bool(session.scalar(statement))

    def get_active_allergens(self, session) -> list[Allergen]:
        """Fetch active allergens in public sort order."""
        statement = select(Allergen).where(Allergen.is_active.is_(True)).order_by(Allergen.sort_order, Allergen.code)
        return list(session.scalars(statement).all())

    def get_allergens_by_codes(self, session, codes: list[str]) -> list[Allergen]:
        """Fetch active allergen rows for submitted normalized codes."""
        if not codes:
            return []
        statement = select(Allergen).where(Allergen.code.in_(codes), Allergen.is_active.is_(True))
        return list(session.scalars(statement).all())

    @staticmethod
    def _make_subscription(data: dict) -> Subscription:
        """Build a new subscription ORM object."""
        return Subscription(
            plan_name=data.get("plan_name", "Basic - Standard Smoothie Plan"),
            start_date=data.get("start_date"),
            end_date=data.get("end_date"),
        )

    @staticmethod
    def _make_workflow_run() -> WorkflowRun:
        """Build the initial workflow row."""
        return WorkflowRun(status="PENDING", attempt_count=0, validation_errors=None,
                           email_status="PENDING", workflow_type="NEW_REGISTRATION")

    @staticmethod
    def _make_customer(data: dict, subscription, preferences, workflow_run) -> Customer:
        """Build the customer and attach child registrations."""
        return Customer(first_name=data.get("first_name"), middle_name=data.get("middle_name"),
                        last_name=data.get("last_name"), preferred_name=data.get("preferred_name"),
                        email=data.get("email"), subscriptions=[subscription], preferences=[preferences],
                        workflow_runs=[workflow_run])

    @staticmethod
    def _response(customer: Customer, subscription: Subscription, preferences: CustomerPreference) -> dict:
        """Build the internal successful registration payload."""
        return {"customer_id": str(customer.id), "subscription_id": str(subscription.id),
                "subscription_status": subscription.status, "preference_id": str(preferences.id)}

    @staticmethod
    def _extract_customer_preferences(data: dict) -> dict:
        """Extract server-authoritative preference columns."""
        pref = data.get("preferences", {})
        if not isinstance(pref, dict):
            pref = {}
        target = pref.get("calorie_target")
        minimum, maximum = CustomerRepository._calorie_values(target, pref)
        return {"profile_name": pref.get("profile_name", "Default Profile"),
                "days": max(1, min(30, pref.get("days", 7))), "min_calories": minimum,
                "max_calories": maximum, "nut_free": bool(pref.get("nut_free", False)),
                "gluten_free": bool(pref.get("gluten_free", False)),
                "dairy_free": bool(pref.get("dairy_free", False)),
                "soy_free": bool(pref.get("soy_free", False))}

    @staticmethod
    def _calorie_values(target: object, pref: dict) -> tuple[int, int]:
        """Resolve nested target or approved legacy maximum fallback."""
        if isinstance(target, dict):
            return int(target["min"]), int(target["max"])
        maximum = pref.get("max_calories")
        if maximum is None:
            return 100, 500
        return 100, max(100, min(3000, int(maximum)))
