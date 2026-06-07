"""Risk score API endpoints."""

from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.risk_score import RiskScoreResponse
from app.services.risk_service import RiskService

router = APIRouter(prefix="/risk-scores", tags=["Risk Scores"])


@router.get("", response_model=List[RiskScoreResponse])
def list_risk_scores(
    risk_level: Optional[str] = Query(None, description="Low Risk, Medium Risk, High Risk"),
    min_score: Optional[float] = Query(None, ge=0, le=100),
    max_score: Optional[float] = Query(None, ge=0, le=100),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
) -> List[RiskScoreResponse]:
    """List restaurant risk scores."""
    service = RiskService(db)
    return service.list_risk_scores(
        risk_level=risk_level,
        min_score=min_score,
        max_score=max_score,
        skip=skip,
        limit=limit,
    )
