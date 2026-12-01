"""Delete application data while preserving the migrated schema."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import delete

from src.database import SessionLocal
from src.models import Kpi, MetricSetting, Product, Report, Sale, User


def reset_database() -> None:
    with SessionLocal() as session:
        for model in (Kpi, Report, Sale, MetricSetting, Product, User):
            session.execute(delete(model))
        session.commit()


if __name__ == "__main__":
    reset_database()
    print("База очищена")
