# Схема базы данных Business Metrics Analyzer

Раздел описывает физическую модель данных практической работы: назначение
таблиц, первичные и внешние ключи, ограничения целостности, индексы,
нормализацию и порядок изменения схемы.

## Навигация по реализации

- [описание и запуск проекта](../../README.md)
- [архитектура приложения](../architecture/README.md)
- [ORM-модели SQLAlchemy](../../src/models)
- [миграции Alembic](../../migrations/versions)
- [аналитические запросы](../../src/queries.py)
- [генератор тестовых данных](../../scripts/seed_data.py)
- [автоматические тесты](../../tests/test_queries.py)

## 1. ER-диаграмма

![ER-диаграмма](er_diagram.png)

На диаграмме используются полные имена ключевых полей: например,
`users.id (PK)` и `sales.manager_id (FK)`. Каждая линия начинается на
родительском первичном ключе и заканчивается на соответствующем внешнем ключе.

Диаграмму можно повторно сгенерировать без внешней зависимости Graphviz:

```bash
python scripts/generate_er_diagram.py
```

Исходник `er_diagram.dot` также сохранён для просмотра и редактирования схемы
в инструментах, поддерживающих формат DOT.

## 2. Таблицы

### `users`

Хранит пользователей системы и их роли.

| Колонка | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | Integer | PK, autoincrement | Идентификатор пользователя |
| `username` | String(50) | unique, not null | Логин |
| `email` | String(100) | unique, not null | Электронная почта |
| `password_hash` | String(255) | not null | Хеш пароля |
| `role` | String(20) | not null, check, index | `director`, `manager`, `analyst` или `admin` |
| `created_at` | DateTime | not null, default now | Дата создания |

### `products`

Хранит товары, участвующие в продажах.

| Колонка | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | Integer | PK, autoincrement | Идентификатор товара |
| `name` | String(100) | not null, index | Название |
| `category` | String(50) | not null, index | Категория |
| `price` | Numeric(12,2) | not null, ≥ 0 | Базовая цена |
| `description` | Text | nullable | Описание, добавленное второй миграцией |

### `sales`

Хранит агрегированные записи о продажах.

| Колонка | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | Integer | PK, autoincrement | Идентификатор продажи |
| `sale_date` | Date | not null, index | Дата продажи |
| `month` | String(7) | not null, index | Период `YYYY-MM` |
| `revenue` | Numeric(12,2) | not null, ≥ 0 | Выручка |
| `cost` | Numeric(12,2) | not null, ≥ 0 | Себестоимость |
| `orders_count` | Integer | not null, > 0 | Количество заказов |
| `product_id` | Integer | FK, not null, index | Ссылка на товар |
| `manager_id` | Integer | FK, not null, index | Ссылка на менеджера |

Поле `month` сознательно хранится как ключ аналитического периода. Оно вычисляется при импорте из `sale_date`, валидируется приложением и ускоряет наиболее частые учебные запросы.

### `metric_settings`

Содержит каталог KPI и правила их расчёта.

| Колонка | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | Integer | PK, autoincrement | Идентификатор настройки |
| `metric_name` | String(50) | unique, not null | Системное имя KPI |
| `formula` | Text | not null | Читаемое описание формулы |
| `is_active` | Boolean | not null, index | Признак отображения KPI |

### `kpis`

Хранит рассчитанные показатели за период для повторного использования.

| Колонка | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | Integer | PK, autoincrement | Идентификатор расчёта |
| `period` | String(7) | not null | Период `YYYY-MM` |
| `metric_setting_id` | Integer | FK, not null | Ссылка на настройку KPI |
| `value` | Numeric(14,4) | not null | Рассчитанное значение |
| `calculated_at` | DateTime | not null, default now | Время расчёта |

### `reports`

Хранит метаданные сформированных отчётов.

| Колонка | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | Integer | PK, autoincrement | Идентификатор отчёта |
| `report_type` | String(30) | not null | Формат или вид отчёта |
| `period` | String(7) | not null, index | Отчётный период |
| `file_path` | String(255) | not null | Путь к файлу |
| `created_by` | Integer | FK, not null, index | Автор отчёта |
| `created_at` | DateTime | not null, default now | Время формирования |

## 3. Связи

| Родительская таблица | Дочерняя таблица | Тип | Внешний ключ |
|---|---|---|---|
| `users` | `sales` | 1:N | `sales.manager_id → users.id` |
| `products` | `sales` | 1:N | `sales.product_id → products.id` |
| `users` | `reports` | 1:N | `reports.created_by → users.id` |
| `metric_settings` | `kpis` | 1:N | `kpis.metric_setting_id → metric_settings.id` |

Внешние ключи используют `RESTRICT`: нельзя удалить пользователя, товар или настройку, пока на них ссылаются бизнес-данные.

## 4. Индексы

| Таблица | Индекс | Назначение |
|---|---|---|
| `sales` | `ix_sales_month` | Фильтрация продаж по месяцу |
| `sales` | `ix_sales_month_date` | Фильтрация и сортировка за период |
| `sales` | индексы FK | Ускорение JOIN с пользователями и товарами |
| `kpis` | `ix_kpis_period_metric` | Поиск KPI по периоду и настройке метрики |
| `reports` | `ix_reports_period` | Поиск отчётов за период |
| `users` | `ix_users_role` | Фильтрация пользователей по роли |

## 5. Проверка нормализации

- **1НФ:** каждое поле хранит одно значение; повторяющихся групп нет.
- **2НФ:** все таблицы используют простой первичный ключ, поэтому частичных зависимостей от составного ключа нет.
- **3НФ:** сведения о пользователях, товарах, настройках KPI и отчётах вынесены в отдельные таблицы; `sales` хранит только собственные показатели и внешние ключи.
- `month` является контролируемой денормализацией для аналитических запросов и не содержит самостоятельного бизнес-факта.

## 6. Миграции

| Ревизия | Описание |
|---|---|
| `0001` | Создание шести таблиц, ограничений, внешних ключей и индексов |
| `0002` | Добавление nullable-поля `products.description` |
| `0003` | Связь `kpis` с `metric_settings` по целочисленному первичному ключу |

Проверка прямого и обратного перехода:

```bash
alembic upgrade head
alembic downgrade -1
alembic upgrade head
```

## 7. Поддерживаемые СУБД

По умолчанию проект использует SQLite. Переменная `DATABASE_URL` позволяет подключить PostgreSQL без изменения моделей и запросов.
