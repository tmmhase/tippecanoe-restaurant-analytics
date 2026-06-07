# Tippecanoe Restaurant Inspection Analytics Platform

A production-quality, end-to-end data analytics platform for Tippecanoe County restaurant health inspection data. Built to demonstrate skills in data engineering, analytics, machine learning, and full-stack development.

![Python](https://img.shields.io/badge/Python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green)
![Next.js](https://img.shields.io/badge/Next.js-14-black)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-blue)
![Docker](https://img.shields.io/badge/Docker-Compose-blue)
![Coverage](https://img.shields.io/badge/Coverage-80%25+-brightgreen)

## Overview

This platform collects public restaurant inspection data from the [Tippecanoe County Health Department](https://www3.tippecanoe.in.gov/HealthFood/RestaurantSearch.aspx), processes it through an ETL pipeline, stores it in PostgreSQL, computes analytics and risk scores, trains ML models to predict inspection failures, and serves everything through a REST API and interactive dashboard.

## Features

- **Web Scraping** — Automated data collection with pagination, retry logic, and logging
- **ETL Pipeline** — Raw → Clean → Load workflow with scheduled execution support
- **SQL Database** — Normalized PostgreSQL schema with indexes, constraints, and migrations
- **Analytics Engine** — Pass rates, violation trends, repeat offenders, geographic hotspots
- **Risk Scoring** — 0–100 risk score with Low/Medium/High classification
- **Machine Learning** — Logistic Regression, Random Forest, XGBoost failure prediction
- **REST API** — FastAPI with Swagger docs, validation, and error handling
- **Dashboard** — Next.js frontend with Recharts visualizations and Leaflet maps
- **Power BI** — SQL queries and dashboard setup guide
- **DevOps** — Docker Compose, GitHub Actions CI/CD, 80%+ test coverage

## Architecture

```
┌─────────────┐    ┌──────────┐    ┌────────────┐    ┌────────────┐
│  Web Scraper │───▶│  Clean   │───▶│ PostgreSQL │───▶│  FastAPI   │
│  (scrape.py) │    │(clean.py)│    │  Database  │    │  REST API  │
└─────────────┘    └──────────┘    └─────┬──────┘    └─────┬──────┘
                                          │                  │
                                    ┌─────▼──────┐    ┌─────▼──────┐
                                    │ Analytics  │    │  Next.js   │
                                    │ Risk + ML  │    │ Dashboard  │
                                    └────────────┘    └────────────┘
```

See [docs/architecture.md](docs/architecture.md) for the full architecture diagram and [docs/database_schema.md](docs/database_schema.md) for the ER diagram.

## Tech Stack

| Layer | Technologies |
|-------|-------------|
| Backend | Python 3.12, FastAPI, SQLAlchemy, Alembic, PostgreSQL |
| Data | pandas, numpy, requests, BeautifulSoup4 |
| ML | scikit-learn, XGBoost, joblib |
| Frontend | Next.js, React, Tailwind CSS, Recharts, Leaflet |
| DevOps | Docker, Docker Compose, GitHub Actions |
| BI | Power BI, SQL |

## Project Structure

```
tippecanoe-restaurant-analytics/
├── backend/           # FastAPI application
│   ├── app/
│   │   ├── api/       # REST endpoints
│   │   ├── models/    # SQLAlchemy ORM models
│   │   ├── schemas/   # Pydantic validation schemas
│   │   ├── services/  # Business logic layer
│   │   └── database/  # DB session management
│   └── alembic/       # Database migrations
├── etl/               # ETL pipeline (scrape, clean, load)
├── ml/                # ML training, prediction, risk scoring
├── frontend/          # Next.js dashboard
├── sql/               # Schema and analytics queries
├── powerbi/           # Power BI dashboard guide
├── tests/             # Unit, API, and ETL tests
├── docs/              # Architecture and schema docs
└── docker-compose.yml
```

## Installation

### Prerequisites

- Python 3.12+
- Node.js 20+
- PostgreSQL 16+ (or Docker)
- Git

### Quick Start with Docker

```bash
git clone https://github.com/tmmhase/tippecanoe-restaurant-analytics.git
cd tippecanoe-restaurant-analytics
cp .env.example .env

# Start all services
docker compose up -d

# Run ETL pipeline with sample data (fast demo, no internet required)
docker compose --profile etl run etl

# Or run a live scrape from Tippecanoe County (requires internet)
docker compose --profile etl run etl python -m etl.pipeline --limit 20

# Access the application
# API:      http://localhost:8000/docs
# Dashboard: http://localhost:3000
```

### Manual Setup

```bash
# 1. Clone and configure
git clone https://github.com/tmmhase/tippecanoe-restaurant-analytics.git
cd tippecanoe-restaurant-analytics
cp .env.example .env

# 2. Backend
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements-dev.txt
alembic upgrade head
uvicorn app.main:app --reload

# 3. ETL Pipeline (in a new terminal)
cd ..
pip install -r backend/requirements.txt
python -m etl.pipeline --sample   # demo data (default for quick start)
python -m etl.pipeline --limit 20 # live scrape: 20 restaurants (~1 min)
python -m etl.pipeline --limit 100 # live scrape: 100 restaurants (~5 min)
python -m etl.pipeline            # live scrape: full county (~3,600 restaurants, 30–60 min)

# 4. Frontend (in a new terminal)
cd frontend
npm install
npm run dev
```

### Running Tests

```bash
pip install -r backend/requirements-dev.txt
pytest tests/ -v --cov=backend/app --cov=etl --cov=ml --cov-report=term-missing
```

## Data Ingestion

The platform supports **two data modes**. Anyone who clones the repo can run a **live scrape** — no API keys or credentials are required. Data comes from the public [Tippecanoe County Health Department](https://www3.tippecanoe.in.gov/HealthFood/RestaurantSearch.aspx) website.

| Mode | Command | Records | Time | Use case |
|------|---------|---------|------|----------|
| **Sample** | `python -m etl.pipeline --sample` | 100 fake restaurants | ~5 sec | Offline demo, CI, quick UI testing |
| **Live (limited)** | `python -m etl.pipeline --limit 20` | N real restaurants | ~1 min | Development, portfolio demos |
| **Live (partial)** | `python -m etl.pipeline --limit 100` | 100 real restaurants | ~5 min | Meaningful analytics sample |
| **Live (full)** | `python -m etl.pipeline` | ~3,600 real restaurants | 30–60 min | Production-style dataset |

### Live scrape requirements

- Internet access (scraper reaches `www3.tippecanoe.in.gov`)
- PostgreSQL running (`docker compose up -d db` or full stack)
- Python dependencies installed (`pip install -r backend/requirements.txt`)

No API keys, login, or special permissions are needed — the source is a public government portal.

### Live scrape workflow

```bash
# 1. Start database (and optionally API + dashboard)
docker compose up -d

# 2. Run live ETL (scrape → clean → load → analytics → ML)
python -m etl.pipeline --limit 20

# 3. Refresh dashboard at http://localhost:3000
```

**Docker:**

```bash
docker compose --profile etl run etl python -m etl.pipeline --limit 20
docker compose --profile etl run etl python -m etl.pipeline          # full county
```

**Scrape only** (writes JSON to `data/raw/`):

```bash
python -m etl.scrape --limit 20
python -m etl.scrape                  # all restaurants (paginated)
python -m etl.scrape --sample         # generate fake data instead
```

### What gets scraped

| Data | Source |
|------|--------|
| Restaurants | Name, address, city, zip, category, status |
| Inspections | Date, type, pass/fail, violation counts |
| Violations | Derived from inspection counts (or scraped detail pages) |

Raw files → `data/raw/` · Processed CSVs → `data/processed/` · Database → PostgreSQL

### Database port note

If you have a local PostgreSQL install on port **5432**, this project uses **5433** in Docker to avoid conflicts. See `.env.example`.

### Reset database before a fresh load

```bash
python -c "
from sqlalchemy import create_engine, text
from etl.config import DATABASE_URL
engine = create_engine(DATABASE_URL)
with engine.begin() as c:
    c.execute(text('TRUNCATE TABLE violations, predictions, risk_scores, analytics_snapshots, inspections, restaurants RESTART IDENTITY CASCADE'))
print('Database cleared')
"
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/restaurants` | List restaurants with filters |
| GET | `/restaurants/{id}` | Restaurant detail with inspections |
| GET | `/inspections` | List inspections |
| GET | `/inspections/{id}` | Inspection detail with violations |
| GET | `/violations` | List violations |
| GET | `/risk-scores` | Restaurant risk scores |
| GET | `/predictions` | ML failure predictions |
| GET | `/analytics/pass-rates` | Pass/fail rate analytics |
| GET | `/analytics/top-violations` | Most common violations |
| GET | `/analytics/trends` | Compliance trends over time |
| GET | `/analytics/hotspots` | Geographic violation hotspots |
| GET | `/analytics/kpis` | Dashboard KPI summary |

Interactive API documentation: `http://localhost:8000/docs`

## Risk Scoring

| Score Range | Risk Level |
|-------------|------------|
| 90–100 | Low Risk |
| 70–89 | Medium Risk |
| Below 70 | High Risk |

Factors: critical violations (35%), repeat violations (25%), recent failures (25%), inspection history (15%).

## Machine Learning

Predicts whether a restaurant will fail its next inspection using:
- Previous violation counts
- Critical violation history
- Inspection frequency and failure rate
- Restaurant category

Models evaluated on accuracy, precision, recall, F1, and ROC-AUC.

## Screenshots

Report charts and dashboard visuals:

| Dashboard KPIs | Pass Rate by City | Top Violations |
|----------------|-------------------|----------------|
| ![Trends](docs/reports/charts/inspection_trends.png) | ![City pass rates](docs/reports/charts/pass_rate_by_city.png) | ![Violations](docs/reports/charts/top_violations.png) |

| Risk Distribution | Category Analysis |
|-------------------|-------------------|
| ![Risk](docs/reports/charts/risk_distribution.png) | ![Category](docs/reports/charts/pass_rate_by_category.png) |

**Full business analysis report:** [docs/reports/business_analysis_report.md](docs/reports/business_analysis_report.md)

## Future Improvements

- [x] Live web scrape from Tippecanoe County public portal
- [ ] Email alerts for high-risk restaurant changes
- [ ] Natural language query interface for inspection data
- [ ] Time-series forecasting for violation trends
- [ ] Multi-county expansion (Indiana statewide)
- [ ] Authentication and role-based access for health department staff
- [ ] Deploy to AWS (ECS + RDS + CloudFront)
- [ ] Apache Airflow orchestration for ETL scheduling
- [ ] dbt models for analytics transformations

## Suggested Git Commits

```bash
git commit -m "feat: initialize project structure and database schema"
git commit -m "feat: add SQLAlchemy models and Alembic migrations"
git commit -m "feat: implement ETL pipeline (scrape, clean, load)"
git commit -m "feat: add FastAPI backend with REST endpoints"
git commit -m "feat: implement risk scoring and ML prediction engine"
git commit -m "feat: build Next.js analytics dashboard"
git commit -m "ci: add Docker Compose and GitHub Actions workflow"
git commit -m "test: add unit, API, and ETL tests with 80% coverage"
git commit -m "docs: add README, architecture diagrams, and API documentation"
```

## License

MIT License — Built for educational and portfolio purposes.

## Author

Tanish Mhase
