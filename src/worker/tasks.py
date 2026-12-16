from datetime import datetime, timezone
from time import perf_counter

from sqlalchemy.exc import OperationalError

from src.services.kpi_service import KpiService
from src.uow import UnitOfWork
from src.worker.celery_app import celery_app


@celery_app.task(bind=True, max_retries=3, default_retry_delay=10)
def recalculate_kpi(self, month: str) -> dict:
    started = datetime.now(timezone.utc)
    timer = perf_counter()
    try:
        metrics = KpiService(UnitOfWork()).calculate_for_month(month)
    except OperationalError as exc:
        raise self.retry(exc=exc)

    return {
        "month": month,
        "metrics": {key: str(value) for key, value in metrics.items()},
        "started_at": started.isoformat(),
        "finished_at": datetime.now(timezone.utc).isoformat(),
        "duration_ms": round((perf_counter() - timer) * 1000, 3),
        "attempt": self.request.retries + 1,
    }
