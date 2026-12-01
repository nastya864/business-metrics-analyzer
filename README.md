# Business Metrics Analyzer

Учебный проект по дисциплине «Проектирование и разработка бизнес-ориентированного программного обеспечения».

## Бизнес-задача

Расчёт и визуализация ключевых показателей эффективности (KPI) предприятия.

## Планируемые метрики

- Выручка (Revenue)
- Себестоимость (Cost)
- Рентабельность (Profitability)
- Средний чек (Average Check)

## Реализовано

- реляционная схема из шести таблиц;
- типизированные модели SQLAlchemy 2.0;
- версионирование схемы через Alembic;
- аналитические запросы через `select()` и `Session.execute()`;
- воспроизводимое заполнение через Faker;
- тесты на in-memory SQLite.

По умолчанию используется SQLite. Для PostgreSQL достаточно изменить `DATABASE_URL`. Целевая архитектура приложения описана в разделе [«Архитектура приложения»](docs/architecture/README.md).

## Запуск

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
python scripts/seed_data.py
python scripts/demo_queries.py
```

Пример результата демонстрации:

```text
Создано: пользователей — 10, товаров — 20, продаж — 500
Период: 2026-01
Продаж: <количество записей>
Выручка: <сумма>
KPI: <агрегированные показатели>
```

## Проверка миграций

```bash
alembic current
alembic history
alembic downgrade -1
alembic upgrade head
```

## Тесты

```bash
pytest -v
```

## Структура слоя данных

```text
src/database.py          подключение и фабрика сессий
src/models/              модели SQLAlchemy 2.0
src/queries.py           аналитические запросы
migrations/              миграции Alembic
scripts/seed_data.py     воспроизводимые тестовые данные
scripts/reset_db.py      очистка таблиц
tests/test_queries.py    тесты запросов
docs/database/           ER-диаграмма и описание схемы
```

## Проектная документация

- [Бизнес-требования](docs/business_requirements.md)
- [Протокол интервью](docs/interview_protocol.md)
- [User Stories](docs/user_stories.md)
- [Описание ключевых Use Cases](docs/use_cases.md)
- [Use Case-диаграмма](docs/use_case_diagram.png)
- [Product Backlog](docs/product_backlog.md)
- [Ответы на контрольные вопросы](docs/control_questions.md)
- [Архитектура приложения](docs/architecture/README.md)
- [ER-диаграмма и схема базы данных](docs/database/schema.md)
- [Сценарий демонстрации практической № 5](docs/database/demo.md)

## Автор

Студент группы Б1123.38.03.05(2) Шишигина Анастасия Евгеньевна.
