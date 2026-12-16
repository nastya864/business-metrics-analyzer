from datetime import date
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, PositiveInt, model_validator

Revenue = Annotated[Decimal, Field(gt=0, max_digits=12, decimal_places=2)]
Cost = Annotated[Decimal, Field(ge=0, max_digits=12, decimal_places=2)]
Month = Annotated[str, Field(pattern=r"^[0-9]{4}-(0[1-9]|1[0-2])$")]


class SaleCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    sale_date: date
    month: Month
    revenue: Revenue
    cost: Cost
    orders_count: PositiveInt
    manager_id: PositiveInt
    product_id: PositiveInt

    @model_validator(mode="after")
    def check_month(self):
        if self.month != self.sale_date.isoformat()[:7]:
            raise ValueError("Месяц не совпадает с датой продажи")
        return self


class SaleRead(SaleCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int


class SaleUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    revenue: Revenue | None = None
    cost: Cost | None = None
    orders_count: PositiveInt | None = None

    @model_validator(mode="after")
    def check_fields(self):
        if (
            not self.model_fields_set
            or None in self.model_dump(exclude_unset=True).values()
        ):
            raise ValueError("Укажите непустые значения")
        return self
