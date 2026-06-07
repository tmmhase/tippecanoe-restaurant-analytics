"""Restaurant query and aggregation service."""

from typing import List, Optional

from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.models.inspection import Inspection
from app.models.restaurant import Restaurant
from app.models.risk_score import RiskScore
from app.schemas.restaurant import RestaurantDetail, RestaurantSummary


class RestaurantService:
    """Encapsulates restaurant data access logic."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def list_restaurants(
        self,
        *,
        city: Optional[str] = None,
        category: Optional[str] = None,
        status: Optional[str] = None,
        search: Optional[str] = None,
        risk_level: Optional[str] = None,
        skip: int = 0,
        limit: int = 50,
    ) -> List[RestaurantSummary]:
        """Return paginated restaurant summaries with computed stats."""
        query = self.db.query(Restaurant).outerjoin(RiskScore)

        if city:
            query = query.filter(Restaurant.city.ilike(f"%{city}%"))
        if category:
            query = query.filter(Restaurant.category.ilike(f"%{category}%"))
        if status:
            query = query.filter(Restaurant.status == status)
        if search:
            query = query.filter(
                Restaurant.name.ilike(f"%{search}%") | Restaurant.address.ilike(f"%{search}%")
            )
        if risk_level:
            query = query.filter(RiskScore.risk_level == risk_level)

        restaurants = query.offset(skip).limit(limit).all()
        return [self._to_summary(r) for r in restaurants]

    def get_restaurant(self, restaurant_id: int) -> Optional[RestaurantDetail]:
        """Return full restaurant detail with inspections."""
        restaurant = (
            self.db.query(Restaurant)
            .options(
                joinedload(Restaurant.inspections).joinedload(Inspection.violations),
                joinedload(Restaurant.risk_score),
            )
            .filter(Restaurant.restaurant_id == restaurant_id)
            .first()
        )
        if not restaurant:
            return None

        from app.schemas.inspection import InspectionSummary

        inspections = [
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
            for i in sorted(restaurant.inspections, key=lambda x: x.inspection_date, reverse=True)
        ]

        return RestaurantDetail(
            restaurant_id=restaurant.restaurant_id,
            establishment_num=restaurant.establishment_num,
            name=restaurant.name,
            address=restaurant.address,
            city=restaurant.city,
            state=restaurant.state,
            zip_code=restaurant.zip_code,
            category=restaurant.category,
            status=restaurant.status,
            latitude=restaurant.latitude,
            longitude=restaurant.longitude,
            opened_date=restaurant.opened_date,
            created_at=restaurant.created_at,
            updated_at=restaurant.updated_at,
            inspections=inspections,
            risk_score=restaurant.risk_score,
        )

    def _to_summary(self, restaurant: Restaurant) -> RestaurantSummary:
        """Build summary with aggregated inspection stats."""
        total = (
            self.db.query(func.count(Inspection.inspection_id))
            .filter(Inspection.restaurant_id == restaurant.restaurant_id)
            .scalar()
            or 0
        )
        pass_count = (
            self.db.query(func.count(Inspection.inspection_id))
            .filter(
                Inspection.restaurant_id == restaurant.restaurant_id,
                Inspection.result == "Pass",
            )
            .scalar()
            or 0
        )
        last_date = (
            self.db.query(func.max(Inspection.inspection_date))
            .filter(Inspection.restaurant_id == restaurant.restaurant_id)
            .scalar()
        )

        pass_rate = round(100.0 * pass_count / total, 2) if total > 0 else None

        return RestaurantSummary(
            restaurant_id=restaurant.restaurant_id,
            establishment_num=restaurant.establishment_num,
            name=restaurant.name,
            address=restaurant.address,
            city=restaurant.city,
            state=restaurant.state,
            zip_code=restaurant.zip_code,
            category=restaurant.category,
            status=restaurant.status,
            latitude=restaurant.latitude,
            longitude=restaurant.longitude,
            total_inspections=total,
            pass_rate=pass_rate,
            risk_score=float(restaurant.risk_score.risk_score) if restaurant.risk_score else None,
            risk_level=restaurant.risk_score.risk_level if restaurant.risk_score else None,
            last_inspection_date=last_date,
        )
