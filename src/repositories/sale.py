from calendar import monthrange
from datetime import date

from sqlalchemy import func, select

from src.domain.exceptions import ValidationError
from src.models import Sale

from .base import SqlRepository


def period(month):
    try:
        return date.fromisoformat(month + "-01")
    except ValueError as exc:
        raise ValidationError("Ожидается месяц ГГГГ-ММ", "month") from exc


class SqlSaleRepository(SqlRepository[Sale]):
    model = Sale

    def _dates(self, month):
        start = period(month)
        return Sale.sale_date.between(
            start, start.replace(day=monthrange(start.year, start.month)[1])
        )

    def list_by_month(self, month):
        return self.session.scalars(
            select(Sale).where(self._dates(month)).order_by(Sale.id)
        ).all()

    def _sum(self, column, month):
        return self.session.scalar(
            select(func.coalesce(func.sum(column), 0)).where(self._dates(month))
        )

    def total_cost(self, month):
        return self._sum(Sale.cost, month)

    def total_revenue(self, month):
        return self._sum(Sale.revenue, month)

    def total_orders(self, month):
        return self._sum(Sale.orders_count, month)
