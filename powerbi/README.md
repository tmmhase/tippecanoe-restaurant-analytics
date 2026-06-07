# Power BI Dashboard

This folder contains the Power BI dashboard (`dashboard.pbix`) and supporting SQL queries for the Tippecanoe Restaurant Inspection Analytics Platform.

## Setup Instructions

1. Install [Power BI Desktop](https://powerbi.microsoft.com/desktop/)
2. Open Power BI Desktop → **Get Data** → **PostgreSQL database**
3. Connect to: `localhost:5432` / database: `tippecanoe_analytics`
4. Use credentials from `.env.example`
5. Import queries from `../sql/queries.sql`

## Dashboard Pages

### Page 1: Executive Summary
- **KPI Cards**: Open restaurants, pass rate, critical violations, high-risk count
- **Source Query**: Section 10 in `queries.sql` (KPI Summary)

### Page 2: Pass Rates
- **Clustered Bar Chart**: Pass rate by city
- **Donut Chart**: Pass/fail distribution
- **Source Query**: Section 1 in `queries.sql`

### Page 3: Violations
- **Horizontal Bar Chart**: Top 25 violations
- **Stacked Column**: Critical vs non-critical by category
- **Source Queries**: Sections 2 and 9

### Page 4: Risk & Predictions
- **Donut Chart**: Risk level distribution
- **Scatter Plot**: Risk score vs failure probability
- **Source Queries**: Sections 3 and 7

### Page 5: Trends
- **Line Chart**: Monthly inspection trends
- **Area Chart**: Year-over-year compliance by category
- **Source Queries**: Sections 4 and 8

### Page 6: Geographic
- **Map Visual**: Violation density by zip code
- **Table**: Repeat offenders
- **Source Queries**: Sections 5 and 6

## Creating dashboard.pbix

Since `.pbix` files are binary and environment-specific, create the dashboard manually:

1. Run the ETL pipeline to populate data
2. Connect Power BI to PostgreSQL
3. Create visuals using the query mappings above
4. Save as `dashboard.pbix` in this folder

## Refresh Schedule

Configure automatic refresh in Power BI Service:
- **Frequency**: Daily at 6:00 AM
- **Gateway**: On-premises data gateway for PostgreSQL
