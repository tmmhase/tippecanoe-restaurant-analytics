"""ETL pipeline configuration."""

import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"

SCRAPER_BASE_URL = os.getenv(
    "SCRAPER_BASE_URL", "https://www3.tippecanoe.in.gov/HealthFood"
)
SCRAPER_REQUEST_TIMEOUT = int(os.getenv("SCRAPER_REQUEST_TIMEOUT", "30"))
SCRAPER_MAX_RETRIES = int(os.getenv("SCRAPER_MAX_RETRIES", "3"))
SCRAPER_DELAY_SECONDS = float(os.getenv("SCRAPER_DELAY_SECONDS", "1.0"))

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://tippecanoe:tippecanoe_secret@localhost:5433/tippecanoe_analytics",
)

# Tippecanoe County approximate coordinates for geocoding fallback
CITY_COORDINATES = {
    "Lafayette": (40.4167, -86.8753),
    "West Lafayette": (40.4259, -86.9081),
    "Battle Ground": (40.5084, -86.8386),
    "Clarks Hill": (40.2470, -86.7250),
    "Dayton": (40.3734, -86.7686),
    "Stockwell": (40.2864, -86.7697),
    "Otterbein": (40.4881, -87.0964),
    "Brookston": (40.6050, -86.8672),
    "Romney": (40.3520, -86.9078),
    "Shadeland": (40.3737, -86.9489),
}
