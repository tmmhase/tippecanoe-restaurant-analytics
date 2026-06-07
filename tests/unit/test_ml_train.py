"""Unit tests for ML training utilities."""

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score

from ml.train import ModelTrainer


class TestModelTrainer:
    def test_evaluate_metrics(self):
        trainer = ModelTrainer()
        y_true = pd.Series([0, 1, 0, 1, 1])
        y_pred = np.array([0, 1, 0, 0, 1])
        y_prob = np.array([0.1, 0.9, 0.2, 0.4, 0.8])

        metrics = trainer._evaluate(y_true, y_pred, y_prob)
        assert "accuracy" in metrics
        assert "precision" in metrics
        assert "recall" in metrics
        assert "f1_score" in metrics
        assert "roc_auc" in metrics
        assert 0 <= metrics["accuracy"] <= 1

    def test_feature_columns_defined(self):
        trainer = ModelTrainer()
        assert "total_inspections" in trainer.FEATURE_COLUMNS
        assert "fail_rate" in trainer.FEATURE_COLUMNS
        assert len(trainer.FEATURE_COLUMNS) == 7
