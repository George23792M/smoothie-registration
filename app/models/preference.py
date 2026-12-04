"""SQLAlchemy customer preference model."""

from sqlalchemy import UUID, Boolean, Column, ForeignKey, Integer, String, Table, UniqueConstraint, text
from sqlalchemy.orm import relationship

from app.models.base import Base

customer_preference_allergens = Table(
    "customer_preference_allergens",
    Base.metadata,
    Column("id", UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")),
    Column("customer_preference_id", UUID(as_uuid=True), ForeignKey("customer_preferences.id", ondelete="CASCADE"), nullable=False),
    Column("allergen_id", UUID(as_uuid=True), ForeignKey("allergens.id", ondelete="RESTRICT"), nullable=False),
    UniqueConstraint("customer_preference_id", "allergen_id", name="uq_customer_preference_allergen"),
)


class CustomerPreference(Base):
    """Customer preference row, including V004 calorie bounds."""

    __tablename__ = "customer_preferences"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    customer_id = Column(UUID(as_uuid=True), ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    profile_name = Column(String(100), nullable=False, default="Default Profile")
    days = Column(Integer, nullable=False, default=7)
    min_calories = Column(Integer, nullable=True)
    max_calories = Column(Integer, nullable=False, default=500)
    nut_free = Column(Boolean, default=False)
    gluten_free = Column(Boolean, default=False)
    dairy_free = Column(Boolean, default=False)
    soy_free = Column(Boolean, default=False)
    cre_ts = Column(String, server_default=text("CURRENT_TIMESTAMP"), nullable=False)
    updt_ts = Column(String, server_default=text("CURRENT_TIMESTAMP"), onupdate=text("CURRENT_TIMESTAMP"), nullable=True)

    customer = relationship("Customer", back_populates="preferences")
    allergens = relationship("Allergen", secondary=customer_preference_allergens, back_populates="preferences")
