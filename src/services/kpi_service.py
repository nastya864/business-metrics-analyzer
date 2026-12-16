from decimal import Decimal

from src.repositories.sale import period


class KpiService:
    def __init__(self, uow):
        self.uow = uow

    def calculate_for_month(self, month):
        with self.uow as u:
            revenue = u.sales.total_revenue(month)
            cost = u.sales.total_cost(month)
            orders = u.sales.total_orders(month)
            zero = Decimal("0.00")
            metrics = {
                "revenue": revenue,
                "cost": cost,
                "profitability": (
                    (revenue - cost) * 100 / revenue if revenue else zero
                ).quantize(zero),
                "avg_check": (revenue / orders if orders else zero).quantize(zero),
            }
            formulas = {
                "revenue": "SUM(revenue)",
                "cost": "SUM(cost)",
                "profitability": "100*(revenue-cost)/revenue",
                "avg_check": "revenue/orders",
            }
            for name, value in metrics.items():
                u.kpi.upsert(
                    period(month),
                    "average_check" if name == "avg_check" else name,
                    value,
                    formulas[name],
                )
            return metrics
