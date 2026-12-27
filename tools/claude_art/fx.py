"""Small effects: goal flag (2 frames), selection reticle and marker."""

from canvas import Canvas
from palette import R, dark_of

T = 32


def flag(frame):
    c = Canvas(T, T)
    # pole with a brass knob
    c.vline(11, 6, 26, R("wood", 2))
    c.vline(10, 6, 26, R("wood", 4))
    c.rect(10, 4, 11, 5, R("gold", 3))
    # pennant waving: two frames
    wave = [0, 0, 1, 1, 1, 0, 0, -1, -1] if frame == 0 else [0, 1, 1, 0, 0, -1, -1, 0, 0]
    for i, dy in enumerate(wave):
        h = 8 - i * 7 // 9
        x = 12 + i
        c.vline(x, 6 + dy, 6 + dy + h, R("red", 3))
        c.px(x, 6 + dy, R("red", 4))
        c.px(x, 6 + dy + h, R("red", 1))
    c.outline(dark_of)
    # base stone the pole stands in
    c.rect(7, 26, 14, 27, R("stone", 3))
    c.hline(7, 14, 26, R("stone", 4))
    c.hline(7, 14, 28, R("stone", 1))
    return c


def reticle():
    """Gold corner brackets kept strictly inside the 32x32 cell."""
    c = Canvas(T, T)
    for cx, cy, dx, dy in ((0, 0, 1, 1), (31, 0, -1, 1), (0, 31, 1, -1), (31, 31, -1, -1)):
        for k in range(6):
            c.px(cx + dx * k, cy, R("ink", 0))
            c.px(cx, cy + dy * k, R("ink", 0))
        for k in range(1, 5):
            col = R("gold", 4) if k < 3 else R("gold", 3)
            c.px(cx + dx * k, cy + dy, col)
            c.px(cx + dx, cy + dy * k, col)
    return c


def marker():
    """Bouncing chevron above the active robot (8x6)."""
    c = Canvas(9, 6)
    rows = ["#########", ".#gggggg#"[0:9], "..#gggg#.", "...#gg#..", "....##..."]
    rows = ["#########", "#ggggggg#", ".#ggggg#.", "..#ggg#..", "...#g#...", "....#...."]
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == "#":
                c.px(x, y, R("ink", 0))
            elif ch == "g":
                c.px(x, y, R("gold", 4) if y < 2 else R("gold", 3))
    return c


def all_fx():
    return {"flag_0": flag(0), "flag_1": flag(1), "reticle": reticle(), "marker": marker()}
