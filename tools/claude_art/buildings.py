"""Four 64x64 buildings (2x2 cells at 32 px) in frontal 2.5D.

Projection: the front face is seen straight on, depth recedes straight
up the screen, so roofs show their top planes. Sun from the upper left:
planes facing left/up are lit, planes facing right are shaded, cast
shadows fall to the lower right (stored as a separate shadow mask).
"""

from __future__ import annotations

import numpy as np

from canvas import Canvas
from palette import R, dark_of

W = H = 64


def sweep(c: Canvas, a, b, depth, dx=0):
    """Mask of segment a-b swept `depth` px up the screen (a roof plane)."""
    (x0, y0), (x1, y1) = a, b
    return c.poly_mask([(x0, y0), (x1, y1), (x1 + dx, y1 - depth), (x0 + dx, y0 - depth)])


def tuft(c, x, y, flip=False):
    """Three-blade grass tuft hugging a wall base."""
    s = -1 if flip else 1
    c.px(x, y, R("grass", 2))
    c.px(x + s, y, R("grass", 3))
    c.px(x, y - 1, R("grass", 3))
    c.px(x + s, y - 1, R("grass", 4))
    c.px(x - s, y - 2, R("grass", 4))
    c.px(x + 2 * s, y - 1, R("grass", 3))


def flower(c, x, y, col="pink"):
    c.px(x, y + 1, R("leaf", 3))
    c.px(x, y, R(col, 2))
    c.px(x - 1, y, R(col, 1))
    c.px(x + 1, y, R(col, 1))
    c.px(x, y - 1, R(col, 3) if col != "gold" else R("gold", 4))


def stones(c, x0, x1, y):
    """Row of foundation stones: irregular widths, lit tops."""
    x = x0
    k = 0
    widths = [4, 3, 5, 3, 4, 4, 3, 5]
    while x <= x1:
        w = widths[k % len(widths)]
        e = min(x + w - 1, x1)
        c.rect(x, y, e, y + 2, R("stone", 2))
        c.hline(x, e, y, R("stone", 3))
        c.px(x, y, R("stone", 4))
        c.hline(x, e, y + 2, R("stone", 1))
        if e < x1:
            c.vline(e, y, y + 2, R("stone", 1))
        x = e + 1
        k += 1


def finish(c: Canvas):
    c.outline(dark_of)
    return c


def shadow_of(c: Canvas, dx, dy, extra=None):
    """Cast shadow: silhouette slid down-right, plus an optional ground blob."""
    s = Canvas(W + 16, H + 12)
    alpha = c.alpha_mask()
    ys, xs = np.nonzero(alpha)
    base = ys.max()
    for x, y in zip(xs, ys):
        # pixels high above the ground throw their shadow further away
        h = (base - y) / max(1, base - ys.min())
        ox, oy = round(dx * h) + 1, round(dy * h) + 1
        for k in range(0, 2):
            s.px(x + ox + k, y + oy + k, (0, 0, 0))
    # contact band: the ground right under the wall line is always darker
    bottom = {}
    for x, y in zip(xs, ys):
        bottom[x] = max(bottom.get(x, 0), y)
    for x, y in bottom.items():
        if y >= base - 3:
            s.px(x, y + 1, (0, 0, 0))
            s.px(x + 1, y + 2, (0, 0, 0))
    if extra:
        extra(s)
    return s


# ====================================================================== barn
ROOF = "slate"


def barn():
    c = Canvas(W, H)
    L, Rt = 8, 55          # facade columns
    EAVE, KNEE, APEX = 41, 30, 22
    BASE = 57
    D = 17                 # roof depth on screen

    # -------- roof planes (behind the facade)
    lo_l = sweep(c, (L - 1, EAVE + 1), (L + 4, KNEE), D)
    up_l = sweep(c, (L + 4, KNEE), (31, APEX), D)
    up_r = sweep(c, (32, APEX), (Rt - 4, KNEE), D)
    lo_r = sweep(c, (Rt - 4, KNEE), (Rt + 1, EAVE + 1), D)
    c.paint(lo_l, R(ROOF, 3))
    c.paint(up_l, R(ROOF, 4))
    c.paint(up_r, R(ROOF, 2))
    c.paint(lo_r, R(ROOF, 1))

    # shingle courses run parallel to the ridge (vertical on screen);
    # each tile is 3 px wide, rows staggered every 4 px
    def shingles(mask, line_c, hi_c, x0, x1, step=3, outer_left=True):
        ys, xs = np.nonzero(mask)
        for x, y in zip(xs, ys):
            col = (x - x0) % step
            row = (y + (2 if ((x - x0) // step) % 2 else 0)) % 4
            edge = col == (0 if outer_left else step - 1)
            if edge:
                c.px(x, y, line_c)
            elif row == 0:
                c.px(x, y, line_c)
            elif row == 1 and col == (1 if outer_left else step - 2):
                c.px(x, y, hi_c)

    shingles(up_l, R(ROOF, 3), R(ROOF, 5), 13, 31, outer_left=True)
    shingles(up_r, R(ROOF, 1), R(ROOF, 3), 32, 51, outer_left=False)
    shingles(lo_l, R(ROOF, 2), R(ROOF, 4), 7, 13, step=2, outer_left=True)
    shingles(lo_r, R(ROOF, 0), R(ROOF, 2), 51, 57, step=2, outer_left=False)

    # ridge cap
    for y in range(APEX - D, APEX + 1):
        c.px(31, y, R(ROOF, 5))
        c.px(32, y, R(ROOF, 3))
    # knee creases
    for y in range(KNEE - D, KNEE + 1):
        c.px(L + 4, y, R(ROOF, 2))
        c.px(Rt - 4, y, R(ROOF, 0))

    # cupola with vent and weathervane on the ridge
    cx = 29
    c.rect(cx, 9, cx + 5, 14, R("cream", 2))
    c.rect(cx + 3, 9, cx + 5, 14, R("cream", 1))
    for y in (10, 12):
        c.hline(cx + 1, cx + 4, y, R("wood", 1))
    c.poly([(cx - 1, 9), (cx + 2, 5), (cx + 3, 5), (cx + 6, 9)], R("red", 2))
    c.poly([(cx + 3, 5), (cx + 6, 9), (cx + 3, 9)], R("red", 1))
    c.hline(cx - 1, cx + 6, 9, R("red", 0))
    # weathervane: pole, arrow and a tiny gold rooster
    c.vline(cx + 2, 1, 4, R("metal", 1))
    c.hline(cx - 1, cx + 5, 3, R("metal", 2))
    c.px(cx + 5, 2, R("metal", 2))
    c.px(cx + 5, 4, R("metal", 2))
    c.px(cx - 1, 2, R("metal", 1))
    c.rect(cx + 2, 0, cx + 3, 1, R("gold", 3))
    c.px(cx + 1, 0, R("gold", 2))

    # -------- facade (gambrel gable)
    gable = [(L, BASE), (L, EAVE), (L + 5, KNEE), (31, APEX), (32, APEX),
             (Rt - 5, KNEE), (Rt, EAVE), (Rt, BASE)]
    fm = c.poly_mask(gable)
    c.paint(fm, R("red", 3))
    ys, xs = np.nonzero(fm)
    for x, y in zip(xs, ys):
        if (x - L) % 3 == 2:
            c.px(x, y, R("red", 2))
    # shade the right third of the gable a step (morning light)
    for x, y in zip(xs, ys):
        if x >= 46 and c.get(x, y) == tuple(int(R("red", 3)[i:i + 2], 16) for i in (1, 3, 5)):
            pass

    # cream bargeboards following the gambrel, with a darker underside
    trim = [((L - 1, EAVE + 1), (L + 4, KNEE)), ((L + 4, KNEE), (31, APEX - 1))]
    for (a, b) in trim:
        c.line(a[0], a[1], b[0], b[1], R("cream", 3))
        c.line(a[0] + 1, a[1], b[0] + 1, b[1] + 1, R("cream", 2))
        c.line(a[0] + 1, a[1] + 1, b[0] + 1, b[1] + 2, R("red", 1))
    trim_r = [((32, APEX - 1), (Rt - 4, KNEE)), ((Rt - 4, KNEE), (Rt + 1, EAVE + 1))]
    for (a, b) in trim_r:
        c.line(a[0], a[1], b[0], b[1], R("cream", 2))
        c.line(a[0] - 1, a[1] + 1, b[0] - 1, b[1], R("cream", 1))
        c.line(a[0] - 1, a[1] + 2, b[0] - 1, b[1] + 1, R("red", 1))
    c.px(31, APEX - 1, R("cream", 3))
    c.px(32, APEX - 1, R("cream", 3))

    # corner boards + eave beam (timber framing)
    c.rect(L, EAVE, L + 1, BASE, R("cream", 2))
    c.vline(L, EAVE, BASE, R("cream", 3))
    c.rect(Rt - 1, EAVE, Rt, BASE, R("cream", 1))
    c.rect(L, EAVE, Rt, EAVE + 1, R("cream", 2))
    c.hline(L, Rt, EAVE, R("cream", 3))
    c.hline(L + 2, Rt - 2, EAVE + 2, R("red", 1))

    # hayloft: open door with hay, hoist beam above
    hx0, hx1, hy0, hy1 = 27, 36, 29, 38
    c.rect(hx0, hy0, hx1, hy1, R("cream", 2))
    c.rect(hx0 + 1, hy0 + 1, hx1 - 1, hy1, R("wood", 0))
    c.rect(hx0 + 1, hy0 + 5, hx1 - 1, hy1, R("gold", 2))
    c.hline(hx0 + 1, hx1 - 1, hy0 + 5, R("gold", 3))
    for x in range(hx0 + 2, hx1 - 1, 2):
        c.px(x, hy0 + 4, R("gold", 3))
        c.px(x + 1, hy0 + 7, R("gold", 1))
    c.vline(hx0, hy0, hy1, R("cream", 3))
    c.hline(hx0, hx1, hy1, R("cream", 1))
    c.rect(30, 25, 33, 26, R("wood", 2))
    c.hline(30, 33, 25, R("wood", 4))
    c.vline(32, 27, 28, R("ink", 1))

    # big double sliding doors with X braces
    dx0, dx1, dy0 = 20, 43, 45
    c.hline(dx0 - 2, dx1 + 2, dy0 - 1, R("ink", 1))
    c.rect(dx0, dy0, dx1, BASE, R("cream", 2))
    for lx0, lx1 in ((dx0 + 1, 31), (32, dx1 - 1)):
        c.rect(lx0, dy0 + 1, lx1, BASE, R("red", 3) if lx0 < 32 else R("red", 2))
        c.rect(lx0 + 1, dy0 + 2, lx1 - 1, BASE - 1, R("red", 2) if lx0 < 32 else R("red", 1))
        w, h = lx1 - lx0 - 2, BASE - dy0 - 3
        for i in range(w + 1):
            y = dy0 + 2 + round(i * h / w)
            y2 = BASE - 1 - round(i * h / w)
            c.px(lx0 + 1 + i, y, R("cream", 2))
            c.px(lx0 + 1 + i, y2, R("cream", 2))
        c.hline(lx0 + 1, lx1 - 1, dy0 + 2 + h // 2, R("cream", 2))
    c.vline(dx0, dy0, BASE, R("cream", 3))
    c.vline(31, dy0 + 1, BASE, R("ink", 1))
    c.vline(32, dy0 + 1, BASE, R("red", 1))
    c.px(30, 51, R("metal", 3))
    c.px(33, 51, R("metal", 2))
    c.hline(dx0, dx1, dy0, R("cream", 3))

    # windows with flower boxes
    for wx in (11, 46):
        c.rect(wx, 45, wx + 6, 51, R("cream", 2))
        c.rect(wx + 1, 46, wx + 5, 50, R("water", 3))
        c.vline(wx + 3, 46, 50, R("cream", 2))
        c.hline(wx + 1, wx + 5, 48, R("cream", 2))
        c.px(wx + 1, 46, R("water", 5))
        c.px(wx + 2, 46, R("water", 4))
        c.px(wx + 1, 47, R("water", 4))
        c.px(wx + 5, 50, R("water", 2))
        c.rect(wx - 1, 52, wx + 7, 53, R("wood", 2))
        c.hline(wx - 1, wx + 7, 52, R("wood", 4))
        for i, col in enumerate(("pink", "gold", "pink")):
            fx = wx + 1 + 2 * i
            c.px(fx, 51, R(col, 2))
            c.px(fx + 1, 51, R("leaf", 3))
    # warm lanterns beside the doors
    for lx in (18, 45):
        c.px(lx, 44, R("ink", 1))
        c.rect(lx, 45, lx, 46, R("lamp", 2))
        c.px(lx, 45, R("lamp", 3))

    # stone foundation, slightly wider than the wall
    stones(c, L - 1, Rt + 1, BASE + 1)

    finish(c)

    # ground life after the outline so tufts sit in front of the stones
    tuft(c, L - 2, BASE + 3)
    tuft(c, 15, BASE + 4, flip=True)
    tuft(c, 47, BASE + 4)
    tuft(c, Rt + 3, BASE + 3, flip=True)
    # small hay bale by the right corner
    c.rect(56, 52, 61, 57, R("gold", 2))
    c.hline(56, 61, 52, R("gold", 4))
    c.vline(56, 52, 57, R("gold", 3))
    c.hline(56, 61, 54, R("gold", 1))
    c.vline(59, 53, 57, R("gold", 1))
    c.hline(56, 61, 57, R("gold", 0))
    c.vline(62, 52, 57, R("ink", 0))
    c.hline(56, 61, 58, R("ink", 0))
    c.hline(56, 61, 51, R("gold", 0))
    flower(c, 5, 57, "gold")
    flower(c, 4, 54, "pink")
    return c




# ================================================================ water tower
def tower():
    c = Canvas(W, H)
    cx, rx, ry = 31.5, 17, 5
    TOP, BOT = 14, 33          # ellipse centres of tank top / bottom
    BASE = 57

    def arc(y0, nx):           # lower arc of an ellipse row centred at y0
        return y0 + ry * (1 - nx * nx) ** 0.5

    def body_col(nx):
        if nx < -0.62:
            return R("water", 4)
        if nx < -0.42:
            return R("water", 5)
        if nx < 0.22:
            return R("water", 3)
        if nx < 0.66:
            return R("water", 2)
        return R("water", 1)

    # --- legs behind the deck (back pair, further away so their feet sit higher)
    for x in (20, 42):
        c.rect(x, 36, x + 1, 49, R("wood", 1))
        c.vline(x, 36, 49, R("wood", 2))
    c.rect(19, 49, 22, 50, R("stone", 2))
    c.rect(41, 49, 44, 50, R("stone", 1))

    # --- tank body
    for x in range(15, 49):
        nx = (x + 0.5 - cx) / rx
        if abs(nx) > 1:
            continue
        y_top = round(TOP - ry * (1 - nx * nx) ** 0.5)
        y_bot = round(arc(BOT, nx))
        c.vline(x, y_top, y_bot, body_col(nx))
    # tank floor rim (darker band following the lower arc)
    for x in range(15, 49):
        nx = (x + 0.5 - cx) / rx
        if abs(nx) <= 1:
            y = round(arc(BOT, nx))
            c.px(x, y, R("water", 1) if nx < 0.6 else R("water", 0))
    # hoops with rivets following the cylinder curvature
    for y0 in (20, 28):
        for x in range(15, 49):
            nx = (x + 0.5 - cx) / rx
            if abs(nx) > 1:
                continue
            y = round(arc(y0, nx))
            col = R("metal", 4) if nx < -0.4 else R("metal", 3) if nx < 0.2 else R("metal", 2) if nx < 0.65 else R("metal", 1)
            c.px(x, y, col)
            c.px(x, y + 1, R("metal", 1) if nx < 0.65 else R("metal", 0))
            if (x - 15) % 5 == 2 and abs(nx) < 0.85:
                c.px(x, y, R("metal", 4) if nx < 0.3 else R("metal", 3))
    # water drop emblem (pointed top, round belly, lit on the left)
    shape = ["..#..", "..#..", ".###.", "#####", "#####", "#####", ".###."]
    for j, row in enumerate(shape):
        for i, ch in enumerate(row):
            if ch == "#":
                c.px(29 + i, 20 + j, R("aqua", 5))
    for x, y in ((30, 23), (30, 24), (29, 24)):
        c.px(x, y, R("white", 3))
    for x, y in ((33, 24), (33, 25), (32, 26), (33, 23)):
        c.px(x, y, R("aqua", 4))

    # --- conical roof with metal rim
    rim = c.ellipse_mask(cx, TOP, rx + 1, ry + 0.6)
    c.paint(rim, R("metal", 2))
    cone_l = c.poly_mask([(14, TOP), (31, 3), (31, TOP + 3)])
    cone_r = c.poly_mask([(32, 3), (49, TOP), (32, TOP + 3)])
    lid = c.ellipse_mask(cx, TOP, rx, ry - 0.4)
    c.paint(lid & ~cone_l & ~cone_r, R("slate", 2))
    c.paint(cone_l, R("slate", 4))
    c.paint(cone_r, R("slate", 2))
    ys, xs = np.nonzero(cone_l | cone_r)
    for x, y in zip(xs, ys):
        if (x + 2 * y) % 6 == 0:
            c.px(x, y, R("slate", 3) if x < 32 else R("slate", 1))
    # front lip of the roof (lower half of the rim ellipse)
    for x in range(14, 50):
        nx = (x + 0.5 - cx) / (rx + 1)
        if abs(nx) <= 1:
            y = round(TOP + (ry + 0.4) * (1 - nx * nx) ** 0.5)
            c.px(x, y, R("metal", 4) if nx < -0.3 else R("metal", 3) if nx < 0.4 else R("metal", 1))
            c.px(x, y - 1, R("metal", 3) if nx < 0.2 else R("metal", 2))
    c.rect(30, 1, 33, 3, R("metal", 2))
    c.px(30, 1, R("metal", 4))
    c.px(31, 0, R("gold", 3))
    c.px(32, 0, R("gold", 2))
    # roof hatch
    c.rect(21, 9, 24, 11, R("slate", 1))
    c.hline(21, 24, 9, R("slate", 5))

    # --- wooden deck ring under the tank
    deck = c.ellipse_mask(cx, 37, rx + 4, 2.2)
    c.paint(deck, R("wood", 4))
    ys, xs = np.nonzero(deck)
    for x, y in zip(xs, ys):
        if (x - 11) % 4 == 0:
            c.px(x, y, R("wood", 3))
        if x > 42:
            c.px(x, y, R("wood", 3) if (x - 11) % 4 else R("wood", 2))
    c.rect(11, 38, 52, 39, R("wood", 2))
    c.hline(11, 52, 38, R("wood", 3))
    for x in range(12, 52, 6):
        c.px(x, 38, R("wood", 5))
    # railing posts
    for x in (12, 51):
        c.rect(x, 32, x, 38, R("wood", 3))
        c.px(x, 32, R("wood", 5))
    c.hline(12, 51, 33, R("wood", 3)) if False else None

    # --- front legs, braces, footings
    for x, lit in ((15, True), (46, False)):
        c.rect(x, 39, x + 2, BASE, R("wood", 3) if lit else R("wood", 2))
        c.vline(x, 39, BASE, R("wood", 4) if lit else R("wood", 3))
        c.vline(x + 2, 39, BASE, R("wood", 2) if lit else R("wood", 1))
        c.rect(x - 1, BASE - 1, x + 3, BASE + 1, R("stone", 2))
        c.hline(x - 1, x + 3, BASE - 1, R("stone", 4))
        c.hline(x - 1, x + 3, BASE + 1, R("stone", 1))
    c.line(18, 41, 45, 54, R("wood", 2))
    c.line(18, 42, 45, 55, R("wood", 3))
    c.line(18, 54, 45, 41, R("wood", 2))
    c.line(18, 55, 45, 42, R("wood", 3))
    c.rect(18, 47, 45, 48, R("wood", 3))
    c.hline(18, 45, 47, R("wood", 4))
    for x in (18, 45):
        c.px(x, 47, R("metal", 3))

    # --- pipe from the tank floor down to a spigot, with a red valve wheel
    c.rect(40, 37, 41, 53, R("metal", 2))
    c.vline(40, 37, 53, R("metal", 4))
    c.rect(40, 52, 53, 53, R("metal", 2))
    c.hline(41, 53, 52, R("metal", 4))
    c.rect(52, 52, 53, 56, R("metal", 2))
    c.vline(52, 53, 56, R("metal", 3))
    c.hline(51, 54, 56, R("metal", 1))
    for x, y in ((39, 44), (40, 43), (41, 43), (42, 44), (42, 45), (41, 46), (40, 46), (39, 45)):
        c.px(x, y, R("red", 3))
    c.px(40, 44, R("red", 4))
    c.px(41, 45, R("red", 1))
    for y in (40, 50):
        c.hline(39, 42, y, R("metal", 1))

    # --- ladder in front (rails + rungs)
    for x in (23, 28):
        c.vline(x, 33, BASE, R("wood", 4) if x == 23 else R("wood", 3))
        c.vline(x + 1, 33, BASE, R("wood", 2))
    for y in range(35, BASE, 3):
        c.hline(24, 27, y, R("wood", 5))
        c.hline(24, 27, y + 1, R("wood", 2))

    finish(c)

    # ground details after the outline
    puddle = c.ellipse_mask(53, 59, 4, 1.4)
    c.paint(puddle, R("water", 3))
    c.px(51, 58, R("water", 5))
    c.px(52, 59, R("water", 4))
    c.px(53, 57, R("aqua", 5))
    tuft(c, 12, BASE + 2)
    tuft(c, 21, BASE + 2, flip=True)
    tuft(c, 44, BASE + 2)
    tuft(c, 58, 56)
    flower(c, 8, 56, "pink")
    flower(c, 33, 58, "gold")
    return c


# ============================================================ solar charger
def charger():
    c = Canvas(W, H)
    BASE = 57

    # back posts (higher feet = further away)
    for x in (12, 50):
        c.rect(x, 30, x + 1, 46, R("wood", 1))
        c.vline(x, 30, 46, R("wood", 2))
    c.hline(12, 51, 34, R("wood", 1))

    # battery cabinet (right)
    bx0, bx1 = 42, 50
    c.rect(bx0, 39, bx1, BASE, R("metal", 2))
    c.rect(bx0, 39, bx1, 40, R("metal", 4))
    c.vline(bx0, 39, BASE, R("metal", 3))
    c.vline(bx1, 41, BASE, R("metal", 1))
    for i in range(4):
        y = 52 - i * 3
        c.rect(bx0 + 2, y, bx1 - 3, y + 1, R("leaf", 4) if i < 3 else R("metal", 1))
    c.rect(bx0 + 3, 41, bx1 - 4, 41, R("metal", 1))
    c.px(bx1 - 2, 42, R("screen", 3))
    for y in (55, 56):
        c.hline(bx0 + 2, bx1 - 2, y, R("metal", 1))

    # charging kiosk (centre)
    kx0, kx1 = 24, 37
    c.rect(kx0, 36, kx1, BASE - 1, R("white", 2))
    c.rect(kx0 + 1, 34, kx1 - 1, 35, R("white", 2))
    c.hline(kx0 + 2, kx1 - 2, 33, R("white", 3))
    c.vline(kx0, 36, BASE - 1, R("white", 3))
    c.vline(kx0 + 1, 34, BASE - 1, R("white", 3))
    c.rect(kx1 - 1, 36, kx1, BASE - 1, R("white", 1))
    c.rect(kx0, BASE - 2, kx1, BASE, R("metal", 1))
    c.hline(kx0, kx1, BASE - 2, R("metal", 2))
    # screen with bolt
    c.rect(kx0 + 3, 37, kx1 - 3, 43, R("screen", 0))
    c.rect(kx0 + 4, 38, kx1 - 4, 42, R("screen", 1))
    bolt = [(31, 38), (32, 38), (30, 39), (31, 39), (29, 40), (30, 40), (31, 40), (32, 40),
            (31, 41), (32, 41), (30, 42), (31, 42)]
    for x, y in bolt:
        c.px(x, y, R("gold", 3))
    c.px(31, 38, R("gold", 4))
    c.px(kx0 + 4, 38, R("screen", 3))
    # status leds + button
    c.px(kx0 + 3, 45, R("screen", 3))
    c.px(kx0 + 5, 45, R("screen", 3))
    c.px(kx0 + 7, 45, R("gold", 3))
    c.rect(kx1 - 5, 45, kx1 - 3, 46, R("aqua", 3))
    c.px(kx1 - 5, 45, R("aqua", 5))
    # plug holster on the kiosk side + neat cable loop
    c.rect(kx0 - 2, 44, kx0 - 1, 47, R("metal", 1))
    c.px(kx0 - 2, 44, R("metal", 3))
    c.rect(kx0 - 3, 47, kx0 - 2, 48, R("gold", 3))
    c.vline(kx0 - 3, 49, 51, R("ink", 2))
    c.hline(kx0 - 3, kx0 - 1, 52, R("ink", 2))
    # vents
    for y in (49, 51, 53):
        c.hline(kx0 + 3, kx1 - 3, y, R("white", 1))

    # conduit from roof down the right post to the cabinet
    c.vline(52, 33, 39, R("ink", 1))
    c.hline(49, 52, 39, R("ink", 1))

    # ---------- canopy: solar roof tilted toward the sun
    X0, X1, Y0, Y1 = 5, 58, 4, 27
    c.rect(X0, Y0, X1, Y1, R("metal", 3))
    c.hline(X0, X1, Y0, R("metal", 4))
    c.vline(X0, Y0, Y1, R("metal", 4))
    c.vline(X1, Y0, Y1, R("metal", 1))
    mods = []
    cols, rows = 4, 2
    mw = (X1 - X0 - 1 - (cols - 1)) // cols    # module width
    mh = (Y1 - Y0 - 1 - (rows - 1)) // rows
    for j in range(rows):
        for i in range(cols):
            x0 = X0 + 1 + i * (mw + 1)
            y0 = Y0 + 1 + j * (mh + 1)
            mods.append((x0, y0, x0 + mw - 1, y0 + mh - 1))
    for (x0, y0, x1, y1) in mods:
        c.rect(x0, y0, x1, y1, R("panel", 2))
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                if (x - x0) % 4 == 3 or (y - y0) % 4 == 3:
                    c.px(x, y, R("panel", 1))
        c.hline(x0, x1, y0, R("panel", 3))
        c.vline(x0, y0, y1, R("panel", 3))
    # sky reflection: two crisp diagonal glints across the upper-left modules
    for k in range(18):
        for off, col in ((0, R("panel", 5)), (1, R("panel", 4)), (6, R("panel", 4))):
            x, y = X0 + 3 + k + off, Y0 + 18 - k
            if X0 < x < X1 and Y0 < y < Y1 and c.get(x, y) != tuple(int(R("metal", 3)[i:i + 2], 16) for i in (1, 3, 5)):
                c.px(x, y, col)
    # fascia board (front edge thickness of the tilted roof)
    c.rect(X0 - 1, Y1 + 1, X1 + 1, Y1 + 3, R("wood", 3))
    c.hline(X0 - 1, X1 + 1, Y1 + 1, R("wood", 5))
    c.hline(X0 - 1, X1 + 1, Y1 + 3, R("wood", 1))
    for x in range(X0 + 2, X1, 7):
        c.px(x, Y1 + 2, R("metal", 3))

    # front posts + knee braces
    for x, lit in ((7, True), (54, False)):
        c.rect(x, Y1 + 4, x + 2, BASE, R("wood", 3) if lit else R("wood", 2))
        c.vline(x, Y1 + 4, BASE, R("wood", 4) if lit else R("wood", 3))
        c.vline(x + 2, Y1 + 4, BASE, R("wood", 2) if lit else R("wood", 1))
        c.rect(x - 1, BASE - 1, x + 3, BASE + 1, R("stone", 2))
        c.hline(x - 1, x + 3, BASE - 1, R("stone", 4))
        c.hline(x - 1, x + 3, BASE + 1, R("stone", 1))
    c.line(10, 36, 14, Y1 + 4, R("wood", 3))
    c.line(10, 37, 15, Y1 + 4, R("wood", 2))
    c.line(53, 36, 49, Y1 + 4, R("wood", 2))
    c.line(53, 37, 48, Y1 + 4, R("wood", 1))

    finish(c)

    # stepping stones toward the kiosk + tufts
    for x, y in ((27, 59), (33, 60)):
        c.rect(x, y, x + 3, y + 1, R("stone", 3))
        c.hline(x, x + 3, y, R("stone", 4))
        c.hline(x, x + 3, y + 2, R("stone", 1))
    tuft(c, 5, BASE + 3)
    tuft(c, 19, BASE + 1, flip=True)
    tuft(c, 41, BASE + 2)
    tuft(c, 59, BASE + 3, flip=True)
    flower(c, 15, 56, "gold")
    flower(c, 2, 55, "pink")
    return c


# ============================================================== greenhouse
def glass():
    c = Canvas(W, H)
    L, Rt = 8, 55
    cx, rx, ry = 31.5, 24, 15
    WALL, BASE, D = 44, 57, 19

    def top(x):                       # front arch top row at column x
        nx = (x + 0.5 - cx) / rx
        if abs(nx) > 1:
            return None
        return WALL - ry * (1 - nx * nx) ** 0.5

    # ---------- interior seen through the barrel roof (already glass-tinted)
    inner = Canvas(W, H)
    for bed_x in (17, 39):
        for y in range(WALL - D - 2, WALL + 1):
            for x in range(bed_x, bed_x + 8):
                inner.px(x, y, R("leaf", 1))
        for y in range(WALL - D, WALL, 3):
            for x in range(bed_x + (y % 2), bed_x + 8, 3):
                inner.px(x, y, R("leaf", 2))
                inner.px(x + 1, y, R("leaf", 3))
                inner.px(x, y - 1, R("leaf", 4))
            fx = bed_x + 2 + (y * 3) % 4
            inner.px(fx, y, R("pink", 2) if bed_x < 30 else R("gold", 3))
    # roof glass
    for x in range(L, Rt + 1):
        t = top(x)
        if t is None:
            continue
        nx = (x + 0.5 - cx) / rx
        base_col = R("glass", 3) if nx < -0.45 else R("glass", 2) if nx < 0.35 else R("glass", 1)
        for y in range(round(t) - D, round(t) + 1):
            under = inner.get(x, y)
            if under is not None and -0.75 < nx < 0.75:
                c.px(x, y, tuple(int(v) for v in inner.a[y, x]))
            else:
                c.px(x, y, base_col)
    # longitudinal purlins (vertical on screen)
    for nx in (-0.82, -0.5, -0.18, 0.18, 0.5, 0.82):
        x = round(cx + nx * rx - 0.5)
        t = top(x)
        col = R("frame", 2) if nx < -0.3 else R("frame", 1) if nx < 0.4 else R("frame", 0)
        c.vline(x, round(t) - D, round(t), col)
    # arched ribs every few px of depth
    for k, d in enumerate((D, 3 * D // 4, D // 2, D // 4)):
        for x in range(L, Rt + 1):
            t = top(x)
            if t is None:
                continue
            nx = (x + 0.5 - cx) / rx
            col = R("frame", 3) if nx < -0.3 else R("frame", 1) if nx < 0.4 else R("frame", 0)
            c.px(x, round(t) - d, col)
    # reflection glints on the lit shoulder
    for k in range(7):
        c.px(15 + k, 22 - k, R("glass", 4))
        c.px(16 + k, 22 - k, R("glass", 4))
        c.px(19 + k, 24 - k, R("glass", 4))
    # ridge beam
    c.vline(31, WALL - ry - D, WALL - ry, R("frame", 3))
    c.vline(32, WALL - ry - D, WALL - ry, R("frame", 1))

    # ---------- front facade: arch of glass with mullions over a wooden knee wall
    face = np.zeros((H, W), bool)
    for x in range(L, Rt + 1):
        t = top(x)
        if t is not None:
            face[round(t):BASE + 1, x] = True
    # interior through the front glass: shelves with potted plants
    c.paint(face, R("glass", 2))
    for x in range(L, Rt + 1):
        for y in range(WALL - 6, WALL + 8):
            if face[y, x]:
                c.px(x, y, R("frame", 1) if (x // 3 + y) % 4 else R("frame", 2))
    for x in range(L + 2, Rt - 1, 4):
        c.px(x, WALL - 3, R("frame", 3))
        c.px(x + 1, WALL - 4, R("frame", 3))
        c.px(x + 1, WALL - 2, R("pink", 2) if (x // 4) % 2 else R("gold", 3))
    c.hline(L, Rt, WALL + 1, R("wood", 2))
    # front arch frame + mullions
    for x in range(L, Rt + 1):
        t = top(x)
        if t is not None:
            c.px(x, round(t), R("frame", 3) if x < 40 else R("frame", 2))
            c.px(x, round(t) + 1, R("frame", 1))
    for x in (L, 15, 22, 41, 48, Rt):
        t = top(x)
        c.vline(x, round(t), BASE, R("frame", 3) if x < 32 else R("frame", 2))
    for y in (WALL - 7, WALL):
        for x in range(L, Rt + 1):
            if face[y, x]:
                c.px(x, y, R("frame", 2))
    # panes glints
    for x0 in (10, 17, 43):
        c.px(x0, WALL + 2, R("glass", 4))
        c.px(x0 + 1, WALL + 3, R("glass", 4))
    # wooden knee wall
    c.rect(L, 51, Rt, BASE, R("wood", 3))
    c.hline(L, Rt, 51, R("wood", 5))
    c.hline(L, Rt, 54, R("wood", 2))
    for x in range(L + 3, Rt, 5):
        c.vline(x, 52, BASE, R("wood", 2))
    c.hline(L, Rt, BASE, R("wood", 1))
    # wooden entrance door with arched top and small window
    c.rect(26, 39, 37, BASE, R("wood", 1))
    c.hline(28, 35, 38, R("wood", 1))
    c.rect(27, 40, 36, BASE, R("wood", 3))
    c.hline(29, 34, 39, R("wood", 3))
    c.vline(27, 40, BASE, R("wood", 4))
    c.vline(31, 40, BASE, R("wood", 1))
    c.vline(32, 40, BASE, R("wood", 2))
    c.rect(28, 41, 30, 45, R("glass", 3))
    c.rect(33, 41, 35, 45, R("glass", 2))
    c.px(28, 41, R("glass", 4))
    c.px(33, 41, R("glass", 4))
    c.hline(28, 30, 49, R("wood", 2))
    c.hline(33, 35, 49, R("wood", 1))
    c.px(30, 48, R("gold", 3))
    c.px(33, 48, R("gold", 2))
    # leaf sign over the door
    c.px(31, 36, R("leaf", 4))
    c.px(32, 36, R("leaf", 3))
    c.px(32, 35, R("leaf", 4))

    stones(c, L - 1, Rt + 1, BASE + 1)
    finish(c)

    # doorstep + planters
    c.rect(28, BASE + 1, 35, BASE + 2, R("stone", 3))
    c.hline(28, 35, BASE + 1, R("stone", 4))
    for x0, col in ((10, "pink"), (46, "gold")):
        c.rect(x0, 55, x0 + 6, 58, R("wood", 2))
        c.hline(x0, x0 + 6, 55, R("wood", 4))
        c.hline(x0, x0 + 6, 58, R("wood", 1))
        for i in range(3):
            c.px(x0 + 1 + 2 * i, 54, R("leaf", 3))
            c.px(x0 + 1 + 2 * i, 53, R(col, 2))
            c.px(x0 + 2 + 2 * i, 54, R("leaf", 4))
        c.outline(dark_of) if False else None
    tuft(c, 5, BASE + 3)
    tuft(c, 59, BASE + 3, flip=True)
    tuft(c, 24, BASE + 4, flip=True)
    tuft(c, 40, BASE + 4)
    return c


BUILDERS = {"barn": barn, "tower": tower, "charger": charger, "glass": glass}
SHADOWS = {"barn": (6, 3), "tower": (9, 4), "charger": (7, 4), "glass": (6, 3)}


def _under_canopy(s):
    # ground directly under the solar roof sits in shade
    s.rect(6, 31, 57, 56, (0, 0, 0))


SHADOW_EXTRA = {"charger": _under_canopy}


def make_shadow(name, c):
    return shadow_of(c, *SHADOWS[name], extra=SHADOW_EXTRA.get(name))
