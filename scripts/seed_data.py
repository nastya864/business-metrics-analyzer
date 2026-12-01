"""Fill the migrated database with reproducible demonstration data."""

from __future__ import annotations

import random
import sys
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from faker import Faker

from scripts.reset_db import reset_database
from src.database import SessionLocal
from src.models import MetricSetting, Product, Sale, User

SEED = 42


def seed_users(fake: Faker, count: int = 10) -> list[User]:
    roles = ["director", "manager", "analyst", "admin"]
    users = [
        User(
            username=fake.unique.user_name(),
            email=fake.unique.email(),
            password_hash=fake.sha256(),
            role=random.choice(roles),
        )
        for _ in range(count)
    ]
    users[0].role = "manager"
    return users


def seed_products(fake: Faker, count: int = 20) -> list[Product]:
    categories = ["Электроника", "Одежда", "Продукты", "Бытовая химия"]
    return [
        Product(
            name=f"{fake.word().title()} {index + 1}",
            category=random.choice(categories),
            price=Decimal(str(round(random.uniform(100, 10_000), 2))),
            description=fake.sentence(nb_words=8),
        )
        for index in range(count)
    ]


def seed_metric_settings() -> list[MetricSetting]:
    return [
        MetricSetting(metric_name="revenue", formula="SUM(revenue)", is_active=True),
        MetricSetting(
            metric_name="profitability",
            formula="(revenue - cost) / revenue * 100",
            is_active=True,
        ),
        MetricSetting(
            metric_name="average_check",
            formula="revenue / orders_count",
            is_active=True,
        ),
        MetricSetting(
            metric_name="conversion",
            formula="orders_count / visits * 100",
            is_active=False,
        ),
    ]


def seed_sales(
    users: list[User], products: list[Product], count: int = 500
) -> list[Sale]:
    managers = [user for user in users if user.role in {"manager", "director"}]
    start_date = date(2026, 1, 1)
    sales: list[Sale] = []
    for _ in range(count):
        sale_date = start_date + timedelta(days=random.randint(0, 180))
        revenue = Decimal(str(round(random.uniform(1_000, 100_000), 2)))
        cost_ratio = Decimal(str(round(random.uniform(0.4, 0.9), 4)))
        sales.append(
            Sale(
                sale_date=sale_date,
                month=sale_date.strftime("%Y-%m"),
                revenue=revenue,
                cost=(revenue * cost_ratio).quantize(Decimal("0.01")),
                orders_count=random.randint(1, 20),
                manager=random.choice(managers),
                product=random.choice(products),
            )
        )
    return sales


def main() -> None:
    random.seed(SEED)
    Faker.seed(SEED)
    fake = Faker("ru_RU")

    reset_database()
    with SessionLocal() as session:
        users = seed_users(fake)
        products = seed_products(fake)
        session.add_all(users + products + seed_metric_settings())
        session.flush()
        sales = seed_sales(users, products)
        session.add_all(sales)
        session.commit()

    print(
        f"Создано: пользователей — {len(users)}, товаров — {len(products)}, "
        f"продаж — {len(sales)}"
    )


if __name__ == "__main__":
    main()
