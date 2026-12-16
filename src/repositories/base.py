from abc import ABC, abstractmethod
from typing import Generic, TypeVar

from sqlalchemy import select

T = TypeVar("T")


class AbstractRepository(ABC, Generic[T]):
    @abstractmethod
    def add(self, entity: T): ...
    @abstractmethod
    def get(self, entity_id: int) -> T | None: ...
    @abstractmethod
    def delete(self, entity_id: int): ...


class SqlRepository(AbstractRepository[T]):
    def __init__(self, session):
        self.session = session

    def get(self, entity_id):
        return self.session.get(self.model, entity_id)

    def add(self, entity):
        self.session.add(entity)
        self.session.flush()

    def delete(self, entity_id):
        item = self.get(entity_id)
        if item is not None:
            self.session.delete(item)

    def all(self):
        return self.session.scalars(select(self.model).order_by(self.model.id)).all()
