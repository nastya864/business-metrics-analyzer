from secrets import token_hex

from pydantic import BaseModel, ConfigDict, Field

from src.domain.exceptions import ConflictError, NotFoundError
from src.models import User


class ManagerData(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    username: str = Field(min_length=1, max_length=50)
    email: str = Field(max_length=100, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class ManagerRead(ManagerData):
    model_config = ConfigDict(from_attributes=True)
    id: int


class ManagerService:
    def __init__(self, uow):
        self.uow = uow

    def _find(self, id):
        user = self.uow.managers.get(id)
        if not user:
            raise NotFoundError("Менеджер не найден")
        return user

    def get(self, id):
        return ManagerRead.model_validate(self._find(id))

    def create(self, data):
        # Учетная запись без возможности входа до назначения пароля.
        manager = User(
            **data.model_dump(),
            role=self.uow.managers.manager_role(),
            password_hash="!" + token_hex(24),
        )
        self.uow.managers.add(manager)
        return self.get(manager.id)

    def update(self, id, data):
        manager = self._find(id)
        manager.username, manager.email = data.username, data.email
        return self.get(id)

    def delete(self, id):
        manager = self._find(id)
        if manager.sales or manager.reports:
            raise ConflictError("У менеджера есть продажи или отчёты")
        self.uow.managers.delete(id)
