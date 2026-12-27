"""32x32 terrain tiles: calm meadow grass, sandy paths and soil beds.

Paths and beds are 4-neighbour autotiles (bit 1 = N, 2 = E, 4 = S, 8 = W
set when that neighbour is the same terrain). Detail is kept low so that
visited cells and found routes can later be painted over the map and
still read clearly.
"""

from __future__ import annotations

from random import Random

from canvas import Canvas
from palette import R

T = 32
N, E, S, Wb = 1, 2, 4, 8

# one shared bump profile so neighbouring edge tiles meet without seams
BUMP = [0, 0, 1, 1, 0, 0, 0, 1, 2, 1, 0, 0, 1, 0, 0, 0,
        0, 1, 1, 0, 0, 2, 1, 0, 0, 0, 1, 1, 0, 0, 0, 0]


def blade(c, x, y):
    c.px(x, y, R("grass", 4))
    c.px(x, y + 1, R("grass", 2))
    c.px(x + 1, y + 1, R("grass", 2))
    c.px(x + 2, y, R("grass", 4))


def clump(c, x, y):
    """Soft lit grass clump: a few light blades over a darker root line."""
    c.hline(x, x + 4, y + 2, R("grass", 2))
    for i, h in enumerate((1, 2, 1, 2, 1)):
        for k in range(h):
            c.px(x + i, y + 1 - k, R("grass", 4))
    c.px(x + 1, y - 1, R("grass", 5))


def grass(seed, flowers=True, calm=False):
    c = Canvas(T, T)
    c.rect(0, 0, T - 1, T - 1, R("grass", 3))
    rng = Random(seed)
    if not calm:
        for _ in range(rng.choice((1, 2))):
            clump(c, rng.randrange(3, 24), rng.randrange(4, 26))
    for _ in range(2 if calm else 3):
        blade(c, rng.randrange(2, 27), rng.randrange(2, 28))
    for _ in range(2 if calm else 3):
        x, y = rng.randrange(1, 30), rng.randrange(1, 30)
        c.px(x, y, R("grass", 2))
    if flowers and not calm and rng.random() < 0.5:
        x, y = rng.randrange(5, 26), rng.randrange(5, 25)
        col = rng.choice(("cream", "pink", "gold"))
        petal = R(col, 3) if col != "gold" else R("gold", 4)
        c.px(x, y + 1, R("grass", 1))
        c.px(x - 1, y, petal)
        c.px(x + 1, y, petal)
        c.px(x, y - 1, petal)
        c.px(x, y, R("gold", 2) if col != "gold" else R("orange", 3))
    return c


def _grass_edge(c, side, depth_base, lip):
    """Grass overhanging a tile edge. side in 'nesw'."""
    for i in range(T):
        d = depth_base + BUMP[i]
        for k in range(d):
            if side == "n":
                x, y = i, k
            elif side == "s":
                x, y = i, T - 1 - k
            elif side == "w":
                x, y = k, i
            else:
                x, y = T - 1 - k, i
            c.px(x, y, R("grass", 3))
        # tuft highlight on the boundary row
        if side == "n":
            c.px(i, d - 1, R("grass", 4) if BUMP[i] else R("grass", 3))
            for j, col in enumerate(lip):
                c.px(i, d + j, col)
        elif side == "s":
            c.px(i, T - d, R("grass", 4))
            c.px(i, T - d - 1, lip[-1])
        elif side == "w":
            c.px(d, i, lip[-1])
            if BUMP[i]:
                c.px(d - 1, i, R("grass", 4))
        else:
            c.px(T - 1 - d, i, lip[-1])
            if BUMP[i]:
                c.px(T - d, i, R("grass", 2))


def _round_corner(c, corner, r, fill, lip):
    """Fill a rounded outer corner with grass."""
    for y in range(r + 1):
        for x in range(r + 1):
            if (r - x) ** 2 + (r - y) ** 2 > r * r:
                px, py = {"nw": (x, y), "ne": (T - 1 - x, y),
                          "sw": (x, T - 1 - y), "se": (T - 1 - x, T - 1 - y)}[corner]
                c.px(px, py, fill)


def _inner_corner(c, corner, r, lip):
    for y in range(r + 1):
        for x in range(r + 1):
            if x * x + y * y <= r * r:
                px, py = {"nw": (x, y), "ne": (T - 1 - x, y),
                          "sw": (x, T - 1 - y), "se": (T - 1 - x, T - 1 - y)}[corner]
                c.px(px, py, R("grass", 3))
            elif x * x + y * y <= (r + 1.6) ** 2 and corner in ("nw", "ne"):
                px, py = {"nw": (x, y), "ne": (T - 1 - x, y)}[corner]
                if c.get(px, py) != tuple(int(R("grass", 3)[i:i + 2], 16) for i in (1, 3, 5)):
                    c.px(px, py, lip)


def road(mask, seed=0, plain=False):
    c = Canvas(T, T)
    c.rect(0, 0, T - 1, T - 1, R("path", 3))
    rng = Random(100 + mask * 7 + seed)
    if not plain:
        for _ in range(5):
            x, y = rng.randrange(3, 28), rng.randrange(3, 28)
            c.px(x, y, R("path", 4))
            c.px(x + 1, y, R("path", 4))
        for _ in range(3):
            x, y = rng.randrange(3, 28), rng.randrange(3, 28)
            c.px(x, y, R("path", 2))
        if rng.random() < 0.3:
            x, y = rng.randrange(6, 24), rng.randrange(6, 24)
            c.px(x, y, R("path", 5))
            c.px(x + 1, y, R("path", 4))
            c.px(x, y + 1, R("path", 1))
            c.px(x + 1, y + 1, R("path", 2))
    lip_n = [R("path", 0), R("path", 1)]      # visible bank face under grass
    lip_side = [R("path", 2)]
    if not mask & N:
        _grass_edge(c, "n", 3, lip_n)
    if not mask & S:
        _grass_edge(c, "s", 2, lip_side)
    if not mask & Wb:
        _grass_edge(c, "w", 2, lip_side)
    if not mask & E:
        _grass_edge(c, "e", 2, lip_side)
    g = R("grass", 3)
    if not mask & N and not mask & Wb:
        _round_corner(c, "nw", 6, g, None)
    if not mask & N and not mask & E:
        _round_corner(c, "ne", 6, g, None)
    if not mask & S and not mask & Wb:
        _round_corner(c, "sw", 5, g, None)
    if not mask & S and not mask & E:
        _round_corner(c, "se", 5, g, None)
    return c


def road_inner(corner):
    c = Canvas(T, T)
    _inner_corner(c, corner, 3, R("path", 1))
    return c


# --------------------------------------------------------------- soil beds
def bed(mask):
    """Continuous planting bed. Each cell row carries one long mound running
    left-right across the whole bed; there are no dividers between plants."""
    c = Canvas(T, T)
    c.rect(0, 0, T - 1, T - 1, R("soil", 2))
    # furrow band around the cell's top/bottom (meets the next row's furrow)
    for x in range(T):
        for y in (0, 1, 2, 29, 30, 31):
            c.px(x, y, R("soil", 1))
    # the mound: lit crest, body, shaded foot
    for x in range(T):
        c.px(x, 8, R("soil", 3))
        c.px(x, 9, R("soil", 4))
        for y in range(10, 21):
            c.px(x, y, R("soil", 3))
        for y in (21, 22, 23):
            c.px(x, y, R("soil", 2))
        c.px(x, 24, R("soil", 1))
        c.px(x, 25, R("soil", 1))
    # clods and small stones along the mound, fixed so cells continue seamlessly
    for x in range(2, T, 6):
        c.px(x, 12 + (x // 6) % 3, R("soil", 4))
        c.px(x + 3, 18 - (x // 6) % 2, R("soil", 2))
        c.px(x + 1, 1, R("soil", 2))
        c.px(x + 4, 30, R("soil", 0))
    # ---- bed edges where the neighbour is not part of the bed
    if not mask & N:
        for x in range(T):
            d = 3 + BUMP[x]
            for y in range(d):
                c.px(x, y, R("grass", 3))
            if BUMP[x]:
                c.px(x, d - 1, R("grass", 4))
            c.px(x, d, R("soil", 4))
            c.px(x, d + 1, R("soil", 3))
    if not mask & S:
        for x in range(T):
            d = 2 + BUMP[(x + 7) % T]
            for y in range(T - d, T):
                c.px(x, y, R("grass", 3))
            c.px(x, T - d, R("grass", 4))
            c.px(x, T - d - 1, R("soil", 0))     # front face of the raised bed
            c.px(x, T - d - 2, R("soil", 0))
            c.px(x, T - d - 3, R("soil", 1))
    if not mask & Wb:
        for y in range(T):
            d = 2 + BUMP[(y + 3) % T]
            for x in range(d):
                c.px(x, y, R("grass", 3))
            c.px(d, y, R("soil", 4) if 6 < y < 25 else R("soil", 3))
    if not mask & E:
        for y in range(T):
            d = 2 + BUMP[(y + 11) % T]
            for x in range(T - d, T):
                c.px(x, y, R("grass", 3))
            c.px(T - 1 - d, y, R("soil", 0))
            if BUMP[(y + 11) % T]:
                c.px(T - d, y, R("grass", 2))
    g = R("grass", 3)
    if not mask & N and not mask & Wb:
        _round_corner(c, "nw", 6, g, None)
    if not mask & N and not mask & E:
        _round_corner(c, "ne", 6, g, None)
    if not mask & S and not mask & Wb:
        _round_corner(c, "sw", 6, g, None)
    if not mask & S and not mask & E:
        _round_corner(c, "se", 6, g, None)
    return c


GRASS_VARIANTS = 8
CALM_VARIANTS = 4


def all_tiles():
    out = {}
    for i in range(GRASS_VARIANTS):
        out[f"grass_{i}"] = grass(31 + i * 17, flowers=i % 3 != 0)
    for i in range(CALM_VARIANTS):
        out[f"calm_{i}"] = grass(900 + i * 13, calm=True)
    for m in range(16):
        out[f"road_{m:02d}"] = road(m)
    for i in range(3):
        out[f"road_15_{i}"] = road(15, seed=i + 1)
    for k in ("nw", "ne", "sw", "se"):
        out[f"road_in_{k}"] = road_inner(k)
    for m in range(16):
        out[f"bed_{m:02d}"] = bed(m)
    return out
