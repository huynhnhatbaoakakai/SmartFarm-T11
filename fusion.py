"""Three farms sharing the same grid contract and four-direction animation."""

from random import Random
from astra_robots import draw_robot, robot_views
from math import sin
import pygame as pg
from pygame.draw import ellipse, rect
from claude_sprout import ClaudeSprout, BUILDINGS
from world import CROPS
from scenery import text
from landscapes import meadow, tile, plank, lake, bog, icon, pond_motion, PALETTES

FARMS = [("sprout", "Sprout"), ("lotus", "Hồ Sen"), ("cider", "Đồi Táo")]


class Fusion(ClaudeSprout):
    def __init__(self, w, number):
        self.number = number
        super().__init__(w)
        self.asset_source = "fusion"
        self.trace = ()
        self.route = ()
        self.views = robot_views()
        # Own the crop frames, leaving the cached original pack untouched.
        self.pack = dict(self.pack)
        self.pack["crops"] = {}
        for k, (a, b) in zip(CROPS, [(26, 23), (26, 25), (26, 27), (22, 25)]):
            pics = []
            for n in [0, 1]:
                image = pg.Surface((32, 32), pg.SRCALPHA)
                ellipse(image, "#5b3024", (5, 21, 22, 7))
                plant = icon(k, a, b)
                image.blit(plant, ((32 - a) // 2, 28 - b - n))
                pics.append(image)
            self.pack["crops"][k] = pics

    def _build_base(self):
        w = self.world
        s = self.number
        if w.empty:
            super()._build_base()
            return
        d = self.base
        meadow(d, s)
        r = Random(39)

        def road(k):
            return k in ("road", "bridge", "mud")

        for (u, v), k in w.terrain.items():
            x, y = u * 32, v * 32
            if k in ("road", "mud"):
                mask = self._mask(u, v, road)
                d.blit(tile(f"road_{mask:02d}", s), (x, y))
                for corner, i, j in [
                    ("nw", -1, -1),
                    ("ne", 1, -1),
                    ("sw", -1, 1),
                    ("se", 1, 1),
                ]:
                    if (
                        mask & (1 if j < 0 else 4)
                        and mask & (8 if i < 0 else 2)
                        and not road(self._kind(u + i, v + j))
                    ):
                        d.blit(tile("road_in_" + corner, s), (x, y))
                for _ in range(4):
                    rect(
                        d,
                        r.choice(PALETTES[s][4:]),
                        (
                            x + r.randrange(5, 24),
                            y + r.randrange(5, 26),
                            r.randrange(1, 5),
                            1,
                        ),
                    )
            elif k in CROPS:
                m = self._mask(u, v, lambda key: key in CROPS)
                d.blit(tile(f"bed_m{m:02d}", s), (x, y))
                self._crop_cells.append((k, x, y, u * 0.9 + v * 1.7))
            elif k == "grass" and r.random() < 0.13:
                d.blit(icon("flowers", 12, 11), (x + 10, y + 12))
        if s == 1:
            lake(d, w)
        if s == 2:
            bog(d, w)
        for (u, v), k in w.terrain.items():
            x, y = u * 32, v * 32
            if k == "fence" and w.terrain.get((u - 1, v)) != "fence":
                length = 1
                while w.terrain.get((u + length, v)) == "fence":
                    length += 1
                plank(d, x, y, length)
            if k in ("pine", "bush", "oak", "apple", "hive", "rock", "hay", "scare"):
                shade = "#53823c" if s == 1 else "#966038"
                ellipse(d, shade, (x + 3, y + 23, 29, 9))
                if s == 2 and k in ("bush", "oak"):
                    k = "red" if (u + v) % 3 else "gold"
                a, b = {
                    "hay": (29, 25),
                    "rock": (31, 22),
                    "bush": (31, 24),
                    "scare": (25, 31),
                    "hive": (26, 29),
                }.get(k, (32, 32))
                d.blit(icon(k, a, b), (x + (32 - a) // 2, y + 32 - b))
        for k, u, v, _, _ in w.objects:
            x, y = u * 32, v * 32
            if k == "barn" and s == 2:
                d.blit(self.pack["shadows"][k], (x, y))
                d.blit(self.pack["buildings"][k], (x, y))
                continue
            if k == "tower" and s == 1:
                d.blit(icon("barrel", 64, 64), (x, y))
                continue
            ellipse(d, "#568939" if s != 2 else "#916137", (x + 6, y + 42, 58, 21))
            ellipse(d, "#72482d", (x + 8, y + 49, 53, 11))
            for _ in range(30):
                rect(
                    d,
                    r.choice(PALETTES[s][4:]),
                    (x + r.randint(9, 51), y + r.randint(55, 61), 4, 2),
                )
            a, b = {
                "tower": (50, 60),
                "barn": (59, 61),
                "charger": (59, 58),
                "glass": (60, 60),
            }[k]
            d.blit(icon(k, a, b), (x + (64 - a) // 2, y + 62 - b))

    def _build_overlays(self):
        super()._build_overlays()
        self.labels.fill((0, 0, 0, 0))
        for (u, v), k in self.world.terrain.items():
            if k == "mud":
                rect(
                    self.overlay,
                    "#64342b",
                    (u * 64 + 4, v * 64 + 4, 20, 19),
                    border_radius=3,
                )
                text(
                    self.overlay,
                    "3",
                    u * 64 + 14,
                    v * 64 + 13,
                    14,
                    "#ffdc8a",
                    True,
                    True,
                )
        for u, v in self.world.terrain:
            x, y = u * 64 + 32, v * 64 + 53
            rect(
                self.labels, (26, 45, 44, 223), (x - 20, y - 9, 40, 18), border_radius=3
            )
            text(self.labels, f"{u},{v}", x, y, 12, center=True)

    def paint_actor(self, d, r, i, t, x, y):
        # The original Astra details are rendered at 64 px per tile after the base pass.
        pass

    def paint_foreground(self, s, shown, t):
        for i, r in sorted(shown, key=lambda item: item[1].xy[1]):
            draw_robot(s, r, self._dirs[i], i, t, self.ambient)

    def environment(self, d, t):
        for u, v in self.trace:
            pg.draw.circle(d, "#2a8294", (u * 32 + 16, v * 32 + 16), 3)
        if len(self.route) > 1:
            points = [(u * 32 + 16, v * 32 + 16) for u, v in self.route]
            pg.draw.lines(d, "#92432e", False, points, 4)
            pg.draw.lines(d, "#fff2aa", False, points, 2)
        if not self.ambient or self.world.empty:
            return
        if self.number == 1:
            pond_motion(d, t)
        if self.number == 2:
            for i in range(12):
                a, b = (i * 73 + int(t * 6 + 4 * sin(i + t))) % 640, (
                    i * 59 + int(t * 8)
                ) % 384
                if self.world.terrain[a // 32, b // 32] != "grass":
                    continue
                rect(d, "#c45527", (a, b, 4, 2))
                rect(d, "#ffcf43", (a + 1, b - 1, 3, 2))

    def put(self, d, k, x, y, width, height):
        if k in ("Aqua", "Terra", "Scout"):
            img = pg.transform.smoothscale(self.views[k, "down"], (width, height))
            d.blit(img, img.get_rect(midbottom=(x, y)))
            return
        key = "flowers" if k == "cabbage" else k
        d.blit(icon(key, width, height), (x - width // 2, y - height))
