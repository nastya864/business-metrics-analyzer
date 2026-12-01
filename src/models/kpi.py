"""Calculated KPI model."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Index, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database import Base

if TYPE_CHECKING:
    from src.models.metric_setting import MetricSetting


class Kpi(Base):
    __tablename__ = "kpis"
    __table_args__ = (Index("ix_kpis_period_metric", "period", "metric_name"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    period: Mapped[str] = mapped_column(String(7), nullable=False)
    metric_name: Mapped[str] = mapped_column(
        ForeignKey("metric_settings.metric_name", ondelete="RESTRICT"), nullable=False
    )
    value: Mapped[Decimal] = mapped_column(Numeric(14, 4), nullable=False)
    calculated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )

    metric_setting: Mapped["MetricSetting"] = relationship(back_populates="kpis")

    def __repr__(self) -> str:
        return f"Kpi(period={self.period!r}, metric_name={self.metric_name!r})"
