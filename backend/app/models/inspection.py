"""Inspection ORM model."""

from datetime import date, datetime
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base

if TYPE_CHECKING:
    from app.models.restaurant import Restaurant
    from app.models.violation import Violation


class Inspection(Base):
    """Represents a health department inspection event."""

    __tablename__ = "inspections"

    inspection_id: Mapped[int] = mapped_column(primary_key=True)
    restaurant_id: Mapped[int] = mapped_column(
        ForeignKey("restaurants.restaurant_id", ondelete="CASCADE"), index=True
    )
    inspection_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    inspection_type: Mapped[str] = mapped_column(String(100), nullable=False)
    event_type: Mapped[Optional[str]] = mapped_column(String(100))
    result: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    priority_count: Mapped[int] = mapped_column(Integer, default=0)
    priority_foundation_count: Mapped[int] = mapped_column(Integer, default=0)
    core_count: Mapped[int] = mapped_column(Integer, default=0)
    no_violations: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    restaurant: Mapped["Restaurant"] = relationship(back_populates="inspections")
    violations: Mapped[List["Violation"]] = relationship(
        back_populates="inspection", cascade="all, delete-orphan"
    )
