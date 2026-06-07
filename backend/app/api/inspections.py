"""Inspection API endpoints."""

from datetime import date
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.inspection import InspectionDetail, InspectionSummary
from app.services.inspection_service import InspectionService

router = APIRouter(prefix="/inspections", tags=["Inspections"])


@router.get("", response_model=List[InspectionSummary])
def list_inspections(
    restaurant_id: Optional[int] = Query(None),
    result: Optional[str] = Query(None, description="Pass, Fail, Conditional Pass"),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
) -> List[InspectionSummary]:
    """List inspections with optional filters."""
    service = InspectionService(db)
    return service.list_inspections(
        restaurant_id=restaurant_id,
        result=result,
        start_date=start_date,
        end_date=end_date,
        skip=skip,
        limit=limit,
    )


@router.get("/{inspection_id}", response_model=InspectionDetail)
def get_inspection(
    inspection_id: int,
    db: Session = Depends(get_db),
) -> InspectionDetail:
    """Get inspection details with violations."""
    service = InspectionService(db)
    inspection = service.get_inspection(inspection_id)
    if not inspection:
        raise HTTPException(status_code=404, detail="Inspection not found")
    return inspection
