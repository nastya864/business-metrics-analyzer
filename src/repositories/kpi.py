from sqlalchemy import func, select

from src.models import Kpi, MetricSetting

from .base import SqlRepository


class SqlKpiRepository(SqlRepository[Kpi]):
    model = Kpi

    def upsert(self, period, name, value, formula):
        setting = self.session.scalar(select(MetricSetting).filter_by(metric_name=name))
        if setting is None:
            setting = MetricSetting(metric_name=name, formula=formula)
            self.session.add(setting)
            self.session.flush()
        row = self.session.scalar(
            select(Kpi).filter_by(period=period, metric_setting_id=setting.id)
        )
        if row is None:
            self.add(Kpi(period=period, metric_setting_id=setting.id, value=value))
        else:
            row.value = value
            row.calculated_at = func.now()
