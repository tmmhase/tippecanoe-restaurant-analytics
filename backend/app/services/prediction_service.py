"""ML prediction query service."""

from typing import List, Optional

from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.models.prediction import Prediction
from app.models.restaurant import Restaurant
from app.models.risk_score import RiskScore
from app.schemas.prediction import PredictionResponse


class PredictionService:
    """Encapsulates prediction data access logic."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def list_predictions(
        self,
        *,
        restaurant_id: Optional[int] = None,
        predicted_result: Optional[str] = None,
        min_probability: Optional[float] = None,
        skip: int = 0,
        limit: int = 50,
    ) -> List[PredictionResponse]:
        """Return latest predictions per restaurant."""
        subq = (
            self.db.query(
                Prediction.restaurant_id,
                func.max(Prediction.prediction_date).label("max_date"),
            )
            .group_by(Prediction.restaurant_id)
            .subquery()
        )

        query = (
            self.db.query(Prediction)
            .join(
                subq,
                (Prediction.restaurant_id == subq.c.restaurant_id)
                & (Prediction.prediction_date == subq.c.max_date),
            )
            .options(
                joinedload(Prediction.restaurant).joinedload(Restaurant.risk_score)
            )
        )

        if restaurant_id:
            query = query.filter(Prediction.restaurant_id == restaurant_id)
        if predicted_result:
            query = query.filter(Prediction.predicted_result == predicted_result)
        if min_probability is not None:
            query = query.filter(Prediction.failure_probability >= min_probability)

        predictions = (
            query.order_by(Prediction.failure_probability.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

        results = []
        for p in predictions:
            resp = PredictionResponse.model_validate(p)
            if p.restaurant:
                resp.restaurant_name = p.restaurant.name
                resp.city = p.restaurant.city
                if p.restaurant.risk_score:
                    resp.risk_score = float(p.restaurant.risk_score.risk_score)
                    resp.risk_level = p.restaurant.risk_score.risk_level
            results.append(resp)
        return results
