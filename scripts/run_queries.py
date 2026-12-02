"""Run and print the analytical queries implemented for the data layer."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.database import SessionLocal
from src.queries import (
    get_kpi_dashboard,
    get_revenue_by_category,
    get_sales_by_month,
    get_sales_with_manager_and_product,
    get_total_revenue,
)


def main(month: str = "2026-01") -> None:
    with SessionLocal() as session:
        sales = get_sales_by_month(session, month)
        joined = get_sales_with_manager_and_product(session, month)
        print(f"Период: {month}")
        print(f"Продаж: {len(sales)}")
        print(f"Выручка: {get_total_revenue(session, month):,.2f}")
        print(f"KPI: {get_kpi_dashboard(session, month)}")
        print(f"Выручка по категориям: {get_revenue_by_category(session, month)}")
        print(f"Пример JOIN: {joined[0] if joined else 'нет данных'}")


if __name__ == "__main__":
    main()
