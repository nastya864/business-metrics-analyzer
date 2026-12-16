from src.models import Category, Product

from .base import SqlRepository


class SqlProductRepository(SqlRepository[Product]):
    model = Product

    def category(self, id):
        return self.session.get(Category, id)
