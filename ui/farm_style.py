"""Kích thước tính theo khung 1680 × 944 (16:9). Chỉ vẽ, không ghi dữ liệu mô phỏng."""

from functools import lru_cache
import pygame as pg
from world import ROOT

SIZE = 1680, 944
BOARD = pg.Rect(20, 83, 1280, 768)
# Nhật ký nằm cạnh bản đồ nên không che robot hay luống.
SIDE = pg.Rect(1318, 83, 342, 768)
PAPER, INK, GREEN, MUTED = "#fffbed", "#203e33", "#266344", "#516959"
WHITE, LINE, WASH = "#fffdf3", "#dad9bf", "#eef0dd"
ACCENTS = [
    ("#e0f3fa", "#4995b4", "#155b7d"),
    ("#fff0cb", "#c99036", "#855115"),
    ("#eee6ff", "#9375c7", "#613e96"),
]
NAMES_BOT = ("Aqua", "Terra", "Scout")
ROLES = ("Tưới nước", "Bón phân", "Giám sát")


@lru_cache(maxsize=32)
def face(size):
    return pg.font.Font(str(ROOT / "assets/nunito/Nunito_700Bold.ttf"), size)


@lru_cache(maxsize=32)
def arrow_face(size):
    return pg.font.Font(str(ROOT / "assets/DejaVuSans-Bold.ttf"), round(size * 0.86))


def width(msg, size):
    """Độ rộng thật khi vẽ, tính cả mũi tên lấy từ phông dự phòng."""
    parts = msg.split("→")
    return sum(face(size).size(p)[0] for p in parts) + (len(parts) - 1) * arrow_face(size).size("→")[0]


@lru_cache(maxsize=1024)
def render(msg, size, color):
    """Nunito không có ký tự →, nếu vẽ thẳng sẽ hiện ô vuông."""
    font = face(size)
    if "→" not in msg:
        return font.render(msg, True, color)
    out = pg.Surface((max(1, width(msg, size)), font.get_height()), pg.SRCALPHA)
    x = 0
    for i, part in enumerate(msg.split("→")):
        if i:
            glyph = arrow_face(size).render("→", True, color)
            out.blit(glyph, glyph.get_rect(midleft=(x, out.get_height() // 2)))
            x += glyph.get_width()
        if part:
            glyph = font.render(part, True, color)
            out.blit(glyph, (x, 0))
            x += glyph.get_width()
    return out


def wrap(msg, size, limit):
    """Ngắt dòng theo từ. Từ dài hơn cả dòng thì cắt theo ký tự."""
    lines, line = [], ""
    for word in str(msg).split():
        if line and width(line + " " + word, size) > limit:
            lines.append(line)
            line = ""
        line = (line + " " + word).strip()
        while width(line, size) > limit:
            n = len(line)
            while n > 1 and width(line[:n], size) > limit:
                n -= 1
            lines.append(line[:n])
            line = line[n:]
    return lines + [line] if line else lines


def label(s, msg, x, y, size=17, color=INK, center=False, limit=0):
    msg = str(msg)
    if limit and width(msg, size) > limit:
        while msg and width(msg + "…", size) > limit:
            msg = msg[:-1]
        msg += "…"
    glyph = render(msg, size, color)
    box = glyph.get_rect(center=(x, y)) if center else glyph.get_rect(midleft=(x, y))
    s.blit(glyph, box)


def card(s, rect, fill=WHITE, border=LINE, radius=12, shade=True):
    if shade:
        pg.draw.rect(s, border, rect.move(0, 3), border_radius=radius)
    pg.draw.rect(s, fill, rect, border_radius=radius)
    pg.draw.rect(s, border, rect, 2, radius)


def badge(s, center, key, color):
    """Biểu tượng vẽ theo điểm để hiển thị giống nhau dù máy thiếu phông ký hiệu."""
    x, y = center

    def line(*pts):
        pg.draw.lines(s, color, False, [(x + i, y + j) for i, j in pts], 3)

    if key == "grid":
        pg.draw.rect(s, color, (x - 10, y - 10, 21, 21), 2, 3)
        for n in (-3, 3):
            pg.draw.line(s, color, (x + n, y - 9), (x + n, y + 9), 2)
            pg.draw.line(s, color, (x - 9, y + n), (x + 9, y + n), 2)
    elif key == "more":
        for i in (-7, 0, 7):
            pg.draw.circle(s, color, (x + i, y), 2.5)
    elif key == "help":
        pg.draw.circle(s, color, center, 11, 2)
        label(s, "?", x, y, 17, color, True)
    elif key == "map":
        line(
            (-10, 8),
            (-10, -6),
            (-4, -9),
            (4, -6),
            (10, -9),
            (10, 6),
            (4, 9),
            (-4, 6),
            (-10, 8),
        )
        line((-4, -9), (-4, 6))
        line((4, -6), (4, 9))
    elif key == "home":
        line((-10, -1), (0, -9), (10, -1))
        line((-7, -2), (-7, 8), (7, 8), (7, -2))
        line((-2, 8), (-2, 1), (2, 1), (2, 8))
    elif key == "lab":
        line((-4, -9), (4, -9))
        line((-2, -9), (-2, -2), (-8, 8), (8, 8), (2, -2), (2, -9))
        line((-4, 3), (4, 3))
    elif key == "down":
        line((-5, -2), (0, 3), (5, -2))
    elif key in ("run", "step"):
        pg.draw.polygon(s, color, [(x - 6, y - 8), (x + 6, y), (x - 6, y + 8)])
        if key == "step":
            line((8, -8), (8, 8))
    elif key == "pause":
        for n in (-4, 4):
            pg.draw.rect(s, color, (x + n - 2, y - 8, 5, 17), border_radius=1)
    elif key == "reset":
        pg.draw.arc(s, color, (x - 9, y - 9, 19, 19), -2.46, 3.12, 3)
        line((-9, -8), (-9, 0), (-1, 0))


def logo(s):
    pixels = [
        "         ###",
        "       #####",
        "###   ##oo##",
        "#++####oo+##",
        "#oo++#oo++# ",
        " #oo+#++##  ",
        "  #####     ",
        "     #      ",
        "   #####    ",
        "  ##ggg##   ",
        " #########  ",
    ]
    for j, row in enumerate(pixels):
        for i, k in enumerate(row):
            if k != " ":
                pg.draw.rect(
                    s,
                    {"#": INK, "o": "#bfde5a", "+": "#65b348", "g": "#f5ae51"}[k],
                    (22 + i * 3, 24 + j * 3, 3, 3),
                )
    label(s, "SmartFarm", 68, 41, 29)


def dotted(frame, route, edge="#725323", fill="#fff6ca"):
    """Nối các ô do bộ giải chọn. Nét đứt không ảnh hưởng đường đi."""
    for (a, b), (c, d) in zip(route, route[1:]):
        for t in (0.18, 0.5, 0.82):
            x, y = (
                round(32 + 64 * (a + t * (c - a))),
                round(32 + 64 * (b + t * (d - b))),
            )
            for w, h, shade in [(15, 9, edge), (11, 5, fill)]:
                if a == c:
                    w, h = h, w
                pg.draw.rect(
                    frame, shade, (x - w // 2, y - h // 2, w, h), border_radius=5
                )


def flag(s, pos, color="#ff703a"):
    x, y = (v * 64 + 32 for v in pos)
    if y < 48:
        y = 47
    for w, col in [(7, "#563b24"), (3, "#ffdf97")]:
        pg.draw.line(s, col, (x, y), (x, y - 40), w)
    points = [
        (x + 2, y - 37),
        (x + 32, y - 37),
        (x + 25, y - 27),
        (x + 32, y - 18),
        (x + 2, y - 18),
    ]
    pg.draw.polygon(s, color, points)
    pg.draw.polygon(s, "#633c22", points, 3)
    pg.draw.circle(s, "#61391c", (x, y - 40), 6)
    pg.draw.circle(s, "#ffd551", (x, y - 40), 3)
