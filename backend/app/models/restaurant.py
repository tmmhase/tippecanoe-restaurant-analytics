"""Restaurant ORM model."""

from datetime import date, datetime
from decimal import Decimal
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import Date, DateTime, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base

if TYPE_CHECKING:
    from app.models.inspection import Inspection
    from app.models.prediction import Prediction
    from app.models.risk_score import RiskScore


class Restaurant(Base):
    """Represents a food establishment in Tippecanoe County."""

    __tablename__ = "restaurants"

    restaurant_id: Mapped[int] = mapped_column(primary_key=True)
    establishment_num: Mapped[Optional[str]] = mapped_column(String(50), unique=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    address: Mapped[str] = mapped_column(String(500), nullable=False)
    city: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    state: Mapped[str] = mapped_column(String(2), default="IN")
    zip_code: Mapped[Optional[str]] = mapped_column(String(10), index=True)
    category: Mapped[Optional[str]] = mapped_column(String(100), index=True)
    status: Mapped[str] = mapped_column(String(50), default="Open", index=True)
    latitude: Mapped[Optional[Decimal]] = mapped_column(Numeric(10, 7))
    longitude: Mapped[Optional[Decimal]] = mapped_column(Numeric(10, 7))
    opened_date: Mapped[Optional[date]] = mapped_column(Date)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    inspections: Mapped[List["Inspection"]] = relationship(
        back_populates="restaurant", cascade="all, delete-orphan"
    )
    risk_score: Mapped[Optional["RiskScore"]] = relationship(
        back_populates="restaurant", uselist=False, cascade="all, delete-orphan"
    )
    predictions: Mapped[List["Prediction"]] = relationship(
        back_populates="restaurant", cascade="all, delete-orphan"
    )
