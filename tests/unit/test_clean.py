"""Unit tests for data cleaning pipeline."""

import pandas as pd
import pytest

from etl.clean import DataCleaner


class TestDataCleaner:
    @pytest.fixture
    def cleaner(self):
        return DataCleaner()

    def test_parse_date_mm_dd_yyyy(self, cleaner):
        assert cleaner._parse_date("03/15/2024") == "2024-03-15"

    def test_parse_date_iso(self, cleaner):
        assert cleaner._parse_date("2024-03-15") == "2024-03-15"

    def test_parse_date_invalid(self, cleaner):
        assert cleaner._parse_date("invalid") is None
        assert len(cleaner.validation_errors) == 1

    def test_normalize_result(self, cleaner):
        assert cleaner._normalize_result("pass") == "Pass"
        assert cleaner._normalize_result("Fail") == "Fail"
        assert cleaner._normalize_result("Failed") == "Fail"

    def test_standardize_violation(self, cleaner):
        result = cleaner._standardize_violation_description("food not protected from stuff")
        assert result == "Food not protected from contamination"

    def test_categorize_violation(self, cleaner):
        assert cleaner._categorize_violation("Hand washing facilities inadequate") == "Priority Foundation"
        assert cleaner._categorize_violation("Improper food temperature control") == "Priority"
        assert cleaner._categorize_violation("Floors not clean") == "Core"

    def test_clean_restaurants_dedup(self, cleaner):
        df = pd.DataFrame([
            {"establishment_id": 1, "name": "A", "address": "1 St", "city": "lafayette", "state": "IN", "zip_code": "47901", "category": "Food", "status": "Open"},
            {"establishment_id": 1, "name": "A Updated", "address": "1 St", "city": "lafayette", "state": "IN", "zip_code": "47901", "category": "Food", "status": "Open"},
        ])
        result = cleaner.clean_restaurants(df)
        assert len(result) == 1
        assert result.iloc[0]["name"] == "A Updated"
        assert result.iloc[0]["city"] == "Lafayette"

    def test_geocode_city(self, cleaner):
        lat, lon = cleaner._geocode_city("Lafayette")
        assert lat is not None
        assert lon is not None
        assert 40.0 < lat < 41.0
