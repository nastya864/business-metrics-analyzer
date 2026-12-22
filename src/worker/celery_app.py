import os

from celery import Celery
from dotenv import load_dotenv

load_dotenv()
celery_app = Celery(
    "bma",
    broker=os.getenv("CELERY_BROKER_URL", "redis://127.0.0.1:6379/0"),
    backend=os.getenv("CELERY_RESULT_BACKEND", "redis://127.0.0.1:6379/1"),
    include=["src.worker.tasks"],
)
celery_app.conf.update(
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    task_default_retry_delay=10,
    broker_connection_retry_on_startup=True,
    task_track_started=True,
    result_expires=86400,
)
