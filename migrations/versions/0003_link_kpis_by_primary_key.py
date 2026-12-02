"""Link calculated KPIs to metric settings by primary key.

Revision ID: 0003
Revises: 0002
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0003"
down_revision: str | None = "0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Replace the text FK with an integer FK to metric_settings.id."""

    op.rename_table("kpis", "kpis_legacy")
    op.create_table(
        "kpis",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("period", sa.String(7), nullable=False),
        sa.Column("metric_setting_id", sa.Integer(), nullable=False),
        sa.Column("value", sa.Numeric(14, 4), nullable=False),
        sa.Column(
            "calculated_at",
            sa.DateTime(),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["metric_setting_id"],
            ["metric_settings.id"],
            name="fk_kpis_metric_setting_id",
            ondelete="RESTRICT",
        ),
    )
    op.execute(
        sa.text(
            """
            INSERT INTO kpis (id, period, metric_setting_id, value, calculated_at)
            SELECT k.id, k.period, ms.id, k.value, k.calculated_at
            FROM kpis_legacy AS k
            JOIN metric_settings AS ms ON ms.metric_name = k.metric_name
            """
        )
    )
    op.drop_table("kpis_legacy")
    op.create_index(
        "ix_kpis_period_metric", "kpis", ["period", "metric_setting_id"]
    )


def downgrade() -> None:
    """Restore the original text FK for a reversible migration."""

    op.rename_table("kpis", "kpis_by_id")
    op.create_table(
        "kpis",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("period", sa.String(7), nullable=False),
        sa.Column("metric_name", sa.String(50), nullable=False),
        sa.Column("value", sa.Numeric(14, 4), nullable=False),
        sa.Column(
            "calculated_at",
            sa.DateTime(),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["metric_name"],
            ["metric_settings.metric_name"],
            name="fk_kpis_metric_name",
            ondelete="RESTRICT",
        ),
    )
    op.execute(
        sa.text(
            """
            INSERT INTO kpis (id, period, metric_name, value, calculated_at)
            SELECT k.id, k.period, ms.metric_name, k.value, k.calculated_at
            FROM kpis_by_id AS k
            JOIN metric_settings AS ms ON ms.id = k.metric_setting_id
            """
        )
    )
    op.drop_table("kpis_by_id")
    op.create_index("ix_kpis_period_metric", "kpis", ["period", "metric_name"])
