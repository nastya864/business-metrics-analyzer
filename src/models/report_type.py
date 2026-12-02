"""Report type reference model."""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database import Base

if TYPE_CHECKING:
    from src.models.report import Report


class ReportType(Base):
    __tablename__ = "report_types"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(30), unique=True, nullable=False)

    reports: Mapped[list["Report"]] = relationship(back_populates="report_type")

    def __repr__(self) -> str:
        return f"ReportType(id={self.id!r}, name={self.name!r})"
