"""Violation Pydantic schemas."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class ViolationResponse(BaseModel):
    """Violation response schema."""

    model_config = ConfigDict(from_attributes=True)

    violation_id: int
    inspection_id: int
    violation_code: Optional[str] = None
    violation_description: str
    violation_category: Optional[str] = None
    critical_flag: bool = False
    corrected_on_site: bool = False
    created_at: datetime
    restaurant_name: Optional[str] = None
    inspection_date: Optional[str] = None
