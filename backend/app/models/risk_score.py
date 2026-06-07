"""Risk score ORM model."""

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base

if TYPE_CHECKING:
    from app.models.restaurant import Restaurant


class RiskScore(Base):
    """Computed risk assessment for a restaurant (0-100 scale)."""

    __tablename__ = "risk_scores"

    risk_score_id: Mapped[int] = mapped_column(primary_key=True)
    restaurant_id: Mapped[int] = mapped_column(
        ForeignKey("restaurants.restaurant_id", ondelete="CASCADE"),
        unique=True,
        index=True,
    )
    risk_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    risk_level: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    critical_violations_count: Mapped[int] = mapped_column(Integer, default=0)
    repeat_violations_count: Mapped[int] = mapped_column(Integer, default=0)
    recent_failures_count: Mapped[int] = mapped_column(Integer, default=0)
    inspection_count: Mapped[int] = mapped_column(Integer, default=0)
    last_updated: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    restaurant: Mapped["Restaurant"] = relationship(back_populates="risk_score")
