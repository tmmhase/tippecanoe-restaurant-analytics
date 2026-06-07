# Database Schema

## Entity Relationship Diagram

```mermaid
erDiagram
    restaurants ||--o{ inspections : has
    inspections ||--o{ violations : contains
    restaurants ||--o| risk_scores : has
    restaurants ||--o{ predictions : has

    restaurants {
        int restaurant_id PK
        varchar establishment_num UK
        varchar name
        varchar address
        varchar city
        char state
        varchar zip_code
        varchar category
        varchar status
        decimal latitude
        decimal longitude
        date opened_date
    }

    inspections {
        int inspection_id PK
        int restaurant_id FK
        date inspection_date
        varchar inspection_type
        varchar result
        int priority_count
        int core_count
        boolean no_violations
    }

    violations {
        int violation_id PK
        int inspection_id FK
        varchar violation_code
        text violation_description
        varchar violation_category
        boolean critical_flag
    }

    risk_scores {
        int risk_score_id PK
        int restaurant_id FK UK
        decimal risk_score
        varchar risk_level
        int critical_violations_count
        int repeat_violations_count
        int recent_failures_count
    }

    predictions {
        int prediction_id PK
        int restaurant_id FK
        decimal failure_probability
        varchar predicted_result
        varchar model_name
        timestamp prediction_date
    }
```

## Table Summary

| Table | Rows (est.) | Purpose |
|-------|-------------|---------|
| restaurants | ~500-1000 | Food establishment master data |
| inspections | ~2000-5000 | Inspection event records |
| violations | ~5000-15000 | Individual violation details |
| risk_scores | ~500-1000 | Computed 0-100 risk assessments |
| predictions | ~500-1000 | ML failure probability scores |
| analytics_snapshots | ~50 | Cached analytics metrics |
| etl_runs | ~100 | Pipeline execution audit log |

## Indexes

Key indexes for query performance:
- `restaurants(city, zip_code, category, status)`
- `inspections(restaurant_id, inspection_date, result)`
- `violations(inspection_id, critical_flag)`
- `risk_scores(risk_level, risk_score)`
- `predictions(restaurant_id, prediction_date)`

## Views

- `v_restaurant_summary` — Pre-aggregated restaurant stats with pass rates and risk levels
