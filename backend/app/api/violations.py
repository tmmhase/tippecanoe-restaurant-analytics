"""Violation API endpoints."""

from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.violation import ViolationResponse
from app.services.violation_service import ViolationService

router = APIRouter(prefix="/violations", tags=["Violations"])


@router.get("", response_model=List[ViolationResponse])
def list_violations(
    critical_only: bool = Query(False, description="Filter critical violations only"),
    category: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
) -> List[ViolationResponse]:
    """List violations with optional filters."""
    service = ViolationService(db)
    return service.list_violations(
        critical_only=critical_only,
        category=category,
        skip=skip,
        limit=limit,
    )
