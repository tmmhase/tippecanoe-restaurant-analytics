-- Power BI & Analytics SQL Queries
-- Tippecanoe Restaurant Inspection Analytics Platform

-- ============================================================================
-- 1. PASS RATES BY CITY
-- ============================================================================
-- Power BI: Clustered bar chart - Pass rate by city
SELECT
    r.city,
    COUNT(DISTINCT r.restaurant_id) AS restaurant_count,
    COUNT(i.inspection_id) AS total_inspections,
    SUM(CASE WHEN i.result = 'Pass' THEN 1 ELSE 0 END) AS pass_count,
    SUM(CASE WHEN i.result = 'Fail' THEN 1 ELSE 0 END) AS fail_count,
    ROUND(
        100.0 * SUM(CASE WHEN i.result = 'Pass' THEN 1 ELSE 0 END) /
        NULLIF(COUNT(i.inspection_id), 0), 2
    ) AS pass_rate_pct
FROM restaurants r
JOIN inspections i ON r.restaurant_id = i.restaurant_id
GROUP BY r.city
ORDER BY pass_rate_pct DESC;

-- ============================================================================
-- 2. TOP VIOLATIONS
-- ============================================================================
-- Power BI: Horizontal bar chart - Most common violations
SELECT
    v.violation_description,
    v.violation_category,
    COUNT(*) AS violation_count,
    SUM(CASE WHEN v.critical_flag THEN 1 ELSE 0 END) AS critical_count,
    ROUND(
        100.0 * SUM(CASE WHEN v.critical_flag THEN 1 ELSE 0 END) /
        NULLIF(COUNT(*), 0), 2
    ) AS critical_pct
FROM violations v
GROUP BY v.violation_description, v.violation_category
ORDER BY violation_count DESC
LIMIT 25;

-- ============================================================================
-- 3. RISK SCORE DISTRIBUTION
-- ============================================================================
-- Power BI: Donut chart - Risk level distribution
SELECT
    rs.risk_level,
    COUNT(*) AS restaurant_count,
    ROUND(AVG(rs.risk_score), 2) AS avg_risk_score,
    MIN(rs.risk_score) AS min_score,
    MAX(rs.risk_score) AS max_score
FROM risk_scores rs
GROUP BY rs.risk_level
ORDER BY avg_risk_score DESC;

-- ============================================================================
-- 4. INSPECTION TRENDS OVER TIME
-- ============================================================================
-- Power BI: Line chart - Monthly inspection trends
SELECT
    DATE_TRUNC('month', i.inspection_date) AS inspection_month,
    COUNT(*) AS total_inspections,
    SUM(CASE WHEN i.result = 'Pass' THEN 1 ELSE 0 END) AS passes,
    SUM(CASE WHEN i.result = 'Fail' THEN 1 ELSE 0 END) AS failures,
    ROUND(
        100.0 * SUM(CASE WHEN i.result = 'Pass' THEN 1 ELSE 0 END) /
        NULLIF(COUNT(*), 0), 2
    ) AS pass_rate_pct
FROM inspections i
GROUP BY DATE_TRUNC('month', i.inspection_date)
ORDER BY inspection_month;

-- ============================================================================
-- 5. GEOGRAPHIC HOTSPOTS
-- ============================================================================
-- Power BI: Map visual - Violation density by zip code
SELECT
    r.zip_code,
    r.city,
    AVG(r.latitude) AS avg_latitude,
    AVG(r.longitude) AS avg_longitude,
    COUNT(DISTINCT r.restaurant_id) AS restaurant_count,
    COUNT(v.violation_id) AS total_violations,
    SUM(CASE WHEN v.critical_flag THEN 1 ELSE 0 END) AS critical_violations,
    ROUND(
        COUNT(v.violation_id)::DECIMAL / NULLIF(COUNT(DISTINCT r.restaurant_id), 0), 2
    ) AS violations_per_restaurant
FROM restaurants r
JOIN inspections i ON r.restaurant_id = i.restaurant_id
JOIN violations v ON i.inspection_id = v.inspection_id
WHERE r.latitude IS NOT NULL AND r.longitude IS NOT NULL
GROUP BY r.zip_code, r.city
ORDER BY total_violations DESC;

-- ============================================================================
-- 6. REPEAT OFFENDERS
-- ============================================================================
-- Power BI: Table - Restaurants with multiple failures
SELECT
    r.restaurant_id,
    r.name,
    r.address,
    r.city,
    COUNT(i.inspection_id) AS total_inspections,
    SUM(CASE WHEN i.result = 'Fail' THEN 1 ELSE 0 END) AS failure_count,
    rs.risk_score,
    rs.risk_level
FROM restaurants r
JOIN inspections i ON r.restaurant_id = i.restaurant_id
LEFT JOIN risk_scores rs ON r.restaurant_id = rs.restaurant_id
GROUP BY r.restaurant_id, r.name, r.address, r.city, rs.risk_score, rs.risk_level
HAVING SUM(CASE WHEN i.result = 'Fail' THEN 1 ELSE 0 END) >= 2
ORDER BY failure_count DESC;

-- ============================================================================
-- 7. ML PREDICTIONS DASHBOARD
-- ============================================================================
-- Power BI: Scatter plot - Risk score vs failure probability
SELECT
    r.name,
    r.city,
    r.category,
    rs.risk_score,
    rs.risk_level,
    p.failure_probability,
    p.predicted_result,
    p.model_name,
    p.prediction_date
FROM predictions p
JOIN restaurants r ON p.restaurant_id = r.restaurant_id
LEFT JOIN risk_scores rs ON r.restaurant_id = rs.restaurant_id
WHERE p.prediction_date = (
    SELECT MAX(p2.prediction_date)
    FROM predictions p2
    WHERE p2.restaurant_id = p.restaurant_id
)
ORDER BY p.failure_probability DESC;

-- ============================================================================
-- 8. COMPLIANCE IMPROVEMENT TRENDS
-- ============================================================================
-- Power BI: Area chart - Year-over-year pass rate improvement
SELECT
    EXTRACT(YEAR FROM i.inspection_date) AS inspection_year,
    r.category,
    COUNT(*) AS inspections,
    ROUND(
        100.0 * SUM(CASE WHEN i.result = 'Pass' THEN 1 ELSE 0 END) /
        NULLIF(COUNT(*), 0), 2
    ) AS pass_rate_pct
FROM inspections i
JOIN restaurants r ON i.restaurant_id = r.restaurant_id
GROUP BY EXTRACT(YEAR FROM i.inspection_date), r.category
ORDER BY inspection_year, r.category;

-- ============================================================================
-- 9. CRITICAL VIOLATION FREQUENCY
-- ============================================================================
-- Power BI: Stacked column - Critical vs non-critical by category
SELECT
    v.violation_category,
    SUM(CASE WHEN v.critical_flag THEN 1 ELSE 0 END) AS critical_count,
    SUM(CASE WHEN NOT v.critical_flag THEN 1 ELSE 0 END) AS non_critical_count,
    COUNT(*) AS total_count
FROM violations v
WHERE v.violation_category IS NOT NULL
GROUP BY v.violation_category
ORDER BY total_count DESC;

-- ============================================================================
-- 10. KPI SUMMARY (Single Card Values)
-- ============================================================================
SELECT
    (SELECT COUNT(*) FROM restaurants WHERE status = 'Open') AS open_restaurants,
    (SELECT COUNT(*) FROM inspections) AS total_inspections,
    (SELECT ROUND(
        100.0 * SUM(CASE WHEN result = 'Pass' THEN 1 ELSE 0 END) /
        NULLIF(COUNT(*), 0), 2
    ) FROM inspections) AS overall_pass_rate,
    (SELECT COUNT(*) FROM violations WHERE critical_flag = TRUE) AS critical_violations,
    (SELECT ROUND(AVG(risk_score), 2) FROM risk_scores) AS avg_risk_score,
    (SELECT COUNT(*) FROM risk_scores WHERE risk_level = 'High Risk') AS high_risk_count;
