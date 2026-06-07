"""Violation query service."""

from typing import List, Optional

from sqlalchemy.orm import Session, joinedload

from app.models.inspection import Inspection
from app.models.violation import Violation
from app.schemas.violation import ViolationResponse


class ViolationService:
    """Encapsulates violation data access logic."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def list_violations(
        self,
        *,
        critical_only: bool = False,
        category: Optional[str] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[ViolationResponse]:
        """Return paginated violations with restaurant context."""
        query = (
            self.db.query(Violation)
            .options(joinedload(Violation.inspection).joinedload(Inspection.restaurant))
            .join(Inspection)
        )

        if critical_only:
            query = query.filter(Violation.critical_flag.is_(True))
        if category:
            query = query.filter(Violation.violation_category.ilike(f"%{category}%"))

        violations = query.order_by(Violation.created_at.desc()).offset(skip).limit(limit).all()

        results = []
        for v in violations:
            resp = ViolationResponse.model_validate(v)
            if v.inspection and v.inspection.restaurant:
                resp.restaurant_name = v.inspection.restaurant.name
                resp.inspection_date = str(v.inspection.inspection_date)
            results.append(resp)
        return results
