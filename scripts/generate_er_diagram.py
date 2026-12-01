"""Render the ER diagram to PNG without an external Graphviz dependency."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "database" / "er_diagram.png"

WIDTH, HEIGHT = 2400, 1500
BG = "#F6F8FC"
INK = "#172A3A"
MUTED = "#52657A"
GRID = "#D6DEE8"
COLORS = {
    "core": "#1F4E79",
    "fact": "#0B6E75",
    "metric": "#7146A5",
    "report": "#A85F00",
}


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    candidates = [
        Path("/System/Library/Fonts/Supplemental/Arial.ttf"),
        Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf"),
        Path("/Library/Fonts") / name,
        Path("/usr/share/fonts/truetype/dejavu") / name,
    ]
    if bold:
        candidates = [candidates[1], candidates[2], candidates[3]]
    for candidate in candidates:
        if candidate.exists():
            return ImageFont.truetype(str(candidate), size)
    return ImageFont.load_default(size=size)


TITLE = font(52, bold=True)
SUBTITLE = font(24)
TABLE_TITLE = font(30, bold=True)
CELL = font(21)
CELL_BOLD = font(21, bold=True)
LABEL = font(20, bold=True)


def draw_table(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    width: int,
    title: str,
    rows: list[tuple[str, str]],
    color: str,
) -> tuple[int, int, int, int]:
    header_h = 58
    row_h = 42
    height = header_h + row_h * len(rows)
    draw.rounded_rectangle((x, y, x + width, y + height), radius=16, fill="white", outline=color, width=3)
    draw.rounded_rectangle((x, y, x + width, y + header_h), radius=14, fill=color)
    draw.rectangle((x, y + header_h - 15, x + width, y + header_h), fill=color)
    title_box = draw.textbbox((0, 0), title, font=TABLE_TITLE)
    draw.text(
        (x + (width - (title_box[2] - title_box[0])) / 2, y + 10),
        title,
        fill="white",
        font=TABLE_TITLE,
    )
    split = x + int(width * 0.57)
    for index, (field, data_type) in enumerate(rows):
        top = y + header_h + index * row_h
        if index % 2:
            draw.rectangle((x + 2, top, x + width - 2, top + row_h), fill="#F2F5F9")
        draw.line((x, top, x + width, top), fill=GRID, width=2)
        draw.line((split, top, split, top + row_h), fill=GRID, width=2)
        is_key = field.startswith(("PK ", "FK "))
        draw.text((x + 14, top + 8), field, fill=INK, font=CELL_BOLD if is_key else CELL)
        draw.text((split + 12, top + 8), data_type, fill=MUTED, font=CELL)
    return (x, y, x + width, y + height)


def connect(
    draw: ImageDraw.ImageDraw,
    start: tuple[int, int],
    end: tuple[int, int],
    label: str,
    bend_x: int | None = None,
) -> None:
    if bend_x is None:
        points = [start, end]
    else:
        points = [start, (bend_x, start[1]), (bend_x, end[1]), end]
    draw.line(points, fill=MUTED, width=4, joint="curve")
    radius = 8
    draw.ellipse((start[0] - radius, start[1] - radius, start[0] + radius, start[1] + radius), fill="#FFFFFF", outline=MUTED, width=3)
    ex, ey = end
    draw.line((ex - 18, ey - 14, ex, ey), fill=MUTED, width=4)
    draw.line((ex - 18, ey + 14, ex, ey), fill=MUTED, width=4)
    draw.line((ex - 18, ey, ex, ey), fill=MUTED, width=4)
    mid_segment = points[len(points) // 2 - 1 : len(points) // 2 + 1]
    mx = sum(p[0] for p in mid_segment) // len(mid_segment)
    my = sum(p[1] for p in mid_segment) // len(mid_segment)
    box = draw.textbbox((0, 0), label, font=LABEL)
    tw, th = box[2] - box[0], box[3] - box[1]
    draw.rounded_rectangle((mx - tw / 2 - 10, my - th / 2 - 7, mx + tw / 2 + 10, my + th / 2 + 7), radius=8, fill=BG)
    draw.text((mx - tw / 2, my - th / 2 - 2), label, fill=MUTED, font=LABEL)


def main() -> None:
    image = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(image)
    draw.text((90, 50), "Business Metrics Analyzer", fill=INK, font=TITLE)
    draw.text((90, 112), "ER-диаграмма базы данных", fill=MUTED, font=SUBTITLE)

    users = draw_table(
        draw, 90, 190, 560, "users",
        [("PK id", "INTEGER"), ("username", "VARCHAR(50), UQ"), ("email", "VARCHAR(100), UQ"), ("password_hash", "VARCHAR(255)"), ("role", "VARCHAR(20)"), ("created_at", "DATETIME")],
        COLORS["core"],
    )
    sales = draw_table(
        draw, 880, 190, 620, "sales",
        [("PK id", "INTEGER"), ("sale_date", "DATE"), ("month", "VARCHAR(7)"), ("revenue", "NUMERIC(12,2)"), ("cost", "NUMERIC(12,2)"), ("orders_count", "INTEGER"), ("FK product_id", "INTEGER"), ("FK manager_id", "INTEGER")],
        COLORS["fact"],
    )
    reports = draw_table(
        draw, 1770, 190, 540, "reports",
        [("PK id", "INTEGER"), ("report_type", "VARCHAR(30)"), ("period", "VARCHAR(7)"), ("file_path", "VARCHAR(255)"), ("FK created_by", "INTEGER"), ("created_at", "DATETIME")],
        COLORS["report"],
    )
    products = draw_table(
        draw, 90, 910, 560, "products",
        [("PK id", "INTEGER"), ("name", "VARCHAR(100)"), ("category", "VARCHAR(50)"), ("price", "NUMERIC(12,2)"), ("description", "TEXT, NULL")],
        COLORS["core"],
    )
    settings = draw_table(
        draw, 880, 960, 620, "metric_settings",
        [("PK id", "INTEGER"), ("metric_name", "VARCHAR(50), UQ"), ("formula", "TEXT"), ("is_active", "BOOLEAN")],
        COLORS["metric"],
    )
    kpis = draw_table(
        draw, 1770, 930, 540, "kpis",
        [("PK id", "INTEGER"), ("period", "VARCHAR(7)"), ("FK metric_name", "VARCHAR(50)"), ("value", "NUMERIC(14,4)"), ("calculated_at", "DATETIME")],
        COLORS["metric"],
    )

    connect(draw, (users[2], 330), (sales[0], 330), "1:N  manager_id")
    connect(draw, (products[2], 1045), (sales[0], 485), "1:N  product_id", bend_x=760)
    connect(draw, (users[2], 260), (reports[0], 330), "1:N  created_by", bend_x=1620)
    connect(draw, (settings[2], 1060), (kpis[0], 1060), "1:N  metric_name")

    draw.text((90, 1415), "PK — первичный ключ    FK — внешний ключ    UQ — уникальное значение", fill=MUTED, font=SUBTITLE)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    image.save(OUTPUT, quality=95)
    print(OUTPUT)


if __name__ == "__main__":
    main()
