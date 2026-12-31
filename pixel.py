# Tô màu các nền cổ điển. Thay bảng màu không làm thay đổi phí vào ô.
"""Alternative in-game palettes. Map cells are rendered as 16 × 16 or 8 × 8 pixels."""

from math import sin

import pygame as pg
from pygame.draw import rect

MAPS = ["farm_01", "sakura", "neon", "maple", "honey", "sprout"]
TITLES = ["Classic", "Sakura", "Neon", "Maple", "Honeydew", "Sprout"]
# Base, highlight, shadow and edge for each material.
PALETTE = {
    "sakura": {
        "grass": "99cd94 b8df92 77b18a ffe7ec",
        "road": "fad8af ffeac5 ebb696 d89288",
        "water": "49bdd1 9ce5e8 419cbe ffe6c2",
        "stone": "c1acb5 ebd1c9 a1879a 836a8e",
        "mud": "a96962 d68567 9a5560 785463",
        "bridge": "ca5050 ff9768 983048 642846",
        "fence": "a53645 f87a56 802d43 4a2e51",
        "soil": "b46c53 e49170 955042 783747",
        "border": "5d8e77",
        "particles": "fff3ec ffa1c9 ffbbcf",
    },
    "neon": {
        "grass": "1d3553 265975 182749 50c3c7",
        "road": "42355f 79548a 392e59 f85eec",
        "water": "145593 00f4fd 193980 4afcfa",
        "stone": "293658 495984 24304c 171934",
        "mud": "743a77 f96ed7 653763 361642",
        "bridge": "405288 63f4fe 271a50 12ccf1",
        "fence": "3f315f eb62ff 892593 27133d",
        "soil": "382350 aa48a3 653879 ec56ac",
        "border": "15142e",
        "particles": "fff596 6efafa fa8aff",
    },
    "maple": {
        "grass": "d5a13e f7c052 be7939 a1452b",
        "road": "ffd27e ffe3a3 f5b45c b66434",
        "water": "388a95 83d0b1 2f697e 663e42",
        "stone": "a98565 e6b881 96714d 604744",
        "mud": "924832 e47432 723a2d 512834",
        "bridge": "b45021 f59e41 873d2b 4d2333",
        "fence": "9f4925 f7983d 693620 4d2530",
        "soil": "914123 d8672e 823221 562631",
        "border": "813c2c",
        "particles": "ffdc56 e9501a ff9d0f",
    },
}
for entry in PALETTE.values():
    for key, value in entry.items():
        entry[key] = ["#" + s for s in value.split()]


def tile(d, theme, k, x, y, r, edges):
    from world import CROPS

    p = PALETTE[theme]
    if k in CROPS:
        k = "soil"
    if k == "fence":
        tile(d, theme, "grass", x, y, r, edges)
    if k not in p:
        k = "grass"
    if k == "border":
        return
    base, hi, lo, edge = p[k]
    neon = theme == "neon"
    if k != "fence":
        rect(d, base, (x, y, 32, 32))
    if k in ("grass", "water", "road", "mud"):
        for _ in range(5):
            a = x + 4 * r.randrange(7)
            b = y + 4 * r.randrange(7)
            rect(d, r.choice([lo, hi, base]), (a, b, 8, 2 if k == "water" else 4))
        if k == "grass" and r.random() < 0.25:
            for i in range(3):
                a = x + 4 * r.randrange(1, 7)
                b = y + 4 * r.randrange(1, 7)
                rect(d, lo, (a, b + 2, 4, 6))
                rect(d, r.choice([hi, edge]), (a - 2, b, 6, 4))
        if k == "mud":
            rect(d, lo, (x + 4, y + 12, 20, 8))
            rect(d, hi, (x + 8, y + 12, 8, 4))
        if k == "water" or (k == "road" and neon):
            for on, (i, j) in zip(edges, ((1, 0), (0, 1), (-1, 0), (0, -1))):
                if on:
                    rect(
                        d,
                        edge,
                        (
                            x + 30 * (i == 1),
                            y + 30 * (j == 1),
                            2 if i else 32,
                            2 if j else 32,
                        ),
                    )
    elif k == "stone":
        rect(d, edge, (x, y, 32, 32))
        rect(d, base, (x + 2, y + 2, 30, 30))
        rect(d, hi, (x + 4, y + 2, 26, 2))
        rect(d, lo, (x + 4, y + 28, 26, 4))
        if neon:
            rect(d, "#50b9d4" if r.random() < 0.15 else hi, (x + 4, y + 6, 4, 2))
    elif k == "soil":
        for a, c in [(0, edge), (4, lo), (8, hi), (28, lo)]:
            rect(d, c, (x, y + a, 32, 4))
    elif k == "bridge":
        for a in range(0, 32, 8):
            rect(d, lo, (x + a, y, 2, 32))
            rect(d, hi, (x + a + 2, y, 2, 32))
        for a, side in [(0, 3), (26, 1)]:
            if edges[side]:
                rect(d, edge, (x, y + a, 32, 6))
                rect(d, hi, (x, y + a, 32, 2))
    elif k == "fence":
        for a in (10, 20):
            rect(d, edge, (x, y + a, 32, 8))
            rect(d, base, (x, y + a, 32, 6))
            rect(d, hi, (x, y + a, 32, 2))
        rect(d, edge, (x + 4, y + 2, 8, 30))
        rect(d, base, (x + 4, y + 2, 6, 26))
        rect(d, hi, (x + 4, y + 2, 8, 6))


def effects(d, theme, t, dust):
    colors = PALETTE[theme]["particles"]
    t = int(t * 12) / 12
    for i, (x, y, p) in enumerate(dust):
        if theme == "neon":
            a = int(x)
            b = int((y - 24 * t) % 768)
            if sin(t * 2 + p) > 0:
                rect(d, colors[i % 3], (a, b, 2, 6))
        else:
            a = int((x + 22 * t + sin(t + p) * 18) % 1280) // 2 * 2
            b = int((y + 18 * t + sin(t * 2 + p) * 6) % 768) // 2 * 2
            rect(d, colors[i % 3], (a, b, 6, 4))
            rect(d, colors[(i + 1) % 3], (a + 4, b - 2, 4, 4))


# Hand-drawn robot at 16 logical pixels.
def robot(k, flip):
    color = {"Aqua": "27b8fb", "Scout": "be82fc", "Terra": "ff993c"}[k]
    pal = {
        "K": "#211831",
        "S": "#576287",
        "W": "#fff7da",
        "B": "#b3c8de",
        "E": "#76fafa",
        "C": "#" + color,
    }
    top = {
        "Aqua": ["      KKKK      ", "    KKCCCCKK    ", "   KCWWCCCCCK   "],
        "Terra": ["                ", "  KKKKKKKKKKKK  ", "  KCCCCCCCCCCK  "],
        "Scout": ["           E    ", "          KCK   ", "           K    "],
    }[k]
    design = top + [
        "   KKKKKKKKKK   ",
        "  KWWWWWWWWBCK  ",
        " KCWKKKKKKKWBCK ",
        " KBKKKEKKEKKBCK ",
        " KSKKKEKKEKKBCK ",
        "  KBKKKKKKKBCK  ",
        "   KBBBBBBBCK   ",
        "  KKKCCCCCCKKK  ",
        " KSSKBBWWBBKSSK ",
        " KBKKEEEEEEKKBK ",
        " KSSKKKKKKKKSSK ",
        "  KK        KK  ",
    ]
    s = pg.Surface((16, 16), pg.SRCALPHA)
    for y, row in enumerate(design):
        for x, ch in enumerate(row):
            if ch != " ":
                s.set_at((x, y), pal[ch])
    return pg.transform.flip(s, flip, False)


from functools import lru_cache

INK = "201633 392341 563148 824044 a44e30 b87148 d19262 efbf85 ffe6af fff8ec 205568 238595 58c6bb 88e6db 3d5a2d 648631 99bd32 e0dc4c f83539 c82332 fe880f ffb524"
EXTRA = {
    "honey": "45242e 6d362a 914b27 a85a25 da7730 e79942 feca69 ffecaa 25462e 3e6829 739c22 98bb26 bad636 195448 329778 68bbbd 4c4545 989081 fc83a1 ffbed0 d65370 773557 62362b b34528 8f2d25",
    "sakura": "7f2247 b83c6c eb6289 fa8faa ffbdcc ffe4df 2b3942 3c6868 e63e39",
    "neon": "0f0e29 172541 203758 424475 585896 62517a 9ca8c5 00789a 00b8dc 00fbff 9452ff f329fa ff90ee 7e29ae 44257d",
    "maple": "552433 712823 992329 e02b23 ef5219 ff8e12 ffdb5d 993d12 7a391e",
}


@lru_cache(maxsize=4096)
def ink(theme, r, g, b):
    # Snap sprite colors to a small set of inks, shared by buildings and foliage.
    pal = INK + " " + EXTRA[theme]
    return min(
        (pg.Color("#" + s) for s in pal.split()),
        key=lambda c: (r - c.r) ** 2 + (g - c.g) ** 2 + (b - c.b) ** 2,
    )


def crop(k):
    rows = {
        "tomato": [
            "    gg   gg   ",
            " gg glgglg g  ",
            "  glgGGglgg   ",
            " gGrgglgGGgg  ",
            " grhrGglgrrg  ",
            " gRrrGggrhrg  ",
            " ggGGgRgrrGg  ",
            "  GggrhrGgg   ",
            "   GgrrrGG    ",
            "    GGRGG     ",
        ],
        "carrot": [
            "  g  gg   g  ",
            "  gl gl ggl  ",
            "   glglglg   ",
            "  g GggG gl  ",
            "   g GG g    ",
            "    ooooo    ",
            "    oYooR    ",
            "    oooR     ",
            "     oYo     ",
            "     ooR     ",
            "     Ro      ",
            "      o      ",
        ],
        "corn": [
            "     Y  Y    ",
            "   Y YoY     ",
            "    YYY  g   ",
            " gg  o  ggl  ",
            "  glgg Yyg   ",
            "  GglgYoYG   ",
            "   GglYYoG   ",
            " gg GgYoG gg ",
            "  glggooGgl  ",
            "   GglgggG   ",
            "    GggGG    ",
            "     GgG     ",
        ],
        "cabbage": [
            "    GGGG    ",
            "  GGgllgGG  ",
            " GgglgYlggG ",
            "GglgYlgllggG",
            "GgGgllglgGgG",
            " GlGgllgGlG ",
            " GglGggGlgG ",
            "  GglGGlgG  ",
            "   GGggGG   ",
            "     GG     ",
        ],
    }
    pal = {
        "g": "63a83c",
        "l": "aeda41",
        "G": "235635",
        "r": "ff4233",
        "R": "b22332",
        "h": "ffe9a9",
        "o": "ff751b",
        "Y": "ffdf49",
        "y": "ffaf20",
    }
    pattern = rows[k]
    s = pg.Surface((max(map(len, pattern)), len(pattern)), pg.SRCALPHA)
    for y, row in enumerate(pattern):
        for x, c in enumerate(row):
            if c != " ":
                s.set_at((x, y), "#" + pal[c])
    return pg.transform.scale_by(s, 2)
