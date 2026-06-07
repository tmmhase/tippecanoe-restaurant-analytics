"""Inspection Pydantic schemas."""

from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.violation import ViolationResponse


class InspectionSummary(BaseModel):
    """Inspection list item."""

    model_config = ConfigDict(from_attributes=True)

    inspection_id: int
    restaurant_id: int
    inspection_date: date
    inspection_type: str
    event_type: Optional[str] = None
    result: str
    priority_count: int = 0
    priority_foundation_count: int = 0
    core_count: int = 0
    no_violations: bool = False
    violation_count: int = 0


class InspectionDetail(InspectionSummary):
    """Full inspection with violations."""

    created_at: datetime
    violations: List[ViolationResponse] = Field(default_factory=list)
    restaurant_name: Optional[str] = None
