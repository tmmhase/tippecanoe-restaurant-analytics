"""Violation ORM model."""

from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base

if TYPE_CHECKING:
    from app.models.inspection import Inspection


class Violation(Base):
    """Represents a specific violation found during an inspection."""

    __tablename__ = "violations"

    violation_id: Mapped[int] = mapped_column(primary_key=True)
    inspection_id: Mapped[int] = mapped_column(
        ForeignKey("inspections.inspection_id", ondelete="CASCADE"), index=True
    )
    violation_code: Mapped[Optional[str]] = mapped_column(String(50), index=True)
    violation_description: Mapped[str] = mapped_column(Text, nullable=False)
    violation_category: Mapped[Optional[str]] = mapped_column(String(100), index=True)
    critical_flag: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    corrected_on_site: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    inspection: Mapped["Inspection"] = relationship(back_populates="violations")
