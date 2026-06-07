"""Prediction API endpoints."""

from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.prediction import PredictionResponse
from app.services.prediction_service import PredictionService

router = APIRouter(prefix="/predictions", tags=["Predictions"])


@router.get("", response_model=List[PredictionResponse])
def list_predictions(
    restaurant_id: Optional[int] = Query(None),
    predicted_result: Optional[str] = Query(None),
    min_probability: Optional[float] = Query(None, ge=0, le=1),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
) -> List[PredictionResponse]:
    """List latest ML predictions per restaurant."""
    service = PredictionService(db)
    return service.list_predictions(
        restaurant_id=restaurant_id,
        predicted_result=predicted_result,
        min_probability=min_probability,
        skip=skip,
        limit=limit,
    )
