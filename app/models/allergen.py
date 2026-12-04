"""SQLAlchemy allergen model."""

from sqlalchemy import Boolean, Column, Integer, String, text
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID

from app.models.base import Base


class Allergen(Base):
    """V004 static allergen lookup model."""

    __tablename__ = "allergens"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    code = Column(String(50), nullable=False, unique=True)
    display_name = Column(String(100), nullable=False)
    sort_order = Column(Integer, nullable=False)
    is_active = Column(Boolean, nullable=False, default=True)

    preferences = relationship(
        "CustomerPreference",
        secondary="customer_preference_allergens",
        back_populates="allergens",
    )
