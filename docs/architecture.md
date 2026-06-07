# System Architecture

## Overview

The Tippecanoe Restaurant Inspection Analytics Platform is an end-to-end data pipeline that ingests public health inspection data, processes it through ETL, stores it in PostgreSQL, computes analytics and risk scores, trains ML models, and serves everything through a REST API and interactive dashboard.

## Architecture Diagram

```mermaid
flowchart TB
    subgraph Sources
        WEB[Tippecanoe County<br/>Health Dept Portal]
    end

    subgraph ETL["ETL Pipeline"]
        SCRAPE[scrape.py<br/>Web Scraper]
        CLEAN[clean.py<br/>Data Cleaner]
        LOAD[load.py<br/>DB Loader]
        PIPELINE[pipeline.py<br/>Orchestrator]
    end

    subgraph Storage
        RAW[(data/raw/)]
        PROC[(data/processed/)]
        PG[(PostgreSQL)]
    end

    subgraph Analytics
        RISK[risk_scoring.py]
        ML_TRAIN[train.py]
        ML_PRED[predict.py]
    end

    subgraph API["FastAPI Backend"]
        REST[REST API<br/>/restaurants /inspections<br/>/violations /analytics<br/>/risk-scores /predictions]
    end

    subgraph Frontend
        NEXT[Next.js Dashboard]
        PBI[Power BI]
    end

    WEB --> SCRAPE
    SCRAPE --> RAW
    RAW --> CLEAN
    CLEAN --> PROC
    PROC --> LOAD
    LOAD --> PG
    PIPELINE --> SCRAPE & CLEAN & LOAD

    PG --> RISK & ML_TRAIN
    RISK --> PG
    ML_TRAIN --> ML_PRED
    ML_PRED --> PG

    PG --> REST
    REST --> NEXT & PBI
```

## Data Flow

1. **Ingestion**: Scraper downloads restaurant and inspection records from the Tippecanoe County portal
2. **Cleaning**: Deduplication, date normalization, violation standardization, geocoding
3. **Loading**: Upsert into PostgreSQL with foreign key relationships
4. **Analytics**: Compute pass rates, trends, hotspots; store in analytics_snapshots
5. **Risk Scoring**: 0-100 score based on violations, failures, history
6. **ML**: Train Logistic Regression, Random Forest, XGBoost; predict next inspection failure
7. **Serving**: FastAPI exposes all data; Next.js dashboard visualizes it

## Technology Decisions

| Component | Choice | Rationale |
|-----------|--------|-----------|
| Database | PostgreSQL | ACID compliance, JSONB for analytics, industry standard |
| ORM | SQLAlchemy 2.0 | Type-safe models, Alembic migrations |
| API | FastAPI | Auto-generated Swagger docs, async support, Pydantic validation |
| Frontend | Next.js + Tailwind | SSR, responsive design, modern DX |
| ML | scikit-learn + XGBoost | Interpretable baselines + strong gradient boosting |
| Deployment | Docker Compose | Reproducible local and cloud deployment |

## Scheduled Execution

The ETL pipeline supports cron-based scheduling:

```bash
# Daily at 2 AM
0 2 * * * cd /app && python -m etl.pipeline
```

Or via Docker Compose profile:

```bash
docker compose --profile etl run etl
```
