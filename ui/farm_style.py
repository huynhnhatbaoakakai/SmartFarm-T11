"""Tọa độ tính theo khung 1800 × 944, vẽ thẳng ở độ phân giải cửa sổ. Không ghi dữ liệu mô phỏng."""

from functools import lru_cache
from math import ceil
import pygame as pg
from world import ROOT

SIZE = 1800, 944
BOARD = pg.Rect(20, 83, 1280, 768)
# Nhật ký nằm cạnh bản đồ nên không che robot hay luống.
SIDE = pg.Rect(1318, 83, 462, 768)
PAPER, INK, GREEN, MUTED = "#fffbed", "#203e33", "#266344", "#516959"
WHITE, LINE, WASH = "#fffdf3", "#dad9bf", "#eef0dd"
ACCENTS = [
    ("#e0f3fa", "#4995b4", "#155b7d"),
    ("#fff0cb", "#c99036", "#855115"),
    ("#eee6ff", "#9375c7", "#613e96"),
]
NAMES_BOT = ("Aqua", "Terra", "Scout")
ROLES = ("Tưới nước", "Bón phân", "Giám sát")


class Canvas(pg.Surface):
    """Khung vẽ đúng bằng vùng hiện trên cửa sổ. k là tỉ lệ so với SIZE.

    Trước đây game vẽ ở cỡ cố định rồi co giãn cả ảnh nên chữ bị nhòe.
    Giờ mọi tọa độ nhân k trước khi vẽ, chữ luôn được dựng ở cỡ thật.
    """

    def __init__(self, size):
        super().__init__(size)
        self.k = size[0] / SIZE[0]


class Pen:
    """Cùng tên hàm với pg.draw. Mặt vẽ không phải Canvas thì giữ nguyên tọa độ."""

    scale = 1.0  # Tỉ lệ của khung đang vẽ, dùng khi đo chữ để ngắt dòng.

    @staticmethod
    def box(s, r):
        """Làm tròn hai mép thay vì bề rộng để các ô cạnh nhau không hở."""
        k, r = getattr(s, "k", 1), pg.Rect(r)
        x, y = round(r.x * k), round(r.y * k)
        return pg.Rect(x, y, round(r.right * k) - x, round(r.bottom * k) - y)

    @staticmethod
    def size(s, n):
        return n and max(1, round(n * getattr(s, "k", 1)))

    @staticmethod
    def points(s, pts):
        k = getattr(s, "k", 1)
        return [(x * k, y * k) for x, y in pts]

    def rect(self, s, color, r, width=0, border_radius=0):
        pg.draw.rect(s, color, self.box(s, r), self.size(s, width), self.size(s, border_radius))

    def line(self, s, color, a, b, width=1):
        pg.draw.line(s, color, *self.points(s, (a, b)), self.size(s, width))

    def lines(self, s, color, closed, pts, width=1):
        pg.draw.lines(s, color, closed, self.points(s, pts), self.size(s, width))

    def polygon(self, s, color, pts, width=0):
        pg.draw.polygon(s, color, self.points(s, pts), self.size(s, width))

    def circle(self, s, color, center, radius, width=0):
        k = getattr(s, "k", 1)
        pg.draw.circle(s, color, self.points(s, (center,))[0], radius * k, self.size(s, width))

    def arc(self, s, color, r, start, stop, width=1):
        pg.draw.arc(s, color, self.box(s, r), start, stop, self.size(s, width))


pen = Pen()


def picture(s, image, area):
    """Đặt ảnh vào area. Phóng to thì nhân nguyên lần trước để điểm ảnh không méo."""
    area = pen.box(s, area)
    if image.get_size() != area.size:
        n = ceil(max(area.w / image.get_width(), area.h / image.get_height()))
        if n > 1:
            image = pg.transform.scale_by(image, n)
        image = pg.transform.smoothscale(image, area.size)
    s.blit(image, area)


@lru_cache(maxsize=128)
def face(size):
    return pg.font.Font(str(ROOT / "assets/nunito/Nunito_700Bold.ttf"), size)


@lru_cache(maxsize=128)
def arrow_face(size):
    return pg.font.Font(str(ROOT / "assets/DejaVuSans-Bold.ttf"), max(1, round(size * 0.86)))


def pixels(msg, size):
    """Độ rộng thật khi vẽ, tính cả mũi tên lấy từ phông dự phòng."""
    parts = msg.split("→")
    return sum(face(size).size(p)[0] for p in parts) + (len(parts) - 1) * arrow_face(size).size("→")[0]


def width(msg, size):
    """Độ rộng theo tọa độ của SIZE. Đo ở cỡ chữ thật nên ngắt dòng không lệch."""
    return pixels(msg, max(1, round(size * pen.scale))) / pen.scale


@lru_cache(maxsize=2048)
def render(msg, size, color):
    """Nunito không có ký tự →, nếu vẽ thẳng sẽ hiện ô vuông."""
    font = face(size)
    if "→" not in msg:
        return font.render(msg, True, color)
    out = pg.Surface((max(1, pixels(msg, size)), font.get_height()), pg.SRCALPHA)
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
    k = getattr(s, "k", 1)
    glyph = render(msg, max(1, round(size * k)), color)
    at = round(x * k), round(y * k)
    box = glyph.get_rect(center=at) if center else glyph.get_rect(midleft=at)
    s.blit(glyph, box)


def card(s, rect, fill=WHITE, border=LINE, radius=12, shade=True):
    if shade:
        pen.rect(s, border, rect.move(0, 3), border_radius=radius)
    pen.rect(s, fill, rect, border_radius=radius)
    pen.rect(s, border, rect, 2, radius)


def badge(s, center, key, color):
    """Biểu tượng vẽ theo điểm để hiển thị giống nhau dù máy thiếu phông ký hiệu."""
    x, y = center

    def line(*pts):
        pen.lines(s, color, False, [(x + i, y + j) for i, j in pts], 3)

    if key == "grid":
        pen.rect(s, color, (x - 10, y - 10, 21, 21), 2, 3)
        for n in (-3, 3):
            pen.line(s, color, (x + n, y - 9), (x + n, y + 9), 2)
            pen.line(s, color, (x - 9, y + n), (x + 9, y + n), 2)
    elif key == "more":
        for i in (-7, 0, 7):
            pen.circle(s, color, (x + i, y), 2.5)
    elif key == "help":
        pen.circle(s, color, center, 11, 2)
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
        pen.polygon(s, color, [(x - 6, y - 8), (x + 6, y), (x - 6, y + 8)])
        if key == "step":
            line((8, -8), (8, 8))
    elif key == "pause":
        for n in (-4, 4):
            pen.rect(s, color, (x + n - 2, y - 8, 5, 17), border_radius=1)
    elif key == "reset":
        pen.arc(s, color, (x - 9, y - 9, 19, 19), -2.46, 3.12, 3)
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
                pen.rect(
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
                pen.rect(
                    frame, shade, (x - w // 2, y - h // 2, w, h), border_radius=5
                )


def flag(s, pos, color="#ff703a"):
    x, y = (v * 64 + 32 for v in pos)
    if y < 48:
        y = 47
    for w, col in [(7, "#563b24"), (3, "#ffdf97")]:
        pen.line(s, col, (x, y), (x, y - 40), w)
    points = [
        (x + 2, y - 37),
        (x + 32, y - 37),
        (x + 25, y - 27),
        (x + 32, y - 18),
        (x + 2, y - 18),
    ]
    pen.polygon(s, color, points)
    pen.polygon(s, "#633c22", points, 3)
    pen.circle(s, "#61391c", (x, y - 40), 6)
    pen.circle(s, "#ffd551", (x, y - 40), 3)
