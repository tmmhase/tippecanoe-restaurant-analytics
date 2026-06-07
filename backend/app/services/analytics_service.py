"""Analytics computation and query service."""

from datetime import date
from typing import Any, Dict, List, Optional

from sqlalchemy import case, extract, func
from sqlalchemy.orm import Session

from app.models.inspection import Inspection
from app.models.restaurant import Restaurant
from app.models.risk_score import RiskScore
from app.models.violation import Violation
from app.schemas.analytics import (
    HotspotResponse,
    KPIResponse,
    PassRateResponse,
    TopViolationResponse,
    TrendResponse,
)


class AnalyticsService:
    """Computes and serves analytics metrics."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def get_pass_rates(self) -> PassRateResponse:
        """Calculate overall and segmented pass/fail rates."""
        total = self.db.query(func.count(Inspection.inspection_id)).scalar() or 0
        passes = (
            self.db.query(func.count(Inspection.inspection_id))
            .filter(Inspection.result == "Pass")
            .scalar()
            or 0
        )
        failures = (
            self.db.query(func.count(Inspection.inspection_id))
            .filter(Inspection.result == "Fail")
            .scalar()
            or 0
        )

        by_city = self._pass_rate_by_dimension("city")
        by_category = self._pass_rate_by_dimension("category")

        return PassRateResponse(
            overall_pass_rate=round(100.0 * passes / total, 2) if total else 0.0,
            overall_failure_rate=round(100.0 * failures / total, 2) if total else 0.0,
            total_inspections=total,
            total_passes=passes,
            total_failures=failures,
            by_city=by_city,
            by_category=by_category,
        )

    def get_top_violations(self, limit: int = 20) -> TopViolationResponse:
        """Return most common violations."""
        rows = (
            self.db.query(
                Violation.violation_description,
                Violation.violation_category,
                func.count(Violation.violation_id).label("count"),
                func.sum(case((Violation.critical_flag.is_(True), 1), else_=0)).label("critical"),
            )
            .group_by(Violation.violation_description, Violation.violation_category)
            .order_by(func.count(Violation.violation_id).desc())
            .limit(limit)
            .all()
        )

        total = self.db.query(func.count(Violation.violation_id)).scalar() or 0
        critical = (
            self.db.query(func.count(Violation.violation_id))
            .filter(Violation.critical_flag.is_(True))
            .scalar()
            or 0
        )

        violations = [
            {
                "description": r.violation_description,
                "category": r.violation_category,
                "count": r.count,
                "critical_count": int(r.critical or 0),
            }
            for r in rows
        ]

        return TopViolationResponse(
            violations=violations,
            total_violations=total,
            critical_violations=critical,
            critical_rate=round(100.0 * critical / total, 2) if total else 0.0,
        )

    def get_trends(self) -> TrendResponse:
        """Return monthly compliance trends."""
        rows = (
            self.db.query(
                extract("year", Inspection.inspection_date).label("year"),
                extract("month", Inspection.inspection_date).label("month"),
                func.count(Inspection.inspection_id).label("total"),
                func.sum(case((Inspection.result == "Pass", 1), else_=0)).label("passes"),
                func.sum(case((Inspection.result == "Fail", 1), else_=0)).label("failures"),
            )
            .group_by("year", "month")
            .order_by("year", "month")
            .all()
        )

        trends = [
            {
                "period": f"{int(r.year)}-{int(r.month):02d}",
                "year": int(r.year),
                "month": int(r.month),
                "total_inspections": r.total,
                "passes": int(r.passes or 0),
                "failures": int(r.failures or 0),
                "pass_rate": round(100.0 * int(r.passes or 0) / r.total, 2) if r.total else 0,
            }
            for r in rows
        ]

        years = (
            self.db.query(extract("year", Inspection.inspection_date).label("year"))
            .distinct()
            .count()
        )
        total_inspections = self.db.query(func.count(Inspection.inspection_id)).scalar() or 0
        avg_per_year = round(total_inspections / years, 2) if years else 0.0

        improvement = None
        if len(trends) >= 2:
            first_rate = trends[0]["pass_rate"]
            last_rate = trends[-1]["pass_rate"]
            improvement = round(last_rate - first_rate, 2)

        return TrendResponse(
            trends=trends,
            avg_inspections_per_year=avg_per_year,
            compliance_improvement_pct=improvement,
        )

    def get_hotspots(self, limit: int = 25) -> HotspotResponse:
        """Return geographic violation hotspots by zip code."""
        rows = (
            self.db.query(
                Restaurant.zip_code,
                Restaurant.city,
                func.avg(Restaurant.latitude).label("latitude"),
                func.avg(Restaurant.longitude).label("longitude"),
                func.count(func.distinct(Restaurant.restaurant_id)).label("restaurants"),
                func.count(Violation.violation_id).label("violations"),
                func.sum(case((Violation.critical_flag.is_(True), 1), else_=0)).label("critical"),
            )
            .join(Inspection, Restaurant.restaurant_id == Inspection.restaurant_id)
            .join(Violation, Inspection.inspection_id == Violation.inspection_id)
            .filter(Restaurant.latitude.isnot(None), Restaurant.longitude.isnot(None))
            .group_by(Restaurant.zip_code, Restaurant.city)
            .order_by(func.count(Violation.violation_id).desc())
            .limit(limit)
            .all()
        )

        hotspots = [
            {
                "zip_code": r.zip_code,
                "city": r.city,
                "latitude": float(r.latitude) if r.latitude else None,
                "longitude": float(r.longitude) if r.longitude else None,
                "restaurant_count": r.restaurants,
                "total_violations": r.violations,
                "critical_violations": int(r.critical or 0),
                "violations_per_restaurant": round(r.violations / r.restaurants, 2)
                if r.restaurants
                else 0,
            }
            for r in rows
        ]

        return HotspotResponse(hotspots=hotspots, total_locations=len(hotspots))

    def get_kpis(self) -> KPIResponse:
        """Return dashboard KPI summary."""
        open_restaurants = (
            self.db.query(func.count(Restaurant.restaurant_id))
            .filter(Restaurant.status == "Open")
            .scalar()
            or 0
        )
        total_inspections = self.db.query(func.count(Inspection.inspection_id)).scalar() or 0
        passes = (
            self.db.query(func.count(Inspection.inspection_id))
            .filter(Inspection.result == "Pass")
            .scalar()
            or 0
        )
        critical = (
            self.db.query(func.count(Violation.violation_id))
            .filter(Violation.critical_flag.is_(True))
            .scalar()
            or 0
        )
        avg_risk = self.db.query(func.avg(RiskScore.risk_score)).scalar()
        high_risk = (
            self.db.query(func.count(RiskScore.risk_score_id))
            .filter(RiskScore.risk_level == "High Risk")
            .scalar()
            or 0
        )

        repeat_offenders = self._count_repeat_offenders()

        return KPIResponse(
            open_restaurants=open_restaurants,
            total_inspections=total_inspections,
            overall_pass_rate=round(100.0 * passes / total_inspections, 2)
            if total_inspections
            else 0.0,
            critical_violations=critical,
            avg_risk_score=round(float(avg_risk), 2) if avg_risk else None,
            high_risk_count=high_risk,
            repeat_offenders=repeat_offenders,
        )

    def _pass_rate_by_dimension(self, dimension: str) -> List[Dict[str, Any]]:
        """Compute pass rates grouped by city or category."""
        if dimension == "city":
            group_col = Restaurant.city
        else:
            group_col = Restaurant.category

        rows = (
            self.db.query(
                group_col.label("dimension"),
                func.count(Inspection.inspection_id).label("total"),
                func.sum(case((Inspection.result == "Pass", 1), else_=0)).label("passes"),
            )
            .join(Inspection, Restaurant.restaurant_id == Inspection.restaurant_id)
            .group_by(group_col)
            .order_by(func.count(Inspection.inspection_id).desc())
            .all()
        )

        return [
            {
                dimension: r.dimension,
                "total_inspections": r.total,
                "passes": int(r.passes or 0),
                "pass_rate": round(100.0 * int(r.passes or 0) / r.total, 2) if r.total else 0,
            }
            for r in rows
            if r.dimension
        ]

    def _count_repeat_offenders(self) -> int:
        """Count restaurants with 2+ failed inspections."""
        subq = (
            self.db.query(Inspection.restaurant_id)
            .filter(Inspection.result == "Fail")
            .group_by(Inspection.restaurant_id)
            .having(func.count(Inspection.inspection_id) >= 2)
            .subquery()
        )
        return self.db.query(func.count()).select_from(subq).scalar() or 0
