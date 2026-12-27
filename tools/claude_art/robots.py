"""Aqua, Terra and Scout: 32x32, four facings x two walk frames + blink.

Readable on both sand and grass: saturated body ramp, cream face plate,
dark selective outline. Silhouettes differ at a glance:
Aqua  - blue rover with a glass water dome and spray nozzle
Terra - orange-gold rover carrying a seed hopper with a sprout
Scout - violet hover drone with one big lens and a beacon antenna
"""

from __future__ import annotations

from canvas import Canvas
from palette import R, dark_of

T = 32
COLOR = {"Aqua": "aqua", "Terra": "orange", "Scout": "violet"}


def _treads(c, x0, x1, y0, frame, side=False):
    c.rect(x0, y0, x1, y0 + 5, R("metal", 1))
    c.hline(x0 + 1, x1 - 1, y0, R("metal", 2))
    c.hline(x0, x1, y0 + 5, R("metal", 0))
    for x in range(x0 + 1 + frame, x1, 3):
        c.vline(x, y0 + 1, y0 + 4, R("metal", 0))
    if side:
        for wx in (x0 + 3, (x0 + x1) // 2, x1 - 3):
            c.px(wx, y0 + 2, R("metal", 3))
            c.px(wx, y0 + 3, R("metal", 2))
    else:
        c.vline(x0 + 1, y0 + 1, y0 + 4, R("metal", 2))
        c.vline(x1 - 1, y0 + 1, y0 + 4, R("metal", 0))


def _body(c, x0, y0, x1, y1, ramp, lit_left=True):
    c.rect(x0, y0 + 1, x1, y1 - 1, R(ramp, 3))
    c.hline(x0 + 1, x1 - 1, y0, R(ramp, 4))
    c.hline(x0 + 1, x1 - 1, y1, R(ramp, 1))
    c.vline(x0, y0 + 1, y1 - 1, R(ramp, 4) if lit_left else R(ramp, 2))
    c.vline(x1, y0 + 1, y1 - 1, R(ramp, 2))
    c.vline(x1 - 1, y0 + 2, y1 - 1, R(ramp, 2))
    c.hline(x0 + 1, x1 - 2, y1 - 1, R(ramp, 2))
    c.px(x0 + 1, y0 + 1, R(ramp, 5))
    c.px(x0 + 2, y0 + 1, R(ramp, 4))


def _visor(c, x0, y0, x1, y1, ramp, blink, eyes):
    c.rect(x0, y0 + 1, x1, y1 - 1, R("ink", 1))
    c.hline(x0 + 1, x1 - 1, y0, R("ink", 1))
    c.hline(x0 + 1, x1 - 1, y1, R("ink", 1))
    c.px(x0 + 1, y0 + 1, R("ink", 2))
    for ex in eyes:
        if blink:
            c.hline(ex, ex + 1, y0 + 3, R(ramp, 5))
        else:
            c.rect(ex, y0 + 2, ex + 1, y0 + 3, R(ramp, 5))
            c.px(ex, y0 + 2, R("white", 3))


def _finish(c):
    c.outline(dark_of)
    return c


# ---------------------------------------------------------------- rovers
def rover(name, facing, frame, blink=False):
    ramp = COLOR[name]
    c = Canvas(T, T)
    bob = frame  # body dips one pixel on the second walk frame
    if facing in ("down", "up"):
        # accessory behind / on top
        if name == "Aqua":
            c.ellipse(16, 8 + bob, 5.5, 4.5, R("glass", 3))
            c.ellipse(16, 9 + bob, 4.5, 3, R("aqua", 4))
            c.hline(12, 20, 10 + bob, R("aqua", 3))
            c.px(13, 6 + bob, R("glass", 4))
            c.px(14, 5 + bob, R("glass", 4))
            c.rect(14, 3 + bob, 17, 4 + bob, R("metal", 3))
            c.hline(14, 17, 3 + bob, R("metal", 4))
        else:
            c.poly([(10, 5 + bob), (21, 5 + bob), (20, 11 + bob), (11, 11 + bob)], R("wood", 3))
            c.hline(10, 21, 5 + bob, R("wood", 5))
            c.vline(20, 6 + bob, 11 + bob, R("wood", 2))
            c.hline(11, 20, 8 + bob, R("wood", 2))
            # the sprout poking out of the hopper
            c.vline(16, 1 + bob, 4 + bob, R("leaf", 3))
            c.px(14, 2 + bob, R("leaf", 4))
            c.px(15, 1 + bob, R("leaf", 4))
            c.px(17, 2 + bob, R("leaf", 4))
            c.px(18, 1 + bob, R("leaf", 5))
        _treads(c, 6, 25, 23, frame)
        _body(c, 8, 11 + bob, 23, 24 + bob, ramp)
        if facing == "down":
            _visor(c, 10, 13 + bob, 21, 18 + bob, ramp, blink, (12, 18))
            # chest plate + icon
            c.rect(12, 20 + bob, 19, 22 + bob, R("cream", 3))
            c.hline(12, 19, 22 + bob, R("cream", 2))
            if name == "Aqua":
                for x, y in ((16, 20), (15, 21), (16, 21), (17, 21), (16, 22)):
                    c.px(x, y + bob, R("aqua", 3))
            else:
                for x, y in ((15, 21), (16, 20), (17, 21), (16, 22)):
                    c.px(x, y + bob, R("leaf", 3))
            # side arms / bolts
            c.rect(6, 15 + bob, 7, 18 + bob, R(ramp, 2))
            c.rect(24, 15 + bob, 25, 18 + bob, R(ramp, 1))
            if name == "Aqua":   # spray nozzle on the right arm
                c.rect(25, 17 + bob, 27, 18 + bob, R("metal", 3))
                c.px(27, 17 + bob, R("aqua", 5))
            else:                # little trowel on the right arm
                c.rect(25, 17 + bob, 26, 19 + bob, R("metal", 3))
                c.px(26, 20 + bob, R("metal", 2))
        else:
            # back: panel with vents
            c.rect(11, 14 + bob, 20, 21 + bob, R(ramp, 2))
            for y in (15, 17, 19):
                c.hline(12, 19, y + bob, R(ramp, 1))
            c.px(19, 20 + bob, R("gold", 3) if name == "Terra" else R("aqua", 5))
            c.rect(6, 15 + bob, 7, 18 + bob, R(ramp, 2))
            c.rect(24, 15 + bob, 25, 18 + bob, R(ramp, 1))
    else:  # side view, facing left (right is mirrored)
        if name == "Aqua":
            c.ellipse(17, 8 + bob, 5, 4.5, R("glass", 3))
            c.ellipse(17, 9 + bob, 4, 3, R("aqua", 4))
            c.px(14, 6 + bob, R("glass", 4))
            c.rect(16, 3 + bob, 18, 4 + bob, R("metal", 3))
        else:
            c.poly([(12, 5 + bob), (22, 5 + bob), (21, 11 + bob), (13, 11 + bob)], R("wood", 3))
            c.hline(12, 22, 5 + bob, R("wood", 5))
            c.vline(16, 1 + bob, 4 + bob, R("leaf", 3))
            c.px(15, 1 + bob, R("leaf", 4))
            c.px(17, 2 + bob, R("leaf", 5))
        _treads(c, 7, 25, 23, frame, side=True)
        _body(c, 9, 11 + bob, 23, 24 + bob, ramp)
        _visor(c, 8, 13 + bob, 14, 18 + bob, ramp, False, (9,))
        c.rect(18, 15 + bob, 21, 20 + bob, R(ramp, 2))
        c.rect(19, 16 + bob, 20, 19 + bob, R(ramp, 1))
        if name == "Aqua":
            c.rect(5, 19 + bob, 8, 20 + bob, R("metal", 3))
            c.px(5, 19 + bob, R("aqua", 5))
        else:
            c.rect(6, 19 + bob, 8, 21 + bob, R("metal", 3))
    c = _finish(c)
    return c


# ----------------------------------------------------------------- scout
def scout(facing, frame, blink=False):
    ramp = "violet"
    c = Canvas(T, T)
    hov = frame  # hover bob
    y = -hov
    # thruster glow (drawn first, sits under the body)
    c.poly([(13, 23 + y), (18, 23 + y), (17, 26 + y), (14, 26 + y)], R("metal", 2))
    c.hline(14, 17, 27 + y, R("aqua", 4) if frame else R("aqua", 5))
    c.hline(15, 16, 28 + y, R("aqua", 3))
    # antenna + beacon
    ax = 16 if facing in ("down", "up") else 18
    c.vline(ax, 3 + y, 8 + y, R("metal", 2))
    c.rect(ax - 1, 1 + y, ax, 2 + y, R("gold", 3) if frame == 0 else R("gold", 4))
    c.px(ax - 1, 1 + y, R("gold", 4))
    if facing in ("down", "up"):
        # side fins
        c.poly([(6, 14 + y), (9, 13 + y), (9, 20 + y), (6, 19 + y)], R(ramp, 2))
        c.poly([(22, 13 + y), (25, 14 + y), (25, 19 + y), (22, 20 + y)], R(ramp, 1))
        c.ellipse(16, 15.5 + y, 8.5, 8, R(ramp, 3))
        c.ellipse(14.5, 13 + y, 5, 4, R(ramp, 4))
        c.px(11, 11 + y, R(ramp, 5))
        c.px(12, 10 + y, R(ramp, 5))
        # shade the right flank
        for yy in range(9, 23):
            for xx in range(20, 25):
                if c.get(xx, yy + y) == tuple(int(R(ramp, 3)[i:i + 2], 16) for i in (1, 3, 5)):
                    c.px(xx, yy + y, R(ramp, 2))
        c.hline(11, 21, 22 + y, R(ramp, 1))
        if facing == "down":
            # one big lens
            c.ellipse(16, 15.5 + y, 4.5, 4.5, R("cream", 3))
            c.ellipse(16, 15.5 + y, 3.4, 3.4, R("ink", 1))
            if blink:
                c.hline(14, 17, 15 + y, R(ramp, 5))
            else:
                c.ellipse(16, 15.5 + y, 2, 2, R(ramp, 4))
                c.px(16, 15 + y, R(ramp, 5))
                c.px(14, 14 + y, R("white", 3))
            c.hline(13, 18, 20 + y, R(ramp, 2))
        else:
            c.rect(13, 13 + y, 19, 18 + y, R(ramp, 2))
            for yy in (14, 16):
                c.hline(14, 18, yy + y, R(ramp, 1))
    else:
        c.poly([(19, 12 + y), (25, 15 + y), (25, 19 + y), (19, 20 + y)], R(ramp, 2))
        c.ellipse(16, 15.5 + y, 8, 8, R(ramp, 3))
        c.ellipse(14, 13 + y, 4.5, 3.6, R(ramp, 4))
        c.hline(11, 21, 22 + y, R(ramp, 1))
        # lens on the front (left) side
        c.ellipse(10.5, 15.5 + y, 3, 3.5, R("cream", 3))
        c.ellipse(10, 15.5 + y, 2, 2.5, R("ink", 1))
        c.px(9, 15 + y, R(ramp, 5))
        c.px(9, 14 + y, R("white", 3))
    return _finish(c)


def frames():
    out = {}
    for name in ("Aqua", "Terra", "Scout"):
        for facing in ("down", "up", "left"):
            for f in (0, 1):
                c = scout(facing, f) if name == "Scout" else rover(name, facing, f)
                out[f"{name}_{facing}_{f}"] = c
                if facing == "left":
                    out[f"{name}_right_{f}"] = c.flip_x()
        out[f"{name}_blink"] = scout("down", 0, True) if name == "Scout" else rover(name, "down", 0, True)
    return out
