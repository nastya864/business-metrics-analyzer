"""Sale model."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, Date, ForeignKey, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database import Base

if TYPE_CHECKING:
    from src.models.product import Product
    from src.models.user import User


class Sale(Base):
    __tablename__ = "sales"
    __table_args__ = (
        CheckConstraint("revenue > 0", name="ck_sales_revenue"),
        CheckConstraint("cost >= 0", name="ck_sales_cost"),
        CheckConstraint("orders_count > 0", name="ck_sales_orders_count"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    sale_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    revenue: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    cost: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    orders_count: Mapped[int] = mapped_column(nullable=False, default=1)
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    manager_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"), nullable=False, index=True
    )

    product: Mapped["Product"] = relationship(back_populates="sales")
    manager: Mapped["User"] = relationship(back_populates="sales")

    @property
    def month(self) -> str:
        return self.sale_date.isoformat()[:7]

    def __repr__(self) -> str:
        return f"Sale(id={self.id!r}, sale_date={self.sale_date!r}, revenue={self.revenue!r})"
