"""
ML model training for restaurant inspection failure prediction.

Trains and evaluates:
- Logistic Regression
- Random Forest
- XGBoost

Saves models to ml/models/ using joblib.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Tuple

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from xgboost import XGBClassifier

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from sqlalchemy.orm import sessionmaker

from app.database.session import engine
from app.models.inspection import Inspection
from app.models.restaurant import Restaurant
from app.models.violation import Violation
from etl.logger import get_logger

logger = get_logger(__name__)

MODELS_DIR = Path(__file__).resolve().parent / "models"
SessionLocal = sessionmaker(bind=engine)


class ModelTrainer:
    """Trains ML models to predict inspection failure."""

    FEATURE_COLUMNS = [
        "total_inspections",
        "fail_rate",
        "critical_violations",
        "total_violations",
        "days_since_last_inspection",
        "avg_violations_per_inspection",
        "category_encoded",
    ]

    def __init__(self) -> None:
        MODELS_DIR.mkdir(parents=True, exist_ok=True)
        self.label_encoder = LabelEncoder()
        self.scaler = StandardScaler()

    def build_feature_matrix(self) -> Tuple[pd.DataFrame, pd.Series]:
        """Build feature matrix from database records."""
        db = SessionLocal()
        try:
            restaurants = db.query(Restaurant).all()
            records: List[Dict[str, Any]] = []

            for restaurant in restaurants:
                inspections = (
                    db.query(Inspection)
                    .filter(Inspection.restaurant_id == restaurant.restaurant_id)
                    .order_by(Inspection.inspection_date)
                    .all()
                )

                if len(inspections) < 2:
                    continue

                for i in range(1, len(inspections)):
                    history = inspections[:i]
                    target_insp = inspections[i]

                    fails = sum(1 for h in history if h.result == "Fail")
                    total_viols = 0
                    critical_viols = 0

                    for h in history:
                        viols = (
                            db.query(Violation)
                            .filter(Violation.inspection_id == h.inspection_id)
                            .all()
                        )
                        total_viols += len(viols)
                        critical_viols += sum(1 for v in viols if v.critical_flag)

                    last_date = history[-1].inspection_date
                    days_since = (target_insp.inspection_date - last_date).days

                    records.append(
                        {
                            "total_inspections": len(history),
                            "fail_rate": fails / len(history),
                            "critical_violations": critical_viols,
                            "total_violations": total_viols,
                            "days_since_last_inspection": days_since,
                            "avg_violations_per_inspection": total_viols / len(history),
                            "category": restaurant.category or "Food Service",
                            "target": 1 if target_insp.result == "Fail" else 0,
                        }
                    )

            df = pd.DataFrame(records)
            if df.empty:
                raise ValueError("Insufficient data to build feature matrix")

            df["category_encoded"] = self.label_encoder.fit_transform(df["category"])
            X = df[self.FEATURE_COLUMNS]
            y = df["target"]
            return X, y
        finally:
            db.close()

    def train_all(self) -> Dict[str, Any]:
        """Train all models and save evaluation metrics."""
        X, y = self.build_feature_matrix()

        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y if y.nunique() > 1 else None
        )

        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)

        models = {
            "logistic_regression": LogisticRegression(max_iter=1000, random_state=42),
            "random_forest": RandomForestClassifier(
                n_estimators=100, max_depth=10, random_state=42
            ),
            "xgboost": XGBClassifier(
                n_estimators=100,
                max_depth=6,
                learning_rate=0.1,
                random_state=42,
                eval_metric="logloss",
            ),
        }

        results = {}
        best_model_name = None
        best_f1 = -1

        for name, model in models.items():
            if name == "logistic_regression":
                model.fit(X_train_scaled, y_train)
                y_pred = model.predict(X_test_scaled)
                y_prob = model.predict_proba(X_test_scaled)[:, 1]
            else:
                model.fit(X_train, y_train)
                y_pred = model.predict(X_test)
                y_prob = model.predict_proba(X_test)[:, 1]

            metrics = self._evaluate(y_test, y_pred, y_prob)
            results[name] = metrics

            model_path = MODELS_DIR / f"{name}.joblib"
            joblib.dump(model, model_path)
            logger.info("Saved %s (F1=%.3f)", model_path, metrics["f1_score"])

            if metrics["f1_score"] > best_f1:
                best_f1 = metrics["f1_score"]
                best_model_name = name

        joblib.dump(self.scaler, MODELS_DIR / "scaler.joblib")
        joblib.dump(self.label_encoder, MODELS_DIR / "label_encoder.joblib")
        joblib.dump(self.FEATURE_COLUMNS, MODELS_DIR / "feature_columns.joblib")

        metadata = {
            "trained_at": datetime.now(timezone.utc).isoformat(),
            "best_model": best_model_name,
            "feature_columns": self.FEATURE_COLUMNS,
            "training_samples": len(X),
            "metrics": results,
        }
        with open(MODELS_DIR / "training_metadata.json", "w") as f:
            json.dump(metadata, f, indent=2)

        return metadata

    def _evaluate(
        self, y_true: pd.Series, y_pred: np.ndarray, y_prob: np.ndarray
    ) -> Dict[str, float]:
        """Compute classification metrics."""
        metrics = {
            "accuracy": round(accuracy_score(y_true, y_pred), 4),
            "precision": round(precision_score(y_true, y_pred, zero_division=0), 4),
            "recall": round(recall_score(y_true, y_pred, zero_division=0), 4),
            "f1_score": round(f1_score(y_true, y_pred, zero_division=0), 4),
        }
        try:
            metrics["roc_auc"] = round(roc_auc_score(y_true, y_prob), 4)
        except ValueError:
            metrics["roc_auc"] = 0.0
        return metrics


if __name__ == "__main__":
    trainer = ModelTrainer()
    print(json.dumps(trainer.train_all(), indent=2))
