"""
Web scraper for Tippecanoe County restaurant inspection data.

Scrapes the public Tippecanoe County Health Department restaurant inspection
finder at https://www3.tippecanoe.in.gov/HealthFood/

Supports:
- Pagination via ASP.NET postback
- Retry with exponential backoff
- Raw JSON output to data/raw/
"""

from __future__ import annotations

import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

from etl.config import (
    RAW_DATA_DIR,
    SCRAPER_BASE_URL,
    SCRAPER_DELAY_SECONDS,
    SCRAPER_MAX_RETRIES,
    SCRAPER_REQUEST_TIMEOUT,
)
from etl.logger import get_logger

logger = get_logger(__name__)

SEARCH_URL = urljoin(SCRAPER_BASE_URL + "/", "RestaurantSearch.aspx")
INSPECTION_URL = urljoin(SCRAPER_BASE_URL + "/", "Inspections.aspx")


class TippecanoeScraper:
    """Scrapes restaurant and inspection data from Tippecanoe County portal."""

    def __init__(self) -> None:
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": (
                    "TippecanoeAnalytics/1.0 (Educational Data Project; "
                    "+https://github.com/tippecanoe-analytics)"
                ),
                "Accept": "text/html,application/xhtml+xml",
                "Accept-Language": "en-US,en;q=0.9",
            }
        )

    def _request_with_retry(self, method: str, url: str, **kwargs: Any) -> requests.Response:
        """Execute HTTP request with exponential backoff retry."""
        last_error: Optional[Exception] = None
        for attempt in range(1, SCRAPER_MAX_RETRIES + 1):
            try:
                response = self.session.request(
                    method,
                    url,
                    timeout=SCRAPER_REQUEST_TIMEOUT,
                    **kwargs,
                )
                response.raise_for_status()
                return response
            except requests.RequestException as exc:
                last_error = exc
                wait = SCRAPER_DELAY_SECONDS * (2 ** (attempt - 1))
                logger.warning(
                    "Request failed (attempt %d/%d): %s. Retrying in %.1fs",
                    attempt,
                    SCRAPER_MAX_RETRIES,
                    exc,
                    wait,
                )
                time.sleep(wait)
        raise RuntimeError(f"Request failed after {SCRAPER_MAX_RETRIES} retries: {last_error}")

    def _extract_viewstate(self, soup: BeautifulSoup) -> Dict[str, str]:
        """Extract ASP.NET form fields required for postback."""
        fields = {}
        for name in ("__VIEWSTATE", "__VIEWSTATEGENERATOR", "__EVENTVALIDATION"):
            element = soup.find("input", {"name": name})
            if element and element.get("value"):
                fields[name] = element["value"]
        return fields

    def scrape_restaurants(
        self, max_pages: int = 50, limit: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """Scrape all restaurants from the search results table."""
        logger.info("Starting restaurant scrape from %s", SEARCH_URL)
        response = self._request_with_retry("GET", SEARCH_URL)
        soup = BeautifulSoup(response.text, "lxml")

        restaurants: List[Dict[str, Any]] = []
        page = 1

        while page <= max_pages:
            rows = self._parse_restaurant_table(soup)
            if not rows:
                logger.info("No more restaurant rows found on page %d", page)
                break

            restaurants.extend(rows)
            logger.info("Page %d: scraped %d restaurants (total: %d)", page, len(rows), len(restaurants))

            if limit and len(restaurants) >= limit:
                restaurants = restaurants[:limit]
                logger.info("Reached scrape limit of %d restaurants", limit)
                break

            # County portal serves 100 rows per page; a short page means we're done.
            if len(rows) < 100:
                break

            page += 1
            try:
                next_soup = self._go_to_next_page(soup, page)
            except RuntimeError as exc:
                logger.warning("Pagination stopped on page %d: %s", page, exc)
                break

            if next_soup is None:
                break

            next_rows = self._parse_restaurant_table(next_soup)
            if not next_rows:
                break

            # Stop if pagination did not advance (same first record as current page).
            if next_rows[0]["establishment_id"] == rows[0]["establishment_id"]:
                break

            soup = next_soup
            time.sleep(SCRAPER_DELAY_SECONDS)

        logger.info("Restaurant scrape complete: %d total records", len(restaurants))
        return restaurants

    def _parse_restaurant_table(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Parse restaurant rows from the search results HTML table."""
        restaurants: List[Dict[str, Any]] = []
        table = soup.find("table", id=re.compile(r"gvEstablishments|gvResults|GridView", re.I))
        if not table:
            return restaurants

        for row in table.find_all("tr"):
            cells = row.find_all("td")
            if len(cells) < 10:
                continue

            link = cells[0].find("a")
            if not link or not link.get("href"):
                continue

            match = re.search(r"establishment_id=(\d+)", link["href"])
            if not match:
                continue

            establishment_id = int(match.group(1))
            name = cells[2].get_text(strip=True)
            if not name or name.lower() in {"establishment name", "view"}:
                continue

            record = {
                "establishment_id": establishment_id,
                "establishment_num": cells[1].get_text(strip=True),
                "name": name,
                "address": cells[3].get_text(strip=True),
                "city": cells[4].get_text(strip=True),
                "state": cells[5].get_text(strip=True) or "IN",
                "zip_code": cells[6].get_text(strip=True) or None,
                "category": cells[7].get_text(strip=True) or None,
                "opened_date": cells[8].get_text(strip=True) or None,
                "status": cells[9].get_text(strip=True) or "Open",
                "scraped_at": datetime.now(timezone.utc).isoformat(),
            }
            restaurants.append(record)

        return restaurants

    def _go_to_next_page(self, soup: BeautifulSoup, page_num: int) -> Optional[BeautifulSoup]:
        """Navigate to a specific results page via ASP.NET postback."""
        form_data = self._extract_viewstate(soup)
        form_data["__EVENTTARGET"] = "gvEstablishments"
        form_data["__EVENTARGUMENT"] = f"Page${page_num}"

        response = self._request_with_retry("POST", SEARCH_URL, data=form_data)
        return BeautifulSoup(response.text, "lxml")

    def scrape_inspections(self, establishment_id: int) -> List[Dict[str, Any]]:
        """Scrape inspection records for a single establishment."""
        url = f"{INSPECTION_URL}?establishment_id={establishment_id}"
        response = self._request_with_retry("GET", url)
        soup = BeautifulSoup(response.text, "lxml")

        inspections: List[Dict[str, Any]] = []
        table = soup.find("table", id=re.compile(r"gvInspections|gvResults", re.I))
        if not table:
            return inspections

        for row in table.find_all("tr")[1:]:
            cells = row.find_all("td")
            if len(cells) < 8:
                continue

            date_str = cells[1].get_text(strip=True)
            if not date_str or date_str.lower() == "inspection date":
                continue

            insp_type = cells[2].get_text(strip=True) or "Routine"
            event_type = cells[3].get_text(strip=True) or "Regular"

            priority = int(cells[4].get_text(strip=True) or 0)
            priority_foundation = int(cells[5].get_text(strip=True) or 0)
            core = int(cells[6].get_text(strip=True) or 0)
            no_violations = cells[7].get_text(strip=True) in {"1", "true", "True", "Yes"}

            total_violations = priority + priority_foundation + core
            result = "Pass" if no_violations or total_violations == 0 else "Fail"
            if priority > 0:
                result = "Fail"

            detail_link = cells[0].find("a")
            inspection_detail_id = None
            if detail_link and detail_link.get("href"):
                match = re.search(r"inspection_id=(\d+)", detail_link["href"])
                if match:
                    inspection_detail_id = int(match.group(1))

            inspections.append(
                {
                    "establishment_id": establishment_id,
                    "inspection_detail_id": inspection_detail_id,
                    "inspection_date": date_str,
                    "inspection_type": insp_type,
                    "event_type": event_type,
                    "priority_count": priority,
                    "priority_foundation_count": priority_foundation,
                    "core_count": core,
                    "no_violations": no_violations,
                    "result": result,
                    "scraped_at": datetime.now(timezone.utc).isoformat(),
                }
            )

        return inspections

    def run_full_scrape(self, sample_limit: Optional[int] = None) -> Dict[str, Any]:
        """Execute full scrape pipeline and save raw data."""
        RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")

        restaurants = self.scrape_restaurants(limit=sample_limit)

        all_inspections: List[Dict[str, Any]] = []
        for i, restaurant in enumerate(restaurants):
            est_id = restaurant.get("establishment_id")
            if not est_id:
                continue
            try:
                inspections = self.scrape_inspections(est_id)
                all_inspections.extend(inspections)
                if (i + 1) % 10 == 0:
                    logger.info("Scraped inspections for %d/%d restaurants", i + 1, len(restaurants))
            except Exception as exc:
                logger.error("Failed to scrape establishment %s: %s", est_id, exc)
            time.sleep(SCRAPER_DELAY_SECONDS)

        restaurants_path = RAW_DATA_DIR / f"restaurants_{timestamp}.json"
        inspections_path = RAW_DATA_DIR / f"inspections_{timestamp}.json"

        with open(restaurants_path, "w", encoding="utf-8") as f:
            json.dump(restaurants, f, indent=2, ensure_ascii=False)

        with open(inspections_path, "w", encoding="utf-8") as f:
            json.dump(all_inspections, f, indent=2, ensure_ascii=False)

        summary = {
            "timestamp": timestamp,
            "restaurants_count": len(restaurants),
            "inspections_count": len(all_inspections),
            "restaurants_file": str(restaurants_path),
            "inspections_file": str(inspections_path),
            "mode": "live",
        }
        logger.info("Scrape complete: %s", summary)
        return summary


def generate_sample_data() -> Dict[str, Any]:
    """Generate realistic sample data when live scraping is unavailable."""
    import random

    logger.info("Generating sample data for development/demo purposes")
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")

    cities = ["Lafayette", "West Lafayette", "Battle Ground", "Dayton", "Shadeland"]
    categories = [
        "Food Service",
        "Retail Food",
        "Mobile Retail Food",
        "Temporary Vending",
        "Bed and Breakfast",
    ]
    violation_templates = [
        ("Priority", "Food not protected from contamination", True),
        ("Priority Foundation", "Hand washing facilities inadequate", True),
        ("Core", "Floors, walls, ceilings not clean", False),
        ("Priority", "Toxic substances improperly stored", True),
        ("Core", "Equipment not maintained in good repair", False),
        ("Priority Foundation", "No certified food handler on duty", True),
        ("Core", "Lighting inadequate in food prep area", False),
        ("Priority", "Improper food temperature control", True),
    ]

    restaurants = []
    inspections = []
    violations = []

    for i in range(1, 101):
        city = random.choice(cities)
        restaurants.append(
            {
                "establishment_id": i,
                "establishment_num": f"100{i:03d}-1",
                "name": f"Restaurant #{i} - {random.choice(['Grill', 'Cafe', 'Diner', 'Bistro', 'Kitchen'])}",
                "address": f"{random.randint(100, 9999)} Main St",
                "city": city,
                "state": "IN",
                "zip_code": f"479{random.randint(0, 9):02d}",
                "category": random.choice(categories),
                "status": random.choice(["Open", "Open", "Open", "Closed"]),
                "scraped_at": datetime.now(timezone.utc).isoformat(),
            }
        )

        num_inspections = random.randint(2, 8)
        for j in range(num_inspections):
            year = random.randint(2022, 2026)
            month = random.randint(1, 12)
            day = random.randint(1, 28)
            priority = random.randint(0, 3)
            pf = random.randint(0, 2)
            core = random.randint(0, 4)
            no_viol = priority == 0 and pf == 0 and core == 0
            result = "Pass" if no_viol else random.choice(["Fail", "Conditional Pass", "Pass"])

            insp_id = i * 100 + j
            inspections.append(
                {
                    "establishment_id": i,
                    "inspection_detail_id": insp_id,
                    "inspection_date": f"{month:02d}/{day:02d}/{year}",
                    "inspection_type": random.choice(["Routine", "Follow-Up", "Complaint"]),
                    "event_type": "Regular",
                    "priority_count": priority,
                    "priority_foundation_count": pf,
                    "core_count": core,
                    "no_violations": no_viol,
                    "result": result,
                    "scraped_at": datetime.now(timezone.utc).isoformat(),
                }
            )

            for _ in range(priority + pf + core):
                template = random.choice(violation_templates)
                violations.append(
                    {
                        "inspection_detail_id": insp_id,
                        "establishment_id": i,
                        "violation_code": f"V{random.randint(100, 999)}",
                        "violation_description": template[1],
                        "violation_category": template[0],
                        "critical_flag": template[2],
                        "corrected_on_site": random.choice([True, False]),
                    }
                )

    restaurants_path = RAW_DATA_DIR / f"restaurants_{timestamp}.json"
    inspections_path = RAW_DATA_DIR / f"inspections_{timestamp}.json"
    violations_path = RAW_DATA_DIR / f"violations_{timestamp}.json"

    for path, data in [
        (restaurants_path, restaurants),
        (inspections_path, inspections),
        (violations_path, violations),
    ]:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    return {
        "timestamp": timestamp,
        "restaurants_count": len(restaurants),
        "inspections_count": len(inspections),
        "violations_count": len(violations),
        "mode": "sample",
    }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Scrape Tippecanoe restaurant inspection data")
    parser.add_argument("--sample", action="store_true", help="Generate sample data instead of live scrape")
    parser.add_argument("--limit", type=int, default=None, help="Limit restaurants to scrape")
    args = parser.parse_args()

    if args.sample:
        result = generate_sample_data()
    else:
        scraper = TippecanoeScraper()
        try:
            result = scraper.run_full_scrape(sample_limit=args.limit)
        except Exception as exc:
            logger.warning("Live scrape failed (%s), falling back to sample data", exc)
            result = generate_sample_data()

    print(json.dumps(result, indent=2))
