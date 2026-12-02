"""Render the ER diagram to PNG without an external Graphviz dependency."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "database" / "er_diagram.png"

WIDTH, HEIGHT = 2400, 1500
BG = "#F6F8FC"
INK = "#172A3A"
MUTED = "#52657A"
GRID = "#D6DEE8"
COLORS = {"core": "#1F4E79", "fact": "#0B6E75", "metric": "#7146A5", "report": "#A85F00"}


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    names = ["Arial Bold.ttf", "DejaVuSans-Bold.ttf"] if bold else ["Arial.ttf", "DejaVuSans.ttf"]
    roots = [
        Path("/System/Library/Fonts/Supplemental"),
        Path("/Library/Fonts"),
        Path("/usr/share/fonts/truetype/dejavu"),
    ]
    for root in roots:
        for name in names:
            candidate = root / name
            if candidate.exists():
                return ImageFont.truetype(str(candidate), size)
    return ImageFont.load_default(size=size)


TABLE_TITLE = font(30, bold=True)
CELL = font(20)
CELL_BOLD = font(20, bold=True)
CARDINALITY = font(20, bold=True)


@dataclass(frozen=True)
class Table:
    left: int
    top: int
    right: int
    bottom: int
    row_y: dict[str, int]


def draw_table(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    width: int,
    title: str,
    rows: list[tuple[str, str, str]],
    color: str,
) -> Table:
    """Draw a table and return exact connection points for each field row."""

    header_h = 58
    row_h = 42
    height = header_h + row_h * len(rows)
    draw.rounded_rectangle(
        (x, y, x + width, y + height), radius=16, fill="white", outline=color, width=3
    )
    draw.rounded_rectangle((x, y, x + width, y + header_h), radius=14, fill=color)
    draw.rectangle((x, y + header_h - 15, x + width, y + header_h), fill=color)
    title_box = draw.textbbox((0, 0), title, font=TABLE_TITLE)
    title_width = title_box[2] - title_box[0]
    draw.text((x + (width - title_width) / 2, y + 10), title, fill="white", font=TABLE_TITLE)

    split = x + int(width * 0.63)
    row_y: dict[str, int] = {}
    for index, (field_key, field_label, data_type) in enumerate(rows):
        top = y + header_h + index * row_h
        row_y[field_key] = top + row_h // 2
        if index % 2:
            draw.rectangle((x + 2, top, x + width - 2, top + row_h), fill="#F2F5F9")
        draw.line((x, top, x + width, top), fill=GRID, width=2)
        draw.line((split, top, split, top + row_h), fill=GRID, width=2)
        is_key = "(PK)" in field_label or "(FK)" in field_label
        draw.text((x + 14, top + 8), field_label, fill=INK, font=CELL_BOLD if is_key else CELL)
        draw.text((split + 12, top + 8), data_type, fill=MUTED, font=CELL)
    return Table(x, y, x + width, y + height, row_y)


def connect(
    draw: ImageDraw.ImageDraw,
    start: tuple[int, int],
    end: tuple[int, int],
    waypoints: list[tuple[int, int]] | None = None,
) -> None:
    """Connect a referenced parent field to a child FK using a collision-free route."""

    points = [start, *(waypoints or []), end]
    draw.line(points, fill=MUTED, width=4, joint="curve")

    radius = 8
    draw.ellipse(
        (start[0] - radius, start[1] - radius, start[0] + radius, start[1] + radius),
        fill="#FFFFFF",
        outline=MUTED,
        width=3,
    )

    previous_x, previous_y = points[-2]
    end_x, end_y = end
    if previous_x != end_x:
        direction = 1 if end_x > previous_x else -1
        draw.line((end_x - 18 * direction, end_y - 14, end_x, end_y), fill=MUTED, width=4)
        draw.line((end_x - 18 * direction, end_y + 14, end_x, end_y), fill=MUTED, width=4)
    else:
        direction = 1 if end_y > previous_y else -1
        draw.line((end_x - 14, end_y - 18 * direction, end_x, end_y), fill=MUTED, width=4)
        draw.line((end_x + 14, end_y - 18 * direction, end_x, end_y), fill=MUTED, width=4)

    draw.text((start[0] + 14, start[1] - 30), "1", fill=MUTED, font=CARDINALITY)
    draw.text((end[0] - 34, end[1] - 30), "N", fill=MUTED, font=CARDINALITY)


def main() -> None:
    image = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(image)

    users = draw_table(
        draw, 80, 70, 620, "users",
        [
            ("id", "users.id (PK)", "INTEGER"),
            ("username", "username", "VARCHAR(50), UQ"),
            ("email", "email", "VARCHAR(100), UQ"),
            ("password_hash", "password_hash", "VARCHAR(255)"),
            ("role", "role", "VARCHAR(20)"),
            ("created_at", "created_at", "DATETIME"),
        ],
        COLORS["core"],
    )
    reports = draw_table(
        draw, 1700, 70, 620, "reports",
        [
            ("id", "reports.id (PK)", "INTEGER"),
            ("report_type", "report_type", "VARCHAR(30)"),
            ("period", "period", "VARCHAR(7)"),
            ("file_path", "file_path", "VARCHAR(255)"),
            ("created_by", "reports.created_by (FK)", "INTEGER"),
            ("created_at", "created_at", "DATETIME"),
        ],
        COLORS["report"],
    )
    products = draw_table(
        draw, 80, 650, 620, "products",
        [
            ("id", "products.id (PK)", "INTEGER"),
            ("name", "name", "VARCHAR(100)"),
            ("category", "category", "VARCHAR(50)"),
            ("price", "price", "NUMERIC(12,2)"),
            ("description", "description", "TEXT, NULL"),
        ],
        COLORS["core"],
    )
    sales = draw_table(
        draw, 920, 480, 660, "sales",
        [
            ("id", "sales.id (PK)", "INTEGER"),
            ("sale_date", "sale_date", "DATE"),
            ("month", "month", "VARCHAR(7)"),
            ("revenue", "revenue", "NUMERIC(12,2)"),
            ("cost", "cost", "NUMERIC(12,2)"),
            ("orders_count", "orders_count", "INTEGER"),
            ("product_id", "sales.product_id (FK)", "INTEGER"),
            ("manager_id", "sales.manager_id (FK)", "INTEGER"),
        ],
        COLORS["fact"],
    )
    settings = draw_table(
        draw, 80, 1110, 700, "metric_settings",
        [
            ("id", "metric_settings.id (PK)", "INTEGER"),
            ("metric_name", "metric_name (UQ)", "VARCHAR(50)"),
            ("formula", "formula", "TEXT"),
            ("is_active", "is_active", "BOOLEAN"),
        ],
        COLORS["metric"],
    )
    kpis = draw_table(
        draw, 1620, 1070, 700, "kpis",
        [
            ("id", "kpis.id (PK)", "INTEGER"),
            ("period", "period", "VARCHAR(7)"),
            ("metric_setting_id", "kpis.metric_setting_id (FK)", "INTEGER"),
            ("value", "value", "NUMERIC(14,4)"),
            ("calculated_at", "calculated_at", "DATETIME"),
        ],
        COLORS["metric"],
    )

    # Each connector starts on the referenced parent field and ends on the FK field.
    connect(
        draw,
        (users.right, users.row_y["id"]),
        (reports.left, reports.row_y["created_by"]),
        [
            (740, users.row_y["id"]),
            (740, 30),
            (1600, 30),
            (1600, reports.row_y["created_by"]),
        ],
    )
    connect(
        draw,
        (users.right, users.row_y["id"]),
        (sales.left, sales.row_y["manager_id"]),
        [(820, users.row_y["id"]), (820, sales.row_y["manager_id"])],
    )
    connect(
        draw,
        (products.right, products.row_y["id"]),
        (sales.right, sales.row_y["product_id"]),
        [
            (760, products.row_y["id"]),
            (760, 960),
            (1650, 960),
            (1650, sales.row_y["product_id"]),
        ],
    )
    connect(
        draw,
        (settings.right, settings.row_y["id"]),
        (kpis.left, kpis.row_y["metric_setting_id"]),
        [(1190, settings.row_y["id"]), (1190, kpis.row_y["metric_setting_id"])],
    )

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    image.save(OUTPUT, quality=95)
    print(OUTPUT)


if __name__ == "__main__":
    main()
