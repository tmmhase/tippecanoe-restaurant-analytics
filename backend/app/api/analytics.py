"""Analytics API endpoints."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.analytics import (
    HotspotResponse,
    KPIResponse,
    PassRateResponse,
    TopViolationResponse,
    TrendResponse,
)
from app.services.analytics_service import AnalyticsService

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/pass-rates", response_model=PassRateResponse)
def get_pass_rates(db: Session = Depends(get_db)) -> PassRateResponse:
    """Get overall and segmented pass/fail rates."""
    return AnalyticsService(db).get_pass_rates()


@router.get("/top-violations", response_model=TopViolationResponse)
def get_top_violations(
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
) -> TopViolationResponse:
    """Get most common violations."""
    return AnalyticsService(db).get_top_violations(limit=limit)


@router.get("/trends", response_model=TrendResponse)
def get_trends(db: Session = Depends(get_db)) -> TrendResponse:
    """Get compliance trends over time."""
    return AnalyticsService(db).get_trends()


@router.get("/hotspots", response_model=HotspotResponse)
def get_hotspots(
    limit: int = Query(25, ge=1, le=100),
    db: Session = Depends(get_db),
) -> HotspotResponse:
    """Get geographic violation hotspots."""
    return AnalyticsService(db).get_hotspots(limit=limit)


@router.get("/kpis", response_model=KPIResponse)
def get_kpis(db: Session = Depends(get_db)) -> KPIResponse:
    """Get dashboard KPI summary."""
    return AnalyticsService(db).get_kpis()
