# Bộ vẽ Sprout cũ để đối chiếu đồ họa. Bản đồ F1 hiện dùng Fusion.
"""Small board for tracing by hand. All art uses a 4x integer scale."""

from math import sin
from random import Random

import pygame as pg
from pygame.draw import rect

import pixel
from scenery import text
from world import CROPS

PAINT = {
    "#": "#33283a",
    "d": "#713634",
    "r": "#c94230",
    "R": "#ff7140",
    "y": "#ffbd41",
    "w": "#fff2b3",
    "b": "#4d99d8",
    "B": "#7deaf0",
    "g": "#438535",
    "G": "#addc40",
    "m": "#c27938",
    "s": "#736174",
    "l": "#b9b3a0",
    "t": "#226065",
}
# Each building is a sixteen-pixel bitmap fitted inside a two-cell corner.
PATTERNS = {
    "barn": [
        "       ##       ",
        "      #wy#      ",
        "    ##RRRR##    ",
        "   #RRrrrrRR#   ",
        "  #Rrr####rrR#  ",
        "  #rr#dwwd#rr#  ",
        " #Rrd#dwwd#drR# ",
        " #rdrr####rrdr# ",
        "#ddrrrrrrrrrrdd#",
        " #wwwwwwwwwwww# ",
        " #wrd######drw# ",
        " #wrd#wddw#drw# ",
        " #wrd#dwwd#drw# ",
        " #wrd#dwwd#drw# ",
        " #wrd#wddw#drw# ",
        " ############## ",
    ],
    "tower": [
        "      ####      ",
        "     #wyyy#     ",
        "   ##mmmmmm##   ",
        "  #BBBBBBBBbb#  ",
        " #BBbbbbbbbbbt# ",
        " #Bbbbbwwbbbbt# ",
        " #Bbbbwwwwbbbt# ",
        " #Bbbwwwwwwbbt# ",
        " #bbbBwwwwBbbt# ",
        " #tbbbBBBBbbtt# ",
        "  #tttttttttt#  ",
        " ############## ",
        " #yymmmmmmmmmd# ",
        "  #md#    #md#  ",
        "  #md#    #md#  ",
        "  ####    ####  ",
    ],
    "charger": [
        "     ######     ",
        "    #BGGGGg#    ",
        "  ############  ",
        " #wlllllllllls# ",
        " #l##########s# ",
        " #l#ttttyytt#s# ",
        " #l#tttyyttt#s# ",
        " #l#ttyyyyyt#s# ",
        " #l#ttttyytt#s# ",
        " #l#tttyyttt#s# ",
        " #l##########s# ",
        " #wlllllllGGls# ",
        "  #ssssssssss#  ",
        " ############## ",
        " #mmmyyyyyymmm# ",
        " ############## ",
    ],
    "glass": [
        "       ##       ",
        "     ##BB##     ",
        "   ##BBwwBB##   ",
        "  #BBww##BBBB#  ",
        " #Bww##BB##BBB# ",
        "#BB##Bb##bB##BB#",
        "###BBBB##BBBB###",
        " #BwBbb##bwwBb# ",
        " #BwbBb##BwBbb# ",
        " #Bgb######bGb# ",
        " #GGg#wBBb#gGg# ",
        " #gGg#wBBb#Ggg# ",
        " #ggg#bBBb#ggg# ",
        " #mmm#bBBb#mmm# ",
        " #ddd#bbbb#ddd# ",
        " ############## ",
    ],
}


def building(k):
    s = pg.Surface((16, 16), pg.SRCALPHA)
    for y, row in enumerate(PATTERNS[k]):
        for x, c in enumerate(row):
            if c != " ":
                s.set_at((x, y), PAINT[c])
    return s


class Sprout:
    def __init__(self, w):
        self.world = w
        self.art = self
        self.goal = None
        self.size = (1280, 768)
        d = self.base = pg.Surface((320, 192))
        self.frame = pg.Surface(self.size)
        self.overlay = pg.Surface(self.size, pg.SRCALPHA)
        self.labels = pg.Surface(self.size, pg.SRCALPHA)
        rng = Random(12)
        self.images = {k: building(k) for k in PATTERNS}
        self.images.update(
            {k: pg.transform.scale_by(pixel.crop(k), 0.5) for k in CROPS}
        )
        self.images.update({b.name: pixel.robot(b.name, False) for b in w.bots})
        self.images.update({b.name + "R": pixel.robot(b.name, True) for b in w.bots})

        for (u, v), k in w.terrain.items():
            x, y = 16 * u, 16 * v
            if k == "road":
                rect(d, "#f8c577", (x, y, 16, 16))
                for i, j in ((1, 0), (0, 1), (-1, 0), (0, -1)):
                    if w.terrain.get((u + i, v + j)) != "road":
                        rect(
                            d,
                            "#e59e53",
                            (
                                x + 15 * (i == 1),
                                y + 15 * (j == 1),
                                1 if i else 16,
                                1 if j else 16,
                            ),
                        )
                for _ in range(3):
                    rect(
                        d,
                        rng.choice(("#edac60", "#ffdd91")),
                        (x + rng.randrange(2, 13), y + rng.randrange(2, 13), 2, 1),
                    )
            elif k in CROPS:
                rect(d, "#9e5434", (x, y, 16, 16))
                rect(d, "#c6773f", (x + 1, y + 1, 14, 13))
                rect(d, "#ee9b50", (x + 1, y + 1, 14, 2))
                rect(d, "#884433", (x + 3, y + 12, 10, 2))
                plant = self.images[k]
                d.blit(plant, plant.get_rect(midbottom=(x + 8, y + 13)))
            elif k in PATTERNS:
                rect(d, "#764039", (x, y, 16, 16))
            else:
                rect(d, "#94c84c" if (u + v) % 2 else "#98cb50", (x, y, 16, 16))
                if not w.empty:
                    for _ in range(2):
                        a = x + rng.randrange(1, 12)
                        b = y + rng.randrange(2, 14)
                        rect(d, "#7fb841", (a, b, 3, 1))
                        rect(d, "#c3df57", (a + 1, b - 1, 1, 1))
                    if rng.random() < 0.2:
                        a = x + rng.randrange(3, 13)
                        b = y + rng.randrange(3, 11)
                        rect(d, "#479843", (a, b, 1, 4))
                        rect(d, "#fff6bf", (a - 1, b, 3, 1))
                        rect(d, "#fff6bf", (a, b - 1, 1, 3))
                        d.set_at((a, b), "#fc9253")
            tile = (u * 64, v * 64, 64, 64)
            if not w.walkable((u, v)):
                rect(self.overlay, (64, 20, 44, 96), tile)
            rect(self.overlay, (35, 36, 29, 85), tile, 1)
            rect(self.labels, "#223935", (u * 64 + 9, v * 64 + 43, 46, 18), 3)
            text(self.labels, f"{u},{v}", u * 64 + 32, v * 64 + 52, 12, center=True)
        if not w.empty:
            for k, u, v, a, b in w.objects:
                x = u * 16
                y = v * 16
                rect(d, "#c98e52", (x + 1, y + 1, 30, 30))
                rect(d, "#f5b966", (x + 2, y + 2, 28, 28))
                d.blit(pg.transform.scale(self.images[k], (28, 28)), (x + 2, y + 2))
        self.work = d.copy()

    def put(self, d, k, x, y, width, height):
        img = pg.transform.scale_by(self.images[k], 2)
        d.blit(img, img.get_rect(midbottom=(x, y)))

    def draw(self, t, active, grid, coords, cell):
        d = self.work
        d.blit(self.base, (0, 0))
        if self.goal is not None:
            x, y = self.goal[0] * 16, self.goal[1] * 16
            rect(d, "#ffef98", (x, y, 16, 16))
            rect(d, "#873d33", (x, y, 16, 16), 1)
            rect(d, "#512835", (x + 5, y + 3, 1, 10))
            rect(d, "#dc3d34", (x + 6, y + 3, 6, 5))
            rect(d, "#ff8853", (x + 6, y + 3, 6, 1))
        for i, r in enumerate(self.world.bots):
            if self.world.empty and i != active:
                continue
            x, y = (round(q * 16) for q in r.xy)
            rect(
                d,
                "#996133" if self.world.terrain[r.pos] == "road" else "#648734",
                (x + 2, y + 13, 12, 2),
            )
            if i == active:
                rect(d, "#3c3342", (x, y, 16, 16), 1)
                for a in (0, 13):
                    for b in (0, 13):
                        rect(d, "#fff9ae", (x + a, y + b, 3, 3))
            if i == active:
                for m in range(4):
                    rect(d, "#273244", (x + 4 + m, y - 5 + m, 8 - 2 * m, 1))
                rect(d, "#ffe563", (x + 6, y - 4, 4, 1))
            d.blit(
                self.images[r.name + ("R" if r.facing > 0 else "")],
                (x, y - int(sin(t * 4 + i) > 0.5)),
            )
        s = self.frame
        pg.transform.scale(d, self.size, s)
        if grid:
            s.blit(self.overlay, (0, 0))
        if coords:
            s.blit(self.labels, (0, 0))
        if cell in self.world.terrain:
            rect(s, "#fffdea", (cell[0] * 64, cell[1] * 64, 64, 64), 3)
        return s
