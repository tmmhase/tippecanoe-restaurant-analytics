"""Restaurant Pydantic schemas."""

from datetime import date, datetime
from decimal import Decimal
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.inspection import InspectionSummary
from app.schemas.risk_score import RiskScoreResponse


class RestaurantBase(BaseModel):
    """Shared restaurant fields."""

    name: str
    address: str
    city: str
    state: str = "IN"
    zip_code: Optional[str] = None
    category: Optional[str] = None
    status: str = "Open"
    latitude: Optional[Decimal] = None
    longitude: Optional[Decimal] = None


class RestaurantSummary(RestaurantBase):
    """Restaurant list item with summary stats."""

    model_config = ConfigDict(from_attributes=True)

    restaurant_id: int
    establishment_num: Optional[str] = None
    total_inspections: int = 0
    pass_rate: Optional[float] = None
    risk_score: Optional[float] = None
    risk_level: Optional[str] = None
    last_inspection_date: Optional[date] = None


class RestaurantDetail(RestaurantBase):
    """Full restaurant detail with inspection history."""

    model_config = ConfigDict(from_attributes=True)

    restaurant_id: int
    establishment_num: Optional[str] = None
    opened_date: Optional[date] = None
    created_at: datetime
    updated_at: datetime
    inspections: List[InspectionSummary] = Field(default_factory=list)
    risk_score: Optional[RiskScoreResponse] = None
