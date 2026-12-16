from src.domain.exceptions import NotFoundError
from src.models import Sale
from src.schemas.sale import SaleRead


class SaleService:
    def __init__(self, uow):
        self.uow = uow

    def _find(self, id):
        sale = self.uow.sales.get(id)
        if sale is None:
            raise NotFoundError("Продажа не найдена")
        return sale

    def create(self, data):
        if not self.uow.products.get(data.product_id):
            raise NotFoundError("Товар не найден")
        if not self.uow.managers.get(data.manager_id):
            raise NotFoundError("Менеджер не найден")
        sale = Sale(**data.model_dump(exclude={"month"}))
        self.uow.sales.add(sale)
        return SaleRead.model_validate(sale)

    def get(self, id):
        return SaleRead.model_validate(self._find(id))

    def list_by_month(self, month):
        return [SaleRead.model_validate(s) for s in self.uow.sales.list_by_month(month)]

    def update(self, id, data):
        sale = self._find(id)
        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(sale, key, value)
        return SaleRead.model_validate(sale)

    def delete(self, id):
        self._find(id)
        self.uow.sales.delete(id)
