"""ETL tests for scraper module."""

import json
from pathlib import Path

from etl.scrape import generate_sample_data, TippecanoeScraper


class TestScraper:
    def test_generate_sample_data(self, tmp_path, monkeypatch):
        monkeypatch.setattr("etl.scrape.RAW_DATA_DIR", tmp_path)
        result = generate_sample_data()
        assert result["restaurants_count"] == 100
        assert result["inspections_count"] > 0
        assert result["mode"] == "sample"
        assert len(list(tmp_path.glob("restaurants_*.json"))) == 1

    def test_scraper_initialization(self):
        scraper = TippecanoeScraper()
        assert scraper.session is not None
        assert "User-Agent" in scraper.session.headers

    def test_parse_date_in_clean_integration(self):
        from etl.clean import DataCleaner
        cleaner = DataCleaner()
        assert cleaner._parse_date("01/15/2023") == "2023-01-15"
