# Nét cỏ, bùn, cầu và nước lấy hình từ atlas. Ô đi được do file JSON quyết định.
"""Tile decorations for the V5 renderer. All paint coordinates are on the 640 x 384 canvas."""

from math import sin, cos
from random import Random
from functools import lru_cache
import json
import pygame as pg
from pygame.draw import ellipse, rect, line, polygon
from world import ROOT

ART = ROOT / "assets" / "fusion"


@lru_cache(maxsize=1)
def atlas():
    return pg.image.load(ART / "astra/atlas.png").convert_alpha(), json.loads(
        (ART / "astra/atlas.json").read_text()
    )


@lru_cache(maxsize=90)
def icon(name, w, h):
    sheet, frames = atlas()
    if name in frames:
        src = sheet.subsurface(frames[name])
    elif name == "barrel":
        src = pg.image.load(ART / "tower_64x64.png").convert_alpha()
    else:
        path = (
            ROOT
            / "assets"
            / "themes"
            / ("maple" if name in ("red", "gold") else "honey")
        )
        src = pg.image.load(
            path / ({"red": "oak", "gold": "accent"}.get(name, name) + ".png")
        ).convert_alpha()
    if src.get_size() == (w, h):
        return src
    # Use one fixed native grid for the large source sheets too.
    return pg.transform.scale(pg.transform.smoothscale(src, (w * 2, h * 2)), (w, h))


# grass, shade, light, sun, dark path, path, path highlight
PALETTES = [
    ("#99ca50", "#7cb745", "#add653", "#d2e769", "#d79b52", "#f1c575", "#ffda92"),
    ("#87c75b", "#65af4d", "#9ad351", "#c5e96b", "#d89b51", "#f6c675", "#ffe49e"),
    ("#bdb54e", "#b39a42", "#d8c44d", "#f7d36a", "#bf7a43", "#efa969", "#ffd28b"),
]


@lru_cache(maxsize=320)
def tile(k, season):
    pal = PALETTES[season]
    dirt = k.startswith("bed_m")
    src = pg.image.load(
        ART / "soil" / (k + ".png")
        if dirt
        else ROOT / "assets/claude/sprites/terrain" / (k + ".png")
    ).convert_alpha()
    keys = (
        ["78B044", "5D963C", "94C74C", "B8DB5C"]
        if dirt
        else ["67B447", "4F9A3F", "86CC55", "AAE16C", "CF9A5A", "E2B673", "EFCD8F"]
    )
    repl = {tuple(pg.Color("#" + a)[:3]): b for a, b in zip(keys, pal)}
    for j in range(32):
        for i in range(32):
            c = src.get_at((i, j))
            if c.a and tuple(c[:3]) in repl:
                src.set_at((i, j), repl[tuple(c[:3])])
    return src


def tuft(d, x, y, r, p):
    rect(d, p[1], (x - 2, y, 6, 1))
    for i in (-2, 0, 2):
        h = r.randrange(1, 4)
        rect(d, p[2], (x + i, y - h, 2, h))
        d.set_at((x + i + (i > 0), y - h), p[3])


def meadow(d, s):
    r = Random(909 + s)
    p = PALETTES[s]
    d.fill(p[0])
    for _ in range(1600):
        x, y = r.randrange(640), r.randrange(384)
        c = r.choice([p[1], p[2]])
        if r.random() < 0.45:
            ellipse(d, c, (x - 5, y - 1, r.randint(7, 16), r.randint(2, 5)))
        rect(d, c, (x, y, r.randint(3, 9), 2))
    for _ in range(1100):
        x, y = r.randrange(640), r.randrange(384)
        tuft(d, x, y, r, p)
    for _ in range(98):
        x, y = r.randrange(12, 628), r.randrange(10, 374)
        col = r.choice(
            ["#fff9c8", "#ffd462", "#fffbed", "#ff9283"]
            if s != 2
            else ["#f07537", "#ffda60", "#dd5642"]
        )
        for _ in range(r.randrange(2, 6)):
            a, b = x + r.randrange(-9, 9), y + r.randrange(-6, 6)
            rect(d, p[1], (a - 2, b + 1, 5, 2))
            rect(d, col, (a - 1, b - 1, 3, 3))
            rect(d, col, (a - 2, b, 5, 1))
            d.set_at((a, b), "#ff9c37")


def plank(d, x, y, n):
    # Horizontal split rails with pegged end posts.
    for j in (10, 19):
        rect(d, "#66382c", (x + 3, y + j, n * 32 - 7, 6))
        rect(d, "#c4763f", (x + 3, y + j + 1, n * 32 - 7, 3))
        rect(d, "#ffcb73", (x + 3, y + j + 1, n * 32 - 7, 1))
    for i in range(n + 1):
        a = x + max(4, min(32 * n - 5, i * 32))
        ellipse(d, "#67843d", (a - 4, y + 25, 11, 5))
        rect(d, "#56332c", (a - 4, y + 5, 9, 23), border_radius=2)
        rect(d, "#9d5333", (a - 3, y + 7, 7, 19))
        rect(d, "#e39954", (a - 3, y + 7, 4, 18))
        rect(d, "#603227", (a - 4, y + 3, 9, 7), border_radius=2)
        rect(d, "#ffcd7b", (a - 3, y + 4, 7, 4), border_radius=1)
        rect(d, "#f6b35c", (a - 2, y + 5, 4, 2))
        for j in (12, 21):
            rect(d, "#6f4533", (a - 1, y + j, 2, 2))

    d.blit(icon("flowers", 11, 10), (x + 2, y + 21))
    if n > 1:
        d.blit(icon("flowers", 13, 12), (x + n * 32 - 15, y + 19))


def connected(d, cells, margin, col, radius, dy=0):
    # Rounded union of cells. Fill the space between touching tiles.
    for a, b in cells:
        x, y = 32 * a, 32 * b + dy
        n = 32 - 2 * margin
        rect(d, col, (x + margin, y + margin, n, n), border_radius=radius)
        if (a + 1, b) in cells:
            rect(d, col, (x + 16, y + margin, 32, n))
        if (a, b + 1) in cells:
            rect(d, col, (x + margin, y + 16, n, 32))
        if {(a + 1, b), (a, b + 1), (a + 1, b + 1)} <= cells:
            rect(d, col, (x + 16, y + 16, 32, 32))


def lily(d, x, y, bloom):
    for i, j, w in [(0, 0, 14), (8, -4, 8), (-6, 4, 7)]:
        ellipse(d, "#207787", (x + i - w // 2, y + j - 2, w, w // 2 + 2))
        ellipse(d, "#427d45", (x + i - w // 2, y + j - 3, w, w // 2 + 1))
        ellipse(d, "#94cd46", (x + i - w // 2, y + j - 3, w - 1, w // 2))
    polygon(d, "#208c99", [(x, y), (x + 5, y + 3), (x + 9, y + 1)])
    if bloom:
        for i, j in [(-4, -6), (3, -6), (0, -8), (-3, -4), (2, -4)]:
            ellipse(d, "#dc5071", (x + i - 2, y + j, 5, 6))
            ellipse(d, "#ffbcb3", (x + i - 2, y + j - 1, 5, 5))
            rect(d, "#fff8c5", (x + i - 1, y + j - 1, 2, 2))
        rect(d, "#ffb636", (x - 1, y - 4, 3, 3))


def lake(d, w):
    r = Random(73)
    cells = {p for p, k in w.terrain.items() if k in ("water", "bridge")}
    for m, col, dy in [
        (0, "#629c42", 0),
        (1, "#925333", 1),
        (2, "#d58a49", 2),
        (3, "#eda856", 2),
        (4, "#236784", 2),
        (5, "#85ecce", 2),
        (6, "#4fcdbe", 2),
        (9, "#2fb7b7", 2),
        (12, "#229fc2", 2),
    ]:
        connected(d, cells, m, col, 13, dy)
    for x, y in sorted(cells):
        for _ in range(13):
            i, j = x * 32 + r.randrange(1, 30), y * 32 + r.randrange(3, 30)
            if d.get_at((i, j)).b > 169:
                rect(
                    d,
                    r.choice(["#32b2c9", "#3fc0c7", "#66e1d8", "#1497b7"]),
                    (i, j, r.randrange(2, 7), 1),
                )
        if (x, y - 1) not in cells:
            for i in range(5):
                tuft(d, x * 32 + r.randrange(5, 26), y * 32 + 1, r, PALETTES[1])
    for u, v in sorted(cells):
        if w.terrain[u, v] != "water":
            continue
        for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            if (u + dx, v + dy) in cells:
                continue
            for m in range(5):
                j = r.randrange(-8, 9)
                x = u * 32 + 16 + dx * 14 + j * dy
                y = v * 32 + 16 + dy * 13 + j * dx
                if m == 0 and r.random() < 0.7:
                    ellipse(d, "#775943", (x - 3, y - 1, 7, 4))
                    ellipse(d, "#c7a67b", (x - 3, y - 2, 6, 4))
                    rect(d, "#ffe0a3", (x - 2, y - 2, 3, 1))
                elif m == 1:
                    tuft(d, x, y, r, PALETTES[1])
                elif m > 1:
                    rect(d, "#baf6d6", (x - dx * 3, y - dy * 3, 3, 1))
    for x, y in [(243, 148), (276, 109), (392, 136), (393, 240), (278, 261), (334, 81)]:
        for i in range(6):
            a = x + r.randint(-5, 5)
            h = r.randint(7, 16)
            line(d, "#38814c", (a, y), (a + i - 2, y - h), 2)
            if i % 2 == 0:
                rect(d, "#97452b", (a + i - 3, y - h - 3, 3, 7))
                rect(d, "#ffac53", (a + i - 3, y - h - 3, 1, 5))
    for x, y in [
        (269, 156),
        (300, 125),
        (355, 99),
        (365, 157),
        (318, 267),
        (370, 245),
        (332, 297),
    ]:
        lily(d, x, y, x in (269, 355, 318, 370))
    for x, y in sorted(cells):
        if w.terrain[x, y] != "bridge":
            continue
        a, b = x * 32, y * 32
        rect(d, "#275978", (a, b + 2, 32, 34))
        for i in range(0, 32, 8):
            rect(d, "#6a372d", (a + i, b + 2, 8, 29))
            rect(d, "#be6e39", (a + i + 1, b + 3, 7, 26))
            rect(
                d,
                r.choice(["#e99a54", "#f8b369", "#eaa25b"]),
                (a + i + 1, b + 3, 6, 23),
            )
            rect(d, "#fad887", (a + i + 1, b + 3, 1, 22))
            rect(d, "#cc7743", (a + i + 4, b + r.randint(7, 14), 1, 7))
            for j in [6, 24]:
                rect(d, "#8d4e34", (a + i + 3, b + j, 2, 2))
        for yy in [b + 1, b + 28]:
            rect(d, "#643b2c", (a, yy, 32, 4))
            rect(d, "#f0b260", (a, yy + 1, 32, 1))
            for xx in [a + 1, a + 26]:
                rect(d, "#55382e", (xx, yy - 4, 6, 8))
                rect(d, "#a25428", (xx + 1, yy - 3, 4, 5))
                rect(d, "#ffce75", (xx + 1, yy - 3, 4, 3))


def pond_motion(d, t):
    for i, (x, y) in enumerate(
        [
            (320, 106),
            (244, 160),
            (345, 134),
            (289, 172),
            (342, 250),
            (303, 241),
            (351, 278),
            (379, 121),
            (334, 165),
            (308, 154),
            (276, 137),
        ]
    ):
        a = x + int(3 * sin(t + i))
        width = round(3 + 2 * cos(2 * t + i))
        rect(d, "#a6f9e8", (a, y, width * 2, 1))
        rect(d, "#62dbdc", (a + 5, y + 2, width, 1))
        if width == 5:
            rect(d, "#e3fff1", (a + 2, y - 2, 1, 5))
    for i, (x, y) in enumerate([(322, 141), (338, 243)]):
        angle = t * 0.61 + i * 2
        u, v = x + int(19 * sin(angle)), y + int(6 * cos(angle))
        side = 1 if cos(angle) > 0 else -1
        ellipse(d, "#1783a4", (u - 6, v - 1, 13, 6))
        ellipse(d, "#ff9a51", (u - 6, v - 3, 13, 6))
        ellipse(d, "#fff6cf", (u - 3, v - 3, 5, 5))
        rect(d, "#db5e34", (u + side * 3, v - 2, 2, 2))
        polygon(
            d,
            "#ffcb73",
            [(u - side * 5, v), (u - side * 10, v + 3), (u - side * 10, v - 3)],
        )


def bog(d, w):
    cells = {p for p, k in w.terrain.items() if k == "mud"}
    r = Random(24)
    for m, col in [(1, "#b0733c"), (2, "#854330"), (3, "#ad5f39"), (6, "#87452e")]:
        connected(d, cells, m, col, 9)
    for u, v in sorted(cells):
        x, y = u * 32, v * 32
        for _ in range(22):
            a, b = x + r.randrange(4, 27), y + r.randrange(3, 27)
            rect(
                d,
                r.choice(["#67342d", "#bb7041", "#995733"]),
                (a, b, r.randint(2, 5), 2),
            )
        ellipse(d, "#5e3633", (x + 5, y + 12, 21, 10))
        ellipse(d, "#ad6a53", (x + 6, y + 13, 19, 7))
        rect(d, "#f5a962", (x + 10, y + 14, 7, 1))
        rect(d, "#ffcf88", (x + 18, y + 16, 4, 1))
