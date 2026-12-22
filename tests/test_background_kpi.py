from src.services import background_kpi


def test_background_task_success(monkeypatch):
    class FakeKpiService:
        def __init__(self, uow):
            pass

        def calculate_for_month(self, month):
            assert month == "2026-01"
            return {"revenue": 100}

    monkeypatch.setattr(
        background_kpi,
        "KpiService",
        FakeKpiService,
    )

    task_id = background_kpi.create_background_task("2026-01")

    background_kpi.recalculate_kpi_background("2026-01", task_id)

    task = background_kpi.background_kpi_tasks[task_id]

    assert task["status"] == "completed"
    assert task["started_at"] is not None
    assert task["finished_at"] is not None
    assert task["error"] is None


def test_background_task_error(monkeypatch):
    class FakeKpiService:
        def __init__(self, uow):
            pass

        def calculate_for_month(self, month):
            raise RuntimeError("Ошибка пересчета")

    monkeypatch.setattr(
        background_kpi,
        "KpiService",
        FakeKpiService,
    )

    task_id = background_kpi.create_background_task("2026-01")

    background_kpi.recalculate_kpi_background("2026-01", task_id)

    task = background_kpi.background_kpi_tasks[task_id]

    assert task["status"] == "failed"
    assert task["error"] == "Ошибка пересчета"
    assert task["started_at"] is not None
    assert task["finished_at"] is not None


def test_background_task_not_found():
    background_kpi.recalculate_kpi_background(
        "2026-01",
        "unknown-task",
    )