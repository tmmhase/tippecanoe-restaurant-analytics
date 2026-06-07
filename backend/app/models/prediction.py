"""ML prediction ORM model."""

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING, Optional

from sqlalchemy import DateTime, ForeignKey, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base

if TYPE_CHECKING:
    from app.models.restaurant import Restaurant


class Prediction(Base):
    """ML model prediction for next inspection outcome."""

    __tablename__ = "predictions"

    prediction_id: Mapped[int] = mapped_column(primary_key=True)
    restaurant_id: Mapped[int] = mapped_column(
        ForeignKey("restaurants.restaurant_id", ondelete="CASCADE"), index=True
    )
    failure_probability: Mapped[Decimal] = mapped_column(Numeric(5, 4), nullable=False)
    predicted_result: Mapped[str] = mapped_column(String(50), nullable=False)
    model_name: Mapped[str] = mapped_column(String(100), nullable=False)
    model_version: Mapped[Optional[str]] = mapped_column(String(50))
    confidence: Mapped[Optional[Decimal]] = mapped_column(Numeric(5, 4))
    prediction_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), index=True
    )

    restaurant: Mapped["Restaurant"] = relationship(back_populates="predictions")
