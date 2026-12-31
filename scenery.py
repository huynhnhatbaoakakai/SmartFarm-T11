# Lớp đồ họa dùng chung. Chữ và ảnh dùng cache để tiết kiệm thời gian mỗi khung.
"""Build a cached terrain layer and draw animated sprites above it."""

from functools import lru_cache
from math import cos, pi, sin
from random import Random

import pygame as pg
from pygame.draw import ellipse, polygon, rect

import honey
import pixel
from world import CROPS, ROOT

ASSETS = ROOT / "assets"
SPRITES = (
    "tower",
    "barn",
    "charger",
    "glass",
    "oak",
    "pine",
    "apple",
    "rock",
    *CROPS,
    "Aqua",
    "Terra",
    "Scout",
    "box",
)
COLORS = ["#58dcf6", "#ffb636", "#d9a0ff"]


@lru_cache(None)
def font(size, bold=False):
    return pg.font.Font(
        str(ASSETS / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")), size
    )


def text(surface, s, x, y, size=16, c="#fcf9de", bold=False, center=False):
    img = font(size, bold).render(str(s), True, c)
    surface.blit(img, img.get_rect(center=(x, y)) if center else (x, y))


class Art:
    def __init__(self, theme):
        self.theme = theme
        self.cells = {}
        self.sprite = lru_cache(maxsize=256)(self.sprite)
        self.shade = lru_cache(maxsize=64)(self.shade)
        for kind in SPRITES:
            (image,) = ASSETS.glob("*/" + kind + ".png")
            self.cells[kind] = pg.image.load(image).convert_alpha()
        if theme != "classic":
            for f in (ASSETS / "themes" / theme).glob("*.png"):
                self.cells[f.stem] = pg.image.load(f).convert_alpha()
            if theme != "honey":
                self.cells["apple"] = self.cells["pine"] = self.cells["oak"]
        self.shadow = pg.Surface((80, 30), pg.SRCALPHA)
        ellipse(self.shadow, (45, 44, 38, 97), (0, 0, 80, 30))

    def sprite(self, k, w, h, flip=False):
        # Work in premultiplied alpha to keep outlines clean at pixel scale.
        s = self.cells[k]
        s = s.subsurface(s.get_bounding_rect(95)).premul_alpha()
        if self.theme != "classic":
            if k in CROPS:
                return pixel.crop(k)
            if k in ("Aqua", "Terra", "Scout"):
                a = 2 if w < 40 else 3
                return pg.transform.scale_by(pixel.robot(k, flip), a)
            # Draw sprite at low logical resolution, snap alpha and palette, then integer zoom.
            unit = 4 if self.theme == "maple" and w > 45 else 2 if w < 40 else 3
            if self.theme == "honey":
                unit = 2
            z = min(w / s.width, h / s.height) / unit
            small = pg.transform.smoothscale(
                s, (round(s.width * z), round(s.height * z))
            )
            for x in range(small.width):
                for y in range(small.height):
                    r, g, b, a = small.get_at((x, y))
                    rgba = (
                        (0, 0, 0, 0)
                        if a < 128
                        else pixel.ink(
                            self.theme,
                            *(
                                min(
                                    255,
                                    max(
                                        0,
                                        round(((c * 255 / a - 120) * 1.23 + 120) / 16)
                                        * 16,
                                    ),
                                )
                                for c in (r, g, b)
                            ),
                        )
                    )
                    small.set_at((x, y), rgba)
            return pg.transform.scale_by(small, unit)
        z = min(w / s.width, h / s.height)
        size = (round(s.width * z), round(s.height * z))
        img = pg.transform.smoothscale(s, size)
        return pg.transform.flip(img, True, False) if flip else img

    def shade(self, w, h):
        return pg.transform.scale(self.shadow, (w, h))

    def put(self, d, k, x, y, w, h, flip=False):
        im = self.sprite(k, w, h, flip)
        d.blit(im, im.get_rect(midbottom=(x, y)), special_flags=pg.BLEND_PREMULTIPLIED)


def tuft(d, x, y, r):
    col = r.choice(("#639c3f", "#7bb347", "#b3d853", "#c9de65"))
    rect(d, col, (x, y, 6, 2))
    rect(d, col, (x + 1, y - 2, 2, 3))
    rect(d, col, (x + 5, y - 3, 2, 3))


def flower(d, x, y, r):
    c = r.choice(("#ffecae", "#fffddd", "#fff9eb", "#ff9373", "#f3b2bd"))
    rect(d, "#519549", (x - 2, y, 5, 6))
    rect(d, c, (x - 3, y - 1, 7, 3))
    rect(d, c, (x - 1, y - 3, 3, 7))
    rect(d, "#ffad2c", (x - 1, y - 1, 3, 3))


def floor(d, k, x, y, r, edges):
    base = {
        "water": "#38b8c8",
        "road": "#eebd73",
        "mud": "#ae7651",
        "stone": "#b3ae94",
    }.get(k, "#91c550")
    if k in CROPS:
        base = "#ac6140"
    rect(d, base, (x, y, 32, 32))
    if k in CROPS:
        for dy, c in (
            (0, "#874532"),
            (3, "#c3784d"),
            (5, "#d28959"),
            (25, "#85442e"),
            (28, "#743d30"),
        ):
            rect(d, c, (x, y + dy, 32, 3))
        for j in range(7):
            rect(
                d,
                r.choice(("#e7a25b", "#85462c")),
                (x + r.randrange(28), y + r.randrange(5, 25), 4, 2),
            )
    elif k == "stone":
        for dx, dy, w in [(0, 0, 30), (0, 16, 14), (16, 16, 14)]:
            rect(d, "#887e72", (x + dx, y + dy, w, 16), 3)
            rect(
                d,
                r.choice(("#d2c8ac", "#c9beaa", "#dfcfae")),
                (x + dx, y + dy, w, 13),
                3,
            )
            rect(d, "#ece0bf", (x + dx + 2, y + dy, w - 4, 2))
    elif k == "bridge":
        rect(d, "#673a28", (x, y, 32, 32))
        for i in range(0, 32, 16):
            rect(d, "#b76637", (x + i + 1, y, 14, 32))
            rect(d, "#e99c50", (x + i + 1, y, 11, 32))
            rect(d, "#ffc87a", (x + i + 2, y, 2, 32))
            if edges[1] or edges[3]:
                rect(d, "#613c32", (x + i + 5, y + (25 if edges[1] else 4), 4, 4))
    elif k == "water":
        for _ in range(4):
            rect(
                d,
                r.choice(("#38b5c5", "#45c9ca", "#2fa8bf")),
                (x + r.randrange(20), y + r.randrange(28), 12, 4),
            )
    elif k in ("road", "mud"):
        for j in range(11):
            c = (
                r.choice(("#e5ab66", "#ffcf84", "#edb66d", "#d49654"))
                if k == "road"
                else r.choice(("#965e44", "#c58c5b", "#7c513c"))
            )
            rect(
                d, c, (x + r.randrange(26), y + r.randrange(30), r.choice((2, 4, 6)), 2)
            )
        if k == "mud":
            rect(d, "#795245", (x + 6, y + 9, 20, 7), 3)
            rect(d, "#cd9d6f", (x + 9, y + 12, 9, 2))
    else:
        for j in range(7):
            rect(
                d,
                r.choice(("#99ca51", "#86bd48", "#a3ce54")),
                (x + r.randrange(26), y + r.randrange(28), 6, 4),
            )
        for j in range(r.randrange(3)):
            tuft(d, x + r.randrange(25), y + r.randrange(4, 30), r)
        if r.random() < 0.24:
            for _ in range(r.randrange(1, 5)):
                flower(d, x + r.randrange(4, 28), y + r.randrange(4, 26), r)
    if k in ("water", "road", "mud") or k in CROPS:
        palette = (
            ("#568a43", "#b37548", "#f4b36a", "#77dccc")
            if k == "water"
            else (
                ("#7d3825", "#9d512e")
                if k in CROPS
                else ("#81b746", "#cc914d")
                if k == "road"
                else ("#986443",)
            )
        )
        for side, edge in enumerate(edges):
            if not edge:
                continue
            for a in range(0, 32, 4):
                off = r.choice((0, 0, 1, 2))
                for j, c in enumerate(palette):
                    b = off + 2 * j
                    if side in (0, 1):
                        b = 30 - b
                    box = (
                        (b, a, 2 + (off if side == 2 and not j else 0), 4)
                        if side % 2 == 0
                        else (a, b, 4, 2)
                    )
                    rect(d, c, (x + box[0], y + box[1], *box[2:]))


def fence(d, x, y):
    for a in (10, 20):
        rect(d, "#73402d", (x, y + a, 32, 7))
        rect(d, "#dc8b46", (x, y + a, 32, 4))
        rect(d, "#ffca70", (x, y + a, 32, 2))
    for a in (2,):
        rect(d, "#6c402e", (x + a, y + 3, 10, 28), 2)
        rect(d, "#ca763c", (x + a + 2, y + 5, 6, 24))
        rect(d, "#fabc62", (x + a, y + 4, 10, 6), 2)
        rect(d, "#815038", (x + a + 3, y + 12, 3, 3))


class Scene:
    def __init__(self, w):
        self.world = w
        self.art = Art(w.theme)
        self.size = (w.w * 32, w.h * 32)
        d = self.base = pg.Surface(self.size).convert()
        self.water = []
        self.plants = []
        r = Random(27)
        for (u, v), k in w.terrain.items():
            x, y = u * 32, v * 32
            edges = [
                w.terrain.get((u + i, v + j)) != k
                for i, j in ((1, 0), (0, 1), (-1, 0), (0, -1))
            ]
            if w.theme == "honey":
                pass
            elif w.theme == "classic":
                floor(d, k, x, y, r, edges)
            else:
                pixel.tile(d, w.theme, k, x, y, r, edges)
            if k in CROPS:
                self.plants.append((k, x + 16, y + 30, r.randrange(28, 35), r.random()))
                d.blit(self.art.shade(30, 11), (x + 1, y + 21))
            if k == "water":
                self.water.append((x + 9, y + 10, r.random() * 9))
                if w.theme in ("classic", "sakura") and r.random() < 0.18:
                    ellipse(d, "#1b8484", (x + 11, y + 11, 13, 11))
                    ellipse(d, "#75b843", (x + 11, y + 9, 13, 10))
                    rect(d, "#dcf46c", (x + 14, y + 10, 5, 2))
            if k == "fence" and w.theme == "classic":
                fence(d, x, y)
        for y in (11 * 32 - 3, 13 * 32 - 3) if w.theme == "classic" else ():
            rect(d, "#733e34", (160, y, 64, 6))
            rect(d, "#f6ae57", (160, y, 64, 2))
            for x in (160, 215):
                rect(d, "#753d23", (x, y - 5, 9, 12))
                rect(d, "#ffc675", (x, y - 5, 9, 6))
        if w.theme == "honey":
            honey.meadow(self)
            d = self.base
        else:
            for k, u, v, a, b in w.objects:
                x, y = u * 32 + a * 16, (v + b) * 32
                d.blit(self.art.shade(32 * a, 10 * a), (x - a * 16, y - 7 * a))
                self.art.put(d, k, x, y, 32 * a, 32 * b + (10 if b > 1 else 0))
            for x, y in w.terrain:
                if w.terrain[x, y] != "border":
                    continue
                rect(
                    d,
                    "#427e46"
                    if w.theme == "classic"
                    else pixel.PALETTE[w.theme]["border"][0],
                    (x * 32, y * 32, 32, 32),
                )
            for v in range(w.h):
                for u in range(w.w):
                    if w.terrain[u, v] == "border":
                        k = r.choice(("oak", "oak", "apple", "pine"))
                        if w.theme in ("neon", "maple") and r.random() < 0.45:
                            k = "accent"
                        self.art.put(
                            d, k, u * 32 + 16, v * 32 + 35, 52, r.randrange(50, 73)
                        )
        self.frame = d.copy()
        self.labels = pg.Surface(self.size, pg.SRCALPHA)
        self.grid = pg.Surface(self.size, pg.SRCALPHA)
        for (u, v), k in w.terrain.items():
            box = (u * 32, v * 32, 32, 32)
            if not w.walkable((u, v)):
                rect(self.grid, (62, 26, 36, 72), box)
            cx, cy = u * 32 + 16, v * 32 + 16
            rect(self.labels, "#244438", (cx - 15, cy - 7, 30, 14), 3)
            text(self.labels, f"{u},{v}", cx, cy, 9, center=True)
            rect(self.grid, (32, 48, 44, 83), box, 1)
        self.dust = [
            (r.random() * self.size[0], r.random() * self.size[1], r.random() * 6)
            for _ in range(38)
        ]

    def draw(self, t, active, grid, coords, cell):
        d = self.frame
        d.blit(self.base, (0, 0))
        for x, y, p in self.water:
            for i in range(2):
                q = sin(2 * t + p + i * 3)
                rect(
                    d,
                    "#aaefe1" if q > 0.5 else "#62d9d7",
                    (x + int(q * 4), y + i * 9, 5 + int(q * 3), 2),
                )
        for k, x, y, a, p in self.plants:
            sway = sin(2.6 * t + p + x * 0.021)
            if self.world.theme != "classic":
                self.art.put(d, k, x + round(sway) * 2, y, a, a)
            else:
                self.art.put(d, k, x + round(sway), y, a, a + (1 if sway > 0.85 else 0))
        if self.world.theme == "honey":
            honey.animate(d, t, self.dust)
        elif self.world.theme != "classic":
            pixel.effects(d, self.world.theme, t, self.dust)
        else:
            # Solar tower glints and warm dust motes
            for x, y in ((101, 188), (90, 581), (151, 581), (1072, 538)):
                if sin(t * 2 + x) > 0.48:
                    rect(d, "#fffcdc", (x - 3, y, 8, 2))
                    rect(d, "#fffcdc", (x, y - 3, 2, 8))
            for x, y, p in self.dust:
                rect(
                    d,
                    "#fff3a1",
                    (int((x + 14 * t) % d.width), int(y + 7 * sin(t + p)), 3, 2),
                )
            for i, (x, y) in enumerate(
                ((280, 350), (951, 535), (569, 190), (390, 591))
            ):
                x += int(36 * cos(0.75 * t + i))
                y += int(16 * sin(1.4 * t + i))
                a = 2 + round(1.5 * sin(15 * t + i))
                for j in (-1, 1):
                    rect(d, "#ffefc2", (x + j * a - 1, y - 2, 3, 4))
                rect(d, "#994c25", (x, y, 1, 4))
        if grid:
            d.blit(self.grid, (0, 0))
        if coords:
            d.blit(self.labels, (0, 0))
        if cell in self.world.terrain:
            rect(d, "#ffffd9", (*[a * 32 for a in cell], 32, 32), 2)
        for i, b in sorted(enumerate(self.world.bots), key=lambda e: e[1].xy[1]):
            x, y = [int(p * 32) + 16 for p in b.xy]
            d.blit(self.art.shade(36, 13), (x - 18, y + 5))
            if i == active:
                ellipse(d, "#194239", (x - 21, y + 2, 42, 21), 4)
                ellipse(d, COLORS[i], (x - 21, y + 2, 42, 21), 2)
            bob = (
                round(sin(3 * t + i))
                if b.progress == 1
                else round(2 * sin(b.progress * pi))
            )
            self.art.put(d, b.name, x, y + 13 - bob, 40, 42, b.facing > 0)
            if i == active:
                y -= (45 if self.world.theme != "classic" else 39) + bob
                polygon(d, "#193932", [(x - 8, y), (x + 8, y), (x, y + 9)])
                polygon(d, "#fff7c8", [(x - 5, y + 1), (x + 5, y + 1), (x, y + 6)])
        return d
