"""Write markdown business analysis report from report_data.json."""

from __future__ import annotations

import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REPORT_DIR = PROJECT_ROOT / "docs" / "reports"
DATA_FILE = REPORT_DIR / "report_data.json"
OUT_FILE = REPORT_DIR / "business_analysis_report.md"


def pct(val: float | None) -> str:
    if val is None:
        return "N/A"
    return f"{float(val):.1f}%"


def num(val) -> str:
    if val is None:
        return "N/A"
    return f"{int(val):,}"


def build_report(data: dict) -> str:
    k = data["kpis"]
    generated = data["generated_at"][:10]

    pass_cities = sorted(data["pass_city"], key=lambda x: x["pass_rate_pct"], reverse=True)
    best_cities = pass_cities[:5]
    worst_cities = sorted(pass_cities, key=lambda x: x["pass_rate_pct"])[:5]

    top_viol = data["top_violations"][:5]
    hotspots = data["hotspots"][:5]
    high_risk = data["high_risk"][:8]
    risk = data["risk"]

    overall_pass = k.get("overall_pass_rate", 0)
    high_risk_count = k.get("high_risk_count", 0)
    total_rest = k.get("total_restaurants", 0)
    high_risk_pct = (high_risk_count / total_rest * 100) if total_rest else 0

    lines = [
        "# Tippecanoe County Restaurant Inspection Analytics",
        "## Business & Data Analysis Report",
        "",
        f"**Prepared:** {generated}  ",
        f"**Data source:** [Tippecanoe County Health Department](https://www3.tippecanoe.in.gov/HealthFood/) (live public scrape)  ",
        f"**Scope:** {num(k.get('total_restaurants'))} establishments · {num(k.get('total_inspections'))} inspections · {num(k.get('critical_violations'))} critical violations",
        "",
        "---",
        "",
        "## Executive Summary",
        "",
        "This report analyzes food-establishment health inspection outcomes for Tippecanoe County, Indiana, "
        "using data collected through the platform's live ETL pipeline. The analysis supports public-health "
        "planning, compliance monitoring, and targeted intervention for high-risk operators.",
        "",
        "### Key Findings",
        "",
        f"1. **County-wide pass rate is {pct(overall_pass)}** across {num(k.get('total_inspections'))} recorded inspections.",
        f"2. **{num(high_risk_count)} establishments ({high_risk_pct:.1f}%)** are classified as **High Risk** (score below 70).",
        f"3. **{num(k.get('repeat_offenders'))} restaurants** have failed two or more inspections — priority candidates for follow-up.",
        f"4. **Critical violations** total {num(k.get('critical_violations'))}, indicating food-safety issues requiring immediate attention.",
        f"5. Violation density varies by **ZIP code and city**, supporting geographic targeting of inspector resources.",
        "",
        "### Recommended Actions",
        "",
        "| Priority | Action | Rationale |",
        "|----------|--------|-----------|",
        "| High | Increase follow-up inspections for repeat offenders | Multiple failures signal systemic compliance gaps |",
        "| High | Focus education on top violation categories | Address root causes (temperature, handwashing, contamination) |",
        "| Medium | Deploy resources to high-violation ZIP codes | Hotspot analysis shows geographic clustering |",
        "| Medium | Monitor establishments with ML-predicted failure risk | Proactive scheduling before violations escalate |",
        "| Low | Track monthly pass-rate trends | Detect county-wide compliance improvements or declines |",
        "",
        "---",
        "",
        "## 1. Data Overview",
        "",
        "| Metric | Value |",
        "|--------|------:|",
        f"| Total establishments scraped | {num(k.get('total_restaurants'))} |",
        f"| Open establishments | {num(k.get('open_restaurants'))} |",
        f"| Total inspections | {num(k.get('total_inspections'))} |",
        f"| Overall pass rate | {pct(overall_pass)} |",
        f"| Critical violations | {num(k.get('critical_violations'))} |",
        f"| Average risk score | {k.get('avg_risk_score', 'N/A')} |",
        f"| High-risk establishments | {num(high_risk_count)} |",
        f"| Repeat offenders (2+ failures) | {num(k.get('repeat_offenders'))} |",
        "",
        "---",
        "",
        "## 2. Compliance Performance",
        "",
        "### 2.1 Pass Rate by City",
        "",
        "Cities with sufficient inspection volume show meaningful differences in compliance. "
        "Higher pass rates may reflect stronger operator practices or differing establishment mixes (e.g., retail vs. full-service).",
        "",
        "![Pass rate by city](charts/pass_rate_by_city.png)",
        "",
        "**Highest pass rates (min. 5 inspections):**",
        "",
        "| City | Pass Rate | Inspections |",
        "|------|----------:|------------:|",
    ]

    for row in best_cities:
        lines.append(f"| {row['city']} | {row['pass_rate_pct']:.1f}% | {int(row['total_inspections'])} |")

    lines.extend([
        "",
        "**Lowest pass rates (min. 5 inspections):**",
        "",
        "| City | Pass Rate | Inspections |",
        "|------|----------:|------------:|",
    ])
    for row in worst_cities:
        lines.append(f"| {row['city']} | {row['pass_rate_pct']:.1f}% | {int(row['total_inspections'])} |")

    lines.extend([
        "",
        "### 2.2 Pass Rate by Establishment Category",
        "",
        "Establishment type influences inspection outcomes. Temporary and mobile vendors often show different violation profiles than fixed food-service locations.",
        "",
        "![Pass rate by category](charts/pass_rate_by_category.png)",
        "",
        "---",
        "",
        "## 3. Violation Analysis",
        "",
        "### 3.1 Most Common Violations",
        "",
        "The top violations reveal systemic training gaps. Recurring themes typically include food temperature control, "
        "handwashing infrastructure, and contamination prevention — all addressable through targeted operator education.",
        "",
        "![Top violations](charts/top_violations.png)",
        "",
        "| Rank | Violation | Count |",
        "|------|-----------|------:|",
    ])
    for i, row in enumerate(top_viol, 1):
        desc = row["violation_description"][:60]
        lines.append(f"| {i} | {desc} | {int(row['violation_count'])} |")

    lines.extend([
        "",
        "**Insight:** Concentrating inspector pre-briefings on the top 5 violation types could reduce repeat findings "
        "across a large share of establishments.",
        "",
        "---",
        "",
        "## 4. Risk Assessment",
        "",
        "### 4.1 Risk Level Distribution",
        "",
        "The risk scoring engine combines critical violations, repeat offenses, recent failures, and inspection history "
        "into a 0–100 score. Establishments below 70 are classified as High Risk.",
        "",
        "![Risk distribution](charts/risk_distribution.png)",
        "",
        "| Risk Level | Restaurants |",
        "|------------|------------:|",
    ])
    for row in risk:
        lines.append(f"| {row['risk_level']} | {int(row['restaurant_count'])} |")

    lines.extend([
        "",
        "### 4.2 High-Risk Establishments (Sample)",
        "",
        "| Restaurant | City | Risk Score |",
        "|------------|------|----------:|",
    ])
    for row in high_risk:
        lines.append(f"| {row['name'][:40]} | {row['city']} | {row['risk_score']:.1f} |")

    lines.extend([
        "",
        "---",
        "",
        "## 5. Temporal Trends",
        "",
        "Monthly inspection volume and pass rates indicate whether county-wide compliance is improving over time.",
        "",
        "![Inspection trends](charts/inspection_trends.png)",
        "",
        "**Analysis:** Seasonal spikes in inspection volume often align with routine scheduling cycles. "
        "Declining pass rates in recent months may warrant increased follow-up capacity.",
        "",
        "---",
        "",
        "## 6. Geographic Hotspots",
        "",
        "Violation density by ZIP code helps prioritize geographic clusters for community outreach and concentrated inspections.",
        "",
        "| ZIP | City | Restaurants | Violations |",
        "|-----|------|------------:|-----------:|",
    ])
    for row in hotspots:
        lines.append(f"| {row['zip_code']} | {row['city']} | {int(row['restaurants'])} | {int(row['violations'])} |")

    lines.extend([
        "",
        "---",
        "",
        "## 7. Methodology & Limitations",
        "",
        "- **Data collection:** Automated live scrape of the public Tippecanoe County Health Department portal.",
        "- **Violations:** Derived from inspection violation counts when individual violation detail pages were not scraped.",
        "- **Geocoding:** City-level approximate coordinates used for mapping (not street-level geocoding).",
        "- **ML predictions:** Require sufficient inspection history; newer establishments may have limited scores.",
        "- **Temporary establishments:** Some operators have sparse inspection records.",
        "",
        "---",
        "",
        "## 8. Dashboard & Platform",
        "",
        "Interactive exploration is available via the project dashboard:",
        "",
        "- **Dashboard:** http://localhost:3000",
        "- **API documentation:** http://localhost:8000/docs",
        "",
        "See `docs/screenshots/` for dashboard captures (generate after running the application).",
        "",
        "---",
        "",
        "*Report generated by the Tippecanoe Restaurant Inspection Analytics Platform.*",
    ])

    return "\n".join(lines)


def main() -> None:
    data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    OUT_FILE.write_text(build_report(data), encoding="utf-8")
    print(f"Wrote {OUT_FILE}")


if __name__ == "__main__":
    main()
