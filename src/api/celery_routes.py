from uuid import UUID

from celery import states
from fastapi import APIRouter, HTTPException
from kombu.exceptions import OperationalError
from redis.exceptions import RedisError

from src.schemas.sale import Month
from src.worker.celery_app import celery_app
from src.worker.tasks import recalculate_kpi

router = APIRouter(tags=["KPI — Celery"])


@router.post("/kpi/recalculate/{month}", status_code=202)
@router.post("/kpi/recalculate/celery/{month}", status_code=202)
def enqueue(month: Month):
    if month.startswith("0000"):
        raise HTTPException(422, "Некорректный год")
    try:
        task = recalculate_kpi.delay(month)
    except (OperationalError, RedisError, RuntimeError) as exc:
        raise HTTPException(503, "Очередь задач недоступна") from exc
    return {"task_id": task.id}


@router.get("/tasks/{task_id}")
def task_status(task_id: UUID):
    try:
        task = celery_app.AsyncResult(str(task_id))
        status = task.state
        result = task.result if status == states.SUCCESS else None
    except (RedisError, OperationalError, RuntimeError) as exc:
        raise HTTPException(503, "Хранилище результатов недоступно") from exc
    return {"status": status, "result": result}
