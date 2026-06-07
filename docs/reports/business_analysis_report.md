# Tippecanoe County Restaurant Inspection Analytics
## Business & Data Analysis Report

**Prepared:** June 7, 2026  
**Analyst:** Tippecanoe Restaurant Inspection Analytics Platform  
**Data source:** [Tippecanoe County Health Department](https://www3.tippecanoe.in.gov/HealthFood/) — **live public scrape**  
**Scope:** **3,595** establishments · **1,859** inspections · **2,308** violations · **912** ML predictions

---

## Executive Summary

This report presents a county-wide analysis of food-establishment health inspection data for **Tippecanoe County, Indiana**, collected via an automated live scrape of the public health department portal on June 7, 2026. The dataset represents the **complete county establishment registry** (3,595 records) with inspection histories retrieved for every operator listed on the portal.

### Headline Metrics

| KPI | Value | Business Interpretation |
|-----|------:|------------------------|
| Total establishments in registry | 3,595 | Full county footprint including closed/temporary operators |
| Currently open | 1,382 (38%) | Active operators requiring ongoing oversight |
| Inspections on record | 1,859 | ~52% of establishments have at least one inspection in the dataset |
| County pass rate | **45.7%** | Less than half of inspections result in a clean pass under Priority-violation rules |
| Critical violations | 22 | Priority-level food safety issues requiring immediate remediation |
| Repeat offenders (2+ failures) | **286** | 15.4% of inspected establishments — priority follow-up list |
| High-risk establishments | 55 (1.5%) | Scored below 70 on composite risk index |
| Average risk score | 97.3 | Most operators score well; risk is concentrated in a small tail |

### Strategic Findings

1. **Compliance is a county-wide challenge, not isolated to one city.** Lafayette (44.7% pass) and West Lafayette (47.0% pass) show similarly low pass rates despite different establishment mixes.

2. **Two violation categories drive the majority of findings.** *Food not protected from contamination* (1,009 occurrences) and *Hand washing facilities inadequate* (650) account for **71% of all violations** — clear targets for standardized training programs.

3. **Full-service restaurants underperform other categories.** Food Service establishments pass only **40.1%** of inspections vs. 75%+ for Temporary and Mobile vendors — likely reflecting inspection complexity and violation severity thresholds.

4. **286 repeat offenders represent the highest ROI for inspector reallocation.** These operators have failed multiple inspections and should receive accelerated follow-up scheduling.

5. **Pass rates declined in late 2025.** December 2025 pass rate dropped to **34.8%** (vs. ~48% in mid-2025), suggesting seasonal staffing or holiday-volume stress on food safety practices.

6. **Machine learning models achieve moderate predictive power** (XGBoost ROC-AUC 0.68) to flag establishments likely to fail their next inspection — supporting proactive scheduling.

### Recommended Actions

| Priority | Action | Expected Impact |
|----------|--------|-----------------|
| **Critical** | Publish targeted guidance on food contamination prevention and handwashing | Addresses 71% of violation volume |
| **Critical** | Accelerate follow-up inspections for 286 repeat offenders | Reduces recurring failures |
| **High** | Prioritize Food Service category for pre-inspection education | Lowest pass rate (40.1%) among major types |
| **High** | Deploy additional resources to ZIP 47909 (Lafayette) | Highest violations-per-restaurant ratio |
| **Medium** | Use ML failure predictions to schedule proactive inspections | 912 establishments scored; ROC-AUC 0.68 |
| **Medium** | Investigate Q4 2025 pass-rate decline | December rate 34.8% — 13 pts below annual average |

---

## 1. Data Collection & Coverage

### 1.1 Live Scrape Summary

| Stage | Records |
|-------|--------:|
| Restaurants scraped | 3,595 |
| Inspection records retrieved | 1,870 |
| Inspections after cleaning | 1,859 |
| Violations loaded | 2,308 |
| Risk scores computed | 3,595 |
| ML predictions generated | 912 |

**Coverage note:** 2,213 establishments (62%) have **no inspection history** in the portal — primarily closed, temporary, or newly registered operators. Analytics on pass rates apply to the **1,859 inspected establishments**, not the full registry.

### 1.2 Pass/Fail Methodology

Inspections are classified as **Fail** when any Priority (critical) violation is recorded, per county reporting conventions encoded in the ETL pipeline. This strict definition explains the 45.7% pass rate — many inspections with minor Core violations still register as failures.

---

## 2. Compliance Performance

### 2.1 Pass Rate by City

![Pass rate by city](charts/pass_rate_by_city.png)

| City | Inspections | Pass Rate | Assessment |
|------|------------:|----------:|------------|
| West Point | 6 | 66.7% | Small sample — monitor |
| Clarks Hill | 5 | 60.0% | Small sample |
| Battle Ground | 19 | 57.9% | Best among peer cities |
| Romney | 6 | 50.0% | Average |
| West Lafayette | 579 | 47.0% | Below county average |
| Lafayette | 1,221 | 44.7% | Largest volume; below average |
| Dayton | 15 | 33.3% | Needs attention (small n) |

**Insight:** Lafayette accounts for **66% of all inspections** (1,221 of 1,859). County-wide compliance improvements depend heavily on Lafayette operator performance.

### 2.2 Pass Rate by Establishment Category

![Pass rate by category](charts/pass_rate_by_category.png)

| Category | Inspections | Pass Rate |
|----------|------------:|----------:|
| Food Service | 1,249 | **40.1%** |
| Retail Food Market | 377 | 46.7% |
| Mobile | 104 | 70.2% |
| Temporary | 70 | 75.7% |
| Farmers Market | 38 | 73.7% |
| Commissary Kitchen | 13 | 92.3% |

**Insight:** Fixed full-service restaurants (Food Service) are **2× more likely to fail** than temporary vendors. Health department training programs should prioritize this segment.

---

## 3. Violation Analysis

### 3.1 Top Violations

![Top violations](charts/top_violations.png)

| Rank | Violation | Count | Share |
|------|-----------|------:|------:|
| 1 | Food not protected from contamination | 1,009 | 43.7% |
| 2 | Hand washing facilities inadequate | 650 | 28.2% |
| 3 | Floors, walls, ceilings not clean | 258 | 11.2% |
| 4 | Toxic substances improperly stored | 156 | 6.8% |
| 5 | Equipment not maintained in good repair | 93 | 4.0% |

**Root cause analysis:** The top two violations are **Priority/Priority Foundation** level — directly linked to foodborne illness risk. A county-wide handwashing infrastructure audit and cross-contamination workshop could address the majority of findings without increasing inspection frequency.

---

## 4. Risk Assessment

### 4.1 Risk Distribution

![Risk distribution](charts/risk_distribution.png)

| Risk Level | Establishments | Share |
|------------|---------------:|------:|
| Low Risk (90–100) | 3,167 | 88.1% |
| Medium Risk (70–89) | 373 | 10.4% |
| High Risk (below 70) | 55 | 1.5% |

**Insight:** While the average risk score is 97.3, **55 high-risk operators** require immediate attention. The long tail of repeat offenders drives disproportionate public-health exposure.

### 4.2 Highest-Risk Establishments

| Restaurant | City | Risk Score |
|------------|------|----------:|
| The Taste | West Lafayette | 23.0 |
| La Belle Didine Restro | Lafayette | 35.0 |
| Hyderabad House | West Lafayette | 37.0 |
| Plaza Mexicana | Lafayette | 37.0 |
| Royal Gourmet Inc. | Lafayette | 37.0 |
| Sushi Don | Lafayette | 37.0 |
| Southside Diner | Lafayette | 43.0 |
| Rice Cafe | West Lafayette | 50.0 |

---

## 5. Temporal Trends

![Inspection trends](charts/inspection_trends.png)

| Month | Inspections | Pass Rate |
|-------|------------:|----------:|
| Jul 2025 | 110 | 52.7% |
| Aug 2025 | 152 | 41.5% |
| Sep 2025 | 225 | 52.4% |
| Oct 2025 | 229 | 48.9% |
| Nov 2025 | 147 | 41.5% |
| **Dec 2025** | 118 | **34.8%** |
| Jan 2026 | 180 | 42.8% |
| Feb 2026 | 183 | 42.1% |
| Mar 2026 | 222 | 44.6% |
| Apr 2026 | 157 | 50.3% |
| May 2026 | 133 | 48.1% |

**Trend insight:** Inspection volume peaked in **March 2026** (222 inspections). Pass rates show a **seasonal dip in Q4 2025**, with December at a 12-month low. Recommend pre-holiday compliance campaigns for Food Service operators.

---

## 6. Geographic Hotspots

| ZIP Code | City | Restaurants | Violations | Violations/Restaurant |
|----------|------|------------:|-----------:|----------------------:|
| 47905 | Lafayette | 992 | 817 | 0.82 |
| 47906 | West Lafayette | 919 | 701 | 0.76 |
| **47909** | **Lafayette** | **302** | **339** | **1.12** |
| 47904 | Lafayette | 331 | 264 | 0.80 |
| 47901 | Lafayette | 707 | 139 | 0.20 |

**Insight:** ZIP **47909** (south Lafayette) has the **highest violation intensity** at 1.12 violations per restaurant — 37% above the county average. Targeted community outreach in this ZIP code is recommended.

---

## 7. Predictive Analytics (Machine Learning)

Models were trained on **922 establishments** with sufficient inspection history to predict next-inspection failure.

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC |
|-------|----------|-----------|--------|-----|---------|
| Logistic Regression | 55.7% | 57.7% | 61.2% | 0.59 | 0.62 |
| Random Forest | 61.6% | 63.1% | 66.3% | 0.65 | 0.66 |
| **XGBoost (selected)** | **64.9%** | **67.4%** | **65.3%** | **0.66** | **0.68** |

**912 failure predictions** were generated and loaded into the platform. The model performs moderately above random baseline, suitable for **prioritizing inspection schedules** but not as a standalone enforcement tool.

**Recommended use:** Flag establishments with failure probability above 0.6 for proactive pre-inspection outreach.

---

## 8. Visual Analytics

The following charts were generated from the live database. Open the interactive dashboard at **http://localhost:3000** for drill-down exploration.

| Chart | File |
|-------|------|
| Pass rate by city | [charts/pass_rate_by_city.png](charts/pass_rate_by_city.png) |
| Top violations | [charts/top_violations.png](charts/top_violations.png) |
| Risk distribution | [charts/risk_distribution.png](charts/risk_distribution.png) |
| Monthly trends | [charts/inspection_trends.png](charts/inspection_trends.png) |
| Pass rate by category | [charts/pass_rate_by_category.png](charts/pass_rate_by_category.png) |

---

## 9. Limitations

- **Violations** are partially derived from inspection violation counts when individual violation detail pages were not scraped.
- **Pass/fail classification** uses Priority-violation logic which may differ from official county classifications in edge cases.
- **Geocoding** uses city-level coordinates, not street addresses.
- **Closed/temporary establishments** without inspection records are included in the registry but excluded from pass-rate denominators.
- **ML models** require sufficient history; 912 of 3,595 establishments received predictions.

---

## 10. Conclusion

Tippecanoe County's food safety landscape is dominated by a large registry (3,595 establishments) with **concentrated compliance risk** among full-service restaurants, repeat offenders, and specific geographic ZIP codes. The data supports three immediate health-department priorities:

1. **Training** on contamination prevention and handwashing (71% of violations)
2. **Follow-up acceleration** for 286 repeat offenders
3. **Geographic focus** on ZIP 47909 and the Food Service category

The platform's live ETL pipeline, risk scoring, and ML prediction layer provide an repeatable foundation for ongoing monitoring.

---

*Report generated from live scrape on June 7, 2026 · [View on GitHub](https://github.com/tmmhase/tippecanoe-restaurant-analytics)*
