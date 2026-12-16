from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy.orm import sessionmaker

from src.api.main import app, get_uow
from src.domain.exceptions import NotFoundError
from src.models import Category, Kpi, Sale
from src.schemas.sale import SaleCreate
from src.services.sale_service import SaleService
from src.uow import UnitOfWork

data = dict(
    sale_date="2026-01-31",
    month="2026-01",
    revenue=100,
    cost=30,
    orders_count=2,
    manager_id=1,
    product_id=1,
)


@pytest.fixture
def uow(session):
    return UnitOfWork(sessionmaker(bind=session.get_bind()))


@pytest.fixture
def client(session, uow):
    session.add(Category(name="Техника"))
    session.commit()
    app.dependency_overrides[get_uow] = lambda: uow
    try:
        with TestClient(app) as c:
            yield c
    finally:
        app.dependency_overrides.clear()


@pytest.mark.parametrize(
    "bad",
    [
        {"revenue": 0},
        {"revenue": -1},
        {"month": "2026-02"},
        {"cost": -1},
        {"orders_count": 0},
    ],
)
def test_invalid(bad):
    with pytest.raises(ValidationError):
        SaleCreate(**(data | bad))


def test_fake():
    class FakeSales:
        def get(self, id):
            return None

    with pytest.raises(NotFoundError):
        SaleService(SimpleNamespace(sales=FakeSales())).get(1)


def test_rollback(uow, session):
    with pytest.raises(RuntimeError):
        with uow:
            uow.session.add(Category(name="Откат"))
            uow.session.flush()
            raise RuntimeError()
    assert session.query(Category).count() == 0


def test_api(client, session):
    assert client.get("/openapi.json").status_code == 200
    assert client.post("/sales", json=data).status_code == 404
    manager = dict(username="lisa", email="lisa@example.org")
    product = dict(name="Книга", category_id=1, price=50)
    for path, item in [("managers", manager), ("products", product), ("sales", data)]:
        assert client.post("/" + path, json=item).status_code == 201
        assert client.get("/" + path + "/1").json()["id"] == 1
        assert (
            client.put(
                "/" + path + "/1", json=item if path != "sales" else {"cost": 40}
            ).status_code
            == 200
        )
    assert client.post("/managers", json=manager).status_code == 409
    assert client.delete("/managers/1").status_code == 409
    assert client.delete("/products/1").status_code == 409
    assert len(client.get("/sales?month=2026-01").json()) == 1
    for _ in range(2):
        result = client.post("/kpi/calculate/2026-01").json()
        assert float(result["profitability"]) == 60 and float(result["avg_check"]) == 50
    assert session.query(Kpi).count() == 4
    assert float(client.post("/kpi/calculate/2026-02").json()["profitability"]) == 0
    for path in ("sales", "products", "managers"):
        assert client.delete("/" + path + "/1").status_code == 204
        assert client.get("/" + path + "/1").status_code == 404
    assert session.query(Sale).count() == 0
