"""Inspection query service."""

from datetime import date
from typing import List, Optional

from sqlalchemy.orm import Session, joinedload

from app.models.inspection import Inspection
from app.models.restaurant import Restaurant
from app.schemas.inspection import InspectionDetail, InspectionSummary


class InspectionService:
    """Encapsulates inspection data access logic."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def list_inspections(
        self,
        *,
        restaurant_id: Optional[int] = None,
        result: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        skip: int = 0,
        limit: int = 50,
    ) -> List[InspectionSummary]:
        """Return paginated inspection summaries."""
        query = self.db.query(Inspection).options(joinedload(Inspection.violations))

        if restaurant_id:
            query = query.filter(Inspection.restaurant_id == restaurant_id)
        if result:
            query = query.filter(Inspection.result == result)
        if start_date:
            query = query.filter(Inspection.inspection_date >= start_date)
        if end_date:
            query = query.filter(Inspection.inspection_date <= end_date)

        inspections = (
            query.order_by(Inspection.inspection_date.desc()).offset(skip).limit(limit).all()
        )

        return [
            InspectionSummary(
                inspection_id=i.inspection_id,
                restaurant_id=i.restaurant_id,
                inspection_date=i.inspection_date,
                inspection_type=i.inspection_type,
                event_type=i.event_type,
                result=i.result,
                priority_count=i.priority_count,
                priority_foundation_count=i.priority_foundation_count,
                core_count=i.core_count,
                no_violations=i.no_violations,
                violation_count=len(i.violations),
            )
            for i in inspections
        ]

    def get_inspection(self, inspection_id: int) -> Optional[InspectionDetail]:
        """Return full inspection detail with violations."""
        inspection = (
            self.db.query(Inspection)
            .options(
                joinedload(Inspection.violations),
                joinedload(Inspection.restaurant),
            )
            .filter(Inspection.inspection_id == inspection_id)
            .first()
        )
        if not inspection:
            return None

        from app.schemas.violation import ViolationResponse

        return InspectionDetail(
            inspection_id=inspection.inspection_id,
            restaurant_id=inspection.restaurant_id,
            inspection_date=inspection.inspection_date,
            inspection_type=inspection.inspection_type,
            event_type=inspection.event_type,
            result=inspection.result,
            priority_count=inspection.priority_count,
            priority_foundation_count=inspection.priority_foundation_count,
            core_count=inspection.core_count,
            no_violations=inspection.no_violations,
            violation_count=len(inspection.violations),
            created_at=inspection.created_at,
            violations=[ViolationResponse.model_validate(v) for v in inspection.violations],
            restaurant_name=inspection.restaurant.name if inspection.restaurant else None,
        )
