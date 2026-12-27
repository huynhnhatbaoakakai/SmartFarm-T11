"""Four crops, 32x32, two frames each (rest / breeze). Each has its own
silhouette and dominant colour so it still reads at play size:
cabbage = low round pale-green head, tomato = staked bush with red fruit,
corn = tall stalk with a yellow cob, carrot = orange shoulder under a fern fan.
The plant stands on the bed mound; its foot is at y = 24.
"""

from __future__ import annotations

from canvas import Canvas
from palette import R, dark_of

T = 32


def _finish(c):
    c.outline(dark_of)
    return c


def cabbage(frame=0):
    c = Canvas(T, T)
    s = frame  # breeze lifts the outer leaves by one pixel
    # outer wrapper leaves fanning out low over the mound
    c.ellipse(16, 20.5, 13, 5.5 - 0.5 * s, R("cabbage", 1))
    for cx_, cy_, rx_, ry_ in ((6.5, 17.5 - s, 4.8, 4), (25.5, 17.5 - s, 4.8, 4),
                               (10, 21, 5, 3), (22, 21, 5, 3)):
        c.ellipse(cx_, cy_, rx_, ry_, R("cabbage", 2))
    c.ellipse(5.5, 16.5 - s, 2.5, 2, R("cabbage", 3))
    c.ellipse(24.5, 16.5 - s, 2.5, 2, R("cabbage", 2))
    for x, y in ((6, 18), (7, 19), (25, 18), (24, 19), (10, 22), (22, 22)):
        c.px(x, y - (s if y < 20 else 0), R("cabbage", 0))
    # the round head, lit from the upper left
    c.ellipse(16, 14, 8.6, 8, R("cabbage", 3))
    c.ellipse(14.8, 12.6, 6.4, 5.8, R("cabbage", 4))
    c.ellipse(13.5, 11, 3.2, 2.6, R("cabbage", 5))
    # wrapping leaf edges and the centre vein
    for x, y in ((8, 14), (9, 16), (10, 18), (11, 19), (12, 20), (13, 21), (14, 21),
                 (24, 13), (24, 15), (23, 17), (22, 18), (21, 19), (20, 20), (19, 21)):
        c.px(x, y, R("cabbage", 2))
    for x, y in ((18, 7), (19, 8), (20, 9), (21, 10), (22, 12)):
        c.px(x, y, R("cabbage", 3))
    c.vline(16, 13, 19, R("cabbage", 3))
    c.px(15, 12, R("cabbage", 5))
    c.px(17, 16, R("cabbage", 2))
    return _finish(c)


def tomato(frame=0):
    c = Canvas(T, T)
    s = frame
    # bamboo stake with twine
    c.rect(15, 3, 16, 24, R("wood", 4))
    c.vline(16, 3, 24, R("wood", 2))
    # bushy foliage
    for cx, cy, rx, ry in ((11 - s, 18, 5.5, 4.5), (21 - s, 17, 5.5, 4.5), (13 - s, 11, 5, 4),
                           (20 - s, 9, 4.5, 3.8), (16 - s, 21, 6, 3.2), (16, 6, 3.5, 3)):
        c.ellipse(cx, cy, rx, ry, R("leaf", 2))
    for cx, cy, rx, ry in ((10 - s, 16, 3, 2.4), (19 - s, 15, 3, 2.4), (12 - s, 9, 2.6, 2),
                           (19 - s, 7, 2.4, 1.8), (15, 5, 1.8, 1.4)):
        c.ellipse(cx, cy, rx, ry, R("leaf", 3))
    for x, y in ((9 - s, 15), (18 - s, 14), (11 - s, 8), (18 - s, 6)):
        c.px(x, y, R("leaf", 4))
    c.vline(15, 9, 10, R("wood", 3))
    c.hline(14, 17, 13, R("cream", 1))
    # fruit: four ripe tomatoes, lit upper-left
    for fx, fy in ((11 - s, 13), (20 - s, 12), (13 - s, 19), (21 - s, 19)):
        c.ellipse(fx, fy, 2.6, 2.4, R("tomato", 2))
        c.px(fx - 1, fy - 2, R("tomato", 3))
        c.px(fx - 2, fy - 1, R("tomato", 4))
        c.px(fx, fy + 1, R("tomato", 1))
        c.px(fx, fy - 2 if fy > 2 else fy, R("leaf", 3))
    c.px(17, 4, R("gold", 3))
    return _finish(c)


def corn(frame=0):
    c = Canvas(T, T)
    s = frame
    # long arching leaves, two pixels thick
    for pts in (((15, 21), (8, 15), (3 - s, 17)), ((16, 18), (23, 12), (28 - s, 14)),
                ((15, 13), (9, 7), (5 - s, 8)), ((16, 24), (24, 20), (29 - s, 23))):
        (x0, y0), (x1, y1), (x2, y2) = pts
        for o, col in ((0, R("leaf", 4)), (1, R("leaf", 3)), (2, R("leaf", 2))):
            c.line(x0, y0 + o, x1, y1 + o, col)
            c.line(x1, y1 + o, x2, y2 + o, col)
    # stalk
    c.rect(14, 4, 16, 24, R("leaf", 3))
    c.vline(14, 4, 24, R("leaf", 4))
    c.vline(16, 4, 24, R("leaf", 2))
    for y in (9, 15, 21):
        c.hline(14, 16, y, R("leaf", 1))
    # tassel
    for x, y in ((15 - s, 0), (14 - s, 1), (16 - s, 1), (13, 2), (17, 2), (12, 3), (18, 3)):
        c.px(x, y, R("gold", 3))
    c.px(15, 2, R("gold", 2))
    c.px(15, 3, R("gold", 1))
    # a big cob in its husk
    c.rect(18, 7, 23, 18, R("corn", 3))
    c.vline(18, 7, 18, R("corn", 4))
    c.vline(23, 8, 18, R("corn", 2))
    c.hline(19, 22, 6, R("corn", 3))
    for y in range(8, 18, 2):
        for x in (19, 21):
            c.px(x + (y // 2) % 2, y, R("corn", 2))
    c.px(19, 7, R("corn", 4))
    c.px(19, 8, R("white", 3))
    c.line(17, 19, 17, 10, R("leaf", 3))
    c.line(24, 19, 24, 11, R("leaf", 2))
    c.hline(17, 24, 19, R("leaf", 3))
    c.hline(18, 23, 20, R("leaf", 2))
    c.px(21, 5, R("corn", 1))
    c.px(22, 4, R("corn", 1))
    return _finish(c)


def carrot(frame=0):
    c = Canvas(T, T)
    s = frame
    # feathery fern fan
    stems = [((16, 18), (9 - s, 6)), ((16, 18), (13 - s, 3)), ((16, 18), (19 - s, 3)),
             ((16, 18), (23 - s, 6)), ((16, 18), (6 - s, 11)), ((16, 18), (26 - s, 11))]
    for (x0, y0), (x1, y1) in stems:
        c.line(x0, y0, x1, y1, R("leaf", 3))
    for (x0, y0), (x1, y1) in stems:
        for t in (0.45, 0.7, 0.95):
            x = round(x0 + (x1 - x0) * t)
            y = round(y0 + (y1 - y0) * t)
            c.ellipse(x + 0.5, y + 0.5, 2.1, 1.6, R("leaf", 4))
            c.px(x - 1, y, R("leaf", 5))
            c.px(x + 1, y + 1, R("leaf", 3))
    # orange shoulder of the root rising out of the mound
    c.ellipse(16, 21.5, 4.6, 3.6, R("carrot", 2))
    c.rect(12, 21, 20, 24, R("carrot", 2))
    c.ellipse(15, 20.5, 2.8, 2.2, R("carrot", 3))
    c.px(14, 19, R("carrot", 4))
    c.px(13, 20, R("carrot", 4))
    for x in (13, 17, 19):
        c.px(x, 23, R("carrot", 1))
    c.hline(14, 18, 18, R("leaf", 2))
    # soil lip in front of the root
    c.hline(10, 22, 25, R("soil", 3))
    c.hline(11, 21, 24, R("soil", 4))
    return _finish(c)


BUILDERS = {"cabbage": cabbage, "tomato": tomato, "corn": corn, "carrot": carrot}
