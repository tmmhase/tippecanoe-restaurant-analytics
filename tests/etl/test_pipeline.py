"""ETL pipeline integration tests."""

import pandas as pd
import pytest

from etl.clean import DataCleaner


class TestPipelineIntegration:
    def test_clean_pipeline_produces_valid_output(self, tmp_path, monkeypatch):
        raw_dir = tmp_path / "raw"
        processed_dir = tmp_path / "processed"
        raw_dir.mkdir()
        processed_dir.mkdir()

        restaurants = pd.DataFrame([{
            "establishment_id": 1,
            "establishment_num": "1001",
            "name": "Test Cafe",
            "address": "100 Main",
            "city": "Lafayette",
            "state": "IN",
            "zip_code": "47901",
            "category": "Food Service",
            "status": "Open",
        }])
        inspections = pd.DataFrame([{
            "establishment_id": 1,
            "inspection_detail_id": 100,
            "inspection_date": "01/15/2024",
            "inspection_type": "Routine",
            "event_type": "Regular",
            "priority_count": 1,
            "priority_foundation_count": 0,
            "core_count": 0,
            "no_violations": False,
            "result": "Fail",
        }])

        restaurants.to_json(raw_dir / "restaurants_test.json")
        inspections.to_json(raw_dir / "inspections_test.json")

        monkeypatch.setattr("etl.clean.RAW_DATA_DIR", raw_dir)
        monkeypatch.setattr("etl.clean.PROCESSED_DATA_DIR", processed_dir)

        cleaner = DataCleaner()
        result = cleaner.run()

        assert result["restaurants"] == 1
        assert result["inspections"] == 1
        assert len(list(processed_dir.glob("*.csv"))) == 3
