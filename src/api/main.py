from fastapi import Depends, FastAPI, Response, BackgroundTasks
from fastapi.responses import JSONResponse

from src.api.celery_routes import router as celery_router
from src.domain.exceptions import (
    ConflictError,
    DomainError,
    ExternalServiceError,
    NotFoundError,
)
from src.schemas.sale import Month, SaleCreate, SaleRead, SaleUpdate
from src.services.kpi_service import KpiService
from src.services.manager_service import ManagerData, ManagerRead, ManagerService
from src.services.product_service import ProductData, ProductRead, ProductService
from src.services.sale_service import SaleService
from src.services.background_kpi import (
    background_kpi_tasks,
    create_background_task,
    recalculate_kpi_background,
)
from src.uow import UnitOfWork


app = FastAPI(title="Business Metrics Analyzer")
app.include_router(celery_router)


def get_uow():
    return UnitOfWork()


@app.exception_handler(DomainError)
async def handle_error(request, exc):
    return JSONResponse(
        {"detail": str(exc)},
        status_code={
            ConflictError: 409,
            NotFoundError: 404,
            ExternalServiceError: 502,
        }.get(type(exc), 422),
    )


def crud(path, service, create_schema, update_schema, read_schema):

    @app.post(path, status_code=201, response_model=read_schema)
    def create(data: create_schema, uow=Depends(get_uow)):
        with uow:
            return service(uow).create(data)

    @app.get(path + "/{id}", response_model=read_schema)
    def read(id: int, uow=Depends(get_uow)):
        with uow:
            return service(uow).get(id)

    @app.put(path + "/{id}", response_model=read_schema)
    def update(id: int, data: update_schema, uow=Depends(get_uow)):
        with uow:
            return service(uow).update(id, data)

    @app.delete(path + "/{id}", status_code=204)
    def delete(id: int, uow=Depends(get_uow)):
        with uow:
            service(uow).delete(id)

        return Response(status_code=204)


crud("/sales", SaleService, SaleCreate, SaleUpdate, SaleRead)
crud("/products", ProductService, ProductData, ProductData, ProductRead)
crud("/managers", ManagerService, ManagerData, ManagerData, ManagerRead)


@app.get("/sales")
def sales(month: Month, uow=Depends(get_uow)):
    with uow:
        return SaleService(uow).list_by_month(month)


@app.post("/kpi/calculate/{month}")
def calculate(month: Month, uow=Depends(get_uow)):
    return KpiService(uow).calculate_for_month(month)


@app.post("/kpi/recalculate/background/{month}", status_code=202)
def recalculate_background(
    month: Month,
    background_tasks: BackgroundTasks,
):
    task_id = create_background_task(month)

    background_tasks.add_task(
        recalculate_kpi_background,
        month,
        task_id,
    )

    return {
        "task_id": task_id,
        "month": month,
        "status": "queued",
        "message": "Пересчет KPI запущен в фоновом режиме",
    }


@app.get("/kpi/recalculate/background/{task_id}")
def get_background_task(task_id: str):
    task = background_kpi_tasks.get(task_id)

    if task is None:
        return JSONResponse(
            {"detail": "Фоновая задача не найдена"},
            status_code=404,
        )

    return task