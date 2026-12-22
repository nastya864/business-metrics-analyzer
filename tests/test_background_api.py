from fastapi.testclient import TestClient

from src.api.main import app
from src.api import main
from src.services.background_kpi import background_kpi_tasks


client = TestClient(app)


def test_background_api_start(monkeypatch):
    background_kpi_tasks.clear()

    def fake_background_task(month, task_id):
        task = background_kpi_tasks[task_id]
        task["status"] = "completed"

    monkeypatch.setattr(
        main,
        "recalculate_kpi_background",
        fake_background_task,
    )

    response = client.post(
        "/kpi/recalculate/background/2026-01"
    )

    assert response.status_code == 202

    data = response.json()

    assert data["month"] == "2026-01"
    assert data["status"] == "queued"
    assert "task_id" in data

    assert data["task_id"] in background_kpi_tasks


def test_background_api_get_task():
    background_kpi_tasks.clear()

    task_id = "test-task-123"

    background_kpi_tasks[task_id] = {
        "task_id": task_id,
        "month": "2026-01",
        "status": "completed",
        "started_at": "2026-01-01T10:00:00+00:00",
        "finished_at": "2026-01-01T10:00:01+00:00",
        "error": None,
    }

    response = client.get(
        f"/kpi/recalculate/background/{task_id}"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["task_id"] == task_id
    assert data["status"] == "completed"
    assert data["error"] is None


def test_background_api_task_not_found():
    response = client.get(
        "/kpi/recalculate/background/unknown-task"
    )

    assert response.status_code == 404

    assert response.json() == {
        "detail": "Фоновая задача не найдена"
    }