"""Generated report model."""

from __future__ import annotations

from datetime import date, datetime
from typing import TYPE_CHECKING

from sqlalchemy import Date, DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database import Base

if TYPE_CHECKING:
    from src.models.report_type import ReportType
    from src.models.user import User


class Report(Base):
    __tablename__ = "reports"

    id: Mapped[int] = mapped_column(primary_key=True)
    report_type_id: Mapped[int] = mapped_column(
        ForeignKey("report_types.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    period: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    file_path: Mapped[str] = mapped_column(String(255), nullable=False)
    created_by: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )

    report_type: Mapped["ReportType"] = relationship(back_populates="reports")
    creator: Mapped["User"] = relationship(back_populates="reports")

    def __repr__(self) -> str:
        return (
            f"Report(id={self.id!r}, report_type_id={self.report_type_id!r}, "
            f"period={self.period!r})"
        )
