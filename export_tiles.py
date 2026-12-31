# Tiện ích xuất ảnh ô địa hình, không cần chạy để mở game.
"""Export example terrain textures using the same drawing code as the engine."""

from random import Random

import pygame as pg

from scenery import ASSETS, fence, floor


def run():
    for k in ("grass", "road", "stone", "mud", "bridge", "water", "fence", "soil"):
        tile = pg.Surface((32, 32))
        floor(tile, "corn" if k == "soil" else k, 0, 0, Random(12), [False] * 4)
        if k == "fence":
            fence(tile, 0, 0)
        pg.image.save(tile, ASSETS / "tiles" / f"{k}.png")


if __name__ == "__main__":
    run()
