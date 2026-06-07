"""Prediction Pydantic schemas."""

from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict


class PredictionResponse(BaseModel):
    """ML prediction response schema."""

    model_config = ConfigDict(from_attributes=True)

    prediction_id: int
    restaurant_id: int
    failure_probability: Decimal
    predicted_result: str
    model_name: str
    model_version: Optional[str] = None
    confidence: Optional[Decimal] = None
    prediction_date: datetime
    restaurant_name: Optional[str] = None
    city: Optional[str] = None
    risk_score: Optional[float] = None
    risk_level: Optional[str] = None
