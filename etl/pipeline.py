"""
ETL pipeline orchestrator.

Workflow: Raw Data → Clean Data → PostgreSQL → Analytics → Risk Scores → ML Predictions

Designed for scheduled execution via cron, Airflow, or GitHub Actions.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from etl.clean import DataCleaner
from etl.load import DatabaseLoader
from etl.logger import get_logger
from etl.scrape import TippecanoeScraper, generate_sample_data

logger = get_logger(__name__)


def run_analytics_and_scoring() -> dict:
    """Run post-load analytics, risk scoring, and ML predictions."""
    from ml.risk_scoring import RiskScoringEngine
    from ml.predict import PredictionEngine
    from ml.train import ModelTrainer

    results = {}

    try:
        trainer = ModelTrainer()
        train_results = trainer.train_all()
        results["ml_training"] = train_results
        logger.info("ML training complete")
    except Exception as exc:
        logger.warning("ML training skipped: %s", exc)
        results["ml_training"] = {"status": "skipped", "error": str(exc)}

    try:
        risk_engine = RiskScoringEngine()
        risk_results = risk_engine.compute_all_scores()
        results["risk_scoring"] = risk_results
        logger.info("Risk scoring complete")
    except Exception as exc:
        logger.error("Risk scoring failed: %s", exc)
        results["risk_scoring"] = {"status": "failed", "error": str(exc)}

    try:
        predictor = PredictionEngine()
        pred_results = predictor.generate_predictions()
        results["predictions"] = pred_results
        logger.info("Predictions complete")
    except Exception as exc:
        logger.warning("Predictions skipped: %s", exc)
        results["predictions"] = {"status": "skipped", "error": str(exc)}

    return results


def run_pipeline(
    *,
    use_sample: bool = False,
    skip_scrape: bool = False,
    skip_load: bool = False,
    scrape_limit: Optional[int] = None,
) -> dict:
    """Execute the full ETL pipeline."""
    start = datetime.now(timezone.utc)
    summary = {"started_at": start.isoformat(), "steps": {}}

    # Step 1: Scrape
    if not skip_scrape:
        logger.info("=== Step 1: Data Ingestion ===")
        try:
            if use_sample:
                summary["steps"]["scrape"] = generate_sample_data()
            else:
                scraper = TippecanoeScraper()
                try:
                    summary["steps"]["scrape"] = scraper.run_full_scrape(sample_limit=scrape_limit)
                except Exception as exc:
                    logger.warning("Live scrape failed (%s), using sample data", exc)
                    summary["steps"]["scrape"] = generate_sample_data()
        except Exception as exc:
            logger.error("Scrape failed: %s", exc)
            summary["steps"]["scrape"] = {"status": "failed", "error": str(exc)}
            return summary

    # Step 2: Clean
    logger.info("=== Step 2: Data Cleaning ===")
    try:
        cleaner = DataCleaner()
        summary["steps"]["clean"] = cleaner.run()
    except Exception as exc:
        logger.error("Clean failed: %s", exc)
        summary["steps"]["clean"] = {"status": "failed", "error": str(exc)}
        return summary

    # Step 3: Load
    if not skip_load:
        logger.info("=== Step 3: Database Load ===")
        try:
            loader = DatabaseLoader()
            summary["steps"]["load"] = loader.load_latest_processed()
        except Exception as exc:
            logger.error("Load failed: %s", exc)
            summary["steps"]["load"] = {"status": "failed", "error": str(exc)}
            return summary

    # Step 4: Analytics, Risk, ML
    logger.info("=== Step 4: Analytics & ML ===")
    summary["steps"]["analytics"] = run_analytics_and_scoring()

    summary["completed_at"] = datetime.now(timezone.utc).isoformat()
    summary["duration_seconds"] = (
        datetime.now(timezone.utc) - start
    ).total_seconds()

    logger.info("Pipeline complete in %.1fs", summary["duration_seconds"])
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run Tippecanoe ETL pipeline")
    parser.add_argument("--sample", action="store_true", help="Use sample data")
    parser.add_argument("--limit", type=int, default=None, help="Limit live scrape to N restaurants")
    parser.add_argument("--skip-scrape", action="store_true", help="Skip scraping step")
    parser.add_argument("--skip-load", action="store_true", help="Skip database load")
    args = parser.parse_args()

    result = run_pipeline(
        use_sample=args.sample,
        skip_scrape=args.skip_scrape,
        skip_load=args.skip_load,
        scrape_limit=args.limit,
    )
    print(json.dumps(result, indent=2, default=str))
