from types import SimpleNamespace
from unittest.mock import patch
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from kombu.exceptions import OperationalError as BrokerError
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import sessionmaker

from src.api.main import app
from src.models import Kpi
from src.uow import UnitOfWork
from src.worker.celery_app import celery_app
from src.worker.tasks import recalculate_kpi

client = TestClient(app)


@pytest.mark.parametrize("path", ["/kpi/recalculate", "/kpi/recalculate/celery"])
def test_enqueue(path):
    task_id = str(uuid4())
    with patch.object(recalculate_kpi, "delay") as delay:
        delay.return_value.id = task_id
        response = client.post(f"{path}/2026-01")
        assert response.status_code == 202
        assert response.json() == {"task_id": task_id}
        assert client.post(f"{path}/2026-13").status_code == 422
        assert client.post(f"{path}/0000-01").status_code == 422
        delay.assert_called_once_with("2026-01")


def test_broker_unavailable():
    with patch.object(recalculate_kpi, "delay", side_effect=BrokerError()):
        assert client.post("/kpi/recalculate/2026-01").status_code == 503


@pytest.mark.parametrize("state", ["PENDING", "STARTED", "RETRY", "FAILURE", "SUCCESS"])
def test_task_status(state):
    result = {"month": "2026-01"} if state == "SUCCESS" else None
    task = SimpleNamespace(state=state, result=result or Exception("private"))
    with patch.object(celery_app, "AsyncResult", return_value=task):
        response = client.get(f"/tasks/{uuid4()}")
        assert response.json() == {"status": state, "result": result}


def test_recalculation(session):
    factory = sessionmaker(bind=session.get_bind())
    with patch("src.worker.tasks.UnitOfWork", side_effect=lambda: UnitOfWork(factory)):
        for _ in range(2):
            result = recalculate_kpi.run("2026-01")
            assert result["attempt"] == 1
            assert result["duration_ms"] >= 0
            assert result["metrics"]["profitability"] == "0.00"
    assert session.query(Kpi).count() == 4


def test_retry_limit():
    error = OperationalError("SELECT", {}, Exception("locked"))
    with patch(
        "src.worker.tasks.KpiService.calculate_for_month", side_effect=error
    ) as calc:
        with pytest.raises(OperationalError):
            recalculate_kpi.apply(args=["2026-01"], throw=False).get()
        assert calc.call_count == 4
