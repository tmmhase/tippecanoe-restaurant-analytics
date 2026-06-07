"""Generate business analysis report charts and summary metrics from PostgreSQL."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from sqlalchemy import create_engine, text

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REPORT_DIR = PROJECT_ROOT / "docs" / "reports"
CHART_DIR = REPORT_DIR / "charts"

plt.style.use("seaborn-v0_8-whitegrid")


def get_engine():
    import os
    from dotenv import load_dotenv

    load_dotenv(PROJECT_ROOT / ".env")
    url = os.getenv(
        "DATABASE_URL",
        "postgresql://tippecanoe:tippecanoe_secret@localhost:5433/tippecanoe_analytics",
    )
    return create_engine(url)


def fetch_df(engine, query: str) -> pd.DataFrame:
    with engine.connect() as conn:
        return pd.read_sql(text(query), conn)


def save_pass_rate_by_city(df: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(10, 6))
    top = df.sort_values("pass_rate_pct", ascending=True).tail(12)
    colors = ["#16a34a" if x >= 80 else "#f59e0b" if x >= 60 else "#dc2626" for x in top["pass_rate_pct"]]
    ax.barh(top["city"], top["pass_rate_pct"], color=colors)
    ax.set_xlabel("Pass Rate (%)")
    ax.set_ylabel("City")
    ax.set_title("Inspection Pass Rate by City (Top 12 by Volume)")
    ax.set_xlim(0, 100)
    for i, v in enumerate(top["pass_rate_pct"]):
        ax.text(v + 1, i, f"{v:.1f}%", va="center", fontsize=9)
    fig.tight_layout()
    path = CHART_DIR / "pass_rate_by_city.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def save_top_violations(df: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(10, 7))
    top = df.head(10).sort_values("violation_count")
    ax.barh(top["violation_description"], top["violation_count"], color="#2563eb")
    ax.set_xlabel("Number of Occurrences")
    ax.set_title("Top 10 Most Common Violations")
    fig.tight_layout()
    path = CHART_DIR / "top_violations.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def save_risk_distribution(df: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(7, 7))
    colors = {"Low Risk": "#16a34a", "Medium Risk": "#f59e0b", "High Risk": "#dc2626"}
    labels = df["risk_level"].tolist()
    sizes = df["restaurant_count"].tolist()
    pie_colors = [colors.get(l, "#64748b") for l in labels]
    ax.pie(sizes, labels=[f"{l}\n({s})" for l, s in zip(labels, sizes)], colors=pie_colors, autopct="%1.1f%%", startangle=90)
    ax.set_title("Restaurant Risk Level Distribution")
    fig.tight_layout()
    path = CHART_DIR / "risk_distribution.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def save_inspection_trends(df: pd.DataFrame) -> Path:
    fig, ax1 = plt.subplots(figsize=(11, 5))
    df = df.copy()
    df["inspection_month"] = pd.to_datetime(df["inspection_month"])
    df = df.sort_values("inspection_month")
    ax1.bar(df["inspection_month"], df["total_inspections"], color="#93c5fd", label="Inspections", width=20)
    ax1.set_ylabel("Inspection Count")
    ax1.set_xlabel("Month")
    ax2 = ax1.twinx()
    ax2.plot(df["inspection_month"], df["pass_rate_pct"], color="#16a34a", marker="o", linewidth=2, label="Pass Rate")
    ax2.set_ylabel("Pass Rate (%)")
    ax2.set_ylim(0, 100)
    ax1.set_title("Monthly Inspection Volume and Pass Rate Trend")
    fig.autofmt_xdate()
    fig.tight_layout()
    path = CHART_DIR / "inspection_trends.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def save_category_pass_rates(df: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(10, 5))
    top = df.sort_values("total_inspections", ascending=False).head(8)
    ax.bar(top["category"], top["pass_rate_pct"], color="#6366f1")
    ax.set_ylabel("Pass Rate (%)")
    ax.set_xlabel("Establishment Category")
    ax.set_title("Pass Rate by Establishment Category")
    plt.xticks(rotation=25, ha="right")
    fig.tight_layout()
    path = CHART_DIR / "pass_rate_by_category.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def save_kpi_summary(engine) -> dict:
    kpis = fetch_df(
        engine,
        """
        SELECT
            (SELECT COUNT(*) FROM restaurants WHERE status = 'Open') AS open_restaurants,
            (SELECT COUNT(*) FROM restaurants) AS total_restaurants,
            (SELECT COUNT(*) FROM inspections) AS total_inspections,
            (SELECT ROUND(100.0 * SUM(CASE WHEN result = 'Pass' THEN 1 ELSE 0 END) /
                NULLIF(COUNT(*), 0), 2) FROM inspections) AS overall_pass_rate,
            (SELECT COUNT(*) FROM violations WHERE critical_flag = true) AS critical_violations,
            (SELECT ROUND(AVG(risk_score), 2) FROM risk_scores) AS avg_risk_score,
            (SELECT COUNT(*) FROM risk_scores WHERE risk_level = 'High Risk') AS high_risk_count
        """,
    ).iloc[0].to_dict()

    repeat_offenders = fetch_df(
        engine,
        """
        SELECT COUNT(*) AS repeat_offenders FROM (
            SELECT r.restaurant_id
            FROM restaurants r
            JOIN inspections i ON r.restaurant_id = i.restaurant_id
            WHERE i.result = 'Fail'
            GROUP BY r.restaurant_id
            HAVING COUNT(*) >= 2
        ) t
        """,
    ).iloc[0]["repeat_offenders"]

    kpis["repeat_offenders"] = int(repeat_offenders)
    return kpis


def main() -> None:
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    engine = get_engine()

    pass_city = fetch_df(
        engine,
        """
        SELECT r.city, COUNT(i.inspection_id) AS total_inspections,
            ROUND(100.0 * SUM(CASE WHEN i.result = 'Pass' THEN 1 ELSE 0 END) /
            NULLIF(COUNT(i.inspection_id), 0), 2) AS pass_rate_pct
        FROM restaurants r JOIN inspections i ON r.restaurant_id = i.restaurant_id
        GROUP BY r.city HAVING COUNT(i.inspection_id) >= 5
        ORDER BY total_inspections DESC
        """,
    )

    top_violations = fetch_df(
        engine,
        """
        SELECT violation_description, COUNT(*) AS violation_count
        FROM violations GROUP BY violation_description
        ORDER BY violation_count DESC LIMIT 15
        """,
    )

    risk = fetch_df(
        engine,
        """
        SELECT risk_level, COUNT(*) AS restaurant_count
        FROM risk_scores GROUP BY risk_level
        """,
    )

    trends = fetch_df(
        engine,
        """
        SELECT DATE_TRUNC('month', inspection_date) AS inspection_month,
            COUNT(*) AS total_inspections,
            ROUND(100.0 * SUM(CASE WHEN result = 'Pass' THEN 1 ELSE 0 END) /
            NULLIF(COUNT(*), 0), 2) AS pass_rate_pct
        FROM inspections GROUP BY 1 ORDER BY 1
        """,
    )

    category = fetch_df(
        engine,
        """
        SELECT r.category, COUNT(i.inspection_id) AS total_inspections,
            ROUND(100.0 * SUM(CASE WHEN i.result = 'Pass' THEN 1 ELSE 0 END) /
            NULLIF(COUNT(i.inspection_id), 0), 2) AS pass_rate_pct
        FROM restaurants r JOIN inspections i ON r.restaurant_id = i.restaurant_id
        GROUP BY r.category HAVING COUNT(i.inspection_id) >= 3
        ORDER BY total_inspections DESC
        """,
    )

    hotspots = fetch_df(
        engine,
        """
        SELECT r.zip_code, r.city, COUNT(DISTINCT r.restaurant_id) AS restaurants,
            COUNT(v.violation_id) AS violations
        FROM restaurants r
        LEFT JOIN inspections i ON r.restaurant_id = i.restaurant_id
        LEFT JOIN violations v ON i.inspection_id = v.inspection_id
        WHERE r.zip_code IS NOT NULL
        GROUP BY r.zip_code, r.city
        ORDER BY violations DESC LIMIT 10
        """,
    )

    high_risk = fetch_df(
        engine,
        """
        SELECT r.name, r.city, rs.risk_score, rs.risk_level
        FROM risk_scores rs JOIN restaurants r ON rs.restaurant_id = r.restaurant_id
        WHERE rs.risk_level = 'High Risk'
        ORDER BY rs.risk_score ASC LIMIT 15
        """,
    )

    kpis = save_kpi_summary(engine)

    charts = {
        "pass_rate_by_city": str(save_pass_rate_by_city(pass_city)),
        "top_violations": str(save_top_violations(top_violations)),
        "risk_distribution": str(save_risk_distribution(risk)),
        "inspection_trends": str(save_inspection_trends(trends)),
        "pass_rate_by_category": str(save_category_pass_rates(category)),
    }

    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "kpis": kpis,
        "charts": charts,
        "pass_city": pass_city.to_dict(orient="records"),
        "top_violations": top_violations.to_dict(orient="records"),
        "risk": risk.to_dict(orient="records"),
        "trends": trends.astype(str).to_dict(orient="records"),
        "category": category.to_dict(orient="records"),
        "hotspots": hotspots.to_dict(orient="records"),
        "high_risk": high_risk.to_dict(orient="records"),
    }

    out = REPORT_DIR / "report_data.json"
    out.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
    print(json.dumps({"status": "ok", "kpis": kpis, "charts": charts}, indent=2))


if __name__ == "__main__":
    main()
