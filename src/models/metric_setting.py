"""Metric setting model."""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database import Base

if TYPE_CHECKING:
    from src.models.kpi import Kpi


class MetricSetting(Base):
    __tablename__ = "metric_settings"

    id: Mapped[int] = mapped_column(primary_key=True)
    metric_name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    formula: Mapped[str] = mapped_column(Text, nullable=False)
    is_active: Mapped[bool] = mapped_column(nullable=False, default=True, index=True)

    kpis: Mapped[list["Kpi"]] = relationship(back_populates="metric_setting")

    def __repr__(self) -> str:
        return f"MetricSetting(metric_name={self.metric_name!r}, active={self.is_active!r})"
