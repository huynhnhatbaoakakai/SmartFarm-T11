# Cảnh trang trí trong kho bản cũ. Dùng tọa độ điểm ảnh thay cho tọa độ tìm kiếm.
"""Honeydew • 16 logical pixels per tile, integer scale for crisp edges."""

from math import cos, sin
from random import Random

import pygame as pg
from pygame.draw import ellipse, line, rect

from world import CROPS


def meadow(scene):
    w = scene.world
    rng = Random(413)
    pick = rng.choice
    s = pg.Surface((640, 384))
    grass = ["#80b73e", "#90c345", "#9acb4a", "#a4ce4b", "#b4d54b"]
    for y in range(0, 384, 2):
        for x in range(0, 640, 2):
            n = (
                sin(x * 0.06 + y * 0.09)
                + cos(y * 0.17 - x * 0.04)
                + sin(x * 0.13 - y * 0.04)
                + rng.uniform(-0.8, 0.8)
            )
            rect(s, grass[max(0, min(4, int(2.5 + n * 0.76)))], (x, y, 2, 2))
    for _ in range(5800):
        x = rng.randrange(640)
        y = rng.randrange(384)
        c = pick(["#77ac32", "#81b336", "#c2dd59", "#aed646"])
        rect(s, c, (x, y, 3, 1))
        if rng.random() < 0.26:
            rect(s, c, (x - 1, y - 2, 1, 2))
            rect(s, c, (x + 2, y - 3, 1, 3))
    for _ in range(156):
        a, b = rng.randrange(640), rng.randrange(384)
        color = pick(["#fffce0", "#ffb128", "#fff975", "#ff8992", "#fffce0"])
        for _ in range(rng.randrange(2, 7)):
            x = a + rng.randrange(-9, 10)
            y = b + rng.randrange(-6, 7)
            rect(s, "#508436", (x, y, 1, 4))
            rect(s, "#66a327", (x - 1, y + 2, 3, 1))
            rect(s, color, (x - 1, y, 3, 1))
            rect(s, color, (x, y - 1, 1, 3))
            s.set_at((x, y), "#f6821e") if 0 <= x < 640 and 0 <= y < 384 else None

    def blob(types, colors):
        for layer, (pad, color) in enumerate(colors):
            for (u, v), k in w.terrain.items():
                if k not in types:
                    continue
                x = u * 16
                y = v * 16
                rect(
                    s,
                    color,
                    (x - pad, y - pad, 16 + pad * 2, 16 + pad * 2),
                    border_radius=6,
                )
                if all(
                    w.terrain.get((u + i, v + j)) in types
                    for i, j in ((1, 0), (0, 1), (1, 1))
                ):
                    rect(s, color, (x + 8, y + 8, 16, 16))
                for i, j in ((1, 0), (0, 1)):
                    if w.terrain.get((u + i, v + j)) in types:
                        rect(
                            s,
                            color,
                            (
                                x - pad + 8 * i,
                                y - pad + 8 * j,
                                16 + pad * 2,
                                16 + pad * 2,
                            ),
                        )

    blob(
        {"road", "mud", "bridge"},
        [(1, "#b29039"), (0, "#e5a148"), (-1, "#f3b655"), (-2, "#fac266")],
    )
    blob({"mud"}, [(0, "#aa5f32"), (-2, "#bf7841")])
    blob(
        {"water", "bridge"},
        [
            (2, "#5f922d"),
            (1, "#9b622d"),
            (0, "#ad6737"),
            (-1, "#723f31"),
            (-2, "#82dcc1"),
            (-3, "#43b8b4"),
            (-5, "#319ead"),
        ],
    )
    for (u, v), k in w.terrain.items():
        x = u * 16
        y = v * 16
        if k == "grass":
            for i in range(6):
                a = x + rng.randrange(1, 14)
                b = y + rng.randrange(1, 14)
                line(s, "#739933", (a, b + 1), (a + 1, b - 1))
                rect(s, "#cbe347", (a + 2, b - 2, 1, 2))
                if i == 1 and rng.random() < 0.27:
                    rect(s, "#6e9538", (a, b, 5, 2))
                    rect(s, "#fff5a4", (a, b - 1, 2, 2))
                    rect(s, "#fcba22", (a + 2, b, 2, 1))
        if k == "road":
            for i, j in ((0, 1), (1, 0), (-1, 0), (0, -1)):
                if w.terrain.get((u + i, v + j)) == "grass":
                    for _ in range(12):
                        a = x + (
                            8 + i * 8 + rng.randrange(-2, 3) if i else rng.randrange(16)
                        )
                        b = y + (
                            8 + j * 8 + rng.randrange(-2, 3) if j else rng.randrange(16)
                        )
                        rect(
                            s,
                            pick(("#d4a73a", "#90bc35", "#ffcc65", "#99c93e")),
                            (a, b, 2, 2),
                        )

        if k in ("road", "mud"):
            for _ in range(19):
                a = x + rng.randrange(16)
                b = y + rng.randrange(16)
                c = (
                    pick(("#cf8542", "#e49545", "#ffc96b", "#ffda79", "#edab55"))
                    if k == "road"
                    else pick(("#8a482c", "#d58844"))
                )
                rect(s, c, (a, b, rng.randrange(1, 4), 1))
            if rng.random() < 0.3:
                rect(s, "#c88141", (x + 4, y + 6, 5, 2))
                rect(s, "#ffe494", (x + 5, y + 5, 3, 2))
        elif k == "water":
            for _ in range(3):
                rect(
                    s,
                    pick(("#39adbb", "#5fc2bd", "#308eab")),
                    (
                        x + rng.randrange(4, 11),
                        y + rng.randrange(4, 12),
                        rng.randrange(2, 6),
                        1,
                    ),
                )
            if rng.random() < 0.16:
                ellipse(s, "#1c686e", (x + 3, y + 6, 10, 7))
                ellipse(s, "#669f40", (x + 3, y + 5, 10, 6))
                rect(s, "#a7d44a", (x + 4, y + 6, 5, 2))
                if rng.random() < 0.58:
                    rect(s, "#f99793", (x + 6, y + 4, 5, 3))
                    rect(s, "#fff4d6", (x + 7, y + 3, 3, 3))
            if w.terrain.get((u, v - 1)) == "grass":
                for i in range(6):
                    a = x + 2 + rng.randrange(10)
                    height = rng.randrange(3, 10)
                    rect(s, "#4a8537", (a, y - height, 1, height + 3))
                    if i % 3 == 0:
                        rect(s, "#844323", (a, y - height - 2, 2, 4))
        elif k == "bridge":
            rect(s, "#6f3b22", (x, y, 16, 16))
            for i in range(0, 16, 4):
                rect(s, "#c47439", (x + i, y, 3, 16))
                line(s, "#efac55", (x + i, y), (x + i, y + 15))
            for side, off in [(-1, 0), (1, 13)]:
                if w.terrain.get((u, v + side)) == "bridge":
                    continue
                rect(s, "#512734", (x, y + off, 16, 4))
                rect(s, "#ffa34a", (x, y + off, 16, 2))
                for i in (0, 12):
                    rect(s, "#603325", (x + i, y + off - 3, 4, 7))
                    rect(s, "#d59041", (x + i, y + off - 3, 4, 3))
        elif k in CROPS:
            rect(s, "#894329", (x, y, 16, 16))
            rect(s, "#be6b32", (x, y + 1, 16, 13), border_radius=3)
            rect(s, "#dc843e", (x + 1, y + 2, 14, 3))
            for i in range(9):
                rect(
                    s,
                    pick(("#743529", "#e49442")),
                    (x + rng.randrange(15), y + rng.randrange(2, 14), 2, 1),
                )
    d = pg.transform.scale_by(s, 2)

    def put(k, x, y, w, h):
        d.blit(scene.art.shade(w, max(8, w // 5)), (x - w // 2, y - max(7, w // 8)))
        scene.art.put(d, k, x, y, w, h)

    for (u, v), k in w.terrain.items():
        if k == "fence":
            x = u * 32
            y = v * 32
            for off in (12, 22):
                rect(d, "#653226", (x, y + off, 32, 8))
                rect(d, "#b65b29", (x, y + off, 32, 5))
                rect(d, "#f8aa4b", (x, y + off, 32, 2))
            for off in [0, 24] if w.terrain.get((u + 1, v)) != "fence" else [0]:
                rect(d, "#55292a", (x + off, y + 6, 10, 26))
                rect(d, "#cd7230", (x + off + 2, y + 6, 6, 24))
                rect(d, "#ffcc61", (x + off + 2, y + 6, 6, 4))
                rect(d, "#74402b", (x + off + 4, y + 14, 2, 2))
    for k, u, v, a, b in sorted(w.objects, key=lambda e: e[2] + e[4]):
        width = a * 32
        height = b * 32
        if k in ("pine", "apple", "oak", "cherry"):
            width += 18
            height += 36
        if k in ("mail", "scare", "hive", "charger"):
            width += 12
            height += 14
        put(k, u * 32 + a * 16, (v + b) * 32, width, height + 6)
    for y in (0, 23):
        for x in range(0, 1280, 36):
            put(pick(("oak", "pine", "oak")), x, 32 * y + 40, 74, rng.randrange(76, 99))
    for x in (5, 1274):
        for y in range(51, 768, 43):
            put(pick(("oak", "pine")), x, y, 71, 94)
    scene.base = d


def animate(d, t, dust):
    t = int(t * 12) / 12
    # Fish stay inside the large pond.
    for i in range(4):
        x = round(132 + 52 * sin(t * 0.7 + i * 1.8))
        y = round(540 + 33 * cos(t * 0.9 + i * 2))
        j = 1 if cos(t * 0.7 + i * 1.8) > 0 else -1
        ellipse(d, "#247e94", (x - 9, y + 3, 20, 7))
        rect(d, "#ff8d36", (x - 5, y - 2, 12, 6))
        rect(d, "#ffdda4", (x - 2, y - 2, 4, 6))
        rect(d, "#ffbe58", (x - 9 * j - 2, y - 3 + int(2 * sin(t * 5)), 5, 6))
        rect(d, "#57364b", (x + 4 * j, y, 2, 2))
    for x, y, p in dust:
        if sin(t + p) > 0.2:
            rect(
                d, "#ffec8c", (int((x + t * 10) % 1280), int(y + sin(t + p) * 11), 4, 2)
            )
    for i, (cx, cy) in enumerate(
        [(226, 196), (201, 183), (395, 349), (900, 400), (499, 641)]
    ):
        x = cx + round(31 * sin(t * 1.5 + i))
        y = cy + round(15 * cos(t * 2 + i))
        rect(d, "#51242e", (x, y, 10, 6))
        rect(d, "#ffbc2f", (x + 2, y, 4, 5))
        rect(d, "#fffeeb", (x + 1, y - (4 if sin(t * 13) > 0 else 2), 7, 4))
