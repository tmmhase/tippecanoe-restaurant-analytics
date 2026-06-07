"""
ML prediction engine for restaurant inspection failure.

Loads trained models and generates predictions stored in the database.
"""

from __future__ import annotations

import json
import sys
from datetime import date, datetime, timezone
from decimal import Decimal
from pathlib import Path
from typing import Any, Dict, List, Optional

import joblib
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from sqlalchemy.orm import sessionmaker

from app.database.session import engine
from app.models.inspection import Inspection
from app.models.prediction import Prediction
from app.models.restaurant import Restaurant
from app.models.violation import Violation
from etl.logger import get_logger

logger = get_logger(__name__)

MODELS_DIR = Path(__file__).resolve().parent / "models"
SessionLocal = sessionmaker(bind=engine)


class PredictionEngine:
    """Generates and persists ML predictions."""

    def __init__(self, model_name: str = "xgboost") -> None:
        self.model_name = self._resolve_model_name(model_name)
        self.model = joblib.load(MODELS_DIR / f"{self.model_name}.joblib")
        self.scaler = joblib.load(MODELS_DIR / "scaler.joblib")
        self.label_encoder = joblib.load(MODELS_DIR / "label_encoder.joblib")
        self.feature_columns: List[str] = joblib.load(MODELS_DIR / "feature_columns.joblib")

    def _resolve_model_name(self, requested: str) -> str:
        """Use best model from metadata if available."""
        metadata_path = MODELS_DIR / "training_metadata.json"
        if metadata_path.exists():
            with open(metadata_path) as f:
                metadata = json.load(f)
            return metadata.get("best_model", requested)
        return requested

    def _build_features(self, db, restaurant: Restaurant) -> Optional[Dict[str, float]]:
        """Build feature vector for a single restaurant."""
        inspections = (
            db.query(Inspection)
            .filter(Inspection.restaurant_id == restaurant.restaurant_id)
            .order_by(Inspection.inspection_date)
            .all()
        )

        if not inspections:
            return None

        fails = sum(1 for i in inspections if i.result == "Fail")
        total_viols = 0
        critical_viols = 0

        for insp in inspections:
            viols = (
                db.query(Violation)
                .filter(Violation.inspection_id == insp.inspection_id)
                .all()
            )
            total_viols += len(viols)
            critical_viols += sum(1 for v in viols if v.critical_flag)

        days_since = (date.today() - inspections[-1].inspection_date).days
        category = restaurant.category or "Food Service"

        try:
            cat_encoded = float(
                self.label_encoder.transform([category])[0]
            )
        except ValueError:
            cat_encoded = 0.0

        return {
            "total_inspections": len(inspections),
            "fail_rate": fails / len(inspections),
            "critical_violations": critical_viols,
            "total_violations": total_viols,
            "days_since_last_inspection": days_since,
            "avg_violations_per_inspection": total_viols / len(inspections),
            "category_encoded": cat_encoded,
        }

    def generate_predictions(self) -> Dict[str, int]:
        """Generate predictions for all restaurants."""
        db = SessionLocal()
        count = 0

        try:
            restaurants = db.query(Restaurant).filter(Restaurant.status == "Open").all()

            for restaurant in restaurants:
                features = self._build_features(db, restaurant)
                if not features:
                    continue

                X = pd.DataFrame([features])[self.feature_columns]

                if self.model_name == "logistic_regression":
                    X_input = self.scaler.transform(X)
                else:
                    X_input = X.values

                failure_prob = float(self.model.predict_proba(X_input)[0][1])
                predicted_result = "Fail" if failure_prob >= 0.5 else "Pass"
                confidence = float(max(failure_prob, 1 - failure_prob))

                prediction = Prediction(
                    restaurant_id=restaurant.restaurant_id,
                    failure_probability=Decimal(str(round(failure_prob, 4))),
                    predicted_result=predicted_result,
                    model_name=self.model_name,
                    model_version="1.0",
                    confidence=Decimal(str(round(confidence, 4))),
                    prediction_date=datetime.now(timezone.utc),
                )
                db.add(prediction)
                count += 1

            db.commit()
            logger.info("Generated %d predictions", count)
            return {"predictions_generated": count}
        finally:
            db.close()


if __name__ == "__main__":
    engine = PredictionEngine()
    print(json.dumps(engine.generate_predictions(), indent=2))
