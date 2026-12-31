# Đọc và cắt ảnh theo hướng. Tọa độ ảnh không tham gia kiểm tra va chạm.
"""Astra front sprites at original game size and matching views for movement."""

from functools import lru_cache
import json
from math import sin
import pygame as pg
from landscapes import ART, atlas

SIZES = {"Aqua": (56, 54), "Terra": (56, 56), "Scout": (50, 58)}


@lru_cache(maxsize=1)
def robot_views():
    front, frames = atlas()
    side = pg.image.load(ART / "astra/directions.png").convert_alpha()
    turns = json.loads((ART / "astra/directions.json").read_text(encoding="utf8"))
    views = {}
    for name, (w, h) in SIZES.items():
        views[name, "down"] = pg.transform.smoothscale(
            front.subsurface(frames[name]), (w, h)
        )
        for direction in ("right", "up"):
            source = side.subsurface(turns[name][direction])
            width = round(h * source.width / source.height)
            views[name, direction] = pg.transform.smoothscale(source, (width, h))
        views[name, "left"] = pg.transform.flip(views[name, "right"], True, False)
    return views


def draw_robot(surface, bot, facing, index, t, ambient):
    img = robot_views()[bot.name, facing]
    x, y = bot.xy
    bob = 0
    if ambient:
        if bot.progress < 1:
            bob = round(2 * abs(sin(bot.progress * 6.283185)))
        else:
            bob = round((2 if index == 2 else 1) * sin(4 * t + index))
    pos = round(x * 64) + 32, round(y * 64) + 60 - bob
    surface.blit(img, img.get_rect(midbottom=pos))
