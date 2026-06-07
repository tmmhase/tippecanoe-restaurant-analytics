"""
Database loader for processed Tippecanoe inspection data.

Loads cleaned CSV files into PostgreSQL with upsert logic.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from typing import Any, Dict, Optional

import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from etl.config import DATABASE_URL, PROCESSED_DATA_DIR
from etl.logger import get_logger

import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from app.models.analytics import ETLRun
from app.models.inspection import Inspection
from app.models.restaurant import Restaurant
from app.models.violation import Violation

logger = get_logger(__name__)


class DatabaseLoader:
    """Loads processed data into PostgreSQL."""

    def __init__(self, database_url: Optional[str] = None) -> None:
        self.engine = create_engine(database_url or DATABASE_URL)
        self.SessionLocal = sessionmaker(bind=self.engine)

    def load_latest_processed(self) -> Dict[str, Any]:
        """Load the most recent processed CSV files."""
        restaurants_files = sorted(PROCESSED_DATA_DIR.glob("restaurants_*.csv"), reverse=True)
        inspections_files = sorted(PROCESSED_DATA_DIR.glob("inspections_*.csv"), reverse=True)
        violations_files = sorted(PROCESSED_DATA_DIR.glob("violations_*.csv"), reverse=True)

        if not restaurants_files or not inspections_files:
            raise FileNotFoundError("No processed data files found. Run clean.py first.")

        restaurants_df = pd.read_csv(restaurants_files[0])
        inspections_df = pd.read_csv(inspections_files[0])
        violations_df = (
            pd.read_csv(violations_files[0]) if violations_files else pd.DataFrame()
        )

        return self.load_dataframes(restaurants_df, inspections_df, violations_df)

    def load_dataframes(
        self,
        restaurants_df: pd.DataFrame,
        inspections_df: pd.DataFrame,
        violations_df: pd.DataFrame,
    ) -> Dict[str, Any]:
        """Load dataframes into database tables."""
        db = self.SessionLocal()
        etl_run = ETLRun(pipeline_name="load", status="running")
        db.add(etl_run)
        db.commit()

        counts = {"restaurants": 0, "inspections": 0, "violations": 0}
        est_id_map: Dict[int, int] = {}
        insp_id_map: Dict[int, int] = {}

        try:
            for _, row in restaurants_df.iterrows():
                restaurant = self._upsert_restaurant(db, row)
                est_id = int(row["establishment_id"])
                est_id_map[est_id] = restaurant.restaurant_id
                counts["restaurants"] += 1

            db.commit()

            for _, row in inspections_df.iterrows():
                est_id = int(row["establishment_id"])
                restaurant_id = est_id_map.get(est_id)
                if not restaurant_id:
                    continue

                inspection = self._upsert_inspection(db, row, restaurant_id)
                detail_id = row.get("inspection_detail_id")
                if pd.notna(detail_id):
                    insp_id_map[int(detail_id)] = inspection.inspection_id
                counts["inspections"] += 1

            db.commit()

            for _, row in violations_df.iterrows():
                detail_id = row.get("inspection_detail_id")
                if pd.isna(detail_id):
                    continue
                inspection_id = insp_id_map.get(int(detail_id))
                if not inspection_id:
                    continue

                self._insert_violation(db, row, inspection_id)
                counts["violations"] += 1

            db.commit()

            etl_run.status = "success"
            etl_run.records_processed = sum(counts.values())
            etl_run.completed_at = datetime.now(timezone.utc)
            db.commit()

            logger.info("Load complete: %s", counts)
            return {"status": "success", "counts": counts}

        except Exception as exc:
            db.rollback()
            etl_run.status = "failed"
            etl_run.error_message = str(exc)
            etl_run.completed_at = datetime.now(timezone.utc)
            db.commit()
            logger.error("Load failed: %s", exc)
            raise
        finally:
            db.close()

    def _upsert_restaurant(self, db: Session, row: pd.Series) -> Restaurant:
        """Insert or update a restaurant record."""
        est_num = str(row.get("establishment_num", "")) if pd.notna(row.get("establishment_num")) else None
        existing = (
            db.query(Restaurant)
            .filter(Restaurant.establishment_num == est_num)
            .first()
            if est_num
            else None
        )

        data = {
            "establishment_num": est_num,
            "name": str(row["name"]),
            "address": str(row["address"]),
            "city": str(row["city"]),
            "state": str(row.get("state", "IN")),
            "zip_code": str(row["zip_code"]) if pd.notna(row.get("zip_code")) else None,
            "category": str(row.get("category", "Food Service")),
            "status": str(row.get("status", "Open")),
            "latitude": Decimal(str(row["latitude"])) if pd.notna(row.get("latitude")) else None,
            "longitude": Decimal(str(row["longitude"])) if pd.notna(row.get("longitude")) else None,
        }

        if existing:
            for key, value in data.items():
                setattr(existing, key, value)
            return existing

        restaurant = Restaurant(**data)
        db.add(restaurant)
        db.flush()
        return restaurant

    def _upsert_inspection(self, db: Session, row: pd.Series, restaurant_id: int) -> Inspection:
        """Insert or update an inspection record."""
        insp_date = pd.to_datetime(row["inspection_date"]).date()

        existing = (
            db.query(Inspection)
            .filter(
                Inspection.restaurant_id == restaurant_id,
                Inspection.inspection_date == insp_date,
                Inspection.inspection_type == str(row["inspection_type"]),
            )
            .first()
        )

        data = {
            "restaurant_id": restaurant_id,
            "inspection_date": insp_date,
            "inspection_type": str(row["inspection_type"]),
            "event_type": str(row.get("event_type", "Regular")),
            "result": str(row["result"]),
            "priority_count": int(row.get("priority_count", 0)),
            "priority_foundation_count": int(row.get("priority_foundation_count", 0)),
            "core_count": int(row.get("core_count", 0)),
            "no_violations": bool(row.get("no_violations", False)),
        }

        if existing:
            for key, value in data.items():
                setattr(existing, key, value)
            return existing

        inspection = Inspection(**data)
        db.add(inspection)
        db.flush()
        return inspection

    def _insert_violation(self, db: Session, row: pd.Series, inspection_id: int) -> None:
        """Insert a violation if not already present."""
        desc = str(row["violation_description"])
        existing = (
            db.query(Violation)
            .filter(
                Violation.inspection_id == inspection_id,
                Violation.violation_description == desc,
            )
            .first()
        )
        if existing:
            return

        violation = Violation(
            inspection_id=inspection_id,
            violation_code=str(row.get("violation_code", "")) or None,
            violation_description=desc,
            violation_category=str(row.get("violation_category", "Core")),
            critical_flag=bool(row.get("critical_flag", False)),
            corrected_on_site=bool(row.get("corrected_on_site", False)),
        )
        db.add(violation)


if __name__ == "__main__":
    loader = DatabaseLoader()
    print(json.dumps(loader.load_latest_processed(), indent=2))
