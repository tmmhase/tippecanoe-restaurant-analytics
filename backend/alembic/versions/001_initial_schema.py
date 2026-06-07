"""Initial database schema

Revision ID: 001
Revises:
Create Date: 2026-06-07

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "restaurants",
        sa.Column("restaurant_id", sa.Integer(), nullable=False),
        sa.Column("establishment_num", sa.String(length=50), nullable=True),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("address", sa.String(length=500), nullable=False),
        sa.Column("city", sa.String(length=100), nullable=False),
        sa.Column("state", sa.String(length=2), nullable=True),
        sa.Column("zip_code", sa.String(length=10), nullable=True),
        sa.Column("category", sa.String(length=100), nullable=True),
        sa.Column("status", sa.String(length=50), nullable=True),
        sa.Column("latitude", sa.Numeric(precision=10, scale=7), nullable=True),
        sa.Column("longitude", sa.Numeric(precision=10, scale=7), nullable=True),
        sa.Column("opened_date", sa.Date(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
        sa.PrimaryKeyConstraint("restaurant_id"),
        sa.UniqueConstraint("establishment_num"),
    )
    op.create_index("idx_restaurants_city", "restaurants", ["city"])
    op.create_index("idx_restaurants_zip", "restaurants", ["zip_code"])
    op.create_index("idx_restaurants_status", "restaurants", ["status"])
    op.create_index("idx_restaurants_category", "restaurants", ["category"])

    op.create_table(
        "inspections",
        sa.Column("inspection_id", sa.Integer(), nullable=False),
        sa.Column("restaurant_id", sa.Integer(), nullable=False),
        sa.Column("inspection_date", sa.Date(), nullable=False),
        sa.Column("inspection_type", sa.String(length=100), nullable=False),
        sa.Column("event_type", sa.String(length=100), nullable=True),
        sa.Column("result", sa.String(length=50), nullable=False),
        sa.Column("priority_count", sa.Integer(), nullable=True),
        sa.Column("priority_foundation_count", sa.Integer(), nullable=True),
        sa.Column("core_count", sa.Integer(), nullable=True),
        sa.Column("no_violations", sa.Boolean(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
        sa.ForeignKeyConstraint(["restaurant_id"], ["restaurants.restaurant_id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("inspection_id"),
    )
    op.create_index("idx_inspections_restaurant", "inspections", ["restaurant_id"])
    op.create_index("idx_inspections_date", "inspections", ["inspection_date"])
    op.create_index("idx_inspections_result", "inspections", ["result"])

    op.create_table(
        "violations",
        sa.Column("violation_id", sa.Integer(), nullable=False),
        sa.Column("inspection_id", sa.Integer(), nullable=False),
        sa.Column("violation_code", sa.String(length=50), nullable=True),
        sa.Column("violation_description", sa.Text(), nullable=False),
        sa.Column("violation_category", sa.String(length=100), nullable=True),
        sa.Column("critical_flag", sa.Boolean(), nullable=True),
        sa.Column("corrected_on_site", sa.Boolean(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
        sa.ForeignKeyConstraint(["inspection_id"], ["inspections.inspection_id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("violation_id"),
    )
    op.create_index("idx_violations_inspection", "violations", ["inspection_id"])
    op.create_index("idx_violations_critical", "violations", ["critical_flag"])

    op.create_table(
        "risk_scores",
        sa.Column("risk_score_id", sa.Integer(), nullable=False),
        sa.Column("restaurant_id", sa.Integer(), nullable=False),
        sa.Column("risk_score", sa.Numeric(precision=5, scale=2), nullable=False),
        sa.Column("risk_level", sa.String(length=20), nullable=False),
        sa.Column("critical_violations_count", sa.Integer(), nullable=True),
        sa.Column("repeat_violations_count", sa.Integer(), nullable=True),
        sa.Column("recent_failures_count", sa.Integer(), nullable=True),
        sa.Column("inspection_count", sa.Integer(), nullable=True),
        sa.Column("last_updated", sa.DateTime(timezone=True), server_default=sa.text("now()")),
        sa.ForeignKeyConstraint(["restaurant_id"], ["restaurants.restaurant_id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("risk_score_id"),
        sa.UniqueConstraint("restaurant_id"),
    )
    op.create_index("idx_risk_scores_level", "risk_scores", ["risk_level"])

    op.create_table(
        "predictions",
        sa.Column("prediction_id", sa.Integer(), nullable=False),
        sa.Column("restaurant_id", sa.Integer(), nullable=False),
        sa.Column("failure_probability", sa.Numeric(precision=5, scale=4), nullable=False),
        sa.Column("predicted_result", sa.String(length=50), nullable=False),
        sa.Column("model_name", sa.String(length=100), nullable=False),
        sa.Column("model_version", sa.String(length=50), nullable=True),
        sa.Column("confidence", sa.Numeric(precision=5, scale=4), nullable=True),
        sa.Column("prediction_date", sa.DateTime(timezone=True), server_default=sa.text("now()")),
        sa.ForeignKeyConstraint(["restaurant_id"], ["restaurants.restaurant_id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("prediction_id"),
    )
    op.create_index("idx_predictions_restaurant", "predictions", ["restaurant_id"])

    op.create_table(
        "analytics_snapshots",
        sa.Column("snapshot_id", sa.Integer(), nullable=False),
        sa.Column("metric_name", sa.String(length=100), nullable=False),
        sa.Column("metric_value", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("period_start", sa.Date(), nullable=True),
        sa.Column("period_end", sa.Date(), nullable=True),
        sa.Column("computed_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
        sa.PrimaryKeyConstraint("snapshot_id"),
    )

    op.create_table(
        "etl_runs",
        sa.Column("run_id", sa.Integer(), nullable=False),
        sa.Column("pipeline_name", sa.String(length=100), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("records_processed", sa.Integer(), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("run_id"),
    )


def downgrade() -> None:
    op.drop_table("etl_runs")
    op.drop_table("analytics_snapshots")
    op.drop_table("predictions")
    op.drop_table("risk_scores")
    op.drop_table("violations")
    op.drop_table("inspections")
    op.drop_table("restaurants")
