"""Normalize roles, categories and report types.

Revision ID: 0004
Revises: 0003
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0004"
down_revision: str | None = "0003"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _identity_pk() -> sa.Column[int]:
    return sa.Column("id", sa.Integer(), sa.Identity(), primary_key=True)


def upgrade() -> None:
    bind = op.get_bind()
    sqlite = bind.dialect.name == "sqlite"

    op.create_table(
        "roles",
        _identity_pk(),
        sa.Column("name", sa.String(20), nullable=False, unique=True),
    )
    op.create_table(
        "categories",
        _identity_pk(),
        sa.Column("name", sa.String(50), nullable=False, unique=True),
    )
    op.create_table(
        "report_types",
        _identity_pk(),
        sa.Column("name", sa.String(30), nullable=False, unique=True),
    )
    op.execute(sa.text("INSERT INTO roles (name) SELECT DISTINCT role FROM users"))
    op.execute(
        sa.text("INSERT INTO categories (name) SELECT DISTINCT category FROM products")
    )
    op.execute(
        sa.text(
            "INSERT INTO report_types (name) "
            "SELECT DISTINCT report_type FROM reports"
        )
    )

    op.create_table(
        "users_new",
        _identity_pk(),
        sa.Column("username", sa.String(50), nullable=False, unique=True),
        sa.Column("email", sa.String(100), nullable=False, unique=True),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("role_id", sa.Integer(), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False
        ),
        sa.ForeignKeyConstraint(
            ["role_id"], ["roles.id"], ondelete="RESTRICT"
        ),
    )
    op.create_table(
        "products_new",
        _identity_pk(),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("category_id", sa.Integer(), nullable=False),
        sa.Column("price", sa.Numeric(12, 2), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.CheckConstraint("price >= 0", name="ck_products_new_price"),
        sa.ForeignKeyConstraint(
            ["category_id"], ["categories.id"], ondelete="RESTRICT"
        ),
    )
    op.execute(
        sa.text(
            """
            INSERT INTO users_new
                (id, username, email, password_hash, role_id, created_at)
            SELECT u.id, u.username, u.email, u.password_hash, r.id, u.created_at
            FROM users AS u
            JOIN roles AS r ON r.name = u.role
            """
        )
    )
    op.execute(
        sa.text(
            """
            INSERT INTO products_new
                (id, name, category_id, price, description)
            SELECT p.id, p.name, c.id, p.price, p.description
            FROM products AS p
            JOIN categories AS c ON c.name = p.category
            """
        )
    )

    op.create_table(
        "sales_new",
        _identity_pk(),
        sa.Column("sale_date", sa.Date(), nullable=False),
        sa.Column("revenue", sa.Numeric(12, 2), nullable=False),
        sa.Column("cost", sa.Numeric(12, 2), nullable=False),
        sa.Column("orders_count", sa.Integer(), nullable=False),
        sa.Column("product_id", sa.Integer(), nullable=False),
        sa.Column("manager_id", sa.Integer(), nullable=False),
        sa.CheckConstraint("revenue >= 0", name="ck_sales_new_revenue"),
        sa.CheckConstraint("cost >= 0", name="ck_sales_new_cost"),
        sa.CheckConstraint("orders_count > 0", name="ck_sales_new_orders_count"),
        sa.ForeignKeyConstraint(
            ["product_id"], ["products_new.id"], ondelete="RESTRICT"
        ),
        sa.ForeignKeyConstraint(
            ["manager_id"], ["users_new.id"], ondelete="RESTRICT"
        ),
    )
    op.create_table(
        "kpis_new",
        _identity_pk(),
        sa.Column("period", sa.Date(), nullable=False),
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
            ondelete="RESTRICT",
        ),
    )
    op.create_table(
        "reports_new",
        _identity_pk(),
        sa.Column("report_type_id", sa.Integer(), nullable=False),
        sa.Column("period", sa.Date(), nullable=False),
        sa.Column("file_path", sa.String(255), nullable=False),
        sa.Column("created_by", sa.Integer(), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False
        ),
        sa.ForeignKeyConstraint(
            ["report_type_id"], ["report_types.id"], ondelete="RESTRICT"
        ),
        sa.ForeignKeyConstraint(
            ["created_by"], ["users_new.id"], ondelete="RESTRICT"
        ),
    )
    op.execute(
        sa.text(
            """
            INSERT INTO sales_new
                (id, sale_date, revenue, cost, orders_count, product_id, manager_id)
            SELECT id, sale_date, revenue, cost, orders_count, product_id, manager_id
            FROM sales
            """
        )
    )
    period_expression = (
        "CASE WHEN length(period) = 7 THEN period || '-01' ELSE period END"
        if sqlite
        else "CAST(CASE WHEN length(period) = 7 THEN period || '-01' ELSE period END AS DATE)"
    )
    op.execute(
        sa.text(
            f"""
            INSERT INTO kpis_new
                (id, period, metric_setting_id, value, calculated_at)
            SELECT id, {period_expression}, metric_setting_id, value, calculated_at
            FROM kpis
            """
        )
    )
    op.execute(
        sa.text(
            f"""
            INSERT INTO reports_new
                (id, report_type_id, period, file_path, created_by, created_at)
            SELECT rp.id, rt.id, {period_expression}, rp.file_path,
                   rp.created_by, rp.created_at
            FROM reports AS rp
            JOIN report_types AS rt ON rt.name = rp.report_type
            """
        )
    )

    op.drop_table("reports")
    op.drop_table("kpis")
    op.drop_table("sales")
    op.drop_table("products")
    op.drop_table("users")

    op.rename_table("users_new", "users")
    op.rename_table("products_new", "products")
    op.rename_table("sales_new", "sales")
    op.rename_table("kpis_new", "kpis")
    op.rename_table("reports_new", "reports")

    op.create_index("ix_users_role_id", "users", ["role_id"])
    op.create_index("ix_products_name", "products", ["name"])
    op.create_index("ix_products_category_id", "products", ["category_id"])
    op.create_index("ix_sales_sale_date", "sales", ["sale_date"])
    op.create_index("ix_sales_product_id", "sales", ["product_id"])
    op.create_index("ix_sales_manager_id", "sales", ["manager_id"])
    op.create_index(
        "ix_kpis_period_metric", "kpis", ["period", "metric_setting_id"]
    )
    op.create_index("ix_reports_report_type_id", "reports", ["report_type_id"])
    op.create_index("ix_reports_period", "reports", ["period"])
    op.create_index("ix_reports_created_by", "reports", ["created_by"])


def downgrade() -> None:
    op.create_table(
        "users_old",
        _identity_pk(),
        sa.Column("username", sa.String(50), nullable=False, unique=True),
        sa.Column("email", sa.String(100), nullable=False, unique=True),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("role", sa.String(20), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False
        ),
        sa.CheckConstraint(
            "role IN ('director', 'manager', 'analyst', 'admin')",
            name="ck_users_old_role",
        ),
    )
    op.create_table(
        "products_old",
        _identity_pk(),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("category", sa.String(50), nullable=False),
        sa.Column("price", sa.Numeric(12, 2), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.CheckConstraint("price >= 0", name="ck_products_old_price"),
    )
    op.execute(
        sa.text(
            """
            INSERT INTO users_old (id, username, email, password_hash, role, created_at)
            SELECT u.id, u.username, u.email, u.password_hash, r.name, u.created_at
            FROM users AS u JOIN roles AS r ON r.id = u.role_id
            """
        )
    )
    op.execute(
        sa.text(
            """
            INSERT INTO products_old (id, name, category, price, description)
            SELECT p.id, p.name, c.name, p.price, p.description
            FROM products AS p JOIN categories AS c ON c.id = p.category_id
            """
        )
    )

    op.create_table(
        "sales_old",
        _identity_pk(),
        sa.Column("sale_date", sa.Date(), nullable=False),
        sa.Column("month", sa.String(7), nullable=False),
        sa.Column("revenue", sa.Numeric(12, 2), nullable=False),
        sa.Column("cost", sa.Numeric(12, 2), nullable=False),
        sa.Column("orders_count", sa.Integer(), nullable=False),
        sa.Column("product_id", sa.Integer(), nullable=False),
        sa.Column("manager_id", sa.Integer(), nullable=False),
        sa.CheckConstraint("revenue >= 0", name="ck_sales_old_revenue"),
        sa.CheckConstraint("cost >= 0", name="ck_sales_old_cost"),
        sa.CheckConstraint("orders_count > 0", name="ck_sales_old_orders_count"),
        sa.ForeignKeyConstraint(
            ["product_id"], ["products_old.id"], ondelete="RESTRICT"
        ),
        sa.ForeignKeyConstraint(
            ["manager_id"], ["users_old.id"], ondelete="RESTRICT"
        ),
    )
    op.create_table(
        "kpis_old",
        _identity_pk(),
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
            ondelete="RESTRICT",
        ),
    )
    op.create_table(
        "reports_old",
        _identity_pk(),
        sa.Column("report_type", sa.String(30), nullable=False),
        sa.Column("period", sa.String(7), nullable=False),
        sa.Column("file_path", sa.String(255), nullable=False),
        sa.Column("created_by", sa.Integer(), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False
        ),
        sa.ForeignKeyConstraint(
            ["created_by"], ["users_old.id"], ondelete="RESTRICT"
        ),
    )
    op.execute(
        sa.text(
            """
            INSERT INTO sales_old
                (id, sale_date, month, revenue, cost, orders_count,
                 product_id, manager_id)
            SELECT id, sale_date, substr(CAST(sale_date AS VARCHAR), 1, 7),
                   revenue, cost, orders_count, product_id, manager_id
            FROM sales
            """
        )
    )
    op.execute(
        sa.text(
            """
            INSERT INTO kpis_old
                (id, period, metric_setting_id, value, calculated_at)
            SELECT id, substr(CAST(period AS VARCHAR), 1, 7),
                   metric_setting_id, value, calculated_at
            FROM kpis
            """
        )
    )
    op.execute(
        sa.text(
            """
            INSERT INTO reports_old
                (id, report_type, period, file_path, created_by, created_at)
            SELECT rp.id, rt.name, substr(CAST(rp.period AS VARCHAR), 1, 7),
                   rp.file_path, rp.created_by, rp.created_at
            FROM reports AS rp
            JOIN report_types AS rt ON rt.id = rp.report_type_id
            """
        )
    )

    op.drop_table("reports")
    op.drop_table("kpis")
    op.drop_table("sales")
    op.drop_table("products")
    op.drop_table("users")

    op.rename_table("users_old", "users")
    op.rename_table("products_old", "products")
    op.rename_table("sales_old", "sales")
    op.rename_table("kpis_old", "kpis")
    op.rename_table("reports_old", "reports")

    op.drop_table("report_types")
    op.drop_table("categories")
    op.drop_table("roles")

    op.create_index("ix_users_role", "users", ["role"])
    op.create_index("ix_products_name", "products", ["name"])
    op.create_index("ix_products_category", "products", ["category"])
    op.create_index("ix_sales_sale_date", "sales", ["sale_date"])
    op.create_index("ix_sales_month", "sales", ["month"])
    op.create_index("ix_sales_product_id", "sales", ["product_id"])
    op.create_index("ix_sales_manager_id", "sales", ["manager_id"])
    op.create_index("ix_sales_month_date", "sales", ["month", "sale_date"])
    op.create_index(
        "ix_kpis_period_metric", "kpis", ["period", "metric_setting_id"]
    )
    op.create_index("ix_reports_period", "reports", ["period"])
    op.create_index("ix_reports_created_by", "reports", ["created_by"])
