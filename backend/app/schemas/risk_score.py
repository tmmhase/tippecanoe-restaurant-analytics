"""Risk score Pydantic schemas."""

from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict


class RiskScoreResponse(BaseModel):
    """Risk score response schema."""

    model_config = ConfigDict(from_attributes=True)

    risk_score_id: int
    restaurant_id: int
    risk_score: Decimal
    risk_level: str
    critical_violations_count: int = 0
    repeat_violations_count: int = 0
    recent_failures_count: int = 0
    inspection_count: int = 0
    last_updated: datetime
    restaurant_name: Optional[str] = None
    city: Optional[str] = None
