from datetime import datetime, timezone
from uuid import uuid4

from src.services.kpi_service import KpiService
from src.uow import UnitOfWork


background_kpi_tasks = {}


def get_current_time():
    return datetime.now(timezone.utc).isoformat()


def create_background_task(month: str):
    task_id = str(uuid4())

    background_kpi_tasks[task_id] = {
        "task_id": task_id,
        "month": month,
        "status": "queued",
        "started_at": None,
        "finished_at": None,
        "error": None,
    }

    return task_id


def recalculate_kpi_background(month: str, task_id: str) -> None:
    task = background_kpi_tasks.get(task_id)

    if task is None:
        return

    task["status"] = "running"
    task["started_at"] = get_current_time()

    try:
        KpiService(UnitOfWork()).calculate_for_month(month)
        task["status"] = "completed"

    except Exception as exc:
        task["status"] = "failed"
        task["error"] = str(exc)

    finally:
        task["finished_at"] = get_current_time()