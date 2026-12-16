"""Positive revenue and one KPI per period and metric."""

import sqlalchemy as sa
from alembic import op

revision = "0005"
down_revision = "0004"


def change(unique):
    with op.batch_alter_table("sales") as batch:
        batch.drop_constraint(
            "ck_sales_new_revenue" if unique else "ck_sales_revenue", type_="check"
        )
        batch.create_check_constraint(
            "ck_sales_revenue" if unique else "ck_sales_new_revenue",
            "revenue > 0" if unique else "revenue >= 0",
        )
    op.drop_index("ix_kpis_period_metric", table_name="kpis")
    op.create_index(
        "ix_kpis_period_metric", "kpis", ["period", "metric_setting_id"], unique=unique
    )


def upgrade():
    db = op.get_bind()
    if (
        db.scalar(sa.text("SELECT COUNT(*) FROM sales WHERE revenue <= 0"))
        or db.execute(
            sa.text(
                "SELECT period FROM kpis GROUP BY period, metric_setting_id HAVING COUNT(*) > 1"
            )
        ).first()
    ):
        raise RuntimeError("Проверьте нулевую выручку и дубликаты KPI перед миграцией")
    change(True)


def downgrade():
    change(False)
