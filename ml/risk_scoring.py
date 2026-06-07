"""
Restaurant Risk Scoring Engine.

Computes a 0-100 risk score based on:
- Critical violations
- Repeat violations
- Recent failures
- Inspection history

Risk Levels:
  90-100 = Low Risk
  70-89  = Medium Risk
  Below 70 = High Risk
"""

from __future__ import annotations

import sys
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload, sessionmaker

from app.database.session import engine
from app.models.inspection import Inspection
from app.models.restaurant import Restaurant
from app.models.risk_score import RiskScore
from app.models.violation import Violation
from etl.logger import get_logger

logger = get_logger(__name__)

SessionLocal = sessionmaker(bind=engine)


class RiskScoringEngine:
    """Computes and persists restaurant risk scores."""

    WEIGHTS = {
        "critical_violations": 0.35,
        "repeat_violations": 0.25,
        "recent_failures": 0.25,
        "inspection_history": 0.15,
    }

    def compute_all_scores(self) -> Dict[str, int]:
        """Compute risk scores for all restaurants."""
        db = SessionLocal()
        try:
            restaurants = db.query(Restaurant).all()
            updated = 0

            for restaurant in restaurants:
                score_data = self._compute_restaurant_score(db, restaurant.restaurant_id)
                self._upsert_score(db, restaurant.restaurant_id, score_data)
                updated += 1

            db.commit()
            logger.info("Updated risk scores for %d restaurants", updated)
            return {"restaurants_scored": updated}
        finally:
            db.close()

    def _compute_restaurant_score(self, db: Session, restaurant_id: int) -> Dict:
        """Calculate risk score components for one restaurant."""
        inspections = (
            db.query(Inspection)
            .filter(Inspection.restaurant_id == restaurant_id)
            .order_by(Inspection.inspection_date.desc())
            .all()
        )

        inspection_count = len(inspections)

        critical_count = (
            db.query(func.count(Violation.violation_id))
            .join(Inspection)
            .filter(
                Inspection.restaurant_id == restaurant_id,
                Violation.critical_flag.is_(True),
            )
            .scalar()
            or 0
        )

        repeat_count = self._count_repeat_violations(db, restaurant_id)

        six_months_ago = date.today() - timedelta(days=180)
        recent_failures = sum(
            1
            for i in inspections
            if i.result == "Fail" and i.inspection_date >= six_months_ago
        )

        critical_penalty = min(critical_count * 8, 40)
        repeat_penalty = min(repeat_count * 5, 25)
        failure_penalty = min(recent_failures * 15, 30)
        history_bonus = min(inspection_count * 2, 15)

        raw_score = 100 - critical_penalty - repeat_penalty - failure_penalty + (
            history_bonus if inspection_count >= 3 else 0
        )
        risk_score = max(0, min(100, raw_score))

        if risk_score >= 90:
            risk_level = "Low Risk"
        elif risk_score >= 70:
            risk_level = "Medium Risk"
        else:
            risk_level = "High Risk"

        return {
            "risk_score": risk_score,
            "risk_level": risk_level,
            "critical_violations_count": critical_count,
            "repeat_violations_count": repeat_count,
            "recent_failures_count": recent_failures,
            "inspection_count": inspection_count,
        }

    def _count_repeat_violations(self, db: Session, restaurant_id: int) -> int:
        """Count violations that appear more than once for a restaurant."""
        rows = (
            db.query(Violation.violation_description, func.count(Violation.violation_id))
            .join(Inspection)
            .filter(Inspection.restaurant_id == restaurant_id)
            .group_by(Violation.violation_description)
            .having(func.count(Violation.violation_id) > 1)
            .all()
        )
        return sum(count - 1 for _, count in rows)

    def _upsert_score(self, db: Session, restaurant_id: int, data: Dict) -> None:
        """Insert or update risk score record."""
        existing = (
            db.query(RiskScore)
            .filter(RiskScore.restaurant_id == restaurant_id)
            .first()
        )

        score_data = {
            "restaurant_id": restaurant_id,
            "risk_score": Decimal(str(round(data["risk_score"], 2))),
            "risk_level": data["risk_level"],
            "critical_violations_count": data["critical_violations_count"],
            "repeat_violations_count": data["repeat_violations_count"],
            "recent_failures_count": data["recent_failures_count"],
            "inspection_count": data["inspection_count"],
        }

        if existing:
            for key, value in score_data.items():
                if key != "restaurant_id":
                    setattr(existing, key, value)
        else:
            db.add(RiskScore(**score_data))


if __name__ == "__main__":
    engine = RiskScoringEngine()
    print(engine.compute_all_scores())
