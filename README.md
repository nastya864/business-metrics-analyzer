# Business Metrics Analyzer

Учебный проект по дисциплине «Проектирование и разработка бизнес-ориентированного программного обеспечения».

## Бизнес-задача

Расчёт и визуализация ключевых показателей эффективности (KPI) предприятия.

## Расчётные показатели

- Выручка (Revenue)
- Себестоимость (Cost)
- Рентабельность (Profitability)
- Средний чек (Average Check)

## Реализовано

- нормализованная реляционная схема из девяти таблиц;
- типизированные модели SQLAlchemy 2.0;
- версионирование схемы через Alembic;
- аналитические запросы через `select()` и `Session.execute()`;
- воспроизводимое заполнение через Faker;
- REST API для работы с продажами, товарами и менеджерами;
- расчёт и сохранение месячных KPI;
- асинхронное получение курсов валют;
- тесты на in-memory SQLite.

По умолчанию используется SQLite. Для PostgreSQL достаточно изменить
`DATABASE_URL`. Общая структура системы описана в разделе
[«Архитектура приложения»](docs/architecture/README.md), а устройство слоя
хранения данных — в разделе
[«Проектирование и реализация базы данных»](docs/database/schema.md)
- [Сервисный слой и расчёт KPI. Отчёт по ПЗ № 6](docs/services/start.md).

## Проектирование и реализация базы данных

Материалы практической работы собраны в связанных разделах репозитория:

- [ER-диаграмма](docs/database/er_diagram.png) — таблицы, ключи и связи 1:N;
- [описание схемы](docs/database/schema.md)
- [Сервисный слой и расчёт KPI. Отчёт по ПЗ № 6](docs/services/start.md) — назначение колонок, индексы,
  нормализация и история миграций;
- [модели SQLAlchemy 2.0](src/models) — ORM-представление девяти сущностей;
- [миграции Alembic](migrations/versions) — создание и последовательное
  изменение структуры базы;
- [аналитические запросы](src/queries.py) — фильтрация, JOIN, группировка и
  расчёт KPI;
- [автоматические тесты](tests/test_queries.py) — проверка запросов и связей.

## Запуск

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
python scripts/seed_data.py
python scripts/run_queries.py
```

Пример результата выполнения:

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
scripts/run_queries.py   вывод результатов аналитических запросов
tests/test_queries.py    тесты запросов
docs/database/           ER-диаграмма и описание схемы
```

## Реализованные запросы

| Функция | Назначение |
|---|---|
| `get_sales_by_month()` | Выборка и сортировка продаж за указанный месяц |
| `get_total_revenue()` | Расчёт суммарной выручки за период |
| `get_sales_with_manager_and_product()` | JOIN продаж с менеджерами и товарами |
| `get_kpi_dashboard()` | Расчёт выручки, затрат, среднего чека и рентабельности |
| `get_revenue_by_category()` | Группировка выручки по категориям товаров |

Запросы находятся в [`src/queries.py`](src/queries.py) и реализованы через
`select()` и `Session.execute()` без необработанных SQL-строк.

## Проектная документация

- [Бизнес-требования](docs/business_requirements.md)
- [Протокол интервью](docs/interview_protocol.md)
- [User Stories](docs/user_stories.md)
- [Описание ключевых Use Cases](docs/use_cases.md)
- [Use Case-диаграмма](docs/use_case_diagram.png)
- [Product Backlog](docs/product_backlog.md)
- [Ответы на контрольные вопросы](docs/control_questions.md)
- [Архитектура приложения](docs/architecture/README.md)
- [Проектирование и реализация базы данных](docs/database/schema.md)
- [Сервисный слой и расчёт KPI. Отчёт по ПЗ № 6](docs/services/start.md)

## ПЗ №6. Бизнес-логика и фоновые задачи

- [Вариант А](docs/services/variant_a.md) — Настя
- [Вариант Б](docs/services/variant_b.md) — Лиза
- [Сравнение результатов](docs/services/background_tasks.md)

## Автор

Студент группы Б1123.38.03.05(2) Шишигина Анастасия Евгеньевна.
