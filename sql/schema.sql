-- Tippecanoe Restaurant Inspection Analytics Platform
-- PostgreSQL Database Schema

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================================================
-- RESTAURANTS
-- ============================================================================
CREATE TABLE restaurants (
    restaurant_id     SERIAL PRIMARY KEY,
    establishment_num VARCHAR(50) UNIQUE,
    name              VARCHAR(255) NOT NULL,
    address           VARCHAR(500) NOT NULL,
    city              VARCHAR(100) NOT NULL,
    state             CHAR(2) DEFAULT 'IN',
    zip_code          VARCHAR(10),
    category          VARCHAR(100),
    status            VARCHAR(50) DEFAULT 'Open',
    latitude          DECIMAL(10, 7),
    longitude         DECIMAL(10, 7),
    opened_date       DATE,
    created_at        TIMESTAMPTZ DEFAULT NOW(),
    updated_at        TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_restaurants_city ON restaurants(city);
CREATE INDEX idx_restaurants_zip ON restaurants(zip_code);
CREATE INDEX idx_restaurants_status ON restaurants(status);
CREATE INDEX idx_restaurants_category ON restaurants(category);
CREATE INDEX idx_restaurants_location ON restaurants(latitude, longitude);

-- ============================================================================
-- INSPECTIONS
-- ============================================================================
CREATE TABLE inspections (
    inspection_id     SERIAL PRIMARY KEY,
    restaurant_id     INTEGER NOT NULL REFERENCES restaurants(restaurant_id) ON DELETE CASCADE,
    inspection_date   DATE NOT NULL,
    inspection_type   VARCHAR(100) NOT NULL,
    event_type        VARCHAR(100),
    result            VARCHAR(50) NOT NULL,
    priority_count    INTEGER DEFAULT 0,
    priority_foundation_count INTEGER DEFAULT 0,
    core_count        INTEGER DEFAULT 0,
    no_violations     BOOLEAN DEFAULT FALSE,
    created_at        TIMESTAMPTZ DEFAULT NOW(),
    CONSTRAINT chk_inspection_result CHECK (
        result IN ('Pass', 'Fail', 'Conditional Pass', 'Closed', 'Pending')
    )
);

CREATE INDEX idx_inspections_restaurant ON inspections(restaurant_id);
CREATE INDEX idx_inspections_date ON inspections(inspection_date);
CREATE INDEX idx_inspections_result ON inspections(result);
CREATE INDEX idx_inspections_type ON inspections(inspection_type);

-- ============================================================================
-- VIOLATIONS
-- ============================================================================
CREATE TABLE violations (
    violation_id          SERIAL PRIMARY KEY,
    inspection_id         INTEGER NOT NULL REFERENCES inspections(inspection_id) ON DELETE CASCADE,
    violation_code        VARCHAR(50),
    violation_description TEXT NOT NULL,
    violation_category    VARCHAR(100),
    critical_flag         BOOLEAN DEFAULT FALSE,
    corrected_on_site     BOOLEAN DEFAULT FALSE,
    created_at            TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_violations_inspection ON violations(inspection_id);
CREATE INDEX idx_violations_critical ON violations(critical_flag);
CREATE INDEX idx_violations_code ON violations(violation_code);
CREATE INDEX idx_violations_category ON violations(violation_category);

-- ============================================================================
-- RISK SCORES
-- ============================================================================
CREATE TABLE risk_scores (
    risk_score_id   SERIAL PRIMARY KEY,
    restaurant_id   INTEGER NOT NULL REFERENCES restaurants(restaurant_id) ON DELETE CASCADE,
    risk_score      DECIMAL(5, 2) NOT NULL CHECK (risk_score >= 0 AND risk_score <= 100),
    risk_level      VARCHAR(20) NOT NULL,
    critical_violations_count INTEGER DEFAULT 0,
    repeat_violations_count   INTEGER DEFAULT 0,
    recent_failures_count     INTEGER DEFAULT 0,
    inspection_count            INTEGER DEFAULT 0,
    last_updated    TIMESTAMPTZ DEFAULT NOW(),
    CONSTRAINT chk_risk_level CHECK (
        risk_level IN ('Low Risk', 'Medium Risk', 'High Risk')
    ),
    CONSTRAINT uq_risk_scores_restaurant UNIQUE (restaurant_id)
);

CREATE INDEX idx_risk_scores_level ON risk_scores(risk_level);
CREATE INDEX idx_risk_scores_score ON risk_scores(risk_score);

-- ============================================================================
-- PREDICTIONS
-- ============================================================================
CREATE TABLE predictions (
    prediction_id       SERIAL PRIMARY KEY,
    restaurant_id       INTEGER NOT NULL REFERENCES restaurants(restaurant_id) ON DELETE CASCADE,
    failure_probability DECIMAL(5, 4) NOT NULL CHECK (
        failure_probability >= 0 AND failure_probability <= 1
    ),
    predicted_result    VARCHAR(50) NOT NULL,
    model_name          VARCHAR(100) NOT NULL,
    model_version       VARCHAR(50),
    confidence          DECIMAL(5, 4),
    prediction_date     TIMESTAMPTZ DEFAULT NOW(),
    CONSTRAINT chk_predicted_result CHECK (
        predicted_result IN ('Pass', 'Fail', 'Conditional Pass')
    )
);

CREATE INDEX idx_predictions_restaurant ON predictions(restaurant_id);
CREATE INDEX idx_predictions_date ON predictions(prediction_date);
CREATE INDEX idx_predictions_probability ON predictions(failure_probability);

-- ============================================================================
-- ANALYTICS SNAPSHOTS
-- ============================================================================
CREATE TABLE analytics_snapshots (
    snapshot_id     SERIAL PRIMARY KEY,
    metric_name     VARCHAR(100) NOT NULL,
    metric_value    JSONB NOT NULL,
    period_start    DATE,
    period_end      DATE,
    computed_at     TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_analytics_metric ON analytics_snapshots(metric_name);
CREATE INDEX idx_analytics_computed ON analytics_snapshots(computed_at);

-- ============================================================================
-- ETL RUN LOG
-- ============================================================================
CREATE TABLE etl_runs (
    run_id          SERIAL PRIMARY KEY,
    pipeline_name   VARCHAR(100) NOT NULL,
    status          VARCHAR(20) NOT NULL,
    records_processed INTEGER DEFAULT 0,
    error_message   TEXT,
    started_at      TIMESTAMPTZ DEFAULT NOW(),
    completed_at    TIMESTAMPTZ,
    CONSTRAINT chk_etl_status CHECK (
        status IN ('running', 'success', 'failed', 'partial')
    )
);

CREATE INDEX idx_etl_runs_pipeline ON etl_runs(pipeline_name);
CREATE INDEX idx_etl_runs_status ON etl_runs(status);

-- ============================================================================
-- VIEWS
-- ============================================================================
CREATE OR REPLACE VIEW v_restaurant_summary AS
SELECT
    r.restaurant_id,
    r.name,
    r.city,
    r.category,
    r.status,
    COUNT(i.inspection_id) AS total_inspections,
    SUM(CASE WHEN i.result = 'Pass' THEN 1 ELSE 0 END) AS pass_count,
    SUM(CASE WHEN i.result = 'Fail' THEN 1 ELSE 0 END) AS fail_count,
    ROUND(
        100.0 * SUM(CASE WHEN i.result = 'Pass' THEN 1 ELSE 0 END) /
        NULLIF(COUNT(i.inspection_id), 0), 2
    ) AS pass_rate,
    MAX(i.inspection_date) AS last_inspection_date,
    rs.risk_score,
    rs.risk_level
FROM restaurants r
LEFT JOIN inspections i ON r.restaurant_id = i.restaurant_id
LEFT JOIN risk_scores rs ON r.restaurant_id = rs.restaurant_id
GROUP BY r.restaurant_id, r.name, r.city, r.category, r.status, rs.risk_score, rs.risk_level;
