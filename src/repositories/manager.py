from sqlalchemy import select

from src.models import Role, User

from .base import SqlRepository


class SqlManagerRepository(SqlRepository[User]):
    model = User

    def get(self, entity_id):
        user = super().get(entity_id)
        return user if user and user.role.name == "manager" else None

    def manager_role(self):
        return self.session.scalar(select(Role).filter_by(name="manager")) or Role(
            name="manager"
        )
