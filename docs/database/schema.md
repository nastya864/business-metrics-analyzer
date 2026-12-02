# Схема базы данных Business Metrics Analyzer

Раздел описывает нормализованную физическую модель данных: девять таблиц,
первичные и внешние ключи, ограничения целостности, индексы и миграции.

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

Редактируемый исходник диаграммы хранится в
[`er_diagram.puml`](er_diagram.puml). Он описывает те же таблицы и связи, что
ORM-модели и миграция `0004`.

## 2. Таблицы

### `roles`

Справочник ролей пользователей. Выделение роли в отдельную таблицу исключает
повторение строковых значений и позволяет централизованно управлять ролями.

| Колонка | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | Integer | PK, autoincrement | Идентификатор роли |
| `name` | String(20) | unique, not null | Наименование роли |

### `users`

Хранит учётные записи пользователей системы.

| Колонка | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | Integer | PK, autoincrement | Идентификатор пользователя |
| `username` | String(50) | unique, not null | Логин |
| `email` | String(100) | unique, not null | Электронная почта |
| `password_hash` | String(255) | not null | Хеш пароля |
| `role_id` | Integer | FK, not null, index | Ссылка на роль |
| `created_at` | DateTime | not null, default now | Дата создания |

### `categories`

Справочник категорий товаров.

| Колонка | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | Integer | PK, autoincrement | Идентификатор категории |
| `name` | String(50) | unique, not null | Наименование категории |

### `products`

Хранит товары, участвующие в продажах.

| Колонка | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | Integer | PK, autoincrement | Идентификатор товара |
| `name` | String(100) | not null, index | Название |
| `category_id` | Integer | FK, not null, index | Ссылка на категорию |
| `price` | Numeric(12,2) | not null, ≥ 0 | Базовая цена |
| `description` | Text | nullable | Описание товара |

### `sales`

Хранит факты продаж и исходные показатели для расчёта KPI.

| Колонка | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | Integer | PK, autoincrement | Идентификатор продажи |
| `sale_date` | Date | not null, index | Дата продажи |
| `revenue` | Numeric(12,2) | not null, ≥ 0 | Выручка |
| `cost` | Numeric(12,2) | not null, ≥ 0 | Себестоимость |
| `orders_count` | Integer | not null, > 0 | Количество заказов |
| `product_id` | Integer | FK, not null, index | Ссылка на товар |
| `manager_id` | Integer | FK, not null, index | Ссылка на менеджера |

Месяц не хранится отдельной колонкой: границы аналитического периода
вычисляются по `sale_date`. Это исключает расхождение даты и дублирующего
значения месяца.

### `metric_settings`

Содержит каталог KPI и правила их расчёта.

| Колонка | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | Integer | PK, autoincrement | Идентификатор настройки |
| `metric_name` | String(50) | unique, not null | Системное имя KPI |
| `formula` | Text | not null | Описание формулы |
| `is_active` | Boolean | not null, index | Признак активности KPI |

### `kpis`

Хранит рассчитанные показатели за период.

| Колонка | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | Integer | PK, autoincrement | Идентификатор расчёта |
| `period` | Date | not null | Первый день расчётного периода |
| `metric_setting_id` | Integer | FK, not null | Ссылка на настройку KPI |
| `value` | Numeric(14,4) | not null | Рассчитанное значение |
| `calculated_at` | DateTime | not null, default now | Время расчёта |

### `report_types`

Справочник типов формируемых отчётов.

| Колонка | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | Integer | PK, autoincrement | Идентификатор типа |
| `name` | String(30) | unique, not null | Наименование типа отчёта |

### `reports`

Хранит метаданные сформированных отчётов.

| Колонка | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | Integer | PK, autoincrement | Идентификатор отчёта |
| `report_type_id` | Integer | FK, not null, index | Ссылка на тип отчёта |
| `period` | Date | not null, index | Первый день отчётного периода |
| `file_path` | String(255) | not null | Путь к файлу |
| `created_by` | Integer | FK, not null, index | Автор отчёта |
| `created_at` | DateTime | not null, default now | Время формирования |

## 3. Связи

| Родительская таблица | Дочерняя таблица | Тип | Внешний ключ |
|---|---|---|---|
| `roles` | `users` | 1:N | `users.role_id → roles.id` |
| `categories` | `products` | 1:N | `products.category_id → categories.id` |
| `users` | `sales` | 1:N | `sales.manager_id → users.id` |
| `products` | `sales` | 1:N | `sales.product_id → products.id` |
| `users` | `reports` | 1:N | `reports.created_by → users.id` |
| `report_types` | `reports` | 1:N | `reports.report_type_id → report_types.id` |
| `metric_settings` | `kpis` | 1:N | `kpis.metric_setting_id → metric_settings.id` |

Внешние ключи используют `RESTRICT`: справочную или родительскую запись нельзя
удалить, пока на неё ссылаются бизнес-данные.

## 4. Индексы

| Таблица | Индекс | Назначение |
|---|---|---|
| `users` | `ix_users_role_id` | Фильтрация пользователей по роли |
| `products` | `ix_products_category_id` | Фильтрация товаров по категории |
| `sales` | `ix_sales_sale_date` | Выборка продаж за период |
| `sales` | индексы FK | JOIN с пользователями и товарами |
| `kpis` | `ix_kpis_period_metric` | Поиск KPI по периоду и настройке |
| `reports` | `ix_reports_period` | Поиск отчётов за период |
| `reports` | индексы FK | JOIN с автором и типом отчёта |

## 5. Проверка нормализации

- **1НФ:** каждое поле хранит одно атомарное значение.
- **2НФ:** таблицы используют простые первичные ключи, частичных зависимостей
  от составных ключей нет.
- **3НФ:** роли, категории и типы отчётов вынесены в отдельные справочники;
  таблицы `users`, `products` и `reports` хранят только их внешние ключи.
- Дублирующая колонка `sales.month` исключена: период определяется по
  `sale_date`.

## 6. Миграции

| Ревизия | Описание |
|---|---|
| `0001` | Создание исходных таблиц, ограничений и индексов |
| `0002` | Добавление nullable-поля `products.description` |
| `0003` | Связь KPI с настройкой по целочисленному первичному ключу |
| `0004` | Нормализация ролей, категорий и типов отчётов; переход периодов к `Date` |

Проверка прямого и обратного перехода:

```bash
alembic upgrade head
alembic downgrade -1
alembic upgrade head
```

## 7. Поддерживаемые СУБД

По умолчанию проект использует SQLite. Переменная `DATABASE_URL` позволяет
подключить PostgreSQL без изменения ORM-моделей и аналитических запросов.
