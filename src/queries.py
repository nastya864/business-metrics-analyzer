"""Reusable SQLAlchemy 2.0 queries for sales analytics."""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from src.models import Category, Product, Sale, User


def _month_bounds(month: str) -> tuple[date, date]:
    """Return inclusive start and exclusive end dates for a YYYY-MM period."""

    start = datetime.strptime(month, "%Y-%m").date()
    end = (
        date(start.year + 1, 1, 1)
        if start.month == 12
        else date(start.year, start.month + 1, 1)
    )
    return start, end


def get_sales_by_month(session: Session, month: str) -> list[Sale]:
    """Return all sales for a month in chronological order."""
    start, end = _month_bounds(month)
    statement = (
        select(Sale)
        .where(Sale.sale_date >= start, Sale.sale_date < end)
        .order_by(Sale.sale_date, Sale.id)
    )
    return list(session.scalars(statement).all())


def get_total_revenue(session: Session, month: str) -> Decimal:
    """Return total revenue for a month."""
    start, end = _month_bounds(month)
    statement = select(func.sum(Sale.revenue)).where(
        Sale.sale_date >= start, Sale.sale_date < end
    )
    return session.execute(statement).scalar_one() or Decimal("0.00")


def get_sales_with_manager_and_product(
    session: Session, month: str
) -> list[tuple[Sale, str, str]]:
    """Return sales joined with manager and product names."""
    start, end = _month_bounds(month)
    statement = (
        select(Sale, User.username, Product.name)
        .join(User, Sale.manager_id == User.id)
        .join(Product, Sale.product_id == Product.id)
        .where(Sale.sale_date >= start, Sale.sale_date < end)
        .order_by(Sale.sale_date, Sale.id)
    )
    return [(sale, username, product_name) for sale, username, product_name in session.execute(statement)]


def get_kpi_dashboard(session: Session, month: str) -> dict[str, Decimal | int]:
    """Return aggregated KPI values for a month."""
    start, end = _month_bounds(month)
    statement = select(
        func.sum(Sale.revenue).label("total_revenue"),
        func.sum(Sale.cost).label("total_cost"),
        func.sum(Sale.orders_count).label("total_orders"),
    ).where(Sale.sale_date >= start, Sale.sale_date < end)

    row = session.execute(statement).one()
    total_revenue = row.total_revenue or Decimal("0.00")
    total_cost = row.total_cost or Decimal("0.00")
    total_orders = int(row.total_orders or 0)
    average_check = (
        total_revenue / total_orders if total_orders else Decimal("0.00")
    )
    profitability = (
        (total_revenue - total_cost) / total_revenue * 100
        if total_revenue
        else Decimal("0.00")
    )

    return {
        "total_revenue": total_revenue,
        "total_cost": total_cost,
        "total_orders": total_orders,
        "average_check": average_check.quantize(Decimal("0.01")),
        "profitability": profitability.quantize(Decimal("0.01")),
    }


def get_revenue_by_category(
    session: Session, month: str
) -> list[tuple[str, Decimal]]:
    """Return monthly revenue grouped by product category."""
    start, end = _month_bounds(month)
    statement = (
        select(Category.name, func.sum(Sale.revenue).label("revenue"))
        .select_from(Sale)
        .join(Product, Sale.product_id == Product.id)
        .join(Category, Product.category_id == Category.id)
        .where(Sale.sale_date >= start, Sale.sale_date < end)
        .group_by(Category.name)
        .order_by(func.sum(Sale.revenue).desc())
    )
    return [(category_name, revenue) for category_name, revenue in session.execute(statement)]
