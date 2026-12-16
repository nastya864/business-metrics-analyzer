from pydantic import BaseModel, ConfigDict, Field, PositiveInt

from src.domain.exceptions import ConflictError, NotFoundError
from src.models import Product
from src.schemas.sale import Cost


class ProductData(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    name: str = Field(min_length=1, max_length=100)
    price: Cost
    category_id: PositiveInt
    description: str | None = None


class ProductRead(ProductData):
    model_config = ConfigDict(from_attributes=True)
    id: int


class ProductService:
    def __init__(self, uow):
        self.uow = uow

    def _find(self, id):
        item = self.uow.products.get(id)
        if not item:
            raise NotFoundError("Товар не найден")
        return item

    def get(self, id):
        return ProductRead.model_validate(self._find(id))

    def _save(self, item, data):
        if not self.uow.products.category(data.category_id):
            raise NotFoundError("Категория не найдена")
        for key, value in data.model_dump().items():
            setattr(item, key, value)
        self.uow.products.add(item)
        return ProductRead.model_validate(item)

    def create(self, data):
        return self._save(Product(), data)

    def update(self, id, data):
        return self._save(self._find(id), data)

    def delete(self, id):
        if self._find(id).sales:
            raise ConflictError("Есть продажи товара")
        self.uow.products.delete(id)
