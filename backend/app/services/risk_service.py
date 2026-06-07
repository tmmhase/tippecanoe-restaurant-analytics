"""Risk score query service."""

from typing import List, Optional

from sqlalchemy.orm import Session, joinedload

from app.models.restaurant import Restaurant
from app.models.risk_score import RiskScore
from app.schemas.risk_score import RiskScoreResponse


class RiskService:
    """Encapsulates risk score data access logic."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def list_risk_scores(
        self,
        *,
        risk_level: Optional[str] = None,
        min_score: Optional[float] = None,
        max_score: Optional[float] = None,
        skip: int = 0,
        limit: int = 50,
    ) -> List[RiskScoreResponse]:
        """Return paginated risk scores."""
        query = (
            self.db.query(RiskScore)
            .options(joinedload(RiskScore.restaurant))
            .join(Restaurant)
        )

        if risk_level:
            query = query.filter(RiskScore.risk_level == risk_level)
        if min_score is not None:
            query = query.filter(RiskScore.risk_score >= min_score)
        if max_score is not None:
            query = query.filter(RiskScore.risk_score <= max_score)

        scores = (
            query.order_by(RiskScore.risk_score.asc()).offset(skip).limit(limit).all()
        )

        results = []
        for rs in scores:
            resp = RiskScoreResponse.model_validate(rs)
            if rs.restaurant:
                resp.restaurant_name = rs.restaurant.name
                resp.city = rs.restaurant.city
            results.append(resp)
        return results
