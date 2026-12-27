"""Tiny pixel canvas used by the Claude Sprout art scripts.

Every operation writes whole pixels with binary alpha: no blur, no
anti-aliasing, no gradients. Shapes are rasterised by pixel centres so
the result is identical on every machine.
"""

from __future__ import annotations

import numpy as np
from PIL import Image, ImageDraw


def rgb(c):
    if isinstance(c, tuple):
        return c if len(c) == 4 else (*c, 255)
    c = c.lstrip("#")
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), 255)


class Canvas:
    def __init__(self, w: int, h: int):
        self.w, self.h = w, h
        self.a = np.zeros((h, w, 4), np.uint8)

    # ----------------------------------------------------------- basics
    def inside(self, x, y):
        return 0 <= x < self.w and 0 <= y < self.h

    def px(self, x, y, c):
        if self.inside(x, y):
            self.a[y, x] = rgb(c)

    def pxs(self, pts, c):
        for x, y in pts:
            self.px(x, y, c)

    def get(self, x, y):
        if not self.inside(x, y):
            return None
        p = self.a[y, x]
        return None if p[3] == 0 else tuple(int(v) for v in p[:3])

    def opaque(self, x, y):
        return self.inside(x, y) and self.a[y, x, 3] > 0

    def rect(self, x0, y0, x1, y1, c):
        """Inclusive rectangle."""
        x0, x1 = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        y0, y1 = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        if x0 <= x1 and y0 <= y1:
            self.a[y0:y1 + 1, x0:x1 + 1] = rgb(c)

    def hline(self, x0, x1, y, c):
        self.rect(x0, y, x1, y, c)

    def vline(self, x, y0, y1, c):
        self.rect(x, y0, x, y1, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    # ----------------------------------------------------------- masks
    def poly_mask(self, pts):
        im = Image.new("1", (self.w, self.h), 0)
        ImageDraw.Draw(im).polygon([tuple(p) for p in pts], fill=1, outline=1)
        return np.array(im, bool)

    def ellipse_mask(self, cx, cy, rx, ry):
        ys, xs = np.mgrid[0:self.h, 0:self.w]
        return ((xs + 0.5 - cx) / rx) ** 2 + ((ys + 0.5 - cy) / ry) ** 2 <= 1.0

    def rect_mask(self, x0, y0, x1, y1):
        m = np.zeros((self.h, self.w), bool)
        m[max(0, y0):y1 + 1, max(0, x0):x1 + 1] = True
        return m

    def paint(self, mask, c):
        self.a[mask] = rgb(c)

    def poly(self, pts, c):
        self.paint(self.poly_mask(pts), c)

    def ellipse(self, cx, cy, rx, ry, c):
        self.paint(self.ellipse_mask(cx, cy, rx, ry), c)

    def alpha_mask(self):
        return self.a[:, :, 3] > 0

    def recolor(self, mask, mapping):
        """Replace exact colours inside mask using a dict of hex -> hex."""
        for src, dst in mapping.items():
            s = np.array(rgb(src)[:3], np.uint8)
            hit = mask & np.all(self.a[:, :, :3] == s, axis=2) & (self.a[:, :, 3] > 0)
            self.a[hit] = rgb(dst)

    # ----------------------------------------------------------- finishing
    def outline(self, dark_of, solid=None):
        """Selective outline: every empty pixel touching the sprite (4-neighbour)
        takes a darkened version of the colour it touches."""
        src = self.a.copy()
        alpha = src[:, :, 3] > 0
        out = []
        for y in range(self.h):
            for x in range(self.w):
                if alpha[y, x]:
                    continue
                for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
                    u, v = x + dx, y + dy
                    if 0 <= u < self.w and 0 <= v < self.h and alpha[v, u]:
                        c = tuple(int(q) for q in src[v, u, :3])
                        out.append((x, y, solid or dark_of(c)))
                        break
        for x, y, c in out:
            self.px(x, y, c)

    def blit(self, other: "Canvas", ox, oy):
        for y in range(other.h):
            for x in range(other.w):
                if other.a[y, x, 3]:
                    self.px(x + ox, y + oy, tuple(int(v) for v in other.a[y, x]))

    def flip_x(self):
        c = Canvas(self.w, self.h)
        c.a = self.a[:, ::-1].copy()
        return c

    def image(self) -> Image.Image:
        return Image.fromarray(self.a, "RGBA")

    def save(self, path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.image().save(path)


def darken(c, k=0.55, toward=(28, 16, 30)):
    return tuple(round(a * (1 - k) + b * k) for a, b in zip(c, toward))
