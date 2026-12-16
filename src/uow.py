from sqlalchemy.exc import IntegrityError

from src.database import SessionLocal
from src.domain.exceptions import ConflictError
from src.repositories.kpi import SqlKpiRepository
from src.repositories.manager import SqlManagerRepository
from src.repositories.product import SqlProductRepository
from src.repositories.sale import SqlSaleRepository


class UnitOfWork:
    def __init__(self, session_factory=SessionLocal):
        self.factory = session_factory

    def __enter__(self):
        self.session = self.factory()
        self.sales = SqlSaleRepository(self.session)
        self.managers = SqlManagerRepository(self.session)
        self.products = SqlProductRepository(self.session)
        self.kpi = SqlKpiRepository(self.session)
        return self

    def __exit__(self, kind, error, tb):
        try:
            if kind is None:
                self.commit()
            else:
                self.rollback()
                if isinstance(error, IntegrityError):
                    raise ConflictError("Нарушена целостность данных") from error
        except IntegrityError as exc:
            self.rollback()
            raise ConflictError("Конфликт при сохранении") from exc
        finally:
            self.session.close()

    def commit(self):
        self.session.commit()

    def rollback(self):
        self.session.rollback()
