"""Tests for SQLAlchemy analytical queries."""

from datetime import date
from decimal import Decimal

from sqlalchemy.orm import Session

from src.models import Kpi, MetricSetting, Product, Sale, User
from src.queries import (
    get_kpi_dashboard,
    get_revenue_by_category,
    get_sales_by_month,
    get_sales_with_manager_and_product,
    get_total_revenue,
)


def add_sample_data(session: Session) -> None:
    manager = User(
        username="manager1",
        email="manager1@example.com",
        password_hash="hash",
        role="manager",
    )
    electronics = Product(
        name="Ноутбук", category="Электроника", price=Decimal("1000.00")
    )
    clothes = Product(name="Куртка", category="Одежда", price=Decimal("500.00"))
    session.add_all([manager, electronics, clothes])
    session.flush()
    session.add_all(
        [
            Sale(
                sale_date=date(2026, 1, 15),
                month="2026-01",
                revenue=Decimal("1000.00"),
                cost=Decimal("700.00"),
                orders_count=5,
                manager_id=manager.id,
                product_id=electronics.id,
            ),
            Sale(
                sale_date=date(2026, 1, 20),
                month="2026-01",
                revenue=Decimal("500.00"),
                cost=Decimal("250.00"),
                orders_count=5,
                manager_id=manager.id,
                product_id=clothes.id,
            ),
            Sale(
                sale_date=date(2026, 2, 1),
                month="2026-02",
                revenue=Decimal("300.00"),
                cost=Decimal("150.00"),
                orders_count=2,
                manager_id=manager.id,
                product_id=electronics.id,
            ),
        ]
    )
    session.commit()


def test_get_sales_by_month(session: Session) -> None:
    add_sample_data(session)
    sales = get_sales_by_month(session, "2026-01")
    assert len(sales) == 2
    assert [sale.sale_date for sale in sales] == sorted(sale.sale_date for sale in sales)


def test_get_total_revenue(session: Session) -> None:
    add_sample_data(session)
    assert get_total_revenue(session, "2026-01") == Decimal("1500.00")
    assert get_total_revenue(session, "2030-01") == Decimal("0.00")


def test_join_returns_manager_and_product(session: Session) -> None:
    add_sample_data(session)
    rows = get_sales_with_manager_and_product(session, "2026-01")
    assert len(rows) == 2
    assert rows[0][1] == "manager1"
    assert {row[2] for row in rows} == {"Ноутбук", "Куртка"}


def test_kpi_dashboard(session: Session) -> None:
    add_sample_data(session)
    result = get_kpi_dashboard(session, "2026-01")
    assert result == {
        "total_revenue": Decimal("1500.00"),
        "total_cost": Decimal("950.00"),
        "total_orders": 10,
        "average_check": Decimal("150.00"),
        "profitability": Decimal("36.67"),
    }


def test_empty_kpi_dashboard(session: Session) -> None:
    assert get_kpi_dashboard(session, "2030-01") == {
        "total_revenue": Decimal("0.00"),
        "total_cost": Decimal("0.00"),
        "total_orders": 0,
        "average_check": Decimal("0.00"),
        "profitability": Decimal("0.00"),
    }


def test_revenue_by_category(session: Session) -> None:
    add_sample_data(session)
    result = dict(get_revenue_by_category(session, "2026-01"))
    assert result == {
        "Электроника": Decimal("1000.00"),
        "Одежда": Decimal("500.00"),
    }


def test_kpi_references_metric_setting_primary_key(session: Session) -> None:
    setting = MetricSetting(
        metric_name="revenue",
        formula="SUM(revenue)",
        is_active=True,
    )
    session.add(setting)
    session.flush()
    kpi = Kpi(
        period="2026-01",
        metric_setting_id=setting.id,
        value=Decimal("1500.0000"),
    )
    session.add(kpi)
    session.commit()

    assert kpi.metric_setting.id == setting.id
    assert kpi.metric_setting.metric_name == "revenue"
